/*
================================================================================
SECURE STUDENT RECORDS MANAGEMENT SYSTEM (SecureSRMS)
FINAL COMPLETE VERSION - ALL BUGS FIXED
================================================================================
✓ RBAC + MLS + AES-256 Encryption
✓ All roles fully supported: Admin, Instructor, TA, Student, Guest
✓ Sequential role upgrades enforced
✓ Complete profile management for all roles
✓ Inference Control + Flow Control
================================================================================
*/

USE master;
GO

IF EXISTS(SELECT * FROM sys.databases WHERE name = 'SecureSRMS')
BEGIN
    ALTER DATABASE SecureSRMS SET SINGLE_USER WITH ROLLBACK IMMEDIATE;
    DROP DATABASE SecureSRMS;
END
GO

CREATE DATABASE SecureSRMS;
GO
USE SecureSRMS;
GO

PRINT '✓ Database created successfully';
GO

/*
================================================================================
ENCRYPTION SETUP
================================================================================
*/

CREATE MASTER KEY ENCRYPTION BY PASSWORD = 'SecureSRMS@MasterKey2024!';
GO

CREATE CERTIFICATE SRMSCertificate
    WITH SUBJECT = 'SRMS Data Encryption Certificate',
    EXPIRY_DATE = '2030-12-31';
GO

CREATE SYMMETRIC KEY SRMSSymmetricKey
    WITH ALGORITHM = AES_256
    ENCRYPTION BY CERTIFICATE SRMSCertificate;
GO

PRINT '✓ Encryption configured (AES-256)';
GO

/*
================================================================================
TABLES
================================================================================
*/

-- Users
CREATE TABLE USERS (
    UserID INT IDENTITY(1,1) PRIMARY KEY,
    Username NVARCHAR(50) NOT NULL UNIQUE,
    PasswordHash VARBINARY(64) NOT NULL,
    Role NVARCHAR(20) NOT NULL CHECK (Role IN ('Admin', 'Instructor', 'TA', 'Student', 'Guest')),
    ClearanceLevel INT NOT NULL CHECK (ClearanceLevel BETWEEN 1 AND 4),
    IsActive BIT DEFAULT 1,
    CreatedDate DATETIME DEFAULT GETDATE()
);
GO

-- Students
CREATE TABLE STUDENT (
    StudentID INT IDENTITY(1,1) PRIMARY KEY,
    EncryptedStudentID VARBINARY(256) NOT NULL,
    FullName NVARCHAR(100) NOT NULL,
    Email NVARCHAR(100) NOT NULL,
    EncryptedPhone VARBINARY(256),
    DOB DATE,
    Department NVARCHAR(50),
    ClearanceLevel INT DEFAULT 2,
    UserID INT FOREIGN KEY REFERENCES USERS(UserID) ON DELETE CASCADE
);
GO

-- Instructors
CREATE TABLE INSTRUCTOR (
    InstructorID INT IDENTITY(1,1) PRIMARY KEY,
    FullName NVARCHAR(100) NOT NULL,
    Email NVARCHAR(100) NOT NULL,
    ClearanceLevel INT DEFAULT 3,
    UserID INT FOREIGN KEY REFERENCES USERS(UserID) ON DELETE CASCADE
);
GO

-- Teaching Assistants
CREATE TABLE TA (
    TAID INT IDENTITY(1,1) PRIMARY KEY,
    FullName NVARCHAR(100) NOT NULL,
    Email NVARCHAR(100) NOT NULL,
    ClearanceLevel INT DEFAULT 2,
    UserID INT FOREIGN KEY REFERENCES USERS(UserID) ON DELETE CASCADE
);
GO

-- Guests (FIXED: Clearance = 1)
CREATE TABLE GUEST (
    GuestID INT IDENTITY(1,1) PRIMARY KEY, 
    FullName NVARCHAR(100) NOT NULL,
    Email NVARCHAR(100) NOT NULL,
    ClearanceLevel INT DEFAULT 1, -- ✓ FIXED
    UserID INT FOREIGN KEY REFERENCES USERS(UserID) ON DELETE CASCADE
);
GO

-- Courses
CREATE TABLE COURSE (
    CourseID INT IDENTITY(1,1) PRIMARY KEY,
    CourseName NVARCHAR(100) NOT NULL,
    Description NVARCHAR(MAX),
    PublicInfo NVARCHAR(MAX),
    ClearanceLevel INT DEFAULT 1
);
GO

-- Grades
CREATE TABLE GRADES (
    GradeID INT IDENTITY(1,1) PRIMARY KEY,
    StudentID INT NOT NULL FOREIGN KEY REFERENCES STUDENT(StudentID) ON DELETE CASCADE,
    CourseID INT NOT NULL FOREIGN KEY REFERENCES COURSE(CourseID),
    EncryptedGradeValue VARBINARY(256) NOT NULL,
    DateEntered DATETIME DEFAULT GETDATE(),
    EnteredByInstructorID INT FOREIGN KEY REFERENCES INSTRUCTOR(InstructorID),
    ClearanceLevel INT DEFAULT 3
);
GO

-- Attendance
CREATE TABLE ATTENDANCE (
    AttendanceID INT IDENTITY(1,1) PRIMARY KEY,
    StudentID INT NOT NULL FOREIGN KEY REFERENCES STUDENT(StudentID) ON DELETE CASCADE,
    CourseID INT NOT NULL FOREIGN KEY REFERENCES COURSE(CourseID),
    Status BIT NOT NULL,
    DateRecorded DATETIME DEFAULT GETDATE(),
    RecordedByInstructorID INT FOREIGN KEY REFERENCES INSTRUCTOR(InstructorID),
    ClearanceLevel INT DEFAULT 3
);
GO

-- Role Requests
CREATE TABLE ROLE_REQUESTS (
    RequestID INT IDENTITY(1,1) PRIMARY KEY,
    UserID INT NOT NULL FOREIGN KEY REFERENCES USERS(UserID),
    CurrentRole NVARCHAR(20) NOT NULL,
    RequestedRole NVARCHAR(20) NOT NULL,
    Reason NVARCHAR(500),
    Comments NVARCHAR(MAX),
    Status NVARCHAR(20) DEFAULT 'Pending' CHECK (Status IN ('Pending', 'Approved', 'Denied')),
    RequestDate DATETIME DEFAULT GETDATE(),
    ProcessedDate DATETIME,
    ProcessedByAdminID INT FOREIGN KEY REFERENCES USERS(UserID)
);
GO

PRINT '✓ All tables created successfully';
GO

/*
================================================================================
STORED PROCEDURES
================================================================================
*/

-- ====================================
-- 1. User Registration (FIXED: Auto-create role records)
-- ====================================
CREATE PROCEDURE usp_RegisterUser
    @Username NVARCHAR(50),
    @Password NVARCHAR(100),
    @Role NVARCHAR(20)
AS
BEGIN
    SET NOCOUNT ON;
    
    -- Auto-assign clearance
    DECLARE @ClearanceLevel INT;
    SET @ClearanceLevel = CASE @Role
        WHEN 'Admin' THEN 4
        WHEN 'Instructor' THEN 3
        WHEN 'TA' THEN 2
        WHEN 'Student' THEN 2
        WHEN 'Guest' THEN 1
        ELSE 1
    END;
    
    -- Hash password
    DECLARE @HashedPassword VARBINARY(64);
    SET @HashedPassword = HASHBYTES('SHA2_512', @Password);
    
    -- Insert user
    INSERT INTO USERS (Username, PasswordHash, Role, ClearanceLevel)
    VALUES (@Username, @HashedPassword, @Role, @ClearanceLevel);
    
    DECLARE @NewUserID INT = SCOPE_IDENTITY();
    
    -- ✓ FIXED: Auto-create role-specific records
    IF @Role = 'TA'
    BEGIN
        INSERT INTO TA (FullName, Email, ClearanceLevel, UserID)
        VALUES (@Username, @Username + '@university.edu', 2, @NewUserID);
    END
    ELSE IF @Role = 'Guest'
    BEGIN
        INSERT INTO GUEST (FullName, Email, ClearanceLevel, UserID)
        VALUES (@Username, @Username + '@guest.edu', 1, @NewUserID);
    END
    
    SELECT 
        'Registration successful' AS Message, 
        @NewUserID AS UserID,
        @ClearanceLevel AS AssignedClearanceLevel;
