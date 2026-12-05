# Student Mark Report

Run `python grade_report.py marks.csv` with Python 3.11. The script takes a UTF-8 CSV with the columns `student_id`, `name`, `quiz`, `midterm`, `assignment`, and `final`. Use only synthetic student data and Python's standard library. Keep the script under 100 lines.

Each valid student gets one output line with their ID, name, average to two decimal places, and letter grade. The four marks have equal weight and must be finite numbers from 0 to 100. Assign the grade using the average before rounding it for display.

| Average | Grade |
|---|---|
| 90 or above | A |
| 80 to below 90 | B |
| 70 to below 80 | C |
| 60 to below 70 | D |
| Below 60 | F |

For an empty or header-only file, print `No student records found.`. For a missing mark or a mark above 100, write a warning with the row number and mark name to standard error. Skip that row and keep processing the remaining rows. Treat other invalid marks the same way.

## Acceptance checks

1. Marks 92, 88, 95, and 90 produce an average of 91.25 and grade A.
2. An average of exactly 90 receives an A.
3. An empty CSV prints `No student records found.`.
4. A missing midterm produces a warning and later valid rows still appear.
5. An assignment mark of 105 produces a warning and later valid rows still appear.
