"""
================================================================================
session_manager.py
Purpose: Singleton class to manage current user session
Stores: UserID, Username, Role, ClearanceLevel
================================================================================
"""

from typing import Optional


class SessionManager:
    """
    Singleton class to store and manage the currently logged-in user's session.
    All stored procedure calls should use values from this class.
    """
    
    # Class variables (singleton pattern)
    _user_id: Optional[int] = None
    _username: Optional[str] = None
    _role: Optional[str] = None
    _clearance_level: Optional[int] = None
    _is_authenticated: bool = False
    
    @classmethod
    def initialize_session(cls, user_id: int, username: str, role: str, clearance_level: int):
        """
        Initialize session after successful login.
        
        Args:
            user_id: User's ID from database
            username: Username
            role: User's role (Admin, Instructor, Student, Guest, TA)
            clearance_level: User's clearance level (1-5)
        """
        cls._user_id = user_id
        cls._username = username
        cls._role = role
        cls._clearance_level = clearance_level
        cls._is_authenticated = True
    
    @classmethod
    def clear_session(cls):
        """Clear session data on logout."""
        cls._user_id = None
        cls._username = None
        cls._role = None
        cls._clearance_level = None
        cls._is_authenticated = False
    
    @classmethod
    def get_user_id(cls) -> Optional[int]:
        """Get current user ID."""
        return cls._user_id
    
    @classmethod
    def get_username(cls) -> Optional[str]:
        """Get current username."""
        return cls._username
    
    @classmethod
    def get_role(cls) -> Optional[str]:
        """Get current user role."""
        return cls._role
    
    @classmethod
    def get_clearance_level(cls) -> Optional[int]:
        """Get current user clearance level."""
        return cls._clearance_level
    
    @classmethod
    def is_authenticated(cls) -> bool:
        """Check if user is authenticated."""
        return cls._is_authenticated
    
    @classmethod
    def has_role(cls, *allowed_roles: str) -> bool:
        """
        Check if current user has one of the allowed roles.
        
        Args:
            *allowed_roles: Variable number of role names to check
        
        Returns:
            True if user's role is in allowed_roles, False otherwise
        """
        if not cls._is_authenticated:
            return False
        return cls._role in allowed_roles
    
    @classmethod
    def has_clearance(cls, required_clearance: int) -> bool:
        """
        Check if current user has sufficient clearance level.
        
        Args:
            required_clearance: Minimum clearance level required
        
        Returns:
            True if user's clearance >= required_clearance, False otherwise
        """
        if not cls._is_authenticated:
            return False
        if cls._clearance_level is None:
            return False
        return cls._clearance_level >= required_clearance

