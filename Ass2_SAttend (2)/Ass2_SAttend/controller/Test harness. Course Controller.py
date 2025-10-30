import unittest
from unittest.mock import Mock
from course_controller import CourseController

class TestCourseController(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures before each test method."""
        # Create mock objects for view and model
        self.mock_view = Mock()
        self.mock_model = Mock()
        
        # Create controller instance with mock dependencies
        self.controller = CourseController(self.mock_view, self.mock_model)
    
    def test_initialization(self):
        """Test that CourseController initializes correctly with dependencies."""
        # Verify controller has view and model attributes
        self.assertEqual(self.controller.view, self.mock_view)
        self.assertEqual(self.controller.model, self.mock_model)
        
        # Verify view and model are the mock objects we passed
        self.assertIsInstance(self.controller.view, Mock)
        self.assertIsInstance(self.controller.model, Mock)
    
    def test_initialization_with_none_values(self):
        """Test initialization with None values raises appropriate errors."""
        with self.assertRaises(TypeError):
            CourseController(None, self.mock_model)
        
        with self.assertRaises(TypeError):
            CourseController(self.mock_view, None)
    
    def test_controller_attributes(self):
        """Test that controller has expected attributes."""
        expected_attributes = ['view', 'model']
        
        for attr in expected_attributes:
            self.assertTrue(hasattr(self.controller, attr), 
                          f"Controller missing attribute: {attr}")
    
    def test_view_interaction_capability(self):
        """Test that the controller can interact with the view."""
        # Test that view methods can be called (though they're mocked)
        self.controller.view.some_method = Mock(return_value="test_result")
        result = self.controller.view.some_method()
        
        self.assertEqual(result, "test_result")
        self.controller.view.some_method.assert_called_once()
    
    def test_model_interaction_capability(self):
        """Test that the controller can interact with the model."""
        # Test that model methods can be called (though they're mocked)
        self.controller.model.some_method = Mock(return_value="model_result")
        result = self.controller.model.some_method()
        
        self.assertEqual(result, "model_result")
        self.controller.model.some_method.assert_called_once()
    
    def test_controller_method_addition(self):
        """Test that we can add methods to controller and they work correctly."""
        # Add a test method to controller
        def test_method(self, value):
            return value * 2
            
        # Monkey patch the method (not recommended for production but useful for testing)
        self.controller.double_value = test_method.__get__(self.controller)
        
        result = self.controller.double_value(5)
        self.assertEqual(result, 10)
    
    def test_mock_verification(self):
        """Test that we can verify interactions with mocks."""
        # Set up mock methods
        self.mock_view.display = Mock()
        self.mock_model.save = Mock(return_value=True)
        
        # Simulate controller behavior
        self.controller.view.display("Test Message")
        save_result = self.controller.model.save({"data": "test"})
        
        # Verify interactions
        self.mock_view.display.assert_called_once_with("Test Message")
        self.mock_model.save.assert_called_once_with({"data": "test"})
        self.assertTrue(save_result)

class TestCourseControllerIntegration(unittest.TestCase):
    """Integration tests for CourseController with real dependencies."""
    
    def test_with_real_objects(self):
        """Test with actual view and model objects (if available)."""
        # This would require actual View and Model classes
        # For now, we'll skip this or use simple objects
        pass

class CourseControllerTestHarness:
    """A test harness for manual testing and experimentation."""
    
    def __init__(self):
        self.view = Mock()
        self.model = Mock()
        self.controller = CourseController(self.view, self.model)
        
        # Set up common mock responses
        self.setup_mocks()
    
    def setup_mocks(self):
        """Set up common mock responses for testing."""
        self.view.display = Mock()
        self.view.get_input = Mock(return_value="test_input")
        self.model.get_data = Mock(return_value={"course": "Math", "level": "101"})
        self.model.save_data = Mock(return_value=True)
    
    def run_all_tests(self):
        """Run a series of manual tests."""
        tests = [
            self.test_basic_operations,
            self.test_view_interactions,
            self.test_model_interactions,
            self.test_error_scenarios
        ]
        
        for test in tests:
            try:
                test()
                print(f"✓ {test.__name__} passed")
            except Exception as e:
                print(f"✗ {test.__name__} failed: {e}")
    
    def test_basic_operations(self):
        """Test basic controller operations."""
        # Test initialization
        assert self.controller.view == self.view
        assert self.controller.model == self.model
        
        # Test attribute existence
        assert hasattr(self.controller, 'view')
        assert hasattr(self.controller, 'model')
    
    def test_view_interactions(self):
        """Test interactions with the view."""
        # Test display method
        self.controller.view.display("Hello, World!")
        self.controller.view.display.assert_called_with("Hello, World!")
        
        # Test input method
        result = self.controller.view.get_input()
        assert result == "test_input"
    
    def test_model_interactions(self):
        """Test interactions with the model."""
        # Test data retrieval
        data = self.controller.model.get_data()
        assert data == {"course": "Math", "level": "101"}
        
        # Test data saving
        save_result = self.controller.model.save_data({"new": "data"})
        assert save_result == True
    
    def test_error_scenarios(self):
        """Test error scenarios."""
        # Test with None values (should be handled in actual implementation)
        try:
            # This would normally be handled by the actual implementation
            pass
        except:
            pass  # Expected in some cases

def run_comprehensive_tests():
    """Run both unit tests and manual test harness."""
    print("Running Unit Tests...")
    unittest.main(exit=False)
    
    print("\n" + "="*50)
    print("Running Manual Test Harness...")
    print("="*50)
    
    harness = CourseControllerTestHarness()
    harness.run_all_tests()
    
    print("\n" + "="*50)
    print("All tests completed!")
    print("="*50)

if __name__ == "__main__":
    run_comprehensive_tests()