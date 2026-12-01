# The Planning Habit

**Set goals that actually happen. Your AI interviews you, finds the few weekly numbers that predict your goals, and plans every week and day with you.**

![The goals widget](docs/widget.png)

## Get started

1. Copy this repo: click **Use this template** (or fork it), then clone your copy.
   ```bash
   git clone https://github.com/<you>/the-planning-habit.git
   cd the-planning-habit
   ```
2. Open the folder in your AI agent. With [Claude Code](https://claude.com/claude-code):
   ```bash
   claude
   ```
3. Say hi. Setup starts on its own.

Setup takes about 90 minutes and you can pause anytime. You'll come out with:

- **3–5 goals** that are specific, dated, and yours. It asks hard questions one at a time and won't accept "get better at X."
- **3–7 key indicators**: things you do each week that make those goals happen, like "outreach messages sent" or "workouts done."
- **Your routine**: weekly and daily planning on your calendar, and a small goals widget for your desktop.

## Then, every week

| When | Say | What happens (about 30 min) |
|---|---|---|
| Once a week (default Sunday) | `/weekly-planning` | Look honestly at last week, reflect, and set next week's numbers and top three priorities. |
| Each morning | `/daily-planning` | Log yesterday, check if you're on pace, and build a timeboxed day. It goes straight onto your calendar. |

During the day, tap **+** on the widget when you do something you track. Click **Copy today's tally** at night and paste it into the next morning's planning.

## What you need

- An AI agent that can read and write files and run commands. It's built for Claude Code (the sessions load automatically). Other agents can follow `AGENTS.md`.
- Python 3.9+ (`python3 --version` to check). Nothing to install.
- Optional: a calendar your AI can reach (Google Calendar, Outlook). Without one, you get a file each morning that you open to add the day to any calendar.
- Optional: a task manager your AI can reach (ClickUp, Todoist, Notion). Without one, tasks live in a simple list.

## Why it works

- **Track what you control.** You can't "land a client" today. You can send four good messages. Hit the inputs and the outcomes follow.
- **Honest accounting, no guilt.** Each morning you report on yesterday. Misses get named, then you adjust.
- **Every block has a finish line.** "Done = 4 messages sent." Fuzzy blocks eat afternoons.
- **Decisions you can undo get one block.** Then you go with the best option so far.
- **Rest stays rest.** Your non-negotiables (a day off, family dinner, date night) are treated as fixed.

## Keep the widget on screen

Open `widget/index.html` in a small browser window, or pin it to your desktop with an app like Plash or Übersicht (Mac) or Lively Wallpaper (Windows). It refreshes after each planning session.

Want a preview before setting up? Run `python3 scripts/planner.py --dir examples/planner widget --date 2026-12-02` and open the widget.

## Your data

Everything lives in `planner/` on your computer. It's git-ignored, so your goals never end up on GitHub by accident. If your copy is private and you want it backed up, remove `/planner/` and `/widget/data.js` from `.gitignore`.

To change how any session works, edit its Markdown file in `.claude/skills/`.

## Where it comes from

I learned this as a missionary for The Church of Jesus Christ of Latter-day Saints. Every Sunday we planned the week, every morning we planned the day, and we tracked a few key indicators and reported on them honestly. The method comes from chapter 8 of *Preach My Gospel*: goals, plans, key indicators, and accountability. It's the best goal-setting system I've used, so I rebuilt it for anyone with an AI agent.

Built by Dawson Broadbent. MIT License.
