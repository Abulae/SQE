# Backend unit/API tests

These tests use Python's built-in `unittest` framework and Flask's test client. This is the appropriate unit/integration-test framework for the supplied Python Flask project; Java JUnit tests cannot directly test a Python Flask backend.

Run from the project root:

```bash
python -m unittest discover -s tests -v
```

Each test gets a fresh temporary SQLite database. The development database at `backend/database.db` is not modified.

Some validation tests are deliberately expected to fail against the supplied implementation. They check the UI's stated GPA/year bounds, email format validation, invalid enrollment foreign keys, and missing-course handling. Keep those failures in the test report as defects; do not edit assertions just to make the suite green.
