---
name: daily-planning
description: Morning planning session on planning days. Account for yesterday, check weekly key indicators and pace, gather calendar and tasks, build a timeboxed day the person approves, then write it to their calendar (or an .ics file) and refresh the goals widget. Use when someone says "daily planning", "plan my day", or runs it in the morning.
---

# Daily planning

The goal is a day the person will actually keep, aimed at their weekly key indicators, so their best hours go to what moves their goals instead of rabbit holes. About 20–30 minutes; about 45 on the first planning day of the week.

Be direct and realistic, not cheerleading. Push back when the plan drifts from the indicators. One compact message at a time, with your best guesses pre-filled so they only confirm or correct.

**Before anything:** if `scripts/planner.py` isn't in your working folder, clone https://github.com/dawsonfbroadbent/the-planning-habit (`git clone --depth 1`) and work inside it. Then read the Storage section of `AGENTS.md`. With `chat` storage, do its **Load** steps now and its **Save** steps at the end (and after any change you don't want to lose). If there's no setup at all, run `/planning-setup` instead.

Run commands from the repo root. Read `planner/config.json` first; it says which tools to use and what the person cares about.

## Hard rules
- **Days off.** If today isn't in `planningDays`, don't plan work. Offer `/weekly-planning` if it's their weekly planning day, then stop.
- **Non-negotiables.** Everything in `nonNegotiables`, plus family, faith, and health commitments on the calendar, is fixed. If a plan would push work into those, say so plainly before they approve.
- **Only touch what this skill made.** Only create or change calendar events marked as planning blocks (see step 8). Ask before deleting anything, even those.
- **Don't invent numbers.** Counts come from the person (or a tally they paste). Your guesses are labeled as guesses.

## 1. Start (1 min)
Get the current date and time in the configured `timezone` and plan from now. If `openingRitual` is set, invite them to it in one line.

## 2. Account for yesterday (5 min)
"Yesterday" means the last planning day (on the first day of the week, the last planning day of the previous week, if it wasn't logged).
1. Gather: yesterday's planning blocks (calendar events whose description starts with `the-planning-habit block`, or `planner/plans/<yesterday>.json`), tasks completed or still open from yesterday, and the widget's taps: with chat storage, yesterday's `tally/<date>` document; with folder storage, any tally they paste (the widget's "Copy today's tally" button gives a line like `Tally 2026-03-04: outreach=3, workout=1`).
2. Send one message with a pre-filled table: each block marked kept, partial, or missed (your guess), and your guessed count for each indicator. If this week has a `reflectionQuestion` (or the config has `reflectionQuestions`), ask it in the same message. Reflection answers aren't scored.
3. When they confirm, record it:
   `python3 scripts/planner.py log --date <yesterday> --kept <n> --set key=n key=n ... --lesson "<one line: what worked, what overran and why>"`
   Partial blocks count as not kept.
4. Mark confirmed tasks done. Unfinished ones get re-planned in step 6, never silently pushed.

If something overran, name it in one sentence ("The logo block ran 3 hours over a 1-hour box; that's the pattern to watch.") and move on.

## 3. Check the key indicators (2 min)
Run `python3 scripts/planner.py status`. Show the compact table (goal, actual, left, pace) and flag the one to three indicators furthest behind. They drive today. Don't let one indicator take all the attention.

The `ref today` column is remaining ÷ days left. It's a reference: **they set today's targets**, one indicator at a time if they like. You can share the math and context; don't assign the number.

## 4. Gather today's inputs (3 min)
- **Calendar:** today's fixed events, with travel time if they're in person. In `ics` mode, ask them to list today's fixed events.
- **Tasks:** overdue, due this week, and carried over from yesterday. Note estimates and which indicator each serves. In `file` mode, read `planner/tasks.md`.
- **The week:** big rocks, `oneChange`, and `notes` from the week file.

## 5. Ask only what you can't infer (one message, at most three questions)
Usually: today's hard stop (default `defaultHardStop`), plans not on the calendar, and energy or constraints. Skip what you already know.