END;
GO

-- ====================================
-- 2. User Login
-- ====================================
CREATE PROCEDURE usp_Login
    @Username NVARCHAR(50),
    @Password NVARCHAR(100)
AS
BEGIN
    SET NOCOUNT ON;
    DECLARE @HashedPassword VARBINARY(64);
    SET @HashedPassword = HASHBYTES('SHA2_512', @Password);
    
    SELECT UserID, Username, Role, ClearanceLevel
    FROM USERS
    WHERE Username = @Username 
        AND PasswordHash = @HashedPassword 
        AND IsActive = 1;
END;
GO

-- ====================================
-- 3. Get User Profile (FIXED: Guest support)
-- ====================================
CREATE PROCEDURE usp_GetUserProfile
    @UserID INT,
    @RequestingUserID INT,
    @RequestingUserRole NVARCHAR(20),
    @RequestingUserClearance INT
AS
BEGIN
    SET NOCOUNT ON;
    
    IF @RequestingUserID != @UserID AND @RequestingUserRole != 'Admin'
    BEGIN
        SELECT 'Access denied: You can only view your own profile' AS ErrorMessage;
        RETURN;
    END
    
    DECLARE @TargetUserRole NVARCHAR(20);
    SELECT @TargetUserRole = Role FROM USERS WHERE UserID = @UserID;
    
    IF @TargetUserRole = 'Student'
    BEGIN
        SELECT 
            U.UserID, U.Username, U.Role, U.ClearanceLevel,
            ISNULL(S.FullName, U.Username) AS FullName,
            ISNULL(S.Email, U.Username + '@university.edu') AS Email,
            ISNULL(S.Department, 'N/A') AS Department,
            S.DOB
        FROM USERS U
        LEFT JOIN STUDENT S ON U.UserID = S.UserID
        WHERE U.UserID = @UserID;
    END
    ELSE IF @TargetUserRole = 'Instructor'
    BEGIN
        SELECT 
            U.UserID, U.Username, U.Role, U.ClearanceLevel,
            ISNULL(I.FullName, U.Username) AS FullName,
            ISNULL(I.Email, U.Username + '@university.edu') AS Email,
            NULL AS Department, NULL AS DOB
        FROM USERS U
        LEFT JOIN INSTRUCTOR I ON U.UserID = I.UserID
        WHERE U.UserID = @UserID;
    END
    ELSE IF @TargetUserRole = 'TA'
    BEGIN
        SELECT 
            U.UserID, U.Username, U.Role, U.ClearanceLevel,
            ISNULL(T.FullName, U.Username) AS FullName,
            ISNULL(T.Email, U.Username + '@university.edu') AS Email,
            NULL AS Department, NULL AS DOB
        FROM USERS U
        LEFT JOIN TA T ON U.UserID = T.UserID
        WHERE U.UserID = @UserID;
    END
    ELSE IF @TargetUserRole = 'Guest'
    BEGIN
        -- ✓ FIXED: Guest profile support
        SELECT 
            U.UserID, U.Username, U.Role, U.ClearanceLevel,
            ISNULL(G.FullName, U.Username) AS FullName,
            ISNULL(G.Email, U.Username + '@guest.edu') AS Email,
            NULL AS Department, NULL AS DOB
        FROM USERS U
        LEFT JOIN GUEST G ON U.UserID = G.UserID
        WHERE U.UserID = @UserID;
    END
    ELSE IF @TargetUserRole = 'Admin'
    BEGIN
        SELECT 
            U.UserID, U.Username, U.Role, U.ClearanceLevel,
            U.Username AS FullName,
            U.Username + '@admin.university.edu' AS Email,
            'Administration' AS Department, NULL AS DOB
        FROM USERS U
        WHERE U.UserID = @UserID;
    END
END;
GO

-- ====================================
-- 4. Update User Profile (FIXED: Guest support)
-- ====================================
CREATE PROCEDURE usp_UpdateUserProfile
    @UserID INT,
    @FullName NVARCHAR(100),
    @Email NVARCHAR(100),
    @Department NVARCHAR(50),
    @RequestingUserID INT,
    @RequestingUserRole NVARCHAR(20)
AS
BEGIN
    SET NOCOUNT ON;
    
    -- Students cannot edit
    IF @RequestingUserRole = 'Student' AND @RequestingUserID = @UserID
    BEGIN
        SELECT 'Access denied: Students cannot edit their profile' AS ErrorMessage;
        RETURN;
    END
    
    -- RBAC Check
    IF @RequestingUserID != @UserID AND @RequestingUserRole NOT IN ('Admin', 'Instructor', 'TA')
    BEGIN
        SELECT 'Access denied: You do not have permission to edit this profile' AS ErrorMessage;
        RETURN;
    END
    
    DECLARE @TargetUserRole NVARCHAR(20);
    SELECT @TargetUserRole = Role FROM USERS WHERE UserID = @UserID;
    
    IF @TargetUserRole = 'Student'
    BEGIN
        IF EXISTS (SELECT 1 FROM STUDENT WHERE UserID = @UserID)
        BEGIN
            UPDATE STUDENT
            SET FullName = @FullName, Email = @Email, Department = @Department
            WHERE UserID = @UserID;
        END
        ELSE
        BEGIN
            DECLARE @EncryptedStudentID VARBINARY(256);
            DECLARE @DefaultPhone VARBINARY(256);
            
            OPEN SYMMETRIC KEY SRMSSymmetricKey DECRYPTION BY CERTIFICATE SRMSCertificate;
            SET @EncryptedStudentID = EncryptByKey(Key_GUID('SRMSSymmetricKey'), 'STU' + CAST(@UserID AS NVARCHAR));
            SET @DefaultPhone = EncryptByKey(Key_GUID('SRMSSymmetricKey'), '000-0000');
            CLOSE SYMMETRIC KEY SRMSSymmetricKey;
            
            INSERT INTO STUDENT (EncryptedStudentID, FullName, Email, EncryptedPhone, Department, ClearanceLevel, UserID)
            VALUES (@EncryptedStudentID, @FullName, @Email, @DefaultPhone, @Department, 2, @UserID);
        END
    END
    ELSE IF @TargetUserRole = 'Instructor'
    BEGIN
        IF EXISTS (SELECT 1 FROM INSTRUCTOR WHERE UserID = @UserID)
        BEGIN
            UPDATE INSTRUCTOR SET FullName = @FullName, Email = @Email WHERE UserID = @UserID;
        END
        ELSE
        BEGIN
            INSERT INTO INSTRUCTOR (FullName, Email, ClearanceLevel, UserID)
            VALUES (@FullName, @Email, 3, @UserID);
        END
    END
    ELSE IF @TargetUserRole = 'TA'
    BEGIN
        IF EXISTS (SELECT 1 FROM TA WHERE UserID = @UserID)
        BEGIN
            UPDATE TA SET FullName = @FullName, Email = @Email WHERE UserID = @UserID;
        END
        ELSE
        BEGIN
            INSERT INTO TA (FullName, Email, ClearanceLevel, UserID)
            VALUES (@FullName, @Email, 2, @UserID);
        END
    END
    ELSE IF @TargetUserRole = 'Guest'
    BEGIN
        -- ✓ FIXED: Guest profile editing
        IF EXISTS (SELECT 1 FROM GUEST WHERE UserID = @UserID)
        BEGIN
            UPDATE GUEST SET FullName = @FullName, Email = @Email WHERE UserID = @UserID;
        END
        ELSE
        BEGIN
            INSERT INTO GUEST (FullName, Email, ClearanceLevel, UserID)
            VALUES (@FullName, @Email, 1, @UserID);
        END
    END
    ELSE IF @TargetUserRole = 'Admin'
    BEGIN
        SELECT 'Update successful (Admin profiles managed in USERS table)' AS Message;
        RETURN;
    END
    
    SELECT 'Profile updated successfully' AS Message;
