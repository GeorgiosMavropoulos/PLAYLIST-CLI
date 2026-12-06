"""
This module contains the logic for the login menu.
Login menu displays a menu which allows users to insert username and password or terminate program.
After user inserts username and password via authentication module, 
login menu validates whether the credentials are correct and user's account is unlocked. If both are True user can login.
"""
import sys
import time
import getpass
class LoginMenu:
    def __init__(self,username:str,password:str):
        self.username = username
        self.password = password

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

    
        
    def display_login(self):
        """This module displays the login menu for the cli"""
        
        print(f"{self.MAGENTA}===================================================={self.RESET}")
        print(self.logo)
        print(f"{self.BOLD}  HERE YOU CAN SAVE AND LISTEN YOUR PLAYLISTS{self.RESET}")
        print(f"{self.MAGENTA}====================================================\n{self.RESET}")
                
        #request user's credentials       
        self.username= str(input('Please insert your username: '))
        
        self.password = str(input('Please insert your password: '))
