"""Custom exception classes for playlist management operations.

This module defines specific exceptions raised when handling playlist
lookups, creation, and playback or modification actions.

Classes:
    PlaylistNotFoundException: Raised when a requested playlist does not exist.
    DuplicatePlaylistException: Raised when attempting to create a playlist that already exists.
    EmptyPlaylistException: Raised when performing an operation that requires tracks on an empty playlist.
"""

class PlaylistNotFoundException(Exception):
    pass

class DuplicatePlaylistException(Exception):
    pass

class EmptyPlaylistException(Exception):
    pass