END;
GO

-- ====================================
-- 5. Get Grades (Students CANNOT view)
-- ====================================
CREATE PROCEDURE usp_GetGrades
    @RequestingUserID INT,
    @RequestingUserRole NVARCHAR(20),
    @RequestingUserClearance INT,
    @StudentIDFilter INT = NULL
AS
BEGIN
    SET NOCOUNT ON;
    
    IF @RequestingUserRole = 'Student'
    BEGIN
        SELECT 'Access denied: Students cannot view grades' AS ErrorMessage;
        RETURN;
    END
    
    IF @RequestingUserRole NOT IN ('Admin', 'Instructor')
    BEGIN
        SELECT 'Access denied: Your role does not allow viewing grades' AS ErrorMessage;
        RETURN;
    END
    
    OPEN SYMMETRIC KEY SRMSSymmetricKey DECRYPTION BY CERTIFICATE SRMSCertificate;
    
    SELECT 
        G.GradeID, 
        S.FullName AS StudentName, 
        C.CourseName,
        CAST(
            CASE 
                WHEN DecryptByKey(G.EncryptedGradeValue) IS NULL THEN 0
                ELSE TRY_CONVERT(DECIMAL(5,2), CONVERT(NVARCHAR(10), DecryptByKey(G.EncryptedGradeValue)))
            END 
        AS DECIMAL(5,2)) AS Grade,
        G.DateEntered, 
        ISNULL(I.FullName, 'N/A') AS EnteredBy
    FROM GRADES G
    INNER JOIN STUDENT S ON G.StudentID = S.StudentID
    INNER JOIN COURSE C ON G.CourseID = C.CourseID
    LEFT JOIN INSTRUCTOR I ON G.EnteredByInstructorID = I.InstructorID
    WHERE (@StudentIDFilter IS NULL OR G.StudentID = @StudentIDFilter);
    
    CLOSE SYMMETRIC KEY SRMSSymmetricKey;
END;
GO

-- ====================================
-- 6. Insert Grade
-- ====================================
CREATE PROCEDURE usp_InsertGrade
    @StudentID INT,
    @CourseID INT,
    @GradeValue DECIMAL(5,2),
    @InstructorID INT,
    @RequestingUserRole NVARCHAR(20),
    @RequestingUserClearance INT
AS
BEGIN
    SET NOCOUNT ON;
    
    IF @RequestingUserRole NOT IN ('Admin', 'Instructor')
    BEGIN
        SELECT 'Access denied: Only instructors can enter grades' AS ErrorMessage;
        RETURN;
    END
    
    IF @RequestingUserClearance < 3
    BEGIN
        SELECT 'MLS Violation: Insufficient clearance level' AS ErrorMessage;
        RETURN;
    END
    
    DECLARE @EncryptedGrade VARBINARY(256);
    OPEN SYMMETRIC KEY SRMSSymmetricKey DECRYPTION BY CERTIFICATE SRMSCertificate;
    SET @EncryptedGrade = EncryptByKey(Key_GUID('SRMSSymmetricKey'), CONVERT(NVARCHAR(10), @GradeValue));
    CLOSE SYMMETRIC KEY SRMSSymmetricKey;
    
    INSERT INTO GRADES (StudentID, CourseID, EncryptedGradeValue, EnteredByInstructorID)
    VALUES (@StudentID, @CourseID, @EncryptedGrade, @InstructorID);
    
    SELECT 'Grade entered successfully' AS Message;
END;
GO

-- ====================================
-- 7-17. Rest of procedures (same as before)
-- ====================================
CREATE PROCEDURE usp_GetAttendance
    @RequestingUserID INT,
    @RequestingUserRole NVARCHAR(20),
    @RequestingUserClearance INT,
    @StudentIDFilter INT = NULL
AS
BEGIN
    SET NOCOUNT ON;
    
    IF @RequestingUserRole = 'Guest'
    BEGIN
        SELECT 'Access denied: Guests cannot view attendance' AS ErrorMessage;
        RETURN;
    END
    
    IF @RequestingUserRole = 'Student'
    BEGIN
        SELECT A.AttendanceID, C.CourseName,
               CASE WHEN A.Status = 1 THEN 'Present' ELSE 'Absent' END AS Status,
               A.DateRecorded
        FROM ATTENDANCE A
        INNER JOIN STUDENT S ON A.StudentID = S.StudentID
        INNER JOIN COURSE C ON A.CourseID = C.CourseID
        WHERE S.UserID = @RequestingUserID;
        RETURN;
    END
    
    IF @RequestingUserRole IN ('Admin', 'Instructor', 'TA')
    BEGIN
        SELECT A.AttendanceID, S.FullName AS StudentName, C.CourseName,
               CASE WHEN A.Status = 1 THEN 'Present' ELSE 'Absent' END AS Status,
               A.DateRecorded, I.FullName AS RecordedBy
        FROM ATTENDANCE A
        INNER JOIN STUDENT S ON A.StudentID = S.StudentID
        INNER JOIN COURSE C ON A.CourseID = C.CourseID
        LEFT JOIN INSTRUCTOR I ON A.RecordedByInstructorID = I.InstructorID
        WHERE (@StudentIDFilter IS NULL OR A.StudentID = @StudentIDFilter);
        RETURN;
    END
    
    SELECT 'Access denied: Insufficient permissions' AS ErrorMessage;
END;
GO

CREATE PROCEDURE usp_InsertAttendance
    @StudentID INT,
    @CourseID INT,
    @Status BIT,
    @InstructorID INT,
    @RequestingUserRole NVARCHAR(20)
AS
BEGIN
    SET NOCOUNT ON;
    
    IF @RequestingUserRole NOT IN ('Admin', 'Instructor', 'TA')
    BEGIN
        SELECT 'Access denied: Only instructors and TAs can record attendance' AS ErrorMessage;
        RETURN;
    END
    
    INSERT INTO ATTENDANCE (StudentID, CourseID, Status, RecordedByInstructorID)
    VALUES (@StudentID, @CourseID, @Status, @InstructorID);
    
    SELECT 'Attendance recorded successfully' AS Message;
END;
GO

CREATE PROCEDURE usp_GetAverageGrades
    @CourseID INT,
    @RequestingUserRole NVARCHAR(20),
    @RequestingUserClearance INT
