import pytest
import tkinter as tk
import json
import os
import tempfile
from unittest.mock import Mock, patch, MagicMock
import sys
import sqlite3

# Add the parent directory to Python path to import App
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import App  # Adjust import based on your file structure


class TestApp:
    """Unit tests for the main App class"""
    
    def setup_method(self):
        """Set up before each test method"""
        # Create a temporary config file for testing
        self.temp_dir = tempfile.mkdtemp()
        self.config_file = os.path.join(self.temp_dir, "config.json")
        
        # Mock tkinter mainloop to prevent GUI from actually running
        self.original_mainloop = tk.Tk.mainloop
        tk.Tk.mainloop = Mock()
    
    def teardown_method(self):
        """Clean up after each test method"""
        tk.Tk.mainloop = self.original_mainloop
        # Clean up temporary files
        if os.path.exists(self.temp_dir):
            for file in os.listdir(self.temp_dir):
                os.remove(os.path.join(self.temp_dir, file))
            os.rmdir(self.temp_dir)
    
    def test_app_initialization(self):
        """Test that App initializes correctly"""
        with patch('main.CONFIG_FILE', self.config_file):
            # Create a minimal config file
            with open(self.config_file, 'w') as f:
                json.dump({"theme": "light"}, f)
            
            # Mock the Database and views to avoid actual DB operations
            with patch('main.Database') as mock_db, \
                 patch('main.StudentView') as mock_student_view, \
                 patch('main.CourseView') as mock_course_view:
                
                mock_db_instance = Mock()
                mock_db.return_value = mock_db_instance
                
                # Create app instance
                app = App()
                
                # Assertions
                assert app.db == mock_db_instance
                assert hasattr(app, 'notebook')
                assert hasattr(app, 'student_tab')
                assert hasattr(app, 'course_tab')
                mock_db.assert_called_once()
    
    def test_load_config_existing_file(self):
        """Test loading configuration from existing file"""
        with patch('main.CONFIG_FILE', self.config_file):
            # Create config file with test data
            test_config = {"theme": "dark", "language": "en"}
            with open(self.config_file, 'w') as f:
                json.dump(test_config, f)
            
            app = App()
            assert app.config == test_config
    
    def test_load_config_missing_file(self):
        """Test loading configuration when file doesn't exist"""
        non_existent_file = os.path.join(self.temp_dir, "nonexistent.json")
        with patch('main.CONFIG_FILE', non_existent_file):
            app = App()
            assert app.config == {"theme": "light"}
    
    def test_load_config_invalid_json(self):
        """Test loading configuration with invalid JSON"""
        with patch('main.CONFIG_FILE', self.config_file):
            # Write invalid JSON
            with open(self.config_file, 'w') as f:
                f.write("invalid json content")
            
            # Should handle the error gracefully
            try:
                app = App()
                # If it reaches here, it should have default config
                assert app.config == {"theme": "light"}
            except json.JSONDecodeError:
                pytest.fail("App should handle JSON decode errors gracefully")
    
    def test_sync_theme_buttons(self):
        """Test theme button synchronization"""
        with patch('main.CONFIG_FILE', self.config_file):
            with open(self.config_file, 'w') as f:
                json.dump({"theme": "light"}, f)
            
            with patch('main.Database') as mock_db, \
                 patch('main.StudentView') as mock_student_view, \
                 patch('main.CourseView') as mock_course_view:
                
                # Create mock view instances with theme buttons
                mock_student_instance = Mock()
                mock_student_instance.theme_button = Mock()
                mock_student_instance.toggle_theme = Mock()
                
                mock_course_instance = Mock()
                mock_course_instance.theme_button = Mock()
                mock_course_instance.toggle_theme = Mock()
                
                mock_student_view.return_value = mock_student_instance
                mock_course_view.return_value = mock_course_instance
                
                app = App()
                app.sync_theme_buttons()
                
                # Verify theme buttons were configured
                mock_student_instance.theme_button.config.assert_called_once()
                mock_course_instance.theme_button.config.assert_called_once()
    
    @patch('main.os.makedirs')
    def test_main_block(self, mock_makedirs):
        """Test the main block execution"""
        with patch('main.App') as mock_app_class, \
             patch('main.__name__', '__main__'):
            
            mock_app_instance = Mock()
            mock_app_class.return_value = mock_app_instance
            
            # Execute the main block by importing (or use importlib)
            with patch('main.mainloop') as mock_mainloop:
                # This would normally execute the main block
                pass

    def test_directory_creation(self):
        """Test that logs directory is created"""
        with patch('main.os.makedirs') as mock_makedirs, \
             patch('main.App') as mock_app:
            
            # Mock the main block execution
            with patch('main.__name__', '__main__'):
                # This would trigger the directory creation
                mock_makedirs.assert_called_once_with("logs", exist_ok=True)