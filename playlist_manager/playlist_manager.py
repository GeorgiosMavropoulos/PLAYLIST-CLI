"""
    Playlist Manager Module for the Sunderfy CLI application.

    This module defines the `Playlist_Manager` class, which acts as the central
    service layer for managing the lifecycle and business logic of multiple `Playlist`
    and `Song` domain objects. It coordinates file loading and parsing, in-memory
    storage, CRUD operations (adding, retrieving, renaming, deleting), sorting,
    and cross-playlist duplicate song detection.


"""
from exceptions.playlist_exceptions import (PlaylistNotFoundException,DuplicatePlaylistException,EmptyPlaylistException)
from exceptions.argument_exceptions import (
    EmptyArgumentException,
    InvalidTypeArgumentException,
    ArgumentContainsWhiteSpacesException,
)
from exceptions.song_exceptions import SongNotFoundException
from collections import Counter

from typing import Optional
from song.song import Song
from file_handler.file import File
from playlist.playlist import Playlist
from datetime import date
import math
class Playlist_Manager:
    """
        Manages a collection of Playlist entities and coordinates multi-playlist operations.

        Attributes:
            file (File): The file handler instance used to validate and read playlist files.

            playlists (dict[str, Playlist]): A dictionary mapping unique playlist names
            to their corresponding `Playlist` instances.
    """
    def __init__(self,file:File):
        """ Initializes a Playlist_Manager instance with a file handler and an empty playlist store.

        Args:
            file (File): An instance of the `File` handler class used for file
                validation and loading operations.
        """
        self._validate_objects(File,file) #validate that file is an instance of file class
        self.file = file
        self.playlists: dict[str, Playlist] = {}
        self.playlist_object = None #assign an empty playlist object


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
                    f"{obj!r} must be a valid {expected_type.__name__}"
                )

    def _validate_string_arguments(self,**kwargs:str)->None:
        """
              Validates a dynamic number of string arguments and raises error if input is None, empty string, or not a string

              Args:
                    Dynamic number of string arguments

              Returns:
                        None

              Raises:
                      InvalidTypeArgumentException: If any argument is not a string.

                      EmptyArgumentException: If any input is empty

                      ArgumentContainsWhiteSpacesException: if any argument contains whitespaces


        
        """

        for name,value in kwargs.items():
            if value is None or value == "":
                raise EmptyArgumentException(f'{name} cannot be empty')

            if not isinstance(value,str):
                raise InvalidTypeArgumentException(f'{name} must be a valid string')

            if value != value.strip():
                raise ArgumentContainsWhiteSpacesException(f'{name} cannot contain whitespaces')



    def load_playlist_action(self, filename: str) -> None:
           """Validates the input file, loads its contents, and populates the playlist manager.
   
                Loads a playlist file into memory. If parsing fails, the playlists that
                were stored before the call are restored, so a bad file never leaves
                half of its content in memory.
   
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

           loaded_playlist = self.file.load_playlist(filename)
           if len(loaded_playlist) == 0:
                raise EmptyPlaylistException('The playlist is empty')

           #store a dictionary's copy before parsing
           #if any data from a playlist is corrupted the program stops parsing but reloads the correct data which was
           #stored in the snapshot
           snapshot = dict(self.playlists)
           try:
               self._parse_playlist_lines(loaded_playlist)

               #
           except Exception:
                self.playlists.clear()
                self.playlists.update(snapshot)
                self.playlist_object = None
                raise
   
   
    def _parse_playlist_lines(self, lines: list[str]) -> None:
           """
             Parses the raw lines of a playlist file into Playlist and Song objects.

                Each Playlist_Name / Creation_Date pair starts a playlist. Each
                Song_Name / Singer / Genre / Duration / Release_Time group adds one song.
                Song fields are reset after every song, so a field from one song can never
                leak into the next one.
        
               Args:
                   lines (list[str]): A list of raw string lines read from a playlist  file.
   
               Returns:
                   None
   
               Raises:
                   ValueError: If a line has no ':', a field is unknown, a field is out of
                    order, a Duration is not a whole number, a song is incomplete, or
                    the file has no playlist.
               """
           self.playlist_object = None
           playlist_name = None
           song_name = singer_name = genre = None
           duration = None
                
   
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
                   #raise an error if playlist is none. I do this because txt may not contain playlist's name.
                   #if I do not do this validation, the data will be filled before crashing on object's creation.
                   if playlist_name is None:
                        raise ValueError("Invalid file format: Creation_Date found before Playlist_Name.")
                   self.playlist_object = Playlist(
                       playlist_name=playlist_name, creation_date=value
                   )
                   self.add_playlist(self.playlist_object)
                   #reset playlist_name's value to be filled from the next playlist
                   playlist_name = None   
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

                   #raise an error if playlist object is none. this means data from the txt file are missing and the program
                   #shouldn't allow corrupted txt files to be loaded.
                   if self.playlist_object is None:
                    raise ValueError('Invalid file format: song data found before playlist header.')
                   if None in (song_name, singer_name, genre, duration):
                        raise ValueError(f"Invalid file format: incomplete song data before Release_Time '{value}'.")
   
                   song_obj = Song(
                       song_name=song_name,
                       singer_name=singer_name,
                       genre=genre,
                       duration=duration,
                       release_time=value,
                   )
                   self.playlist_object.add_song(song_obj)

                   # reset song fields so the next song starts clean
                   song_name = singer_name = genre = None
                   duration = None
   
               #catch any unrecognized keys
               else:
                   raise ValueError(f"Invalid file format: unrecognized field '{key}'")

            # a song with no Release_Time at the end of the file would otherwise be dropped silently
           if any(field is not None for field in (song_name, singer_name, genre, duration)):
                raise ValueError('Invalid file format: incomplete song data at the end of the file.')
   
           #ensure the file was not empty or missing playlist definitions
           if self.playlist_object is None:
               raise ValueError('Invalid file format: no valid playlist data found.')
   
     


    def add_playlist(self,playlist:Playlist)->None:
        """
           Adds the given playlist into the dictionary only if playlist is a valid object from Playlist class.
           Else it raises an error. Playlist class validates that all playlist's attributes are valid.

           Returns:
                   None
           
           Raises:
                  InvalidTypeArgumentException: If playlist is not a valid object from Playlist class

        """
        
        #validate input playlist is a valid object from playlist class
        self._validate_objects(Playlist, playlist)

        #forbid duplicate playlists since it's only one user and it will confuse the system if 2 same playlists will be displayed.
        #in the future when more users will be allowed I change it to allow more playlists in the system with the same name if
        #playlist does not belong to the same user
        if self._playlist_exists(playlist.playlist_name) == False:

            #add playlist to the dictionary
            self.playlists[playlist.playlist_name] = playlist
        else:
            raise DuplicatePlaylistException(f'{playlist.playlist_name} already exists')


    def get_playlist(self,playlist_name:str)->Optional[Playlist]:
        """
            Retrieves a playlist if playlist exists. Uses _playlist_exists to lookup based on playlist's name.

            Args:
                    playlist_name: Playlist's name (str).

            Returns:
                     Playlist: Playlist's object if exists 
                     None if playlist does not exists
            
            Raises:
                     PlaylistNotFoundError: If playlist does not exist

                     InvalidTypeArgumentException: If any argument is not a string.
                     
                     EmptyArgumentException: If any input is empty
                     
                     ArgumentContainsWhiteSpacesException: If any argument contains whitespaces     

                     PlaylistNotFoundException: If playlist does not exist              
        
        """
        
        #validate that playlist_name is a valid string
        self._validate_string_arguments(playlist_name=playlist_name)

        if self._playlist_exists(playlist_name):
            return self.playlists.get(playlist_name)
        raise PlaylistNotFoundException(f'{playlist_name} does not exist')



    def _playlist_exists(self,playlist_name:str)-> bool:
        """
            Searches for a playlist in playlists dictionary.
            If playlist exists it returns True, otherwhise False
            If user does not input a valid argument it raises exceptions:

            Args:
                 playlist_name: Playlist's name (str).

            Returns:
                     True or False

            Raises:
                    InvalidTypeArgumentException: If playlist_name is not a string.
            
                    EmptyArgumentException: If playlist_name is empty
            
                    ArgumentContainsWhiteSpacesException: if playlist_name contains whitespaces
                    
        
        """

        #validate that playlist_name is a valid string
        self._validate_string_arguments(playlist_name=playlist_name)

        return playlist_name in self.playlists
           


    def rename_playlist(self,old_playlist_name:str,new_playlist_name:str)-> None:
        """
           Renames a playlist if it exists and the new name is not already in use
           Calls _playlist_exists to validate whether the playlist exists or not
           Validates inputs using _validate_string_arguments()

           Args:
                old_playlist_name: Current name of the playlist to rename (str)
                new_playlist_name: New name to assign to the playlist  (str)
           
           Returns:
                None
          
           Raises:
                InvalidTypeArgumentException: If old_playlist_name or new_playlist_name is not a string.
                       
                EmptyArgumentException: If old_playlist_name or new_playlist_name is None or empty.
                       
                ArgumentContainsWhiteSpacesException: If old_playlist_name or new_playlist_name contains leading or trailing whitespaces.

                PlaylistNotFoundException: If old_playlist_name does not exist.

                DuplicatePlaylistException: If new_playlist_name is already used by another playlist.                  
                 
        
        """
        #validate that old_playlist_name/new_playlist_name is a valid string
        self._validate_string_arguments(old_playlist_name=old_playlist_name, new_playlist_name=new_playlist_name)

        #validate first that playlist actually exists
        if not self._playlist_exists(old_playlist_name):
            raise PlaylistNotFoundException(f'{old_playlist_name} does not exist')

        #validate that not another playlist with the same name exists
        for playlist_name in self.playlists:
            if playlist_name == new_playlist_name and playlist_name != old_playlist_name:
                raise DuplicatePlaylistException(f'{new_playlist_name} is currently used by another playlist')
                

        #remove the old playlist name since it's a key
        playlist = self.playlists.pop(old_playlist_name)
        #add the new key
        playlist.playlist_name = new_playlist_name

        #update the dictionary
        self.playlists[new_playlist_name] = playlist
        print(f"Playlist's name changed to: {new_playlist_name}")

    def sort_songs_action(self) -> bool:
        """
            Sorts the songs of every playlist by name.
            Validates everything before sorting anything, so a failure does not leave
            some playlists sorted and others not.

            Returns:
                True if at least one playlist has more than one song (something was sorted),
                False otherwise.

            Raises:
                PlaylistNotFoundException: If no playlist is available.
                SongNotFoundException: If any playlist has no songs.
        """
        if len(self.playlists) == 0:
            raise PlaylistNotFoundException("Currently there are not any playlists to lookup.")

        for playlist in self.playlists.values():
            if playlist.count_songs() == 0:
                raise SongNotFoundException("Currently this playlist has no songs")

        sortable = any(playlist.count_songs() > 1 for playlist in self.playlists.values())

        for playlist in self.playlists.values():
            playlist.sort_songs_by_name_ascendingly()  # prints its own notice for 1-song playlists

        return sortable
            


    def suffle_songs_action(self)->None:
        """
           Shuffles songs in each playlists.
           Shuffles songs if more than one songs exists in a playlist. 
           Validates if atleast one playlist exists.
           It shuffles all songs in all playlists if atleast one playlist, otherwise it returns an error message.
           Validation for empty playlists happens inside suffle_songs()

           Args:
                  None
           
           Raises:
                   PlaylistNotFoundException: If no playlist is available.
                
        """
        if len(self.playlists) > 0:
            for i,k in self.playlists.items():
                songs:list = k.songs
                k.shuffle_songs(songs)

        else:
            raise PlaylistNotFoundException("Currently there are not any playlists to lookup.")



    def delete_playlist(self,playlist_name:str)->None:
        """
           Deletes a selected playlist. Validates if playlist exists using _playlist_exists().
           Validates against falsed input argument using _validate_string_arguments().
           Calls remove_all_songs from Playlist class to remove all songs too.

           Args:
                playlist_name: Given playlist to delete (str)

           Returns:
                    None

           Raises:

                 InvalidTypeArgumentException: If playlist_name is not a string.
                                        
                 EmptyArgumentException: If playlist_name is empty
                                        
                 ArgumentContainsWhiteSpacesException: If playlist_name contains whitespaces
                 
                 PlaylistNotFoundException: If playlist does not exist 
                  
        
        """

        #validate that playlist_name is a valid string
        self._validate_string_arguments(playlist_name=playlist_name)

        #validate first the playlist actually exists
        if not self._playlist_exists(playlist_name):
            raise PlaylistNotFoundException(f'{playlist_name} does not exist')
        
        #delete the whole key-value pair from the dict
        playlist = self.playlists.pop(playlist_name)     

        #remove all songs
        if playlist.count_songs() > 0:
            playlist.remove_all_songs(playlist_name)  
        

        print(f'Playlist: {playlist_name} deleted with all its songs')


    def sort_playlists_ascendingly(self)->Optional[dict[str,Playlist]]:
        """
            Sorts all playlists if they exist and they are more than one. If only one playlist exists, returns None.

            Args:
                   None

            Returns:
                    sorted_dict : The playlist sorted or None if number of playlists is 1 or 0.

            Raises:
                     PlaylistNotFoundException: If no playlists exists
        
        """

        #validate whether any playlist exists
        #return an error message if there's only one playlists, since there's no need to sort a unique playlist
        if len(self.playlists) == 1:
            print("There's only one playlists available. Nothing to sort")
            return None
        elif len(self.playlists) == 0:
            raise PlaylistNotFoundException("There aren't any playlists to sort.")
            

        #if we reach here it means there's more than 1 playlists.
        #sorting using .lower() since Capital letters have shorter ASCII code than the lowercases.
        self.playlists = dict(sorted(self.playlists.items(), key=lambda item: item[0].lower()))       

        return self.playlists


    def find_duplicate_songs(self)->Optional[dict[str,list[str]]]:
        """
            Finds duplicates in one ore more playlists. Looks up if there are playlists.
            If atleast one playlist found it returns the duplicates.
            Creates a new dictionary and converts values to keys.
            Then searches for duplicate keys.
            If found returns a new dictionary with the duplicate songs.

            Returns:
                    A dictionary with duplicates or None

            Raises:
                    PlaylistNotFoundException: If no playlist exists
        """
        if len(self.playlists) == 0:
            raise PlaylistNotFoundException('Currently there are not any playlists to lookup.')

        #create an empty dict to add the songs
        songs = {}

        for k,v in self.playlists.items():
            for i in v.songs:
                #append the songs into the dict
                #convert the songs in lowercase form      
                songs.setdefault(i.song_name.lower(),[]).append(v.playlist_name)

        
        #now performing a lookup operation inside the dictionary
        duplicates = {key:values for key, values in songs.items() if len(values) > 1}

        #inform user if no duplicates found
        if len(duplicates) == 0:
            print('No duplicates found')
        else:
            #loop through the new dict to display the playlist-song pair in string
            for k,v in duplicates.items():
                #concatenate values + it's count
                count = Counter(v)
                parts = [f"{name} ({n})" for name, n in count.items()]
                print(f'The song "{k}" appears in: {", ".join(parts)}')
              

        return duplicates

        



    def display_all_playlists(self)->str:
        """
           Displays all playlists in string format.
           Raises an exception if no playlists exist to inform users.

           Returns:
                   Playlists: all playlits in string format (str)

           Raises:
                   PlaylistNotFoundException: If no playlist exists
                    

         
        
        """

        if len(self.playlists) == 0:
                    raise PlaylistNotFoundException('Currently there are not any playlists to lookup.')

       
        #loop through the dictionary, and display the playlists          
        playlists = "\n\n".join(str(v) for v in self.playlists.values())

        return playlists


    def add_song_to_playlist(self, playlist_name: str, song_name: str, singer_name: str, genre: str, duration: int, release_time: str) -> str:
        """
          Validates song attributes, instantiates a Song object, and adds it to a playlist.

            Retrieves the target playlist by name, validates all string, integer, and ISO date
            fields, creates a new `Song` instance, and attaches it to the playlist.

            Args:
                playlist_name (str): The name of the target playlist.
                song_name (str): The title of the song.
                singer_name (str): The name of the artist or singer.
                genre (str): The musical genre of the song.
                duration (int): The duration of the song in seconds (must be > 0).
                release_time (str): The release date in ISO format ('YYYY-MM-DD') and not in the future.

            Returns:
                playlist (str): Playlist's details

            Raises:
                EmptyArgumentException: If any string argument is None or empty.

                InvalidTypeArgumentException: If any string argument is a valid string.

                ArgumentContainsWhiteSpacesException: If any string argument has leading/trailing spaces.

                PlaylistNotFoundException: If `playlist_name` does not exist in the manager.

                TypeError: If `duration` is not an integer.

                ValueError: If duration is boolean or <= 0, or if release_time is not a valid past/present ISO date.
                    
        
        """

        #validate input arguments
        self._validate_string_arguments(playlist_name=playlist_name, song_name=song_name, singer_name=singer_name, genre=genre, release_time=release_time)
        #validate date is valid
        #validate that given date is not a future date
        try:
            date_in_date_format = date.fromisoformat(release_time)
        except ValueError:
             raise ValueError('Release date must be in valid YYYY-MM-DD format')
        
        if date_in_date_format > date.today():
            raise ValueError('Release date cannot be a future date')

        #validate duration is a valid integer, finite number, non negative in format (100)
        if isinstance(duration,bool):
            raise ValueError('Duration cannot be boolean')
        elif not isinstance(duration,int):
            raise TypeError('Duration must be a valid number in format (e.g. 300)')

        if not math.isfinite(duration):
            raise ValueError('Duration must be a valid finite number')

        if duration <= 0:
            raise ValueError('Duration must be greater than zero')

        #create song object
        song = Song(song_name,singer_name,genre,duration,release_time)

        #get the playlist
        playlist = self.get_playlist(playlist_name=playlist_name)

        #add song to the playlist
        playlist.add_song(song)

        return str(playlist)



