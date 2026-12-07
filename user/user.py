"""
User class module.

Defines the User entity along with hardcoded credentials and and unique ID generation.
"""
import uuid
from typing import Final

class User:
    # Constants as required by the system
    username: Final[str] = 'user123'
    password: Final[str] = 'Givemetheykey123'


    ##define __slots__ in order to protect the classes from sb who may create variables outside the class by mistate.
    ##additionally it does not require the class to create the __dict__ which consumes less space in memory
    __slots__ = ('username', 'password')


    def __init__(self) -> None:
        """Initializes the hardcoded User instance with a unique ID and logged-out state."""
        self.user_id: uuid.UUID = self._generate_id()
        self.is_logged_in: bool = False



    def _generate_id(self) -> uuid.UUID:
        """Generates a unique version 1 UUID for the user."""
        id: str = ''
        try:
            id = uuid.uuid1()
        except Exception as e:
            print(f'An error occured. Cannot generate user id:{e}') 
            raise
        return id











    