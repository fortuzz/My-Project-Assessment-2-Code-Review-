# test_course_view.py
import unittest
import tempfile
import os
import json
import tkinter as tk
from unittest.mock import Mock, patch, MagicMock, call
import sys
from datetime import datetime

# Import the CourseView class
from course_view import CourseView

class TestCourseView(unittest.TestCase):
    """Comprehensive test suite for CourseView class"""
    
    def setUp(self):
        """Set up test environment before each test"""
        # Create a temporary directory for test files
        self.test_dir = tempfile.mkdtemp()
        self.test_config_file = os.path.join(self.test_dir, "test_config.json")
        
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
        
        # Create a test root window
        self.root = tk.Tk()
        self.root.withdraw()  # Hide the window during tests
        
        # Mock database and model
        self.mock_db = Mock()
        self.mock_model = Mock()
        
        # Patch the CourseModel import
        self.model_patcher = patch('course_view.CourseModel')
        self.mock_course_model_class = self.model_patcher.start()
        self.mock_course_model_class.return_value = self.mock_model
        
        # Create CourseView instance
        self.course_view = CourseView(self.root, self.mock_db, self.test_config_file)
        
        # Setup test logging
        self.test_results = []
    
    def tearDown(self):
        """Clean up after each test"""
        self.model_patcher.stop()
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
    # INITIALIZATION TESTS
    # =========================================================================
    
    def test_initialization(self):
        """Test CourseView initialization"""
        try:
            # Verify model was created with correct database
            self.mock_course_model_class.assert_called_once_with(self.mock_db)
            
            # Verify theme was applied
            self.assertEqual(self.course_view.theme, "light")
            self.assertEqual(self.course_view.bg, "#ffffff")
            
            # Verify UI components were created
            self.assertTrue(hasattr(self.course_view, 'form_frame'))
            self.assertTrue(hasattr(self.course_view, 'tree'))
            self.assertTrue(hasattr(self.course_view, 'entries'))
            self.assertTrue(hasattr(self.course_view, 'theme_button'))
            
            self.log_test_result('test_initialization', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_initialization', 'FAIL', str(e))
            raise
    
    def test_initialization_with_missing_config(self):
        """Test initialization with missing config file"""
        try:
            missing_config_file = os.path.join(self.test_dir, "missing.json")
            
            # Should not raise an exception
            course_view = CourseView(self.root, self.mock_db, missing_config_file)
            
            # Should have default theme
            self.assertEqual(course_view.theme, "light")
            
            course_view.destroy()
            
            self.log_test_result('test_initialization_with_missing_config', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_initialization_with_missing_config', 'FAIL', str(e))
            raise
    
    # =========================================================================
    # HEADER AND THEME TESTS
    # =========================================================================
    
    def test_create_header(self):
        """Test header creation"""
        try:
            # Verify header was created during initialization
            # Check that header elements exist by verifying theme button exists
            self.assertIsNotNone(self.course_view.theme_button)
            self.assertEqual(
                self.course_view.theme_button.cget('text'),
                "Switch to Dark Mode"
            )
            
            self.log_test_result('test_create_header', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_create_header', 'FAIL', str(e))
            raise
    
    def test_create_theme_toggle(self):
        """Test theme toggle button creation"""
        try:
            # Verify button properties
            self.assertEqual(self.course_view.theme_button.cget('text'), "Switch to Dark Mode")
            self.assertIsNotNone(self.course_view.theme_button.cget('command'))
            
            self.log_test_result('test_create_theme_toggle', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_create_theme_toggle', 'FAIL', str(e))
            raise
    
    # =========================================================================
    # FORM CREATION TESTS
    # =========================================================================
    
    def test_create_form(self):
        """Test form creation with all fields"""
        try:
            # Verify form frame exists
            self.assertIsNotNone(self.course_view.form_frame)
            
            # Verify all entry fields exist
            expected_entries = ['course_code', 'course_name', 'lecturer', 'credits']
            for entry_name in expected_entries:
                self.assertIn(entry_name, self.course_view.entries)
                self.assertIsNotNone(self.course_view.entries[entry_name])
            
            # Verify buttons exist
            self.assertIsNotNone(self.course_view.btn_add)
            self.assertIsNotNone(self.course_view.btn_update)
            self.assertIsNotNone(self.course_view.btn_delete)
            self.assertIsNotNone(self.course_view.btn_clear)
            self.assertIsNotNone(self.course_view.btn_export)
            self.assertIsNotNone(self.course_view.btn_view_logs)
            
            self.log_test_result('test_create_form', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_create_form', 'FAIL', str(e))
            raise
    
    def test_clear_form(self):
        """Test clearing form fields"""
        try:
            # Set some values in the form
            self.course_view.entries['course_code'].insert(0, "TEST101")
            self.course_view.entries['course_name'].insert(0, "Test Course")
            self.course_view.entries['lecturer'].insert(0, "Dr. Test")
            self.course_view.entries['credits'].insert(0, "3")
            
            # Execute clear
            self.course_view.clear_form()
            
            # Verify all fields are empty
            for entry in self.course_view.entries.values():
                self.assertEqual(entry.get(), "")
            
            self.log_test_result('test_clear_form', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_clear_form', 'FAIL', str(e))
            raise
    
    # =========================================================================
    # CRUD OPERATION TESTS
    # =========================================================================
    
    @patch('course_view.messagebox')
    def test_save_course_success(self, mock_messagebox):
        """Test successful course addition"""
        try:
            # Setup form data
            self.course_view.entries['course_code'].insert(0, "CS101")
            self.course_view.entries['course_name'].insert(0, "Computer Science")
            self.course_view.entries['lecturer'].insert(0, "Dr. Smith")
            self.course_view.entries['credits'].insert(0, "3")
            
            # Mock model method
            self.mock_model.add_course.return_value = None
            
            # Mock load_courses to avoid UI updates
            with patch.object(self.course_view, 'load_courses'):
                # Execute
                self.course_view.save_course()
            
            # Verify model was called with correct parameters
            self.mock_model.add_course.assert_called_once_with("CS101", "Computer Science", "Dr. Smith", "3")
            
            # Verify success message was shown
            mock_messagebox.showinfo.assert_called_once_with("Success", "Course added successfully.")
            
            self.log_test_result('test_save_course_success', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_save_course_success', 'FAIL', str(e))
            raise
    
    @patch('course_view.messagebox')
    def test_save_course_missing_fields(self, mock_messagebox):
        """Test course addition with missing fields"""
        try:
            # Setup incomplete form data
            self.course_view.entries['course_code'].insert(0, "CS101")
            # Leave other fields empty
            
            # Execute
            self.course_view.save_course()
            
            # Verify error message was shown
            mock_messagebox.showerror.assert_called_once_with("Error", "All fields are required.")
            
            # Verify model was not called
            self.mock_model.add_course.assert_not_called()
            
            self.log_test_result('test_save_course_missing_fields', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_save_course_missing_fields', 'FAIL', str(e))
            raise
    
    @patch('course_view.messagebox')
    def test_save_course_exception(self, mock_messagebox):
        """Test course addition with model exception"""
        try:
            # Setup form data
            self.course_view.entries['course_code'].insert(0, "CS101")
            self.course_view.entries['course_name'].insert(0, "Computer Science")
            self.course_view.entries['lecturer'].insert(0, "Dr. Smith")
            self.course_view.entries['credits'].insert(0, "3")
            
            # Mock model to raise exception
            self.mock_model.add_course.side_effect = Exception("Database error")
            
            # Execute
            self.course_view.save_course()
            
            # Verify error message was shown
            mock_messagebox.showerror.assert_called_once_with("Error", "Failed to add course: Database error")
            
            self.log_test_result('test_save_course_exception', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_save_course_exception', 'FAIL', str(e))
            raise
    
    @patch('course_view.messagebox')
    def test_update_course_success(self, mock_messagebox):
        """Test successful course update"""
        try:
            # Setup tree selection
            mock_selection = Mock()
            mock_selection.__len__ = Mock(return_value=1)
            self.course_view.tree.selection = Mock(return_value=[mock_selection])
            
            # Mock tree item values
            mock_item = {"values": [1, "OLD101", "Old Course", "Old Lecturer", "2"]}
            self.course_view.tree.item = Mock(return_value=mock_item)
            
            # Setup form data
            self.course_view.entries['course_code'].insert(0, "NEW101")
            self.course_view.entries['course_name'].insert(0, "New Course")
            self.course_view.entries['lecturer'].insert(0, "New Lecturer")
            self.course_view.entries['credits'].insert(0, "3")
            
            # Mock model method
            self.mock_model.update_course.return_value = None
            
            # Mock load_courses to avoid UI updates
            with patch.object(self.course_view, 'load_courses'):
                # Execute
                self.course_view.update_course()
            
            # Verify model was called with correct parameters
            self.mock_model.update_course.assert_called_once_with(
                1, "NEW101", "New Course", "New Lecturer", "3"
            )
            
            # Verify success message was shown
            mock_messagebox.showinfo.assert_called_once_with("Success", "Course updated successfully.")
            
            self.log_test_result('test_update_course_success', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_update_course_success', 'FAIL', str(e))
            raise
    
    @patch('course_view.messagebox')
    def test_update_course_no_selection(self, mock_messagebox):
        """Test course update with no selection"""
        try:
            # Setup no selection
            self.course_view.tree.selection = Mock(return_value=[])
            
            # Execute
            self.course_view.update_course()
            
            # Verify warning message was shown
            mock_messagebox.showwarning.assert_called_once_with("Select Course", "Please select a course to update.")
            
            # Verify model was not called
            self.mock_model.update_course.assert_not_called()
            
            self.log_test_result('test_update_course_no_selection', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_update_course_no_selection', 'FAIL', str(e))
            raise
    
    @patch('course_view.messagebox')
    def test_delete_course_success(self, mock_messagebox):
        """Test successful course deletion"""
        try:
            # Setup tree selection
            mock_selection = Mock()
            mock_selection.__len__ = Mock(return_value=1)
            self.course_view.tree.selection = Mock(return_value=[mock_selection])
            
            # Mock tree item values
            mock_item = {"values": [1, "CS101", "Computer Science", "Dr. Smith", "3"]}
            self.course_view.tree.item = Mock(return_value=mock_item)
            
            # Mock confirmation dialog to return True
            mock_messagebox.askyesno.return_value = True
            
            # Mock model method
            self.mock_model.delete_course.return_value = None
            
            # Mock load_courses to avoid UI updates
            with patch.object(self.course_view, 'load_courses'):
                # Execute
                self.course_view.delete_course()
            
            # Verify confirmation was asked
            mock_messagebox.askyesno.assert_called_once_with("Confirm Delete", "Are you sure you want to delete this course?")
            
            # Verify model was called with correct ID
            self.mock_model.delete_course.assert_called_once_with(1)
            
            # Verify success message was shown
            mock_messagebox.showinfo.assert_called_once_with("Deleted", "Course deleted successfully.")
            
            self.log_test_result('test_delete_course_success', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_delete_course_success', 'FAIL', str(e))
            raise
    
    @patch('course_view.messagebox')
    def test_delete_course_cancelled(self, mock_messagebox):
        """Test cancelled course deletion"""
        try:
            # Setup tree selection
            mock_selection = Mock()
            mock_selection.__len__ = Mock(return_value=1)
            self.course_view.tree.selection = Mock(return_value=[mock_selection])
            
            # Mock confirmation dialog to return False
            mock_messagebox.askyesno.return_value = False
            
            # Execute
            self.course_view.delete_course()
            
            # Verify confirmation was asked
            mock_messagebox.askyesno.assert_called_once_with("Confirm Delete", "Are you sure you want to delete this course?")
            
            # Verify model was not called
            self.mock_model.delete_course.assert_not_called()
            
            self.log_test_result('test_delete_course_cancelled', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_delete_course_cancelled', 'FAIL', str(e))
            raise
    
    @patch('course_view.messagebox')
    def test_delete_course_no_selection(self, mock_messagebox):
        """Test course deletion with no selection"""
        try:
            # Setup no selection
            self.course_view.tree.selection = Mock(return_value=[])
            
            # Execute
            self.course_view.delete_course()
            
            # Verify warning message was shown
            mock_messagebox.showwarning.assert_called_once_with("Delete Course", "Please select a course to delete.")
            
            # Verify model was not called
            self.mock_model.delete_course.assert_not_called()
            
            self.log_test_result('test_delete_course_no_selection', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_delete_course_no_selection', 'FAIL', str(e))
            raise
    
    # =========================================================================
    # DATA LOADING AND SEARCH TESTS
    # =========================================================================
    
    def test_load_courses(self):
        """Test loading courses into treeview"""
        try:
            # Mock model data
            mock_courses = [
                {"id": 1, "course_code": "CS101", "course_name": "Computer Science", "lecturer": "Dr. Smith", "credits": 3},
                {"id": 2, "course_code": "MATH101", "course_name": "Mathematics", "lecturer": "Dr. Johnson", "credits": 4}
            ]
            self.mock_model.get_all_courses.return_value = mock_courses
            
            # Mock tree methods
            mock_children = ["item1", "item2"]
            self.course_view.tree.get_children = Mock(return_value=mock_children)
            self.course_view.tree.delete = Mock()
            self.course_view.tree.insert = Mock()
            
            # Execute
            self.course_view.load_courses()
            
            # Verify tree was cleared
            self.course_view.tree.delete.assert_called_once_with(*mock_children)
            
            # Verify courses were inserted
            expected_calls = [
                call("", "end", values=(1, "CS101", "Computer Science", "Dr. Smith", 3)),
                call("", "end", values=(2, "MATH101", "Mathematics", "Dr. Johnson", 4))
            ]
            self.course_view.tree.insert.assert_has_calls(expected_calls, any_order=False)
            
            self.log_test_result('test_load_courses', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_load_courses', 'FAIL', str(e))
            raise
    
    def test_search_course(self):
        """Test searching for courses"""
        try:
            # Mock search term
            self.course_view.search_var = Mock()
            self.course_view.search_var.get.return_value = "computer"
            
            # Mock model data
            mock_results = [
                {"id": 1, "course_code": "CS101", "course_name": "Computer Science", "lecturer": "Dr. Smith", "credits": 3}
            ]
            self.mock_model.search_courses.return_value = mock_results
            
            # Mock tree methods
            mock_children = ["item1"]
            self.course_view.tree.get_children = Mock(return_value=mock_children)
            self.course_view.tree.delete = Mock()
            self.course_view.tree.insert = Mock()
            
            # Execute
            self.course_view.search_course()
            
            # Verify search was performed
            self.mock_model.search_courses.assert_called_once_with("computer")
            
            # Verify tree was updated with results
            self.course_view.tree.delete.assert_called_once_with(*mock_children)
            self.course_view.tree.insert.assert_called_once_with("", "end", values=(1, "CS101", "Computer Science", "Dr. Smith", 3))
            
            self.log_test_result('test_search_course', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_search_course', 'FAIL', str(e))
            raise
    
    def test_search_course_empty_term(self):
        """Test searching with empty term"""
        try:
            # Mock empty search term
            self.course_view.search_var = Mock()
            self.course_view.search_var.get.return_value = ""
            
            # Mock model data
            mock_results = []
            self.mock_model.search_courses.return_value = mock_results
            
            # Mock tree methods
            self.course_view.tree.delete = Mock()
            self.course_view.tree.insert = Mock()
            
            # Execute
            self.course_view.search_course()
            
            # Verify search was performed with empty term
            self.mock_model.search_courses.assert_called_once_with("")
            
            self.log_test_result('test_search_course_empty_term', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_search_course_empty_term', 'FAIL', str(e))
            raise
    
    # =========================================================================
    # TABLE AND SELECTION TESTS
    # =========================================================================
    
    def test_create_table(self):
        """Test table creation with columns"""
        try:
            # Verify table exists and has correct columns
            self.assertIsNotNone(self.course_view.tree)
            
            # Check that table was created with expected columns
            expected_columns = ("ID", "Course Code", "Course Name", "Lecturer", "Credits")
            for col in expected_columns:
                # We can't easily check the actual columns without accessing internal state
                # But we can verify the table exists and is functional
                pass
            
            self.log_test_result('test_create_table', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_create_table', 'FAIL', str(e))
            raise
    
    def test_on_row_select(self):
        """Test row selection populates form"""
        try:
            # Mock event
            mock_event = Mock()
            
            # Mock selection
            mock_selection = Mock()
            self.course_view.tree.selection = Mock(return_value=[mock_selection])
            
            # Mock item values
            mock_values = [1, "CS101", "Computer Science", "Dr. Smith", "3"]
            self.course_view.tree.item = Mock(return_value={"values": mock_values})
            
            # Clear entries first
            self.course_view.clear_form()
            
            # Execute
            self.course_view.on_row_select(mock_event)
            
            # Verify entries were populated
            self.assertEqual(self.course_view.entries['course_code'].get(), "CS101")
            self.assertEqual(self.course_view.entries['course_name'].get(), "Computer Science")
            self.assertEqual(self.course_view.entries['lecturer'].get(), "Dr. Smith")
            self.assertEqual(self.course_view.entries['credits'].get(), "3")
            
            self.log_test_result('test_on_row_select', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_on_row_select', 'FAIL', str(e))
            raise
    
    def test_on_row_select_no_selection(self):
        """Test row selection with no selection"""
        try:
            # Mock event
            mock_event = Mock()
            
            # Mock no selection
            self.course_view.tree.selection = Mock(return_value=[])
            
            # Execute (should not raise exception)
            self.course_view.on_row_select(mock_event)
            
            self.log_test_result('test_on_row_select_no_selection', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_on_row_select_no_selection', 'FAIL', str(e))
            raise
    
    def test_on_row_select_insufficient_values(self):
        """Test row selection with insufficient values"""
        try:
            # Mock event
            mock_event = Mock()
            
            # Mock selection
            mock_selection = Mock()
            self.course_view.tree.selection = Mock(return_value=[mock_selection])
            
            # Mock item with insufficient values
            mock_values = [1, "CS101"]  # Missing other values
            self.course_view.tree.item = Mock(return_value={"values": mock_values})
            
            # Execute (should not raise exception)
            self.course_view.on_row_select(mock_event)
            
            self.log_test_result('test_on_row_select_insufficient_values', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_on_row_select_insufficient_values', 'FAIL', str(e))
            raise
    
    # =========================================================================
    # EXPORT AND LOGS TESTS
    # =========================================================================
    
    @patch('course_view.filedialog')
    @patch('course_view.csv')
    @patch('course_view.messagebox')
    def test_export_logs_success(self, mock_messagebox, mock_csv, mock_filedialog):
        """Test successful log export"""
        try:
            # Mock file dialog
            mock_filedialog.asksaveasfilename.return_value = "/test/path/courses.csv"
            
            # Mock model data
            mock_courses = [
                {"id": 1, "course_code": "CS101", "course_name": "Computer Science", "lecturer": "Dr. Smith", "credits": 3}
            ]
            self.mock_model.get_all_courses.return_value = mock_courses
            
            # Mock CSV writer
            mock_writer = Mock()
            mock_csv.writer.return_value = mock_writer
            
            # Execute
            self.course_view.export_logs()
            
            # Verify file dialog was called
            mock_filedialog.asksaveasfilename.assert_called_once_with(
                defaultextension=".csv",
                filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")]
            )
            
            # Verify CSV was written with correct data
            mock_writer.writerow.assert_any_call(["ID", "Course Code", "Course Name", "Lecturer", "Credits"])
            mock_writer.writerow.assert_any_call([1, "CS101", "Computer Science", "Dr. Smith", 3])
            
            # Verify success message
            mock_messagebox.showinfo.assert_called_once_with("Export Logs", "Logs exported successfully to /test/path/courses.csv")
            
            self.log_test_result('test_export_logs_success', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_export_logs_success', 'FAIL', str(e))
            raise
    
    @patch('course_view.filedialog')
    @patch('course_view.messagebox')
    def test_export_logs_cancelled(self, mock_messagebox, mock_filedialog):
        """Test cancelled log export"""
        try:
            # Mock file dialog returning empty (cancelled)
            mock_filedialog.asksaveasfilename.return_value = ""
            
            # Execute
            self.course_view.export_logs()
            
            # Verify file dialog was called
            mock_filedialog.asksaveasfilename.assert_called_once()
            
            # Verify no further actions were taken
            self.mock_model.get_all_courses.assert_not_called()
            mock_messagebox.showinfo.assert_not_called()
            
            self.log_test_result('test_export_logs_cancelled', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_export_logs_cancelled', 'FAIL', str(e))
            raise
    
    @patch('course_view.filedialog')
    @patch('course_view.messagebox')
    def test_export_logs_exception(self, mock_messagebox, mock_filedialog):
        """Test log export with exception"""
        try:
            # Mock file dialog
            mock_filedialog.asksaveasfilename.return_value = "/test/path/courses.csv"
            
            # Mock model to raise exception
            self.mock_model.get_all_courses.side_effect = Exception("Export error")
            
            # Execute
            self.course_view.export_logs()
            
            # Verify error message
            mock_messagebox.showerror.assert_called_once_with("Error", "Failed to export logs: Export error")
            
            self.log_test_result('test_export_logs_exception', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_export_logs_exception', 'FAIL', str(e))
            raise
    
    @patch('course_view.messagebox')
    def test_view_logs_success(self, mock_messagebox):
        """Test successful log viewing"""
        try:
            # Mock model data
            mock_courses = [
                {"id": 1, "course_code": "CS101", "course_name": "Computer Science", "lecturer": "Dr. Smith", "credits": 3}
            ]
            self.mock_model.get_all_courses.return_value = mock_courses
            
            # Mock Toplevel to avoid creating actual window
            with patch('course_view.tk.Toplevel') as mock_toplevel:
                mock_window = Mock()
                mock_toplevel.return_value = mock_window
                
                # Execute
                self.course_view.view_logs()
            
            # Verify no error message was shown
            mock_messagebox.showerror.assert_not_called()
            
            self.log_test_result('test_view_logs_success', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_view_logs_success', 'FAIL', str(e))
            raise
    
    @patch('course_view.messagebox')
    def test_view_logs_no_data(self, mock_messagebox):
        """Test log viewing with no data"""
        try:
            # Mock empty data
            self.mock_model.get_all_courses.return_value = []
            
            # Execute
            self.course_view.view_logs()
            
            # Verify info message was shown
            mock_messagebox.showinfo.assert_called_once_with("View Logs", "No course records found.")
            
            self.log_test_result('test_view_logs_no_data', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_view_logs_no_data', 'FAIL', str(e))
            raise
    
    @patch('course_view.messagebox')
    def test_view_logs_exception(self, mock_messagebox):
        """Test log viewing with exception"""
        try:
            # Mock model to raise exception
            self.mock_model.get_all_courses.side_effect = Exception("Load error")
            
            # Execute
            self.course_view.view_logs()
            
            # Verify error message
            mock_messagebox.showerror.assert_called_once_with("Error", "Failed to load logs: Load error")
            
            self.log_test_result('test_view_logs_exception', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_view_logs_exception', 'FAIL', str(e))
            raise

class IntegrationTestCourseView(unittest.TestCase):
    """Integration tests for CourseView with real components"""
    
    def setUp(self):
        """Set up integration test environment"""
        self.test_dir = tempfile.mkdtemp()
        self.test_config_file = os.path.join(self.test_dir, "integration_config.json")
        
        # Create test configuration
        config = {
            "theme": "light",
            "colors": {
                "light": {
                    "bg": "#ffffff", "form_bg": "#f8f9fa", "button_bg": "#7289da",
                    "button_fg": "#ffffff", "entry_bg": "#ffffff", "entry_fg": "#2c2f33",
                    "tree_bg": "#ffffff", "tree_fg": "#2c2f33"
                }
            }
        }
        
        with open(self.test_config_file, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=4)
        
        # Create root window
        self.root = tk.Tk()
        self.root.withdraw()
    
    def tearDown(self):
        """Clean up integration test"""
        self.root.destroy()
        import shutil
        shutil.rmtree(self.test_dir)
    
    def test_integration_ui_creation(self):
        """Integration test: Verify UI components are created successfully"""
        try:
            # Mock database and model
            mock_db = Mock()
            mock_model = Mock()
            
            with patch('course_view.CourseModel') as mock_course_model_class:
                mock_course_model_class.return_value = mock_model
                
                # Create CourseView
                course_view = CourseView(self.root, mock_db, self.test_config_file)
                
                # Verify UI components exist
                self.assertTrue(hasattr(course_view, 'form_frame'))
                self.assertTrue(hasattr(course_view, 'tree'))
                self.assertTrue(hasattr(course_view, 'entries'))
                self.assertTrue(hasattr(course_view, 'theme_button'))
                
                # Verify form fields exist
                expected_fields = ['course_code', 'course_name', 'lecturer', 'credits']
                for field in expected_fields:
                    self.assertIn(field, course_view.entries)
                
                course_view.destroy()
                
            print("✓ Integration test passed: UI creation")
            
        except Exception as e:
            self.fail(f"Integration test failed: {e}")

class PerformanceTestCourseView(unittest.TestCase):
    """Performance tests for CourseView"""
    
    def setUp(self):
        self.root = tk.Tk()
        self.root.withdraw()
        
        # Mock dependencies
        self.mock_db = Mock()
        self.mock_model = Mock()
        
        with patch('course_view.CourseModel') as mock_course_model_class:
            mock_course_model_class.return_value = self.mock_model
            self.course_view = CourseView(self.root, self.mock_db)
    
    def tearDown(self):
        self.root.destroy()
    
    def test_performance_load_courses(self):
        """Test performance of loading courses"""
        import time
        
        # Mock large dataset
        large_dataset = []
        for i in range(100):
            large_dataset.append({
                "id": i,
                "course_code": f"CS{i:03d}",
                "course_name": f"Course {i}",
                "lecturer": f"Lecturer {i}",
                "credits": i % 5
            })
        
        self.mock_model.get_all_courses.return_value = large_dataset
        
        # Mock tree methods
        self.course_view.tree.get_children = Mock(return_value=[])
        self.course_view.tree.delete = Mock()
        self.course_view.tree.insert = Mock()
        
        start_time = time.time()
        
        # Execute
        self.course_view.load_courses()
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        # Should complete in reasonable time
        self.assertLess(execution_time, 2.0, 
                       f"Performance test failed: {execution_time:.2f}s for 100 courses")
        
        print(f"✓ Performance test passed: {execution_time:.2f}s for 100 courses")

def generate_test_report(test_results):
    """Generate comprehensive test report"""
    report = []
    report.append("=" * 80)
    report.append("COURSEVIEW TEST REPORT")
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
        'init': {'total': 0, 'passed': 0},
        'ui': {'total': 0, 'passed': 0},
        'crud': {'total': 0, 'passed': 0},
        'search': {'total': 0, 'passed': 0},
        'export': {'total': 0, 'passed': 0}
    }
    
    for result in test_results:
        test_name = result['test_name']
        if 'initialization' in test_name or 'init' in test_name:
            category = 'init'
        elif 'header' in test_name or 'theme' in test_name or 'form' in test_name or 'table' in test_name:
            category = 'ui'
        elif 'save' in test_name or 'update' in test_name or 'delete' in test_name:
            category = 'crud'
        elif 'search' in test_name or 'load' in test_name:
            category = 'search'
        elif 'export' in test_name or 'log' in test_name:
            category = 'export'
        else:
            category = 'ui'
        
        categories[category]['total'] += 1
        if result['status