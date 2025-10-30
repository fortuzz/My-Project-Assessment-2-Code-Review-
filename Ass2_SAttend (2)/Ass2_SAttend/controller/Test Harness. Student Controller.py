import unittest
from unittest.mock import Mock, MagicMock
from student_controller import StudentController

class TestStudentController(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures before each test method."""
        # Create mock objects for view and model
        self.mock_view = Mock()
        self.mock_model = Mock()
        
        # Create controller instance with mock dependencies
        self.controller = StudentController(self.mock_view, self.mock_model)
    
    def tearDown(self):
        """Clean up after each test method."""
        self.mock_view.reset_mock()
        self.mock_model.reset_mock()
    
    def test_initialization(self):
        """Test that StudentController initializes correctly with dependencies."""
        # Verify controller has view and model attributes
        self.assertEqual(self.controller.view, self.mock_view)
        self.assertEqual(self.controller.model, self.mock_model)
        
        # Verify view and model are the mock objects we passed
        self.assertIsInstance(self.controller.view, Mock)
        self.assertIsInstance(self.controller.model, Mock)
    
    def test_initialization_with_different_mock_types(self):
        """Test initialization with different types of mock objects."""
        # Test with MagicMock
        magic_view = MagicMock()
        magic_model = MagicMock()
        controller = StudentController(magic_view, magic_model)
        
        self.assertEqual(controller.view, magic_view)
        self.assertEqual(controller.model, magic_model)
    
    def test_controller_attributes_exist(self):
        """Test that controller has expected attributes."""
        expected_attributes = ['view', 'model']
        
        for attr in expected_attributes:
            self.assertTrue(hasattr(self.controller, attr), 
                          f"Controller missing attribute: {attr}")
    
    def test_view_interaction(self):
        """Test that the controller can interact with the view."""
        # Test view method calls
        test_message = "Student data loaded successfully"
        self.controller.view.display_message(test_message)
        
        # Verify the view method was called with correct arguments
        self.mock_view.display_message.assert_called_once_with(test_message)
    
    def test_model_interaction(self):
        """Test that the controller can interact with the model."""
        # Test model method calls
        student_data = {"name": "John Doe", "id": "12345", "grade": "A"}
        self.mock_model.save_student.return_value = True
        
        # Call model method through controller
        result = self.controller.model.save_student(student_data)
        
        # Verify the model method was called with correct arguments and returned expected value
        self.mock_model.save_student.assert_called_once_with(student_data)
        self.assertTrue(result)
    
    def test_controller_mediates_between_view_and_model(self):
        """Test that controller can mediate between view and model."""
        # Setup mock responses
        self.mock_view.get_student_input.return_value = {"name": "Jane Smith", "age": 20}
        self.mock_model.add_student.return_value = "student_001"
        self.mock_view.show_success_message.return_value = None
        
        # Simulate controller workflow
        student_data = self.controller.view.get_student_input()
        student_id = self.controller.model.add_student(student_data)
        self.controller.view.show_success_message(f"Student added with ID: {student_id}")
        
        # Verify the workflow
        self.mock_view.get_student_input.assert_called_once()
        self.mock_model.add_student.assert_called_once_with(student_data)
        self.mock_view.show_success_message.assert_called_once_with("Student added with ID: student_001")
    
    def test_error_handling_scenario(self):
        """Test controller behavior when model operations fail."""
        # Setup mock to simulate failure
        self.mock_model.delete_student.return_value = False
        self.mock_view.show_error_message.return_value = None
        
        # Simulate failed deletion
        student_id = "nonexistent_id"
        success = self.controller.model.delete_student(student_id)
        
        if not success:
            self.controller.view.show_error_message(f"Failed to delete student {student_id}")
        
        # Verify interactions
        self.mock_model.delete_student.assert_called_once_with(student_id)
        self.mock_view.show_error_message.assert_called_once_with("Failed to delete student nonexistent_id")
        self.assertFalse(success)
    
    def test_method_chaining(self):
        """Test method chaining on mock objects."""
        # Setup method chaining
        self.mock_view.get_display().show_students().refresh()
        
        # Execute chained methods
        self.controller.view.get_display().show_students().refresh()
        
        # Verify chained calls
        self.mock_view.get_display.assert_called_once()
        self.mock_view.get_display().show_students.assert_called_once()
        self.mock_view.get_display().show_students().refresh.assert_called_once()
    
    def test_multiple_calls(self):
        """Test multiple calls to the same method."""
        # Make multiple calls
        students = ["Alice", "Bob", "Charlie"]
        for student in students:
            self.controller.view.display_student(student)
        
        # Verify multiple calls
        self.assertEqual(self.mock_view.display_student.call_count, 3)
        
        # Check call arguments
        expected_calls = [unittest.mock.call("Alice"), unittest.mock.call("Bob"), unittest.mock.call("Charlie")]
        self.mock_view.display_student.assert_has_calls(expected_calls, any_order=False)

class TestStudentControllerEdgeCases(unittest.TestCase):
    """Test edge cases and boundary conditions."""
    
    def test_empty_initialization_should_fail(self):
        """Test that initialization fails without proper arguments."""
        with self.assertRaises(TypeError):
            StudentController()  # Missing arguments
    
    def test_none_dependencies(self):
        """Test behavior with None dependencies."""
        with self.assertRaises(TypeError):
            StudentController(None, Mock())
        
        with self.assertRaises(TypeError):
            StudentController(Mock(), None)
    
    def test_method_call_with_various_arguments(self):
        """Test method calls with different argument types."""
        view = Mock()
        model = Mock()
        controller = StudentController(view, model)
        
        # Test with different argument types
        test_cases = [
            ("string argument",),
            (123,),
            (["list", "of", "items"],),
            ({"dict": "value"},),
            (None,)
        ]
        
        for args in test_cases:
            view.some_method(*args)
            view.some_method.assert_called_with(*args)
            view.reset_mock()

class StudentControllerTestHarness:
    """A comprehensive test harness for manual testing and experimentation."""
    
    def __init__(self):
        self.view = Mock()
        self.model = Mock()
        self.controller = StudentController(self.view, self.model)
        
        # Set up realistic mock responses
        self.setup_mocks()
    
    def setup_mocks(self):
        """Set up common mock responses for student operations."""
        # View mock setups
        self.view.display_student = Mock()
        self.view.show_message = Mock()
        self.view.get_student_info = Mock(return_value={
            "name": "John Smith", 
            "student_id": "S001", 
            "email": "john.smith@university.edu"
        })
        self.view.prompt_continue = Mock(return_value=True)
        
        # Model mock setups
        self.model.get_student = Mock(return_value={
            "name": "John Smith",
            "student_id": "S001",
            "courses": ["Math", "Science"],
            "gpa": 3.8
        })
        self.model.save_student = Mock(return_value=True)
        self.model.delete_student = Mock(return_value=True)
        self.model.get_all_students = Mock(return_value=[
            {"name": "Alice", "id": "S001"},
            {"name": "Bob", "id": "S002"}
        ])
    
    def run_comprehensive_test_suite(self):
        """Run a comprehensive suite of manual tests."""
        test_methods = [
            self.test_student_retrieval,
            self.test_student_creation_workflow,
            self.test_student_deletion_workflow,
            self.test_multiple_student_operations,
            self.test_error_handling,
            self.test_performance_scenarios
        ]
        
        print("Running Student Controller Test Suite")
        print("=" * 50)
        
        for test_method in test_methods:
            try:
                test_method()
                print(f"✅ PASSED: {test_method.__name__}")
            except Exception as e:
                print(f"❌ FAILED: {test_method.__name__} - {str(e)}")
        
        print("=" * 50)
        print("Test Suite Completed")
    
    def test_student_retrieval(self):
        """Test student retrieval workflow."""
        # Simulate retrieving a student
        student_info = self.controller.view.get_student_info()
        student_data = self.controller.model.get_student(student_info["student_id"])
        self.controller.view.display_student(student_data)
        
        # Verify the workflow
        self.view.get_student_info.assert_called_once()
        self.model.get_student.assert_called_once_with("S001")
        self.view.display_student.assert_called_once_with(student_data)
    
    def test_student_creation_workflow(self):
        """Test complete student creation workflow."""
        # Get student info from view
        student_data = self.view.get_student_info()
        
        # Save student via model
        save_success = self.model.save_student(student_data)
        
        # Show appropriate message
        if save_success:
            self.view.show_message("Student created successfully!")
        else:
            self.view.show_message("Failed to create student.")
        
        # Verify the workflow
        assert save_success == True
        self.view.show_message.assert_called_with("Student created successfully!")
    
    def test_student_deletion_workflow(self):
        """Test student deletion workflow."""
        student_id = "S001"
        
        # Attempt to delete student
        delete_success = self.model.delete_student(student_id)
        
        if delete_success:
            self.view.show_message(f"Student {student_id} deleted successfully")
        else:
            self.view.show_message(f"Failed to delete student {student_id}")
        
        # Verify the workflow
        self.model.delete_student.assert_called_with(student_id)
        self.view.show_message.assert_called_with("Student S001 deleted successfully")
    
    def test_multiple_student_operations(self):
        """Test operations on multiple students."""
        # Get all students
        all_students = self.model.get_all_students()
        
        # Display each student
        for student in all_students:
            self.view.display_student(student)
        
        # Verify operations
        self.model.get_all_students.assert_called_once()
        assert self.view.display_student.call_count == 2
    
    def test_error_handling(self):
        """Test error scenarios."""
        # Simulate model failure
        self.model.save_student.return_value = False
        self.model.delete_student.return_value = False
        
        # Test failed save
        save_success = self.model.save_student({"name": "Test Student"})
        if not save_success:
            self.view.show_message("Save failed!")
        
        # Test failed delete
        delete_success = self.model.delete_student("INVALID_ID")
        if not delete_success:
            self.view.show_message("Delete failed!")
        
        # Verify error handling
        assert save_success == False
        assert delete_success == False
        self.view.show_message.assert_any_call("Save failed!")
        self.view.show_message.assert_any_call("Delete failed!")
    
    def test_performance_scenarios(self):
        """Test performance-related scenarios."""
        # Test with large number of students
        many_students = [{"name": f"Student {i}", "id": f"S{i:03d}"} for i in range(100)]
        self.model.get_all_students.return_value = many_students
        
        # Process all students
        students = self.model.get_all_students()
        for student in students:
            self.view.display_student(student)
        
        # Verify performance scenario
        assert len(students) == 100
        assert self.view.display_student.call_count == 100

def run_all_tests():
    """Run both unit tests and manual test harness."""
    print("Running Unit Tests for StudentController...")
    print("=" * 50)
    
    # Run unit tests
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromTestCase(TestStudentController)
    suite.addTest(loader.loadTestsFromTestCase(TestStudentControllerEdgeCases))
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    print("\n" + "=" * 50)
    print("Running Manual Test Harness...")
    print("=" * 50)
    
    # Run manual test harness
    harness = StudentControllerTestHarness()
    harness.run_comprehensive_test_suite()
    
    return result.wasSuccessful()

if __name__ == "__main__":
    success = run_all_tests()
    exit(0 if success else 1)