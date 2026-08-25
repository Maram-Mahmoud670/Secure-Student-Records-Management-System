"""
================================================================================
main.py
Purpose: Entry point for the Secure Student Records Management System
Usage: python main.py
================================================================================
"""

import sys
from tkinter import messagebox

# Check Python version
if sys.version_info < (3, 8):
    print("Error: Requires Python 3.8 or later")
    print(f"Current version: {sys.version}")
    sys.exit(1)

# Import required modules
try:
    from db_helper import DatabaseHelper
    from ui_login import LoginWindow
except ImportError as e:
    print(f"Error: Failed to import required modules: {e}")
    print("\nPlease ensure all required files are present:")
    print("  ✓ db_helper.py")
    print("  ✓ session_manager.py")
    print("  ✓ ui_login.py")
    print("  ✓ ui_dashboard.py")
    print("  ✓ ui_forms.py")
    print("\nInstall required packages:")
    print("  pip install customtkinter pyodbc")
    sys.exit(1)


def test_database_connection():
    """
    Test database connection before starting the application.
    Returns True if successful, False otherwise.
    """
    try:
        if DatabaseHelper.test_connection():
            print("✓ Database connection successful")
            return True
        else:
            error_msg = (
                "Failed to connect to database.\n\n"
                "Please verify:\n"
                "1. SQL Server is running\n"
                "2. Database 'SecureSRMS' exists (run Phase 1 SQL script)\n"
                "3. Connection string is correct in db_helper.py\n\n"
                "Location: db_helper.py (line ~20)"
            )
            messagebox.showerror("Database Connection Error", error_msg)
            print("\n❌ Database connection failed")
            return False
    except Exception as e:
        error_msg = (
            f"Database connection error:\n{str(e)}\n\n"
            "Please verify:\n"
            "1. SQL Server is running\n"
            "2. Database 'SecureSRMS' exists\n"
            "3. Connection string is correct in db_helper.py"
        )
        messagebox.showerror("Database Connection Error", error_msg)
        print(f"\n❌ Database connection error: {str(e)}")
        return False


def main():
    """
    Main entry point for the application.
    """
    print("=" * 60)
    print("Secure Student Records Management System")
    print("Python CustomTkinter Version 1.0")
    print("=" * 60)
    print("\nInitializing application...")
    
    # Test database connection first
    if not test_database_connection():
        print("\n❌ Application startup failed - Database connection error")
        return
    
    try:
        # Start login window
        print("✓ Opening login window...")
        app = LoginWindow()
        app.run()
        
        print("\n" + "=" * 60)
        print("Application closed successfully")
        print("=" * 60)
    
    except Exception as e:
        error_msg = f"An unexpected error occurred:\n{str(e)}"
        messagebox.showerror("Application Error", error_msg)
        print(f"\n❌ Application error: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    # Print welcome message
    print("\n" + "=" * 60)
    print("  Welcome to Secure SRMS")
    print("  Database Security Project")
    print("  Python CustomTkinter Version")
    print("=" * 60)
    print("\nTest Credentials:")
    print("  Username: admin       Password: Admin123!")
    print("  Username: dr.smith    Password: Instructor123!")
    print("  Username: john.doe    Password: Student123!")
    print("  Username: guest       Password: Guest123!")
    print("=" * 60 + "\n")
    
    # Run the application
    main()
