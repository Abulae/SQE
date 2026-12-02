package edu.sqe.studentmanagement;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.MethodOrderer;
import org.junit.jupiter.api.Order;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.TestMethodOrder;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

import static org.junit.jupiter.api.Assertions.*;

/**
 * JUnit 5 HTTP integration tests for the supplied Python Flask REST API.
 * Start `python backend/app.py` before running `mvn test`.
 */
@TestMethodOrder(MethodOrderer.OrderAnnotation.class)
class StudentManagementApiTest {
    private static final String BASE_URL = System.getProperty("baseUrl", "http://127.0.0.1:5000");
    private static final HttpClient HTTP = HttpClient.newHttpClient();
    private static final ObjectMapper JSON = new ObjectMapper();
    private static final String UNIQUE = UUID.randomUUID().toString().replace("-", "").substring(0, 10);
    private static final String STUDENT_EMAIL = "junit-" + UNIQUE + "@example.com";
    private static final String COURSE_CODE = "JUT" + UNIQUE.substring(0, 7).toUpperCase();

    private static int studentId;
    private static int courseId;
    private static int enrollmentId;

    @BeforeAll
    static void applicationMustBeRunning() throws Exception {
        HttpResponse<String> response = request("GET", "/", null);
        assertEquals(200, response.statusCode(),
                "Flask app must be running at " + BASE_URL + " before JUnit tests start");
    }

    @Test
    @Order(1)
    void listStudentsReturnsJsonArray() throws Exception {
        HttpResponse<String> response = request("GET", "/api/students", null);
        assertEquals(200, response.statusCode());
        assertTrue(JSON.readTree(response.body()).isArray());
        assertTrue(JSON.readTree(response.body()).size() >= 1);
    }

    @Test
    @Order(2)
    void createStudentReturns201() throws Exception {
        Map<String, Object> body = studentBody(STUDENT_EMAIL, "JUnit SQE Student");
        HttpResponse<String> response = request("POST", "/api/students", body);
        assertEquals(201, response.statusCode(), response.body());
        JsonNode data = JSON.readTree(response.body());
        assertTrue(data.hasNonNull("id"));
        studentId = data.get("id").asInt();
        assertTrue(studentId > 0);
    }

    @Test
    @Order(3)
    void getCreatedStudentReturnsExpectedFields() throws Exception {
        HttpResponse<String> response = request("GET", "/api/students/" + studentId, null);
        assertEquals(200, response.statusCode());
        JsonNode data = JSON.readTree(response.body());
        assertEquals(STUDENT_EMAIL, data.get("email").asText());
        assertEquals("JUnit SQE Student", data.get("full_name").asText());
    }

    @Test
    @Order(4)
    void updateStudentReturns200() throws Exception {
        Map<String, Object> body = studentBody(STUDENT_EMAIL, "JUnit SQE Student Updated");
        body.put("year", "3");
        body.put("gpa", "3.75");
        HttpResponse<String> response = request("PUT", "/api/students/" + studentId, body);
        assertEquals(200, response.statusCode(), response.body());
        assertEquals("Student updated", JSON.readTree(response.body()).get("message").asText());
    }

    @Test
    @Order(5)
    void duplicateStudentEmailReturns409() throws Exception {
        Map<String, Object> body = studentBody(STUDENT_EMAIL, "Duplicate JUnit Student");
        HttpResponse<String> response = request("POST", "/api/students", body);
        assertEquals(409, response.statusCode());
        assertTrue(JSON.readTree(response.body()).get("error").asText().contains("Email already exists"));
    }

    @Test
    @Order(6)
    void listCoursesReturnsJsonArray() throws Exception {
        HttpResponse<String> response = request("GET", "/api/courses", null);
        assertEquals(200, response.statusCode());
        assertTrue(JSON.readTree(response.body()).isArray());
        assertTrue(JSON.readTree(response.body()).size() >= 1);
    }

    @Test
    @Order(7)
    void createCourseReturns201() throws Exception {
        Map<String, Object> body = new HashMap<>();
        body.put("code", COURSE_CODE);
        body.put("name", "JUnit Integration Course");
        body.put("credits", 3);
        body.put("instructor", "SQE Test Runner");
        body.put("semester", "Semester 5");
        HttpResponse<String> response = request("POST", "/api/courses", body);
        assertEquals(201, response.statusCode(), response.body());
        courseId = JSON.readTree(response.body()).get("id").asInt();
        assertTrue(courseId > 0);
    }

