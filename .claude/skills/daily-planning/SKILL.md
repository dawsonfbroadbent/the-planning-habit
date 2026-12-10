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
- **Never invent numbers.** Counts come from the person's own record: widget taps (a `tally/<date>` document, or a tally line they paste) or what they tell you. Copy them exactly. Where a number is missing, show `—` and ask; don't guess, estimate, or count it up yourself. Every computed number (totals, pace, what's left, reference targets, execution %) comes from `python3 scripts/planner.py status`, never from your own arithmetic.

## 1. Start (1 min)
Get the current date and time in the configured `timezone` and plan from now. If `openingRitual` is set, invite them to it in one line.

## 2. Account for yesterday (5 min)
This is the accountability step: honest and positive. "Yesterday" means the last planning day (on the first day of the week, the last planning day of the previous week, if it wasn't logged).

1. **Gather:** yesterday's planning blocks (calendar events whose description starts with `the-planning-habit block`, and `planner/plans/<yesterday>.json` for what was planned), tasks completed or still open from yesterday, and the widget's taps: with chat storage, yesterday's `tally/<date>` document; with folder storage, any tally they paste (the widget's "Copy today's tally" button gives a line like `Tally 2026-03-04: outreach=3, workout=1`).
2. **Mark the blocks from the calendar, not from guesses.** The routine asks the person to keep their calendar honest: move or shorten a block to match what they really did, and delete a block they skipped. So in `connector` mode, compare the plan with what's still on the calendar:
   - A planning block that's still there was **kept**, even if it was moved or shortened.
   - A planning block that's gone was **missed**, unless it was an **upgrade**: its `Done =` was already met in another block (for example, the draft was finished in part 1, so part 2 was deleted). An upgrade counts as kept. Use completed tasks and the other blocks to tell the two apart.
   - Ask only when you can't tell whether a deleted block was an upgrade.

   In `ics` mode you can't see the calendar, so list yesterday's blocks and ask which ones they skipped (everything else counts as kept).
3. **Send one message** with each block marked kept or missed (noting upgrades), and each indicator's count from the taps exactly as recorded (`—` where there's nothing, with a question). If this week has a `reflectionQuestion` (or the config has `reflectionQuestions`), ask it in the same message. Reflection answers aren't scored. They confirm or correct in one reply.
4. **Record it:**
   `python3 scripts/planner.py log --date <yesterday> --kept <n> --set key=n key=n ... --lesson "<one line: what worked, what overran and why>"`
   In `connector` mode, record `--kept` from the calendar right away and fix it if they correct you. Only `--set` counts they confirmed or corrected; never overwrite a tapped number they didn't change. If they correct an earlier day, log that day the same way.
5. Mark confirmed tasks done. Unfinished ones get re-planned in step 6, never silently pushed.

If something overran, name it in one sentence ("The logo block ran 3 hours over a 1-hour box; that's the pattern to watch.") and move on.

## 3. Check the key indicators (2 min)
Run `python3 scripts/planner.py status` after yesterday is logged, and show its table as printed. The pace column: `behind` (below yesterday's pace), `close` (needs today's share), `on pace`, `done`. Flag the one to three indicators that are `behind` with the most left. They drive today. Don't let one indicator take all the attention.

The `ref today` column is remaining ÷ days left. It's a reference: **they set today's targets**, one indicator at a time if they like. You can share the reference and context; don't propose or assign the number. Record what they choose: `python3 scripts/planner.py log --date <today> --target key=n key=n ...`.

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
2. **Calendar, connector mode:** create one event per new block (skip events that already exist). Title: `<blockMarker> <title>`. Description, first line exactly `the-planning-habit block`, then `Done = …`, `KPI: …`, `Backup: …`, and the task link. Reminder: popup at start time. If `calendar.labels` maps the block's area to a color, set it; otherwise leave the color unset (the `<Area>:` prefix in the title still shows the area). Don't pick a color that isn't in `calendar.labels`.
   **Mid-day re-plan:** update today's existing marked events instead of creating duplicates. Ask before deleting any.
3. **Calendar, ics mode:** run `python3 scripts/planner.py ics --date <today>` and tell them to open `planner/out/<today>.ics` to import it (with chat storage, send them the file). (Only include `work` blocks in the import; fixed ones already exist.)
4. **Tasks:** set today's start dates, add missing estimates, create approved new tasks with the right indicator tag.
5. **Log and widget:** `python3 scripts/planner.py log --date <today> --planned <number of work blocks> --target key=n ...` (the targets they approved, if not already logged). Run `python3 scripts/planner.py status` once more and check that the target column matches what they approved. Then refresh the widget: folder storage `python3 scripts/planner.py widget`; chat storage, do the Save steps in `AGENTS.md` (week, today's plan, and `widget/snapshot`).

## 9. Close (1 min)
Restate the three commitments. If `closingRitual` is set, invite them to it in one line. End with what was created: number of calendar events, tasks touched, and that the log and widget are updated. Remind them to tap counts on the widget during the day and to keep the calendar matching what they actually do (move or shorten blocks; delete the ones they skip), since tomorrow's accounting reads it.

## When something's missing
- **No week file for this week:** run `python3 scripts/planner.py new-week`, set this week's goals in one quick pass (one message), and suggest running `/weekly-planning` next time.
- **No config:** stop and run `/planning-setup`.
- **A tool fails:** say which one in one line and carry on. Without a calendar tool, give the plan as a table plus the `.ics` file.
