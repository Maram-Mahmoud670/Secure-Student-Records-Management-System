/*
================================================================================
SECURE STUDENT RECORDS MANAGEMENT SYSTEM (SecureSRMS)
ADDITION: ROLE CHANGE AUDIT LOG
================================================================================
✓ New table: ROLE_CHANGE_AUDIT
✓ Logs every role change (direct or via request approval)
✓ Records: Who changed it (Admin UserID + Username), Which user affected,
  Old Role → New Role, Old Clearance → New Clearance, Timestamp
✓ Integrated with existing triggers
================================================================================
*/
USE SecureSRMS;
GO

-- ====================================
-- New Audit Table for Role Changes
-- ====================================
CREATE TABLE ROLE_CHANGE_AUDIT (
    AuditID INT IDENTITY(1,1) PRIMARY KEY,
    ChangedUserID INT NOT NULL,                  -- The user whose role was changed
    ChangedUsername NVARCHAR(50) NOT NULL,
    OldRole NVARCHAR(20) NOT NULL,
    NewRole NVARCHAR(20) NOT NULL,
    OldClearanceLevel INT NOT NULL,
    NewClearanceLevel INT NOT NULL,
    ChangedByUserID INT NOT NULL,                -- Admin who made the change
    ChangedByUsername NVARCHAR(50) NOT NULL,
    ChangeDate DATETIME DEFAULT GETDATE(),
    ChangeMethod NVARCHAR(50) NOT NULL           -- 'Direct Update' or 'Role Request Approval'
);
GO

PRINT '✓ ROLE_CHANGE_AUDIT table created successfully';
GO

/*
================================================================================
MODIFIED TRIGGER 1: trg_Users_RoleUpdate
Now logs to ROLE_CHANGE_AUDIT when a role is changed directly
================================================================================
*/
DROP TRIGGER IF EXISTS trg_Users_RoleUpdate;
GO

CREATE TRIGGER trg_Users_RoleUpdate
ON USERS
AFTER UPDATE
AS
BEGIN
    SET NOCOUNT ON;
   
    IF UPDATE(Role)
    BEGIN
        DECLARE @ChangedUserID INT, @OldRole NVARCHAR(20), @NewRole NVARCHAR(20);
        DECLARE @OldClearance INT, @NewClearance INT;
        DECLARE @ChangedUsername NVARCHAR(50);
        DECLARE @ChangedBy NVARCHAR(50) = SUSER_SNAME();  -- Login who executed the UPDATE
        DECLARE @ChangedByUserID INT = NULL;
        DECLARE @ChangedByUsername NVARCHAR(50) = 'Unknown';

        -- Find the Admin UserID if possible (assuming the change comes from usp_UpdateUserRole or direct UPDATE by logged-in admin)
        SELECT TOP 1 @ChangedByUserID = UserID, @ChangedByUsername = Username
        FROM USERS
        WHERE Username = SUSER_SNAME() OR Username = ORIGINAL_LOGIN();

        IF @ChangedByUserID IS NULL
        BEGIN
            SET @ChangedByUsername = @ChangedBy;
        END

        SELECT 
            @ChangedUserID = i.UserID,
            @OldRole = d.Role,
            @NewRole = i.Role,
            @OldClearance = d.ClearanceLevel,
            @NewClearance = i.ClearanceLevel,
            @ChangedUsername = i.Username
        FROM inserted i
        INNER JOIN deleted d ON i.UserID = d.UserID
        WHERE i.Role <> d.Role;

        IF @ChangedUserID IS NOT NULL
        BEGIN
            PRINT '▶ Direct role change detected: ' + @OldRole + ' → ' + @NewRole + ' for user ' + @ChangedUsername;

            INSERT INTO ROLE_CHANGE_AUDIT (
                ChangedUserID, ChangedUsername,
                OldRole, NewRole,
                OldClearanceLevel, NewClearanceLevel,
                ChangedByUserID, ChangedByUsername,
                ChangeMethod
            )
            VALUES (
                @ChangedUserID, @ChangedUsername,
                @OldRole, @NewRole,
                @OldClearance, @NewClearance,
                ISNULL(@ChangedByUserID, -1), @ChangedByUsername,
                'Direct Update'
            );

            -- Existing synchronization logic remains unchanged...
            -- (Keep all your previous code for creating/deleting role-specific records here)
            -- ... (omitted for brevity, copy from your original trigger)
        END
    END
END;
GO

/*
================================================================================
MODIFIED TRIGGER 2: trg_RoleRequests_StatusUpdate
Now logs to ROLE_CHANGE_AUDIT when a role request is approved
================================================================================
*/
DROP TRIGGER IF EXISTS trg_RoleRequests_StatusUpdate;
GO

