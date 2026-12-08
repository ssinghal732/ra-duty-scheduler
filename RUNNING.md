# Running a real quarter

This page is for the duty leads and anyone who runs the tool for them. To see it work on invented people first, run `python demo.py`.

## 1. Download the files

Download these from Google Drive as `.xlsx` files:

| File | What it needs |
|---|---|
| Duty schedule workbook | One tab with the blank schedule: Week, Date, Day of the Week, Shift, Time, the four name columns, and Duty Round Location. |
| Form responses | The Google Form's response sheet. It is usually another tab in the same workbook. |
| Roster | Three columns: `Email`, `Name`, and `Tier`. Tier is LRA (Lead RA), Returner, or New. |

These files have real names in them. Keep them out of the repo. `.gitignore` blocks `.xlsx` and `.csv` files so they can't be added by accident.

## 2. Fill in `quarter.toml`

This is the only file you edit. It holds the quarter's name, the two tab names, and any special dates.

```toml
quarter = "Winter 2027"
grid_sheet = "Winter Template"
form_sheet = "Winter Availability"

# returners_only_through = 2026-09-13
# pairing_through = 2026-10-18

[[leads_fill]]
dates = [2027-01-02, 2027-01-03]
label = "Volunteers"
```

- Write dates plainly, with no quotes.
- A `#` in front of a line turns it off. Winter has no returners-only week and no training weeks, so both lines are off.
- `leads_fill` lists dates the duty leads staff themselves. The tool leaves those shifts for you.

If something in the file is wrong, the run stops and tells you what to fix.

## 3. Run it

In a terminal, from the project folder:

```
pip install -r requirements.txt

python run_pipeline.py --grid "Duty Schedule.xlsx" \
                       --roster "RA Roster.xlsx" \
                       --availability "Duty Schedule.xlsx" \
                       --out winter_2027.xlsx
```

Use your own file names. `--grid` and `--availability` are the same file when the form responses are a tab in the schedule workbook.

## 4. Read the report

The tool prints what it found before it builds anything. The [README](README.md#what-it-prints) shows an example.

| Label | What it means | Examples |
|---|---|---|
| **STOP** | Nothing is built until this is fixed. There is no override. | Someone hasn't submitted. Someone gave two days the same rank. Someone marked every weekday as a class conflict. |
| **FLAG** | The run continues, but you should look. | A date the tool couldn't read. More than ten dates someone can't work. A weekend shift marked unavailable. Someone who gave every day the same rank, which counts as no preference. |
| **READ** | Comments RAs typed on the form. The tool doesn't act on them, so a person has to read every one. | |

An unreadable date is **not** blocked off. Fix it in the form responses and run the tool again, or that RA could be scheduled on that date.

Add `--verbose` to see which form question each field was matched to.

## 5. Review the draft

The finished file has two tabs:

- **The schedule**, in the usual layout. Holiday and volunteer rows stay in place. The Exceptions column lists who can't work each day.
- **Availability**, with one row per RA. It shows what they asked for next to what they got. Use it to answer questions like "why am I on Friday?"

The tool checks every rule it knows. It can't check the ones it doesn't know, so read the schedule before you publish it.

If you fix an answer and run it again, other people's shifts can change too. Make small, late changes by hand.

## What the tool promises

**Never broken:**

- Nobody works a date they can't, a weekday they have class, or a weekend shift they marked unavailable.
- Every shift gets exactly the number of people it needs.
- Nobody works back-to-back weekend shifts on the same day.
- In a returners-only week, no new RAs are scheduled.
- In training weeks, half of every shift is experienced RAs and half is new. On four-person shifts, both desks and both rounds are mixed.

**Fairness goals, which bend only when they have to:**

- Every new RA gets at least two shifts during the training weeks, if the quarter has them.
- Each RA's number of shifts is close to the target for their group. New RAs work the most, returners work one fewer, and Lead RAs work about half.
- Each RA's mix of weekdays and weekends is close to the quarter's own mix.
- Nobody works more than about one shift a week.
- At least 70% of each RA's weekend shifts are a first or second choice.

**Preferences**, which decide between schedules that are equally fair:

- Ranked weekdays and ranked weekend shifts. The RA with the worst result is helped first.
- Desk preference comes last, after the people are chosen.
