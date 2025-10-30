import pytest
import tempfile
import os
import json
from unittest.mock import patch, MagicMock


class TestAppIntegration:
    """Integration tests for the App class"""
    
    def test_app_complete_initialization(self):
        """Test complete app initialization with all dependencies"""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_file = os.path.join(temp_dir, "config.json")
            db_file = os.path.join(temp_dir, "test.db")
            
            # Create config
            with open(config_file, 'w') as f:
                json.dump({"theme": "light"}, f)
            
            with patch('main.CONFIG_FILE', config_file), \
                 patch('main.Database') as mock_db_class, \
                 patch('main.StudentView') as mock_student_view, \
                 patch('main.CourseView') as mock_course_view:
                
                # Setup mocks
                mock_db_instance = MagicMock()
                mock_db_class.return_value = mock_db_instance
                
                mock_student_tab = MagicMock()
                mock_course_tab = MagicMock()
                mock_student_view.return_value = mock_student_tab
                mock_course_view.return_value = mock_course_tab
                
                # Import and create app
                from main import App
                app = App()
                
                # Verify the entire initialization chain
                mock_db_class.assert_called_once()
                mock_student_view.assert_called_once_with(
                    app.notebook, mock_db_instance, config_file
                )
                mock_course_view.assert_called_once_with(
                    app.notebook, mock_db_instance, config_file
                )
                
                # Verify notebook was populated
                assert app.notebook.tabs()  # Should have tabs added
    
    def test_theme_synchronization_integration(self):
        """Test that theme synchronization works between tabs"""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_file = os.path.join(temp_dir, "config.json")
            
            with open(config_file, 'w') as f:
                json.dump({"theme": "light"}, f)
            
            with patch('main.CONFIG_FILE', config_file), \
                 patch('main.Database') as mock_db, \
                 patch('main.StudentView') as mock_student_view, \
                 patch('main.CourseView') as mock_course_view:
                
                # Track theme toggles
                theme_toggles = []
                
                def mock_student_toggle():
                    theme_toggles.append("student")
                
                def mock_course_toggle():
                    theme_toggles.append("course")
                
                mock_student_tab = MagicMock()
                mock_student_tab.toggle_theme = mock_student_toggle
                mock_student_tab.theme_button = MagicMock()
                
                mock_course_tab = MagicMock()
                mock_course_tab.toggle_theme = mock_course_toggle
                mock_course_tab.theme_button = MagicMock()
                
                mock_student_view.return_value = mock_student_tab
                mock_course_view.return_value = mock_course_tab
                
                from main import App
                app = App()
                
                # Simulate theme button click
                theme_callback = mock_student_tab.theme_button.config.call_args[1]['command']
                theme_callback()
                
                # Both tabs should have been toggled
                assert "student" in theme_toggles
                assert "course" in theme_toggles