AS
BEGIN
    SET NOCOUNT ON;
    
    IF @RequestingUserRole NOT IN ('Admin', 'Instructor')
    BEGIN
        SELECT 'Access denied: Insufficient permissions' AS ErrorMessage;
        RETURN;
    END
    
    IF @RequestingUserClearance < 3
    BEGIN
        SELECT 'MLS Violation: Insufficient clearance' AS ErrorMessage;
        RETURN;
    END
    
    DECLARE @RecordCount INT;
    SELECT @RecordCount = COUNT(*) FROM GRADES WHERE CourseID = @CourseID;
    
    IF @RecordCount < 3
    BEGIN
        SELECT 'Inference Control: Insufficient data (minimum 3 records required)' AS ErrorMessage;
        RETURN;
    END
    
    OPEN SYMMETRIC KEY SRMSSymmetricKey DECRYPTION BY CERTIFICATE SRMSCertificate;
    
    SELECT C.CourseName, COUNT(*) AS StudentCount,
           AVG(CONVERT(DECIMAL(5,2), CONVERT(NVARCHAR(10), DecryptByKey(G.EncryptedGradeValue)))) AS AverageGrade,
           MAX(CONVERT(DECIMAL(5,2), CONVERT(NVARCHAR(10), DecryptByKey(G.EncryptedGradeValue)))) AS HighestGrade,
           MIN(CONVERT(DECIMAL(5,2), CONVERT(NVARCHAR(10), DecryptByKey(G.EncryptedGradeValue)))) AS LowestGrade
    FROM GRADES G
    INNER JOIN COURSE C ON G.CourseID = C.CourseID
    WHERE G.CourseID = @CourseID
    GROUP BY C.CourseName;
    
    CLOSE SYMMETRIC KEY SRMSSymmetricKey;
END;
GO

CREATE PROCEDURE usp_ExportData
    @DataType NVARCHAR(50),
    @RequestingUserClearance INT,
    @RequestingUserRole NVARCHAR(20)
AS
BEGIN
    SET NOCOUNT ON;
    DECLARE @DataClearanceRequired INT;
    
    IF @DataType = 'Grades' SET @DataClearanceRequired = 3;
    ELSE IF @DataType = 'Attendance' SET @DataClearanceRequired = 3;
    ELSE IF @DataType = 'Courses' SET @DataClearanceRequired = 1;
    ELSE
    BEGIN
        SELECT 'Invalid data type' AS ErrorMessage;
        RETURN;
    END
    
    IF @RequestingUserClearance < @DataClearanceRequired
    BEGIN
        SELECT 'Flow Control: Cannot export data higher than your clearance level' AS ErrorMessage;
        RETURN;
    END
    
    IF @DataClearanceRequired >= 3 AND @RequestingUserRole NOT IN ('Admin')
    BEGIN
        SELECT 'Flow Control: Exporting sensitive data is prohibited' AS ErrorMessage;
        RETURN;
    END
    
    SELECT 'Export permitted' AS Message;
END;
GO

CREATE PROCEDURE usp_SubmitRoleRequest
    @UserID INT,
    @RequestedRole NVARCHAR(20),
    @Reason NVARCHAR(500),
    @Comments NVARCHAR(MAX)
AS
BEGIN
    SET NOCOUNT ON;
    
    DECLARE @CurrentRole NVARCHAR(20);
    SELECT @CurrentRole = Role FROM USERS WHERE UserID = @UserID;
    
    IF @CurrentRole = @RequestedRole
    BEGIN
        SELECT 'Error: You already have this role' AS ErrorMessage;
        RETURN;
    END
    
    IF @CurrentRole = 'Admin'
    BEGIN
        SELECT 'Error: Admins cannot request role changes' AS ErrorMessage;
        RETURN;
    END
    
    IF @CurrentRole = 'Instructor'
    BEGIN
        SELECT 'Error: Instructors cannot request promotion' AS ErrorMessage;
        RETURN;
    END
    
    DECLARE @AllowedUpgrade BIT = 0;
    
    IF @CurrentRole = 'Student' AND @RequestedRole = 'TA'
        SET @AllowedUpgrade = 1;
    ELSE IF @CurrentRole = 'TA' AND @RequestedRole = 'Instructor'
        SET @AllowedUpgrade = 1;
    
    IF @AllowedUpgrade = 0
    BEGIN
        DECLARE @ErrorMsg NVARCHAR(500);
        IF @CurrentRole = 'Student'
            SET @ErrorMsg = 'Error: Students can only upgrade to TA';
        ELSE IF @CurrentRole = 'TA'
            SET @ErrorMsg = 'Error: TAs can only upgrade to Instructor';
        ELSE IF @CurrentRole = 'Guest'
            SET @ErrorMsg = 'Error: Guests cannot request role upgrade';
        ELSE
            SET @ErrorMsg = 'Error: Upgrade not allowed';
            
        SELECT @ErrorMsg AS ErrorMessage;
        RETURN;
    END
    
    INSERT INTO ROLE_REQUESTS (UserID, CurrentRole, RequestedRole, Reason, Comments)
    VALUES (@UserID, @CurrentRole, @RequestedRole, @Reason, @Comments);
    
    SELECT 'Role request submitted successfully - awaiting admin approval' AS Message, SCOPE_IDENTITY() AS RequestID;
END;
GO

CREATE PROCEDURE usp_GetPendingRoleRequests
    @RequestingUserRole NVARCHAR(20)
AS
BEGIN
    SET NOCOUNT ON;
    
    IF @RequestingUserRole != 'Admin'
    BEGIN
        SELECT 'Access denied: Admin privileges required' AS ErrorMessage;
        RETURN;
    END
    
    SELECT RR.RequestID, RR.UserID, U.Username, RR.CurrentRole, RR.RequestedRole,
           RR.Reason, RR.Comments, RR.RequestDate, RR.Status
    FROM ROLE_REQUESTS RR
    INNER JOIN USERS U ON RR.UserID = U.UserID
    WHERE RR.Status = 'Pending'
    ORDER BY RR.RequestDate DESC;
END;
GO

CREATE PROCEDURE usp_ProcessRoleRequest
    @RequestID INT,
    @Action NVARCHAR(20),
    @AdminUserID INT,
    @RequestingUserRole NVARCHAR(20)
