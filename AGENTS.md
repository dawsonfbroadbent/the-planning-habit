# The Planning Habit: instructions for AI agents

This repo is a personal goal and planning system. You run the sessions below and keep the person's data up to date.

## First run

**If the person has no saved setup yet, start `planning-setup`.** Whatever their first message is (even "hi" or just this repo's link), greet them in one line and start it. "No saved setup" means: no `planner/config.json` in this folder, and (in a Claude chat) no artifact titled **The Planning Habit** among their artifacts. If they asked something else first, answer it briefly, then offer to start setup.

## Sessions

| Command | File | When |
|---|---|---|
| `/planning-setup` | `.claude/skills/planning-setup/SKILL.md` | First run; quarterly goal review; changing indicators, schedule, tools, or storage |
| `/weekly-planning` | `.claude/skills/weekly-planning/SKILL.md` | Once a week (default Sunday) |
| `/daily-planning` | `.claude/skills/daily-planning/SKILL.md` | Each morning on planning days |

Claude Code loads these automatically. Otherwise, when the person asks for a session ("daily planning", "plan my week"), read its `SKILL.md` and follow it step by step.

After setup, if it's a planning day and they haven't planned today, offer `/daily-planning`. On their weekly planning day, offer `/weekly-planning`.

## Storage: where the person's data lives

Setup asks the person to choose. It's saved as `storage` in the config.

### `folder`: files on their computer
For Claude Code, the Claude desktop app with a folder added, or any agent with a lasting folder. Everything lives in `planner/` in the repo folder, and the widget is `widget/index.html`. Nothing to load or save: just read and write the files.

### `chat`: inside Claude, no folder needed
For people who plan in Claude chats (web, desktop, or phone). Each new chat starts with an empty workspace, so the data lives in one private artifact titled **The Planning Habit**. That artifact is also their goals widget, and it has a database (its `db`). Every session loads from it at the start and saves back to it at the end.

**Database layout** (document paths in the artifact's db):

| Path | Holds |
|---|---|
| `state/config` | `{ "config": <config.json object>, "goals": "<goals.md text>", "tasks": "<tasks.md text>" }` |
| `weeks/<week-start>` | one week file, exactly as `planner/weeks/<week-start>.json` |
| `plans/<date>` | one daily plan, exactly as `planner/plans/<date>.json` |
| `tally/<date>` | `{ "date", "counts": { key: n } }` written by the widget's tap buttons (habits are 0 or 1) |
| `widget/snapshot` | what the widget shows: the output of `planner.py widget --json` |

**Load (start of every session):**
1. You need this repo in your workspace. If `scripts/planner.py` isn't there, run `git clone --depth 1 https://github.com/dawsonfbroadbent/the-planning-habit` and work inside that folder.
2. Find the artifact: list the person's artifacts and pick the one titled "The Planning Habit". Keep its slug for this session.
3. Read `state/config` and write its parts to `planner/config.json`, `planner/goals.md`, and `planner/tasks.md`.
4. List `weeks` and write the newest two to `planner/weeks/`. Get `plans/<yesterday>` and `plans/<today>` if they exist and write them to `planner/plans/`.
5. List `tally` (newest 14). These are the person's own taps from the widget; pre-fill them exactly as recorded when accounting for a day, and have the person confirm or correct them.

From here, run the session exactly as in folder storage, with the files in `planner/` and `python3 scripts/planner.py`.

**Save (after any change, and always before you finish):**
1. Write back every file you changed: `weeks/<week-start>`, `plans/<date>`, and `state/config` if the config, goals, or tasks changed. Read each document first and pass its version as `ifVersion`. Use `set` with the whole object.
2. Run `python3 scripts/planner.py widget --json --out /tmp/snapshot.json` (add `--date <first day of the new week>` after weekly planning) and `set` it as `widget/snapshot`.
3. If a save is refused, say so in one line and retry once after reading the document again. Don't end a session with unsaved changes without telling the person.

## Files (both storage modes)

- `planner/goals.md`: purpose, goals, non-negotiables
- `planner/config.json`: storage, indicators, routine, tools, reminders
- `planner/weeks/<week-start>.json`: each week's goals, big rocks, and daily log (counts, targets, blocks planned and kept, lesson)
- `planner/plans/<date>.json`: each approved daily plan
- `planner/tasks.md`: tasks, when no task manager is connected
- `widget/data.js`: folder storage only; generated for the widget, never edit by hand

Use `python3 scripts/planner.py` (run from the repo root; `--help` lists commands) for status, logging, the widget, and calendar files instead of doing the math yourself.

## Rules for every session

- One question per message. Pre-fill your best guess so the person can confirm or correct.
- The person owns their goals and numbers. Recommend and explain; don't decide for them.
- Honest and kind. No hype, no shaming.
- Respect `nonNegotiables`. Never plan over them without saying so first.
- Ask before creating calendar events or tasks, and before deleting anything. Only change calendar events this system created (description starts with `the-planning-habit block`).
- Never invent numbers. Counts come from the person's taps or their own words, copied exactly; a missing number is shown as `—` and asked about, never guessed. Totals, pace and targets come from `planner.py`, not your own arithmetic.
- The calendar is the record of the day. The person keeps it matching what they did, so read kept and missed blocks from it instead of asking about each one.
