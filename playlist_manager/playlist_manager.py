"""
   Playlist_Manager class handles all business logic regarding playlist class. Add song, load playlist, update song, remove playlist, remove song from playlist
   find duplicates, and through playlist object it calls all playlist's method

"""
from exceptions.playlist_exceptions import PlaylistNotFoundException
from exceptions.argument_exceptions import (
    EmptyArgumentException,
    InvalidTypeArgumentException,
    ArgumentContainsWhiteSpacesException,
)
from typing import Optional
from playlist.playlist import Playlist
class Playlist_Manager:
    def __init__(self,playlist:Playlist):

        #validate input playlist is a valid object from playlist class
        self._validate_objects(playlist)
        
        self.playlists: dict[str, Playlist] = {}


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
                    f"Invalid type: expected {expected_type.__name__}, got {type(obj).__name__}."
                )

    def _validate_string_arguments(self,*args:str)->None:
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

        for arg in args:
            if arg is None or arg == "":
                raise EmptyArgumentException(f'{arg} cannot be empty')

            if not isinstance(arg,str):
                raise InvalidTypeArgumentException(f'{arg} must be a valid string')

            if not arg.strip():
                raise ArgumentContainsWhiteSpacesException(f'{arg} cannot contain whitespaces')
     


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
        self._validate_objects(playlist)

        if self.search_playlist(self.playlists.get(playlist_name)) is None:

            #add playlist to the dictionary
            self.playlists[playlist.playlist_name] = playlist
        else:
            raise 


    def get_playlist(self,playlist_name:str)->Optional[Playlist] | None:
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
                     
                     ArgumentContainsWhiteSpacesException: if any argument contains whitespaces                   
        
        """
        
        #validate that playlist_name is a valid string
        self._validate_string_arguments(playlist_name)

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
        self._validate_string_arguments(playlist_name)

        if playlist_name in self.playlists:
            return True
        return False

    