AS
BEGIN
    SET NOCOUNT ON;
    BEGIN TRANSACTION;
    BEGIN TRY
        IF @RequestingUserRole != 'Admin'
        BEGIN
            SELECT 'Access denied: Admin privileges required' AS ErrorMessage;
            ROLLBACK TRANSACTION;
            RETURN;
        END
        
        IF @Action NOT IN ('Approve', 'Deny')
        BEGIN
            SELECT 'Invalid action - must be Approve or Deny' AS ErrorMessage;
            ROLLBACK TRANSACTION;
            RETURN;
        END
        
        DECLARE @UserID INT, @RequestedRole NVARCHAR(20), @CurrentStatus NVARCHAR(20), @CurrentRole NVARCHAR(20);
        
        SELECT @UserID = UserID, @RequestedRole = RequestedRole, @CurrentStatus = Status, @CurrentRole = CurrentRole
        FROM ROLE_REQUESTS WHERE RequestID = @RequestID;
        
        IF @UserID IS NULL
        BEGIN
            SELECT 'Error: Request not found' AS ErrorMessage;
            ROLLBACK TRANSACTION;
            RETURN;
        END
        
        IF @CurrentStatus != 'Pending'
        BEGIN
            SELECT 'Error: This request has already been processed' AS ErrorMessage;
            ROLLBACK TRANSACTION;
            RETURN;
        END
        
        IF @Action = 'Approve'
        BEGIN
            DECLARE @NewClearance INT;
            SET @NewClearance = CASE 
                WHEN @RequestedRole = 'Instructor' THEN 3
                WHEN @RequestedRole = 'TA' THEN 2
                ELSE 2
            END;
            
            UPDATE USERS
            SET Role = @RequestedRole, ClearanceLevel = @NewClearance
            WHERE UserID = @UserID;
            
            DECLARE @Username NVARCHAR(50), @ExistingFullName NVARCHAR(100), @ExistingEmail NVARCHAR(100);
            SELECT @Username = Username FROM USERS WHERE UserID = @UserID;
            
            IF @RequestedRole = 'TA'
            BEGIN
                SELECT @ExistingFullName = FullName, @ExistingEmail = Email
                FROM STUDENT WHERE UserID = @UserID;
                
                IF @ExistingFullName IS NULL
                BEGIN
                    SET @ExistingFullName = @Username;
                    SET @ExistingEmail = @Username + '@university.edu';
                END
                
                IF NOT EXISTS (SELECT 1 FROM TA WHERE UserID = @UserID)
                BEGIN
                    INSERT INTO TA (FullName, Email, ClearanceLevel, UserID)
                    VALUES (@ExistingFullName, @ExistingEmail, 2, @UserID);
                END
            END
            
            IF @RequestedRole = 'Instructor'
            BEGIN
                SELECT @ExistingFullName = FullName, @ExistingEmail = Email
                FROM TA WHERE UserID = @UserID;
                
                IF @ExistingFullName IS NULL
                BEGIN
                    SELECT @ExistingFullName = FullName, @ExistingEmail = Email
                    FROM STUDENT WHERE UserID = @UserID;
                END
                
                IF @ExistingFullName IS NULL
                BEGIN
                    SET @ExistingFullName = @Username;
                    SET @ExistingEmail = @Username + '@university.edu';
                END
                
                IF NOT EXISTS (SELECT 1 FROM INSTRUCTOR WHERE UserID = @UserID)
                BEGIN
                    INSERT INTO INSTRUCTOR (FullName, Email, ClearanceLevel, UserID)
                    VALUES (@ExistingFullName, @ExistingEmail, 3, @UserID);
                END
            END
            
            UPDATE ROLE_REQUESTS
            SET Status = 'Approved', ProcessedDate = GETDATE(), ProcessedByAdminID = @AdminUserID
            WHERE RequestID = @RequestID;
            
            SELECT 'Request approved successfully' AS Message, @UserID AS UserID, @RequestedRole AS NewRole;
        END
        ELSE
        BEGIN
            UPDATE ROLE_REQUESTS
            SET Status = 'Denied', ProcessedDate = GETDATE(), ProcessedByAdminID = @AdminUserID
            WHERE RequestID = @RequestID;
            
            SELECT 'Request denied' AS Message;
        END
        
        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        ROLLBACK TRANSACTION;
        SELECT ERROR_MESSAGE() AS ErrorMessage;
    END CATCH
END;
GO

CREATE PROCEDURE usp_GetAllUsers
    @RequestingUserRole NVARCHAR(20)
AS
BEGIN
    SET NOCOUNT ON;
    
    IF @RequestingUserRole != 'Admin'
    BEGIN
        SELECT 'Access denied: Admin privileges required' AS ErrorMessage;
        RETURN;
    END
    
    SELECT UserID, Username, Role, ClearanceLevel, IsActive, CreatedDate
    FROM USERS
    ORDER BY CreatedDate DESC;
END;
GO

CREATE PROCEDURE usp_UpdateUserRole
    @UserID INT,
    @NewRole NVARCHAR(20),
    @NewClearanceLevel INT,
    @RequestingUserRole NVARCHAR(20)
AS
BEGIN
    SET NOCOUNT ON;
    
    IF @RequestingUserRole != 'Admin'
    BEGIN
        SELECT 'Access denied: Admin privileges required' AS ErrorMessage;
        RETURN;
    END
    
    UPDATE USERS
    SET Role = @NewRole, ClearanceLevel = @NewClearanceLevel
    WHERE UserID = @UserID;
    
    SELECT 'Role updated successfully' AS Message;
END;
GO

CREATE PROCEDURE usp_GetPublicCourseInfo
AS
BEGIN
    SET NOCOUNT ON;
    SELECT CourseID, CourseName, PublicInfo FROM COURSE;
END;
GO

CREATE PROCEDURE usp_GetInstructorID
    @UserID INT
AS
BEGIN
    SET NOCOUNT ON;
    SELECT InstructorID FROM INSTRUCTOR WHERE UserID = @UserID;
END;
GO

CREATE PROCEDURE usp_GetStudentByID
    @StudentID INT
AS
BEGIN
    SET NOCOUNT ON;
    SELECT StudentID, FullName FROM STUDENT WHERE StudentID = @StudentID;
END;
GO

CREATE PROCEDURE usp_GetCourseByID
    @CourseID INT
AS
BEGIN
    SET NOCOUNT ON;
    SELECT CourseID, CourseName FROM COURSE WHERE CourseID = @CourseID;
END;
GO

CREATE PROCEDURE usp_EncryptData
    @PlainText NVARCHAR(MAX),
    @EncryptedData VARBINARY(256) OUTPUT
AS
BEGIN
    SET NOCOUNT ON;
    OPEN SYMMETRIC KEY SRMSSymmetricKey DECRYPTION BY CERTIFICATE SRMSCertificate;
    SET @EncryptedData = EncryptByKey(Key_GUID('SRMSSymmetricKey'), @PlainText);
    CLOSE SYMMETRIC KEY SRMSSymmetricKey;
END;
GO

CREATE PROCEDURE usp_DecryptData
    @EncryptedData VARBINARY(256),
    @PlainText NVARCHAR(MAX) OUTPUT
AS
BEGIN
    SET NOCOUNT ON;
    OPEN SYMMETRIC KEY SRMSSymmetricKey DECRYPTION BY CERTIFICATE SRMSCertificate;
    SET @PlainText = CONVERT(NVARCHAR(MAX), DecryptByKey(@EncryptedData));
    CLOSE SYMMETRIC KEY SRMSSymmetricKey;
END;
GO

PRINT '✓ All stored procedures created successfully';
GO

/*
================================================================================
TEST DATA
================================================================================
*/

PRINT 'Inserting test data...';
GO

-- Users
EXEC usp_RegisterUser @Username = 'admin', @Password = 'Admin123!', @Role = 'Admin';
EXEC usp_RegisterUser @Username = 'dr.smith', @Password = 'Instructor123!', @Role = 'Instructor';
EXEC usp_RegisterUser @Username = 'prof.johnson', @Password = 'Instructor123!', @Role = 'Instructor';
EXEC usp_RegisterUser @Username = 'ta.mike', @Password = 'TA123!', @Role = 'TA';
EXEC usp_RegisterUser @Username = 'john.doe', @Password = 'Student123!', @Role = 'Student';
EXEC usp_RegisterUser @Username = 'jane.smith', @Password = 'Student123!', @Role = 'Student';
EXEC usp_RegisterUser @Username = 'bob.wilson', @Password = 'Student123!', @Role = 'Student';
EXEC usp_RegisterUser @Username = 'alice.brown', @Password = 'Student123!', @Role = 'Student';
EXEC usp_RegisterUser @Username = 'charlie.davis', @Password = 'Student123!', @Role = 'Student';
EXEC usp_RegisterUser @Username = 'guest', @Password = 'Guest123!', @Role = 'Guest';
GO

-- Instructors
INSERT INTO INSTRUCTOR (FullName, Email, ClearanceLevel, UserID)
VALUES 
    ('Dr. Robert Smith', 'robert.smith@university.edu', 3, 2),
    ('Prof. Emily Johnson', 'emily.johnson@university.edu', 3, 3);
GO

-- Students
OPEN SYMMETRIC KEY SRMSSymmetricKey DECRYPTION BY CERTIFICATE SRMSCertificate;
DECLARE @EncStuID VARBINARY(256), @EncPhone VARBINARY(256);

