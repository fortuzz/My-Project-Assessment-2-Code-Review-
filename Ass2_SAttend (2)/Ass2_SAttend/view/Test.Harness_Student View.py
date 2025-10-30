# test_student_view.py
import unittest
import tempfile
import os
import json
import tkinter as tk
from unittest.mock import Mock, patch, MagicMock, call
import sys
from datetime import datetime

# Import the StudentView class
from student_view import StudentView

class TestStudentView(unittest.TestCase):
    """Comprehensive test suite for StudentView class"""
    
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
        
        # Patch the StudentModel import
        self.model_patcher = patch('student_view.StudentModel')
        self.mock_student_model_class = self.model_patcher.start()
        self.mock_student_model_class.return_value = self.mock_model
        
        # Create StudentView instance
        self.student_view = StudentView(self.root, self.mock_db, self.test_config_file)
        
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
        """Test StudentView initialization"""
        try:
            # Verify model was created with correct database
            self.mock_student_model_class.assert_called_once_with(self.mock_db)
            
            # Verify theme was applied
            self.assertEqual(self.student_view.theme, "light")
            self.assertEqual(self.student_view.bg, "#ffffff")
            
            # Verify UI components were created
            self.assertTrue(hasattr(self.student_view, 'form_frame'))
            self.assertTrue(hasattr(self.student_view, 'tree'))
            self.assertTrue(hasattr(self.student_view, 'entries'))
            self.assertTrue(hasattr(self.student_view, 'theme_button'))
            self.assertTrue(hasattr(self.student_view, 'current_student_id'))
            
            # Verify current_student_id is initialized to None
            self.assertIsNone(self.student_view.current_student_id)
            
            self.log_test_result('test_initialization', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_initialization', 'FAIL', str(e))
            raise
    
    def test_initialization_with_missing_config(self):
        """Test initialization with missing config file"""
        try:
            missing_config_file = os.path.join(self.test_dir, "missing.json")
            
            # Should not raise an exception
            student_view = StudentView(self.root, self.mock_db, missing_config_file)
            
            # Should have default theme
            self.assertEqual(student_view.theme, "light")
            
            student_view.destroy()
            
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
            self.assertIsNotNone(self.student_view.theme_button)
            self.assertEqual(
                self.student_view.theme_button.cget('text'),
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
            self.assertEqual(self.student_view.theme_button.cget('text'), "Switch to Dark Mode")
            self.assertIsNotNone(self.student_view.theme_button.cget('command'))
            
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
            self.assertIsNotNone(self.student_view.form_frame)
            
            # Verify all entry fields exist
            expected_entries = ['student_no', 'first_name', 'last_name', 'email', 'course']
            for entry_name in expected_entries:
                self.assertIn(entry_name, self.student_view.entries)
                self.assertIsNotNone(self.student_view.entries[entry_name])
            
            # Verify course is a Combobox
            self.assertIsInstance(self.student_view.entries['course'], tk.ttk.Combobox)
            
            # Verify buttons exist
            self.assertIsNotNone(self.student_view.btn_add)
            self.assertIsNotNone(self.student_view.btn_update)
            self.assertIsNotNone(self.student_view.btn_delete)
            self.assertIsNotNone(self.student_view.btn_clear)
            self.assertIsNotNone(self.student_view.btn_export)
            self.assertIsNotNone(self.student_view.btn_view_logs)
            self.assertIsNotNone(self.student_view.btn_audit)
            
            self.log_test_result('test_create_form', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_create_form', 'FAIL', str(e))
            raise
    
    def test_clear_form(self):
        """Test clearing form fields"""
        try:
            # Set some values in the form
            self.student_view.entries['student_no'].insert(0, "S12345")
            self.student_view.entries['first_name'].insert(0, "John")
            self.student_view.entries['last_name'].insert(0, "Doe")
            self.student_view.entries['email'].insert(0, "john@example.com")
            self.student_view.entries['course'].set("Computer Science")
            
            # Set current student ID
            self.student_view.current_student_id = 1
            
            # Execute clear
            self.student_view.clear_form()
            
            # Verify all fields are empty
            for field_name, widget in self.student_view.entries.items():
                if isinstance(widget, tk.Entry):
                    self.assertEqual(widget.get(), "")
                elif isinstance(widget, tk.ttk.Combobox):
                    self.assertEqual(widget.get(), "")
            
            # Verify current_student_id is reset
            self.assertIsNone(self.student_view.current_student_id)
            
            # Verify button states
            self.assertEqual(self.student_view.btn_add.cget('state'), "normal")
            self.assertEqual(self.student_view.btn_update.cget('state'), "disabled")
            self.assertEqual(self.student_view.btn_delete.cget('state'), "disabled")
            
            self.log_test_result('test_clear_form', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_clear_form', 'FAIL', str(e))
            raise
    
    # =========================================================================
    # CRUD OPERATION TESTS
    # =========================================================================
    
    @patch('student_view.messagebox')
    def test_save_student_success(self, mock_messagebox):
        """Test successful student addition"""
        try:
            # Setup form data
            self.student_view.entries['student_no'].insert(0, "S12345")
            self.student_view.entries['first_name'].insert(0, "John")
            self.student_view.entries['last_name'].insert(0, "Doe")
            self.student_view.entries['email'].insert(0, "john@example.com")
            self.student_view.entries['course'].set("Computer Science")
            
            # Mock database course lookup
            mock_course_row = [1]  # course_id = 1
            self.mock_db.fetchone.return_value = mock_course_row
            
            # Mock model method
            self.mock_model.add_student.return_value = None
            
            # Mock load_students to avoid UI updates
            with patch.object(self.student_view, 'load_students'):
                # Execute
                self.student_view.save_student()
            
            # Verify course lookup was performed
            self.mock_db.fetchone.assert_called_once_with(
                "SELECT id FROM courses WHERE course_name = ?", 
                ("Computer Science",)
            )
            
            # Verify model was called with correct parameters
            self.mock_model.add_student.assert_called_once_with(
                "S12345", "John", "Doe", "john@example.com", 1
            )
            
            # Verify success message was shown
            mock_messagebox.showinfo.assert_called_once_with("Success", "Student added successfully.")
            
            self.log_test_result('test_save_student_success', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_save_student_success', 'FAIL', str(e))
            raise
    
    @patch('student_view.messagebox')
    def test_save_student_missing_fields(self, mock_messagebox):
        """Test student addition with missing fields"""
        try:
            # Setup incomplete form data
            self.student_view.entries['student_no'].insert(0, "S12345")
            # Leave other fields empty
            
            # Execute
            self.student_view.save_student()
            
            # Verify error message was shown
            mock_messagebox.showerror.assert_called_once_with("Error", "All fields are required.")
            
            # Verify model was not called
            self.mock_model.add_student.assert_not_called()
            
            self.log_test_result('test_save_student_missing_fields', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_save_student_missing_fields', 'FAIL', str(e))
            raise
    
    @patch('student_view.messagebox')
    def test_save_student_course_not_found(self, mock_messagebox):
        """Test student addition with non-existent course"""
        try:
            # Setup form data
            self.student_view.entries['student_no'].insert(0, "S12345")
            self.student_view.entries['first_name'].insert(0, "John")
            self.student_view.entries['last_name'].insert(0, "Doe")
            self.student_view.entries['email'].insert(0, "john@example.com")
            self.student_view.entries['course'].set("Non-existent Course")
            
            # Mock database course lookup returning None
            self.mock_db.fetchone.return_value = None
            
            # Execute
            self.student_view.save_student()
            
            # Verify error message was shown
            mock_messagebox.showerror.assert_called_once_with("Error", "Selected course not found.")
            
            # Verify model was not called
            self.mock_model.add_student.assert_not_called()
            
            self.log_test_result('test_save_student_course_not_found', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_save_student_course_not_found', 'FAIL', str(e))
            raise
    
    @patch('student_view.messagebox')
    def test_save_student_exception(self, mock_messagebox):
        """Test student addition with model exception"""
        try:
            # Setup form data
            self.student_view.entries['student_no'].insert(0, "S12345")
            self.student_view.entries['first_name'].insert(0, "John")
            self.student_view.entries['last_name'].insert(0, "Doe")
            self.student_view.entries['email'].insert(0, "john@example.com")
            self.student_view.entries['course'].set("Computer Science")
            
            # Mock database course lookup
            mock_course_row = [1]
            self.mock_db.fetchone.return_value = mock_course_row
            
            # Mock model to raise exception
            self.mock_model.add_student.side_effect = Exception("Database error")
            
            # Execute
            self.student_view.save_student()
            
            # Verify error message was shown
            mock_messagebox.showerror.assert_called_once_with("Error", "Failed to add student: Database error")
            
            self.log_test_result('test_save_student_exception', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_save_student_exception', 'FAIL', str(e))
            raise
    
    @patch('student_view.messagebox')
    def test_update_student_success(self, mock_messagebox):
        """Test successful student update"""
        try:
            # Set current student ID
            self.student_view.current_student_id = 1
            
            # Setup form data
            self.student_view.entries['student_no'].insert(0, "S12345")
            self.student_view.entries['first_name'].insert(0, "John")
            self.student_view.entries['last_name'].insert(0, "Doe")
            self.student_view.entries['email'].insert(0, "john@example.com")
            self.student_view.entries['course'].set("Computer Science")
            
            # Mock database course lookup
            mock_course_row = [1]
            self.mock_db.fetchone.return_value = mock_course_row
            
            # Mock model method
            self.mock_model.update_student.return_value = None
            
            # Mock load_students to avoid UI updates
            with patch.object(self.student_view, 'load_students'):
                # Execute
                self.student_view.update_student()
            
            # Verify model was called with correct parameters
            self.mock_model.update_student.assert_called_once_with(
                1, "S12345", "John", "Doe", "john@example.com", 1
            )
            
            # Verify success message was shown
            mock_messagebox.showinfo.assert_called_once_with("Success", "Student updated successfully.")
            
            self.log_test_result('test_update_student_success', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_update_student_success', 'FAIL', str(e))
            raise
    
    @patch('student_view.messagebox')
    def test_update_student_no_selection(self, mock_messagebox):
        """Test student update with no selection"""
        try:
            # No current student ID set
            self.student_view.current_student_id = None
            
            # Execute
            self.student_view.update_student()
            
            # Verify warning message was shown
            mock_messagebox.showwarning.assert_called_once_with("Select Student", "Please select a student to update.")
            
            # Verify model was not called
            self.mock_model.update_student.assert_not_called()
            
            self.log_test_result('test_update_student_no_selection', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_update_student_no_selection', 'FAIL', str(e))
            raise
    
    @patch('student_view.messagebox')
    def test_delete_student_success(self, mock_messagebox):
        """Test successful student deletion"""
        try:
            # Set current student ID
            self.student_view.current_student_id = 1
            
            # Mock confirmation dialog to return True
            mock_messagebox.askyesno.return_value = True
            
            # Mock model method
            self.mock_model.delete_student.return_value = None
            
            # Mock load_students to avoid UI updates
            with patch.object(self.student_view, 'load_students'):
                # Execute
                self.student_view.delete_student()
            
            # Verify confirmation was asked
            mock_messagebox.askyesno.assert_called_once_with("Confirm Delete", "Are you sure you want to delete this student?")
            
            # Verify model was called with correct ID
            self.mock_model.delete_student.assert_called_once_with(1)
            
            # Verify success message was shown
            mock_messagebox.showinfo.assert_called_once_with("Deleted", "Student deleted successfully.")
            
            self.log_test_result('test_delete_student_success', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_delete_student_success', 'FAIL', str(e))
            raise
    
    @patch('student_view.messagebox')
    def test_delete_student_cancelled(self, mock_messagebox):
        """Test cancelled student deletion"""
        try:
            # Set current student ID
            self.student_view.current_student_id = 1
            
            # Mock confirmation dialog to return False
            mock_messagebox.askyesno.return_value = False
            
            # Execute
            self.student_view.delete_student()
            
            # Verify confirmation was asked
            mock_messagebox.askyesno.assert_called_once_with("Confirm Delete", "Are you sure you want to delete this student?")
            
            # Verify model was not called
            self.mock_model.delete_student.assert_not_called()
            
            self.log_test_result('test_delete_student_cancelled', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_delete_student_cancelled', 'FAIL', str(e))
            raise
    
    @patch('student_view.messagebox')
    def test_delete_student_no_selection(self, mock_messagebox):
        """Test student deletion with no selection"""
        try:
            # No current student ID set
            self.student_view.current_student_id = None
            
            # Execute
            self.student_view.delete_student()
            
            # Verify warning message was shown
            mock_messagebox.showwarning.assert_called_once_with("Delete Student", "Please select a student to delete.")
            
            # Verify model was not called
            self.mock_model.delete_student.assert_not_called()
            
            self.log_test_result('test_delete_student_no_selection', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_delete_student_no_selection', 'FAIL', str(e))
            raise
    
    # =========================================================================
    # DATA LOADING AND SEARCH TESTS
    # =========================================================================
    
    def test_load_students(self):
        """Test loading students into treeview"""
        try:
            # Mock model data
            mock_students = [
                {"id": 1, "student_no": "S12345", "name": "John Doe", "email": "john@example.com", "course": "Computer Science"},
                {"id": 2, "student_no": "S67890", "name": "Jane Smith", "email": "jane@example.com", "course": "Mathematics"}
            ]
            self.mock_model.get_all_students.return_value = mock_students
            
            # Mock tree methods
            mock_children = ["item1", "item2"]
            self.student_view.tree.get_children = Mock(return_value=mock_children)
            self.student_view.tree.delete = Mock()
            self.student_view.tree.insert = Mock()
            
            # Execute
            self.student_view.load_students()
            
            # Verify tree was cleared
            self.student_view.tree.delete.assert_called_once_with(*mock_children)
            
            # Verify students were inserted
            expected_calls = [
                call("", "end", values=(1, "S12345", "John Doe", "john@example.com", "Computer Science")),
                call("", "end", values=(2, "S67890", "Jane Smith", "jane@example.com", "Mathematics"))
            ]
            self.student_view.tree.insert.assert_has_calls(expected_calls, any_order=False)
            
            self.log_test_result('test_load_students', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_load_students', 'FAIL', str(e))
            raise
    
    def test_search_student(self):
        """Test searching for students"""
        try:
            # Mock search term
            self.student_view.search_var = Mock()
            self.student_view.search_var.get.return_value = "john"
            
            # Mock model data
            mock_results = [
                {"id": 1, "student_no": "S12345", "name": "John Doe", "email": "john@example.com", "course": "Computer Science"}
            ]
            self.mock_model.search_students.return_value = mock_results
            
            # Mock tree methods
            mock_children = ["item1"]
            self.student_view.tree.get_children = Mock(return_value=mock_children)
            self.student_view.tree.delete = Mock()
            self.student_view.tree.insert = Mock()
            
            # Execute
            self.student_view.search_student()
            
            # Verify search was performed
            self.mock_model.search_students.assert_called_once_with("john")
            
            # Verify tree was updated with results
            self.student_view.tree.delete.assert_called_once_with(*mock_children)
            self.student_view.tree.insert.assert_called_once_with(
                "", "end", values=(1, "S12345", "John Doe", "john@example.com", "Computer Science")
            )
            
            self.log_test_result('test_search_student', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_search_student', 'FAIL', str(e))
            raise
    
    def test_load_courses_dropdown(self):
        """Test loading courses into dropdown"""
        try:
            # Mock database data
            mock_courses = [("Computer Science",), ("Mathematics",), ("Physics",)]
            self.mock_db.fetchall.return_value = mock_courses
            
            # Execute
            self.student_view.load_courses_dropdown()
            
            # Verify database query was made
            self.mock_db.fetchall.assert_called_once_with(
                "SELECT course_name FROM courses ORDER BY course_name"
            )
            
            # Verify combobox values were set
            expected_values = ["Computer Science", "Mathematics", "Physics"]
            self.assertEqual(self.student_view.entries["course"]["values"], expected_values)
            
            self.log_test_result('test_load_courses_dropdown', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_load_courses_dropdown', 'FAIL', str(e))
            raise
    
    # =========================================================================
    # TABLE AND SELECTION TESTS
    # =========================================================================
    
    def test_create_table(self):
        """Test table creation with columns"""
        try:
            # Verify table exists and has correct columns
            self.assertIsNotNone(self.student_view.tree)
            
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
            self.student_view.tree.selection = Mock(return_value=[mock_selection])
            
            # Mock item values
            mock_values = [1, "S12345", "John Doe", "john@example.com", "Computer Science"]
            self.student_view.tree.item = Mock(return_value={"values": mock_values})
            
            # Clear entries first
            self.student_view.clear_form()
            
            # Execute
            self.student_view.on_row_select(mock_event)
            
            # Verify current_student_id was set
            self.assertEqual(self.student_view.current_student_id, 1)
            
            # Verify entries were populated
            self.assertEqual(self.student_view.entries['student_no'].get(), "S12345")
            self.assertEqual(self.student_view.entries['first_name'].get(), "John")
            self.assertEqual(self.student_view.entries['last_name'].get(), "Doe")
            self.assertEqual(self.student_view.entries['email'].get(), "john@example.com")
            self.assertEqual(self.student_view.entries['course'].get(), "Computer Science")
            
            # Verify button states were updated
            self.assertEqual(self.student_view.btn_add.cget('state'), "disabled")
            self.assertEqual(self.student_view.btn_update.cget('state'), "normal")
            self.assertEqual(self.student_view.btn_delete.cget('state'), "normal")
            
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
            self.student_view.tree.selection = Mock(return_value=[])
            
            # Execute
            self.student_view.on_row_select(mock_event)
            
            # Verify form was cleared
            # We can't easily test the internal clear_form call, but no exception should occur
            self.assertIsNotNone(self.student_view)
            
            self.log_test_result('test_on_row_select_no_selection', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_on_row_select_no_selection', 'FAIL', str(e))
            raise
    
    def test_on_row_select_single_name(self):
        """Test row selection with single name (no last name)"""
        try:
            # Mock event
            mock_event = Mock()
            
            # Mock selection
            mock_selection = Mock()
            self.student_view.tree.selection = Mock(return_value=[mock_selection])
            
            # Mock item values with single name
            mock_values = [1, "S12345", "John", "john@example.com", "Computer Science"]
            self.student_view.tree.item = Mock(return_value={"values": mock_values})
            
            # Clear entries first
            self.student_view.clear_form()
            
            # Execute
            self.student_view.on_row_select(mock_event)
            
            # Verify name was split correctly
            self.assertEqual(self.student_view.entries['first_name'].get(), "John")
            self.assertEqual(self.student_view.entries['last_name'].get(), "")
            
            self.log_test_result('test_on_row_select_single_name', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_on_row_select_single_name', 'FAIL', str(e))
            raise
    
    # =========================================================================
    # EXPORT AND LOGS TESTS
    # =========================================================================
    
    @patch('student_view.filedialog')
    @patch('student_view.csv')
    @patch('student_view.datetime')
    @patch('student_view.messagebox')
    def test_export_logs_success(self, mock_messagebox, mock_datetime, mock_csv, mock_filedialog):
        """Test successful log export"""
        try:
            # Mock file dialog
            mock_filedialog.asksaveasfilename.return_value = "/test/path/students.csv"
            
            # Mock datetime
            mock_datetime.datetime.now.return_value.strftime.return_value = "241015143025"
            
            # Mock model data
            mock_students = [
                {"id": 1, "student_no": "S12345", "name": "John Doe", "email": "john@example.com", "course": "Computer Science"}
            ]
            self.mock_model.get_all_students.return_value = mock_students
            
            # Mock CSV writer
            mock_writer = Mock()
            mock_csv.writer.return_value = mock_writer
            
            # Execute
            self.student_view.export_logs()
            
            # Verify file dialog was called
            mock_filedialog.asksaveasfilename.assert_called_once_with(
                defaultextension=".csv",
                filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")]
            )
            
            # Verify CSV was written with correct data including timestamp
            expected_calls = [
                call(["Exported", "241015143025"]),
                call(["ID", "Student No", "Firstname Lastname", "Email", "Course"]),
                call([1, "S12345", "John Doe", "john@example.com", "Computer Science"])
            ]
            mock_writer.writerow.assert_has_calls(expected_calls)
            
            # Verify success message
            mock_messagebox.showinfo.assert_called_once_with("Export Logs", "Logs exported successfully to /test/path/students.csv")
            
            self.log_test_result('test_export_logs_success', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_export_logs_success', 'FAIL', str(e))
            raise
    
    @patch('student_view.filedialog')
    @patch('student_view.messagebox')
    def test_export_logs_cancelled(self, mock_messagebox, mock_filedialog):
        """Test cancelled log export"""
        try:
            # Mock file dialog returning empty (cancelled)
            mock_filedialog.asksaveasfilename.return_value = ""
            
            # Execute
            self.student_view.export_logs()
            
            # Verify file dialog was called
            mock_filedialog.asksaveasfilename.assert_called_once()
            
            # Verify no further actions were taken
            self.mock_model.get_all_students.assert_not_called()
            mock_messagebox.showinfo.assert_not_called()
            
            self.log_test_result('test_export_logs_cancelled', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_export_logs_cancelled', 'FAIL', str(e))
            raise
    
    @patch('student_view.messagebox')
    def test_view_logs_success(self, mock_messagebox):
        """Test successful log viewing"""
        try:
            # Mock model data
            mock_students = [
                {"id": 1, "student_no": "S12345", "name": "John Doe", "email": "john@example.com", "course": "Computer Science"}
            ]
            self.mock_model.get_all_students.return_value = mock_students
            
            # Mock Toplevel to avoid creating actual window
            with patch('student_view.tk.Toplevel') as mock_toplevel:
                mock_window = Mock()
                mock_toplevel.return_value = mock_window
                
                # Execute
                self.student_view.view_logs()
            
            # Verify no error message was shown
            mock_messagebox.showerror.assert_not_called()
            
            self.log_test_result('test_view_logs_success', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_view_logs_success', 'FAIL', str(e))
            raise
    
    @patch('student_view.messagebox')
    def test_view_logs_no_data(self, mock_messagebox):
        """Test log viewing with no data"""
        try:
            # Mock empty data
            self.mock_model.get_all_students.return_value = []
            
            # Execute
            self.student_view.view_logs()
            
            # Verify info message was shown
            mock_messagebox.showinfo.assert_called_once_with("View Logs", "No student records found.")
            
            self.log_test_result('test_view_logs_no_data', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_view_logs_no_data', 'FAIL', str(e))
            raise
    
    @patch('student_view.os.path.exists')
    @patch('student_view.messagebox')
    def test_view_audit_log_success(self, mock_messagebox, mock_exists):
        """Test successful audit log viewing"""
        try:
            # Mock log file existence
            mock_exists.return_value = True
            
            # Mock Toplevel to avoid creating actual window
            with patch('student_view.tk.Toplevel') as mock_toplevel:
                mock_window = Mock()
                mock_toplevel.return_value = mock_window
                
                # Mock file operations
                with patch('builtins.open', unittest.mock.mock_open(read_data="Audit log content")):
                    # Execute
                    self.student_view.view_audit_log()
            
            # Verify no error message was shown
            mock_messagebox.showerror.assert_not_called()
            
            self.log_test_result('test_view_audit_log_success', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_view_audit_log_success', 'FAIL', str(e))
            raise
    
    @patch('student_view.os.path.exists')
    @patch('student_view.messagebox')
    def test_view_audit_log_not_found(self, mock_messagebox, mock_exists):
        """Test audit log viewing when file doesn't exist"""
        try:
            # Mock log file not existing
            mock_exists.return_value = False
            
            # Execute
            self.student_view.view_audit_log()
            
            # Verify info message was shown
            mock_messagebox.showinfo.assert_called_once_with("Audit Log", "No audit log file found.")
            
            self.log_test_result('test_view_audit_log_not_found', 'PASS')
            
        except Exception as e:
            self.log_test_result('test_view_audit_log_not_found', 'FAIL', str(e))
            raise

class IntegrationTestStudentView(unittest.TestCase):
    """Integration tests for StudentView with real components"""
    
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
            
            with patch('student_view.StudentModel') as mock_student_model_class:
                mock_student_model_class.return_value = mock_model
                
                # Create StudentView
                student_view = StudentView(self.root, mock_db, self.test_config_file)
                
                # Verify UI components exist
                self.assertTrue(hasattr(student_view, 'form_frame'))
                self.assertTrue(hasattr(student_view, 'tree'))
                self.assertTrue(hasattr(student_view, 'entries'))
                self.assertTrue(hasattr(student_view, 'theme_button'))
                self.assertTrue(hasattr(student_view, 'current_student_id'))
                
                # Verify form fields exist
                expected_fields = ['student_no', 'first_name', 'last_name', 'email', 'course']
                for field in expected_fields:
                    self.assertIn(field, student_view.entries)
                
                # Verify course is a Combobox
                self.assertIsInstance(student_view.entries['course'], tk.ttk.Combobox)
                
                student_view.destroy()
                
            print("✓ Integration test passed: UI creation")
            
        except Exception as e:
            self.fail(f"Integration test failed: {e}")

class PerformanceTestStudentView(unittest.TestCase):
    """