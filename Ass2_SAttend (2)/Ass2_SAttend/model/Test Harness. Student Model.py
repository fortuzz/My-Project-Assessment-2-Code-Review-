# test_student_model.py
import unittest
import tempfile
import os
import json
import sqlite3
from unittest.mock import Mock, patch, MagicMock
import sys
from datetime import datetime

# Import the StudentModel class
from student_model import StudentModel

class TestStudentModel(unittest.TestCase):
    """Comprehensive test suite for StudentModel class"""
    
    def setUp(self):
        """Set up test environment before each test"""
        # Create a temporary directory for test files
        self.test_dir = tempfile.mkdtemp()
        self.test_db_path = os.path.join(self.test_dir, "test.db")
        self.test_log_dir = os.path.join(self.test_dir, "logs")
        
        # Create a mock database connection
        self.mock_db = Mock()
        
        # Mock the database methods to return dictionaries
        self.mock_db.fetchone.return_value = {}
        self.mock_db.fetchall.return_value = []
        
        # Create StudentModel instance
        self.student_model = StudentModel(self.mock_db)
        
        # Override log directory for testing
        self.student_model.log_file = os.path.join(self.test_log_dir, "student_audit.log")
        os.makedirs(self.test_log_dir, exist_ok=True)
        
        # Set up common test data
        self.sample_student = {
            'id': 1,
            'student_no': 'S12345',
            'first_name': 'John',
            'last_name': 'Doe',
            'email': 'john.doe@example.com',
            'course_id': 1
        }
        
        # Setup test logging
        self.test_results = []
    
    def tearDown(self):
        """Clean up after each test"""
        import shutil
        shutil.rmtree(self.test_dir)
    
    def log_test_result(self, test_name, status, error_msg=None):
        """Log test results for reporting"""
        self.test_results.append({
            'test_name': test_name,
            'status': status,
            'timestamp': datetime.now().isoformat(),
            'error_message': error_msg
        })
    
    # =========================================================================
    # TABLE CREATION TESTS
    # =========================================================================
    
    def test_create_table(self):
        """Test that students table is created with correct schema"""
        try:
            # Mock the execute method
            self.mock_db.execute.reset_mock()
            
            # Call create_table
            self.student_model.create_table()
            
            # Verify execute was called with correct SQL
            self.mock_db.execute.assert_called_once()
            
            # Check that the SQL contains expected table structure
            call_args = self.mock_db.execute.call_args[0][0]
            self.assertIn("CREATE TABLE IF NOT EXISTS students", call_args)
            self.assertIn("id INTEGER PRIMARY KEY AUTOINCREMENT", call_args)
            self.assertIn("student_no TEXT UNIQUE", call_args)
            self.assertIn("first_name TEXT NOT NULL", call_args)
            self.assertIn("last_name TEXT NOT NULL", call_args)
            self.assertIn("email TEXT NOT NULL UNIQUE", call_args)
            self.assertIn("course_id INTEGER", call_args)
            self.assertIn("FOREIGN KEY(course_id) REFERENCES courses(id)", call_args)
            
            self.log_test_result('test_create_table', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_create_table', 'FAIL', str(e))
            raise
    
    # =========================================================================
    # CRUD OPERATION TESTS
    # =========================================================================
    
    def test_add_student_success(self):
        """Test adding a new student successfully"""
        try:
            # Setup
            student_no = "S12345"
            first_name = "John"
            last_name = "Doe"
            email = "john.doe@example.com"
            course_id = 1
            
            # Execute
            self.student_model.add_student(student_no, first_name, last_name, email, course_id)
            
            # Verify database call
            self.mock_db.execute.assert_called_once_with(
                "INSERT INTO students (student_no, first_name, last_name, email, course_id) VALUES (?, ?, ?, ?, ?)",
                (student_no, first_name, last_name, email, course_id)
            )
            
            # Verify log file was created and contains correct entry
            self.assertTrue(os.path.exists(self.student_model.log_file))
            
            with open(self.student_model.log_file, 'r', encoding='utf-8') as f:
                log_content = f.read()
                self.assertIn("ADD", log_content)
                self.assertIn(student_no, log_content)
                self.assertIn(first_name, log_content)
                self.assertIn(last_name, log_content)
            
            self.log_test_result('test_add_student_success', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_add_student_success', 'FAIL', str(e))
            raise
    
    def test_add_student_with_special_characters(self):
        """Test adding student with special characters in fields"""
        try:
            # Test data with special characters
            student_no = "S-123®"
            first_name = "John-O'Malley"
            last_name = "Doe-Smith"
            email = "john.doe-smith@example.com"
            course_id = 2
            
            self.student_model.add_student(student_no, first_name, last_name, email, course_id)
            
            self.mock_db.execute.assert_called_once_with(
                "INSERT INTO students (student_no, first_name, last_name, email, course_id) VALUES (?, ?, ?, ?, ?)",
                (student_no, first_name, last_name, email, course_id)
            )
            
            self.log_test_result('test_add_student_with_special_characters', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_add_student_with_special_characters', 'FAIL', str(e))
            raise
    
    def test_update_student_success(self):
        """Test updating an existing student"""
        try:
            student_id = 1
            student_no = "UPDATED123"
            first_name = "Jane"
            last_name = "Smith"
            email = "jane.smith@example.com"
            course_id = 3
            
            self.student_model.update_student(student_id, student_no, first_name, last_name, email, course_id)
            
            self.mock_db.execute.assert_called_once_with(
                "UPDATE students SET student_no = ?, first_name = ?, last_name = ?, email = ?, course_id = ? WHERE id = ?",
                (student_no, first_name, last_name, email, course_id, student_id)
            )
            
            # Verify log entry
            self.assertTrue(os.path.exists(self.student_model.log_file))
            
            self.log_test_result('test_update_student_success', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_update_student_success', 'FAIL', str(e))
            raise
    
    def test_delete_student_success(self):
        """Test deleting a student with existing record"""
        try:
            student_id = 5
            
            # Mock the fetchone to return student data for logging
            mock_student_data = {
                "student_no": "S12345",
                "first_name": "John",
                "last_name": "Doe",
                "email": "john.doe@example.com",
                "course_id": 1
            }
            self.mock_db.fetchone.return_value = mock_student_data
            
            self.student_model.delete_student(student_id)
            
            # Verify fetchone was called to get student data for logging
            self.mock_db.fetchone.assert_called_once_with(
                "SELECT student_no, first_name, last_name, email, course_id FROM students WHERE id = ?",
                (student_id,)
            )
            
            # Verify delete was executed
            self.mock_db.execute.assert_called_once_with(
                "DELETE FROM students WHERE id = ?",
                (student_id,)
            )
            
            # Verify log entry
            self.assertTrue(os.path.exists(self.student_model.log_file))
            
            self.log_test_result('test_delete_student_success', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_delete_student_success', 'FAIL', str(e))
            raise
    
    def test_delete_student_not_found(self):
        """Test deleting a student that doesn't exist"""
        try:
            student_id = 999
            
            # Mock fetchone to return None (student not found)
            self.mock_db.fetchone.return_value = None
            
            self.student_model.delete_student(student_id)
            
            # Should still attempt to delete
            self.mock_db.execute.assert_called_once_with(
                "DELETE FROM students WHERE id = ?",
                (student_id,)
            )
            
            self.log_test_result('test_delete_student_not_found', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_delete_student_not_found', 'FAIL', str(e))
            raise
    
    # =========================================================================
    # DATA RETRIEVAL TESTS
    # =========================================================================
    
    def test_get_all_students_success(self):
        """Test retrieving all students with course information"""
        try:
            # Mock database response
            mock_rows = [
                {
                    "id": 1,
                    "student_no": "S1001",
                    "first_name": "Alice",
                    "last_name": "Johnson",
                    "email": "alice@example.com",
                    "course_id": 1,
                    "course_name": "Computer Science"
                },
                {
                    "id": 2,
                    "student_no": "S1002",
                    "first_name": "Bob",
                    "last_name": "Smith",
                    "email": "bob@example.com",
                    "course_id": 2,
                    "course_name": "Mathematics"
                }
            ]
            self.mock_db.fetchall.return_value = mock_rows
            
            # Execute
            result = self.student_model.get_all_students()
            
            # Verify database call
            self.mock_db.fetchall.assert_called_once_with(
                "SELECT s.id, s.student_no, s.first_name, s.last_name, s.email, s.course_id, c.course_name FROM students s LEFT JOIN courses c ON s.course_id = c.id"
            )
            
            # Check result structure and content
            self.assertEqual(len(result), 2)
            self.assertEqual(result[0]['id'], 1)
            self.assertEqual(result[0]['student_no'], 'S1001')
            self.assertEqual(result[0]['name'], 'Alice Johnson')  # Combined name field
            self.assertEqual(result[0]['email'], 'alice@example.com')
            self.assertEqual(result[0]['course'], 'Computer Science')
            
            self.log_test_result('test_get_all_students_success', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_get_all_students_success', 'FAIL', str(e))
            raise
    
    def test_get_all_students_empty(self):
        """Test retrieving all students when table is empty"""
        try:
            # Mock empty response
            self.mock_db.fetchall.return_value = []
            
            result = self.student_model.get_all_students()
            
            self.mock_db.fetchall.assert_called_once()
            self.assertEqual(result, [])
            
            self.log_test_result('test_get_all_students_empty', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_get_all_students_empty', 'FAIL', str(e))
            raise
    
    def test_search_students_success(self):
        """Test searching students with matching results"""
        try:
            search_term = "john"
            mock_rows = [
                (1, 'S1001', 'John', 'Doe', 'john.doe@example.com', 'Computer Science'),
                (3, 'S1003', 'Johnny', 'Smith', 'johnny@example.com', 'Mathematics')
            ]
            self.mock_db.fetchall.return_value = mock_rows
            
            result = self.student_model.search_students(search_term)
            
            # Verify search query with LIKE pattern
            expected_pattern = f"%{search_term}%"
            self.mock_db.fetchall.assert_called_once_with(
                "SELECT s.id, s.student_no, s.first_name, s.last_name, s.email, c.course_name FROM students s LEFT JOIN courses c ON s.course_id = c.id WHERE s.student_no LIKE ? OR s.first_name LIKE ? OR s.last_name LIKE ? OR s.email LIKE ?",
                (expected_pattern, expected_pattern, expected_pattern, expected_pattern)
            )
            
            self.assertEqual(len(result), 2)
            self.assertEqual(result[0]['name'], 'John Doe')
            self.assertEqual(result[1]['name'], 'Johnny Smith')
            
            self.log_test_result('test_search_students_success', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_search_students_success', 'FAIL', str(e))
            raise
    
    def test_search_students_no_results(self):
        """Test searching students with no matches"""
        try:
            search_term = "nonexistent"
            self.mock_db.fetchall.return_value = []
            
            result = self.student_model.search_students(search_term)
            
            self.mock_db.fetchall.assert_called_once()
            self.assertEqual(result, [])
            
            self.log_test_result('test_search_students_no_results', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_search_students_no_results', 'FAIL', str(e))
            raise
    
    def test_get_course_name_success(self):
        """Test retrieving course name by existing ID"""
        try:
            course_id = 1
            mock_row = {"course_name": "Computer Science"}
            self.mock_db.fetchone.return_value = mock_row
            
            result = self.student_model.get_course_name(course_id)
            
            self.mock_db.fetchone.assert_called_once_with(
                "SELECT course_name FROM courses WHERE id = ?",
                (course_id,)
            )
            
            self.assertEqual(result, "Computer Science")
            
            self.log_test_result('test_get_course_name_success', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_get_course_name_success', 'FAIL', str(e))
            raise
    
    def test_get_course_name_not_found(self):
        """Test retrieving course name by non-existent ID"""
        try:
            course_id = 999
            self.mock_db.fetchone.return_value = None
            
            result = self.student_model.get_course_name(course_id)
            
            self.mock_db.fetchone.assert_called_once_with(
                "SELECT course_name FROM courses WHERE id = ?",
                (course_id,)
            )
            
            self.assertEqual(result, "")
            
            self.log_test_result('test_get_course_name_not_found', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_get_course_name_not_found', 'FAIL', str(e))
            raise
    
    # =========================================================================
    # AUDIT LOGGING TESTS
    # =========================================================================
    
    def test_log_action_creates_file(self):
        """Test that log_action creates log file and writes entries"""
        try:
            action = "TEST_ACTION"
            student_data = {"student_no": "S999", "first_name": "Test", "last_name": "User"}
            
            # Ensure log file doesn't exist initially
            if os.path.exists(self.student_model.log_file):
                os.remove(self.student_model.log_file)
            
            self.student_model.log_action(action, student_data)
            
            # Verify log file was created
            self.assertTrue(os.path.exists(self.student_model.log_file))
            
            # Verify log content
            with open(self.student_model.log_file, 'r', encoding='utf-8') as f:
                content = f.read()
                self.assertIn(action, content)
                self.assertIn("S999", content)
                self.assertIn("Test", content)
                self.assertIn("User", content)
            
            self.log_test_result('test_log_action_creates_file', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_log_action_creates_file', 'FAIL', str(e))
            raise
    
    def test_log_action_multiple_entries(self):
        """Test that multiple log entries are appended correctly"""
        try:
            actions = [
                ("ADD", {"student_no": "S001", "first_name": "First"}),
                ("UPDATE", {"student_no": "S001", "first_name": "Updated"}),
                ("DELETE", {"student_no": "S001", "first_name": "First"})
            ]
            
            for action, data in actions:
                self.student_model.log_action(action, data)
            
            # Verify all entries are in the log
            with open(self.student_model.log_file, 'r', encoding='utf-8') as f:
                content = f.read()
                lines = content.strip().split('\n')
                self.assertEqual(len(lines), 3)
                self.assertIn("ADD", lines[0])
                self.assertIn("UPDATE", lines[1])
                self.assertIn("DELETE", lines[2])
            
            self.log_test_result('test_log_action_multiple_entries', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_log_action_multiple_entries', 'FAIL', str(e))
            raise
    
    # =========================================================================
    # BOUNDARY AND EDGE CASE TESTS
    # =========================================================================
    
    def test_add_student_empty_fields(self):
        """Test adding student with empty string fields"""
        try:
            # Note: These should fail at database level due to NOT NULL constraints
            self.student_model.add_student("", "", "", "", None)
            
            # Method should still execute the query
            self.mock_db.execute.assert_called_once()
            
            self.log_test_result('test_add_student_empty_fields', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_add_student_empty_fields', 'FAIL', str(e))
            raise
    
    def test_search_students_empty_term(self):
        """Test searching with empty search term"""
        try:
            empty_term = ""
            self.mock_db.fetchall.return_value = []
            
            result = self.student_model.search_students(empty_term)
            
            # Should search with "%%" which matches everything
            self.mock_db.fetchall.assert_called_once_with(
                "SELECT s.id, s.student_no, s.first_name, s.last_name, s.email, c.course_name FROM students s LEFT JOIN courses c ON s.course_id = c.id WHERE s.student_no LIKE ? OR s.first_name LIKE ? OR s.last_name LIKE ? OR s.email LIKE ?",
                ("%%", "%%", "%%", "%%")
            )
            
            self.log_test_result('test_search_students_empty_term', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_search_students_empty_term', 'FAIL', str(e))
            raise
    
    def test_search_students_sql_injection_attempt(self):
        """Test searching with potential SQL injection strings"""
        try:
            injection_attempt = "'; DROP TABLE students; --"
            self.mock_db.fetchall.return_value = []
            
            result = self.student_model.search_students(injection_attempt)
            
            # Should handle the injection attempt safely via parameterized queries
            expected_pattern = f"%{injection_attempt}%"
            self.mock_db.fetchall.assert_called_once_with(
                "SELECT s.id, s.student_no, s.first_name, s.last_name, s.email, c.course_name FROM students s LEFT JOIN courses c ON s.course_id = c.id WHERE s.student_no LIKE ? OR s.first_name LIKE ? OR s.last_name LIKE ? OR s.email LIKE ?",
                (expected_pattern, expected_pattern, expected_pattern, expected_pattern)
            )
            
            self.log_test_result('test_search_students_sql_injection_attempt', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_search_students_sql_injection_attempt', 'FAIL', str(e))
            raise

class IntegrationTestStudentModel(unittest.TestCase):
    """Integration tests with actual database"""
    
    def setUp(self):
        """Set up real database for integration tests"""
        self.test_dir = tempfile.mkdtemp()
        self.test_db_path = os.path.join(self.test_dir, "integration_test.db")
        self.test_log_dir = os.path.join(self.test_dir, "logs")
        
        # Create actual database connection
        self.conn = sqlite3.connect(self.test_db_path)
        self.cursor = self.conn.cursor()
        
        # Create mock-like database object that returns dictionaries
        class RealDB:
            def __init__(self, conn):
                self.conn = conn
                self.cursor = conn.cursor()
            
            def execute(self, query, params=()):
                self.cursor.execute(query, params)
                self.conn.commit()
            
            def fetchall(self, query, params=()):
                self.cursor.execute(query, params)
                columns = [col[0] for col in self.cursor.description]
                return [dict(zip(columns, row)) for row in self.cursor.fetchall()]
            
            def fetchone(self, query, params=()):
                self.cursor.execute(query, params)
                row = self.cursor.fetchone()
                if row:
                    columns = [col[0] for col in self.cursor.description]
                    return dict(zip(columns, row))
                return None
        
        self.real_db = RealDB(self.conn)
        
        # Create courses table first (for foreign key constraint)
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS courses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                course_code TEXT NOT NULL UNIQUE,
                course_name TEXT NOT NULL,
                lecturer TEXT NOT NULL,
                credits INTEGER NOT NULL
            )
        """)
        
        # Create students table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_no TEXT UNIQUE,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                course_id INTEGER,
                FOREIGN KEY(course_id) REFERENCES courses(id)
            )
        """)
        
        # Insert sample course data
        self.cursor.execute(
            "INSERT INTO courses (course_code, course_name, lecturer, credits) VALUES (?, ?, ?, ?)",
            ("CS101", "Computer Science", "Dr. Smith", 3)
        )
        self.cursor.execute(
            "INSERT INTO courses (course_code, course_name, lecturer, credits) VALUES (?, ?, ?, ?)",
            ("MATH101", "Mathematics", "Dr. Johnson", 4)
        )
        
        self.conn.commit()
        
        # Create StudentModel instance
        self.student_model = StudentModel(self.real_db)
        self.student_model.log_file = os.path.join(self.test_log_dir, "student_audit.log")
        os.makedirs(self.test_log_dir, exist_ok=True)
    
    def tearDown(self):
        """Clean up integration test database"""
        self.conn.close()
        import shutil
        shutil.rmtree(self.test_dir)
    
    def test_integration_add_and_retrieve_student(self):
        """Integration test: Add student and retrieve it"""
        try:
            # Add a student
            self.student_model.add_student("S1001", "Alice", "Johnson", "alice@example.com", 1)
            
            # Retrieve all students
            students = self.student_model.get_all_students()
            
            # Verify
            self.assertEqual(len(students), 1)
            self.assertEqual(students[0]['student_no'], "S1001")
            self.assertEqual(students[0]['name'], "Alice Johnson")
            self.assertEqual(students[0]['email'], "alice@example.com")
            self.assertEqual(students[0]['course'], "Computer Science")
            
            # Verify log was created
            self.assertTrue(os.path.exists(self.student_model.log_file))
            
            print("✓ Integration test passed: Add and retrieve student")
            
        except Exception as e:
            self.fail(f"Integration test failed: {e}")
    
    def test_integration_search_functionality(self):
        """Integration test: Search functionality with real data"""
        try:
            # Add multiple students
            test_students = [
                ("S1001", "John", "Doe", "john@example.com", 1),
                ("S1002", "Jane", "Smith", "jane@example.com", 2),
                ("S1003", "Bob", "Johnson", "bob@example.com", 1)
            ]
            
            for student_no, first_name, last_name, email, course_id in test_students:
                self.student_model.add_student(student_no, first_name, last_name, email, course_id)
            
            # Search for "John"
            results = self.student_model.search_students("John")
            self.assertEqual(len(results), 2)  # John Doe and Bob Johnson
            
            # Search by student number
            results = self.student_model.search_students("S1001")
            self.assertEqual(len(results), 1)
            self.assertEqual(results[0]['name'], "John Doe")
            
            # Search by email
            results = self.student_model.search_students("jane@example.com")
            self.assertEqual(len(results), 1)
            self.assertEqual(results[0]['name'], "Jane Smith")
            
            print("✓ Integration test passed: Search functionality")
            
        except Exception as e:
            self.fail(f"Integration test failed: {e}")
    
    def test_integration_update_student(self):
        """Integration test: Update student information"""
        try:
            # Add a student
            self.student_model.add_student("S1001", "John", "Doe", "john@example.com", 1)
            
            # Update the student
            self.student_model.update_student(1, "S1001", "Johnny", "Doe", "johnny@example.com", 2)
            
            # Verify update
            students = self.student_model.get_all_students()
            self.assertEqual(students[0]['name'], "Johnny Doe")
            self.assertEqual(students[0]['course'], "Mathematics")  # Should now be Math course
            
            print("✓ Integration test passed: Update student")
            
        except Exception as e:
            self.fail(f"Integration test failed: {e}")
    
    def test_integration_delete_student(self):
        """Integration test: Delete a student"""
        try:
            # Add a student
            self.student_model.add_student("S1001", "John", "Doe", "john@example.com", 1)
            
            # Verify student exists
            students_before = self.student_model.get_all_students()
            self.assertEqual(len(students_before), 1)
            
            # Delete the student
            self.student_model.delete_student(1)
            
            # Verify student is gone
            students_after = self.student_model.get_all_students()
            self.assertEqual(len(students_after), 0)
            
            # Verify deletion was logged
            with open(self.student_model.log_file, 'r', encoding='utf-8') as f:
                log_content = f.read()
                self.assertIn("DELETE", log_content)
                self.assertIn("S1001", log_content)
            
            print("✓ Integration test passed: Delete student")
            
        except Exception as e:
            self.fail(f"Integration test failed: {e}")

class PerformanceTestStudentModel(unittest.TestCase):
    """Performance tests for StudentModel"""
    
    def setUp(self):
        self.mock_db = Mock()
        self.mock_db.fetchall.return_value = []
        self.mock_db.fetchone.return_value = {}
        
        self.student_model = StudentModel(self.mock_db)
        # Use temporary directory for logs
        self.test_dir = tempfile.mkdtemp()
        self.student_model.log_file = os.path.join(self.test_dir, "test_perf.log")
    
    def tearDown(self):
        import shutil
        shutil.rmtree(self.test_dir)
    
    def test_performance_multiple_operations(self):
        """Test performance of multiple consecutive operations"""
        import time
        
        start_time = time.time()
        
        # Simulate multiple operations
        for i in range(50):
            self.student_model.add_student(f"S{i:05d}", f"First{i}", f"Last{i}", f"student{i}@example.com", i % 3)
            self.student_model.search_students(f"First{i}")
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        # Should complete quickly (adjust threshold as needed)
        self.assertLess(execution_time, 3.0, 
                       f"Performance test failed: {execution_time:.2f}s for 100 operations")
        
        print(f"✓ Performance test passed: {execution_time:.2f}s for 100 operations")

def generate_test_report(test_results):
    """Generate comprehensive test report"""
    report = []
    report.append("=" * 80)
    report.append("STUDENT MODEL TEST REPORT")
    report.append("=" * 80)
    report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report.append("")
    
    # Summary statistics
    total_tests = len(test_results)
    passed_tests = len([r for r in test_results if r['status'] == 'PASS'])
    failed_tests = len([r for r in test_results if r['status'] == 'FAIL'])
    
    report.append("SUMMARY")
    report.append("-" * 40)
    report.append(f"Total Tests: {total_tests}")
    report.append(f"Passed: {passed_tests}")
    report.append(f"Failed: {failed_tests}")
    report.append(f"Success Rate: {(passed_tests/total_tests*100):.1f}%")
    report.append("")
    
    # Test categories breakdown
    categories = {}
    for result in test_results:
        category = result['test_name'].split('_')[1] if '_' in result['test_name'] else 'other'
        if category not in categories:
            categories[category] = {'total': 0, 'passed': 0}
        categories[category]['total'] += 1
        if result['status'] == 'PASS':
            categories[category]['passed'] += 1
    
    report.append("CATEGORY BREAKDOWN")
    report.append("-" * 40)
    for category, stats in categories.items():
        success_rate = (stats['passed'] / stats['total'] * 100) if stats['total'] > 0 else 0
        report.append(f"{category.upper():<15} {stats['passed']}/{stats['total']} ({success_rate:.1f}%)")
    report.append("")
    
    # Detailed results
    report.append("DETAILED RESULTS")
    report.append("-" * 40)
    
    for result in test_results:
        status_icon = "✓" if result['status'] == 'PASS' else "✗"
        report.append(f"{status_icon} {result['test_name']}: {result['status']}")
        if result['error_message']:
            report.append(f"   Error: {result['error_message']}")
    
    return "\n".join(report)

def run_student_model_test_suite():
    """Run the complete StudentModel test suite"""
    # Create test loader
    loader = unittest.TestLoader()
    
    # Load test suites
    unit_tests = loader.loadTestsFromTestCase(TestStudentModel)
    integration_tests = loader.loadTestsFromTestCase(IntegrationTestStudentModel)
    performance_tests = loader.loadTestsFromTestCase(PerformanceTestStudentModel)
    
    # Combine test suites
    complete_suite = unittest.TestSuite([
        unit_tests,
        integration_tests,
        performance_tests
    ])
    
    # Run tests
    print("Running StudentModel Test Suite...")
    print("=" * 60)
    
    runner = unittest.TextTestRunner(verbosity=2, resultclass=unittest.TextTestResult)
    result = runner.run(complete_suite)
    
    # Generate report
    if hasattr(TestStudentModel, 'test_results'):
        report = generate_test_report(TestStudentModel.test_results)
        print("\n" + report)
    
    return result.wasSuccessful()

if __name__ == "__main__":
    print("StudentModel Test Harness")
    print("=" * 50)
    
    if len(sys.argv) > 1:
        # Run specific test
        test_name = sys.argv[1]
        suite = unittest.TestSuite()
        suite.addTest(TestStudentModel(test_name))
        runner = unittest.TextTestRunner(verbosity=2)
        runner.run(suite)
    else:
        # Run all tests
        success = run_student_model_test_suite()
        sys.exit(0 if success else 1)