SET @EncStuID = EncryptByKey(Key_GUID('SRMSSymmetricKey'), 'STU001');
SET @EncPhone = EncryptByKey(Key_GUID('SRMSSymmetricKey'), '555-0101');
INSERT INTO STUDENT VALUES (@EncStuID, 'John Doe', 'john.doe@student.edu', @EncPhone, '2002-05-15', 'Computer Science', 2, 5);

SET @EncStuID = EncryptByKey(Key_GUID('SRMSSymmetricKey'), 'STU002');
SET @EncPhone = EncryptByKey(Key_GUID('SRMSSymmetricKey'), '555-0102');
INSERT INTO STUDENT VALUES (@EncStuID, 'Jane Smith', 'jane.smith@student.edu', @EncPhone, '2001-08-22', 'Computer Science', 2, 6);

SET @EncStuID = EncryptByKey(Key_GUID('SRMSSymmetricKey'), 'STU003');
SET @EncPhone = EncryptByKey(Key_GUID('SRMSSymmetricKey'), '555-0103');
INSERT INTO STUDENT VALUES (@EncStuID, 'Bob Wilson', 'bob.wilson@student.edu', @EncPhone, '2002-11-30', 'Mathematics', 2, 7);

SET @EncStuID = EncryptByKey(Key_GUID('SRMSSymmetricKey'), 'STU004');
SET @EncPhone = EncryptByKey(Key_GUID('SRMSSymmetricKey'), '555-0104');
INSERT INTO STUDENT VALUES (@EncStuID, 'Alice Brown', 'alice.brown@student.edu', @EncPhone, '2003-03-18', 'Physics', 2, 8);

SET @EncStuID = EncryptByKey(Key_GUID('SRMSSymmetricKey'), 'STU005');
SET @EncPhone = EncryptByKey(Key_GUID('SRMSSymmetricKey'), '555-0105');
INSERT INTO STUDENT VALUES (@EncStuID, 'Charlie Davis', 'charlie.davis@student.edu', @EncPhone, '2002-07-25', 'Computer Science', 2, 9);

CLOSE SYMMETRIC KEY SRMSSymmetricKey;
GO

-- Courses
INSERT INTO COURSE (CourseName, Description, PublicInfo, ClearanceLevel)
VALUES 
    ('Database Security', 'Advanced topics in database security', 'Learn how to secure databases', 1),
    ('Operating Systems', 'Study of operating system concepts', 'Core course in computer science', 1),
    ('Network Security', 'Comprehensive study of network security', 'Discover fundamentals of cybersecurity', 1),
    ('Artificial Intelligence', 'Introduction to artificial intelligence', 'Explore the basics of AI', 1),
    ('Software Engineering', 'Software development methodologies', 'Learn professional development practices', 1);
GO

-- Grades
OPEN SYMMETRIC KEY SRMSSymmetricKey DECRYPTION BY CERTIFICATE SRMSCertificate;
DECLARE @EncGrade VARBINARY(256);

SET @EncGrade = EncryptByKey(Key_GUID('SRMSSymmetricKey'), '95.50');
INSERT INTO GRADES VALUES (1, 1, @EncGrade, GETDATE(), 1, 3);
SET @EncGrade = EncryptByKey(Key_GUID('SRMSSymmetricKey'), '88.75');
INSERT INTO GRADES VALUES (2, 1, @EncGrade, GETDATE(), 1, 3);
SET @EncGrade = EncryptByKey(Key_GUID('SRMSSymmetricKey'), '92.00');
INSERT INTO GRADES VALUES (3, 1, @EncGrade, GETDATE(), 1, 3);
SET @EncGrade = EncryptByKey(Key_GUID('SRMSSymmetricKey'), '87.25');
INSERT INTO GRADES VALUES (4, 1, @EncGrade, GETDATE(), 1, 3);
SET @EncGrade = EncryptByKey(Key_GUID('SRMSSymmetricKey'), '91.50');
INSERT INTO GRADES VALUES (5, 1, @EncGrade, GETDATE(), 1, 3);

SET @EncGrade = EncryptByKey(Key_GUID('SRMSSymmetricKey'), '85.00');
INSERT INTO GRADES VALUES (1, 2, @EncGrade, GETDATE(), 2, 3);
SET @EncGrade = EncryptByKey(Key_GUID('SRMSSymmetricKey'), '90.50');
INSERT INTO GRADES VALUES (2, 2, @EncGrade, GETDATE(), 2, 3);
SET @EncGrade = EncryptByKey(Key_GUID('SRMSSymmetricKey'), '78.75');
INSERT INTO GRADES VALUES (3, 2, @EncGrade, GETDATE(), 2, 3);

SET @EncGrade = EncryptByKey(Key_GUID('SRMSSymmetricKey'), '94.00');
INSERT INTO GRADES VALUES (1, 3, @EncGrade, GETDATE(), 1, 3);
SET @EncGrade = EncryptByKey(Key_GUID('SRMSSymmetricKey'), '89.50');
INSERT INTO GRADES VALUES (2, 3, @EncGrade, GETDATE(), 1, 3);

CLOSE SYMMETRIC KEY SRMSSymmetricKey;
GO

-- Attendance
INSERT INTO ATTENDANCE (StudentID, CourseID, Status, RecordedByInstructorID, ClearanceLevel)
VALUES 
    (1, 1, 1, 1, 3), (2, 1, 1, 1, 3), (3, 1, 0, 1, 3), (4, 1, 1, 1, 3), (5, 1, 1, 1, 3),
    (1, 1, 1, 1, 3), (2, 1, 1, 1, 3), (3, 1, 1, 1, 3), (4, 1, 0, 1, 3), (5, 1, 1, 1, 3),
    (1, 2, 1, 2, 3), (2, 2, 1, 2, 3), (3, 2, 1, 2, 3);
GO

-- Role Request
EXEC usp_SubmitRoleRequest
    @UserID = 5,
    @RequestedRole = 'TA',
    @Reason = 'Completed all courses with high grades and wish to assist in teaching',
    @Comments = 'I have 2 years of programming experience and excellent communication skills';
GO

/*
================================================================================
FINAL VERIFICATION
================================================================================
*/

PRINT '';
PRINT '========================================';
PRINT '✓ DATABASE SETUP COMPLETE!';
PRINT '========================================';
PRINT '';

SELECT Role, COUNT(*) AS UserCount, AVG(ClearanceLevel) AS AvgClearance
FROM USERS
GROUP BY Role
ORDER BY 
    CASE Role
        WHEN 'Admin' THEN 1
        WHEN 'Instructor' THEN 2
        WHEN 'TA' THEN 3
        WHEN 'Student' THEN 4
        WHEN 'Guest' THEN 5
    END;

PRINT '';
PRINT '========================================';
PRINT 'TEST CREDENTIALS:';
PRINT '========================================';
PRINT 'Admin:      admin / Admin123!';
PRINT 'Instructor: dr.smith / Instructor123!';
PRINT 'TA:         ta.mike / TA123!';
PRINT 'Student:    john.doe / Student123!';
PRINT 'Guest:      guest / Guest123!';
PRINT '========================================';
PRINT '';
PRINT '✓ All tables created';
PRINT '✓ All procedures created';
PRINT '✓ Test data inserted';
PRINT '✓ Encryption configured (AES-256)';
PRINT '✓ Security policies enforced';
PRINT '✓ Guest table fully integrated';
PRINT '✓ TA auto-creation on registration';
PRINT '';
PRINT 'Database is ready for use!';
PRINT '========================================';
GO

