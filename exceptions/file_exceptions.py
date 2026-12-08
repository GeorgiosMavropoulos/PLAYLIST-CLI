"""This module contains custom exceptions for file handling.

This module defines exceptions related to file operations, such as attempts
to access files that do not exist on the filesystem.
"""

class FileDoesNotExistException(Exception):
    """Exception raised when a required file does not exist on disk."""
    pass
