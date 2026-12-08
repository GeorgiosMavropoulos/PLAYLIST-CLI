"""

This module defines security-related exceptions for account access control.
"""

class LockedAccountException(Exception):
    """Exception raised when a user attempts to log into an account that has been locked."""
    pass