-- Verification Queries
PRINT 'Verification: Checking all role tables...';
SELECT 'TA Table' AS TableName, COUNT(*) AS RecordCount FROM TA
UNION ALL
SELECT 'Guest Table', COUNT(*) FROM GUEST
UNION ALL
SELECT 'Student Table', COUNT(*) FROM STUDENT
UNION ALL
SELECT 'Instructor Table', COUNT(*) FROM INSTRUCTOR;
GO



select * from USERS
select * from TA
select * from GUEST
select * from STUDENT
select * from INSTRUCTOR




/*
================================================================================
AUTOMATIC ROLE SYNCHRONIZATION TRIGGERS
تطبيق تلقائي فوري لأي تغيير في الأدوار على الجداول المرتبطة
================================================================================
*/

USE SecureSRMS;
GO

PRINT '';
PRINT '========================================';
PRINT 'Creating Role Synchronization Triggers...';
PRINT '========================================';
GO

/*
================================================================================
TRIGGER 1: على جدول USERS - التعامل مع تعديل الـ Role مباشرة
================================================================================
*/
CREATE TRIGGER trg_Users_RoleUpdate
ON USERS
AFTER UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    
    -- التحقق من وجود تغيير في الـ Role
    IF UPDATE(Role)
    BEGIN
        DECLARE @UserID INT, @OldRole NVARCHAR(20), @NewRole NVARCHAR(20);
        DECLARE @Username NVARCHAR(50), @FullName NVARCHAR(100), @Email NVARCHAR(100);
        
        -- قراءة التغييرات
        SELECT 
            @UserID = i.UserID,
            @OldRole = d.Role,
            @NewRole = i.Role,
            @Username = i.Username
        FROM inserted i
        INNER JOIN deleted d ON i.UserID = d.UserID
        WHERE i.Role <> d.Role;
        
        -- إذا في تغيير حصل
        IF @UserID IS NOT NULL
        BEGIN
            PRINT '▶ Role change detected: ' + @OldRole + ' → ' + @NewRole + ' (UserID: ' + CAST(@UserID AS NVARCHAR) + ')';
            
            -- جلب البيانات الموجودة من أي جدول
            SELECT @FullName = FullName, @Email = Email FROM STUDENT WHERE UserID = @UserID;
            IF @FullName IS NULL
                SELECT @FullName = FullName, @Email = Email FROM TA WHERE UserID = @UserID;
            IF @FullName IS NULL
                SELECT @FullName = FullName, @Email = Email FROM INSTRUCTOR WHERE UserID = @UserID;
            IF @FullName IS NULL
                SELECT @FullName = FullName, @Email = Email FROM GUEST WHERE UserID = @UserID;
            
            -- إذا مافيش بيانات، استخدم الـ Username
            IF @FullName IS NULL
            BEGIN
                SET @FullName = @Username;
                SET @Email = @Username + '@university.edu';
            END
            
            -- ═══════════════════════════════════════
            -- الترقية لـ TA
            -- ═══════════════════════════════════════
            IF @NewRole = 'TA'
            BEGIN
                IF NOT EXISTS (SELECT 1 FROM TA WHERE UserID = @UserID)
                BEGIN
                    INSERT INTO TA (FullName, Email, ClearanceLevel, UserID)
                    VALUES (@FullName, @Email, 2, @UserID);
                    PRINT '  ✓ TA record created';
                    
                    -- حذف السجلات القديمة من الجداول الأخرى
                    DELETE FROM STUDENT WHERE UserID = @UserID;
                    DELETE FROM GUEST WHERE UserID = @UserID;
                    DELETE FROM INSTRUCTOR WHERE UserID = @UserID;
                    PRINT '  ✓ Old role records cleaned up';
                END
                ELSE
                BEGIN
                    PRINT '  ℹ TA record already exists';
                END
            END
            
            -- ═══════════════════════════════════════
            -- الترقية لـ Instructor
            -- ═══════════════════════════════════════
            ELSE IF @NewRole = 'Instructor'
            BEGIN
                IF NOT EXISTS (SELECT 1 FROM INSTRUCTOR WHERE UserID = @UserID)
                BEGIN
                    INSERT INTO INSTRUCTOR (FullName, Email, ClearanceLevel, UserID)
                    VALUES (@FullName, @Email, 3, @UserID);
                    PRINT '  ✓ Instructor record created';
                    
                    -- حذف السجلات القديمة من الجداول الأخرى
                    DELETE FROM STUDENT WHERE UserID = @UserID;
                    DELETE FROM TA WHERE UserID = @UserID;
                    DELETE FROM GUEST WHERE UserID = @UserID;
                    PRINT '  ✓ Old role records cleaned up';
                END
                ELSE
                BEGIN
                    PRINT '  ℹ Instructor record already exists';
                END
            END
            
            -- ═══════════════════════════════════════
            -- التغيير لـ Student
            -- ═══════════════════════════════════════
            ELSE IF @NewRole = 'Student'
            BEGIN
                IF NOT EXISTS (SELECT 1 FROM STUDENT WHERE UserID = @UserID)
                BEGIN
                    DECLARE @EncryptedStudentID VARBINARY(256);
                    DECLARE @EncryptedPhone VARBINARY(256);
                    
                    OPEN SYMMETRIC KEY SRMSSymmetricKey DECRYPTION BY CERTIFICATE SRMSCertificate;
                    SET @EncryptedStudentID = EncryptByKey(Key_GUID('SRMSSymmetricKey'), 'STU' + CAST(@UserID AS NVARCHAR));
                    SET @EncryptedPhone = EncryptByKey(Key_GUID('SRMSSymmetricKey'), '000-0000');
                    CLOSE SYMMETRIC KEY SRMSSymmetricKey;
                    
                    INSERT INTO STUDENT (EncryptedStudentID, FullName, Email, EncryptedPhone, Department, ClearanceLevel, UserID)
                    VALUES (@EncryptedStudentID, @FullName, @Email, @EncryptedPhone, 'General', 2, @UserID);
                    PRINT '  ✓ Student record created';
                    
                    -- حذف السجلات القديمة من الجداول الأخرى
                    DELETE FROM TA WHERE UserID = @UserID;
                    DELETE FROM INSTRUCTOR WHERE UserID = @UserID;
                    DELETE FROM GUEST WHERE UserID = @UserID;
                    PRINT '  ✓ Old role records cleaned up';
                END
                ELSE
                BEGIN
                    PRINT '  ℹ Student record already exists';
                END
            END
            
            -- ═══════════════════════════════════════
            -- التغيير لـ Guest
            -- ═══════════════════════════════════════
            ELSE IF @NewRole = 'Guest'
            BEGIN
                IF NOT EXISTS (SELECT 1 FROM GUEST WHERE UserID = @UserID)
                BEGIN
                    INSERT INTO GUEST (FullName, Email, ClearanceLevel, UserID)
                    VALUES (@FullName, @Email + '.guest', 1, @UserID);
                    PRINT '  ✓ Guest record created';
                    
                    -- حذف السجلات القديمة من الجداول الأخرى
                    DELETE FROM STUDENT WHERE UserID = @UserID;
                    DELETE FROM TA WHERE UserID = @UserID;
                    DELETE FROM INSTRUCTOR WHERE UserID = @UserID;
                    PRINT '  ✓ Old role records cleaned up';
                END
                ELSE
                BEGIN
                    PRINT '  ℹ Guest record already exists';
                END
            END
            
            PRINT '  ✓ Role synchronization completed';
        END
    END
END;
GO

