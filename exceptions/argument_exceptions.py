"""
Contains invalid input argument exceptions.

This module defines various custom exceptions for validating input arguments,
including checks for whitespaces, invalid types, and empty values.
"""

class ArgumentContainsWhiteSpacesException(Exception):
    """Exception raised when an argument unexpectedly contains whitespace characters."""
    pass

class InvalidTypeArgumentException(Exception):
    """Exception raised when an argument is of an invalid or unexpected data type."""
    pass

class EmptyArgumentException(Exception):
    """Exception raised when a required argument is empty or blank."""
    pass
