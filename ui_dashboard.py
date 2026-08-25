"""
================================================================================
ui_dashboard.py - COMPLETE FIXED VERSION
Purpose: Main dashboard with role-based interface using customtkinter
All fixes applied for correct permissions matrix
================================================================================
"""

import customtkinter as ctk
from tkinter import messagebox
from session_manager import SessionManager
from ui_forms import (
    GradesViewForm,
    AttendanceForm,
    RoleRequestForm,
    ProfileForm,
    ManageUsersForm,
    PublicCoursesForm,
    ViewAllProfilesForm  # ✅ NEW
)


class DashboardWindow:
    """Main dashboard window with role-based UI"""
    
    def __init__(self):
        # Configure customtkinter
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        self.root = ctk.CTk()
        self.root.title(f"Secure SRMS - {SessionManager.get_role()} Dashboard")
        self.root.geometry("1000x700")
        
        self.center_window()
        self.create_widgets()
        self.load_role_based_content()
    
    def center_window(self):
        """Center window on screen"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def create_widgets(self):
        """Create dashboard widgets"""
        
        # Header frame
        header_frame = ctk.CTkFrame(self.root, height=70, corner_radius=0)
        header_frame.pack(fill="x", padx=0, pady=0)
        header_frame.pack_propagate(False)
        
        welcome_text = (
            f"Welcome, {SessionManager.get_username()} | "
            f"Role: {SessionManager.get_role()} | "
            f"Clearance: Level {SessionManager.get_clearance_level()}"
        )
        
        welcome_label = ctk.CTkLabel(
            header_frame,
            text=welcome_text,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        welcome_label.pack(side="left", padx=20, pady=20)
        
        logout_button = ctk.CTkButton(
            header_frame,
            text="Logout",
            width=100,
            height=35,
            font=ctk.CTkFont(size=12),
            fg_color="#e74c3c",
            hover_color="#c0392b",
            command=self.logout
        )
        logout_button.pack(side="right", padx=20, pady=17)
        
        # Content frame
        self.content_frame = ctk.CTkFrame(self.root)
        self.content_frame.pack(fill="both", expand=True, padx=20, pady=20)
    
    def load_role_based_content(self):
        """Load content based on user role (RBAC)"""
        # Clear existing content
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        role = SessionManager.get_role()
        
        if role == 'Admin':
            self.load_admin_interface()
        elif role == 'Instructor':
            self.load_instructor_interface()
        elif role == 'TA':
            self.load_ta_interface()
        elif role == 'Student':
            self.load_student_interface()
        elif role == 'Guest':
            self.load_guest_interface()
        else:
            # Unknown role
            error_label = ctk.CTkLabel(
                self.content_frame,
                text=f"Unknown role: {role}",
                font=ctk.CTkFont(size=16)
            )
            error_label.pack(pady=50)
    
    def load_admin_interface(self):
        """Admin interface - FIXED - full access"""
        title = ctk.CTkLabel(
            self.content_frame,
            text="🔐 Administrator Dashboard",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title.pack(pady=(30, 40))
        
        # Button grid
        button_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        button_frame.pack(pady=20)
        
        # ✅ Row 0: User Management + Role Requests
        self.create_menu_button(
            button_frame, "👥 Manage Users", self.manage_users,
            row=0, col=0
        )
        self.create_menu_button(
            button_frame, "📋 Role Requests", self.view_role_requests,
            row=0, col=1
        )
        
        # ✅ Row 1: Grades + Attendance
        self.create_menu_button(
            button_frame, "📊 View All Grades", self.view_grades,
            row=1, col=0
        )
        self.create_menu_button(
            button_frame, "📅 View All Attendance", self.view_attendance,
            row=1, col=1
        )
        
        # ✅ Row 2: Profile Management + Public Courses
        self.create_menu_button(
            button_frame, "👤 View All Profiles", self.view_all_profiles,
            row=2, col=0
        )
        self.create_menu_button(
            button_frame, "📚 Public Course Info", self.view_public_courses,
            row=2, col=1
        )
    
"""
================================================================================
FIXED: Dashboard - Instructor interface without Role Upgrade option
Purpose: Remove role upgrade button from Instructor dashboard
================================================================================
"""

def load_instructor_interface(self):
    """
    Instructor interface - FIXED
    - Removed "Request Role Upgrade" button
    - Instructors are top-level users, no upgrades needed
    """
    title = ctk.CTkLabel(
        self.content_frame,
        text="👨‍🏫 Instructor Dashboard",
        font=ctk.CTkFont(size=24, weight="bold")
    )
    title.pack(pady=(30, 40))
    
    button_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
    button_frame.pack(pady=20)
    
    # Row 0: Profile + Record Grade
    self.create_menu_button(
        button_frame, "👤 My Profile", self.view_profile,
        row=0, col=0
    )
    self.create_menu_button(
        button_frame, "📝 Record Grade", self.record_grade,
        row=0, col=1
    )
    
    # Row 1: View Grades + Manage Attendance
    self.create_menu_button(
        button_frame, "📊 View Grades", self.view_grades,
        row=1, col=0
    )
    self.create_menu_button(
        button_frame, "📅 Manage Attendance", self.view_attendance,
        row=1, col=1
    )
    
    # Row 2: Public Courses (full width)
    # ✅ REMOVED: Request Role Upgrade button
    self.create_menu_button(
        button_frame, "📚 Public Course Info", self.view_public_courses,
        row=2, col=0, colspan=2
    )


"""
================================================================================
USAGE INSTRUCTIONS:
================================================================================

