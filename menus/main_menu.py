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
        self.playlist_manager= playlist_manager
        self.file = file
        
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


    def load_playlist_action(self, filename: str) -> None:
        """Validates the input file, loads its contents, and populates the playlist manager.

            First validates the filename format and ensures the target file exists on disk.
            Then reads the raw lines using the file handler and delegates the parsing
            and object instantiation to the internal `_parse_playlist_lines` helper method.

            Args:
                filename (str): The name or path of the file containing the playlist data.

            Returns:
                None

            Raises:
                EmptyArgumentException: If `filename` is None or an empty string.

                InvalidTypeArgumentException: If `filename` is not of type `str`.

                ArgumentContainsWhiteSpacesException: If `filename` contains invalid whitespace characters.

                FileDoesNotExistException: If the specified file cannot be found on disk.

                ValueError: If the file content does not adhere to the expected key-value format.
            """
        #validate that filename is a valid string and file exists
        self.file.validate_filename_argument(filename)
        self.file._file_exists(filename)

        #load raw lines from the file and parse them into objects
        loaded_plalist = self.file.load_playlist(filename)
        self._parse_playlist_lines(loaded_plalist)


    def _parse_playlist_lines(self, lines: list[str]) -> None:
        """
          Parses raw text lines into `Playlist` and `Song` domain objects.

            Iterates sequentially through the provided lines, splitting each non-empty line
            into a key-value pair at the first colon (`:`). Instantiates `Playlist` objects
            upon reading playlist headers and registers them with `self.playlist_manager`.
            Instantiates `Song` objects once all song attributes are collected and attaches
            them to the active playlist.

            Args:
                lines (list[str]): A list of raw string lines read from a playlist  file.

            Returns:
                None

            Raises:
                ValueError: If a non-empty line is missing the `:` separator, contains an
                    unrecognized field key, defines song attributes before a playlist header,
                    or if the file contains no valid playlist entries.
            """
        #track the active playlist object being populated
        playlist_object = None

        for raw_line in lines:
            line = raw_line.strip()

            #skip completely empty lines
            if not line:
                continue

            #raise an error if a non-empty line lacks the key-value separator
            if ':' not in line:
                raise ValueError(
                    f"Invalid file format: missing ':' in line '{line}'"
                )

            #split the line at the first colon into clean key and value strings
            key, value = [part.strip() for part in line.split(':', 1)]
            key_lower = key.lower()

            #extract playlist metadata and initialize the Playlist object
            if key_lower.startswith('playlist'):
             playlist_name = value

            elif key_lower.startswith('creation_date'):
                playlist_object = Playlist(
                    playlist_name=playlist_name, creation_date=value
                )
                self.playlist_manager.add_playlist(playlist_object)

            #extract song metadata fields one by one
            elif key_lower.startswith('song_name'):
                song_name = value

            elif key_lower.startswith('singer'):
                singer_name = value

            elif key_lower.startswith('genre'):
                genre = value

            elif key_lower.startswith('duration'):
                duration = int(value)

            #on the final song attribute, instantiate the Song object and added it to the playlist
            elif key_lower.startswith('release_time'):
                if playlist_object is None:
                    raise ValueError(
                        'Invalid file format: song data found before playlist header.'
                    )

                song_obj = Song(
                    song_name=song_name,
                    singer_name=singer_name,
                    genre=genre,
                    duration=duration,
                    release_time=value,
                )
                playlist_object.add_song(song_obj)

            #catch any unrecognized keys
            else:
                raise ValueError(f"Invalid file format: unrecognized field '{key}'")

        #ensure the file was not empty or missing playlist definitions
        if playlist_object is None:
            raise ValueError('Invalid file format: no valid playlist data found.')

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
     
       #validate that filename is a valid string     
       #validate that file exists and has a valid suffix
       #file class validates inside its methods, but I add an extra layer of safety
       self.file.validate_filename_argument(filename)
       self.file._file_exists(filename)

       playlist = self.file.load_playlist(filename) #load the playlist
       

       #loop through the playlist a
       for i in playlist:
           #remove the whitespaces
           line = i.strip()            

           #remove empty lines
           if not line:
               continue
           
           #skip this line if does not contain ':'
           if not ':' in line:
            continue
           
           #split the line at the first colon into clean key and value strings
           key, value = [part.strip() for part in line.split(':', 1)]

           #extract playlist metadata and initialize the Playlist object
           if key.lower().startswith('playlist'):
              
              playlist_name  = value

           if key.lower().startswith('creation_date'):
               
               #create a playlist's object
               playlist_object = Playlist(playlist_name=playlist_name,creation_date=value)                  
               
               #add the playlist to the playlist_manager
               self.playlist_manager.add_playlist(playlist_object)                                 

           #extract song metadata fields one by one
           if key.lower().startswith('song_name'):
              
               song_name = value
           elif key.lower().startswith('singer'):
               print(value)
               singer_name = value

           elif key.lower().startswith('genre'):
              
               genre = value
           elif key.lower().startswith('duration'):
               
               duration = int(value)

           elif key.lower().startswith('release_time'):
               
               release_time = value
 
               #on the final song attribute, 
               # instantiate the Song object
               song_obj = Song(song_name=song_name,singer_name=singer_name,genre=genre,duration=duration,release_time=release_time)

               #add the song to the current playlist
               playlist_object.add_song(song_obj)



    
    
           
              
        
        


    
          



