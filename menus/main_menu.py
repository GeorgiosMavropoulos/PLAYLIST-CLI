"""
  Main Menu CLI Module for the Sunderfy application.

    This module defines the `MainMenu` class, which handles the terminal user
    interface (UI) for the main application menu. It provides functionality for
    clearing the console, rendering ANSI-styled banners and navigation options,
    and validating user menu selections (options 0–12).



"""

import os


import subprocess
class MainMenu:
    def __init__(self):

        #ANSI codes for colourfull CLI
        self.CYAN = "\033[96m"
        self.GREEN = "\033[92m"
        self.RED = "\033[91m"
        self.MAGENTA = "\033[95m"
        self.BOLD = "\033[1m"
        self.RESET = "\033[0m"
        
        #APP's logo
        self.logo = rf"""{self.CYAN}{self.BOLD}
                ____  _   _ _   _ ____  _____ ____  _______   __
                / ___|| | | | \ | |  _ \| ____|  _ \|  ___\ \ / /
                \___ \| | | |  \| | | | |  _| | |_) | |_   \ V / 
                ___) | |_| | |\  | |_| | |___|  _ <|  _|   | |  
        
                |____/ \___/|_| \_|____/|_____|_| \_\_|     |_|  
        {self.RESET}"""


 

    def clear_console(self):
      """Clears console when it's called"""
      
      subprocess.run('cls' if os.name == 'nt' else 'clear', shell=True)


    def display_main_menu(self)->int:
        """
            Display Main Menu. Requests user to choose options between 0-12.
            It returns input_choicein order to be used for the routing menu in main entry point.
            It validates that input_choice is a valid integer between 0-12. Through a while loop it prompts
            users to insert the correct input if they fail.

            Args: 
                  None

            Returns:
                    input_choice: user's menu choice (int).

            

        """       

        print(f"{self.MAGENTA}===================================================={self.RESET}")
        print(self.logo)
        print(f"{self.BOLD}  WELCOME TO SUNDERFY. LISTEN NON-STOP TO YOUR FAVORITE SONGS{self.RESET}")
        print(f"{self.MAGENTA}====================================================\n{self.RESET}")


        #print menu options
        print(f"{self.MAGENTA}===================================================={self.RESET}")
        print("  Option 1.  Load playlist from a file") 
        print("  Option 2.  Add a song to a playlist (Load a playlist first!)")
        print("  Option 3.  Change song details in a playlist (Load a playlist first!)")
        print("  Option 4.  Rename a playlist (Load a playlist first!)")
        print("  Option 5.  Remove a playlist including all songs (Load a playlist first!)")
        print("  Option 6.  Remove a song from a playlist (Load a playlist first!)")
        print("  Option 7.  Identify duplicate songs across playlists (Load a playlist first!)")
        print("  Option 8.  Sort playlists by name (ascending) (Load a playlist first!)")
        print("  Option 9.  Sort songs in each playlist by name (ascending) (Load a playlist first!)")
        print("  Option 10. Shuffle stored songs in each playlist (Load a playlist first!)")
        print("  Option 11. Display all playlists (Load playlists first!)")
        print("  Option 12. Export playlists to a text file (Load playlists first!)")
        print("  Option 0.  Logout / Exit")
        print(f"{self.MAGENTA}====================================================\n{self.RESET}")
        input_choice = input('Choose an option: ')

        #validate that input choice will be a valid integer
        while True:
          if not input_choice.isdigit() or int(input_choice) not in range(0, 13):
            print("Invalid option. Please enter a number between 0 and 12.")
            input_choice = input('Choose an option: ')
          else:
             break         


        return int(input_choice)


   


    


    
    
           
              
        
        


    
          



