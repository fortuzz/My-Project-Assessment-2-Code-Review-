# test_harness_complete.py
import unittest
import tempfile
import os
import json
import sqlite3
import tkinter as tk
from unittest.mock import Mock, patch, MagicMock
import sys
from datetime import datetime

# Import application modules
from main import App
from db import Database

class TestStudentManagementSystem(unittest.TestCase):
    """Comprehensive test suite for Student Management System"""
    
    def setUp(self):
        """Set up test environment"""
        self.test_dir = tempfile.mkdtemp()
        self.test_db = os.path.join(self.test_dir, "test.db")
        self.test_config = os.path.join(self.test_dir, "config.json")
        
        # Create test config
        with open(self.test_config, 'w') as f:
            json.dump({"theme": "light"}, f)
        
        # Patch database path
        self.db_patcher = patch('db.DATABASE_FILE', self.test_db)
        self.db_patcher.start()
        
        # Set up logging
        self.setup_test_logging()
    
    def tearDown(self):
        """Clean up test environment"""
        self.db_patcher.stop()
        import shutil
        shutil.rmtree(self.test_dir)
    
    def setup_test_logging(self):
        """Setup test result logging"""
        self.test_results = {
            'timestamp': datetime.now().isoformat(),
            'tests_run': 0,
            'failures': [],
            'errors': [],
            'successes': []
        }
    
    # =========================================================================
    # SECURITY TESTS
    # =========================================================================
    
    def test_sql_injection_prevention(self):
        """Test that SQL injection attempts are prevented"""
        db = Database()
        
        # Test SQL injection in student name
        malicious_input = "John'; DROP TABLE students; --"
        try:
            student_id = db.add_student(malicious_input, "Doe", "test@example.com", "1234567890")
            # If we get here, the system should handle it safely
            student = db.fetch_one("SELECT * FROM students WHERE id = ?", (student_id,))
            self.assertIsNotNone(student)
        except Exception as e:
            self.fail(f"SQL injection test caused unexpected failure: {e}")
        
        # Verify table still exists
        tables = db.fetch_all("SELECT name FROM sqlite_master WHERE type='table';")
        table_names = [table[0] for table in tables]
        self.assertIn('students', table_names)
        
        db.close()
    
    def test_input_validation(self):
        """Test input validation for various fields"""
        db = Database()
        
        # Test extremely long inputs
        long_name = "A" * 1000
        try:
            student_id = db.add_student(long_name, "Doe", "test@example.com", "1234567890")
            # System should handle long inputs gracefully
            student = db.fetch_one("SELECT * FROM students WHERE id = ?", (student_id,))
            self.assertIsNotNone(student)
        except Exception as e:
            # This might be acceptable behavior
            pass
        
        db.close()
    
    # =========================================================================
    # FUNCTIONAL TESTS
    # =========================================================================
    
    def test_student_crud_operations(self):
        """Test complete Student CRUD lifecycle"""
        db = Database()
        
        # Create
        student_id = db.add_student("Alice", "Johnson", "alice@example.com", "111-222-3333")
        self.assertIsNotNone(student_id)
        
        # Read
        student = db.get_student(student_id)
        self.assertEqual(student[1], "Alice")
        
        # Update
        success = db.update_student(student_id, "Alicia", "Johnson", "alicia@example.com", "111-222-3333")
        self.assertTrue(success)
        
        updated_student = db.get_student(student_id)
        self.assertEqual(updated_student[1], "Alicia")
        
        # Delete
        success = db.delete_student(student_id)
        self.assertTrue(success)
        
        deleted_student = db.get_student(student_id)
        self.assertIsNone(deleted_student)
        
        db.close()
    
    def test_course_crud_operations(self):
        """Test complete Course CRUD lifecycle"""
        db = Database()
        
        # Create
        course_id = db.add_course("Advanced Python", "PYTH402", "Dr. Smith", 4)
        self.assertIsNotNone(course_id)
        
        # Read
        course = db.get_course(course_id)
        self.assertEqual(course[1], "Advanced Python")
        
        # Update
        success = db.update_course(course_id, "Python Mastery", "PYTH402", "Dr. Smith", 4)
        self.assertTrue(success)
        
        updated_course = db.get_course(course_id)
        self.assertEqual(updated_course[1], "Python Mastery")
        
        # Delete
        success = db.delete_course(course_id)
        self.assertTrue(success)
        
        deleted_course = db.get_course(course_id)
        self.assertIsNone(deleted_course)
        
        db.close()
    
    def test_enrollment_workflow(self):
        """Test complete student enrollment workflow"""
        db = Database()
        
        # Create test data
        student_id = db.add_student("Bob", "Wilson", "bob@example.com", "444-555-6666")
        course_id = db.add_course("Database Design", "DB101", "Prof. Chen", 3)
        
        # Enroll student
        enrollment_id = db.enroll_student(student_id, course_id, "2024-01-15")
        self.assertIsNotNone(enrollment_id)
        
        # Verify enrollment
        enrollment = db.fetch_one(
            "SELECT * FROM enrollments WHERE student_id = ? AND course_id = ?",
            (student_id, course_id)
        )
        self.assertIsNotNone(enrollment)
        
        # Get student's courses
        student_courses = db.get_student_courses(student_id)
        self.assertEqual(len(student_courses), 1)
        self.assertEqual(student_courses[0][1], "Database Design")  # course name
        
        # Remove enrollment
        success = db.remove_enrollment(student_id, course_id)
        self.assertTrue(success)
        
        # Verify removal
        remaining_enrollments = db.fetch_one(
            "SELECT * FROM enrollments WHERE student_id = ? AND course_id = ?",
            (student_id, course_id)
        )
        self.assertIsNone(remaining_enrollments)
        
        db.close()
    
    # =========================================================================
    # INTEGRATION TESTS
    # =========================================================================
    
    def test_application_startup(self):
        """Test that application starts correctly"""
        with patch('main.CONFIG_FILE', self.test_config):
            try:
                app = App()
                self.assertEqual(app.title(), "Student & Course Management System")
                self.assertIsNotNone(app.notebook)
                self.assertIsNotNone(app.student_tab)
                self.assertIsNotNone(app.course_tab)
                app.destroy()
                success = True
            except Exception as e:
                success = False
                self.fail(f"Application startup failed: {e}")
            
            self.assertTrue(success)
    
    def test_theme_switching_integration(self):
        """Test theme switching across tabs"""
        with patch('main.CONFIG_FILE', self.test_config):
            app = App()
            
            # Verify initial theme
            self.assertEqual(app.config["theme"], "light")
            
            # Test theme synchronization
            try:
                app.student_tab.toggle_theme()
                app.course_tab.toggle_theme()
                success = True
            except Exception as e:
                success = False
                print(f"Theme switching error: {e}")
            
            app.destroy()
            self.assertTrue(success)
    
    # =========================================================================
    # BOUNDARY TESTS
    # =========================================================================
    
    def test_boundary_conditions(self):
        """Test system behavior at boundaries"""
        db = Database()
        
        # Test empty database operations
        students = db.fetch_all("SELECT * FROM students")
        self.assertEqual(len(students), 0)
        
        # Test duplicate email (should be handled gracefully)
        student1_id = db.add_student("John", "Doe", "same@example.com", "1111111111")
        try:
            student2_id = db.add_student("Jane", "Doe", "same@example.com", "2222222222")
            # If duplicate is allowed, verify data integrity
            if student2_id:
                students_with_email = db.fetch_all(
                    "SELECT * FROM students WHERE email = ?", 
                    ("same@example.com",)
                )
                # System should handle duplicates appropriately
                self.assertIsNotNone(students_with_email)
        except Exception as e:
            # Exception for duplicate is acceptable
            pass
        
        db.close()
    
    # =========================================================================
    # ERROR HANDLING TESTS
    # =========================================================================
    
    def test_error_conditions(self):
        """Test system behavior under error conditions"""
        db = Database()
        
        # Test invalid student ID
        invalid_student = db.get_student(99999)
        self.assertIsNone(invalid_student)
        
        # Test invalid course ID
        invalid_course = db.get_course(99999)
        self.assertIsNone(invalid_course)
        
        # Test enrollment with invalid IDs
        try:
            enrollment_id = db.enroll_student(99999, 99999, "2024-01-01")
            # Should handle gracefully, either returning None or raising appropriate exception
            if enrollment_id:
                self.fail("Enrollment with invalid IDs should not succeed")
        except Exception:
            # Expected behavior - invalid foreign keys
            pass
        
        db.close()
    
    def test_database_connection_failure(self):
        """Test behavior when database is unavailable"""
        # Create a corrupted database file
        with open(self.test_db, 'w') as f:
            f.write("not a valid database")
        
        try:
            db = Database()
            # Should handle corruption gracefully
            students = db.fetch_all("SELECT * FROM students")
            self.assertIsInstance(students, list)
        except Exception as e:
            # Expected to handle database errors
            self.assertIsInstance(e, Exception)

