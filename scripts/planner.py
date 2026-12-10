#!/usr/bin/env python3
"""The Planning Habit helper.

Small, dependency-free helper the planning skills call so the math and file
formats stay consistent no matter which AI agent is driving.

  python3 scripts/planner.py init            create planner/ from templates
  python3 scripts/planner.py validate        check planner/config.json
  python3 scripts/planner.py new-week        start a week file with default goals
  python3 scripts/planner.py status          KPI table with pace (add --json)
  python3 scripts/planner.py log ...         record a day's numbers and targets
  python3 scripts/planner.py widget          refresh widget/data.js
  python3 scripts/planner.py ics --date D    turn planner/plans/D.json into an .ics file
  python3 scripts/planner.py sessions-ics    recurring weekly/daily planning sessions (.ics)

Python 3.9+ standard library only.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

try:
    from zoneinfo import ZoneInfo
except ImportError:  # pragma: no cover
    ZoneInfo = None  # type: ignore

REPO = Path(__file__).resolve().parent.parent
DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
ICS_DAYS = ["MO", "TU", "WE", "TH", "FR", "SA", "SU"]
KINDS = {"count", "habit"}


# ---------------------------------------------------------------- helpers

def die(msg: str) -> None:
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(1)


def load_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        die(f"{path} not found")
    except json.JSONDecodeError as e:
        die(f"{path} is not valid JSON: {e}")
    return {}


def save_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def parse_date(s: str | None, cfg: dict | None = None) -> date:
    if s:
        try:
            return date.fromisoformat(s)
        except ValueError:
            die(f"bad date '{s}', use YYYY-MM-DD")
    return now_local(cfg).date()


def now_local(cfg: dict | None) -> datetime:
    tz = (cfg or {}).get("timezone")
    if tz and ZoneInfo:
        try:
            return datetime.now(ZoneInfo(tz))
        except Exception:
            pass
    return datetime.now()


def week_start_index(cfg: dict) -> int:
    return DAYS.index(cfg.get("weekStartsOn", "mon")[:3].lower())


def planning_days(cfg: dict) -> list[int]:
    return [DAYS.index(d[:3].lower()) for d in cfg.get("planningDays", DAYS[:6])]


def week_start_for(d: date, cfg: dict) -> date:
    """Most recent week start on or before d."""
    ws = week_start_index(cfg)
    return d - timedelta(days=(d.weekday() - ws) % 7)


def week_dates(start: date, cfg: dict) -> list[date]:
    pd = set(planning_days(cfg))
    return [start + timedelta(days=i) for i in range(7) if (start + timedelta(days=i)).weekday() in pd]


class Ctx:
    def __init__(self, planner_dir: str | None):
        self.dir = Path(planner_dir).resolve() if planner_dir else REPO / "planner"
        self.config_path = self.dir / "config.json"

    @property
    def cfg(self) -> dict:
        if not hasattr(self, "_cfg"):
            self._cfg = load_json(self.config_path)
        return self._cfg

    def week_path(self, start: date) -> Path:
        return self.dir / "weeks" / f"{start.isoformat()}.json"

    def find_week(self, d: date) -> tuple[Path, dict] | None:
        p = self.week_path(week_start_for(d, self.cfg))
        if p.exists():
            return p, load_json(p)
        return None

    def latest_week(self) -> tuple[Path, dict] | None:
        files = sorted((self.dir / "weeks").glob("*.json"))
        if not files:
            return None
        return files[-1], load_json(files[-1])


def indicators(cfg: dict) -> list[dict]:
    return cfg.get("indicators", [])


def compute(cfg: dict, week: dict, on: date) -> dict:
    """Totals, pace and reference daily targets for a week as of a date."""
    start = date.fromisoformat(week["weekOf"])
    pdays = week_dates(start, cfg)
    total_days = len(pdays) or 1
    elapsed = sum(1 for d in pdays if d < on)          # days already finished
    left = [d for d in pdays if d >= on]                # days still to play, today included
    through_today = elapsed + (1 if on in pdays else 0)
    days = week.get("days", {})
    today_targets = (days.get(on.isoformat(), {}) or {}).get("targets", {}) or {}

    rows = []
    for ind in indicators(cfg):
        key = ind["key"]
        goal = week.get("goals", {}).get(key, ind.get("defaultGoal", 0)) or 0
        actual = sum((v.get("counts", {}) or {}).get(key, 0) or 0 for v in days.values())
        remaining = max(goal - actual, 0)
        expected = goal * elapsed / total_days               # pace through yesterday
        expected_eod = goal * through_today / total_days     # pace through the end of today
        if goal == 0:
            pace = "no goal"
        elif actual >= goal:
            pace = "done"
        elif actual + 1e-9 >= expected_eod:
            pace = "on pace"
        elif actual + 1e-9 >= expected:
            pace = "close"       # on pace through yesterday; needs today's share
        else:
            pace = "behind"      # below where yesterday's pace says it should be
        ref_today = math.ceil(remaining / len(left)) if left and remaining else 0
        rows.append({
            "key": key, "name": ind.get("name", key), "kind": ind.get("kind", "count"),
            "goal": goal, "actual": actual, "remaining": remaining,
            "expectedByNow": round(expected, 1), "expectedByEndOfToday": round(expected_eod, 1),
            "pace": pace, "referenceToday": ref_today, "targetToday": today_targets.get(key),
            "servesGoal": ind.get("servesGoal", ""),
        })

    # Only days that have been accounted for (planned AND kept recorded) count toward execution,
    # so today's freshly planned blocks don't drag the number down.
    closed = [v for v in days.values() if v.get("blocksPlanned") and v.get("blocksKept") is not None]
    planned = sum(v["blocksPlanned"] for v in closed)
    kept = sum(v["blocksKept"] for v in closed)
    execution = round(kept / planned * 100) if planned else None
    logged = sorted(d for d, v in days.items() if v.get("counts") or v.get("blocksKept") is not None)
    return {
        "weekOf": week["weekOf"], "asOf": on.isoformat(), "planningDays": [d.isoformat() for d in pdays],
        "daysElapsed": elapsed, "daysLeft": len(left), "indicators": rows,
        "execution": execution, "blocksPlanned": planned, "blocksKept": kept,
        "loggedThrough": logged[-1] if logged else None,
    }


# ---------------------------------------------------------------- commands

def cmd_init(ctx: Ctx, args) -> None:
    for sub in ("weeks", "plans", "out"):
        (ctx.dir / sub).mkdir(parents=True, exist_ok=True)
    created = []
    for src, dst in (("config.template.json", "config.json"), ("goals.template.md", "goals.md"),
                     ("tasks.template.md", "tasks.md")):
        target = ctx.dir / dst
        if not target.exists():
            shutil.copy(REPO / "templates" / src, target)
            created.append(dst)
    print(f"planner folder ready at {ctx.dir}")
    print("created: " + (", ".join(created) if created else "nothing new (files already exist)"))


def cmd_validate(ctx: Ctx, args) -> None:
    cfg = ctx.cfg
    problems, warnings = [], []
    for field in ("name", "timezone", "planningDays", "indicators"):
        if not cfg.get(field):
            problems.append(f"missing '{field}'")
    if cfg.get("timezone") and ZoneInfo:
        try:
            ZoneInfo(cfg["timezone"])
        except Exception:
            problems.append(f"unknown timezone '{cfg['timezone']}' (use an IANA name like America/Denver)")
    if cfg.get("storage", "folder") not in ("folder", "chat"):
        problems.append("storage must be 'folder' or 'chat'")
    for d in cfg.get("planningDays", []):
        if d[:3].lower() not in DAYS:
            problems.append(f"bad planning day '{d}'")
    keys = set()
    inds = indicators(cfg)
    for ind in inds:
        k = ind.get("key", "")
        if not re.fullmatch(r"[a-z][a-z0-9_]*", k or ""):
            problems.append(f"indicator key '{k}' must be lowercase letters, digits, underscores")
        if k in keys:
            problems.append(f"duplicate indicator key '{k}'")
        keys.add(k)
        if ind.get("kind", "count") not in KINDS:
            problems.append(f"indicator '{k}': kind must be count or habit")
        if not ind.get("countsWhen"):
            warnings.append(f"indicator '{k}': add a 'countsWhen' definition so counting is unambiguous")
        if not isinstance(ind.get("defaultGoal", 0), (int, float)):
            problems.append(f"indicator '{k}': defaultGoal must be a number")
        if ind.get("kind") == "habit" and ind.get("defaultGoal", 0) > len(cfg.get("planningDays", [])):
            warnings.append(f"indicator '{k}': habit goal is more than the number of planning days")
    if len(inds) > 10:
        warnings.append(f"{len(inds)} indicators. More than ~7 gets hard to keep; consider cutting.")
    if not (ctx.dir / "goals.md").exists():
        warnings.append("planner/goals.md is missing (run planning-setup)")
    for w in warnings:
        print(f"warning: {w}")
    if problems:
        for p in problems:
            print(f"problem: {p}")
        sys.exit(1)
    print(f"config OK: {len(inds)} indicators, planning days {', '.join(cfg['planningDays'])}")


def cmd_new_week(ctx: Ctx, args) -> None:
    cfg = ctx.cfg
    if args.week:
        start = week_start_for(parse_date(args.week), cfg)
    else:
        today = now_local(cfg).date()
        cur = week_start_for(today, cfg)
        # On a planning day (running late) or the first day of the week, plan the
        # current week; on a day off (e.g. a Sunday reset) plan the upcoming one.
        if today.weekday() in planning_days(cfg) or today == cur:
            start = cur
        else:
            start = cur + timedelta(days=7)
    path = ctx.week_path(start)
    if path.exists() and not args.force:
        print(f"{path.name} already exists (use --force to reset it)")
        return
    week = {
        "weekOf": start.isoformat(),
        "goals": {i["key"]: i.get("defaultGoal", 0) for i in indicators(cfg)},
        "bigRocks": [],
        "oneChange": "",
        "reflectionQuestion": (cfg.get("reflectionQuestions") or [""])[0],
        "personalGoal": "",
        "notes": "",
        "review": {},
        "days": {},
    }
    save_json(path, week)
    print(f"created {path.relative_to(ctx.dir.parent) if ctx.dir.parent in path.parents else path}")


def _week_for_status(ctx: Ctx, on: date) -> tuple[Path, dict]:
    found = ctx.find_week(on)
    if not found:
        found = ctx.latest_week()
    if not found:
        die("no week files yet. Run: python3 scripts/planner.py new-week")
    return found


def cmd_status(ctx: Ctx, args) -> None:
    cfg = ctx.cfg
    on = parse_date(args.date, cfg)
    _, week = _week_for_status(ctx, on)
    s = compute(cfg, week, on)
    s["bigRocks"] = week.get("bigRocks", [])
    s["reflectionQuestion"] = week.get("reflectionQuestion", "")
    s["oneChange"] = week.get("oneChange", "")
    if args.json:
        print(json.dumps(s, indent=2))
        return
    print(f"Week of {s['weekOf']}  (as of {s['asOf']}: {s['daysElapsed']} days done, {s['daysLeft']} left)")
    w = max([len(r["name"]) for r in s["indicators"]] + [9])
    print(f"{'Indicator':<{w}}  goal  actual  left  pace      ref today  target")
    for r in s["indicators"]:
        tgt = "-" if r["targetToday"] is None else r["targetToday"]
        print(f"{r['name']:<{w}}  {r['goal']:>4}  {r['actual']:>6}  {r['remaining']:>4}  {r['pace']:<8}  {r['referenceToday']:>9}  {tgt:>6}")
    ex = f"{s['execution']}% ({s['blocksKept']}/{s['blocksPlanned']} blocks kept)" if s["execution"] is not None else "no blocks logged yet"
    print(f"Execution: {ex}")
    if s["bigRocks"]:
        print("Big rocks: " + " | ".join(s["bigRocks"]))
    if s["oneChange"]:
        print(f"This week's one change: {s['oneChange']}")
    print("(pace: behind = below yesterday's pace; close = needs today's share; on pace = already there for today.)")
    print("(ref today = remaining / days left. A reference, not an assignment: the person sets today's target.)")


def _parse_pairs(pairs: list[str] | None, keys: set[str], kinds: dict) -> dict:
    out = {}
    for p in pairs or []:
        if "=" not in p:
            die(f"'{p}' should look like key=value")
        k, v = p.split("=", 1)
        k = k.strip()
        if k not in keys:
            die(f"unknown indicator '{k}'. Known: {', '.join(sorted(keys))}")
        v = v.strip().lower()
        if v in ("true", "yes", "y", "done"):
            n = 1
        elif v in ("false", "no", "n", ""):
            n = 0
        else:
            try:
                n = int(v)
            except ValueError:
                die(f"'{p}': value must be a whole number or true/false")
        if kinds.get(k) == "habit":
            n = 1 if n else 0
        out[k] = n
    return out


def cmd_log(ctx: Ctx, args) -> None:
    cfg = ctx.cfg
    d = parse_date(args.date, cfg)
    found = ctx.find_week(d)
    if not found:
        die(f"no week file covers {d}. Run: python3 scripts/planner.py new-week --week {d}")
    path, week = found
    keys = {i["key"] for i in indicators(cfg)}
    kinds = {i["key"]: i.get("kind", "count") for i in indicators(cfg)}
    day = week.setdefault("days", {}).setdefault(d.isoformat(), {})
    counts = day.setdefault("counts", {})
    for k, v in _parse_pairs(args.set, keys, kinds).items():
        counts[k] = v
    for k, v in _parse_pairs(args.add, keys, kinds).items():
        counts[k] = (1 if (counts.get(k, 0) or v) else 0) if kinds[k] == "habit" else counts.get(k, 0) + v
    targets = _parse_pairs(args.target, keys, kinds)
    if targets:
        day.setdefault("targets", {}).update(targets)
    if args.planned is not None:
        day["blocksPlanned"] = args.planned
    if args.kept is not None:
        day["blocksKept"] = args.kept
    if args.lesson is not None:
        day["lesson"] = args.lesson
    if day.get("blocksKept") is not None and day.get("blocksPlanned") is not None and day["blocksKept"] > day["blocksPlanned"]:
        die("blocks kept can't be more than blocks planned")
    save_json(path, week)
    print(f"logged {d}: " + json.dumps(day, ensure_ascii=False))


def cmd_widget(ctx: Ctx, args) -> None:
    cfg = ctx.cfg
    on = parse_date(args.date, cfg)
    _, week = _week_for_status(ctx, on)
    s = compute(cfg, week, on)
    data = {
        "generatedAt": now_local(cfg).isoformat(timespec="minutes"),
        "name": cfg.get("name", ""),
        "purpose": cfg.get("purpose", ""),
        "weekOf": s["weekOf"],
        "asOf": s["asOf"],
        "loggedThrough": s["loggedThrough"],
        "daysLeft": s["daysLeft"],
        "indicators": s["indicators"],
        "execution": s["execution"],
        "bigRocks": week.get("bigRocks", []),
        "oneChange": week.get("oneChange", ""),
        "reflectionQuestion": week.get("reflectionQuestion", ""),
        "personalGoal": week.get("personalGoal", ""),
        "reminders": cfg.get("reminders", []),
        "todayCommitments": [],
    }
    plan = ctx.dir / "plans" / f"{on.isoformat()}.json"
    if plan.exists():
        data["todayCommitments"] = load_json(plan).get("commitments", [])
    if args.json:
        # Chat storage: this JSON is saved as the artifact's widget/snapshot document.
        text = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
        if args.out:
            Path(args.out).write_text(text, encoding="utf-8")
            print(f"widget snapshot JSON written to {args.out}")
        else:
            print(text, end="")
        return
    out = Path(args.out) if args.out else REPO / "widget" / "data.js"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("// Generated by scripts/planner.py widget. Do not edit by hand.\n"
                   "window.PLANNER_DATA = " + json.dumps(data, indent=2, ensure_ascii=False) + ";\n",
                   encoding="utf-8")
    print(f"widget data written to {out}")


# ---------------------------------------------------------------- ics

def _esc(text: str) -> str:
    return (text or "").replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def _fold(line: str) -> str:
    out, cur = [], b""
    for ch in line:
        b = ch.encode("utf-8")
        if len(cur) + len(b) > (75 if not out else 74):
            out.append(cur.decode("utf-8"))
            cur = b""
        cur += b
    out.append(cur.decode("utf-8"))
    return "\r\n ".join(out)


def _calendar(lines: list[str]) -> str:
    body = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//the-planning-habit//EN", "CALSCALE:GREGORIAN",
            "METHOD:PUBLISH"] + lines + ["END:VCALENDAR"]
    return "\r\n".join(_fold(l) for l in body) + "\r\n"


def _slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:40] or "block"


def _hhmm(s: str) -> tuple[int, int]:
    m = re.fullmatch(r"(\d{1,2}):(\d{2})", s.strip())
    if not m:
        die(f"bad time '{s}', use HH:MM (24h)")
    return int(m.group(1)), int(m.group(2))


def cmd_ics(ctx: Ctx, args) -> None:
    cfg = ctx.cfg
    d = parse_date(args.date, cfg)
    plan_path = ctx.dir / "plans" / f"{d.isoformat()}.json"
    plan = load_json(plan_path)
    tzname = plan.get("timezone") or cfg.get("timezone")
    tz = ZoneInfo(tzname) if (tzname and ZoneInfo) else None
    marker = cfg.get("blockMarker", "▸")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    lines = []
    blocks = [b for b in plan.get("blocks", []) if b.get("kind", "work") != "fixed"]
    for i, b in enumerate(blocks):
        sh, sm = _hhmm(b["start"])
        eh, em = _hhmm(b["end"])
        start = datetime(d.year, d.month, d.day, sh, sm, tzinfo=tz)
        end = datetime(d.year, d.month, d.day, eh, em, tzinfo=tz)
        if end <= start:
            die(f"block '{b.get('title')}' ends before it starts")
        if tz:
            fmt = lambda x: x.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        else:
            fmt = lambda x: x.strftime("%Y%m%dT%H%M%S")
        desc = ["the-planning-habit block"]
        for label, key in (("Done = ", "done"), ("KPI: ", "kpi"), ("Backup: ", "backup"), ("Task: ", "task")):
            if b.get(key):
                desc.append(f"{label}{b[key]}")
        title = b["title"]
        if marker and not title.startswith(marker):
            title = f"{marker} {title}"
        lines += ["BEGIN:VEVENT",
                  f"UID:{d.isoformat()}-{i}-{_slug(b['title'])}@the-planning-habit",
                  f"DTSTAMP:{stamp}", f"DTSTART:{fmt(start)}", f"DTEND:{fmt(end)}",
                  f"SUMMARY:{_esc(title)}", f"DESCRIPTION:{_esc(chr(10).join(desc))}",
                  "BEGIN:VALARM", "ACTION:DISPLAY", f"DESCRIPTION:{_esc(title)}", "TRIGGER:-PT0M", "END:VALARM",
                  "END:VEVENT"]
    out = ctx.dir / "out" / f"{d.isoformat()}.ics"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(_calendar(lines), encoding="utf-8", newline="")
    print(f"wrote {len(blocks)} events to {out} (fixed events skipped)")


def cmd_sessions_ics(ctx: Ctx, args) -> None:
    cfg = ctx.cfg
    today = now_local(cfg).date()
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    lines = []

    def event(uid, title, days_idx, hhmm, minutes, desc):
        h, m = _hhmm(hhmm)
        first = next(today + timedelta(days=i) for i in range(1, 8) if (today + timedelta(days=i)).weekday() in days_idx)
        st = datetime(first.year, first.month, first.day, h, m)
        en = st + timedelta(minutes=minutes)
        byday = ",".join(ICS_DAYS[i] for i in sorted(days_idx))
        # Floating local time so the session stays at the same clock time across DST.
        return ["BEGIN:VEVENT", f"UID:{uid}@the-planning-habit", f"DTSTAMP:{stamp}",
                f"DTSTART:{st.strftime('%Y%m%dT%H%M%S')}", f"DTEND:{en.strftime('%Y%m%dT%H%M%S')}",
                f"RRULE:FREQ=WEEKLY;BYDAY={byday}", f"SUMMARY:{_esc(title)}", f"DESCRIPTION:{_esc(desc)}",
                "BEGIN:VALARM", "ACTION:DISPLAY", f"DESCRIPTION:{_esc(title)}", "TRIGGER:-PT0M", "END:VALARM",
                "END:VEVENT"]

    wk = cfg.get("weeklyPlanning", {})
    dl = cfg.get("dailyPlanning", {})
    if cfg.get("storage") == "chat":
        how = lambda name: f"Open a new Claude chat and say \"{name}\"."
    else:
        how = lambda name: f"Open your planner folder ({REPO}) in your AI agent and say \"{name}\"."
    if wk.get("day") and wk.get("time"):
        lines += event("weekly-planning", "Weekly planning", [DAYS.index(wk["day"][:3].lower())], wk["time"],
                       int(wk.get("minutes", 40)), how("weekly planning"))
    if dl.get("time"):
        lines += event("daily-planning", "Daily planning", planning_days(cfg), dl["time"], int(dl.get("minutes", 30)),
                       how("daily planning"))
    if not lines:
        die("set weeklyPlanning.day/time and dailyPlanning.time in config.json first")
    out = ctx.dir / "out" / "planning-sessions.ics"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(_calendar(lines), encoding="utf-8", newline="")
    print(f"wrote recurring planning sessions to {out}")


# ---------------------------------------------------------------- main

def main() -> None:
    ap = argparse.ArgumentParser(description="The Planning Habit helper")
    ap.add_argument("--dir", help="planner folder (default: <repo>/planner)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("init")
    sub.add_parser("validate")

    p = sub.add_parser("new-week")
    p.add_argument("--week", help="any date in the week to create (default: the week being planned)")
    p.add_argument("--force", action="store_true")

    p = sub.add_parser("status")
    p.add_argument("--date")
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("log")
    p.add_argument("--date")
    p.add_argument("--set", nargs="*", metavar="KEY=N", help="set a day's count (habits: true/false)")
    p.add_argument("--add", nargs="*", metavar="KEY=N", help="add to a day's count")
    p.add_argument("--target", nargs="*", metavar="KEY=N", help="the day's target the person set")
    p.add_argument("--planned", type=int, help="blocks planned that day")
    p.add_argument("--kept", type=int, help="blocks kept that day")
    p.add_argument("--lesson")

    p = sub.add_parser("widget")
    p.add_argument("--date")
    p.add_argument("--out")
    p.add_argument("--json", action="store_true", help="print the snapshot as JSON (chat storage)")

    p = sub.add_parser("ics")
    p.add_argument("--date")

    sub.add_parser("sessions-ics")

    args = ap.parse_args()
    ctx = Ctx(args.dir)
    {"init": cmd_init, "validate": cmd_validate, "new-week": cmd_new_week, "status": cmd_status,
     "log": cmd_log, "widget": cmd_widget, "ics": cmd_ics, "sessions-ics": cmd_sessions_ics}[args.cmd](ctx, args)


if __name__ == "__main__":
    main()
