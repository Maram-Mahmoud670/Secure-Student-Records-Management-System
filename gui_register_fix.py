"""
================================================================================
FIX 2: Updated Registration Window
إزالة Clearance Level من الـ Form لأنه يتحدد تلقائياً
================================================================================
"""

import customtkinter as ctk
from tkinter import messagebox
from db_helper import DatabaseHelper
from session_manager import SessionManager


class RegisterWindow:
    """Registration window - Fixed to auto-assign clearance"""
    
    def __init__(self, parent):
        self.parent = parent
        self.window = ctk.CTkToplevel(parent)
        self.window.title("Register New User")
        self.window.geometry("500x450")  # ✅ تقليل الحجم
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
        
        # ❌ حذف Clearance Level ComboBox
        
        # ✅ Info label
        info_label = ctk.CTkLabel(
            main_frame,
            text="ℹ️ Clearance Level will be assigned automatically based on role",
            font=ctk.CTkFont(size=10),
            text_color="gray"
        )
        info_label.pack(pady=(10, 15))
        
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
        
        if not username or not password:
            messagebox.showwarning("Error", "Please fill all fields")
            return
        
        try:
            # ✅ Call updated stored procedure (no clearance parameter)
            parameters = [
                ('@Username', username),
                ('@Password', password),
                ('@Role', role)
            ]
            
            results = DatabaseHelper.execute_sp('usp_RegisterUser', parameters)
            
            if results and len(results) > 0:
                messagebox.showinfo(
                    "Registration Successful",
                    f"User registered successfully!\n\n"
                    f"User ID: {results[0].get('UserID', 'N/A')}\n"
                    f"Role: {role}\n"
                    f"Clearance Level: {results[0].get('AssignedClearanceLevel', 'N/A')}\n\n"
                    f"{results[0].get('Message', '')}"
                )
                self.window.destroy()
            else:
                messagebox.showerror("Error", "Registration failed")
        
        except Exception as e:
            messagebox.showerror("Error", f"Registration error:\n{str(e)}")
