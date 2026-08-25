"""
================================================================================
ui_forms.py
Purpose: All form classes for the application
Includes: Grades, Attendance, Role Requests, Profile, Manage Users
Security: All forms call Stored Procedures only, handle MLS and RBAC
================================================================================
"""

import customtkinter as ctk
from tkinter import messagebox, ttk
from db_helper import DatabaseHelper
from session_manager import SessionManager


class GradesViewForm:
    """Form to view grades - calls usp_GetGrades"""
    
    def __init__(self, parent):
        self.parent = parent
        self.window = ctk.CTkToplevel(parent)
        self.window.title("View Grades")
        self.window.geometry("1000x650")
        self.window.transient(parent)
        self.window.grab_set()
        
        self.create_widgets()
        self.load_grades()
    
    def create_widgets(self):
        """Create grades view widgets"""
        
        # Title frame
        title_frame = ctk.CTkFrame(self.window, height=60, corner_radius=0)
        title_frame.pack(fill="x")
        title_frame.pack_propagate(False)
        
        title_label = ctk.CTkLabel(
            title_frame,
            text="📊 Grades (Secret - Level 3 Clearance Required)",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title_label.pack(pady=15)
        
        # Info frame
        info_frame = ctk.CTkFrame(self.window, fg_color="#1a1a2e")
        info_frame.pack(fill="x", padx=10, pady=5)
        
        info_label = ctk.CTkLabel(
            info_frame,
            text="⚠️ MLS Active: Copy/Paste/Export disabled for secret data",
            font=ctk.CTkFont(size=11),
            text_color="#e74c3c"
        )
        info_label.pack(pady=5)
        
        # Table frame
        table_frame = ctk.CTkFrame(self.window)
        table_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Create treeview with scrollbar
        tree_frame = ctk.CTkFrame(table_frame)
        tree_frame.pack(fill="both", expand=True)
        
        self.tree = ttk.Treeview(
            tree_frame,
            columns=('Student', 'Course', 'Grade', 'Date', 'EnteredBy'),
            show='headings',
            selectmode='browse'
        )
        
        self.tree.heading('Student', text='Student Name')
        self.tree.heading('Course', text='Course')
        self.tree.heading('Grade', text='Grade')
        self.tree.heading('Date', text='Date Entered')
        self.tree.heading('EnteredBy', text='Entered By')
        
        self.tree.column('Student', width=200)
        self.tree.column('Course', width=250)
        self.tree.column('Grade', width=100)
        self.tree.column('Date', width=150)
        self.tree.column('EnteredBy', width=150)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Buttons
        button_frame = ctk.CTkFrame(self.window, fg_color="transparent")
        button_frame.pack(pady=10)
        
        # Add Record Grade button for Instructors and Admins
        if SessionManager.has_role('Admin', 'Instructor'):
            record_button = ctk.CTkButton(
                button_frame,
                text="Record Grade",
                width=150,
                height=35,
                command=self.show_insert_grade
            )
            record_button.pack(side="left", padx=5)
        
        refresh_button = ctk.CTkButton(
            button_frame,
            text="Refresh",
            width=120,
            height=35,
            command=self.load_grades
        )
        refresh_button.pack(side="left", padx=5)
        
        close_button = ctk.CTkButton(
            button_frame,
            text="Close",
            width=120,
            height=35,
            command=self.window.destroy
        )
        close_button.pack(side="left", padx=5)
    
    def show_insert_grade(self):
        """Show dialog to insert grade"""
        InsertGradeDialog(self.window, self.load_grades)
    
    def load_grades(self):
        """Load grades using usp_GetGrades"""
        try:
            # Check MLS: Grades require clearance level 3 (except for students viewing their own)
            if (SessionManager.get_clearance_level() < 3 and 
                SessionManager.get_role() != 'Student'):
                messagebox.showerror(
                    "Access Denied - MLS",
                    f"MLS Violation: Insufficient clearance level for secret data\n\n"
                    f"Your Clearance: Level {SessionManager.get_clearance_level()}\n"
                    f"Required: Level 3 (Secret)"
                )
                self.window.destroy()
                return
            
            # Call stored procedure
            parameters = [
                ('@RequestingUserID', SessionManager.get_user_id()),
                ('@RequestingUserRole', SessionManager.get_role()),
                ('@RequestingUserClearance', SessionManager.get_clearance_level()),
                ('@StudentIDFilter', None)
            ]
            
            results = DatabaseHelper.execute_sp('usp_GetGrades', parameters)
            
            # Clear existing data
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            # Populate table
            if results:
                for row in results:
                    grade_value = row.get('Grade', 0)
                    grade_str = f"{grade_value:.2f}" if grade_value else "N/A"
                    
                    self.tree.insert('', 'end', values=(
                        row.get('StudentName', 'N/A'),
                        row.get('CourseName', 'N/A'),
                        grade_str,
                        str(row.get('DateEntered', ''))[:10] if row.get('DateEntered') else 'N/A',
                        row.get('EnteredBy', 'N/A')
                    ))
            else:
                messagebox.showinfo("No Data", "No grades found")
        
        except Exception as e:
            messagebox.showerror("Error", f"Error loading grades:\n{str(e)}")
            self.window.destroy()


class InsertGradeDialog:
    """Dialog to insert new grade record"""
    
    def __init__(self, parent, callback):
        self.parent = parent
        self.callback = callback
        
        self.dialog = ctk.CTkToplevel(parent)
        self.dialog.title("Record Grade")
        self.dialog.geometry("400x300")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.create_widgets()
    
    def create_widgets(self):
        """Create insert grade widgets"""
        
        main_frame = ctk.CTkFrame(self.dialog)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Student ID
        ctk.CTkLabel(main_frame, text="Student ID:", font=ctk.CTkFont(size=12)).pack(pady=(10, 5))
        self.student_id_entry = ctk.CTkEntry(main_frame, width=300, height=35)
        self.student_id_entry.pack(pady=(0, 10))
        
        # Course ID
        ctk.CTkLabel(main_frame, text="Course ID:", font=ctk.CTkFont(size=12)).pack(pady=(0, 5))
        self.course_id_entry = ctk.CTkEntry(main_frame, width=300, height=35)
        self.course_id_entry.pack(pady=(0, 10))
        
        # Grade
        ctk.CTkLabel(main_frame, text="Grade:", font=ctk.CTkFont(size=12)).pack(pady=(0, 5))
        self.grade_entry = ctk.CTkEntry(main_frame, width=300, height=35)
        self.grade_entry.pack(pady=(0, 20))
        
        # Buttons
        button_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        button_frame.pack()
        
        submit_button = ctk.CTkButton(
            button_frame,
            text="Submit",
            width=120,
            height=35,
            command=self.submit_grade
        )
        submit_button.pack(side="left", padx=5)
        
        cancel_button = ctk.CTkButton(
            button_frame,
            text="Cancel",
            width=120,
            height=35,
            fg_color="gray",
            command=self.dialog.destroy
        )
        cancel_button.pack(side="left", padx=5)
    
    def submit_grade(self):
        """Submit grade using usp_InsertGrade"""
        try:
            student_id = int(self.student_id_entry.get())
            course_id = int(self.course_id_entry.get())
            grade = float(self.grade_entry.get())
            
            # Get instructor ID from database
            instructor_id = None
            if SessionManager.get_role() == 'Instructor':
                parameters = [
                    ('@UserID', SessionManager.get_user_id())
                ]
                instructor_result = DatabaseHelper.execute_sp('usp_GetInstructorID', parameters)
                if instructor_result:
                    instructor_id = instructor_result[0].get('InstructorID')
            elif SessionManager.get_role() == 'Admin':
                instructor_id = 1  # Default to first instructor
            
            if not instructor_id:
                messagebox.showerror("Error", "Could not determine instructor ID")
                return
            
            parameters = [
                ('@StudentID', student_id),
                ('@CourseID', course_id),
                ('@GradeValue', grade),
                ('@InstructorID', instructor_id),
                ('@RequestingUserRole', SessionManager.get_role()),
                ('@RequestingUserClearance', SessionManager.get_clearance_level())
            ]
            
            results = DatabaseHelper.execute_sp('usp_InsertGrade', parameters)
            
            if results:
                messagebox.showinfo("Success", results[0].get('Message', 'Grade recorded successfully'))
                self.dialog.destroy()
                if self.callback:
                    self.callback()
        
        except ValueError:
            messagebox.showerror("Error", "Please enter valid Student ID, Course ID, and Grade")
        except Exception as e:
            messagebox.showerror("Error", f"Error recording grade:\n{str(e)}")
class AttendanceForm:
    """Form to view and manage attendance - calls usp_GetAttendance, usp_InsertAttendance"""
    
    def __init__(self, parent):
        self.parent = parent
        self.window = ctk.CTkToplevel(parent)
        self.window.title("Attendance Records")
        self.window.geometry("900x600")
        self.window.transient(parent)
        self.window.grab_set()
        
        self.create_widgets()
        self.load_attendance()
    
    def create_widgets(self):
        """Create attendance widgets"""
        
        # Title
        title_frame = ctk.CTkFrame(self.window, height=60, corner_radius=0)
        title_frame.pack(fill="x")
        title_frame.pack_propagate(False)
        
        title_label = ctk.CTkLabel(
            title_frame,
            text="📅 Attendance Records",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title_label.pack(pady=15)
        
        # Table frame
        table_frame = ctk.CTkFrame(self.window)
        table_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        tree_frame = ctk.CTkFrame(table_frame)
        tree_frame.pack(fill="both", expand=True)
        
        self.tree = ttk.Treeview(
            tree_frame,
            columns=('Student', 'Course', 'Status', 'Date'),
            show='headings',
            selectmode='browse'
        )
        
        self.tree.heading('Student', text='Student Name')
        self.tree.heading('Course', text='Course')
        self.tree.heading('Status', text='Status')
        self.tree.heading('Date', text='Date Recorded')
        
        self.tree.column('Student', width=250)
        self.tree.column('Course', width=300)
        self.tree.column('Status', width=150)
        self.tree.column('Date', width=150)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Buttons (show insert button for Instructors/Admins)
        button_frame = ctk.CTkFrame(self.window, fg_color="transparent")
        button_frame.pack(pady=10)
        
        if SessionManager.has_role('Admin', 'Instructor', 'TA'):
            insert_button = ctk.CTkButton(
                button_frame,
                text="Record Attendance",
                width=150,
                height=35,
                command=self.show_insert_attendance
            )
            insert_button.pack(side="left", padx=5)
        
        refresh_button = ctk.CTkButton(
            button_frame,
            text="Refresh",
            width=120,
            height=35,
            command=self.load_attendance
        )
        refresh_button.pack(side="left", padx=5)
        
        close_button = ctk.CTkButton(
            button_frame,
            text="Close",
            width=120,
            height=35,
            command=self.window.destroy
        )
        close_button.pack(side="left", padx=5)
    
    def load_attendance(self):
        """Load attendance using usp_GetAttendance"""
        try:
            parameters = [
                ('@RequestingUserID', SessionManager.get_user_id()),
                ('@RequestingUserRole', SessionManager.get_role()),
                ('@RequestingUserClearance', SessionManager.get_clearance_level()),
                ('@StudentIDFilter', None)
            ]
            
            results = DatabaseHelper.execute_sp('usp_GetAttendance', parameters)
            
            # Clear existing data
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            # Populate table
            if results:
                for row in results:
                    self.tree.insert('', 'end', values=(
                        row.get('StudentName', SessionManager.get_username()),
                        row.get('CourseName', 'N/A'),
                        row.get('Status', 'N/A'),
                        str(row.get('DateRecorded', ''))[:10] if row.get('DateRecorded') else 'N/A'
                    ))
            else:
                messagebox.showinfo("No Data", "No attendance records found")
        
        except Exception as e:
            messagebox.showerror("Error", f"Error loading attendance:\n{str(e)}")
    
    def show_insert_attendance(self):
        """Show dialog to insert attendance"""
        InsertAttendanceDialog(self.window, self.load_attendance)


class InsertAttendanceDialog:
    """Dialog to insert new attendance record"""
    
    def __init__(self, parent, callback):
        self.parent = parent
        self.callback = callback
        
        self.dialog = ctk.CTkToplevel(parent)
        self.dialog.title("Record Attendance")
        self.dialog.geometry("400x300")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.create_widgets()
    
    def create_widgets(self):
        """Create insert attendance widgets"""
        
        main_frame = ctk.CTkFrame(self.dialog)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Student ID
        ctk.CTkLabel(main_frame, text="Student ID:", font=ctk.CTkFont(size=12)).pack(pady=(10, 5))
        self.student_id_entry = ctk.CTkEntry(main_frame, width=300, height=35)
        self.student_id_entry.pack(pady=(0, 10))
        
        # Course ID
        ctk.CTkLabel(main_frame, text="Course ID:", font=ctk.CTkFont(size=12)).pack(pady=(0, 5))
        self.course_id_entry = ctk.CTkEntry(main_frame, width=300, height=35)
        self.course_id_entry.pack(pady=(0, 10))
        
        # Status
        ctk.CTkLabel(main_frame, text="Status:", font=ctk.CTkFont(size=12)).pack(pady=(0, 5))
        self.status_combo = ctk.CTkComboBox(
            main_frame,
            width=300,
            height=35,
            values=["Present", "Absent"],
            state="readonly"
        )
        self.status_combo.pack(pady=(0, 20))
        self.status_combo.set("Present")
        
        # Buttons
        button_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        button_frame.pack()
        
        submit_button = ctk.CTkButton(
            button_frame,
            text="Submit",
            width=120,
            height=35,
            command=self.submit_attendance
        )
        submit_button.pack(side="left", padx=5)
        
        cancel_button = ctk.CTkButton(
            button_frame,
            text="Cancel",
            width=120,
            height=35,
            fg_color="gray",
            command=self.dialog.destroy
        )
        cancel_button.pack(side="left", padx=5)
    
    def submit_attendance(self):
        """Submit attendance using usp_InsertAttendance"""
        try:
            student_id = int(self.student_id_entry.get())
            course_id = int(self.course_id_entry.get())
            status = 1 if self.status_combo.get() == "Present" else 0
            
            # Verify student exists
            student_params = [
                ('@StudentID', student_id)
            ]
            student_result = DatabaseHelper.execute_sp('usp_GetStudentByID', student_params)
            
            if not student_result:
                messagebox.showerror("Error", f"Student ID {student_id} does not exist")
                return
            
            # Verify course exists
            course_params = [
                ('@CourseID', course_id)
            ]
            course_result = DatabaseHelper.execute_sp('usp_GetCourseByID', course_params)
            
            if not course_result:
                messagebox.showerror("Error", f"Course ID {course_id} does not exist")
                return
            
            # Get instructor ID from database
            instructor_id = None
            if SessionManager.get_role() == 'Instructor':
                instructor_params = [
                    ('@UserID', SessionManager.get_user_id())
                ]
                instructor_result = DatabaseHelper.execute_sp('usp_GetInstructorID', instructor_params)
                if instructor_result:
                    instructor_id = instructor_result[0].get('InstructorID')
            elif SessionManager.get_role() == 'Admin':
                instructor_id = 1  # Default to first instructor
            elif SessionManager.get_role() == 'TA':
                instructor_id = 1  # Default to first instructor
            
            if not instructor_id:
                messagebox.showerror("Error", "Could not determine instructor ID")
                return
            
            parameters = [
                ('@StudentID', student_id),
                ('@CourseID', course_id),
                ('@Status', status),
                ('@InstructorID', instructor_id),
                ('@RequestingUserRole', SessionManager.get_role())
            ]
            
            results = DatabaseHelper.execute_sp('usp_InsertAttendance', parameters)
            
            if results:
                messagebox.showinfo("Success", results[0].get('Message', 'Attendance recorded successfully'))
                self.dialog.destroy()
                if self.callback:
                    self.callback()
        
        except ValueError:
            messagebox.showerror("Error", "Please enter valid Student ID and Course ID")
        except Exception as e:
            messagebox.showerror("Error", f"Error recording attendance:\n{str(e)}")
"""
================================================================================
FIXED: RoleRequestForm - Sequential Upgrades with Submit Button
Purpose: 
- Student can only upgrade to TA
- TA can only upgrade to Instructor
- Fixed missing Submit button issue
================================================================================
"""

import customtkinter as ctk
from tkinter import messagebox
from db_helper import DatabaseHelper
from session_manager import SessionManager


"""
================================================================================
FIXED: Admin Role Requests Management Interface
Purpose: Complete fix for Admin viewing and processing role requests
================================================================================
"""

import customtkinter as ctk
from tkinter import messagebox, ttk
from db_helper import DatabaseHelper
from session_manager import SessionManager


class RoleRequestForm:
    """Fixed Role Request Form - Admin View & Student Submission"""
    
    def __init__(self, parent, admin_view=False):
        self.parent = parent
        self.admin_view = admin_view
        self.window = ctk.CTkToplevel(parent)
        
        if admin_view:
            self.window.title("Manage Role Requests (Admin)")
            self.window.geometry("1200x700")
        else:
            self.window.title("Request Role Upgrade")
            self.window.geometry("600x600")
        
        self.window.transient(parent)
        self.window.grab_set()
        
        if admin_view:
            self.create_admin_widgets()
            self.load_pending_requests()
        else:
            self.create_student_widgets()
    
    def create_admin_widgets(self):
        """✅ FIXED: Admin interface to view and process role requests"""
        
        # Title
        title_frame = ctk.CTkFrame(self.window, height=60, corner_radius=0)
        title_frame.pack(fill="x")
        title_frame.pack_propagate(False)
        
        title_label = ctk.CTkLabel(
            title_frame,
            text="📋 Manage Role Requests (Admin)",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title_label.pack(pady=15)
        
        # Info
        info_frame = ctk.CTkFrame(self.window, fg_color="#1a1a2e")
        info_frame.pack(fill="x", padx=10, pady=5)
        
        info_label = ctk.CTkLabel(
            info_frame,
            text="ℹ️ View and approve/deny pending role upgrade requests",
            font=ctk.CTkFont(size=11),
            text_color="#3498db"
        )
        info_label.pack(pady=5)
        
        # Table frame
        table_frame = ctk.CTkFrame(self.window)
        table_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        tree_frame = ctk.CTkFrame(table_frame)
        tree_frame.pack(fill="both", expand=True)
        
        # ✅ Create treeview with all necessary columns
        self.tree = ttk.Treeview(
            tree_frame,
            columns=('RequestID', 'UserID', 'Username', 'CurrentRole', 'RequestedRole', 'Reason', 'Date'),
            show='headings',
            selectmode='browse'
        )
        
        self.tree.heading('RequestID', text='Request ID')
        self.tree.heading('UserID', text='User ID')
        self.tree.heading('Username', text='Username')
        self.tree.heading('CurrentRole', text='Current Role')
        self.tree.heading('RequestedRole', text='Requested Role')
        self.tree.heading('Reason', text='Reason')
        self.tree.heading('Date', text='Request Date')
        
        self.tree.column('RequestID', width=80)
        self.tree.column('UserID', width=70)
        self.tree.column('Username', width=120)
        self.tree.column('CurrentRole', width=100)
        self.tree.column('RequestedRole', width=120)
        self.tree.column('Reason', width=300)
        self.tree.column('Date', width=150)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Buttons frame
        button_frame = ctk.CTkFrame(self.window, fg_color="transparent")
        button_frame.pack(pady=15)
        
        approve_button = ctk.CTkButton(
            button_frame,
            text="✓ Approve Request",
            width=150,
            height=40,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#27ae60",
            hover_color="#229954",
            command=self.approve_request
        )
        approve_button.pack(side="left", padx=5)
        
        deny_button = ctk.CTkButton(
            button_frame,
            text="✗ Deny Request",
            width=150,
            height=40,
            font=ctk.CTkFont(size=12),
            fg_color="#e74c3c",
            hover_color="#c0392b",
            command=self.deny_request
        )
        deny_button.pack(side="left", padx=5)
        
        refresh_button = ctk.CTkButton(
            button_frame,
            text="🔄 Refresh",
            width=120,
            height=40,
            command=self.load_pending_requests
        )
        refresh_button.pack(side="left", padx=5)
        
        close_button = ctk.CTkButton(
            button_frame,
            text="Close",
            width=120,
            height=40,
            fg_color="gray",
            command=self.window.destroy
        )
        close_button.pack(side="left", padx=5)
    
    def load_pending_requests(self):
        """✅ FIXED: Load all pending role requests"""
        try:
            # Call the stored procedure
            parameters = [
                ('@RequestingUserRole', SessionManager.get_role())
            ]
            
            results = DatabaseHelper.execute_sp('usp_GetPendingRoleRequests', parameters)
            
            # Clear existing data
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            # Populate table
            if results:
                for row in results:
                    self.tree.insert('', 'end', values=(
                        row.get('RequestID', ''),
                        row.get('UserID', ''),
                        row.get('Username', ''),
                        row.get('CurrentRole', ''),
                        row.get('RequestedRole', ''),
                        row.get('Reason', '')[:50] + '...' if len(row.get('Reason', '')) > 50 else row.get('Reason', ''),
                        str(row.get('RequestDate', ''))[:19] if row.get('RequestDate') else 'N/A'
                    ))
                
                messagebox.showinfo("Loaded", f"{len(results)} pending request(s) found")
            else:
                messagebox.showinfo("No Requests", "No pending role requests found")
        
        except Exception as e:
            messagebox.showerror("Error", f"Error loading requests:\n{str(e)}")
    
    def approve_request(self):
        """✅ FIXED: Approve selected role request"""
        selected = self.tree.selection()
        
        if not selected:
            messagebox.showwarning("Warning", "Please select a request to approve")
            return
        
        values = self.tree.item(selected[0])['values']
        request_id = values[0]
        username = values[2]
        requested_role = values[4]
        
        # Confirm action
        response = messagebox.askyesno(
            "Confirm Approval",
            f"Approve role upgrade for {username}?\n\n"
            f"New Role: {requested_role}\n\n"
            "This action cannot be undone."
        )
        
        if not response:
            return
        
        try:
            parameters = [
                ('@RequestID', request_id),
                ('@Action', 'Approve'),
                ('@AdminUserID', SessionManager.get_user_id()),
                ('@RequestingUserRole', SessionManager.get_role())
            ]
            
            results = DatabaseHelper.execute_sp('usp_ProcessRoleRequest', parameters)
            
            if results:
                messagebox.showinfo(
                    "Success",
                    f"{results[0].get('Message', 'Request approved successfully')}\n\n"
                    f"User: {username}\n"
                    f"New Role: {requested_role}"
                )
                self.load_pending_requests()
        
        except Exception as e:
            messagebox.showerror("Error", f"Error approving request:\n{str(e)}")
    
    def deny_request(self):
        """✅ FIXED: Deny selected role request"""
        selected = self.tree.selection()
        
        if not selected:
            messagebox.showwarning("Warning", "Please select a request to deny")
            return
        
        values = self.tree.item(selected[0])['values']
        request_id = values[0]
        username = values[2]
        
        # Confirm action
        response = messagebox.askyesno(
            "Confirm Denial",
            f"Deny role upgrade request for {username}?\n\n"
            "This action cannot be undone."
        )
        
        if not response:
            return
        
        try:
            parameters = [
                ('@RequestID', request_id),
                ('@Action', 'Deny'),
                ('@AdminUserID', SessionManager.get_user_id()),
                ('@RequestingUserRole', SessionManager.get_role())
            ]
            
            results = DatabaseHelper.execute_sp('usp_ProcessRoleRequest', parameters)
            
            if results:
                messagebox.showinfo("Success", f"{results[0].get('Message', 'Request denied')}")
                self.load_pending_requests()
        
        except Exception as e:
            messagebox.showerror("Error", f"Error denying request:\n{str(e)}")
    
    def create_student_widgets(self):
        """Student/TA interface for submitting role upgrade requests"""
        
        # Title
        title_frame = ctk.CTkFrame(self.window, height=60, corner_radius=0)
        title_frame.pack(fill="x")
        title_frame.pack_propagate(False)
        
        title_label = ctk.CTkLabel(
            title_frame,
            text="⬆️ Request Role Upgrade",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title_label.pack(pady=15)
        
        # Info
        info_frame = ctk.CTkFrame(self.window, fg_color="#1a1a2e")
        info_frame.pack(fill="x", padx=10, pady=5)
        
        info_label = ctk.CTkLabel(
            info_frame,
            text="⚠️ Submit a request to upgrade your role. Requires Admin approval.",
            font=ctk.CTkFont(size=11),
            text_color="#f39c12"
        )
        info_label.pack(pady=5)
        
        # Scrollable main frame
        main_frame = ctk.CTkScrollableFrame(self.window)
        main_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Current role
        ctk.CTkLabel(
            main_frame, 
            text="Current Role:", 
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(pady=(20, 5))
        
        current_role_label = ctk.CTkLabel(
            main_frame,
            text=SessionManager.get_role(),
            font=ctk.CTkFont(size=14),
            text_color="#3498db"
        )
        current_role_label.pack(pady=(0, 20))
        
        # Determine allowed upgrade
        current_role = SessionManager.get_role()
        
        if current_role == 'Student':
            self.allowed_role = 'TA'
            upgrade_text = "Teaching Assistant (TA)"
            upgrade_icon = "👨‍💼"
        elif current_role == 'TA':
            self.allowed_role = 'Instructor'
            upgrade_text = "Instructor"
            upgrade_icon = "👨‍🏫"
        else:
            messagebox.showerror("Error", "Role upgrade not available")
            self.window.destroy()
            return
        
        # Requested role
        ctk.CTkLabel(
            main_frame, 
            text="Requesting Upgrade To:", 
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(pady=(0, 5))
        
        requested_role_label = ctk.CTkLabel(
            main_frame,
            text=f"{upgrade_icon} {upgrade_text}",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="#27ae60"
        )
        requested_role_label.pack(pady=(0, 20))
        
        # Reason
        ctk.CTkLabel(
            main_frame, 
            text="Reason (Required):", 
            font=ctk.CTkFont(size=12)
        ).pack(pady=(0, 5), anchor="w")
        
        self.reason_text = ctk.CTkTextbox(main_frame, width=500, height=100)
        self.reason_text.pack(pady=(0, 15))
        
        # Comments
        ctk.CTkLabel(
            main_frame, 
            text="Additional Comments:", 
            font=ctk.CTkFont(size=12)
        ).pack(pady=(0, 5), anchor="w")
        
        self.comments_text = ctk.CTkTextbox(main_frame, width=500, height=100)
        self.comments_text.pack(pady=(0, 30))
        
        # Buttons in fixed bottom frame
        button_container = ctk.CTkFrame(self.window, fg_color="transparent")
        button_container.pack(side="bottom", pady=15)
        
        submit_button = ctk.CTkButton(
            button_container,
            text="✓ Submit Request",
            width=200,
            height=40,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#27ae60",
            hover_color="#229954",
            command=self.submit_request
        )
        submit_button.pack(side="left", padx=10)
        
        cancel_button = ctk.CTkButton(
            button_container,
            text="✗ Cancel",
            width=200,
            height=40,
            font=ctk.CTkFont(size=14),
            fg_color="#e74c3c",
            hover_color="#c0392b",
            command=self.window.destroy
        )
        cancel_button.pack(side="left", padx=10)
    
    def submit_request(self):
        """Submit role upgrade request"""
        reason = self.reason_text.get("1.0", "end-1c").strip()
        comments = self.comments_text.get("1.0", "end-1c").strip()
        
        if not reason:
            messagebox.showwarning("Error", "Please provide a reason for the request")
            return
        
        try:
            parameters = [
                ('@UserID', SessionManager.get_user_id()),
                ('@RequestedRole', self.allowed_role),
                ('@Reason', reason),
                ('@Comments', comments)
            ]
            
            results = DatabaseHelper.execute_sp('usp_SubmitRoleRequest', parameters)
            
            if results:
                messagebox.showinfo(
                    "Success",
                    f"{results[0].get('Message', 'Request submitted successfully')}\n\n"
                    f"Requested Role: {self.allowed_role}\n"
                    "Your request has been sent to the administrator."
                )
                self.window.destroy()
        
        except Exception as e:
            messagebox.showerror("Error", f"Error submitting request:\n{str(e)}")


# ================================================================================
# USAGE INSTRUCTIONS:
# ================================================================================
# Replace the entire RoleRequestForm class in ui_forms.py with this code
# ================================================================================


"""
================================================================================
Enhanced ProfileForm with Complete Security Implementation
Purpose: Implements RBAC restrictions on profile editing
- Students and Guests: Read-only mode (disabled fields + hidden save button)
- Admin/Instructor/TA: Can edit profiles
- Auto-close window after successful save
================================================================================
"""

import customtkinter as ctk
from tkinter import messagebox
from db_helper import DatabaseHelper
from session_manager import SessionManager


class ProfileForm:
    """Enhanced Profile Form with RBAC security"""
    
    def __init__(self, parent):
        self.parent = parent
        self.window = ctk.CTkToplevel(parent)
        self.window.title("My Profile")
        self.window.geometry("550x500")
        self.window.transient(parent)
        self.window.grab_set()
        
        # Store widgets for later access
        self.name_entry = None
        self.email_entry = None
        self.dept_entry = None
        self.dept_label = None
        self.save_button = None
        
        self.create_widgets()
        self.load_profile()
    
    def create_widgets(self):
        """Create profile widgets"""
        
        # Title
        title_frame = ctk.CTkFrame(self.window, height=60, corner_radius=0)
        title_frame.pack(fill="x")
        title_frame.pack_propagate(False)
        
        title_label = ctk.CTkLabel(
            title_frame,
            text="👤 My Profile",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title_label.pack(pady=15)
        
        # Form
        main_frame = ctk.CTkFrame(self.window)
        main_frame.pack(fill="both", expand=True, padx=40, pady=30)
        
        # Full Name
        ctk.CTkLabel(main_frame, text="Full Name:", font=ctk.CTkFont(size=12)).pack(pady=(15, 5))
        self.name_entry = ctk.CTkEntry(main_frame, width=400, height=35)
        self.name_entry.pack(pady=(0, 15))
        
        # Email
        ctk.CTkLabel(main_frame, text="Email:", font=ctk.CTkFont(size=12)).pack(pady=(0, 5))
        self.email_entry = ctk.CTkEntry(main_frame, width=400, height=35)
        self.email_entry.pack(pady=(0, 15))
        
        # Department (for students only)
        self.dept_label = ctk.CTkLabel(main_frame, text="Department:", font=ctk.CTkFont(size=12))
        self.dept_entry = ctk.CTkEntry(main_frame, width=400, height=35)
        
        # Role (read-only)
        ctk.CTkLabel(main_frame, text="Role:", font=ctk.CTkFont(size=12)).pack(pady=(0, 5))
        role_label = ctk.CTkLabel(
            main_frame,
            text=SessionManager.get_role(),
            font=ctk.CTkFont(size=12, weight="bold")
        )
        role_label.pack(pady=(0, 15))
        
        # Clearance Level (read-only)
        ctk.CTkLabel(main_frame, text="Clearance Level:", font=ctk.CTkFont(size=12)).pack(pady=(0, 5))
        clearance_label = ctk.CTkLabel(
            main_frame,
            text=f"Level {SessionManager.get_clearance_level()}",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#e74c3c"
        )
        clearance_label.pack(pady=(0, 25))
        
        # Buttons frame
        button_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        button_frame.pack()
        
        # Save button (will be hidden for Students/Guests)
        self.save_button = ctk.CTkButton(
            button_frame,
            text="Save Changes",
            width=150,
            height=35,
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self.save_profile
        )
        self.save_button.pack(side="left", padx=5)
        
        close_button = ctk.CTkButton(
            button_frame,
            text="Close",
            width=150,
            height=35,
            fg_color="gray",
            command=self.window.destroy
        )
        close_button.pack(side="left", padx=5)
    
    def load_profile(self):
        """Load profile data and apply security restrictions"""
        try:
            parameters = [
                ('@UserID', SessionManager.get_user_id()),
                ('@RequestingUserID', SessionManager.get_user_id()),
                ('@RequestingUserRole', SessionManager.get_role()),
                ('@RequestingUserClearance', SessionManager.get_clearance_level())
            ]
            
            results = DatabaseHelper.execute_sp('usp_GetUserProfile', parameters)
            
            if results and len(results) > 0:
                profile = results[0]
                
                # Clear existing data before inserting (CRITICAL FIX)
                self.name_entry.delete(0, 'end')
                self.email_entry.delete(0, 'end')
                
                # Insert data from database
                self.name_entry.insert(0, str(profile.get('FullName', '')))
                self.email_entry.insert(0, str(profile.get('Email', '')))
                
                # Show department field only for students
                role = SessionManager.get_role()
                if role == 'Student':
                    self.dept_label.pack(pady=(0, 5))
                    self.dept_entry.pack(pady=(0, 15))
                    self.dept_entry.delete(0, 'end')
                    self.dept_entry.insert(0, str(profile.get('Department', '')))
                
                # ✅ SECURITY: Apply RBAC restrictions
                self.apply_rbac_restrictions()
                
        except Exception as e:
            messagebox.showerror("Error", f"Error loading profile:\n{str(e)}")
            print(f"DEBUG: Load Profile Error: {e}")
    
    def apply_rbac_restrictions(self):
        """
        Apply RBAC restrictions based on user role
        Students and Guests: Read-only mode (disabled fields, hidden save button)
        Admin/Instructor/TA: Can edit
        """
        role = SessionManager.get_role()
        
        # Students and Guests cannot edit their profiles
        if role in ['Student', 'Guest']:
            # Disable all input fields
            self.name_entry.configure(state='disabled')
            self.email_entry.configure(state='disabled')
            if self.dept_entry.winfo_ismapped():
                self.dept_entry.configure(state='disabled')
            
            # Hide save button
            self.save_button.pack_forget()
            
            # Show read-only message
            readonly_label = ctk.CTkLabel(
                self.window,
                text="⚠️ Profile is read-only. Contact admin to update.",
                font=ctk.CTkFont(size=11),
                text_color="#e74c3c"
            )
            readonly_label.pack(pady=5)
    
    def save_profile(self):
        """
        Save profile changes
        - Only allowed for Admin, Instructor, TA
        - Auto-closes window after successful save
        """
        role = SessionManager.get_role()
        
        # Double-check RBAC (should never reach here for Student/Guest due to hidden button)
        if role in ['Student', 'Guest']:
            messagebox.showerror("Error", "You do not have permission to edit profiles")
            return
        
        try:
            full_name = self.name_entry.get().strip()
            email = self.email_entry.get().strip()
            
            if not full_name or not email:
                messagebox.showwarning("Warning", "Full Name and Email are required!")
                return
            
            # Get department value (empty string if not a student)
            department = ""
            if role == 'Student' and self.dept_entry.winfo_ismapped():
                department = self.dept_entry.get().strip()
            
            # Call stored procedure
            parameters = [
                ('@UserID', SessionManager.get_user_id()),
                ('@FullName', full_name),
                ('@Email', email),
                ('@Department', department),
                ('@RequestingUserID', SessionManager.get_user_id()),
                ('@RequestingUserRole', role)
            ]
            
            results = DatabaseHelper.execute_sp('usp_UpdateUserProfile', parameters)
            
            if results:
                messagebox.showinfo("Success", "Profile updated successfully!")
                
                # ✅ CRITICAL: Auto-close window after successful save
                self.window.destroy()
                
                # Refresh parent dashboard if method exists
                if hasattr(self.parent, 'load_role_based_content'):
                    self.parent.load_role_based_content()
        
        except Exception as e:
            messagebox.showerror("Error", f"Could not save profile:\n{str(e)}")


# ================================================================================
# Additional Security Note:
# ================================================================================
# This implementation ensures:
# 1. Students CANNOT edit their own profiles (read-only mode)
# 2. Guests CANNOT edit profiles (read-only mode)
# 3. TA can view their own profile (and it shows correctly)
# 4. Instructors and Admins can edit profiles
# 5. Window auto-closes after successful save
# 6. Data is properly cleared before loading to avoid duplication
# ================================================================================
class ManageUsersForm:
    """Form for admins to manage users - calls usp_GetAllUsers, usp_UpdateUserRole"""
    
    def __init__(self, parent):
        self.parent = parent
        self.window = ctk.CTkToplevel(parent)
        self.window.title("Manage Users (Admin)")
        self.window.geometry("1000x650")
        self.window.transient(parent)
        self.window.grab_set()
        
        self.create_widgets()
        self.load_users()
    
    def create_widgets(self):
        """Create manage users widgets"""
        
        # Title
        title_frame = ctk.CTkFrame(self.window, height=60, corner_radius=0)
        title_frame.pack(fill="x")
        title_frame.pack_propagate(False)
        
        title_label = ctk.CTkLabel(
            title_frame,
            text="👥 Manage Users (Admin Only)",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title_label.pack(pady=15)
        
        # Table
        table_frame = ctk.CTkFrame(self.window)
        table_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        tree_frame = ctk.CTkFrame(table_frame)
        tree_frame.pack(fill="both", expand=True)
        
        self.tree = ttk.Treeview(
            tree_frame,
            columns=('ID', 'Username', 'Role', 'Clearance', 'Active', 'Created'),
            show='headings',
            selectmode='browse'
        )
        
        self.tree.heading('ID', text='User ID')
        self.tree.heading('Username', text='Username')
        self.tree.heading('Role', text='Role')
        self.tree.heading('Clearance', text='Clearance Level')
        self.tree.heading('Active', text='Active')
        self.tree.heading('Created', text='Created Date')
        
        self.tree.column('ID', width=80)
        self.tree.column('Username', width=150)
        self.tree.column('Role', width=120)
        self.tree.column('Clearance', width=120)
        self.tree.column('Active', width=80)
        self.tree.column('Created', width=150)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Buttons
        button_frame = ctk.CTkFrame(self.window, fg_color="transparent")
        button_frame.pack(pady=10)
        
        update_button = ctk.CTkButton(
            button_frame,
            text="Update Role",
            width=120,
            height=35,
            command=self.show_update_role
        )
        update_button.pack(side="left", padx=5)
        
        refresh_button = ctk.CTkButton(
            button_frame,
            text="Refresh",
            width=120,
            height=35,
            command=self.load_users
        )
        refresh_button.pack(side="left", padx=5)
        
        close_button = ctk.CTkButton(
            button_frame,
            text="Close",
            width=120,
            height=35,
            fg_color="gray",
            command=self.window.destroy
        )
        close_button.pack(side="left", padx=5)
    
    def load_users(self):
        """Load users using usp_GetAllUsers"""
        try:
            parameters = [
                ('@RequestingUserRole', SessionManager.get_role())
            ]
            
            results = DatabaseHelper.execute_sp('usp_GetAllUsers', parameters)
            
            # Clear existing data
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            # Populate table
            if results:
                for row in results:
                    self.tree.insert('', 'end', values=(
                        row.get('UserID', ''),
                        row.get('Username', ''),
                        row.get('Role', ''),
                        row.get('ClearanceLevel', ''),
                        'Yes' if row.get('IsActive', False) else 'No',
                        str(row.get('CreatedDate', ''))[:10] if row.get('CreatedDate') else 'N/A'
                    ))
        
        except Exception as e:
            messagebox.showerror("Error", f"Error loading users:\n{str(e)}")
    
    def show_update_role(self):
        """Show dialog to update user role"""
        selected = self.tree.selection()
        
        if not selected:
            messagebox.showwarning("Warning", "Please select a user to update")
            return
        
        values = self.tree.item(selected[0])['values']
        user_id = values[0]
        current_role = values[2]
        current_clearance = values[3]
        
        UpdateRoleDialog(self.window, user_id, current_role, current_clearance, self.load_users)


class PublicCoursesForm:
    """Form to view public course information - calls usp_GetPublicCourseInfo"""
    
    def __init__(self, parent):
        self.parent = parent
        self.window = ctk.CTkToplevel(parent)
        self.window.title("Public Course Information")
        self.window.geometry("800x550")
        self.window.transient(parent)
        self.window.grab_set()
        
        self.create_widgets()
        self.load_courses()
    
    def create_widgets(self):
        """Create public courses widgets"""
        
        # Title
        title_frame = ctk.CTkFrame(self.window, height=60, corner_radius=0)
        title_frame.pack(fill="x")
        title_frame.pack_propagate(False)
        
        title_label = ctk.CTkLabel(
            title_frame,
            text="📚 Public Course Information",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title_label.pack(pady=15)
        
        # Table
        table_frame = ctk.CTkFrame(self.window)
        table_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        tree_frame = ctk.CTkFrame(table_frame)
        tree_frame.pack(fill="both", expand=True)
        
        self.tree = ttk.Treeview(
            tree_frame,
            columns=('ID', 'Course', 'Info'),
            show='headings',
            selectmode='browse'
        )
        
        self.tree.heading('ID', text='Course ID')
        self.tree.heading('Course', text='Course Name')
        self.tree.heading('Info', text='Public Information')
        
        self.tree.column('ID', width=100)
        self.tree.column('Course', width=250)
        self.tree.column('Info', width=400)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Buttons
        button_frame = ctk.CTkFrame(self.window, fg_color="transparent")
        button_frame.pack(pady=10)
        
        refresh_button = ctk.CTkButton(
            button_frame,
            text="Refresh",
            width=120,
            height=35,
            command=self.load_courses
        )
        refresh_button.pack(side="left", padx=5)
        
        close_button = ctk.CTkButton(
            button_frame,
            text="Close",
            width=120,
            height=35,
            fg_color="gray",
            command=self.window.destroy
        )
        close_button.pack(side="left", padx=5)
    
    def load_courses(self):
        """Load public courses using usp_GetPublicCourseInfo"""
        try:
            # No parameters required for this SP
            results = DatabaseHelper.execute_sp('usp_GetPublicCourseInfo')
            
            # Clear existing data
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            # Populate table
            if results:
                for row in results:
                    self.tree.insert('', 'end', values=(
                        row.get('CourseID', ''),
                        row.get('CourseName', 'N/A'),
                        row.get('PublicInfo', 'No information available')
                    ))
            else:
                messagebox.showinfo("No Data", "No public courses found")
        
        except Exception as e:
            messagebox.showerror("Error", f"Error loading courses:\n{str(e)}")


class UpdateRoleDialog:
    """Dialog to update user role"""
    
    def __init__(self, parent, user_id, current_role, current_clearance, callback):
        self.parent = parent
        self.user_id = user_id
        self.callback = callback
        
        self.dialog = ctk.CTkToplevel(parent)
        self.dialog.title("Update User Role")
        self.dialog.geometry("400x300")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.create_widgets(current_role, current_clearance)
    
    def create_widgets(self, current_role, current_clearance):
        """Create update role widgets"""
        
        main_frame = ctk.CTkFrame(self.dialog)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        ctk.CTkLabel(main_frame, text=f"User ID: {self.user_id}", font=ctk.CTkFont(size=12, weight="bold")).pack(pady=(10, 20))
        
        # New Role
        ctk.CTkLabel(main_frame, text="New Role:", font=ctk.CTkFont(size=12)).pack(pady=(0, 5))
        self.role_combo = ctk.CTkComboBox(
            main_frame,
            width=300,
            height=35,
            values=["Student", "Guest", "TA", "Instructor", "Admin"],
            state="readonly"
        )
        self.role_combo.pack(pady=(0, 15))
        self.role_combo.set(current_role)
        
        # New Clearance Level
        ctk.CTkLabel(main_frame, text="New Clearance Level:", font=ctk.CTkFont(size=12)).pack(pady=(0, 5))
        self.clearance_combo = ctk.CTkComboBox(
            main_frame,
            width=300,
            height=35,
            values=["1", "2", "3", "4", "5"],
            state="readonly"
        )
        self.clearance_combo.pack(pady=(0, 20))
        self.clearance_combo.set(str(current_clearance))
        
        # Buttons
        button_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        button_frame.pack()
        
        update_button = ctk.CTkButton(
            button_frame,
            text="Update",
            width=120,
            height=35,
            command=self.update_role
        )
        update_button.pack(side="left", padx=5)
        
        cancel_button = ctk.CTkButton(
            button_frame,
            text="Cancel",
            width=120,
            height=35,
            fg_color="gray",
            command=self.dialog.destroy
        )
        cancel_button.pack(side="left", padx=5)
    
    def update_role(self):
        """Update role using usp_UpdateUserRole"""
        try:
            new_role = self.role_combo.get()
            new_clearance = int(self.clearance_combo.get())
            
            parameters = [
                ('@UserID', self.user_id),
                ('@NewRole', new_role),
                ('@NewClearanceLevel', new_clearance),
                ('@RequestingUserRole', SessionManager.get_role())
            ]
            
            results = DatabaseHelper.execute_sp('usp_UpdateUserRole', parameters)
            
            if results:
                messagebox.showinfo("Success", results[0].get('Message', 'Role updated successfully'))
                self.dialog.destroy()
                if self.callback:
                    self.callback()
        
        except Exception as e:
            messagebox.showerror("Error", f"Error updating role:\n{str(e)}")

"""
================================================================================
FIX 7: View All Profiles Form for Admin
جديد - للـ Admin لعرض وتعديل جميع البروفايلات
================================================================================
"""

import customtkinter as ctk
from tkinter import messagebox, ttk
from db_helper import DatabaseHelper
from session_manager import SessionManager


class ViewAllProfilesForm:
    """Form for Admin to view and edit all profiles"""
    
    def __init__(self, parent):
        self.parent = parent
        self.window = ctk.CTkToplevel(parent)
        self.window.title("View All Profiles (Admin)")
        self.window.geometry("1100x650")
        self.window.transient(parent)
        self.window.grab_set()
        
        self.create_widgets()
        self.load_profiles()
    
    def create_widgets(self):
        """Create widgets"""
        
        # Title
        title_frame = ctk.CTkFrame(self.window, height=60, corner_radius=0)
        title_frame.pack(fill="x")
        title_frame.pack_propagate(False)
        
        title_label = ctk.CTkLabel(
            title_frame,
            text="👤 All User Profiles",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title_label.pack(pady=15)
        
        # Table
        table_frame = ctk.CTkFrame(self.window)
        table_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        tree_frame = ctk.CTkFrame(table_frame)
        tree_frame.pack(fill="both", expand=True)
        
        self.tree = ttk.Treeview(
            tree_frame,
            columns=('UserID', 'Username', 'FullName', 'Email', 'Department', 'Role', 'Clearance'),
            show='headings',
            selectmode='browse'
        )
        
        self.tree.heading('UserID', text='User ID')
        self.tree.heading('Username', text='Username')
        self.tree.heading('FullName', text='Full Name')
        self.tree.heading('Email', text='Email')
        self.tree.heading('Department', text='Department')
        self.tree.heading('Role', text='Role')
        self.tree.heading('Clearance', text='Clearance')
        
        self.tree.column('UserID', width=80)
        self.tree.column('Username', width=120)
        self.tree.column('FullName', width=180)
        self.tree.column('Email', width=200)
        self.tree.column('Department', width=150)
        self.tree.column('Role', width=100)
        self.tree.column('Clearance', width=80)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Buttons
        button_frame = ctk.CTkFrame(self.window, fg_color="transparent")
        button_frame.pack(pady=10)
        
        edit_button = ctk.CTkButton(
            button_frame,
            text="Edit Profile",
            width=120,
            height=35,
            command=self.edit_profile
        )
        edit_button.pack(side="left", padx=5)
        
        refresh_button = ctk.CTkButton(
            button_frame,
            text="Refresh",
            width=120,
            height=35,
            command=self.load_profiles
        )
        refresh_button.pack(side="left", padx=5)
        
        close_button = ctk.CTkButton(
            button_frame,
            text="Close",
            width=120,
            height=35,
            fg_color="gray",
            command=self.window.destroy
        )
        close_button.pack(side="left", padx=5)
    
    def load_profiles(self):
        """Load all profiles"""
        try:
            # Get all users first
            parameters = [('@RequestingUserRole', SessionManager.get_role())]
            users = DatabaseHelper.execute_sp('usp_GetAllUsers', parameters)
            
            # Clear existing data
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            # For each user, get their profile
            if users:
                for user in users:
                    user_id = user.get('UserID')
                    username = user.get('Username')
                    role = user.get('Role')
                    clearance = user.get('ClearanceLevel')
                    
                    # Try to get profile details
                    try:
                        profile_params = [
                            ('@UserID', user_id),
                            ('@RequestingUserID', SessionManager.get_user_id()),
                            ('@RequestingUserRole', SessionManager.get_role()),
                            ('@RequestingUserClearance', SessionManager.get_clearance_level())
                        ]
                        profile = DatabaseHelper.execute_sp('usp_GetUserProfile', profile_params)
                        
                        if profile and len(profile) > 0:
                            p = profile[0]
                            self.tree.insert('', 'end', values=(
                                user_id,
                                username,
                                p.get('FullName', 'N/A'),
                                p.get('Email', 'N/A'),
                                p.get('Department', 'N/A'),
                                role,
                                clearance
                            ))
                        else:
                            # No profile found
                            self.tree.insert('', 'end', values=(
                                user_id,
                                username,
                                'No profile',
                                'N/A',
                                'N/A',
                                role,
                                clearance
                            ))
                    except:
                        # Error getting profile
                        self.tree.insert('', 'end', values=(
                            user_id,
                            username,
                            'Error',
                            'N/A',
                            'N/A',
                            role,
                            clearance
                        ))
        
        except Exception as e:
            messagebox.showerror("Error", f"Error loading profiles:\n{str(e)}")
    
    def edit_profile(self):
        """Edit selected profile"""
        selected = self.tree.selection()
        
        if not selected:
            messagebox.showwarning("Warning", "Please select a user to edit")
            return
        
        values = self.tree.item(selected[0])['values']
        user_id = values[0]
        
        # Open edit dialog
        EditProfileDialog(self.window, user_id, self.load_profiles)


class EditProfileDialog:
    """Dialog to edit user profile"""
    
    def __init__(self, parent, user_id, callback):
        self.parent = parent
        self.user_id = user_id
        self.callback = callback
        
        self.dialog = ctk.CTkToplevel(parent)
        self.dialog.title(f"Edit Profile - User ID: {user_id}")
        self.dialog.geometry("500x400")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.create_widgets()
        self.load_profile()
    
    def create_widgets(self):
        """Create edit widgets"""
        
        main_frame = ctk.CTkFrame(self.dialog)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Full Name
        ctk.CTkLabel(main_frame, text="Full Name:", font=ctk.CTkFont(size=12)).pack(pady=(15, 5))
        self.name_entry = ctk.CTkEntry(main_frame, width=400, height=35)
        self.name_entry.pack(pady=(0, 15))
        
        # Email
        ctk.CTkLabel(main_frame, text="Email:", font=ctk.CTkFont(size=12)).pack(pady=(0, 5))
        self.email_entry = ctk.CTkEntry(main_frame, width=400, height=35)
        self.email_entry.pack(pady=(0, 15))
        
        # Department
        ctk.CTkLabel(main_frame, text="Department:", font=ctk.CTkFont(size=12)).pack(pady=(0, 5))
        self.dept_entry = ctk.CTkEntry(main_frame, width=400, height=35)
        self.dept_entry.pack(pady=(0, 25))
        
        # Buttons
        button_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        button_frame.pack()
        
        save_button = ctk.CTkButton(
            button_frame,
            text="Save Changes",
            width=150,
            height=35,
            command=self.save_profile
        )
        save_button.pack(side="left", padx=5)
        
        cancel_button = ctk.CTkButton(
            button_frame,
            text="Cancel",
            width=150,
            height=35,
            fg_color="gray",
            command=self.dialog.destroy
        )
        cancel_button.pack(side="left", padx=5)
    
    def load_profile(self):
        """Load profile data"""
        try:
            parameters = [
                ('@UserID', self.user_id),
                ('@RequestingUserID', SessionManager.get_user_id()),
                ('@RequestingUserRole', SessionManager.get_role()),
                ('@RequestingUserClearance', SessionManager.get_clearance_level())
            ]
            
            results = DatabaseHelper.execute_sp('usp_GetUserProfile', parameters)
            
            if results:
                profile = results[0]
                self.name_entry.insert(0, profile.get('FullName', ''))
                self.email_entry.insert(0, profile.get('Email', ''))
                self.dept_entry.insert(0, profile.get('Department', ''))
        
        except Exception as e:
            messagebox.showerror("Error", f"Error loading profile:\n{str(e)}")
    
    def save_profile(self):
        """Save profile changes"""
        try:
            parameters = [
                ('@UserID', self.user_id),
                ('@FullName', self.name_entry.get()),
                ('@Email', self.email_entry.get()),
                ('@Department', self.dept_entry.get()),
                ('@RequestingUserID', SessionManager.get_user_id()),
                ('@RequestingUserRole', SessionManager.get_role())
            ]
            
            results = DatabaseHelper.execute_sp('usp_UpdateUserProfile', parameters)
            
            if results:
                messagebox.showinfo("Success", results[0].get('Message', 'Profile updated successfully'))
                self.dialog.destroy()
                if self.callback:
                    self.callback()
        
        except Exception as e:
            messagebox.showerror("Error", f"Error saving profile:\n{str(e)}")






"""
================================================================================
ADDITION TO ui_forms.py
أضف هذا الكود في نهاية ملف ui_forms.py
================================================================================
"""

class ViewAllProfilesForm:
    """Form for Admin to view and edit all profiles"""
    
    def __init__(self, parent):
        self.parent = parent
        self.window = ctk.CTkToplevel(parent)
        self.window.title("View All Profiles (Admin)")
        self.window.geometry("1100x650")
        self.window.transient(parent)
        self.window.grab_set()
        
        self.create_widgets()
        self.load_profiles()
    
    def create_widgets(self):
        """Create widgets"""
        
        # Title
        title_frame = ctk.CTkFrame(self.window, height=60, corner_radius=0)
        title_frame.pack(fill="x")
        title_frame.pack_propagate(False)
        
        title_label = ctk.CTkLabel(
            title_frame,
            text="👤 All User Profiles",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title_label.pack(pady=15)
        
        # Table
        table_frame = ctk.CTkFrame(self.window)
        table_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        tree_frame = ctk.CTkFrame(table_frame)
        tree_frame.pack(fill="both", expand=True)
        
        self.tree = ttk.Treeview(
            tree_frame,
            columns=('UserID', 'Username', 'FullName', 'Email', 'Department', 'Role', 'Clearance'),
            show='headings',
            selectmode='browse'
        )
        
        self.tree.heading('UserID', text='User ID')
        self.tree.heading('Username', text='Username')
        self.tree.heading('FullName', text='Full Name')
        self.tree.heading('Email', text='Email')
        self.tree.heading('Department', text='Department')
        self.tree.heading('Role', text='Role')
        self.tree.heading('Clearance', text='Clearance')
        
        self.tree.column('UserID', width=80)
        self.tree.column('Username', width=120)
        self.tree.column('FullName', width=180)
        self.tree.column('Email', width=200)
        self.tree.column('Department', width=150)
        self.tree.column('Role', width=100)
        self.tree.column('Clearance', width=80)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Buttons
        button_frame = ctk.CTkFrame(self.window, fg_color="transparent")
        button_frame.pack(pady=10)
        
        edit_button = ctk.CTkButton(
            button_frame,
            text="Edit Profile",
            width=120,
            height=35,
            command=self.edit_profile
        )
        edit_button.pack(side="left", padx=5)
        
        refresh_button = ctk.CTkButton(
            button_frame,
            text="Refresh",
            width=120,
            height=35,
            command=self.load_profiles
        )
        refresh_button.pack(side="left", padx=5)
        
        close_button = ctk.CTkButton(
            button_frame,
            text="Close",
            width=120,
            height=35,
            fg_color="gray",
            command=self.window.destroy
        )
        close_button.pack(side="left", padx=5)
    
    def load_profiles(self):
        """Load all profiles"""
        try:
            # Get all users first
            parameters = [('@RequestingUserRole', SessionManager.get_role())]
            users = DatabaseHelper.execute_sp('usp_GetAllUsers', parameters)
            
            # Clear existing data
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            # For each user, get their profile
            if users:
                for user in users:
                    user_id = user.get('UserID')
                    username = user.get('Username')
                    role = user.get('Role')
                    clearance = user.get('ClearanceLevel')
                    
                    # Try to get profile details
                    try:
                        profile_params = [
                            ('@UserID', user_id),
                            ('@RequestingUserID', SessionManager.get_user_id()),
                            ('@RequestingUserRole', SessionManager.get_role()),
                            ('@RequestingUserClearance', SessionManager.get_clearance_level())
                        ]
                        profile = DatabaseHelper.execute_sp('usp_GetUserProfile', profile_params)
                        
                        if profile and len(profile) > 0:
                            p = profile[0]
                            self.tree.insert('', 'end', values=(
                                user_id,
                                username,
                                p.get('FullName', 'N/A'),
                                p.get('Email', 'N/A'),
                                p.get('Department', 'N/A'),
                                role,
                                clearance
                            ))
                        else:
                            # No profile found
                            self.tree.insert('', 'end', values=(
                                user_id,
                                username,
                                'No profile',
                                'N/A',
                                'N/A',
                                role,
                                clearance
                            ))
                    except:
                        # Error getting profile
                        self.tree.insert('', 'end', values=(
                            user_id,
                            username,
                            'Error',
                            'N/A',
                            'N/A',
                            role,
                            clearance
                        ))
        
        except Exception as e:
            messagebox.showerror("Error", f"Error loading profiles:\n{str(e)}")
    
    def edit_profile(self):
        """Edit selected profile"""
        selected = self.tree.selection()
        
        if not selected:
            messagebox.showwarning("Warning", "Please select a user to edit")
            return
        
        values = self.tree.item(selected[0])['values']
        user_id = values[0]
        
        # Open edit dialog
        EditProfileDialog(self.window, user_id, self.load_profiles)


class EditProfileDialog:
    """Dialog to edit user profile (Admin)"""
    
    def __init__(self, parent, user_id, callback):
        self.parent = parent
        self.user_id = user_id
        self.callback = callback
        
        self.dialog = ctk.CTkToplevel(parent)
        self.dialog.title(f"Edit Profile - User ID: {user_id}")
        self.dialog.geometry("500x400")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.create_widgets()
        self.load_profile()
    
    def create_widgets(self):
        """Create edit widgets"""
        
        main_frame = ctk.CTkFrame(self.dialog)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Full Name
        ctk.CTkLabel(main_frame, text="Full Name:", font=ctk.CTkFont(size=12)).pack(pady=(15, 5))
        self.name_entry = ctk.CTkEntry(main_frame, width=400, height=35)
        self.name_entry.pack(pady=(0, 15))
        
        # Email
        ctk.CTkLabel(main_frame, text="Email:", font=ctk.CTkFont(size=12)).pack(pady=(0, 5))
        self.email_entry = ctk.CTkEntry(main_frame, width=400, height=35)
        self.email_entry.pack(pady=(0, 15))
        
        # Department
        ctk.CTkLabel(main_frame, text="Department:", font=ctk.CTkFont(size=12)).pack(pady=(0, 5))
        self.dept_entry = ctk.CTkEntry(main_frame, width=400, height=35)
        self.dept_entry.pack(pady=(0, 25))
        
        # Buttons
        button_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        button_frame.pack()
        
        save_button = ctk.CTkButton(
            button_frame,
            text="Save Changes",
            width=150,
            height=35,
            command=self.save_profile
        )
        save_button.pack(side="left", padx=5)
        
        cancel_button = ctk.CTkButton(
            button_frame,
            text="Cancel",
            width=150,
            height=35,
            fg_color="gray",
            command=self.dialog.destroy
        )
        cancel_button.pack(side="left", padx=5)
    
    def load_profile(self):
        """Load profile data"""
        try:
            parameters = [
                ('@UserID', self.user_id),
                ('@RequestingUserID', SessionManager.get_user_id()),
                ('@RequestingUserRole', SessionManager.get_role()),
                ('@RequestingUserClearance', SessionManager.get_clearance_level())
            ]
            
            results = DatabaseHelper.execute_sp('usp_GetUserProfile', parameters)
            
            if results:
                profile = results[0]
                self.name_entry.insert(0, profile.get('FullName', ''))
                self.email_entry.insert(0, profile.get('Email', ''))
                self.dept_entry.insert(0, profile.get('Department', ''))
        
        except Exception as e:
            messagebox.showerror("Error", f"Error loading profile:\n{str(e)}")
    
    def save_profile(self):
        """Save profile changes"""
        try:
            parameters = [
                ('@UserID', self.user_id),
                ('@FullName', self.name_entry.get()),
                ('@Email', self.email_entry.get()),
                ('@Department', self.dept_entry.get()),
                ('@RequestingUserID', SessionManager.get_user_id()),
                ('@RequestingUserRole', SessionManager.get_role())
            ]
            
            results = DatabaseHelper.execute_sp('usp_UpdateUserProfile', parameters)
            
            if results:
                messagebox.showinfo("Success", results[0].get('Message', 'Profile updated successfully'))
                self.dialog.destroy()
                if self.callback:
                    self.callback()
        
        except Exception as e:
            messagebox.showerror("Error", f"Error saving profile:\n{str(e)}")