/*
================================================================================
TRIGGER 2: على جدول ROLE_REQUESTS - عند الموافقة على الطلب
================================================================================
*/
CREATE TRIGGER trg_RoleRequests_StatusUpdate
ON ROLE_REQUESTS
AFTER UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    
    -- التحقق من تغيير الـ Status إلى Approved
    IF UPDATE(Status)
    BEGIN
        DECLARE @RequestID INT, @UserID INT, @RequestedRole NVARCHAR(20);
        DECLARE @NewStatus NVARCHAR(20), @OldStatus NVARCHAR(20);
        DECLARE @Username NVARCHAR(50), @ExistingFullName NVARCHAR(100), @ExistingEmail NVARCHAR(100);
        
        SELECT 
            @RequestID = i.RequestID,
            @UserID = i.UserID,
            @RequestedRole = i.RequestedRole,
            @NewStatus = i.Status,
            @OldStatus = d.Status
        FROM inserted i
        INNER JOIN deleted d ON i.RequestID = d.RequestID
        WHERE i.Status = 'Approved' AND d.Status = 'Pending';
        
        IF @RequestID IS NOT NULL
        BEGIN
            PRINT '▶ Role request approved: RequestID ' + CAST(@RequestID AS NVARCHAR);
            PRINT '  User will be upgraded to: ' + @RequestedRole;
            
            -- جلب Username
            SELECT @Username = Username FROM USERS WHERE UserID = @UserID;
            
            -- جلب البيانات الحالية
            SELECT @ExistingFullName = FullName, @ExistingEmail = Email
            FROM STUDENT WHERE UserID = @UserID;
            
            IF @ExistingFullName IS NULL
                SELECT @ExistingFullName = FullName, @ExistingEmail = Email
                FROM TA WHERE UserID = @UserID;
            
            IF @ExistingFullName IS NULL
                SELECT @ExistingFullName = FullName, @ExistingEmail = Email
                FROM GUEST WHERE UserID = @UserID;
            
            IF @ExistingFullName IS NULL
            BEGIN
                SET @ExistingFullName = @Username;
                SET @ExistingEmail = @Username + '@university.edu';
            END
            
            -- تحديث الـ Role في جدول USERS (سيقوم بتفعيل Trigger الأول تلقائياً)
            DECLARE @NewClearance INT;
            SET @NewClearance = CASE 
                WHEN @RequestedRole = 'Instructor' THEN 3
                WHEN @RequestedRole = 'TA' THEN 2
                ELSE 2
            END;
            
            UPDATE USERS
            SET Role = @RequestedRole, ClearanceLevel = @NewClearance
            WHERE UserID = @UserID;
            
            PRINT '  ✓ User role updated in USERS table';
            PRINT '  ✓ Cascade trigger will create necessary records';
        END
    END
END;
GO

/*
================================================================================
TRIGGER 3: تحديث تلقائي للـ ClearanceLevel عند تغيير الـ Role
================================================================================
*/
CREATE TRIGGER trg_Users_AutoClearanceUpdate
ON USERS
AFTER UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    
    -- تحديث تلقائي للـ Clearance بناءً على الـ Role الجديد
    IF UPDATE(Role) AND NOT UPDATE(ClearanceLevel)
    BEGIN
        UPDATE U
        SET ClearanceLevel = CASE 
            WHEN i.Role = 'Admin' THEN 4
            WHEN i.Role = 'Instructor' THEN 3
            WHEN i.Role = 'TA' THEN 2
            WHEN i.Role = 'Student' THEN 2
            WHEN i.Role = 'Guest' THEN 1
            ELSE 1
        END
        FROM USERS U
        INNER JOIN inserted i ON U.UserID = i.UserID
        WHERE U.ClearanceLevel <> CASE 
            WHEN i.Role = 'Admin' THEN 4
            WHEN i.Role = 'Instructor' THEN 3
            WHEN i.Role = 'TA' THEN 2
            WHEN i.Role = 'Student' THEN 2
            WHEN i.Role = 'Guest' THEN 1
            ELSE 1
        END;
        
        IF @@ROWCOUNT > 0
            PRINT '  ✓ Clearance level auto-updated based on new role';
    END
END;
GO

/*
================================================================================
TRIGGER 4: منع حذف المستخدمين النشطين من جدول USERS
================================================================================
*/
CREATE TRIGGER trg_PreventActiveUserDeletion
ON USERS
INSTEAD OF DELETE
AS
BEGIN
    SET NOCOUNT ON;
    
    DECLARE @UserID INT, @Username NVARCHAR(50), @IsActive BIT;
    
    SELECT @UserID = UserID, @Username = Username, @IsActive = IsActive 
    FROM deleted;
    
    IF @IsActive = 1
    BEGIN
        RAISERROR ('Cannot delete active user. Please deactivate user first (set IsActive = 0).', 16, 1);
        ROLLBACK TRANSACTION;
        RETURN;
    END
    ELSE
    BEGIN
        -- حذف آمن للمستخدم الغير نشط
        -- الـ CASCADE سيحذف كل السجلات المرتبطة تلقائياً
        DELETE FROM USERS WHERE UserID = @UserID;
        PRINT '  ✓ Inactive user and all related records deleted';
    END
END;
GO

PRINT '';
PRINT '========================================';
PRINT '✓ All Triggers Created Successfully!';
PRINT '========================================';
PRINT '';
PRINT 'Active Triggers:';
PRINT '  1. trg_Users_RoleUpdate';
PRINT '     → Auto-creates role records on USERS.Role change';
PRINT '';
PRINT '  2. trg_RoleRequests_StatusUpdate';
PRINT '     → Triggers role update when request approved';
PRINT '';
PRINT '  3. trg_Users_AutoClearanceUpdate';
PRINT '     → Auto-adjusts clearance level';
PRINT '';
PRINT '  4. trg_PreventActiveUserDeletion';
PRINT '     → Protects active users from accidental deletion';
PRINT '';
PRINT '========================================';
GO

/*
================================================================================
اختبار الـ Triggers
================================================================================
*/

PRINT '';
PRINT '========================================';
PRINT 'TESTING TRIGGERS...';
PRINT '========================================';
PRINT '';

-- Test 1: تعديل Role مباشرة من Admin
PRINT '--- Test 1: Direct Role Change by Admin ---';
UPDATE USERS 
SET Role = 'TA' 
WHERE Username = 'bob.wilson';

-- التحقق
SELECT U.Username, U.Role, U.ClearanceLevel, 
       CASE WHEN T.TAID IS NOT NULL THEN 'YES' ELSE 'NO' END AS HasTARecord
FROM USERS U
LEFT JOIN TA T ON U.UserID = T.UserID
WHERE U.Username = 'bob.wilson';

PRINT '';
PRINT '--- Test 2: Role Request Approval ---';
-- إنشاء طلب جديد
EXEC usp_SubmitRoleRequest
    @UserID = 6,
    @RequestedRole = 'TA',
    @Reason = 'Testing trigger system',
    @Comments = 'Automated test';

-- الموافقة على الطلب
DECLARE @TestRequestID INT;
SELECT @TestRequestID = MAX(RequestID) FROM ROLE_REQUESTS;

EXEC usp_ProcessRoleRequest
    @RequestID = @TestRequestID,
    @Action = 'Approve',
    @AdminUserID = 1,
    @RequestingUserRole = 'Admin';

-- التحقق
SELECT U.Username, U.Role, U.ClearanceLevel,
       CASE WHEN T.TAID IS NOT NULL THEN 'YES' ELSE 'NO' END AS HasTARecord
FROM USERS U
LEFT JOIN TA T ON U.UserID = T.UserID
WHERE U.UserID = 6;

PRINT '';
PRINT '========================================';
PRINT '✓ Trigger Tests Completed!';
PRINT '========================================';
GO

select * from USERS

select * from STUDENT

select * from TA