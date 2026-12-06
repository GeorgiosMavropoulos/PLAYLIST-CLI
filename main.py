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

class SunderfyApp:
    """Main application controller that holds shared state across menus."""

    def main(self) -> None:
        """Main method to run the CLI program."""
        # initialize the objects
        self.authentication = Authentication()
        self.login_menu = LoginMenu(self.authentication)

        # run the login menu
        self.login_menu.display_login()

        #run main menu
        if self.authentication.user.is_logged_in:
            print('Main Menu')
        else:
            print('Authentication error')


if __name__ == "__main__":
    app = SunderfyApp()
    app.main()