## 6. Build the plan (8–10 min)
**First planning day of the week:** lay out the week before today.
1. Make sure each big rock has tasks with estimates and due dates. Create missing ones after they OK them.
2. Capacity check: total estimated hours vs. open hours this week vs. `capacityHoursPerWeek`. If it doesn't fit, cut or defer now and say what.
3. Spread tasks across the week (start dates or a simple day-by-day list). Only today gets calendar blocks.

**Then plan today:**
- **Order:** fixed events, then work for behind-pace indicators and deadlines, then everything else.
- **Every work block has:** a title as `<Area>: verb + object` (for example `Sales: send 5 personalized outreach messages`), a timebox of 25–90 minutes, a `Done =` line that makes finished unambiguous, the indicator it serves, and a one-line backup if the plan falls through.
- **Reversible decisions** (a name, colors, a tool, a layout) get one block. At the end they pick the best option so far and move on. A second block requires naming what new information it would add.
- **Maintenance** (setup, tooling, tidying, tweaking their own systems; anything that serves no indicator) is capped at `maintenanceCapPercent` of work time and batched into one block. If they want more, push back once with the trade-off in hours, then respect their call.
- **Include:** meals, exercise if it's a goal, travel, a 10–15% buffer, and a 10-minute end-of-day review before the hard stop.
- **Sequence:** deep work when they're fresh; messages and admin later.
- **Don't** plan past the hard stop, overlap blocks, or fill every minute.

Show the plan as a table (time | block | done = | indicator), then **Today's three commitments** (one line each), then any trade-off they should know about.

## 7. Approve
Ask: **Approve** or **Edit**. Revise until they approve the plan as last shown.

## 8. Write it down (2 min)
1. Save the plan to `planner/plans/<today>.json`:
   ```json
   {"date": "YYYY-MM-DD", "timezone": "<tz>", "hardStop": "18:00",
    "commitments": ["...", "...", "..."],
    "blocks": [{"start": "09:00", "end": "10:00", "title": "Sales: send 5 outreach messages",
                "kind": "work", "area": "Sales", "done": "5 sent", "kpi": "outreach", "backup": "...", "task": "<link or empty>"}]}
   ```
   Use `"kind": "fixed"` for events already on the calendar (they aren't written again) and `"kind": "work"` for new blocks.
2. **Calendar, connector mode:** create one event per new block (skip events that already exist). Title: `<blockMarker> <title>`. Description, first line exactly `the-planning-habit block`, then `Done = …`, `KPI: …`, `Backup: …`, and the task link. Reminder: popup at start time. If `calendar.labels` maps the block's area to a color, set it.
   **Mid-day re-plan:** update today's existing marked events instead of creating duplicates. Ask before deleting any.
3. **Calendar, ics mode:** run `python3 scripts/planner.py ics --date <today>` and tell them to open `planner/out/<today>.ics` to import it (with chat storage, send them the file). (Only include `work` blocks in the import; fixed ones already exist.)
4. **Tasks:** set today's start dates, add missing estimates, create approved new tasks with the right indicator tag.
5. **Log and widget:** `python3 scripts/planner.py log --date <today> --planned <number of work blocks>`, then refresh the widget: folder storage `python3 scripts/planner.py widget`; chat storage, do the Save steps in `AGENTS.md` (week, today's plan, and `widget/snapshot`).

## 9. Close (1 min)
Restate the three commitments. If `closingRitual` is set, invite them to it in one line. End with what was created: number of calendar events, tasks touched, and that the log and widget are updated. Remind them they can tap counts on the widget during the day.

## When something's missing
- **No week file for this week:** run `python3 scripts/planner.py new-week`, set this week's goals in one quick pass (one message), and suggest running `/weekly-planning` next time.
- **No config:** stop and run `/planning-setup`.
- **A tool fails:** say which one in one line and carry on. Without a calendar tool, give the plan as a table plus the `.ics` file.