    @Test
    @Order(8)
    void duplicateCourseCodeReturns409() throws Exception {
        Map<String, Object> body = new HashMap<>();
        body.put("code", COURSE_CODE);
        body.put("name", "Duplicate Course");
        body.put("credits", 3);
        HttpResponse<String> response = request("POST", "/api/courses", body);
        assertEquals(409, response.statusCode());
    }

    @Test
    @Order(9)
    void createEnrollmentReturns201() throws Exception {
        Map<String, Object> body = new HashMap<>();
        body.put("student_id", studentId);
        body.put("course_id", courseId);
        body.put("grade", "A");
        HttpResponse<String> response = request("POST", "/api/enrollments", body);
        assertEquals(201, response.statusCode(), response.body());
    }

    @Test
    @Order(10)
    void duplicateEnrollmentReturns409() throws Exception {
        Map<String, Object> body = new HashMap<>();
        body.put("student_id", studentId);
        body.put("course_id", courseId);
        body.put("grade", "A");
        HttpResponse<String> response = request("POST", "/api/enrollments", body);
        assertEquals(409, response.statusCode());
    }

    @Test
    @Order(11)
    void getStudentEnrollmentsReturnsCreatedEnrollment() throws Exception {
        HttpResponse<String> response = request("GET", "/api/students/" + studentId + "/enrollments", null);
        assertEquals(200, response.statusCode());
        JsonNode rows = JSON.readTree(response.body());
        assertTrue(rows.isArray());
        boolean found = false;
        for (JsonNode row : rows) {
            if (row.get("course_id").asInt() == courseId) {
                enrollmentId = row.get("id").asInt();
                found = true;
                break;
            }
        }
        assertTrue(found, "New enrollment should appear in the student's enrollment list");
        assertTrue(enrollmentId > 0);
    }

    @Test
    @Order(12)
    void deleteEnrollmentReturns200() throws Exception {
        HttpResponse<String> response = request("DELETE", "/api/enrollments/" + enrollmentId, null);
        assertEquals(200, response.statusCode());
        assertEquals("Enrollment removed", JSON.readTree(response.body()).get("message").asText());
    }

    @Test
    @Order(13)
    void deleteStudentReturns200() throws Exception {
        HttpResponse<String> response = request("DELETE", "/api/students/" + studentId, null);
        assertEquals(200, response.statusCode());
        assertEquals("Student deleted", JSON.readTree(response.body()).get("message").asText());
    }

    @Test
    @Order(14)
    void deleteCourseReturns200() throws Exception {
        HttpResponse<String> response = request("DELETE", "/api/courses/" + courseId, null);
        assertEquals(200, response.statusCode());
        assertEquals("Course deleted", JSON.readTree(response.body()).get("message").asText());
    }

    @Test
    @Order(15)
    void dashboardReturnsKpiFields() throws Exception {
        HttpResponse<String> response = request("GET", "/api/stats", null);
        assertEquals(200, response.statusCode());
        JsonNode data = JSON.readTree(response.body());
        assertTrue(data.has("total_students"));
        assertTrue(data.has("active_students"));
        assertTrue(data.has("total_courses"));
        assertTrue(data.has("avg_gpa"));
    }

    private static Map<String, Object> studentBody(String email, String fullName) {
        Map<String, Object> body = new HashMap<>();
        body.put("full_name", fullName);
        body.put("email", email);
        body.put("phone", "03001234567");
        body.put("dob", "2004-05-15");
        body.put("gender", "Other");
        body.put("address", "Peshawar");
        body.put("program", "BSc Software Engineering");
        body.put("year", "2");
        body.put("gpa", "3.25");
        body.put("status", "Active");
        return body;
    }

    private static HttpResponse<String> request(String method, String path, Object body) throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder(URI.create(BASE_URL + path));
        if (body == null) {
            builder.method(method, HttpRequest.BodyPublishers.noBody());
        } else {
            builder.header("Content-Type", "application/json");
            String json = JSON.writeValueAsString(body);
            builder.method(method, HttpRequest.BodyPublishers.ofString(json));
        }
        return HTTP.send(builder.build(), HttpResponse.BodyHandlers.ofString());
    }
}
