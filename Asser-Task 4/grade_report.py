"""Print average marks and letter grades for students in a CSV file."""

import argparse
import csv
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path


MARK_FIELDS = ("quiz", "midterm", "assignment", "final")
REQUIRED_FIELDS = ("student_id", "name", *MARK_FIELDS)
GRADE_BANDS = ((90, "A"), (80, "B"), (70, "C"), (60, "D"))


def letter_grade(average):
    for minimum, grade in GRADE_BANDS:
        if average >= minimum:
            return grade
    return "F"


def read_mark(value, field):
    if value is None or not value.strip():
        raise ValueError(f"{field} mark is missing")
    try:
        mark = Decimal(value)
    except InvalidOperation:
        raise ValueError(f"{field} mark must be a number") from None
    if not mark.is_finite() or not 0 <= mark <= 100:
        raise ValueError(f"{field} mark must be between 0 and 100")
    return mark


def print_report(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file, strict=True)
        if reader.fieldnames is None:
            print("No student records found.")
            return
        missing = [field for field in REQUIRED_FIELDS if field not in reader.fieldnames]
        if missing:
            raise ValueError(f"Missing CSV columns: {', '.join(missing)}")

        has_records = False
        for student in reader:
            has_records = True
            try:
                marks = [read_mark(student[field], field) for field in MARK_FIELDS]
                if not student["student_id"] or not student["name"]:
                    raise ValueError("student ID or name is missing")
            except ValueError as error:
                print(f"Row {reader.line_num} skipped: {error}.", file=sys.stderr)
                continue
            average = sum(marks) / len(marks)
            print(f"{student['student_id']} | {student['name']} | {average:.2f} | {letter_grade(average)}")
        if not has_records:
            print("No student records found.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", type=Path, help="CSV file containing synthetic student marks")
    arguments = parser.parse_args()
    try:
        print_report(arguments.csv_file)
    except (OSError, csv.Error, ValueError) as error:
        print(f"Could not report grades: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
