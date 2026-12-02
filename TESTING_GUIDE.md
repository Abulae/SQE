# SQE Assignment 3 - Student Management System Testing Pack

This pack is prepared for the supplied Flask + SQLite Student Management System. It contains black-box test design, Python `unittest` tests, a JUnit 5 HTTP integration suite, Selenium WebDriver tests in JavaScript, a Postman collection/environment, JMeter plans for 5 and 20 concurrent users, and a CFG/complexity analysis.

> Framework note: the application is Python Flask. The native direct backend suite uses Python `unittest` with Flask's test client. Because JUnit was also requested, a separate JUnit 5 suite is included to test the Flask REST API over HTTP; these are Java integration tests, not direct unit tests of Python functions.

## 1. Project setup (Fedora / Linux)

Open a terminal in the extracted `student-management-main` directory:

```bash
cd student-management-main
python3 --version
```

Python 3.10 or newer is recommended by the supplied project's README. Create and activate an isolated environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Start the app:

```bash
python backend/app.py
```

Expected startup message includes `Student Management System running at http://127.0.0.1:5000`. Keep this terminal open. Visit:

```text
http://127.0.0.1:5000
```

The application creates `backend/database.db` and seeds sample students/courses/enrollments on first run. Do not delete that database while the app is running.

## 2. Python unit and API tests

The Flask backend is Python, so Python `unittest` is the native framework for direct backend unit/integration tests. Open a second terminal, move to the project root, and activate the same environment:

```bash
cd student-management-main
source .venv/bin/activate
python -m unittest discover -s tests -v 2>&1 | tee evidence/unittest.log
```

These tests create a fresh temporary SQLite database for each test. They do not change `backend/database.db`.

Some tests intentionally check validation behavior that is missing from the supplied code. Failures for invalid email, out-of-range GPA/year, invalid enrollment IDs, and deletion of a nonexistent course/enrollment should be recorded as defects. Do not edit the assertions just to make the tests green.

## 3. JUnit 5 API integration tests (Java)

A separate JUnit 5 suite is included because JUnit was explicitly requested. It exercises the running Flask REST API over HTTP; it does not pretend that the Python backend is Java.

Requirements: Java 17+ and Maven. If Maven is missing on Fedora, install it with `sudo dnf install maven`. Start Flask in one terminal. From the project root, run:

```bash
cd junit
mvn test
```

For a different URL:

```bash
mvn test -DbaseUrl=http://127.0.0.1:5000
```

The tests cover list/create/read/update/delete flows, duplicate student/course/enrollment requests, and dashboard fields. Save the console output or `junit/target/surefire-reports/` for evidence.

## 4. Selenium WebDriver (JavaScript)

Requirements: Node.js/npm and a Chromium/Chrome-compatible browser. Start the Flask application first.

From the project root:

```bash
cd selenium
npm install
```

On a Fedora machine with Chromium installed:

```bash
BASE_URL=http://127.0.0.1:5000 CHROME_BIN=/usr/bin/chromium npm test 2>&1 | tee ../evidence/selenium.log
```

If Chromium is installed at a different path, change `CHROME_BIN`. If you use Brave, try `CHROME_BIN=/usr/bin/brave-browser`; ensure a compatible ChromeDriver is available. Selenium Manager may obtain the driver automatically when internet access is available.

The script covers dashboard load/navigation, required-field validation (negative), duplicate-email rejection (negative), and successful student creation (positive). Screenshots are saved in `selenium/screenshots/`. The valid test student is removed through the API after the test.

## 5. Postman API testing

1. Open Postman.
2. Import `postman/Student_Management_SQE_Assignment_3.postman_collection.json`.
3. Import `postman/Student_Management_SQE_Assignment_3.postman_environment.json`.
4. Select the **Student Management - Local** environment in the top-right selector.
5. Start the Flask app at `http://127.0.0.1:5000`.
6. Open the collection's **Run** option and run all requests in their listed order.
7. Verify the test results. Save screenshots of the collection run summary and any failed requests under `evidence/`.

The collection covers GET, POST, PUT, and DELETE; response status codes; response fields; duplicate student email; duplicate course code; duplicate enrollment; and the student enrollment lifecycle. It creates unique student/course values and stores their IDs in environment variables. The final request checks that deleting a nonexistent course returns 404; the supplied route currently appears to return 200, so that request is intentionally expected to expose a defect.

