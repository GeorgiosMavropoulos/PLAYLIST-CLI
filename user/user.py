"""
    User entity module.

    This module defines the `User` class, which represents an application user with
    system-defined credentials, authentication state tracking, and unique identifier
    generation.

    Classes:
        User: Represents an authenticated or unauthenticated user entity.
"""
import uuid
from typing import Final

class User:

    def __init__(self) -> None:
        """Initializes the hardcoded User instance with a unique ID and logged-out state."""
        self.user_id: uuid.UUID = self._generate_id()
        self.is_logged_in: bool = False
        
        #constants as required by the system
        self.username: Final[str] = 'user123'
        self.password: Final[str] = 'Givemetheykey123'



    def _generate_id(self) -> uuid.UUID:
        """Generates a unique version 1 UUID for the user."""
        id: str = ''
        try:
            id = uuid.uuid1()
        except Exception as e:
            print(f'An error occured. Cannot generate user id:{e}') 
            raise
        return id











    