In your ui_dashboard.py file, replace the load_instructor_interface method
with the code above.

Complete fixed method for reference:
"""

import customtkinter as ctk
from tkinter import messagebox
from session_manager import SessionManager
from ui_forms import (
    GradesViewForm,
    AttendanceForm,
    RoleRequestForm,
    ProfileForm,
    ManageUsersForm,
    PublicCoursesForm,
    ViewAllProfilesForm
)


class DashboardWindow:
    """Main dashboard window with role-based UI"""
    
    def __init__(self):
        # Configure customtkinter
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        self.root = ctk.CTk()
        self.root.title(f"Secure SRMS - {SessionManager.get_role()} Dashboard")
        self.root.geometry("1000x700")
        
        self.center_window()
        self.create_widgets()
        self.load_role_based_content()
    
    def center_window(self):
        """Center window on screen"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def create_widgets(self):
        """Create dashboard widgets"""
        
        # Header frame
        header_frame = ctk.CTkFrame(self.root, height=70, corner_radius=0)
        header_frame.pack(fill="x", padx=0, pady=0)
        header_frame.pack_propagate(False)
        
        welcome_text = (
            f"Welcome, {SessionManager.get_username()} | "
            f"Role: {SessionManager.get_role()} | "
            f"Clearance: Level {SessionManager.get_clearance_level()}"
        )
        
        welcome_label = ctk.CTkLabel(
            header_frame,
            text=welcome_text,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        welcome_label.pack(side="left", padx=20, pady=20)
        
        logout_button = ctk.CTkButton(
            header_frame,
            text="Logout",
            width=100,
            height=35,
            font=ctk.CTkFont(size=12),
            fg_color="#e74c3c",
            hover_color="#c0392b",
            command=self.logout
        )
        logout_button.pack(side="right", padx=20, pady=17)
        
        # Content frame
        self.content_frame = ctk.CTkFrame(self.root)
        self.content_frame.pack(fill="both", expand=True, padx=20, pady=20)
    
    def load_role_based_content(self):
        """Load content based on user role (RBAC)"""
        # Clear existing content
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        role = SessionManager.get_role()
        
        if role == 'Admin':
            self.load_admin_interface()
        elif role == 'Instructor':
            self.load_instructor_interface()
        elif role == 'TA':
            self.load_ta_interface()
        elif role == 'Student':
            self.load_student_interface()
        elif role == 'Guest':
            self.load_guest_interface()
        else:
            error_label = ctk.CTkLabel(
                self.content_frame,
                text=f"Unknown role: {role}",
                font=ctk.CTkFont(size=16)
            )
            error_label.pack(pady=50)
    
    def load_admin_interface(self):
        """Admin interface - full access"""
        title = ctk.CTkLabel(
            self.content_frame,
            text="🔐 Administrator Dashboard",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title.pack(pady=(30, 40))
        
        button_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        button_frame.pack(pady=20)
        
        # Row 0: User Management + Role Requests
        self.create_menu_button(
            button_frame, "👥 Manage Users", self.manage_users,
            row=0, col=0
        )
        self.create_menu_button(
            button_frame, "📋 Role Requests", self.view_role_requests,
            row=0, col=1
        )
        
        # Row 1: Grades + Attendance
        self.create_menu_button(
            button_frame, "📊 View All Grades", self.view_grades,
            row=1, col=0
        )
        self.create_menu_button(
            button_frame, "📅 View All Attendance", self.view_attendance,
            row=1, col=1
        )
        
        # Row 2: Profile Management + Public Courses
        self.create_menu_button(
            button_frame, "👤 View All Profiles", self.view_all_profiles,
            row=2, col=0
        )
        self.create_menu_button(
            button_frame, "📚 Public Course Info", self.view_public_courses,
            row=2, col=1
        )
    
    def load_instructor_interface(self):
        """
        ✅ FIXED: Instructor interface - NO Role Upgrade option
        Instructors are top-level users, no upgrades needed
        """
        title = ctk.CTkLabel(
            self.content_frame,
            text="👨‍🏫 Instructor Dashboard",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title.pack(pady=(30, 40))
        
        button_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        button_frame.pack(pady=20)
        
        # Row 0: Profile + Record Grade
        self.create_menu_button(
            button_frame, "👤 My Profile", self.view_profile,
            row=0, col=0
        )
        self.create_menu_button(
            button_frame, "📝 Record Grade", self.record_grade,
            row=0, col=1
        )
        
        # Row 1: View Grades + Manage Attendance
        self.create_menu_button(
            button_frame, "📊 View Grades", self.view_grades,
            row=1, col=0
        )
        self.create_menu_button(
            button_frame, "📅 Manage Attendance", self.view_attendance,
            row=1, col=1
        )
        
        # Row 2: Public Courses (full width)
        # ✅ REMOVED: Request Role Upgrade button - Instructors don't need upgrades
        self.create_menu_button(
            button_frame, "📚 Public Course Info", self.view_public_courses,
            row=2, col=0, colspan=2
        )
    
    def load_ta_interface(self):
        """TA (Teaching Assistant) interface"""
        title = ctk.CTkLabel(
            self.content_frame,
            text="👨‍💼 Teaching Assistant Dashboard",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title.pack(pady=(30, 40))
        
        button_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        button_frame.pack(pady=20)
        
        # Row 0: Profile + Attendance
        self.create_menu_button(
            button_frame, "👤 My Profile", self.view_profile,
            row=0, col=0
        )
        self.create_menu_button(
            button_frame, "📅 Manage Attendance", self.view_attendance,
            row=0, col=1
        )
        
        # Row 1: Public Courses + Role Upgrade
        self.create_menu_button(
            button_frame, "📚 Public Course Info", self.view_public_courses,
            row=1, col=0
        )
        self.create_menu_button(
            button_frame, "⬆️ Request Upgrade to Instructor", self.request_role_upgrade,
            row=1, col=1
        )
    
    def load_student_interface(self):
        """Student interface"""
        title = ctk.CTkLabel(
            self.content_frame,
            text="🎓 Student Dashboard",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title.pack(pady=(30, 40))
        
        button_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        button_frame.pack(pady=20)
        
        # Row 0: Profile + Grades
        self.create_menu_button(
            button_frame, "👤 My Profile", self.view_profile,
            row=0, col=0
        )
        self.create_menu_button(
            button_frame, "📊 My Grades", self.view_my_grades,
            row=0, col=1
        )
        
        # Row 1: Attendance + Public Courses
        self.create_menu_button(
            button_frame, "📅 My Attendance", self.view_my_attendance,
            row=1, col=0
        )
        self.create_menu_button(
            button_frame, "📚 Public Course Info", self.view_public_courses,
            row=1, col=1
        )
        
        # Row 2: Role Upgrade Request (full width)
        self.create_menu_button(
            button_frame, "⬆️ Request Upgrade to TA", self.request_role_upgrade,
            row=2, col=0, colspan=2
        )
    
    def load_guest_interface(self):
        """Guest interface - limited access"""
        title = ctk.CTkLabel(
            self.content_frame,
            text="👁️ Guest Dashboard - Public Information Only",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title.pack(pady=(30, 40))
        
        button_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        button_frame.pack(pady=20)
        
        self.create_menu_button(
            button_frame, "📚 View Public Courses", self.view_public_courses,
            row=0, col=0, colspan=2
        )
    
    def create_menu_button(self, parent, text, command, row, col, colspan=1):
        """Create a menu button with optional colspan"""
        button = ctk.CTkButton(
            parent,
            text=text,
            width=300 if colspan == 1 else 630,
            height=80,
            font=ctk.CTkFont(size=14, weight="bold"),
            command=command,
            corner_radius=10
        )
        button.grid(row=row, column=col, columnspan=colspan, padx=15, pady=15)
    
    # Button handlers
    def manage_users(self):
        """Open manage users form (Admin only)"""
        ManageUsersForm(self.root)
    
    def view_role_requests(self):
        """Open role requests form (Admin only)"""
        RoleRequestForm(self.root, admin_view=True)
    
    def view_grades(self):
        """Open grades view"""
        GradesViewForm(self.root)
    
    def record_grade(self):
        """Open record grade dialog"""
        from ui_forms import InsertGradeDialog
        InsertGradeDialog(self.root, None)
    
    def view_attendance(self):
        """Open attendance form"""
        AttendanceForm(self.root)
    
    def view_profile(self):
        """Open profile form"""
        ProfileForm(self.root)
    
    def view_all_profiles(self):
        """Open all profiles view (Admin only)"""
        ViewAllProfilesForm(self.root)
    
    def view_my_grades(self):
        """Open student's own grades"""
        GradesViewForm(self.root)
    
    def view_my_attendance(self):
        """Open student's own attendance"""
        AttendanceForm(self.root)
    
    def request_role_upgrade(self):
        """Open role upgrade request form (Part B)"""
        RoleRequestForm(self.root, admin_view=False)
    
    def view_public_courses(self):
        """View public course information"""
        PublicCoursesForm(self.root)
    
    def logout(self):
        """Handle logout"""
        response = messagebox.askyesno(
            "Logout",
            "Are you sure you want to logout?"
        )
        
        if response:
            SessionManager.clear_session()
            self.root.destroy()
            from ui_login import LoginWindow
            login = LoginWindow()
            login.run()
    
    def run(self):
        """Start the dashboard"""
        self.root.mainloop()
    def load_ta_interface(self):
        """TA (Teaching Assistant) interface - FIXED"""
        title = ctk.CTkLabel(
            self.content_frame,
            text="👨‍💼 Teaching Assistant Dashboard",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title.pack(pady=(30, 40))
        
        button_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        button_frame.pack(pady=20)
        
        # ✅ Row 0: Profile + Attendance
        self.create_menu_button(
            button_frame, "👤 My Profile", self.view_profile,
            row=0, col=0
        )
        self.create_menu_button(
            button_frame, "📅 Manage Attendance", self.view_attendance,
            row=0, col=1
        )
        
        # ✅ Row 1: Public Courses + Role Upgrade
        self.create_menu_button(
            button_frame, "📚 Public Course Info", self.view_public_courses,
            row=1, col=0
        )
        self.create_menu_button(
            button_frame, "⬆️ Request Role Upgrade", self.request_role_upgrade,
            row=1, col=1
        )
    
def load_student_interface(self):
    """Student interface - NO GRADES ACCESS"""
    title = ctk.CTkLabel(
        self.content_frame,
        text="🎓 Student Dashboard",
        font=ctk.CTkFont(size=24, weight="bold")
    )
    title.pack(pady=(30, 40))
    
    button_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
    button_frame.pack(pady=20)
    
    # Row 0: Profile + Public Courses
    self.create_menu_button(
        button_frame, "👤 My Profile", self.view_profile,
        row=0, col=0
    )
    self.create_menu_button(
        button_frame, "📚 Public Course Info", self.view_public_courses,
        row=0, col=1
    )
    
    # Row 1: Attendance + Role Upgrade
    self.create_menu_button(
        button_frame, "📅 My Attendance", self.view_my_attendance,
        row=1, col=0
    )
    self.create_menu_button(
        button_frame, "⬆️ Request Upgrade to TA", self.request_role_upgrade,
        row=1, col=1
    )
    
    def load_guest_interface(self):
        """Guest interface - limited access"""
        title = ctk.CTkLabel(
            self.content_frame,
            text="👁️ Guest Dashboard - Public Information Only",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title.pack(pady=(30, 40))
        
        button_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        button_frame.pack(pady=20)
        
        self.create_menu_button(
            button_frame, "📚 View Public Courses", self.view_public_courses,
            row=0, col=0, colspan=2
        )
    
    def create_menu_button(self, parent, text, command, row, col, colspan=1):
        """Create a menu button with optional colspan"""
        button = ctk.CTkButton(
            parent,
            text=text,
            width=300 if colspan == 1 else 630,  # ✅ Full width if colspan=2
            height=80,
            font=ctk.CTkFont(size=14, weight="bold"),
            command=command,
            corner_radius=10
        )
        button.grid(row=row, column=col, columnspan=colspan, padx=15, pady=15)
    
    # Button handlers
    def manage_users(self):
        """Open manage users form (Admin only)"""
        ManageUsersForm(self.root)
    
    def view_role_requests(self):
        """Open role requests form (Admin only)"""
        RoleRequestForm(self.root, admin_view=True)
    
    def view_grades(self):
        """Open grades view"""
        GradesViewForm(self.root)
    
    def record_grade(self):
        """Open record grade dialog (NEW)"""
        from ui_forms import InsertGradeDialog
        InsertGradeDialog(self.root, None)
    
    def view_attendance(self):
        """Open attendance form"""
        AttendanceForm(self.root)
    
    def view_profile(self):
        """Open profile form"""
        ProfileForm(self.root)
    
    def view_all_profiles(self):
        """Open all profiles view (Admin only)"""
        ViewAllProfilesForm(self.root)
    
    def view_my_grades(self):
        """Open student's own grades"""
        GradesViewForm(self.root)
    
    def view_my_attendance(self):
        """Open student's own attendance"""
        AttendanceForm(self.root)
    
    def request_role_upgrade(self):
        """Open role upgrade request form (Part B)"""
        RoleRequestForm(self.root, admin_view=False)
    
    def view_public_courses(self):
        """View public course information"""
        PublicCoursesForm(self.root)
    
    def logout(self):
        """Handle logout"""
        response = messagebox.askyesno(
            "Logout",
            "Are you sure you want to logout?"
        )
        
        if response:
            SessionManager.clear_session()
            self.root.destroy()
            from ui_login import LoginWindow
            login = LoginWindow()
            login.run()
    
    def run(self):
        """Start the dashboard"""
        self.root.mainloop()