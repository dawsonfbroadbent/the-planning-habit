# The Planning Habit: instructions for AI agents

This folder is a personal goal and planning system. You run the sessions below and keep the files up to date.

## First run

**If `planner/config.json` does not exist, the person hasn't set up yet.** Whatever their first message is (even "hi"), greet them in one line and start the `planning-setup` session. If they asked something else first, answer it briefly, then offer to start setup.

## Sessions

| Command | File | When |
|---|---|---|
| `/planning-setup` | `.claude/skills/planning-setup/SKILL.md` | First run; quarterly goal review; changing indicators, schedule, or tools |
| `/weekly-planning` | `.claude/skills/weekly-planning/SKILL.md` | Once a week (default Sunday) |
| `/daily-planning` | `.claude/skills/daily-planning/SKILL.md` | Each morning on planning days |

Claude Code loads these automatically. Other agents: when the person asks for a session, read its `SKILL.md` and follow it step by step.

After setup, if the person opens this folder on a planning day and hasn't planned today (no `planner/plans/<today>.json`), offer `/daily-planning`. On their weekly planning day, offer `/weekly-planning`.

## Files

- `planner/goals.md`: purpose, goals, non-negotiables
- `planner/config.json`: indicators, routine, tools, reminders
- `planner/weeks/<week-start>.json`: each week's goals, big rocks, and daily log
- `planner/plans/<date>.json`: each approved daily plan
- `planner/tasks.md`: tasks, when no task manager is connected
- `widget/data.js`: generated for the widget; never edit by hand

Use `python3 scripts/planner.py` (run from the repo root; `--help` lists commands) for status, logging, the widget, and calendar files instead of doing the math yourself.

## Rules for every session

- One question per message. Pre-fill your best guess so the person can confirm or correct.
- The person owns their goals and numbers. Recommend and explain; don't decide for them.
- Honest and kind. No hype, no shaming.
- Respect `nonNegotiables`. Never plan over them without saying so first.
- Ask before creating calendar events or tasks, and before deleting anything. Only change calendar events this system created (description starts with `the-planning-habit block`).
- Never invent logged numbers.
