# JUnit 5 API integration tests

This is an optional JUnit 5 suite added because the assignment request explicitly mentions JUnit. The application backend itself is Python Flask; these Java tests exercise its REST API over HTTP and are therefore **integration tests**, not direct unit tests of the Python functions. `tests/test_api.py` remains the native Python unit/API test suite.

Requirements: Java 17+ and Maven.

1. Start the Flask application in one terminal:

   ```bash
   python backend/app.py
   ```

2. In another terminal, run from the project root:

   ```bash
   cd junit
   mvn test
   ```

3. For a different local host/port:

   ```bash
   mvn test -DbaseUrl=http://127.0.0.1:5000
   ```

The tests use unique student email and course code values and create/update/read/delete a student, create/delete a course, exercise duplicate student/course/enrollment requests, and verify dashboard fields. The test methods are ordered because later checks depend on resources created by earlier checks. Save the Maven console output or `junit/target/surefire-reports/` as execution evidence.