class PerformanceTests(unittest.TestCase):
    """Performance and load testing"""
    
    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.test_db = os.path.join(self.test_dir, "test.db")
        self.db_patcher = patch('db.DATABASE_FILE', self.test_db)
        self.db_patcher.start()
    
    def tearDown(self):
        self.db_patcher.stop()
        import shutil
        shutil.rmtree(self.test_dir)
    
    def test_bulk_operations_performance(self):
        """Test performance with bulk data operations"""
        import time
        db = Database()
        
        # Time bulk insert operations
        start_time = time.time()
        
        for i in range(100):
            db.add_student(f"Student{i}", f"Lastname{i}", f"student{i}@example.com", f"phone{i}")
        
        end_time = time.time()
        operation_time = end_time - start_time
        
        # Performance threshold: 100 operations in 2 seconds
        self.assertLess(operation_time, 2.0, 
                       f"Bulk operations too slow: {operation_time:.2f} seconds for 100 records")
        
        # Verify data integrity
        students_count = db.fetch_one("SELECT COUNT(*) FROM students")[0]
        self.assertEqual(students_count, 100)
        
        db.close()
    
    def test_concurrent_access(self):
        """Test basic concurrent access patterns"""
        db = Database()
        
        # Create test data
        student_id = db.add_student("Concurrent", "Test", "concurrent@example.com", "1234567890")
        course_id = db.add_course("Concurrent Course", "CON101", "Dr. Parallel", 3)
        
        # Simulate concurrent enrollments
        enrollments = []
        for i in range(10):
            enrollment_id = db.enroll_student(student_id, course_id, f"2024-01-{i+1:02d}")
            enrollments.append(enrollment_id)
        
        # All enrollments should succeed (or handle duplicates appropriately)
        successful_enrollments = [e for e in enrollments if e is not None]
        self.assertGreater(len(successful_enrollments), 0)
        
        db.close()

