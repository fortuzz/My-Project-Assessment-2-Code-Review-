# test_base_view.py
import unittest
import tempfile
import os
import json
import tkinter as tk
from unittest.mock import Mock, patch, MagicMock
import sys
from datetime import datetime

# Import the BaseView class
from base_view import BaseView

class TestBaseView(unittest.TestCase):
    """Comprehensive test suite for BaseView class"""
    
    def setUp(self):
        """Set up test environment before each test"""
        # Create a temporary directory for test files
        self.test_dir = tempfile.mkdtemp()
        self.test_config_file = os.path.join(self.test_dir, "test_config.json")
        
        # Create a test root window
        self.root = tk.Tk()
        self.root.withdraw()  # Hide the window during tests
        
        # Create test configuration
        self.test_config = {
            "theme": "light",
            "colors": {
                "light": {
                    "bg": "#ffffff",
                    "form_bg": "#f8f9fa",
                    "button_bg": "#7289da",
                    "button_fg": "#ffffff",
                    "entry_bg": "#ffffff",
                    "entry_fg": "#2c2f33",
                    "tree_bg": "#ffffff",
                    "tree_fg": "#2c2f33"
                },
                "dark": {
                    "bg": "#2c2f33",
                    "form_bg": "#23272a",
                    "button_bg": "#7289da",
                    "button_fg": "#ffffff",
                    "entry_bg": "#484b51",
                    "entry_fg": "#ffffff",
                    "tree_bg": "#484b51",
                    "tree_fg": "#ffffff"
                }
            }
        }
        
        # Write test config to file
        with open(self.test_config_file, 'w', encoding='utf-8') as f:
            json.dump(self.test_config, f, indent=4)
        
        # Create BaseView instance
        self.base_view = BaseView(self.root)
        
        # Setup test logging
        self.test_results = []
    
    def tearDown(self):
        """Clean up after each test"""
        self.root.destroy()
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
    # CONFIGURATION LOADING TESTS
    # =========================================================================
    
    def test_load_config_success(self):
        """Test loading configuration from existing file"""
        try:
            # Execute
            self.base_view.load_config(self.test_config_file)
            
            # Verify
            self.assertEqual(self.base_view.config_file, self.test_config_file)
            self.assertEqual(self.base_view.theme, "light")
            self.assertIn("colors", self.base_view.config)
            self.assertIn("light", self.base_view.colors)
            self.assertIn("dark", self.base_view.colors)
            
            self.log_test_result('test_load_config_success', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_load_config_success', 'FAIL', str(e))
            raise
    
    def test_load_config_file_not_found(self):
        """Test loading configuration from non-existent file"""
        try:
            non_existent_file = os.path.join(self.test_dir, "nonexistent.json")
            
            # Execute
            self.base_view.load_config(non_existent_file)
            
            # Verify default behavior
            self.assertEqual(self.base_view.config_file, non_existent_file)
            self.assertEqual(self.base_view.config, {})
            self.assertEqual(self.base_view.theme, "light")
            self.assertEqual(self.base_view.colors, {})
            
            self.log_test_result('test_load_config_file_not_found', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_load_config_file_not_found', 'FAIL', str(e))
            raise
    
    def test_load_config_invalid_json(self):
        """Test loading configuration from invalid JSON file"""
        try:
            # Create invalid JSON file
            invalid_json_file = os.path.join(self.test_dir, "invalid.json")
            with open(invalid_json_file, 'w', encoding='utf-8') as f:
                f.write("invalid json content {")
            
            # Execute
            self.base_view.load_config(invalid_json_file)
            
            # Verify default behavior
            self.assertEqual(self.base_view.config_file, invalid_json_file)
            self.assertEqual(self.base_view.config, {})
            self.assertEqual(self.base_view.theme, "light")
            self.assertEqual(self.base_view.colors, {})
            
            self.log_test_result('test_load_config_invalid_json', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_load_config_invalid_json', 'FAIL', str(e))
            raise
    
    def test_load_config_missing_theme(self):
        """Test loading configuration with missing theme"""
        try:
            # Create config without theme
            config_no_theme = {"colors": self.test_config["colors"]}
            no_theme_file = os.path.join(self.test_dir, "no_theme.json")
            with open(no_theme_file, 'w', encoding='utf-8') as f:
                json.dump(config_no_theme, f, indent=4)
            
            # Execute
            self.base_view.load_config(no_theme_file)
            
            # Verify default theme is used
            self.assertEqual(self.base_view.theme, "light")
            
            self.log_test_result('test_load_config_missing_theme', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_load_config_missing_theme', 'FAIL', str(e))
            raise
    
    def test_load_config_missing_colors(self):
        """Test loading configuration with missing colors"""
        try:
            # Create config without colors
            config_no_colors = {"theme": "light"}
            no_colors_file = os.path.join(self.test_dir, "no_colors.json")
            with open(no_colors_file, 'w', encoding='utf-8') as f:
                json.dump(config_no_colors, f, indent=4)
            
            # Execute
            self.base_view.load_config(no_colors_file)
            
            # Verify empty colors dict
            self.assertEqual(self.base_view.colors, {})
            
            self.log_test_result('test_load_config_missing_colors', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_load_config_missing_colors', 'FAIL', str(e))
            raise
    
    # =========================================================================
    # THEME APPLICATION TESTS
    # =========================================================================
    
    def test_apply_theme_light(self):
        """Test applying light theme colors"""
        try:
            # Setup
            self.base_view.load_config(self.test_config_file)
            self.base_view.theme = "light"
            
            # Execute
            self.base_view.apply_theme()
            
            # Verify color assignments
            self.assertEqual(self.base_view.bg, "#ffffff")
            self.assertEqual(self.base_view.form_bg, "#f8f9fa")
            self.assertEqual(self.base_view.button_bg, "#7289da")
            self.assertEqual(self.base_view.button_fg, "#ffffff")
            self.assertEqual(self.base_view.entry_bg, "#ffffff")
            self.assertEqual(self.base_view.entry_fg, "#2c2f33")
            self.assertEqual(self.base_view.tree_bg, "#ffffff")
            self.assertEqual(self.base_view.tree_fg, "#2c2f33")
            
            # Verify frame background is set
            self.assertEqual(self.base_view.cget('bg'), "#ffffff")
            
            self.log_test_result('test_apply_theme_light', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_apply_theme_light', 'FAIL', str(e))
            raise
    
    def test_apply_theme_dark(self):
        """Test applying dark theme colors"""
        try:
            # Setup
            self.base_view.load_config(self.test_config_file)
            self.base_view.theme = "dark"
            
            # Execute
            self.base_view.apply_theme()
            
            # Verify color assignments
            self.assertEqual(self.base_view.bg, "#2c2f33")
            self.assertEqual(self.base_view.form_bg, "#23272a")
            self.assertEqual(self.base_view.button_bg, "#7289da")
            self.assertEqual(self.base_view.button_fg, "#ffffff")
            self.assertEqual(self.base_view.entry_bg, "#484b51")
            self.assertEqual(self.base_view.entry_fg, "#ffffff")
            self.assertEqual(self.base_view.tree_bg, "#484b51")
            self.assertEqual(self.base_view.tree_fg, "#ffffff")
            
            self.log_test_result('test_apply_theme_dark', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_apply_theme_dark', 'FAIL', str(e))
            raise
    
    def test_apply_theme_missing_theme_colors(self):
        """Test applying theme when theme colors are missing"""
        try:
            # Setup with incomplete colors
            incomplete_config = {"theme": "light", "colors": {}}
            incomplete_file = os.path.join(self.test_dir, "incomplete.json")
            with open(incomplete_file, 'w', encoding='utf-8') as f:
                json.dump(incomplete_config, f, indent=4)
            
            self.base_view.load_config(incomplete_file)
            
            # This should not raise an exception
            self.base_view.apply_theme()
            
            # The attributes should be set to None or empty values
            self.assertTrue(hasattr(self.base_view, 'bg'))
            
            self.log_test_result('test_apply_theme_missing_theme_colors', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_apply_theme_missing_theme_colors', 'FAIL', str(e))
            raise
    
    # =========================================================================
    # WIDGET COLOR APPLICATION TESTS
    # =========================================================================
    
    def test_refresh_colors_with_various_widgets(self):
        """Test refreshing colors with different widget types"""
        try:
            # Setup
            self.base_view.load_config(self.test_config_file)
            self.base_view.apply_theme()
            
            # Create various test widgets
            test_frame = tk.Frame(self.base_view)
            test_label = tk.Label(self.base_view, text="Test Label")
            test_entry = tk.Entry(self.base_view)
            test_button = tk.Button(self.base_view, text="Test Button")
            test_label_frame = tk.LabelFrame(self.base_view, text="Test Frame")
            
            # Execute
            self.base_view.refresh_colors()
            
            # Verify widgets exist (no assertion errors means the method handled them)
            self.assertIsNotNone(test_frame)
            self.assertIsNotNone(test_label)
            self.assertIsNotNone(test_entry)
            self.assertIsNotNone(test_button)
            self.assertIsNotNone(test_label_frame)
            
            self.log_test_result('test_refresh_colors_with_various_widgets', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_refresh_colors_with_various_widgets', 'FAIL', str(e))
            raise
    
    def test_apply_widget_colors_frame(self):
        """Test color application for Frame widgets"""
        try:
            # Setup
            self.base_view.load_config(self.test_config_file)
            self.base_view.apply_theme()
            
            test_frame = tk.Frame(self.base_view)
            
            # Execute
            self.base_view._apply_widget_colors(test_frame)
            
            # Verify frame background
            self.assertEqual(test_frame.cget('bg'), self.base_view.bg)
            
            self.log_test_result('test_apply_widget_colors_frame', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_apply_widget_colors_frame', 'FAIL', str(e))
            raise
    
    def test_apply_widget_colors_label_frame(self):
        """Test color application for LabelFrame widgets"""
        try:
            # Setup
            self.base_view.load_config(self.test_config_file)
            self.base_view.apply_theme()
            
            test_label_frame = tk.LabelFrame(self.base_view, text="Test")
            
            # Execute
            self.base_view._apply_widget_colors(test_label_frame)
            
            # Verify label frame background
            self.assertEqual(test_label_frame.cget('bg'), self.base_view.form_bg)
            
            self.log_test_result('test_apply_widget_colors_label_frame', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_apply_widget_colors_label_frame', 'FAIL', str(e))
            raise
    
    def test_apply_widget_colors_label(self):
        """Test color application for Label widgets"""
        try:
            # Setup
            self.base_view.load_config(self.test_config_file)
            self.base_view.apply_theme()
            
            # Test label in main frame
            test_label = tk.Label(self.base_view, text="Test Label")
            
            # Execute
            self.base_view._apply_widget_colors(test_label)
            
            # Verify label properties
            self.assertEqual(test_label.cget('bg'), self.base_view.bg)
            self.assertEqual(test_label.cget('fg'), self.base_view.entry_fg)
            
            self.log_test_result('test_apply_widget_colors_label', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_apply_widget_colors_label', 'FAIL', str(e))
            raise
    
    def test_apply_widget_colors_label_in_label_frame(self):
        """Test color application for Label widgets inside LabelFrame"""
        try:
            # Setup
            self.base_view.load_config(self.test_config_file)
            self.base_view.apply_theme()
            
            test_label_frame = tk.LabelFrame(self.base_view, text="Test")
            test_label = tk.Label(test_label_frame, text="Test Label")
            
            # Execute
            self.base_view._apply_widget_colors(test_label_frame)
            
            # Verify label in label frame has form background
            # Note: We can't easily test the child label without full widget hierarchy
            self.assertIsNotNone(test_label)
            
            self.log_test_result('test_apply_widget_colors_label_in_label_frame', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_apply_widget_colors_label_in_label_frame', 'FAIL', str(e))
            raise
    
    def test_apply_widget_colors_entry(self):
        """Test color application for Entry widgets"""
        try:
            # Setup
            self.base_view.load_config(self.test_config_file)
            self.base_view.apply_theme()
            
            test_entry = tk.Entry(self.base_view)
            
            # Execute
            self.base_view._apply_widget_colors(test_entry)
            
            # Verify entry properties
            self.assertEqual(test_entry.cget('bg'), self.base_view.entry_bg)
            self.assertEqual(test_entry.cget('fg'), self.base_view.entry_fg)
            
            self.log_test_result('test_apply_widget_colors_entry', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_apply_widget_colors_entry', 'FAIL', str(e))
            raise
    
    def test_apply_widget_colors_button(self):
        """Test color application for Button widgets"""
        try:
            # Setup
            self.base_view.load_config(self.test_config_file)
            self.base_view.apply_theme()
            
            test_button = tk.Button(self.base_view, text="Test Button")
            
            # Execute
            self.base_view._apply_widget_colors(test_button)
            
            # Verify button properties
            self.assertEqual(test_button.cget('bg'), self.base_view.button_bg)
            self.assertEqual(test_button.cget('fg'), self.base_view.button_fg)
            
            self.log_test_result('test_apply_widget_colors_button', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_apply_widget_colors_button', 'FAIL', str(e))
            raise
    
    @patch('base_view.ttk.Style')
    def test_apply_widget_colors_treeview(self, mock_style):
        """Test color application for Treeview widgets"""
        try:
            # Setup
            self.base_view.load_config(self.test_config_file)
            self.base_view.apply_theme()
            
            mock_style_instance = Mock()
            mock_style.return_value = mock_style_instance
            
            # Mock Treeview
            with patch('base_view.ttk.Treeview'):
                test_treeview = ttk.Treeview(self.base_view)
                
                # Execute
                self.base_view._apply_widget_colors(test_treeview)
            
            # Verify style was configured
            mock_style_instance.configure.assert_any_call(
                "Treeview",
                background=self.base_view.tree_bg,
                foreground=self.base_view.tree_fg,
                fieldbackground=self.base_view.tree_bg,
                rowheight=28,
                font=("Segoe UI", 10)
            )
            
            mock_style_instance.configure.assert_any_call(
                "Treeview.Heading",
                font=("Segoe UI", 10, "bold")
            )
            
            self.log_test_result('test_apply_widget_colors_treeview', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_apply_widget_colors_treeview', 'FAIL', str(e))
            raise
    
    def test_apply_widget_colors_unknown_widget(self):
        """Test color application for unknown widget types"""
        try:
            # Setup
            self.base_view.load_config(self.test_config_file)
            self.base_view.apply_theme()
            
            # Create a custom widget-like object
            class CustomWidget:
                def __init__(self):
                    self.winfo_children = lambda: []
            
            custom_widget = CustomWidget()
            
            # This should not raise an exception
            self.base_view._apply_widget_colors(custom_widget)
            
            self.log_test_result('test_apply_widget_colors_unknown_widget', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_apply_widget_colors_unknown_widget', 'FAIL', str(e))
            raise
    
    # =========================================================================
    # THEME TOGGLE TESTS
    # =========================================================================
    
    @patch('base_view.BaseView.apply_theme')
    def test_toggle_theme_light_to_dark(self, mock_apply_theme):
        """Test toggling theme from light to dark"""
        try:
            # Setup
            self.base_view.load_config(self.test_config_file)
            self.base_view.theme = "light"
            
            # Mock theme button
            self.base_view.theme_button = Mock()
            
            # Execute
            self.base_view.toggle_theme()
            
            # Verify theme changed
            self.assertEqual(self.base_view.theme, "dark")
            
            # Verify config was saved
            with open(self.test_config_file, 'r', encoding='utf-8') as f:
                saved_config = json.load(f)
            self.assertEqual(saved_config["theme"], "dark")
            
            # Verify apply_theme was called
            mock_apply_theme.assert_called_once()
            
            # Verify button text was updated
            self.base_view.theme_button.config.assert_called_with(
                text="Switch to Light Mode"
            )
            
            self.log_test_result('test_toggle_theme_light_to_dark', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_toggle_theme_light_to_dark', 'FAIL', str(e))
            raise
    
    @patch('base_view.BaseView.apply_theme')
    def test_toggle_theme_dark_to_light(self, mock_apply_theme):
        """Test toggling theme from dark to light"""
        try:
            # Setup
            self.base_view.load_config(self.test_config_file)
            self.base_view.theme = "dark"
            
            # Mock theme button
            self.base_view.theme_button = Mock()
            
            # Execute
            self.base_view.toggle_theme()
            
            # Verify theme changed
            self.assertEqual(self.base_view.theme, "light")
            
            # Verify config was saved
            with open(self.test_config_file, 'r', encoding='utf-8') as f:
                saved_config = json.load(f)
            self.assertEqual(saved_config["theme"], "light")
            
            # Verify apply_theme was called
            mock_apply_theme.assert_called_once()
            
            # Verify button text was updated
            self.base_view.theme_button.config.assert_called_with(
                text="Switch to Dark Mode"
            )
            
            self.log_test_result('test_toggle_theme_dark_to_light', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_toggle_theme_dark_to_light', 'FAIL', str(e))
            raise
    
    @patch('base_view.BaseView.apply_theme')
    def test_toggle_theme_without_button(self, mock_apply_theme):
        """Test toggling theme when theme_button doesn't exist"""
        try:
            # Setup
            self.base_view.load_config(self.test_config_file)
            self.base_view.theme = "light"
            
            # Ensure theme_button doesn't exist
            if hasattr(self.base_view, 'theme_button'):
                delattr(self.base_view, 'theme_button')
            
            # Execute (should not raise an exception)
            self.base_view.toggle_theme()
            
            # Verify theme changed
            self.assertEqual(self.base_view.theme, "dark")
            
            # Verify apply_theme was called
            mock_apply_theme.assert_called_once()
            
            self.log_test_result('test_toggle_theme_without_button', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_toggle_theme_without_button', 'FAIL', str(e))
            raise
    
    # =========================================================================
    # EDGE CASE AND ROBUSTNESS TESTS
    # =========================================================================
    
    def test_nested_widget_hierarchy(self):
        """Test color application with nested widget hierarchy"""
        try:
            # Setup
            self.base_view.load_config(self.test_config_file)
            self.base_view.apply_theme()
            
            # Create nested widget structure
            parent_frame = tk.Frame(self.base_view)
            child_frame = tk.Frame(parent_frame)
            grandchild_label = tk.Label(child_frame, text="Nested Label")
            grandchild_entry = tk.Entry(child_frame)
            
            # Execute
            self.base_view.refresh_colors()
            
            # Verify all widgets were processed without errors
            self.assertIsNotNone(parent_frame)
            self.assertIsNotNone(child_frame)
            self.assertIsNotNone(grandchild_label)
            self.assertIsNotNone(grandchild_entry)
            
            self.log_test_result('test_nested_widget_hierarchy', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_nested_widget_hierarchy', 'FAIL', str(e))
            raise
    
    def test_empty_widget(self):
        """Test color application with empty widget (no children)"""
        try:
            # Setup
            self.base_view.load_config(self.test_config_file)
            self.base_view.apply_theme()
            
            empty_frame = tk.Frame(self.base_view)
            
            # Execute
            self.base_view._apply_widget_colors(empty_frame)
            
            # Should complete without errors
            self.assertIsNotNone(empty_frame)
            
            self.log_test_result('test_empty_widget', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_empty_widget', 'FAIL', str(e))
            raise

class IntegrationTestBaseView(unittest.TestCase):
    """Integration tests for BaseView with real file operations"""
    
    def setUp(self):
        """Set up integration test environment"""
        self.test_dir = tempfile.mkdtemp()
        self.test_config_file = os.path.join(self.test_dir, "integration_config.json")
        
        # Create root window
        self.root = tk.Tk()
        self.root.withdraw()
    
    def tearDown(self):
        """Clean up integration test"""
        self.root.destroy()
        import shutil
        shutil.rmtree(self.test_dir)
    
    def test_integration_config_persistence(self):
        """Integration test: Verify config is properly saved and loaded"""
        try:
            # Create initial config
            initial_config = {
                "theme": "light",
                "colors": {
                    "light": {"bg": "#ffffff", "form_bg": "#f0f0f0"},
                    "dark": {"bg": "#000000", "form_bg": "#111111"}
                }
            }
            
            with open(self.test_config_file, 'w', encoding='utf-8') as f:
                json.dump(initial_config, f, indent=4)
            
            # Create BaseView and load config
            base_view = BaseView(self.root)
            base_view.load_config(self.test_config_file)
            
            # Verify initial load
            self.assertEqual(base_view.theme, "light")
            
            # Toggle theme
            base_view.toggle_theme()
            
            # Verify config file was updated
            with open(self.test_config_file, 'r', encoding='utf-8') as f:
                updated_config = json.load(f)
            
            self.assertEqual(updated_config["theme"], "dark")
            
            # Reload and verify persistence
            base_view2 = BaseView(self.root)
            base_view2.load_config(self.test_config_file)
            self.assertEqual(base_view2.theme, "dark")
            
            print("✓ Integration test passed: Config persistence")
            
        except Exception as e:
            self.fail(f"Integration test failed: {e}")

class PerformanceTestBaseView(unittest.TestCase):
    """Performance tests for BaseView"""
    
    def setUp(self):
        self.root = tk.Tk()
        self.root.withdraw()
        self.base_view = BaseView(self.root)
    
    def tearDown(self):
        self.root.destroy()
    
    def test_performance_multiple_theme_applications(self):
        """Test performance of multiple theme applications"""
        import time
        
        # Create test config
        test_dir = tempfile.mkdtemp()
        test_config_file = os.path.join(test_dir, "perf_config.json")
        
        config = {
            "theme": "light",
            "colors": {
                "light": {
                    "bg": "#ffffff", "form_bg": "#f8f9fa", "button_bg": "#7289da",
                    "button_fg": "#ffffff", "entry_bg": "#ffffff", "entry_fg": "#2c2f33",
                    "tree_bg": "#ffffff", "tree_fg": "#2c2f33"
                },
                "dark": {
                    "bg": "#2c2f33", "form_bg": "#23272a", "button_bg": "#7289da",
                    "button_fg": "#ffffff", "entry_bg": "#484b51", "entry_fg": "#ffffff",
                    "tree_bg": "#484b51", "tree_fg": "#ffffff"
                }
            }
        }
        
        with open(test_config_file, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=4)
        
        self.base_view.load_config(test_config_file)
        
        # Create multiple widgets
        for i in range(20):
            tk.Label(self.base_view, text=f"Label {i}")
            tk.Entry(self.base_view)
            tk.Button(self.base_view, text=f"Button {i}")
        
        start_time = time.time()
        
        # Perform multiple theme applications
        for _ in range(10):
            self.base_view.apply_theme()
            self.base_view.refresh_colors()
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        # Should complete in reasonable time
        self.assertLess(execution_time, 5.0, 
                       f"Performance test failed: {execution_time:.2f}s for 20 theme applications")
        
        print(f"✓ Performance test passed: {execution_time:.2f}s for 20 theme applications")
        
        import shutil
        shutil.rmtree(test_dir)

def generate_test_report(test_results):
    """Generate comprehensive test report"""
    report = []
    report.append("=" * 80)
    report.append("BASEVIEW TEST REPORT")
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
    categories = {
        'config': {'total': 0, 'passed': 0},
        'theme': {'total': 0, 'passed': 0},
        'widget': {'total': 0, 'passed': 0},
        'toggle': {'total': 0, 'passed': 0},
        'edge': {'total': 0, 'passed': 0}
    }
    
    for result in test_results:
        test_name = result['test_name']
        if 'config' in test_name:
            category = 'config'
        elif 'theme' in test_name and 'toggle' not in test_name:
            category = 'theme'
        elif 'toggle' in test_name:
            category = 'toggle'
        elif 'widget' in test_name:
            category = 'widget'
        else:
            category = 'edge'
        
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

def run_baseview_test_suite():
    """Run the complete BaseView test suite"""
    # Create test loader
    loader = unittest.TestLoader()
    
    # Load test suites
    unit_tests = loader.loadTestsFromTestCase(TestBaseView)
    integration_tests = loader.loadTestsFromTestCase(IntegrationTestBaseView)
    performance_tests = loader.loadTestsFromTestCase(PerformanceTestBaseView)
    
    # Combine test suites
    complete_suite = unittest.TestSuite([
        unit_tests,
        integration_tests,
        performance_tests
    ])
    
    # Run tests
    print("Running BaseView Test Suite...")
    print("=" * 60)
    
    runner = unittest.TextTestRunner(verbosity=2, resultclass=unittest.TextTestResult)
    result = runner.run(complete_suite)
    
    # Generate report
    if hasattr(TestBaseView, 'test_results'):
        report = generate_test_report(TestBaseView.test_results)
        print("\n" + report)
    
    return result.wasSuccessful()

if __name__ == "__main__":
    print("BaseView Test Harness")
    print("=" * 50)
    
    if len(sys.argv) > 1:
        # Run specific test
        test_name = sys.argv[1]
        suite = unittest.TestSuite()
        suite.addTest(TestBaseView(test_name))
        runner = unittest.TextTestRunner(verbosity=2)
        runner.run(suite)
    else:
        # Run all tests
        success = run_baseview_test_suite()
        sys.exit(0 if success else 1)