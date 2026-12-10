"""
    Login menu module.

    This module contains the presentation and user-interaction logic for the CLI login screen.
    It prompts the user for credentials, delegates validation to an injected Authentication
    instance, and updates the menu's login state based on the authentication outcome.

    Classes:
        LoginMenu: Renders the CLI welcome banner and manages the interactive login loop.
    """
from authentication.authentication import Authentication
import pwinput #import this to hide login

#import the exceptions
from exceptions.locked_account_exception import LockedAccountException
from exceptions.argument_exceptions import (
    EmptyArgumentException,
    InvalidTypeArgumentException,
    ArgumentContainsWhiteSpacesException,
)
class LoginMenu:
    """
        Handles the CLI login interface and user credential prompts.

        Attributes:
            
            authenticate (Authentication): Shared Authentication instance managing user session and lock state.
    
    """
    def __init__(self,authentication: Authentication):
        """
            Initializes LoginMenu with an external Authentication instance and CLI styling attributes.

            The Authentication object is injected from the main entry point rather than instantiated
            internally. This ensures a single shared instance persists across the application lifecycle,
            preserving the user's logged-in, logged-out, or locked account state across different menus.

            Args:
                authentication (Authentication): The shared Authentication instance created in main.
        
        
        
        """
        ##protect the constructor from irrelevant object initialization.
        if not isinstance(authentication, Authentication):
                        raise InvalidTypeArgumentException(
                            f"Invalid type: expected {Authentication.__name__}, got {type(authentication).__name__}."
                        )
        self.authenticate = authentication   
        #ANSI codes for colourfull CLI
        self.CYAN = "\033[96m"
        self.GREEN = "\033[92m"
        self.RED = "\033[91m"
        self.MAGENTA = "\033[95m"
        self.BOLD = "\033[1m"
        self.RESET = "\033[0m"

        #APP's logo
        self.logo = f"""{self.CYAN}{self.BOLD}
        ____  _   _ _   _ ____  _____ ____  _______   __
        / ___|| | | | \ | |  _ \| ____|  _ \|  ___\ \ / /
        \___ \| | | |  \| | | | |  _| | |_) | |_   \ V / 
        ___) | |_| | |\  | |_| | |___|  _ <|  _|   | |  

        |____/ \___/|_| \_|____/|_____|_| \_\_|     |_|  
        {self.RESET}"""

    
        
    def display_login(self)->None:
        """Renders the SUNDERFY ASCII banner and starts the interactive login prompt loop."""
        
        print(f"{self.MAGENTA}===================================================={self.RESET}")
        print(self.logo)
        print(f"{self.BOLD}  HERE YOU CAN SAVE AND LISTEN YOUR PLAYLISTS{self.RESET}")
        print(f"{self.MAGENTA}====================================================\n{self.RESET}")

        #call the login method to apply login's loop
        self.login()     
        

    def login(self)->None:
        """ Prompts the user for credentials and validates them via the shared Authentication instance.

            Continuously prompts for username and masked password until authentication succeeds
            or the account becomes locked. Catches validation and lock exceptions to display
            error messages without crashing the CLI, updating `self.login_succeeded` upon success.
        """
        while True:
            try:
                #request user's credentials. empty or falsed inputs are being handled via self.authenticate.login_user() method.
                # however I applied validation here to for security in depth       
                username= str(input('Please insert your username: '))
        
                #hide password from screen for security reasons!
                password = pwinput.pwinput(prompt="Please insert your password: ", mask="*")

                
                #security-in-depth validation in presentation layer
                if not username or not password:
                    raise EmptyArgumentException("Username and password cannot be empty")

                if any(char.isspace() for char in username) or any(char.isspace() for char in password):
                    raise ArgumentContainsWhiteSpacesException("Username and password cannot contain whitespaces")
                
        
                #validate against input credentials, handles also internally the errors if username or password has not been provided
                if self.authenticate.login_user(username=username,password=password):
                    print('You have been logged in.')

                    break
                else:              
                            print('Wrong credentials')
            except (LockedAccountException,EmptyArgumentException,InvalidTypeArgumentException,ArgumentContainsWhiteSpacesException) as e:
                    print(e)
        
            if self.authenticate.account_locked == True:
                print('Your account has been locked. You exceeded your login tries. Try again in 5 minutes')
                break