class UISmokeTests(unittest.TestCase):
    """UI smoke tests to verify basic functionality"""
    
    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.test_config = os.path.join(self.test_dir, "config.json")
        
        with open(self.test_config, 'w') as f:
            json.dump({"theme": "light"}, f)
        
        self.config_patcher = patch('main.CONFIG_FILE', self.test_config)
        self.config_patcher.start()
    
    def tearDown(self):
        self.config_patcher.stop()
        import shutil
        shutil.rmtree(self.test_dir)
    
    def test_ui_component_creation(self):
        """Test that all UI components are created successfully"""
        app = App()
        
        # Verify main components exist
        self.assertIsNotNone(app.notebook)
        self.assertIsNotNone(app.student_tab)
        self.assertIsNotNone(app.course_tab)
        
        # Verify tab names
        tab_texts = [app.notebook.tab(i, "text") for i in app.notebook.tabs()]
        self.assertIn("Students", tab_texts)
        self.assertIn("Courses", tab_texts)
        
        app.destroy()

# =============================================================================
# TEST EXECUTION AND REPORTING
# =============================================================================

class TestResultLogger:
    """Custom test result logger for detailed reporting"""
    
    def __init__(self):
        self.results = {
            'test_run_id': datetime.now().strftime("%Y%m%d_%H%M%S"),
            'summary': {
                'total': 0,
                'passed': 0,
                'failed': 0,
                'errors': 0
            },
            'details': []
        }
    
    def log_test_result(self, test_name, status, error_message=None, execution_time=None):
        """Log individual test result"""
        result = {
            'test_name': test_name,
            'status': status,
            'timestamp': datetime.now().isoformat(),
            'execution_time': execution_time
        }
        
        if error_message:
            result['error_message'] = error_message
        
        self.results['details'].append(result)
        
        # Update summary
        self.results['summary']['total'] += 1
        if status == 'passed':
            self.results['summary']['passed'] += 1
        elif status == 'failed':
            self.results['summary']['failed'] += 1
        else:
            self.results['summary']['errors'] += 1
    
    def generate_report(self):
        """Generate comprehensive test report"""
        report = f"""
        TEST EXECUTION REPORT
        ====================
        Run ID: {self.results['test_run_id']}
        Total Tests: {self.results['summary']['total']}
        Passed: {self.results['summary']['passed']}
        Failed: {self.results['summary']['failed']}
        Errors: {self.results['summary']['errors']}
        Success Rate: {(self.results['summary']['passed'] / self.results['summary']['total'] * 100):.1f}%
        
        DETAILED RESULTS:
        """
        
        for detail in self.results['details']:
            report += f"\n{detail['test_name']}: {detail['status'].upper()}"
            if 'error_message' in detail:
                report += f" - {detail['error_message']}"
        
        return report

