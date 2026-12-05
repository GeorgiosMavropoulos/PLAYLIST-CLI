"""
User class module
"""
import uuid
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

        self.user_id = self._generate_id


    def _generate_id(self)->str:
        """Generates a random id using uuid
        
           Args: None
           Returns: user_id: str
        """

        self.user_id = uuid.uuid1()
        return self.user_id





    