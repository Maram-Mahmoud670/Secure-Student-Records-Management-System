"""
================================================================================
ui_login.py
Purpose: Login and Registration forms using customtkinter
================================================================================
"""

import customtkinter as ctk
from tkinter import messagebox
from db_helper import DatabaseHelper
from session_manager import SessionManager


class LoginWindow:
    """Login window with modern customtkinter UI"""
    
    def __init__(self):
        # Configure customtkinter appearance
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        self.root = ctk.CTk()
        self.root.title("Secure SRMS - Login")
        self.root.geometry("500x600")
        self.root.resizable(False, False)
        
        self.center_window()
        self.create_widgets()
    
    def center_window(self):
        """Center window on screen"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def create_widgets(self):
        """Create login form widgets"""
        
        # Title frame
        title_frame = ctk.CTkFrame(self.root, fg_color="transparent")
        title_frame.pack(pady=(40, 20))
        
        title_label = ctk.CTkLabel(
            title_frame,
            text="Secure Student Records\nManagement System",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title_label.pack()
        
        # Main frame
        main_frame = ctk.CTkFrame(self.root)
        main_frame.pack(padx=40, pady=20, fill="both", expand=True)
        
        # Username
        username_label = ctk.CTkLabel(
            main_frame,
            text="Username:",
            font=ctk.CTkFont(size=12)
        )
        username_label.pack(pady=(20, 5))
        
        self.username_entry = ctk.CTkEntry(
            main_frame,
            width=300,
            height=40,
            font=ctk.CTkFont(size=12)
        )
        self.username_entry.pack(pady=(0, 15))
        self.username_entry.focus()
        
        # Password
        password_label = ctk.CTkLabel(
            main_frame,
            text="Password:",
            font=ctk.CTkFont(size=12)
        )
        password_label.pack(pady=(0, 5))
        
        self.password_entry = ctk.CTkEntry(
            main_frame,
            width=300,
            height=40,
            font=ctk.CTkFont(size=12),
            show="*"
        )
        self.password_entry.pack(pady=(0, 20))
        self.password_entry.bind('<Return>', lambda e: self.login())
        
        # Login button
        login_button = ctk.CTkButton(
            main_frame,
            text="Login",
            width=300,
            height=40,
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self.login
        )
        login_button.pack(pady=(0, 10))
        
        # Register button
        register_button = ctk.CTkButton(
            main_frame,
            text="Register New User",
            width=300,
            height=35,
            font=ctk.CTkFont(size=12),
            fg_color="transparent",
            border_width=2,
            command=self.show_register_window
        )
        register_button.pack(pady=(0, 20))
        
        # Info label
        info_label = ctk.CTkLabel(
            main_frame,
            text="Test: admin / Admin123!",
            font=ctk.CTkFont(size=10),
            text_color="gray"
        )
        info_label.pack()
    
    def login(self):
        """Handle login button click"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        
        if not username or not password:
            messagebox.showwarning("Error", "Please enter username and password")
            return
        
        try:
            # Call usp_Login stored procedure
            parameters = [
                ('@Username', username),
                ('@Password', password)
            ]
            
            results = DatabaseHelper.execute_sp('usp_Login', parameters)
            
            if results and len(results) > 0:
                user_data = results[0]
                
                # Initialize session
                SessionManager.initialize_session(
                    user_id=user_data['UserID'],
                    username=user_data['Username'],
                    role=user_data['Role'],
                    clearance_level=user_data['ClearanceLevel']
                )
                
                messagebox.showinfo(
                    "Login Successful",
                    f"Welcome {SessionManager.get_username()}!\n\n"
                    f"Role: {SessionManager.get_role()}\n"
                    f"Clearance Level: {SessionManager.get_clearance_level()}"
                )
                
                # Open dashboard
                self.root.destroy()
                from ui_dashboard import DashboardWindow
                dashboard = DashboardWindow()
                dashboard.run()
            else:
                messagebox.showerror(
                    "Login Failed",
                    "Invalid username or password"
                )
                self.password_entry.delete(0, 'end')
        
        except Exception as e:
            messagebox.showerror(
                "Error",
                f"Login error:\n{str(e)}"
            )
    
    def show_register_window(self):
        """Open registration window"""
        RegisterWindow(self.root)
    
    def run(self):
        """Start the login window"""
        self.root.mainloop()


