import unittest
import database
import datetime

class TestDatabaseFunctions(unittest.TestCase):
    def setUp(self):
        database.init_db()

    def test_add_get_student(self):
        sid = f"test_{int(datetime.datetime.now().timestamp())}"
        newid = database.add_student(sid, "Test Student", "t@test.com", "09171234567", "2000-01-01", "2025-01-01")
        students = database.get_students(sid)
        self.assertTrue(any(s['id'] == newid for s in students))

    def test_add_course(self):
        code = f"COURSE_{int(datetime.datetime.now().timestamp())%10000}"
        cid = database.add_course(code, "Sample Course", "Instructor", 3, 30)
        courses = database.get_courses()
        self.assertTrue(any(c['id'] == cid for c in courses))

if __name__ == "__main__":
    unittest.main()