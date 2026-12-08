"""
 PLAYLIST MODULE

"""
import uuid
from song.song import SONG

#import song exceptions
from exceptions.song_exceptions import (SongNotFoundException,SongAlreadyExists)
from exceptions.argument_exceptions import (
    EmptyArgumentException,
    InvalidTypeArgumentException,
    ArgumentContainsWhiteSpacesException,
)
from datetime import date
class PLAYLIST:
    def __init__(self,playlist_name:str,creation_date:str):
        """"""

        self.playlist_name = playlist_name
        self.songs= list[SONG]
        self.creation_date = creation_date 
        self.playlist_id = self._generate_id()

      



    def _validate_init_args(self,playlist_name:str,creation_date:str)-> None:
            """
              Validates the initialization arguments passed to the constructor.
    
                Args:
                    playlist_name (str): The name of the playlist to validate.
       
                    creation_date (str): The creation_date of the playlist to validate.
    
                Raises:
                    EmptyArgumentException: If any string field is None or an empty string.
                           
                    ArgumentContainsWhiteSpacesException: If any string field contains whitespace characters.

                    ValueError: If creation date input points to a future date.
                        
                          
    
            
            """
            
            for field_name, value in (("playlist_name", playlist_name), ("creation_date", creation_date)):
                         if value is None or value == '':
                              raise EmptyArgumentException(f'{field_name} cannot be empty')
                         if not isinstance(value, str):
                              raise InvalidTypeArgumentException(f'{field_name} must be a valid string')
                         
                         #allow whitespaces in the middle since a singer's name can contain e.g. Rock and POP
                         if value != value.strip():
                              raise ArgumentContainsWhiteSpacesException(f'{field_name} cannot contain whitespaces')
    
            #validate that given date is not a future date
            creation_date_in_date_format = date.fromisoformat(creation_date)
    
            if creation_date_in_date_format > date.today():
                  raise ValueError('Creation_date cannot be a future date')


    def _generate_id(self) -> uuid.UUID:
            """Generates a unique version 1 UUID for the user."""
            id: str = ''
            try:
                id = uuid.uuid1()
            except Exception as e:
                print(f'An error occured. Cannot generate user id:{e}') 
                raise
            return id


    def add_song(self,song: SONG)-> None:
           """Add a new song into the playlist"""
           if not isinstance(song, SONG):
                  raise InvalidTypeArgumentException('Invalid song type.')

           if not song in self.songs:
                  self.songs.append(song)
           raise SongAlreadyExists('Song already exists')


    def count_songs(self) -> int:
        """Returns the number of songs which belong in a specific playlist"""
        return len(self.songs)
                  


    def _song_exists(self,song_name:str)->bool:
          """
             Performs a lookup operation in memory to validate whether the given song exists or not.
             It can also easily changed in order to lookup on files and in a database if the app expands in the future.

             Args:
                   song_name: song name (str).

             
             Returns:
                     True if song exists.
                     SongNotFoundException if song does not exist.

             Raises:
                      EmptyArgumentException: If song's name has not been provided.

                      InvalidTypeArgumentException: If song's name is not a valid string.

                      ArgumentContainsWhiteSpacesException: If song's name contains whitespaces.

                      SongNotFoundException: If requested song does not exist.

                      LookupError: If lookup operation fails.
                    
          """

          if song_name is None or song_name == '':
                    raise EmptyArgumentException("You have to specify song's name.")
          if not isinstance(song_name, str):
                    raise InvalidTypeArgumentException("Song's must be a valid string")
                                   
        #allow whitespaces in the middle since a singer's name can contain e.g. Sweet Symphony
          if song_name != song_name.strip():
                    raise ArgumentContainsWhiteSpacesException("Song's name cannot contain whitespaces")


          try:
                 if not song_name in self.songs:
                        raise SongNotFoundException("The requested song does not exist.")
                 else:
                        return True
          except LookupError as e:
                 raise LookupError("Error while searching for the requested song. {e}") from e
                        
                        
                 

    