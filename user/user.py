"""
User class module.

Defines the User entity along with input validation and unique ID generation.
"""
import uuid
#import value exceptions module
from exceptions.argument_exceptions import ArgumentContainsWhiteSpacesException,InvalidTypeArgumentException,EmptyArgumentException
class User:
    """
    Represents a system user with validated credentials and a unique identifier.

    Attributes:
        username (str): The user's username.
        password (str): The user's password.
        user_id (uuid.UUID): A unique UUID identifier generated upon initialization.
        is_active (bool): Indicates whether the user account is active. Defaults to False.
    """
    username:str = ''
    password:str = ''
    user_id: str = ''
    is_logged_in: bool = False
    def __init__(self,username:str,password:str):
        """
        Represents a system user with validated credentials and a unique identifier.

        Args:
            username (str): The user's  username.

            password (str): The user's password.

            user_id (uuid.UUID): A unique UUID identifier generated upon initialization.

            is_active (bool): Indicates whether the user account is active. Defaults to False.

        Uses _validate_init_args to validate against falsed arguments
        
        """
        #validate against invalid argument inputs
        self._validate_init_args(username,password)

        self.username = username
        self.password = password

        self.user_id = self._generate_id()

    def _validate_init_args(self,*args:str)->None:
        """
        Validates a dynamic number of string arguments for presence, type, and whitespace constraints.

        Args:
            *args (str): Variable length argument list of strings to validate.

        Raises:
            EmptyArgumentException: If any argument is None.

            InvalidTypeArgumentException: If any argument is not an instance of str.

            ArgumentContainsWhiteSpacesException: If any argument is an empty string or contains whitespace characters.                        
        
        """

        for arg in args:
            if arg is None:                
                raise EmptyArgumentException('Username and password cannot be empty')

            if not isinstance(arg,str):
                            raise InvalidTypeArgumentException('Username and password must be a string')

            if not arg or any(char.isspace() for char in arg): #is space catches both ' ' and 'exa mple' (spaces in the middle)
                  raise ArgumentContainsWhiteSpacesException('Username and password cannot contain whitespaces')

            

            
    def _generate_id(self)->str:
        """
        Generates a unique version 1 UUID for the user.

        Returns:
            uuid.UUID: The generated unique user identifier, or None if generation fails.
        """
        id:str = ''
        try:
            id = uuid.uuid1()
        except Exception as e:
              print(f'An error occured. Cannot generate user id:{e}') 
        return id











    