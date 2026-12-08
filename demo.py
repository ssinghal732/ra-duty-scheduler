"""Try the scheduler on one invented week: 11 shifts, 36 seats, 8 made-up RAs.

    python demo.py

Writes three small input files into demo/ (a blank duty grid, the form answers,
and a roster), then runs the same pipeline a real quarter uses. Nobody here is real.
"""
import os
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

from openpyxl import Workbook, load_workbook

from ra_scheduler.export import HEADERS
from ra_scheduler.models import WEEKEND_SLOTS
from ra_scheduler.quarter import QUARTER

HERE = Path(__file__).resolve().parent
OUT = Path("demo")
MONDAY = datetime(2027, 1, 25)
WEEKDAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday")
X = "Class Conflict/Unavailable"
NO = "Unavailable"

# name, tier, rank of Mon..Fri (X = class), rank of the six weekend slots
# (Sat morning, afternoon, evening, then Sunday; NO = can't), dates they can't work, desk
PEOPLE = [
    ("Avery",  "LRA",      (1, 2, 3, 4, 5), (1, 2, 3, 4, 5, 6), "",                "Front Desk"),
    ("Blake",  "Returner", (X, 1, 2, 3, 4), (3, 4, 1, 5, 6, 2), "",                "Game Room"),
    ("Casey",  "Returner", (2, X, 1, 4, 3), (5, NO, 4, 1, 2, 3), "",               "Front Desk"),
    ("Devon",  "Returner", (4, 3, X, 1, 2), (4, 1, 5, 3, 2, 6), "1/30 (Wedding)",  "either"),
    ("Emery",  "New",      (1, 3, 2, X, 4), (6, 5, 2, 4, 3, 1), "",                "Game Room"),
    ("Finley", "New",      (3, 1, 4, 2, 5), (2, 3, 6, 1, 4, 5), "",                "either"),
    ("Gray",   "New",      (5, 4, 1, 2, 3), (6, 3, 1, 5, 4, 2), "",                "Front Desk"),
    ("Harper", "New",      (2, 4, 3, 1, X), (4, 2, 5, 3, 1, 6), "1/26 (Midterm)",  "Game Room"),
]
COMMENTS = {"Finley": "Lab ends at 6 on Thursdays, so I may be a few minutes late."}


def write_inputs() -> tuple[Path, Path]:
    """The two workbooks a duty lead would download: the schedule and the roster."""
    OUT.mkdir(exist_ok=True)
    book = Workbook()

    grid = book.active
    grid.title = QUARTER.grid_sheet
    grid.append(HEADERS[:-1])
    for i in range(7):
        day = MONDAY + timedelta(days=i)
        for shift in ("Evening (Weekday)",) if i < 5 else ("Morning", "Afternoon", "Evening (Weekend)"):
            grid.append([1, day, day.strftime("%A"), shift, "", "", "", "", "", ""])

    form = book.create_sheet(QUARTER.form_sheet)
    form.append(["Timestamp", "Email Address", "RA Name"]
                + [f"Rank the weekdays [{d}]" for d in WEEKDAYS]
                + [f"Rank the weekend shifts [{s}]" for s in WEEKEND_SLOTS]
                + ["ALL of the DATES you CANNOT do", "Shift Location",
                   "Concerns related to Weekday duty", "Concerns related to Weekend duty"])
    people = Workbook()
    people.active.append(["Email", "Name", "Tier"])
    for name, tier, weekdays, weekends, dates, desk in PEOPLE:
        email = f"{name.lower()}@example.edu"
        form.append([datetime(2027, 1, 4), email, name, *weekdays, *weekends, dates, desk,
                     COMMENTS.get(name, ""), ""])
        people.active.append([email, name, tier])

    schedule, roster = OUT / "blank_schedule.xlsx", OUT / "roster.xlsx"
    book.save(schedule)
    people.save(roster)
    return schedule, roster


def print_schedule(path: Path) -> None:
    rows = load_workbook(path).worksheets[0].iter_rows(min_row=2, max_col=9, values_only=True)
    print(f"\n{'':10}{'':19}{'Front desk':18}Game room")
    for _, day, _, shift, _, *names in rows:
        if day:
            a, b, c, d = (n or "" for n in names)
            print(f"{day:%a %m/%d} {shift:19}{a + ', ' + b:18}{c + ', ' + d if c else '-'}")


if __name__ == "__main__":
    os.chdir(HERE)
    schedule, roster = write_inputs()
    out = OUT / "finished_schedule_SYNTHETIC.xlsx"
    code = subprocess.run([sys.executable, "run_pipeline.py", "--grid", schedule,
                           "--roster", roster, "--availability", schedule, "--out", out]).returncode
    if code == 0:
        print_schedule(out)
    sys.exit(code)