Optional command-line execution using Newman:

```bash
npm install -g newman
newman run postman/Student_Management_SQE_Assignment_3.postman_collection.json \
  -e postman/Student_Management_SQE_Assignment_3.postman_environment.json \
  --reporters cli,json --reporter-json-export evidence/postman-results.json
```

If Postman/Newman is unavailable, use the Postman desktop Collection Runner and capture the run-summary screenshot.

## 6. JMeter performance testing

Only test the locally deployed application. Start Flask before running JMeter.

Two JMeter plans are included:

- `jmeter/students_5_users.jmx`: 5 concurrent virtual users.
- `jmeter/students_20_users.jmx`: 20 concurrent virtual users.

Both plans request the same endpoint (`GET /api/students?status=Active`), with a 2-second ramp-up and 10 iterations per virtual user. Keep the same machine, endpoint, loop count, and other settings for a fair comparison.

Open either `.jmx` file in the JMeter GUI and click Start, or run in non-GUI mode from the project root (adjust the JMeter path if needed):

```bash
/path/to/apache-jmeter-5.6.3/bin/jmeter -n \
  -t jmeter/students_5_users.jmx \
  -l evidence/jmeter_5_users.jtl \
  -e -o evidence/jmeter_5_html

/path/to/apache-jmeter-5.6.3/bin/jmeter -n \
  -t jmeter/students_20_users.jmx \
  -l evidence/jmeter_20_users.jtl \
  -e -o evidence/jmeter_20_html
```

The HTML output directories must not already exist; remove them before rerunning:

```bash
rm -rf evidence/jmeter_5_html evidence/jmeter_20_html
```

Record the **Average Response Time**, **Throughput**, and **Error %** from each run in `jmeter/performance_comparison_template.csv`. Do not invent performance values. Include a short explanation of whether response time/error rate increased and whether throughput scaled with the additional users. Save screenshots of the JMeter Summary Report or HTML dashboard.

## 7. Git and GitHub

From the project root:

```bash
git init
git add .
git commit -m "Add student management application and SQE tests"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
git push -u origin main
```

Create a feature branch and make a meaningful contribution:

```bash
git checkout -b feature/sqe-test-suite
git add tests selenium postman jmeter TESTING_GUIDE.md docs
 git commit -m "Add SQE testing artifacts"
git push -u origin feature/sqe-test-suite
```

On GitHub, open a Pull Request from `feature/sqe-test-suite` into `main`, review it, and merge it. For group marks, each group member should make their own meaningful commit using their own GitHub account. Replace the placeholder remote URL with your actual repository URL.

## 8. Required evidence and final submission checklist

Before exporting the final PDF/report, collect these real outputs:

- [ ] `evidence/unittest.log` showing Python test execution.
- [ ] Selenium log and screenshots in `selenium/screenshots/`.
- [ ] JUnit test report in `junit/target/surefire-reports/`.
- [ ] Postman Collection Runner screenshot (and optionally Newman JSON report).
- [ ] JMeter `.jtl` results, HTML reports, and comparison values for 5 vs 20 users.
- [ ] CFG diagram/complexity and independent paths (provided in the report).
- [ ] GitHub repository URL, feature branch, Pull Request, and commits from group members.
- [ ] Update `docs/test_case_matrix.csv` actual-result/status column after running each black-box test.
- [ ] Add the real screenshots and execution values to the report, then submit the report PDF, scripts, collection, JMeter plans/results, and repository link.

## 9. Notes about observed implementation gaps

The following are code-review findings from the supplied source and should be checked during execution:

1. The student form displays GPA range 0-4 and years 1-4, but the Flask API does not enforce these ranges. The frontend save function also does not explicitly check the numeric range before making the request.
2. The backend checks whether the email field is present but does not validate its format.
3. `get_db()` does not execute `PRAGMA foreign_keys = ON`; SQLite foreign-key constraints are therefore not enforced by default, so invalid enrollment references may be stored.
4. `delete_course()` does not check whether the course exists before returning success, so deleting a nonexistent ID may still return HTTP 200.
5. `remove_enrollment()` similarly returns HTTP 200 even if the enrollment ID does not exist.

These are application defects, not failures in the testing scripts. Include reproduction steps, expected behavior, actual behavior, and screenshots/logs in the defect report after running the tests.