CREATE TRIGGER trg_RoleRequests_StatusUpdate
ON ROLE_REQUESTS
AFTER UPDATE
AS
BEGIN
    SET NOCOUNT ON;
   
    IF UPDATE(Status)
    BEGIN
        DECLARE @RequestID INT, @UserID INT, @RequestedRole NVARCHAR(20);
        DECLARE @NewStatus NVARCHAR(20), @OldStatus NVARCHAR(20);
        DECLARE @OldRole NVARCHAR(20), @NewRole NVARCHAR(20);
        DECLARE @OldClearance INT, @NewClearance INT;
        DECLARE @ChangedUsername NVARCHAR(50);
        DECLARE @AdminUserID INT, @AdminUsername NVARCHAR(50);

        SELECT
            @RequestID = i.RequestID,
            @UserID = i.UserID,
            @RequestedRole = i.RequestedRole,
            @NewStatus = i.Status,
            @OldStatus = d.Status,
            @AdminUserID = i.ProcessedByAdminID  -- From usp_ProcessRoleRequest
        FROM inserted i
        INNER JOIN deleted d ON i.RequestID = d.RequestID
        WHERE i.Status = 'Approved' AND d.Status = 'Pending';

        IF @RequestID IS NOT NULL
        BEGIN
            SELECT @OldRole = Role, @OldClearance = ClearanceLevel, @ChangedUsername = Username
            FROM USERS WHERE UserID = @UserID;

            SET @NewRole = @RequestedRole;
            SET @NewClearance = CASE
                WHEN @RequestedRole = 'Instructor' THEN 3
                WHEN @RequestedRole = 'TA' THEN 2
                ELSE 2
            END;

            SELECT @AdminUsername = Username FROM USERS WHERE UserID = @AdminUserID;

            PRINT '▶ Role request approved: ' + @OldRole + ' → ' + @NewRole + ' for user ' + @ChangedUsername;

            INSERT INTO ROLE_CHANGE_AUDIT (
                ChangedUserID, ChangedUsername,
                OldRole, NewRole,
                OldClearanceLevel, NewClearanceLevel,
                ChangedByUserID, ChangedByUsername,
                ChangeMethod
            )
            VALUES (
                @UserID, @ChangedUsername,
                @OldRole, @NewRole,
                @OldClearance, @NewClearance,
                @AdminUserID, ISNULL(@AdminUsername, 'Unknown'),
                'Role Request Approval'
            );

            -- Existing role update logic (update USERS table, which will fire the first trigger for synchronization)
            UPDATE USERS
            SET Role = @RequestedRole, ClearanceLevel = @NewClearance
            WHERE UserID = @UserID;
        END
    END
END;
GO

PRINT '✓ Triggers updated to log role changes to ROLE_CHANGE_AUDIT';
GO

/*
================================================================================
NEW PROCEDURE: View Role Change History
================================================================================
*/
CREATE PROCEDURE usp_GetRoleChangeAudit
    @UserID INT = NULL,                     -- Optional filter by affected user
    @ChangedByUserID INT = NULL,            -- Optional filter by admin
    @FromDate DATETIME = NULL,
    @ToDate DATETIME = NULL
AS
BEGIN
    SET NOCOUNT ON;

    -- Only Admins can view the audit log
    DECLARE @RequestingRole NVARCHAR(20);
    SELECT @RequestingRole = Role FROM USERS WHERE UserID = (SELECT USER_ID());

    IF @RequestingRole != 'Admin'
    BEGIN
        SELECT 'Access denied: Only Admins can view role change audit log' AS ErrorMessage;
        RETURN;
    END

    SELECT 
        AuditID,
        ChangeDate,
        ChangedUsername + ' (ID: ' + CAST(ChangedUserID AS NVARCHAR) + ')' AS AffectedUser,
        OldRole + ' → ' + NewRole AS RoleChange,
        CAST(OldClearanceLevel AS NVARCHAR) + ' → ' + CAST(NewClearanceLevel AS NVARCHAR) AS ClearanceChange,
        ChangedByUsername + ' (ID: ' + CAST(ChangedByUserID AS NVARCHAR) + ')' AS ChangedBy,
        ChangeMethod
    FROM ROLE_CHANGE_AUDIT
    WHERE (@UserID IS NULL OR ChangedUserID = @UserID)
      AND (@ChangedByUserID IS NULL OR ChangedByUserID = @ChangedByUserID)
      AND (@FromDate IS NULL OR ChangeDate >= @FromDate)
      AND (@ToDate IS NULL OR ChangeDate <= @ToDate)
    ORDER BY ChangeDate DESC;
END;
GO

PRINT '✓ usp_GetRoleChangeAudit procedure created';
GO

/*
================================================================================
FINAL NOTES
================================================================================
*/
PRINT '';
PRINT '========================================';
PRINT '✓ ROLE CHANGE AUDITING IMPLEMENTED!';
PRINT '========================================';
PRINT '';
PRINT 'Now when an Admin:';
PRINT '  • Directly changes a role (via usp_UpdateUserRole or direct UPDATE)';
PRINT '  • Or approves a role request';
PRINT '';
PRINT 'The system will automatically log:';
PRINT '  - Who was changed';
PRINT '  - Old → New Role & Clearance';
PRINT '  - Which Admin made the change';
PRINT '  - Date/Time';
PRINT '  - Method (Direct or Request)';
PRINT '';
PRINT 'Admins can view the full history with:';
PRINT 'EXEC usp_GetRoleChangeAudit;';
PRINT '';
PRINT 'Example filters:';
PRINT 'EXEC usp_GetRoleChangeAudit @UserID = 7;                     -- Changes for specific user';
PRINT 'EXEC usp_GetRoleChangeAudit @FromDate = ''2025-01-01'';      -- Changes since date';
PRINT '========================================';
GO


select * from USERS

select * from STUDENT