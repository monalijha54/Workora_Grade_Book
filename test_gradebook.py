"""test_gradebook.py: unit tests for gradebook.py, with Python's own unittest module.

    python -m unittest -v

Two tests are written for you as examples. TODO 6: write at least five more, one idea per test. Good tests
check the edges (exactly 90, a mark of 101), the errors (assertRaises) and saving then loading.
"""
import tempfile
import unittest
from pathlib import Path

from gradebook import Course, GradeBook, Student, grade_for


class GradeTests(unittest.TestCase):

    def test_90_is_a_plus(self):
        self.assertEqual(grade_for(90), 'A+')

    def test_average_of_three(self):
        student = Student('R01', 'Test Student')
        for code, mark in [('DS', 80), ('DB', 90), ('OS', 85)]:
            student.add_mark(code, mark)
        self.assertEqual(student.average(), 85.0)

    # TODO 6: your tests go below, each in a method whose name starts with test_

    def test_grade_bands_and_boundaries(self):
        for average, grade in [(100, 'A+'), (90, 'A+'), (89.99, 'A'), (80, 'A'), (79.99, 'B'),
                               (70, 'B'), (60, 'C'), (50, 'D'), (40, 'E'), (39.99, 'F'), (0, 'F')]:
            with self.subTest(average=average):
                self.assertEqual(grade_for(average), grade)

    def test_grade_for_refuses_average_outside_0_to_100(self):
        with self.assertRaises(ValueError):
            grade_for(100.5)
        with self.assertRaises(ValueError):
            grade_for(-0.5)
        with self.assertRaises(ValueError):
            grade_for('85')

    def test_student_with_no_marks_has_no_average_or_grade(self):
        student = Student('R12', 'Zoya Khan')
        self.assertIsNone(student.average())
        self.assertIsNone(student.grade())

    def test_add_mark_refuses_101_and_keeps_earlier_marks(self):
        student = Student('R01', 'Test Student')
        student.add_mark('DS', 88)
        with self.assertRaises(ValueError):
            student.add_mark('DS', 101)
        self.assertEqual(student.marks, {'DS': 88})

    def test_add_mark_refuses_text_booleans_and_negative_marks(self):
        student = Student('R01', 'Test Student')
        for bad in ('90', True, False, -1, None):
            with self.subTest(mark=bad):
                with self.assertRaises(ValueError):
                    student.add_mark('DS', bad)
        self.assertEqual(student.marks, {})

    def test_later_mark_replaces_the_earlier_mark_for_the_same_course(self):
        student = Student('R01', 'Test Student')
        student.add_mark('DS', 60)
        student.add_mark('DB', 80)
        student.add_mark('DS', 90)
        self.assertEqual(student.marks, {'DS': 90, 'DB': 80})
        self.assertEqual(student.average(), 85.0)
        self.assertEqual(student.grade(), 'A')

    def test_average_is_rounded_to_two_decimal_places_before_grading(self):
        student = Student('R10', 'Meera Iyer')
        for code, mark in [('DS', 79.5), ('DB', 84), ('OS', 76), ('DM', 80)]:
            student.add_mark(code, mark)
        self.assertEqual(student.average(), 79.88)
        self.assertEqual(student.grade(), 'B')

    def test_course_average_leaves_out_students_without_a_mark(self):
        course = Course('DB', 'Databases')
        for student in (Student('R01', 'A'), Student('R02', 'B'), Student('R03', 'C')):
            course.enrol(student)
        course.add_mark('R01', 40)
        course.add_mark('R02', 60)
        self.assertEqual(course.average(), 50.0)
        self.assertEqual(course.students[0].marks, {'DB': 40})
        self.assertNotIn('DB', course.students[2].marks)

    def test_course_with_no_marks_yet_has_no_average(self):
        course = Course('OS', 'Operating Systems')
        course.enrol(Student('R01', 'Test Student'))
        self.assertIsNone(course.average())

    def test_course_refuses_the_same_roll_number_twice(self):
        course = Course('DS', 'Data Structures')
        course.enrol(Student('R01', 'Test Student'))
        with self.assertRaises(ValueError):
            course.enrol(Student('R01', 'Test Student Again'))
        self.assertEqual([s.roll_no for s in course.students], ['R01'])

    def test_course_refuses_a_mark_for_an_unknown_roll_number(self):
        course = Course('DS', 'Data Structures')
        with self.assertRaises(ValueError):
            course.add_mark('R99', 50)

    def test_student_to_dict_returns_a_copy_of_the_marks(self):
        student = Student('R01', 'Test Student')
        student.add_mark('DS', 88)
        data = student.to_dict()
        self.assertEqual(data, {'roll_no': 'R01', 'name': 'Test Student', 'marks': {'DS': 88}})
        data['marks']['DS'] = 0
        self.assertEqual(student.marks, {'DS': 88})

    def test_course_to_dict_lists_enrolled_roll_numbers(self):
        course = Course('DS', 'Data Structures')
        course.enrol(Student('R01', 'A'))
        course.enrol(Student('R02', 'B'))
        self.assertEqual(course.to_dict(), {'code': 'DS', 'title': 'Data Structures',
                                            'roll_nos': ['R01', 'R02']})

    def test_from_dict_refuses_a_bad_mark(self):
        with self.assertRaises(ValueError):
            Student.from_dict({'roll_no': 'R01', 'name': 'Test Student', 'marks': {'DS': 120}})

    def test_save_then_load_gives_back_the_same_grade_book(self):
        book = GradeBook('Test book')
        student = book.add_student(Student('R01', 'Test Student'))
        course = book.add_course(Course('DS', 'Data Structures'))
        course.enrol(student)
        course.add_mark('R01', 88)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'gradebook.json'
            book.save(path)
            loaded = GradeBook.load(path)
        self.assertEqual(loaded.to_dict(), book.to_dict())
        self.assertEqual(loaded.students['R01'].marks, {'DS': 88})
        self.assertEqual(loaded.courses['DS'].average(), 88.0)

    def test_practice_class_loads_with_the_expected_averages(self):
        path = Path(__file__).with_name('data') / 'class-bsc-cs-sem3.json'
        book = GradeBook.load(path)
        self.assertEqual(len(book.students), 12)
        self.assertEqual(len(book.courses), 4)
        self.assertEqual(book.students['R02'].average(), 95.25)
        self.assertEqual(book.students['R02'].grade(), 'A+')
        self.assertEqual(book.students['R10'].average(), 79.88)
        self.assertEqual(book.students['R10'].grade(), 'B')
        self.assertEqual(book.students['R05'].grade(), 'F')
        self.assertIsNone(book.students['R12'].average())
        self.assertIsNone(book.students['R12'].grade())
        self.assertNotIn('DB', book.students['R07'].marks)
        self.assertEqual(book.courses['DS'].average(), 68.41)
        self.assertEqual(book.courses['DB'].average(), 70.3)


if __name__ == '__main__':
    unittest.main()
