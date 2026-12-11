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
from file_handler.file import File
from playlist_manager.playlist_manager import Playlist_Manager
from menus.menu_router import MenuRouter

class SunderfyApp:
    """Main application controller that holds shared state across menus."""

    def main(self) -> None:
        """Main method to run the CLI program."""
        # initialize the objects
        self.authentication = Authentication()
        self.login_menu = LoginMenu(self.authentication)
        self.file = File()
        self.playlist_manager = Playlist_Manager()
        self.main_menu = MainMenu(self.file,self.playlist_manager)

        self.router  = MenuRouter(self.main_menu,self.playlist_manager,self.file)

        # run the login menu
        self.login_menu.display_login()

        #run main menu
        if self.authentication.user.is_logged_in:
            while True:                            

                #call run from MenuRouter to display the main menu and handle menu logic
                self.router.run()
                


        else:
            print('Authentication error')


if __name__ == "__main__":
    app = SunderfyApp()
    app.main()
