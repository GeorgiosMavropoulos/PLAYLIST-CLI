

from user.user import User

class Authentication:
    login_counter: int = 0
    username: str = ''
    password: str = ''
    file = File
    user:list[User] = User(username, password)

    def __init__(self,user:list[User]):
        self.user = user


    def _validate_credentials(self,username,password)->bool:
        """
           This functions queries the file with the credentials and validate whether the given credentials during login are valid or not
        """


    def _set_user_to_logged_in(self)-> True:
        """ 
           Uses user object to set user.is_logged_in to True if login succeeds 
           This function is used inside login function if login suceeds
        """

        return self.user.is_logged_in

    def login(username:str,password:str)->None:
        """
           Performs a query in the file and retrieves the login credentials (username and passowrd).
           If the given one match, it calls _set_user_to_logged_in to set logged in to true, otherwise it forces user to try again.
           If login_counter = 3 it calls lock_account method to display a message to user indicating that user's account is locked due to security reasons.
        """


    def logout(self)->None:
        """
           This method returns user.is_logged_in = False if users decided to logout
        """

        return not self.user.is_logged_in