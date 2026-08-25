# 🔐 Secure Student Records Management System

## 📌 Project Overview

**Secure Student Records Management System (Secure SRMS)** is a security-focused desktop application designed to manage student-related information while applying important **Database Security and Access Control concepts**.

The system combines a Python-based graphical user interface with a SQL Server database and uses **Stored Procedures, Role-Based Access Control (RBAC), Clearance Levels, Session Management, and security restrictions** to control access to sensitive student information.

The application provides different interfaces and permissions depending on the authenticated user's role and security clearance.

---

## 🛠️ Technologies Used

### Frontend / Application

* Python
* CustomTkinter
* Tkinter

### Database

* Microsoft SQL Server
* T-SQL
* Stored Procedures

### Database Connectivity

* PyODBC
* ODBC Driver for SQL Server

---

## 🎯 Project Objectives

The main objective of this project is to demonstrate how security concepts can be implemented in a database-driven application.

The project focuses on:

* Authentication
* Authorization
* Role-Based Access Control
* Clearance Levels
* Secure database access
* Stored Procedures
* Session Management
* Protection of sensitive information
* Role-based user interfaces

---

## 🔑 Authentication

The application provides a login interface where users authenticate using:

* Username
* Password

The login process communicates with the database through the stored procedure:

```text
usp_Login
```

After successful authentication, the user's information is stored in the application session.

The session includes:

* User ID
* Username
* Role
* Clearance Level

---

## 👥 Role-Based Access Control (RBAC)

The system implements **Role-Based Access Control**.

The supported roles include:

| Role       | Description                                    |
| ---------- | ---------------------------------------------- |
| Admin      | Administrative access to system functionality. |
| Instructor | Access to instructor-related functionality.    |
| TA         | Access to teaching-assistant functionality.    |
| Student    | Access to student-related functionality.       |
| Guest      | Limited access to public functionality.        |

The dashboard dynamically loads different interfaces according to the authenticated user's role.

---

## 🛡️ Clearance Levels

In addition to roles, the system uses **Clearance Levels** from:

```text
Level 1 → Level 5
```

Clearance levels provide an additional layer of authorization.

The application checks whether the current user's clearance is sufficient before allowing access to protected information.

For example, grades are treated as secret information and require a specific clearance level.

---

## 🔒 Sensitive Data Protection

The system applies additional restrictions to sensitive information.

For example, the Grades interface identifies grades as:

```text
Secret - Level 3 Clearance Required
```

The interface also applies restrictions intended to prevent copying, pasting, or exporting sensitive data.

This demonstrates the concept of protecting confidential information according to the user's security clearance.

---

## 👤 User Registration

The system provides a registration interface where a new user can be created with:

* Username
* Password
* Role
* Clearance Level

Available roles include:

```text
Student
Guest
TA
Instructor
Admin
```

Clearance levels range from:

```text
1
2
3
4
5
```

Registration is performed through the stored procedure:

```text
usp_RegisterUser
```

---

## 🔐 Session Management

The application uses a dedicated `SessionManager` class to manage the currently authenticated user.

The session stores:

```text
User ID
Username
Role
Clearance Level
Authentication Status
```

The session is initialized after successful login and cleared when the user logs out.

The application also provides helper methods for checking:

* Authentication status
* User role
* Required clearance level

---

## 🖥️ Role-Based Dashboard

After login, users are redirected to a dashboard.

The dashboard displays information such as:

```text
Username
Role
Clearance Level
```

The available functionality is then loaded according to the user's role.

For example:

```text
Admin       → Administrative Interface
Instructor  → Instructor Interface
TA          → TA Interface
Student     → Student Interface
Guest       → Guest Interface
```

This provides a practical implementation of RBAC at the application level.

---

## 📋 Student Management Features

The application includes different forms for managing and viewing student-related information.

The project includes functionality related to:

* Student profiles
* Grades
* Attendance
* Role requests
* User management
* Course information
* Profile viewing

Access to these features depends on the user's role and/or clearance level.

---

## 📊 Grades Management

The system provides a dedicated Grades interface.

The Grades interface displays information such as:

* Student
* Course
* Grade
* Date Entered
* Entered By

Grades are treated as sensitive information and require an appropriate security clearance.

---

## 🧑‍💼 Profile Management

Users can access their profile information through the Profile interface.

Profile information includes:

* Full Name
* Email
* Department
* Role
* Clearance Level

