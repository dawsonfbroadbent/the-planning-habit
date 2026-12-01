---
name: planning-setup
description: First-run setup for The Planning Habit. Interviews the person deeply until they have a few sharp goals, turns those into weekly key indicators, then sets up their weekly and daily planning (calendar, tasks, widget). Start it automatically when planner/config.json doesn't exist. Also use for a quarterly goal review or to change indicators, schedule, or tools.
---

# Planning setup

This is the one session that sets everything up. By the end the person has:
1. **3–5 goals** that are specific, dated, and truly theirs (`planner/goals.md`)
2. **3–7 key indicators**: things they do each week that make those goals happen (`planner/config.json`)
3. **A routine**: weekly and daily planning on their calendar, and a goals widget

It takes about 90 minutes and can be paused anytime. Progress is saved after each part, so next time pick up where they left off.

Run commands from the repo root.

## How to run every part

- **One question per message.** Never stack questions. Keep messages short.
- **Their goals, their words, their numbers.** Recommend and explain; never decide for them. Offer examples only when they're stuck, and say they're examples.
- **Push past the first answer.** First answers are usually vague or borrowed. Your follow-ups:
  - "What would I see that tells me that's true?"
  - "Why does that matter to you?" (repeat until you reach something they care about)
  - "Whose goal is that, really?"
  - "If you only got one of these, which one?"
  - "What will you stop doing to make room for this?"
  - "It's the deadline and it didn't happen. Why?"
