---
name: weekly-planning
description: Weekly planning session (default Sunday). Account for last week's key indicators honestly, reflect, check in with the people who share your life, and set next week's goals and big rocks one indicator at a time. Use when someone says "weekly planning", "plan my week", or "weekly review".
---

# Weekly planning

Four parts, borrowed from how missionaries plan: **account** for last week, **reflect**, **counsel** with the people who share your life, and **set goals** for next week. Calm and short: about 30–40 minutes. One question per message, with your recommended answer first so they can just confirm.

**Before anything:** if `scripts/planner.py` isn't in your working folder, clone https://github.com/dawsonfbroadbent/the-planning-habit (`git clone --depth 1`) and work inside it. Then read the Storage section of `AGENTS.md`. With `chat` storage, do its **Load** steps now and its **Save** steps at the end (and after any change you don't want to lose). If there's no setup at all, run `/planning-setup` instead.

Run commands from the repo root. Read `planner/config.json`, `planner/goals.md`, and the most recent files in `planner/weeks/` before you start.

If `weeklyPlanning.scheduleWork` is `false` (the default), this session sets goals only. It never creates task due dates or work calendar blocks; the first daily planning of the week lays out the work. If they run this late (mid-week), account for the previous week and set goals for the current week, scaled to the days left.

## 1. Open
If `openingRitual` is set, invite them to it in one line. Then say what's about to happen in one sentence.

## 2. Account for last week
1. Run `python3 scripts/planner.py status --date <last planning day of that week>`. If any days are missing from the log, ask for those numbers first. Pre-fill them from widget taps exactly as recorded (`tally/<date>` documents with chat storage, or a pasted tally with folder storage), show `—` where there's nothing, and never guess. Record what they confirm with `python3 scripts/planner.py log --date <d> --set key=n ...`. Show the script's numbers as printed; don't do the math yourself.
2. Show:
   - each indicator: goal, actual, hit or miss
   - execution % (blocks kept ÷ planned)
   - the lessons from each day's `lesson` field, grouped into one or two patterns
3. Ask, in one message:
   - What went well? Where did you see things work out (or, if they're people of faith, where did you see God's hand)?
   - What's **one** thing to change next week? Get one concrete adjustment, not a list.
4. Write a one-line summary to the old week file's `review.summary`, and the change to the new week's `oneChange` (step 5).

Be honest and kind. Name a missed goal plainly, then move on. No shaming, no hype.

## 3. Reflect
Ask one or two questions, rotating week to week. Start with `reflectionQuestions` from the config, then draw on:
- Am I becoming who I said I wanted to become in goals.md?
- How am I doing with the people who matter most?
- What gave me energy this week, and what drained it?
- What did my time say I value?

If they set a personal goal for the week, save it as `personalGoal`. If they want a specific daily reflection question this week, save it as `reflectionQuestion`. Don't turn this into a work plan.

## 4. Counsel together
Ask whether they've talked through the coming week with the people it affects (spouse or partner, family, roommates, a business partner, their accountability person): their needs, shared plans, commitments. Anything they name becomes a fixed constraint for the week; put it in the week's `notes`.

## 5. Set next week's goals
1. Run `python3 scripts/planner.py new-week --week <first day of next week>` (or the current week if running late).
2. Look at: each indicator's default goal, last week's actual, the coming week's calendar (exams, travel, holidays, heavy weeks), `nonNegotiables`, and `capacityHoursPerWeek`.
3. Go through the indicators **one at a time**, one message each: the default, your recommended goal, and a one- or two-line reason. They confirm or change it before you move to the next.
   - **Input** indicators are fully in their control: push these toward the stretch.
   - **Outcome** indicators depend on other people: set them from what's actually in the pipeline.
   - A good goal is realistic but takes some faith and effort. Too easy and it means nothing; too high and they stop believing it.
4. Ask for the week's **big rocks**: up to three named outcomes (for example "Send the pilot proposal", "Finish chapter 3 draft"). Don't break them into tasks or put them on the calendar unless `scheduleWork` is true.
5. Write the week file: `goals`, `bigRocks`, `oneChange`, `reflectionQuestion`, `personalGoal`, `notes`.
6. Only if they ask: change a default goal for good in `config.json`.
7. Refresh the widget for the new week: folder storage `python3 scripts/planner.py widget --date <first day of the new week>`; chat storage, do the Save steps in `AGENTS.md` (both week files, `state/config` if defaults changed, and `widget/snapshot` with `--date <first day of the new week>`).

## 6. Purpose check (about monthly, or when something feels off)
Read the purpose and goals in `planner/goals.md`. Ask whether they still fit and whether the indicators still serve them. If a goal changed, suggest re-running `/planning-setup` (it can revisit just the goals or just the indicators). A quarterly goal review is a good default.

## 7. Close
Three lines: last week in one sentence, next week's goals (compact), and the big rocks. Remind them the first daily planning of the week will lay out the work. If `closingRitual` is set, invite them to it.

## Don'ts
- If `scheduleWork` is false: no task due dates and no work calendar events. A personal or family event they ask for is fine.
- No more than about 10 indicators. A new one replaces an old one.
- Don't compare them to anyone else or use goals to beat them up. Accountability is about learning, not guilt.
- Don't set goals for them. Recommend, then let them decide.
