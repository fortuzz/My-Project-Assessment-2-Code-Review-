# test_course_model.py
import unittest
import tempfile
import os
import sqlite3
from unittest.mock import Mock, patch
import sys
from datetime import datetime

# Import the CourseModel class
from course_model import CourseModel

class TestCourseModel(unittest.TestCase):
    """Comprehensive test suite for CourseModel class"""
    
    def setUp(self):
        """Set up test environment before each test"""
        # Create a temporary database
        self.test_dir = tempfile.mkdtemp()
        self.test_db_path = os.path.join(self.test_dir, "test.db")
        
        # Create a mock database connection
        self.mock_db = Mock()
        self.course_model = CourseModel(self.mock_db)
        
        # Set up common test data
        self.sample_course = {
            'id': 1,
            'course_code': 'CS101',
            'course_name': 'Introduction to Computer Science',
            'lecturer': 'Dr. Smith',
            'credits': 3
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
        """Test that courses table is created with correct schema"""
        try:
            # Mock the execute method
            self.mock_db.execute.reset_mock()
            
            # Call create_table
            self.course_model.create_table()
            
            # Verify execute was called with correct SQL
            self.mock_db.execute.assert_called_once()
            
            # Check that the SQL contains expected table structure
            call_args = self.mock_db.execute.call_args[0][0]
            self.assertIn("CREATE TABLE IF NOT EXISTS courses", call_args)
            self.assertIn("id INTEGER PRIMARY KEY AUTOINCREMENT", call_args)
            self.assertIn("course_code TEXT NOT NULL UNIQUE", call_args)
            self.assertIn("course_name TEXT NOT NULL", call_args)
            self.assertIn("lecturer TEXT NOT NULL", call_args)
            self.assertIn("credits INTEGER NOT NULL", call_args)
            
            self.log_test_result('test_create_table', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_create_table', 'FAIL', str(e))
            raise
    
    # =========================================================================
    # CRUD OPERATION TESTS
    # =========================================================================
    
    def test_add_course_success(self):
        """Test adding a new course successfully"""
        try:
            # Setup
            course_code = "MATH201"
            course_name = "Advanced Mathematics"
            lecturer = "Dr. Johnson"
            credits = 4
            
            # Execute
            self.course_model.add_course(course_code, course_name, lecturer, credits)
            
            # Verify
            self.mock_db.execute.assert_called_once_with(
                "INSERT INTO courses (course_code, course_name, lecturer, credits) VALUES (?, ?, ?, ?)",
                (course_code, course_name, lecturer, credits)
            )
            
            self.log_test_result('test_add_course_success', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_add_course_success', 'FAIL', str(e))
            raise
    
    def test_add_course_with_special_characters(self):
        """Test adding course with special characters in fields"""
        try:
            # Test data with special characters
            course_code = "CS-101®"
            course_name = "Advanced C++ & Python™"
            lecturer = "Dr. O'Malley-Johnson"
            credits = 3
            
            self.course_model.add_course(course_code, course_name, lecturer, credits)
            
            self.mock_db.execute.assert_called_once_with(
                "INSERT INTO courses (course_code, course_name, lecturer, credits) VALUES (?, ?, ?, ?)",
                (course_code, course_name, lecturer, credits)
            )
            
            self.log_test_result('test_add_course_with_special_characters', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_add_course_with_special_characters', 'FAIL', str(e))
            raise
    
    def test_update_course_success(self):
        """Test updating an existing course"""
        try:
            course_id = 1
            course_code = "UPDATED101"
            course_name = "Updated Course Name"
            lecturer = "Updated Lecturer"
            credits = 5
            
            self.course_model.update_course(course_id, course_code, course_name, lecturer, credits)
            
            self.mock_db.execute.assert_called_once_with(
                "UPDATE courses SET course_code = ?, course_name = ?, lecturer = ?, credits = ? WHERE id = ?",
                (course_code, course_name, lecturer, credits, course_id)
            )
            
            self.log_test_result('test_update_course_success', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_update_course_success', 'FAIL', str(e))
            raise
    
    def test_delete_course_success(self):
        """Test deleting a course"""
        try:
            course_id = 5
            
            self.course_model.delete_course(course_id)
            
            self.mock_db.execute.assert_called_once_with(
                "DELETE FROM courses WHERE id = ?",
                (course_id,)
            )
            
            self.log_test_result('test_delete_course_success', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_delete_course_success', 'FAIL', str(e))
            raise
    
    def test_delete_course_with_invalid_id(self):
        """Test deleting course with invalid ID"""
        try:
            invalid_id = -1
            
            self.course_model.delete_course(invalid_id)
            
            # Should still call execute with the invalid ID
            self.mock_db.execute.assert_called_once_with(
                "DELETE FROM courses WHERE id = ?",
                (invalid_id,)
            )
            
            self.log_test_result('test_delete_course_with_invalid_id', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_delete_course_with_invalid_id', 'FAIL', str(e))
            raise
    
    # =========================================================================
    # DATA RETRIEVAL TESTS
    # =========================================================================
    
    def test_get_all_courses_success(self):
        """Test retrieving all courses"""
        try:
            # Mock database response
            mock_rows = [
                (1, 'CS101', 'Computer Science', 'Dr. Smith', 3),
                (2, 'MATH201', 'Mathematics', 'Dr. Johnson', 4),
                (3, 'PHY301', 'Physics', 'Dr. Brown', 3)
            ]
            self.mock_db.fetchall.return_value = mock_rows
            
            # Execute
            result = self.course_model.get_all_courses()
            
            # Verify
            self.mock_db.fetchall.assert_called_once_with(
                "SELECT id, course_code, course_name, lecturer, credits FROM courses"
            )
            
            # Check result structure and content
            self.assertEqual(len(result), 3)
            self.assertEqual(result[0]['id'], 1)
            self.assertEqual(result[0]['course_code'], 'CS101')
            self.assertEqual(result[0]['course_name'], 'Computer Science')
            self.assertEqual(result[0]['lecturer'], 'Dr. Smith')
            self.assertEqual(result[0]['credits'], 3)
            
            self.log_test_result('test_get_all_courses_success', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_get_all_courses_success', 'FAIL', str(e))
            raise
    
    def test_get_all_courses_empty(self):
        """Test retrieving all courses when table is empty"""
        try:
            # Mock empty response
            self.mock_db.fetchall.return_value = []
            
            result = self.course_model.get_all_courses()
            
            self.mock_db.fetchall.assert_called_once()
            self.assertEqual(result, [])
            
            self.log_test_result('test_get_all_courses_empty', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_get_all_courses_empty', 'FAIL', str(e))
            raise
    
    def test_search_courses_success(self):
        """Test searching courses with matching results"""
        try:
            search_term = "computer"
            mock_rows = [
                (1, 'CS101', 'Computer Science', 'Dr. Smith', 3),
                (4, 'CS201', 'Advanced Computer Programming', 'Dr. Wilson', 4)
            ]
            self.mock_db.fetchall.return_value = mock_rows
            
            result = self.course_model.search_courses(search_term)
            
            # Verify search query with LIKE pattern
            expected_pattern = f"%{search_term}%"
            self.mock_db.fetchall.assert_called_once_with(
                "SELECT id, course_code, course_name, lecturer, credits FROM courses WHERE course_code LIKE ? OR course_name LIKE ? OR lecturer LIKE ?",
                (expected_pattern, expected_pattern, expected_pattern)
            )
            
            self.assertEqual(len(result), 2)
            self.assertEqual(result[0]['course_name'], 'Computer Science')
            
            self.log_test_result('test_search_courses_success', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_search_courses_success', 'FAIL', str(e))
            raise
    
    def test_search_courses_no_results(self):
        """Test searching courses with no matches"""
        try:
            search_term = "nonexistent"
            self.mock_db.fetchall.return_value = []
            
            result = self.course_model.search_courses(search_term)
            
            self.mock_db.fetchall.assert_called_once()
            self.assertEqual(result, [])
            
            self.log_test_result('test_search_courses_no_results', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_search_courses_no_results', 'FAIL', str(e))
            raise
    
    def test_search_courses_special_characters(self):
        """Test searching with special characters in search term"""
        try:
            search_term = "C++ & Python"
            self.mock_db.fetchall.return_value = []
            
            result = self.course_model.search_courses(search_term)
            
            # Should handle special characters in search pattern
            expected_pattern = f"%{search_term}%"
            self.mock_db.fetchall.assert_called_once_with(
                "SELECT id, course_code, course_name, lecturer, credits FROM courses WHERE course_code LIKE ? OR course_name LIKE ? OR lecturer LIKE ?",
                (expected_pattern, expected_pattern, expected_pattern)
            )
            
            self.log_test_result('test_search_courses_special_characters', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_search_courses_special_characters', 'FAIL', str(e))
            raise
    
    def test_get_course_by_id_success(self):
        """Test retrieving course by existing ID"""
        try:
            course_id = 1
            mock_row = (1, 'CS101', 'Computer Science', 'Dr. Smith', 3)
            self.mock_db.fetchone.return_value = mock_row
            
            result = self.course_model.get_course_by_id(course_id)
            
            self.mock_db.fetchone.assert_called_once_with(
                "SELECT id, course_code, course_name, lecturer, credits FROM courses WHERE id = ?",
                (course_id,)
            )
            
            self.assertIsNotNone(result)
            self.assertEqual(result['id'], 1)
            self.assertEqual(result['course_code'], 'CS101')
            
            self.log_test_result('test_get_course_by_id_success', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_get_course_by_id_success', 'FAIL', str(e))
            raise
    
    def test_get_course_by_id_not_found(self):
        """Test retrieving course by non-existent ID"""
        try:
            course_id = 999
            self.mock_db.fetchone.return_value = None
            
            result = self.course_model.get_course_by_id(course_id)
            
            self.mock_db.fetchone.assert_called_once_with(
                "SELECT id, course_code, course_name, lecturer, credits FROM courses WHERE id = ?",
                (course_id,)
            )
            
            self.assertIsNone(result)
            
            self.log_test_result('test_get_course_by_id_not_found', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_get_course_by_id_not_found', 'FAIL', str(e))
            raise
    
    def test_get_course_by_id_invalid(self):
        """Test retrieving course with invalid ID"""
        try:
            invalid_id = 0
            self.mock_db.fetchone.return_value = None
            
            result = self.course_model.get_course_by_id(invalid_id)
            
            self.mock_db.fetchone.assert_called_once_with(
                "SELECT id, course_code, course_name, lecturer, credits FROM courses WHERE id = ?",
                (invalid_id,)
            )
            
            self.assertIsNone(result)
            
            self.log_test_result('test_get_course_by_id_invalid', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_get_course_by_id_invalid', 'FAIL', str(e))
            raise
    
    # =========================================================================
    # BOUNDARY AND EDGE CASE TESTS
    # =========================================================================
    
    def test_add_course_boundary_credits(self):
        """Test adding course with boundary credit values"""
        try:
            # Test minimum credits
            self.course_model.add_course("TEST101", "Test Course", "Dr. Test", 0)
            self.mock_db.execute.assert_called()
            
            # Reset mock for next test
            self.mock_db.reset_mock()
            
            # Test maximum reasonable credits
            self.course_model.add_course("TEST102", "Test Course 2", "Dr. Test", 10)
            self.mock_db.execute.assert_called()
            
            self.log_test_result('test_add_course_boundary_credits', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_add_course_boundary_credits', 'FAIL', str(e))
            raise
    
    def test_add_course_empty_strings(self):
        """Test adding course with empty string fields (should be handled by DB constraints)"""
        try:
            # Note: These should fail at database level due to NOT NULL constraints
            self.course_model.add_course("", "", "", 0)
            
            # Method should still execute the query
            self.mock_db.execute.assert_called_once()
            
            self.log_test_result('test_add_course_empty_strings', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_add_course_empty_strings', 'FAIL', str(e))
            raise
    
    def test_search_courses_empty_term(self):
        """Test searching with empty search term"""
        try:
            empty_term = ""
            self.mock_db.fetchall.return_value = []
            
            result = self.course_model.search_courses(empty_term)
            
            # Should search with "%%" which matches everything
            self.mock_db.fetchall.assert_called_once_with(
                "SELECT id, course_code, course_name, lecturer, credits FROM courses WHERE course_code LIKE ? OR course_name LIKE ? OR lecturer LIKE ?",
                ("%%", "%%", "%%")
            )
            
            self.log_test_result('test_search_courses_empty_term', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_search_courses_empty_term', 'FAIL', str(e))
            raise
    
    def test_search_courses_whitespace_term(self):
        """Test searching with whitespace-only search term"""
        try:
            whitespace_term = "   "
            self.mock_db.fetchall.return_value = []
            
            result = self.course_model.search_courses(whitespace_term)
            
            expected_pattern = f"%{whitespace_term}%"
            self.mock_db.fetchall.assert_called_once_with(
                "SELECT id, course_code, course_name, lecturer, credits FROM courses WHERE course_code LIKE ? OR course_name LIKE ? OR lecturer LIKE ?",
                (expected_pattern, expected_pattern, expected_pattern)
            )
            
            self.log_test_result('test_search_courses_whitespace_term', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_search_courses_whitespace_term', 'FAIL', str(e))
            raise

class IntegrationTestCourseModel(unittest.TestCase):
    """Integration tests with actual database"""
    
    def setUp(self):
        """Set up real database for integration tests"""
        self.test_dir = tempfile.mkdtemp()
        self.test_db_path = os.path.join(self.test_dir, "integration_test.db")
        
        # Create actual database connection
        self.conn = sqlite3.connect(self.test_db_path)
        self.cursor = self.conn.cursor()
        
        # Create mock-like database object
        class RealDB:
            def __init__(self, conn):
                self.conn = conn
                self.cursor = conn.cursor()
            
            def execute(self, query, params=()):
                self.cursor.execute(query, params)
                self.conn.commit()
            
            def fetchall(self, query, params=()):
                self.cursor.execute(query, params)
                return self.cursor.fetchall()
            
            def fetchone(self, query, params=()):
                self.cursor.execute(query, params)
                return self.cursor.fetchone()
        
        self.real_db = RealDB(self.conn)
        self.course_model = CourseModel(self.real_db)
        
        # CourseModel creates table on init
        self.course_model.create_table()
    
    def tearDown(self):
        """Clean up integration test database"""
        self.conn.close()
        import shutil
        shutil.rmtree(self.test_dir)
    
    def test_integration_add_and_retrieve_course(self):
        """Integration test: Add course and retrieve it"""
        try:
            # Add a course
            self.course_model.add_course("INT101", "Integration Test Course", "Dr. Integration", 3)
            
            # Retrieve all courses
            courses = self.course_model.get_all_courses()
            
            # Verify
            self.assertEqual(len(courses), 1)
            self.assertEqual(courses[0]['course_code'], "INT101")
            self.assertEqual(courses[0]['course_name'], "Integration Test Course")
            self.assertEqual(courses[0]['lecturer'], "Dr. Integration")
            self.assertEqual(courses[0]['credits'], 3)
            
            print("✓ Integration test passed: Add and retrieve course")
            
        except Exception as e:
            self.fail(f"Integration test failed: {e}")
    
    def test_integration_search_functionality(self):
        """Integration test: Search functionality with real data"""
        try:
            # Add multiple courses
            test_courses = [
                ("SE101", "Software Engineering", "Dr. Developer", 4),
                ("DB201", "Database Systems", "Dr. Data", 3),
                ("AI301", "Artificial Intelligence", "Dr. Robot", 4)
            ]
            
            for code, name, lecturer, credits in test_courses:
                self.course_model.add_course(code, name, lecturer, credits)
            
            # Search for "Software"
            results = self.course_model.search_courses("Software")
            self.assertEqual(len(results), 1)
            self.assertEqual(results[0]['course_code'], "SE101")
            
            # Search for "Dr."
            results = self.course_model.search_courses("Dr.")
            self.assertEqual(len(results), 3)  # Should find all courses
            
            print("✓ Integration test passed: Search functionality")
            
        except Exception as e:
            self.fail(f"Integration test failed: {e}")

class PerformanceTestCourseModel(unittest.TestCase):
    """Performance tests for CourseModel"""
    
    def setUp(self):
        self.mock_db = Mock()
        self.course_model = CourseModel(self.mock_db)
    
    def test_performance_multiple_operations(self):
        """Test performance of multiple consecutive operations"""
        import time
        
        start_time = time.time()
        
        # Simulate multiple operations
        for i in range(100):
            self.course_model.add_course(f"CODE{i}", f"Course {i}", f"Lecturer {i}", i % 5)
            self.course_model.search_courses(f"Course {i}")
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        # Should complete quickly (adjust threshold as needed)
        self.assertLess(execution_time, 5.0, 
                       f"Performance test failed: {execution_time:.2f}s for 200 operations")
        
        print(f"✓ Performance test passed: {execution_time:.2f}s for 200 operations")

def generate_test_report(test_results):
    """Generate comprehensive test report"""
    report = []
    report.append("=" * 80)
    report.append("COURSE MODEL TEST REPORT")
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
    
    # Detailed results
    report.append("DETAILED RESULTS")
    report.append("-" * 40)
    
    for result in test_results:
        status_icon = "✓" if result['status'] == 'PASS' else "✗"
        report.append(f"{status_icon} {result['test_name']}: {result['status']}")
        if result['error_message']:
            report.append(f"   Error: {result['error_message']}")
    
    return "\n".join(report)

def run_course_model_test_suite():
    """Run the complete CourseModel test suite"""
    # Create test loader
    loader = unittest.TestLoader()
    
    # Load test suites
    unit_tests = loader.loadTestsFromTestCase(TestCourseModel)
    integration_tests = loader.loadTestsFromTestCase(IntegrationTestCourseModel)
    performance_tests = loader.loadTestsFromTestCase(PerformanceTestCourseModel)
    
    # Combine test suites
    complete_suite = unittest.TestSuite([
        unit_tests,
        integration_tests,
        performance_tests
    ])
    
    # Run tests
    print("Running CourseModel Test Suite...")
    print("=" * 60)
    
    runner = unittest.TextTestRunner(verbosity=2, resultclass=unittest.TextTestResult)
    result = runner.run(complete_suite)
    
    # Generate report
    if hasattr(TestCourseModel, 'test_results'):
        report = generate_test_report(TestCourseModel.test_results)
        print("\n" + report)
    
    return result.wasSuccessful()

if __name__ == "__main__":
    print("CourseModel Test Harness")
    print("=" * 50)
    
    if len(sys.argv) > 1:
        # Run specific test
        test_name = sys.argv[1]
        suite = unittest.TestSuite()
        suite.addTest(TestCourseModel(test_name))
        runner = unittest.TextTestRunner(verbosity=2)
        runner.run(suite)
    else:
        # Run all tests
        success = run_course_model_test_suite()
        sys.exit(0 if success else 1)