class RegisterWindow:
    """Registration window"""
    
    def __init__(self, parent):
        self.parent = parent
        self.window = ctk.CTkToplevel(parent)
        self.window.title("Register New User")
        self.window.geometry("500x550")
        self.window.resizable(False, False)
        self.window.transient(parent)
        self.window.grab_set()
        
        self.center_window()
        self.create_widgets()
    
    def center_window(self):
        """Center window on screen"""
        self.window.update_idletasks()
        width = self.window.winfo_width()
        height = self.window.winfo_height()
        x = (self.window.winfo_screenwidth() // 2) - (width // 2)
        y = (self.window.winfo_screenheight() // 2) - (height // 2)
        self.window.geometry(f'{width}x{height}+{x}+{y}')
    
    def create_widgets(self):
        """Create registration form widgets"""
        
        # Title
        title_label = ctk.CTkLabel(
            self.window,
            text="Register New User",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title_label.pack(pady=(30, 20))
        
        # Main frame
        main_frame = ctk.CTkFrame(self.window)
        main_frame.pack(padx=40, pady=10, fill="both", expand=True)
        
        # Username
        ctk.CTkLabel(main_frame, text="Username:", font=ctk.CTkFont(size=12)).pack(pady=(15, 5))
        self.username_entry = ctk.CTkEntry(main_frame, width=300, height=35)
        self.username_entry.pack(pady=(0, 10))
        
        # Password
        ctk.CTkLabel(main_frame, text="Password:", font=ctk.CTkFont(size=12)).pack(pady=(0, 5))
        self.password_entry = ctk.CTkEntry(main_frame, width=300, height=35, show="*")
        self.password_entry.pack(pady=(0, 10))
        
        # Role
        ctk.CTkLabel(main_frame, text="Role:", font=ctk.CTkFont(size=12)).pack(pady=(0, 5))
        self.role_combo = ctk.CTkComboBox(
            main_frame,
            width=300,
            height=35,
            values=["Student", "Guest", "TA", "Instructor", "Admin"],
            state="readonly"
        )
        self.role_combo.pack(pady=(0, 10))
        self.role_combo.set("Student")
        
        # Clearance Level
        ctk.CTkLabel(main_frame, text="Clearance Level:", font=ctk.CTkFont(size=12)).pack(pady=(0, 5))
        self.clearance_combo = ctk.CTkComboBox(
            main_frame,
            width=300,
            height=35,
            values=["1", "2", "3", "4", "5"],
            state="readonly"
        )
        self.clearance_combo.pack(pady=(0, 20))
        self.clearance_combo.set("1")
        
        # Buttons
        button_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        button_frame.pack(pady=(0, 20))
        
        register_button = ctk.CTkButton(
            button_frame,
            text="Register",
            width=140,
            height=35,
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self.register
        )
        register_button.pack(side="left", padx=5)
        
        cancel_button = ctk.CTkButton(
            button_frame,
            text="Cancel",
            width=140,
            height=35,
            font=ctk.CTkFont(size=12),
            fg_color="gray",
            command=self.window.destroy
        )
        cancel_button.pack(side="left", padx=5)
    
    def register(self):
        """Handle registration"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        role = self.role_combo.get()
        clearance = int(self.clearance_combo.get())
        
        if not username or not password:
            messagebox.showwarning("Error", "Please fill all fields")
            return
        
        try:
            # Call usp_RegisterUser stored procedure
            parameters = [
                ('@Username', username),
                ('@Password', password),
                ('@Role', role),
                ('@ClearanceLevel', clearance)
            ]
            
            results = DatabaseHelper.execute_sp('usp_RegisterUser', parameters)
            
            if results and len(results) > 0:
                messagebox.showinfo(
                    "Registration Successful",
                    f"User registered successfully!\n\n"
                    f"User ID: {results[0].get('UserID', 'N/A')}\n"
                    f"{results[0].get('Message', '')}"
                )
                self.window.destroy()
            else:
                messagebox.showerror("Error", "Registration failed")
        
        except Exception as e:
            messagebox.showerror("Error", f"Registration error:\n{str(e)}")

