"""
  Main Menu Module.

"""

import os
from playlist.playlist import Playlist
from song.song import Song

from exceptions.argument_exceptions import InvalidTypeArgumentException
from playlist_manager.playlist_manager import Playlist_Manager
from file_handler.file import File
import subprocess
class MainMenu:
    def __init__(self,file:File,playlist_manager:Playlist_Manager):
        
        
        #validate that file and playlist_manager inputs are valid objects
        self._validate_objects(File, file)
        self._validate_objects(Playlist_Manager, playlist_manager)
        self.playlist_manager= Playlist_Manager()
        self.file = File()
        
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


    def _validate_objects(self, expected_type: type, *args) -> None:
            """
                Validates a dynamic number of arguments to ensure none is None
                and all are instances of the expected class type.
    
                Args:
                    expected_type (type): The class type expected (e.g., Playlist, Song).
                    *args: One or more objects to validate.
    
                Raises:
                    
                    InvalidTypeArgumentException: If any argument is not an instance of expected_type.
            """
            for obj in args:
                
                if not isinstance(obj, expected_type):
                    raise InvalidTypeArgumentException(
                        f"Invalid type: expected {expected_type.__name__}, got {type(obj).__name__}.")

    def clear_console(self):
      """Clears console when it's called"""
      subprocess.run('cls' if os.name == 'nt' else 'clear', shell=True)


    def display_main_menu(self)->None:
        """
            Display Main Menu. Requests user to choose options between 0-12.
            It returns input_choicein order to be used for the routing menu in main entry point.
            It validates that input_choice is a valid integer between 0-12. Through a while loop it prompts
            users to insert the correct input if they fail.

            Args: 
                  None

            Returns:
                    None.

            

        """       

        print(f"{self.MAGENTA}===================================================={self.RESET}")
        print(self.logo)
        print(f"{self.BOLD}  WELCOME TO SUNDERFY. LISTEN NON-STOP TO YOUR FAVORITE SONGS{self.RESET}")
        print(f"{self.MAGENTA}====================================================\n{self.RESET}")


        #print menu options
        print(f"{self.MAGENTA}===================================================={self.RESET}")
        print("  Option 1.  Load playlist from a file") 
        print("  Option 2.  Add a song to a playlist")
        print("  Option 3.  Change song details in a playlist")
        print("  Option 4.  Rename a playlist")
        print("  Option 5.  Remove a playlist including all songs")
        print("  Option 6.  Remove a song from a playlist")
        print("  Option 7.  Identify duplicate songs across playlists")
        print("  Option 8.  Sort playlists by name (ascending)")
        print("  Option 9.  Sort songs in each playlist by name (ascending)")
        print("  Option 10. Shuffle stored songs in each playlist")
        print("  Option 11. Display all playlists")
        print("  Option 12. Export playlists to a text file")
        print("  Option 0.  Logout / Exit")
        print(f"{self.MAGENTA}====================================================\n{self.RESET}")
        input_choice = input('Choose an option: ')

        #validate that input choice will be a valid integer
        while True:
          if not input_choice.isdigit() or int(input_choice) not in range(0, 13):
            print("Invalid option. Please enter a number between 0 and 11.")
            input_choice = input('Choose an option: ')
          else:
             break         


        return input_choice


    def load_playlist_action(self,filename:str)->Playlist:
       """
          Calls file's handler's method to read the playlist from a given file and store it
          as a dictionary using Playlist_Manager method. First I create a playlist object, add the songs
          then I call add_playlist() from Playlist_Manager to save the playlist on memory.

          Args:
                filename: Given's file name to pass as an argument to file_handler.load_playlist().
          
          Returns:
                   Playlist: Playlist object

          Raises:
                  FileDoesNotExistException: If given file does not exist

                  FileDoesNotExistException if file does not exist
                  
                  EmptyArgumentException if argument is None  or it's: "" 
                                                           
                  InvalidTypeArgumentException if variable type is not string
                                                           
                  ArgumentContainsWhiteSpacesException if input contains whitespaces          
     
       """

       ########CREATE A LIST AND READ SONGS AND PLAYLIST'S INFO FROM THE LIST. AVOID DICTIONARY
       """
       #validate that filename is a valid string     
       #validate that file exists and has a valid suffix
       #file class validates inside its methods, but I add an extra layer of safety
       self.file.validate_filename_argument(filename)
       self.file._file_exists(filename)

       playlist = self.file.load_playlist(filename) #load the playlist
       
       #convert playlist to a dict
       playlist_dictionary =  {item.split(':')[0].lower().strip(): item.split(':')[1].lower().strip() for item in playlist}

       #get the playlist_name key:value pair and creation_date key:value pair and keep the songs separately
       playlist_metadata = {"playlist_name","creation_date"}

       #get only the songs from playlist_dictionary
       songs_only = {k: v for k, v in playlist_dictionary.items() if k not in playlist_metadata}

       #get the songs and create a song object to store them
       for i,k in songs_only:
           song = Song(song_name=k[0],singer_name=k[1],duration=k[3],release_time=k[4])
           """

    
    
           
              
        
        


    
          



