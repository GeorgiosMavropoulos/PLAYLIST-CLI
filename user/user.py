"""
User class module
"""
import uuid
#import value exceptions module
from exceptions.argument_exceptions import ArgumentContainsWhiteSpacesException,InvalidTypeArgumentException,EmptyArgumentException
class User:
    username:str = ''
    password:str = ''
    user_id: str = ''
    is_active: bool = False
    def __init__(self,username:str,password:str):
        """
        Initializes the class's constructor and validates against missing or falsed arguments using validate_args_method
        Args:
             username: str
             password: str

        
        """
        #validate against invalid argument inputs
        self._validate_init_args(username,password)

        self.username = username
        self.password = password

        self.user_id = self._generate_id()

    def _validate_init_args(self,*args:str)->None:
        """
           Validates dynamic number of string arguments enabling scalability without changing validation method

           Args:
                dynamic number of string arguments -> str

           Raises:
                  ValueError: 
                             If value isn't string.strip() or value is None
                  TypeError:
                             If value isn't string                            
        
        """

        for arg in args:
            if arg is None:                
                raise EmptyArgumentException('Username and password cannot be empty')

            if not isinstance(arg,str):
                            raise InvalidTypeArgumentException('Username and password must be a string')

            if not arg or any(char.isspace() for char in arg): #is space catches both ' ' and 'exa mple' (spaces in the middle)
                  raise ArgumentContainsWhiteSpacesException('Username and password cannot contain whitespaces')

            

            
    def _generate_id(self)->str:
        """Generates a random id using uuid
        
           Args: None
           Returns: user_id: str
        """
        try:
            id = uuid.uuid1()
        except Exception as e:
              print(f'An error occured. Cannot generate user id:{e}') 
        return id











    