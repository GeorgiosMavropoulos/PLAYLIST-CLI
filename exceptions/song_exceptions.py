"""

This module defines exceptions related to song operations, such as when a song
cannot be found in a playlist or database.
"""

class SongNotFoundException(Exception):
    """Exception raised when a requested song cannot be found."""
    pass
