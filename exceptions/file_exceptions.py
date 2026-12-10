"""
This module defines exceptions related to file operations, such as attempts
to access files that do not exist on the filesystem.
"""

class FileDoesNotExistException(Exception):
    """Exception raised when a required file does not exist on disk."""
    pass


class InvalidFileTypeException(Exception):
    """Exception raised when the requested file does not have a valid suffix."""
    pass
