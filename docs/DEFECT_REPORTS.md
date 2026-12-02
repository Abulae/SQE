# Defect report register (complete actual evidence after local execution)

The findings below are derived from inspection of the supplied source code. Confirm each one by running the attached tests on the local application, then add the actual HTTP response, timestamp, and screenshot/log filename before submission.

## DEF-01 - GPA range is not enforced by the backend

- **Feature:** Student creation / update
- **Severity:** Medium
- **Precondition:** Application is running.
- **Steps:** Send `POST /api/students` with otherwise valid data and GPA `4.01` (repeat with `-0.01`).
- **Expected:** Reject values outside the UI's 0.00-4.00 range with HTTP 400/422 and a validation message.
- **Code-inspected actual behavior:** `add_student()` converts the value to float and stores it without checking the range; it is expected to return HTTP 201.
- **Automated test:** `test_10_bva_gpa_values_outside_range_are_rejected`.
- **Evidence:** Add local test output / Postman screenshot.

## DEF-02 - Year range is not enforced by the backend

- **Feature:** Student creation / update
- **Severity:** Medium
- **Steps:** Send a valid student payload with year `0` or `5` (as strings, matching the HTML select values).
- **Expected:** Accept only Year 1 through Year 4.
- **Code-inspected actual behavior:** The route converts year to integer but performs no 1-4 range check. The string value `"0"` is truthy during the required-field check and can therefore be inserted as integer 0.
- **Automated test:** `test_12_bva_year_values_outside_valid_range_are_rejected`.
- **Evidence:** Add local test output / Postman screenshot.

## DEF-03 - Email format is not validated server-side

- **Feature:** Student creation
- **Severity:** Medium
- **Steps:** Send a unique malformed email such as `not-an-email` with all other required fields valid.
- **Expected:** Reject malformed email with HTTP 400/422.
- **Code-inspected actual behavior:** The API checks that `email` is non-empty and relies only on SQLite uniqueness; it does not validate email syntax.
- **Automated test:** `test_08_equivalence_partitioning_malformed_email_is_rejected`.
- **Evidence:** Add local test output / Postman screenshot.

## DEF-04 - SQLite foreign-key enforcement is not enabled

- **Feature:** Enrollment creation
- **Severity:** High
- **Steps:** Send `POST /api/enrollments` with nonexistent `student_id` and `course_id` values.
- **Expected:** Reject invalid references with HTTP 400/404; do not create an orphan enrollment.
- **Code-inspected actual behavior:** `get_db()` does not set `PRAGMA foreign_keys=ON`. SQLite does not enforce declared foreign keys by default, so the insert may succeed.
- **Automated test:** `test_19_error_guessing_nonexistent_foreign_keys_are_rejected`.
- **Evidence:** Add local test output and database/API evidence.

## DEF-05 - Deleting a nonexistent course reports success

- **Feature:** Course deletion
- **Severity:** Low
- **Steps:** Send `DELETE /api/courses/99999` when no such course exists.
- **Expected:** HTTP 404 with a not-found error.
- **Code-inspected actual behavior:** `delete_course()` does not query/check the course before deleting enrollments and returning HTTP 200.
- **Automated test:** `test_20_error_guessing_delete_unknown_course_returns_404`.
- **Evidence:** Add local test output / Postman screenshot.

## DEF-06 - Deleting a nonexistent enrollment reports success

- **Feature:** Enrollment deletion
- **Severity:** Low
- **Steps:** Send `DELETE /api/enrollments/99999` when no such enrollment exists.
- **Expected:** HTTP 404 with a not-found error.
- **Code-inspected actual behavior:** `remove_enrollment()` does not check affected rows and always returns HTTP 200.
- **Automated test:** `test_delete_nonexistent_enrollment_returns_404`.
- **Evidence:** Add local test output / Postman request result.
