"""
        Song module.

        This module defines the Song class, which represents a music track with its
        metadata, input validation, and unique identifier generation.

        Classes:
            Song: Represents a song with validated attributes and UUID generation.
"""
from exceptions.argument_exceptions import (
    EmptyArgumentException,
    InvalidTypeArgumentException,
    ArgumentContainsWhiteSpacesException,
)
import math
import uuid
from datetime import date

class Song:
    """
        Represents a song entity with validated metadata attributes.
    
        Args:
            song_name (str): The name of the song.
            singer_name (str): The name of the singer or artist.
            genre (str): The music genre of the song.
            duration (int): The duration of the song in seconds.
            release_time (str): The release date or time of the song.
            
    """

    def __init__(self,song_name:str,singer_name:str,genre:str,duration:int,release_time:str):
        """
                Initializes a Song instance after validating all provided arguments.

                Args:
                    song_name (str): The name of the song.

                    singer_name (str): The name of the singer or artist.

                    genre (str): The music genre of the song.

                    duration (int): The duration of the song in seconds (must be > 0).

                    release_time (str): The release date or time of the song.

                Raises:
                    EmptyArgumentException: If any string argument is None or empty.

                    InvalidTypeArgumentException: If string arguments are not strings, or if duration is not a valid integer (or is a boolean).                      

                    ArgumentContainsWhiteSpacesException: If any string argument contains whitespace characters.                        

                    ValueError: If duration is not finite or is less than or equal to 0.
                
        
        """

        #validate initializartion arguments
        self._validate_init_args(song_name,singer_name,genre,duration,release_time)
        self.song_name = song_name
        self.singer_name = singer_name
        self.genre = genre
        self.duration = duration
        self.release_time = release_time
        #generate song's id
        self.song_id = self._generate_id()


    def _validate_init_args(self,song_name:str,singer_name:str,genre:str,duration:int,release_time:str)-> None:
        """
          Validates the initialization arguments passed to the constructor.

            Args:
                song_name (str): The name of the song to validate.

                singer_name (str): The name of the singer to validate.

                genre (str): The genre of the song to validate.

                duration (int): The duration of the song in seconds to validate.

                release_time (str): The release time of the song to validate.

            Raises:
                EmptyArgumentException: If any string field is None or an empty string.

                InvalidTypeArgumentException: If any string field is not of type str, or if duration is a boolean or not an integer.
                    
                ArgumentContainsWhiteSpacesException: If any string field contains whitespace characters.
                    
                ValueError: If duration is not a finite number or is <= 0.                 

        
        """
        
        for field_name, value in (("song_name", song_name), ("singer_name", singer_name),("genre",genre),("release_time",release_time)):
                     if value is None or value == '':
                          raise EmptyArgumentException(f'{field_name} cannot be empty')
                     if not isinstance(value, str):
                          raise InvalidTypeArgumentException(f'{field_name} must be a valid string')
                     
                     #allow whitespaces in the middle since a singer's name can contain e.g. Freddy Mercury
                     if value != value.strip():
                          raise ArgumentContainsWhiteSpacesException(f'{field_name} cannot contain whitespaces')

        #validate that given date is not a future date
        date_in_date_format = date.fromisoformat(release_time)

        if date_in_date_format > date.today():
              raise ValueError('Release date cannot be a future date')
        
                          
        

        if isinstance(duration,bool) or not isinstance(duration,int):
              raise InvalidTypeArgumentException('Duration must be a valid integer and not a boolean')
        elif not math.isfinite(duration):
              raise ValueError('Duration must be a valid finite number')
        elif duration <= 0:
              raise ValueError('Duration cannot be a negative or 0')


    def _generate_id(self) -> uuid.UUID:
            """Generates a unique version 1 UUID for the user."""
            id: str = ''
            try:
                id = uuid.uuid1()
            except Exception as e:
                print(f'An error occured. Cannot generate user id:{e}') 
                raise
            return id

        
        
        

        