The system passes the requesting user's security information to the database when retrieving profile data.

This allows the database layer to apply additional authorization checks.

---

## 🗃️ Stored Procedures

A major security design principle in this project is that the Python application communicates with the database through **Stored Procedures**.

Examples include:

```text
usp_Login
usp_RegisterUser
usp_GetUserProfile
usp_GetGrades
```

The `DatabaseHelper` is designed to execute stored procedures rather than allowing application forms to directly execute arbitrary SQL queries.

---

## 🔌 Database Connectivity

The application uses **PyODBC** to connect Python to Microsoft SQL Server.

The database connection is centralized inside:

```text
db_helper.py
```

The application first tests the database connection before opening the login interface.

If the database connection fails, the application displays an appropriate error message instead of continuing to the login screen.

---

## 🏗️ Project Architecture

The application follows a modular structure:

```text
Secure SRMS
│
├── Presentation Layer
│   ├── ui_login.py
│   ├── ui_dashboard.py
│   └── ui_forms.py
│
├── Application / Session Layer
│   └── session_manager.py
│
├── Database Access Layer
│   └── db_helper.py
│
├── Database Layer
│   ├── SQL Scripts
│   └── Stored Procedures
│
└── Entry Point
    └── main.py
```

---

## 📁 Project Structure

```text
Secure-Student-Records-Management-System/
│
├── README.md
│
├── main.py
├── db_helper.py
├── session_manager.py
├── ui_login.py
├── ui_dashboard.py
├── ui_forms.py
│
├── SQLQuery1.sql
└── SQLQuery2.sql
```

> `__pycache__` and other generated Python files should not be committed to the repository.

---

## ▶️ How to Run

### Prerequisites

Make sure you have:

* Python 3.8 or later
* Microsoft SQL Server
* SQL Server ODBC Driver
* SQL Server Management Studio or another SQL Server client

The application checks that Python 3.8 or later is installed before starting.

---

### 1. Clone the Repository

```bash
git clone <repository-url>
cd Secure-Student-Records-Management-System
```

---

### 2. Install Python Dependencies

```bash
pip install customtkinter pyodbc
```

---

### 3. Configure the Database

Create the required SQL Server database and execute the provided SQL scripts.

The application expects the database configuration to be set in:

```text
db_helper.py
```

Before running the application, update the connection settings to match your local SQL Server environment.

---

### 4. Run the Application

```bash
python main.py
```

The application first tests the database connection and then opens the login window.

---

## 🔄 Application Flow

```text
                    ┌─────────────────┐
                    │    Start App    │
                    └────────┬────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │ Database Check  │
                    └────────┬────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │   Login Page    │
                    └────────┬────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │   usp_Login     │
                    └────────┬────────┘
                             │
                    ┌────────▼────────┐
                    │ Authentication  │
                    │    Successful?  │
                    └──────┬─────┬─────┘
                           │Yes  │No
                           ▼     ▼
                  ┌────────────┐ Error
                  │   Session  │
                  │ Initialized│
                  └──────┬─────┘
                         │
                         ▼
                  ┌────────────┐
                  │  Dashboard │
                  └──────┬─────┘
                         │
                         ▼
                 ┌───────────────┐
                 │ RBAC +        │
                 │ Clearance    │
                 │ Restrictions │
                 └───────────────┘
```

---

## 🔐 Security Concepts Demonstrated

This project demonstrates several important security concepts:

* Authentication
* Authorization
* Role-Based Access Control (RBAC)
* Clearance-Based Access Control
* Session Management
* Sensitive Data Protection
* Stored Procedure-Based Database Access
* Database Access Layer
* Role-Based UI Restrictions
* Error Handling
* Logout and Session Clearing

---

## 🎓 Academic Context

**Project Type:** Academic Security / Database Security Project

**System:** Secure Student Records Management System

**Application:** Desktop GUI

**Backend:** Microsoft SQL Server

**Programming Language:** Python

**Security Concepts:** Authentication, Authorization, RBAC, Clearance Levels, Session Management, Sensitive Data Protection

---

## ⭐ Summary

Secure Student Records Management System demonstrates how security principles can be integrated into a real database-driven application.

The project combines a Python desktop interface with SQL Server and implements authentication, role-based access control, clearance levels, session management, stored procedures, and restrictions for sensitive student information.

The goal is to provide controlled access to student records based on the authenticated user's identity, role, and security clearance.
