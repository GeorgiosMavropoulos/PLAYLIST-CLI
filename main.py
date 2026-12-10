"""
   This is the main entry point of the Application
   
   How to run:
   1. install virtual environment: python -m venv .venv
   2. run virtual environment: .venv/Scripts/Activate.ps1
   3. install dependencies: pip install -r requirements.txt
   4. run program: py -m main or py main.py
"""

from authentication.authentication import Authentication
from menus.login_menu import LoginMenu
from menus.main_menu import MainMenu

class SunderfyApp:
    """Main application controller that holds shared state across menus."""

    def main(self) -> None:
        """Main method to run the CLI program."""
        # initialize the objects
        self.authentication = Authentication()
        self.login_menu = LoginMenu(self.authentication)
        self.main_menu = MainMenu()

        # run the login menu
        self.login_menu.display_login()

        #run main menu
        if self.authentication.user.is_logged_in:
            while True:
                #display the main menu
                user_choice = self.main_menu.display_main_menu()

                #routing
                if int(user_choice) == 0:
                    print('THANKS FOR USING SUNDERFY. HAVE A NICE DAY !')
                    break

                elif int(user_choice) == 1:
                    """If user choice is 1 call the file handler to allow a user upload a playlist"""

                


        else:
            print('Authentication error')


if __name__ == "__main__":
    app = SunderfyApp()
    app.main()