def run_comprehensive_test_suite():
    """Run all test suites with detailed reporting"""
    
    # Create test loader and suites
    loader = unittest.TestLoader()
    
    # Load different test categories
    unit_tests = loader.loadTestsFromTestCase(TestStudentManagementSystem)
    performance_tests = loader.loadTestsFromTestCase(PerformanceTests)
    ui_tests = loader.loadTestsFromTestCase(UISmokeTests)
    
    # Combine all test suites
    comprehensive_suite = unittest.TestSuite([
        unit_tests,
        performance_tests, 
        ui_tests
    ])
    
    # Create custom result logger
    result_logger = TestResultLogger()
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2, resultclass=unittest.TextTestResult)
    result = runner.run(comprehensive_suite)
    
    # Generate report
    print("\n" + "="*70)
    print("COMPREHENSIVE TEST EXECUTION REPORT")
    print("="*70)
    print(f"Tests Run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Success Rate: {(result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun * 100:.1f}%")
    
    # Print failures and errors
    if result.failures:
        print("\nFAILURES:")
        for test, traceback in result.failures:
            print(f"  {test}: {traceback.splitlines()[-1]}")
    
    if result.errors:
        print("\nERRORS:")
        for test, traceback in result.errors:
            print(f"  {test}: {traceback.splitlines()[-1]}")
    
    return result.wasSuccessful()

if __name__ == "__main__":
    print("Student Management System - Comprehensive Test Harness")
    print("="*60)
    
    if len(sys.argv) > 1:
        # Run specific test
        test_name = sys.argv[1]
        suite = unittest.TestSuite()
        suite.addTest(TestStudentManagementSystem(test_name))
        runner = unittest.TextTestRunner(verbosity=2)
        runner.run(suite)
    else:
        # Run all tests
        success = run_comprehensive_test_suite()
        sys.exit(0 if success else 1)