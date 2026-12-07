"""
 PLAYLIST MODULE

"""
from song.song import SONG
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
        self.song= SONG
        self.creation_date = creation_date 



    def _validate_init_args(self,playlist_name:str,creation_date:str)-> None:
            """
              Validates the initialization arguments passed to the constructor.
    
                Args:
                    playlist_name (str): The name of the playlist to validate.
       
                    creation_date (str): The creation_date of the playlist to validate.
    
                Raises:
                    EmptyArgumentException: If any string field is None or an empty string.
                           
                    ArgumentContainsWhiteSpacesException: If any string field contains whitespace characters.
                        
                          
    
            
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
