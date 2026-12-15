"""
    Song management module.

    This module defines the `Song` class, which represents a music track with
    validated metadata attributes, update operations, and unique identifier
    generation.


    
"""
from exceptions.argument_exceptions import (
    EmptyArgumentException,
    InvalidTypeArgumentException,
    ArgumentContainsWhiteSpacesException,
)
import math
import uuid
from typing import Optional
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
                    release_time should be inserted in ISO format, e.g. 2024-11-10

                Raises:
                    EmptyArgumentException: If any string argument is None or empty.

                    InvalidTypeArgumentException: If string arguments are not strings, or if duration is not a valid integer (or is a boolean).                      

                    ArgumentContainsWhiteSpacesException: If any string argument contains whitespace characters.                        

                    ValueError: If duration is not finite or is less than or equal to 0.
                
        
        """

        #validate initializartion arguments
        self._validate_str_arguments(song_name=song_name,singer_name=singer_name,genre=genre)
        self._validate_duration(duration)
        self._validate_release_date(release_time=release_time)
        self.song_name = song_name
        self.singer_name = singer_name
        self.genre = genre
        self.duration = duration
        self.release_time = release_time
        #generate song's id
        self.song_id = self._generate_id()


    
    
    def _validate_str_arguments(self,**kwargs):
               """
                 Validates a dynamic number of string arguments and raises:
    
                 EmptyArgumentException: If argument name is empty
                 
                 InvalidTypeArgumentException: If argument is not string
    
                 ArgumentContainsWhiteSpacesException: If argument contains null or whitespaces
    
               """
    
               for name,value in kwargs.items():
                      if value is None or value == "":
                              raise EmptyArgumentException(f"You have to input {name}.")
    
                      if not isinstance(value, str):
                                          raise InvalidTypeArgumentException(f"{name} must be a valid string")
    
                      #allow whitespaces in the middle since an argument can contain spaces in the middle if is
                      # song name. e.g. Sweet Symphony
                      if value != value.strip():
                                          raise ArgumentContainsWhiteSpacesException(f"{name} cannot contain whitespaces. Your input is:{value!r}")


    def _validate_duration(self, duration: int) -> None:
        """
            Validates the duration argument of a song.

            Args:
                duration (int): The duration of the song in seconds to validate.

            Returns:
                None

            Raises:
                InvalidTypeArgumentException: If duration is a boolean or not a valid integer.

                ValueError:
                            If duration is not a finite number.
                            If duration is less than or equal to 0.
        """
        if isinstance(duration, bool) or not isinstance(duration, int):
            raise InvalidTypeArgumentException('Duration must be a valid integer and not a boolean')
        elif not math.isfinite(duration):
            raise ValueError('Duration must be a valid finite number')
        elif duration <= 0:
            raise ValueError('Duration cannot be a negative or 0')


        

    def _validate_release_date(self, release_time: str) -> None:
        """
            Validates the release date argument of a song.
            release_time should be inserted in ISO format, e.g. 2024-11-10

            Args:
                release_time (str): The release date of the song in ISO format (YYYY-MM-DD).

            Returns:
                None

            Raises:
                EmptyArgumentException: If release_time is None or an empty string.

                InvalidTypeArgumentException: If release_time is not of type str.

                ArgumentContainsWhiteSpacesException: If release_time contains leading or trailing whitespaces.

                ValueError:
                            If release_time is not in a valid ISO format (YYYY-MM-DD).
                            If release_time is a future date.
        """
        self._validate_str_arguments(release_time=release_time)

        try:
            date_in_date_format = date.fromisoformat(release_time)
        except ValueError:
            raise ValueError('Release date must be in valid YYYY-MM-DD format')

        if date_in_date_format > date.today():
            raise ValueError('Release date cannot be a future date')

        


    def _generate_id(self) -> uuid.UUID:
            """Generates a unique version 1 UUID for the user."""
            id: str = ''
            try:
                id = uuid.uuid1()
            except Exception as e:
                print(f'An error occured. Cannot generate user id:{e}') 
                raise
            return id


    def update_song(self,new_song_name:Optional[str]= None, new_singer_name:Optional[str]= None, 
                    new_genre:Optional[str]= None,new_duration:Optional[int]= None,
                    new_release_date:Optional[str]= None,)-> None:
            """
                Updates song details.This method will only be called if the song exists in the PLAYLIST.
                Playlist contains a method get_song(song_name). Only if get_song(song_name) returns a song object,
                this object can be used to call this method, otherwise it won't work.      
                It first checks if the inputs are None and then validates against falsed inputs. Then it uses 
                a new if group to delegate the updated values to the song only to the ones who are not None. 
                This way it avoids to update the first value and crash in the second one.     

                Args:
                       
                        
                        new_song_name: new song's name (str or None)

                        singer_name: new singer's name (str or None)

                        genre: new genre (str or None)

                        duration: new duration (integer or None)

                        release_date: new release date (str or None)

                Returns:
                            None
                
                Raises:
                       
                        EmptyArgumentException: If any string field is None or an empty string.
                      
                        InvalidTypeArgumentException: If any string field is not of type str, or if duration is a boolean or not an integer.
                                          
                        ArgumentContainsWhiteSpacesException: If any string field contains whitespace characters.
                                          
                        ValueError: 
                                    If duration is not a finite number or is <= 0.        
                                    If date is a future date         
                        
            """

            #only if arguments are not None run the validation methods.
            if new_song_name is not None:
                #validate song's name
                self._validate_str_arguments(new_song_name=new_song_name)               
                

            if new_singer_name is not None:
                #validate singer's name
                self._validate_str_arguments(new_singer_name=new_singer_name)
                

            if new_genre is not None:

                #validate genre input
                self._validate_str_arguments(new_genre=new_genre)
                

            if new_duration is not None:

                #validate duration input
                self._validate_duration(new_duration)               
                

            if new_release_date is not None:
                #validate release date
                self._validate_release_date(new_release_date)
                
            #if all inputs have been validated I create a new if group to delegate the new values.
            if new_song_name is not None:
                   #change song_name
                   self.song_name = new_song_name

            if new_singer_name is not None:
                  #change singer's name
                  self.singer_name = new_singer_name

            if new_genre is not None:
                #change genre's name
                self.genre = new_genre

            if new_duration is not None:
                  #change duration
                  self.duration = new_duration

            if new_release_date is not None:
                  #change release date
                  self.release_time = new_release_date                   
                  

            print('Song updated')


    def __str__(self) -> str:
        """
            Returns a human-readable string representation of the Song instance.

            Returns:
                str: Formatted details of the song.
        """
        return (
            f"'{self.song_name}' by {self.singer_name} | "
            f"Genre: {self.genre} | "
            f"Duration: {self.duration}s | "
            f"Released: {self.release_time}"
        )



