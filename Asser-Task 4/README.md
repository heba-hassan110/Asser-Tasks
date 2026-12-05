# Asser Task 4

This Python script reads synthetic student marks from a CSV and prints each student's ID, name, average, and letter grade. It gives the quiz, midterm, assignment, and final equal weight.

## Run the report

Open this folder in VS Code and run the following in the terminal with Python 3.11.

```powershell
python grade_report.py marks.csv
```

On Windows, use `py -3.11 grade_report.py marks.csv` to select Python 3.11 explicitly. The script uses the Python standard library.

The supplied CSV produces eight grade lines and two warnings. Row 7 has a missing midterm and row 9 has an assignment mark of 105. The script skips both rows and prints the remaining grades. See [SPEC.md](SPEC.md) for the grade bands and [REVIEW.md](REVIEW.md) for the checks on the initial draft and final script.
