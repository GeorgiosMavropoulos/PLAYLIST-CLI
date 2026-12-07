"""
    Authentication module.

    The Authentication class is responsible for managing user login/logout,
    validating input credentials, tracking failed login attempts, and locking
    the user account after three failed attempts.

    Classes:
        Authentication: Handles credential verification, session state, and account locking.
"""
from user.user import User
from exceptions.locked_account_exception import LockedAccountException
from exceptions.argument_exceptions import (
    EmptyArgumentException,
    InvalidTypeArgumentException,
    ArgumentContainsWhiteSpacesException,
)
class Authentication:
    """Handles user authentication, failed login tracking, and account locking."""

    ##define __slots__ in order to protect the classes from sb who may create variables outside the class by mistate.
    ##additionally it does not require the class to create the __dict__ which consumes less space in memory
    __slots__ = ('user', 'login_counter', 'account_locked')

    def __init__(self):
        """Initializes Authentication with a User instance, login counter set to 0, and account unlocked."""
        self.user = User()  
        self.login_counter = 0
        self.account_locked= False

   

    def _validate_inputs(self, username: str, password: str) -> None:
        """
        Validate that username and password are valid non-empty strings without whitespace characters.

        Args:
            username (str): username input.
            password (str): password input.

        Raises:
            EmptyArgumentException: If an input is None or an empty string.

            InvalidTypeArgumentException: If an input is not a string.

            ArgumentContainsWhiteSpacesException: If an input contains whitespaces (e.g. ' ' or 'user name').
        """

        for field_name, value in (("username", username), ("password", password)):
             if value is None or value == '':
                  raise EmptyArgumentException(f'{field_name} cannot be empty')
             if not isinstance(value, str):
                  raise InvalidTypeArgumentException(f'{field_name} must be a valid string')
           
             if any(char.isspace() for char in value) or value.isspace(): 
                  raise ArgumentContainsWhiteSpacesException(f'{field_name} cannot contain whitespaces')


    def _validate_credentials(self,username,password)->bool:
        """
             Validates username and password against the hardcoded username=user123 and password='Givemetheykey123'
             Args:
                        username (str): username input.
                        password (str): password input.
             Returns:
                        True if credentials match
                        False if credentials do not match
            
            Raises:
                    Declared exceptions through the method _validate_inputs
        """

        #raise error if username/password is null, contains whitespaces or is not a string
        self._validate_inputs(username,password)
        
        if username != self.user.username or password != self.user.password:
                    return False
        return True        



    def _set_user_to_logged_in(self)-> None:
        """ 
           Uses user object to set user.is_logged_in to True if login succeeds 
           This function will be called inside login function if login succeeds        
        """

        self.user.is_logged_in = True

    def login_user(self,username:str,password:str)->bool:
        """
          Validates credentials and logs the user in if the account is not locked
                    Locks the account after 3 consecutive failed attempts
                    Calls _validate_inputs to validate arguments

          Args:
                    username (str): username input
                    password (str): password input
          

        Returns:
                bool: True if login succeeds, False otherwise

        Raises:
                Declared exceptions through the method _validate_inputs
        
        """
        #raise error if username/password is null, contains whitespaces or is not a string. Using it twice for security in depth
        self._validate_inputs(username,password)

        if not self.account_locked: #validate first that account is not locked
            if self._validate_credentials(username,password):
                self.login_counter = 0 # reset login counter
                #set user_to_logged_in if username and password match user's hardcoded credentials
                self._set_user_to_logged_in()
                return True
            else:
                self.login_counter += 1
                if self.login_counter == 3:
                    self.lock_account() #call this method to set lock_account to False
                    return False
        else:
             raise LockedAccountException('Your account is locked. Please contact support')
        return False

    def lock_account(self)->None:
         """
            Sets account_locked to True if called after 3 failed login attempts
         """
         self.account_locked = True


    def logout(self)->None:
        """
           This method returns user.is_logged_in = False when user logout
        """
        self.user.is_logged_in = False