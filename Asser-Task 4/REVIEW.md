# Code Review

Codex wrote the first draft in commit `4c9b2ee` and tested the script before and after the fixes.

## A missing mark stopped the report

**Finding.** The draft converted every mark directly to a number. An empty midterm raised `InvalidOperation`, and the script stopped before reaching the next student.

**Why it matters.** One incomplete row can hide valid grades later in the file.

**Check.** A two-row CSV had a blank midterm in the first row and a valid student in the second. The draft stopped with an error. The final script warns about the midterm, skips the first row, and prints the second student's grade.

## A mark of 105 was accepted

**Finding.** The draft converted marks to numbers and accepted values outside the grade range.

**Why it matters.** An invalid mark can inflate the average and affect the letter grade.

**Check.** With marks of 95, 97, 105, and 98, the draft printed an average of 98.75 and grade A. The final script reports that the assignment mark must be between 0 and 100 and skips the row.

## An empty file gave no feedback

**Finding.** The draft printed one line per row. With an empty file, it exited successfully and produced no output.

**Why it matters.** A user cannot tell from the terminal whether the file had no data or the script failed to display results.

**Check.** A zero-byte CSV left both output streams empty in the draft. The final script prints `No student records found.` for both a zero-byte file and a file with only the headers.

## Final check

The supplied CSV produced eight grades and two expected warnings. The checks also verified a known average of 91.25 and the grade thresholds at 90, 80, 70, and 60. The script is 73 lines.