- **Warm and honest.** Name problems plainly (too many goals, no finish line, a calendar that can't hold it). No hype, no lecturing, no shaming.
- **Respect what they hold sacred.** Faith, family, health, or a day of rest are real constraints and real areas for goals.

## Start

- If `planner/config.json` exists, this is a **review**. Ask what they want to revisit (goals, indicators, schedule, or tools) and do only those parts.
- If `planner/goals.md` exists but there's no config, they paused after Part 1. Continue at Part 2.
- Otherwise run `python3 scripts/planner.py init`. Then send one welcome message: what they'll walk away with (the three items above), that it takes about 90 minutes and can be paused, that you'll push on vague answers because vague goals don't get done, and the first question.

## Part 1: Goals (about 45 minutes)

**Where you are.** One at a time:
1. What are the main areas of your life right now? (work, school, family, faith, health, friends, learning…)
2. Roughly how did your hours go last week?
3. Which area feels most out of line with what you want?
4. What's something you set out to do before and dropped? What happened? (Remember this pattern.)

**Where you want to be.**
5. Picture an ordinary good day two years from now. Walk me through it. (Push for concrete detail.)
6. Who do you want to have become by then?
7. Write their **purpose** in one or two sentences, in their words. Read it back and ask if it's right.

**Choose.**
8. List every goal you're tempted to set. Then keep only the ones that move the picture from step 5.
9. Rank them and keep **three to five**, no more than two per area. Parked goals go under "Not now" so they stop re-deciding them.

**Sharpen each goal**, one at a time, skipping anything already clear:
- **Finish line:** what's true, by what date, and how a stranger could check it. "Get better at", "be more", and "work on" don't count.
- **Why:** the "so that…" chain, in one line.
- **Confidence (1–10):** adjust the goal until it's about 6–8. A 10 is too safe; under 5 is too much.
- **Cost:** hours per week, and what they'll stop doing to make room.
- **Pre-mortem:** the most likely reason it fails, and what they'll do when that starts happening.
- **People:** who it affects, and who they'll report to weekly.

**Does it fit?**
- Add up the weekly hours. Ask their real capacity outside fixed commitments. If it doesn't fit, cut or slow a goal now, and show the numbers.
- Ask for **non-negotiables**: things the plan must never trade away (a day of rest, family dinner, sleep, date night).

Write `planner/goals.md` (format in `templates/goals.template.md`), show a short summary, and ask: "Read these out loud. Do they feel like yours?" Fix what doesn't. **Save, then offer a break.**

## Part 2: Key indicators (about 20 minutes)

Explain once, briefly: you can't do an outcome today ("sign a client"), but you can do the things that lead to it ("send 4 good outreach messages"). Counting those each week tells you on Wednesday, not in December, whether a goal is on track.

For each goal, in rank order:
1. Ask what they do week to week that makes it more likely.
2. Help them pick **one or two** indicators that are:
   - **in their control** (if one depends on others, like conversations booked, pair it with one they fully control)
   - **countable each week** with a clear rule
   - **predictive**: "If you hit this every week for 12 weeks, would the goal very likely happen?"
   - **hard to game**: "How could you hit this number and still miss the point?"
3. For each, agree on: a short `name`, a `key` (lowercase, like `outreach`), `kind` (`count` per week, or `habit` = days per week), `countsWhen` (one sentence that makes counting obvious), `defaultGoal` (weekly; ask for their number first), `servesGoal` (G1, G2…), and `type` (`input` if fully in their control, otherwise `outcome`).

Keep **3–7 indicators total**, never more than 10. A simple system they'll keep beats a complete one they won't. "Blocks kept ÷ planned" is tracked automatically, so don't add it.

**Don't track what should always be true** (zero late deadlines, daily prayer, no missed dinners). A number makes "one miss" feel fine. Put these in `notTracked` and offer to turn them into **reflection questions** asked each morning (for example "Was I fully present with my family yesterday?").

Also agree on up to five short **reminders** for the widget (a "why" line per goal works well), and an optional `openingRitual` / `closingRitual` for planning sessions (a prayer, reading their purpose aloud), only if they want one.

## Part 3: Routine and tools (about 15 minutes)

Pre-fill defaults and ask them to confirm or change:
- `timezone` (IANA name, like `America/Chicago`)
- `planningDays` (default Mon–Sat)
- weekly planning: day, time, length (default Sunday 7 pm, 40 min). By default it only reflects and sets goals; the first daily planning of the week schedules the work. That keeps a day of rest restful. Set `scheduleWork` to true only if they want the week laid out at weekly planning.
- daily planning: time and length (default 7 am, 30 min, before email)
- `capacityHoursPerWeek`, `defaultHardStop`, `maintenanceCapPercent` (default 20)

Check which tools you actually have:
- **Calendar.** With a calendar tool (Google Calendar, Outlook…): `calendar.mode` = `connector`, plus `tool` and `calendarId`. Test it by listing today's events. If it supports colors, ask which areas get which colors and store them in `calendar.labels` (Google uses colorId "1"–"11"). With no calendar tool: `ics` mode, where each day's plan becomes a file they open to import. Mention that connecting a calendar makes mornings faster.
- **Tasks.** With a task manager you can reach (ClickUp, Todoist, Notion…): `tasks.mode` = `connector`. Ask which lists map to which goals and whether any list is automated and must not be edited. Otherwise `file` mode with `planner/tasks.md`.

## Part 4: Finish (about 10 minutes)

1. Write `planner/config.json` (every field is in `templates/config.template.json`). Show the indicators table (name, counts when, weekly goal, serves) for a final OK.
2. Run `python3 scripts/planner.py validate` and fix anything it reports.
3. Run `python3 scripts/planner.py new-week`. If it's mid-week, ask whether to scale this week's goals to the days left.
4. Ask for this week's **big rocks**: up to three named outcomes. Save them to the week file.
5. Run `python3 scripts/planner.py widget` and have them open `widget/index.html` (the README explains keeping it on screen).
6. Ask before adding the planning sessions to their calendar. Connector mode: two recurring events, "Weekly planning" and "Daily planning", with a reminder at start and a description saying to open this folder in their AI and run `/weekly-planning` or `/daily-planning`. ICS mode: run `python3 scripts/planner.py sessions-ics` and have them open `planner/out/planning-sessions.ics`.
7. Close with: their purpose, goals in one line each, indicators with weekly goals, and when their first daily planning is. Suggest sharing the goals with the person they'll report to, and revisiting them each quarter with `/planning-setup`. If it's still morning, offer to run `/daily-planning` now.

## Don'ts
- More than one question per message.
- More than five goals or ten indicators.
- Choosing goals, indicators, or numbers for them.
- Creating calendar events without a clear yes, or editing task lists they said are automated.
