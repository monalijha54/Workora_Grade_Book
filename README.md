# Grade Book

A grade book built with Python classes: students and courses with methods to add marks, averages turned into grades with a clear table, everything saved as JSON, and unit tests.

**Built for:** Workora Python Development, Task 3 (Student Grade Book with Classes)

![The class report running in a terminal](screenshot.png)

## What it does

- Student and Course classes with methods to add marks and work out averages
- A grading table that turns an average into a grade, A+ to F
- Marks outside 0 to 100, text and duplicates are refused with a clear message
- Saves and loads the whole grade book as readable JSON
- A class report with course averages and the top student in each course
- Unit tests with unittest, including the edge cases and the errors

## Run it

1. Install Python 3.10 or newer.
2. Show the practice class: `python report.py data/class-bsc-cs-sem3.json`.
3. One report card: `python report.py data/class-bsc-cs-sem3.json --student R07`.
4. Record a mark: `python report.py data/class-bsc-cs-sem3.json --add R07 DB 64`.
5. Run the unit tests: `python -m unittest -v`.
6. Run the checks: `python check.py`.

## How I checked it

- `python check.py` passes all 13 checks.
- `python -m unittest -v` runs 18 tests, and all of them pass.
- By hand, on a temporary copy of `data/class-bsc-cs-sem3.json`, I ran `--add R07 DB 64`: R07's report card showed `DB 64`, and his average changed from 65.33 (C) to 65.00 (C). I also tried `--add R07 DB 101`, `--add R07 DB ninety` and `--add R99 DB 50`; each was refused with "Not saved", and the file stayed byte-for-byte the same.
- I broke the code on purpose in a temporary copy: lowering the A band to 75 made R10 an A and three tests failed; making `average()` always divide by 4 made two tests fail. I put the code back afterwards.

## The classes

- **Student** holds a roll number, a name and `marks` (a dictionary of course code to mark). `add_mark()` checks that a mark is a number from 0 to 100 (not `True` or `False`) and replaces any earlier mark for the same course; `average()` rounds the mean to two decimal places (or returns `None` with no marks), `grade()` turns that average into a letter grade, and `to_dict()` / `from_dict()` move a student to and from plain JSON data.
- **Course** holds a code, a title and the `Student` objects enrolled in it, in enrolment order. `enrol()` refuses the same roll number twice, `add_mark(roll_no, mark)` finds the enrolled student and records the mark under this course's code, `average()` averages only students who have a mark (an absent student is not a zero), and `to_dict()` saves the enrolled roll numbers.
- **GradeBook** holds the grade book's name and dictionaries of students and courses. `add_student()` and `add_course()` refuse duplicates, `save()` writes JSON with an indent of 2, and `load()` reads the file back and rebuilds the students and courses, refusing a bad mark in the file. (`to_dict()`, `from_dict()`, `save()` and `load()` came done in the starter.)

## Grading table

The grade is the first row whose lowest average the student reaches: an average of 79.99 is a B, because an A starts at 80. Averages below 0 or above 100 raise `ValueError`.

| Grade | Lowest average | Description |
|:-----:|:--------------:|-------------|
| A+ | 90 | Outstanding |
| A | 80 | Excellent |
| B | 70 | Very good |
| C | 60 | Good |
| D | 50 | Fair |
| E | 40 | Pass |
| F | 0 | Not yet passed |

The table lives in `GRADE_TABLE` in `gradebook.py`, so changing the bands changes the grades without touching any other code.

## Tests

Run the tests from the `starter` folder:

```
python -m unittest -v
```

There are 18 tests: the two examples and 16 of my own, all passing. One line each:

- `test_grade_bands_and_boundaries` checks every band edge from 0 to 100, including 89.99 (A), 79.99 (B) and 39.99 (F).
- `test_grade_for_refuses_average_outside_0_to_100` checks that 100.5, -0.5 and text raise `ValueError`.
- `test_student_with_no_marks_has_no_average_or_grade` checks `average()` and `grade()` are `None` before any mark.
- `test_add_mark_refuses_101_and_keeps_earlier_marks` checks a mark of 101 is refused and the old mark stays.
- `test_add_mark_refuses_text_booleans_and_negative_marks` checks `'90'`, `True`, `False`, `-1` and `None` are refused and nothing is stored.
- `test_later_mark_replaces_the_earlier_mark_for_the_same_course` checks a repeated course updates the mark, average and grade.
- `test_average_is_rounded_to_two_decimal_places_before_grading` checks Meera Iyer's 79.875 becomes 79.88 and a B.
- `test_course_average_leaves_out_students_without_a_mark` checks an absent student is skipped, not counted as zero.
- `test_course_with_no_marks_yet_has_no_average` checks a course average is `None` until someone has a mark.
- `test_course_refuses_the_same_roll_number_twice` checks duplicate enrolment raises `ValueError` and is not added.
- `test_course_refuses_a_mark_for_an_unknown_roll_number` checks a mark for R99 raises `ValueError`.
- `test_student_to_dict_returns_a_copy_of_the_marks` checks `to_dict()` gives the expected plain dictionary and changing its marks does not change the student.
- `test_course_to_dict_lists_enrolled_roll_numbers` checks `Course.to_dict()` gives code, title and roll numbers.
- `test_from_dict_refuses_a_bad_mark` checks loading a student with a mark of 120 raises `ValueError`.
- `test_save_then_load_gives_back_the_same_grade_book` saves to a temporary file, loads it and checks `to_dict()` matches.
- `test_practice_class_loads_with_the_expected_averages` checks the 12-student practice class loads with the right averages and grades for R02, R05, R10, R12 and the DS/DB courses.

![All 18 unit tests passing](screenshot-tests.png)

## What this project taught me

Writing classes in Python made me see how methods keep the rules in one place: `add_mark()` protects the marks whether they come from a report, a JSON file or a test, and the grading table keeps the grade bands separate from the logic. The hardest parts were the edge cases — `True` counts as an `int` in Python, an absent mark must not be treated as zero in a course average, and averages have to be rounded before grading. Next I would add weighted averages by course credits and a `--csv` export for spreadsheets.
