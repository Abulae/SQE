"""API and black-box contract tests for the Student Management System.

Run from the project root:
    python -m unittest discover -s tests -v

The suite uses a temporary SQLite database, so it does not alter backend/database.db.
Some tests intentionally assert the assignment's expected validation behavior. If the
current application violates that behavior, unittest reports a failure; record it as
an application defect rather than changing the expected result to hide it.
"""

import os
import sys
import tempfile
import unittest

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from backend import app as backend  # noqa: E402


class StudentManagementAPITests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory(prefix="sqe_sms_")
        self.original_db_path = backend.DB_PATH
        backend.DB_PATH = os.path.join(self.temp_dir.name, "test_database.db")
        backend.app.config.update(TESTING=True, PROPAGATE_EXCEPTIONS=False)
        backend.init_db()
        self.client = backend.app.test_client()

    def tearDown(self):
        backend.DB_PATH = self.original_db_path
        self.temp_dir.cleanup()

    @staticmethod
    def student_payload(email="sqe.student@example.com", **overrides):
        payload = {
            "full_name": "SQE Test Student",
            "email": email,
            "phone": "03001234567",
            "dob": "2004-05-15",
            "gender": "Other",
            "address": "Peshawar",
            "program": "BSc Software Engineering",
            "year": "2",
            "gpa": "3.25",
            "status": "Active",
        }
        payload.update(overrides)
        return payload

    def create_student(self, email="sqe.student@example.com", **overrides):
        return self.client.post(
            "/api/students",
            json=self.student_payload(email=email, **overrides),
        )

    def test_01_home_page_is_served(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Student Management System", response.data)

    def test_02_student_list_contains_seed_data_and_is_sorted(self):
        response = self.client.get("/api/students")
        self.assertEqual(response.status_code, 200)
        rows = response.get_json()
        self.assertEqual(len(rows), 8)
        names = [row["full_name"] for row in rows]
        self.assertEqual(names, sorted(names))

    def test_03_get_students_search_program_and_status_filters(self):
        # White-box independent paths: search, program, and status conditions.
        search_response = self.client.get("/api/students?search=aarav")
        self.assertEqual(search_response.status_code, 200)
        self.assertEqual(len(search_response.get_json()), 1)
        self.assertEqual(search_response.get_json()[0]["email"], "aarav@example.com")

        program_response = self.client.get(
            "/api/students?program=BSc%20Computer%20Science"
        )
        self.assertEqual(program_response.status_code, 200)
        self.assertEqual(len(program_response.get_json()), 2)

        status_response = self.client.get("/api/students?status=Inactive")
        self.assertEqual(status_response.status_code, 200)
        self.assertEqual(len(status_response.get_json()), 1)

    def test_04_missing_student_returns_404(self):
        response = self.client.get("/api/students/99999")
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.get_json()["error"], "Student not found")

    def test_courses_endpoint_returns_seeded_courses(self):
        response = self.client.get("/api/courses")
        self.assertEqual(response.status_code, 200)
        courses = response.get_json()
        self.assertEqual(len(courses), 8)
        self.assertIn("code", courses[0])
        self.assertIn("name", courses[0])

    def test_update_nonexistent_student_returns_404(self):
        response = self.client.put(
            "/api/students/99999",
            json=self.student_payload("missing-update@example.com"),
        )
        self.assertEqual(response.status_code, 404)

    def test_delete_nonexistent_student_returns_404(self):
        response = self.client.delete("/api/students/99999")
        self.assertEqual(response.status_code, 404)

    def test_05_valid_student_creation_returns_201_and_persists_record(self):
        response = self.create_student()
        self.assertEqual(response.status_code, 201)
        student_id = response.get_json()["id"]
        saved = self.client.get(f"/api/students/{student_id}")
        self.assertEqual(saved.status_code, 200)
        self.assertEqual(saved.get_json()["email"], "sqe.student@example.com")

    def test_06_equivalence_partitioning_missing_required_field_is_rejected(self):
        payload = self.student_payload()
        payload["full_name"] = ""
        response = self.client.post("/api/students", json=payload)
        self.assertEqual(response.status_code, 400)
        self.assertIn("full_name", response.get_json()["error"])

    def test_07_duplicate_student_email_returns_409(self):
        first = self.create_student("duplicate@example.com")
        self.assertEqual(first.status_code, 201)
        second = self.create_student("duplicate@example.com")
        self.assertEqual(second.status_code, 409)
        self.assertIn("Email already exists", second.get_json()["error"])

    def test_08_equivalence_partitioning_malformed_email_is_rejected(self):
        # Expected contract: an email field should contain a valid email address.
        # The current backend does not validate email format; this test should expose it.
        response = self.create_student("not-an-email")
        self.assertIn(response.status_code, (400, 422))

    def test_09_bva_gpa_lower_and_upper_boundaries(self):
        # GPA range shown in the actual UI: 0.00 through 4.00 inclusive.
        for value in ("0", "4"):
            with self.subTest(gpa=value):
                response = self.create_student(
                    f"gpa-bound-{value.replace('.', '-') }@example.com", gpa=value
                )
                self.assertEqual(response.status_code, 201)

    def test_10_bva_gpa_values_outside_range_are_rejected(self):
        for index, value in enumerate(("-0.01", "4.01")):
            with self.subTest(gpa=value):
                response = self.create_student(
                    f"gpa-outside-{index}@example.com", gpa=value
                )
                self.assertIn(response.status_code, (400, 422))

    def test_11_bva_year_values_at_valid_edges_are_accepted(self):
        for year in ("1", "4"):
            with self.subTest(year=year):
                response = self.create_student(
                    f"year-edge-{year}@example.com", year=year
                )
                self.assertEqual(response.status_code, 201)

    def test_12_bva_year_values_outside_valid_range_are_rejected(self):
        # UI offers Year 1 through Year 4. String values mirror the HTML select.
        for index, year in enumerate(("0", "5")):
            with self.subTest(year=year):
                response = self.create_student(
                    f"year-outside-{index}@example.com", year=year
                )
                self.assertIn(response.status_code, (400, 422))

    def test_13_update_student_changes_fields(self):
        created = self.create_student("before-update@example.com")
        student_id = created.get_json()["id"]
        payload = self.student_payload(
            "after-update@example.com", full_name="Updated Student", year="3", gpa="3.80"
        )
        response = self.client.put(f"/api/students/{student_id}", json=payload)
        self.assertEqual(response.status_code, 200)
        saved = self.client.get(f"/api/students/{student_id}").get_json()
        self.assertEqual(saved["full_name"], "Updated Student")
        self.assertEqual(saved["email"], "after-update@example.com")
        self.assertEqual(saved["year"], 3)

    def test_14_decision_table_duplicate_course_code_is_rejected(self):
        course = {"code": "SQE301", "name": "Quality Engineering", "credits": 3}
        first = self.client.post("/api/courses", json=course)
        second = self.client.post("/api/courses", json=course)
        self.assertEqual(first.status_code, 201)
        self.assertEqual(second.status_code, 409)

    def test_15_enrollment_state_transition_add_duplicate_remove(self):
        # Unenrolled -> Enrolled -> Duplicate rejected -> Removed.
        body = {"student_id": 1, "course_id": 8, "grade": "A"}
        add_response = self.client.post("/api/enrollments", json=body)
        self.assertEqual(add_response.status_code, 201)

        duplicate_response = self.client.post("/api/enrollments", json=body)
        self.assertEqual(duplicate_response.status_code, 409)

        enrollments = self.client.get("/api/students/1/enrollments").get_json()
        matching = [row for row in enrollments if row["course_id"] == 8]
        self.assertEqual(len(matching), 1)

        remove_response = self.client.delete(f"/api/enrollments/{matching[0]['id']}")
        self.assertEqual(remove_response.status_code, 200)
        after_remove = self.client.get("/api/students/1/enrollments").get_json()
        self.assertFalse(any(row["course_id"] == 8 for row in after_remove))

    def test_16_scenario_student_lifecycle_create_search_update_delete(self):
        created = self.create_student("lifecycle@example.com")
        self.assertEqual(created.status_code, 201)
        student_id = created.get_json()["id"]

        search = self.client.get("/api/students?search=lifecycle@example.com")
        self.assertEqual(len(search.get_json()), 1)

        update = self.client.put(
            f"/api/students/{student_id}",
            json=self.student_payload("lifecycle@example.com", full_name="Lifecycle Updated"),
        )
        self.assertEqual(update.status_code, 200)

        delete = self.client.delete(f"/api/students/{student_id}")
        self.assertEqual(delete.status_code, 200)
        self.assertEqual(self.client.get(f"/api/students/{student_id}").status_code, 404)

    def test_17_error_guessing_sql_like_search_does_not_break_query(self):
        response = self.client.get("/api/students?search=%27%20OR%201%3D1%20--")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), [])

    def test_18_dashboard_stats_contains_expected_fields(self):
        response = self.client.get("/api/stats")
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        for field in (
            "total_students", "active_students", "total_courses", "total_enrolled",
            "avg_gpa", "by_program", "by_year"
        ):
            self.assertIn(field, data)
        self.assertEqual(data["total_students"], 8)
        self.assertEqual(data["total_courses"], 8)

    def test_19_error_guessing_nonexistent_foreign_keys_are_rejected(self):
        # Expected behavior: reject enrollment references to unknown student/course IDs.
        # Current app.py does not enable SQLite PRAGMA foreign_keys, so this may fail.
        response = self.client.post(
            "/api/enrollments",
            json={"student_id": 99999, "course_id": 99999, "grade": "A"},
        )
        self.assertIn(response.status_code, (400, 404))

    def test_20_error_guessing_delete_unknown_course_returns_404(self):
        response = self.client.delete("/api/courses/99999")
        self.assertEqual(response.status_code, 404)

    def test_delete_existing_course_removes_associated_enrollments(self):
        course = self.client.post(
            "/api/courses",
            json={"code": "SQE-CASCADE", "name": "Cascade Test", "credits": 3},
        )
        self.assertEqual(course.status_code, 201)
        course_id = course.get_json()["id"]
        enrolled = self.client.post(
            "/api/enrollments",
            json={"student_id": 1, "course_id": course_id, "grade": "B"},
        )
        self.assertEqual(enrolled.status_code, 201)
        before = self.client.get("/api/students/1/enrollments").get_json()
        self.assertTrue(any(row["course_id"] == course_id for row in before))

        deleted = self.client.delete(f"/api/courses/{course_id}")
        self.assertEqual(deleted.status_code, 200)
        after = self.client.get("/api/students/1/enrollments").get_json()
        self.assertFalse(any(row["course_id"] == course_id for row in after))

    def test_delete_nonexistent_enrollment_returns_404(self):
        response = self.client.delete("/api/enrollments/99999")
        self.assertEqual(response.status_code, 404)


if __name__ == "__main__":
    unittest.main(verbosity=2)
