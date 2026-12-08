# RA Duty Scheduler

Each quarter, the duty leads at UC San Diego's Seventh College decide which of 43 Resident Assistants (RAs) works which duty shift. By hand, that took about eight hours of work, spread over multiple weeks.

This tool drafts the schedule in under a minute. It reads the availability form RAs already fill out, follows the duty rules, and keeps the workload fair. It writes a spreadsheet in the layout the duty leads already use. The duty leads review the draft and make the final call.

**Status, December 2026:** The duty leads used the Fall 2026 draft as a starting point and reworked most of it by hand. The Winter 2027 draft is under review by the duty leads.

Built by [Shivam Singhal](https://www.linkedin.com/in/singhal-shivam), a Lead RA at Seventh College. Written in Python with Google's OR-Tools.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="documents/figures/sample-schedule-dark.svg">
  <img src="documents/figures/sample-schedule-light.svg" alt="A finished one-week schedule with names for 11 shifts, and the number of shifts each of eight invented RAs works.">
</picture>

*Output from the one-week demo. These eight RAs are invented. Lead RAs work about half as many shifts by design.*

## The problem

RAs on duty staff the front desk and the game room and walk rounds. A quarter has about 120 to 140 shifts, and each one needs two or four people. That makes about 400 seats to fill.

Every RA has classes, dates they can't work, and days they prefer. The preferences collide.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="documents/figures/problem-dark.svg">
  <img src="documents/figures/problem-light.svg" alt="Eight RAs rank five weekdays. Friday needs four people, but only one RA ranked it first or second. Five other rules apply at the same time.">
</picture>

In this example, Friday needs four people and only one RA ranked it first or second. At least three people will work a day they didn't ask for. The schedule has to choose them fairly and still follow every other rule.

The real version is the same problem with 43 people and a full quarter. In Fall 2026, only three RAs ranked Friday first.

## How it works

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="documents/figures/workflow-dark.svg">
  <img src="documents/figures/workflow-light.svg" alt="RAs fill out a form and duty leads supply the blank schedule and roster. The tool checks the form and stops if answers are missing or unclear. Otherwise it picks people, assigns desks, re-checks the rules, and writes a draft for the duty leads to review, edit, and publish.">
</picture>

1. **Read and check the form.** If someone hasn't submitted or gave two days the same rank, the tool stops and names them. Dates it can't read and written comments are listed for a person to handle.
2. **Pick who works.** A constraint solver chooses the people for every shift in the quarter at once. You give a constraint solver the rules and a way to score an answer, and it searches for the best answer that breaks no rules.
3. **Assign desks and rounds.** The people are already chosen. This step decides who sits where.
4. **Re-check every rule.** A separate checker that shares no logic with the solver reads the finished schedule. If it finds a violation, no file is written.
5. **Write the spreadsheet.** A second tab shows what each RA asked for next to what they got.

### How it chooses

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="documents/figures/priorities-dark.svg">
  <img src="documents/figures/priorities-light.svg" alt="Rules that are never broken come first. Fairness decides among the schedules that pass. Preferences decide among the schedules that are equally fair.">
</picture>

### How it scores a schedule

The solver is CP-SAT, from Google's OR-Tools. It treats the schedule as a set of on/off switches, one for each RA and each shift that RA can work. For Winter 2027, that is up to 5,117 switches (43 RAs times 119 shifts). If an RA can't work a shift, the switch doesn't exist, so the solver can't put them there.

Every schedule that follows the rules gets penalty points. **The lowest score wins.**

| Fairness problem | Points |
|---|---|
| A new RA is short one of their two training shifts | 5,000 |
| The RA furthest from their target count, per shift off | 1,000 |
| The RA with the most uneven weekday and weekend mix, per shift off | 100 |
| An RA works an extra shift in the same week | 3 |
| Any RA is off their target count, per shift | 1 (3 for a Lead RA) |
| Any RA is off their ideal weekday and weekend mix, per shift | 1 |
| An RA is one weekend shift short of the 70% first-or-second-choice minimum | 1 |

Preferences are scored separately. A first choice costs 0 points, a second costs 1, a third costs 2, and so on. The solver lowers the highest total any one RA has, then lowers the total for the group.

Before the two scores are added, the fairness points are multiplied by a number large enough that one fairness point outweighs every preference point in the quarter. Here is a simplified example:

| | Fairness points | Preference points |
|---|---|---|
| **Schedule A:** everyone is on target, and ten shifts go to a second choice | 0 | 10 |
| **Schedule B:** every shift is a first choice, but one RA works one extra shift and another works one fewer | 1,002 | 0 |

Schedule A wins. Nobody gets a lighter load because of what they asked for.

The solver doesn't have to score every possible schedule. It rules out large groups that can't beat the best one it has found. When it reports `OPTIMAL`, it has proved that no schedule scores lower.

## Results

These numbers describe the tool's drafts, not the schedules that were published.

| | Fall 2026 | Winter 2027 (under review) |
|---|---|---|
| Size | 43 RAs, 136 shifts, 440 seats | 43 RAs, 119 shifts, 388 seats |
| Rule violations | 0 | 0 |
| Furthest any RA is from their target number of shifts | 1 shift | 1 shift |
| RAs with the ideal weekday and weekend mix | 40 of 43 | 40 of 43 |
| Weekday shifts on a first or second choice | 88% | 96% |
| Weekend shifts on a first or second choice | Not ranked on the Fall form | 90% |

The two quarters had different forms and different shifts, so the tool is not the only reason the numbers changed.

**What it doesn't do yet:** handle shift swaps, carry shift counts over from one quarter to the next, or run without a command line.

## Try it

You need Python 3.11 or newer.

```
git clone https://github.com/ssinghal732/ra-duty-scheduler
cd ra-duty-scheduler
pip install -r requirements.txt
python demo.py
```

The demo invents one week of duty: 11 shifts, 36 seats, and 8 RAs. It runs the same steps as a real quarter, prints the schedule, and saves the spreadsheet in `demo/`.

- Your schedule may not match the picture above. Several schedules can tie for the best score.
- The demo reports many shifts "beyond one-per-person-per-week." Eight people are covering a week that 43 would normally share.

### What it prints

Every run prints a report in the terminal. Form problems come first, sorted by what you need to do about them:

- **STOP:** fix this before a schedule can be built.
- **FLAG:** look at this, but the run continues.
- **READ:** a comment an RA typed, for a person to read.

**A run that stops.** This is the demo week with three answers changed. Devon never submitted, Avery ranked two days first, and Harper wrote a date the tool can't read.

```text
[parse]     responses used: 7 of 8 roster members
[parse]     2 stop, 2 flag, 1 to read
    STOP  on the roster but has not submitted  (1)
        Devon                        on the roster (returner) but has not submitted the form
    STOP  same rank on more than one row; resubmit  (1)
        Avery                        weekday rank(s) [1] used more than once; ask them to resubmit
    FLAG  weekend slot(s) marked unavailable; ask for proof  (1)
        Casey                        weekend: 1 slot(s) marked unavailable (Saturday Afternoon); proof required
    FLAG  a date the parser could not read  (1)
        Harper                       could not read a date from 'Jan 26 (Midterm)'
    READ  concerns boxes, read every one  (1 from 1 people)
        Finley
          weekday: Lab ends at 6 on Thursdays, so I may be a few minutes
                   late.

[parse]     STOP findings above must be resolved before solving.
```

**A run that finishes.** This is part of what `python demo.py` prints when nothing stops it.

```text
[parse]     0 stop, 1 flag, 1 to read
...
[solve]     OPTIMAL, max deviation 1
[validate]  0 hard-rule/role violations
[balance]   worst weekday/weekend imbalance 1 shift(s); 7/8 RAs on their ideal mix
...
[fairness]  LRA       target  2 -> min 2 / mean 2.0 / max 2
[fairness]  returner  target  4 -> min 4 / mean 4.7 / max 5
[fairness]  new       target  5 -> min 5 / mean 5.0 / max 5
[prefs]     weekday shifts on a 1st or 2nd choice day: 14/20 (70%)
...
[prefs]     each person's weekend shifts on a 1st/2nd choice slot: lowest 33%, 6 of 8 at 100%, 0 at 0%
[prefs]     seated at the desk they asked for: 24/27 (89%)
...
[export]    wrote demo/finished_schedule_SYNTHETIC.xlsx
```

- `OPTIMAL` means the solver proved that no schedule has a lower score.
- `max deviation 1` means nobody is more than one shift from their target.
- `LRA` is a Lead RA.

### Real quarters and tests

To run a real quarter, see [RUNNING.md](RUNNING.md). To run the 76 tests:

```
for t in tests/test_*.py; do python "$t"; done
```

## What each file does

| File | Job |
|---|---|
| `demo.py` | Makes the invented week and runs it. |
| `run_pipeline.py` | Runs every step in order and prints the report. |
| `quarter.toml` | Holds this quarter's name, dates, and tab names. It is the only file to edit each quarter. |
| `ra_scheduler/quarter.py` | Reads `quarter.toml` and explains any mistake in it. |
| `ra_scheduler/models.py` | Defines the rules: RA groups, shift sizes, target counts, and preference costs. |
| `ra_scheduler/grid.py` | Reads the blank schedule. |
| `ra_scheduler/parse_form.py` | Reads the form and the roster, and reports anything missing or unclear. |
| `ra_scheduler/preflight.py` | Counts people against seats, so an impossible shift is reported with its date. |
| `ra_scheduler/solver.py` | Picks who works each shift. |
| `ra_scheduler/roles.py` | Assigns desks and rounds. |
| `ra_scheduler/validate.py` | Re-checks every rule. Shares no logic with the solver. |
| `ra_scheduler/export.py` | Writes the finished spreadsheet. |
| `ra_scheduler/synthetic.py` | Invents 43 RAs for a full-size practice run. |
| `tests/` | 76 tests for the form reader, settings, preferences, early checks, and desk assignments. |
| [`how-the-pipeline-works.md`](documents/how-the-pipeline-works.md) | Explains each step in plain language, with short code examples. |

## How it was built

I started in summer 2026 by asking past duty leads how they built the schedule by hand. Some of their rules had never been written down. I designed the tool, made the decisions about rules and fairness, and built it with an AI coding assistant (Claude Code).

After the Fall schedule came out, I asked the current duty leads what would make it better and measured my own draft. It scored everyone's preferences as one total, which hid RAs who got none of their top choices. For the winter, we redesigned the form together, and the tool now helps the RA with the worst result first.

I developed this from August to December 2026 in a separate repo with about 50 commits. That repo is private because its working notes describe individual RAs' scheduling situations. This is a clean copy for the public, so its history starts with one commit.

## Privacy

This repo has no real rosters, form answers, or schedules. Every person in the demo and the tests is invented.

## License

[MIT](LICENSE). Other RA teams are welcome to adapt it. The shift types and staffing rules are specific to Seventh College, so those would need to change.
