"""
   Initializes playlist object and contains the methods to read/load a playlist from the file and write a playlist on the file

"""
import os
from exceptions.file_exceptions import FileDoesNotExistException
from exceptions.argument_exceptions import (
    EmptyArgumentException,
    InvalidTypeArgumentException,
    ArgumentContainsWhiteSpacesException,
)
class File:
    filename: str = ''
    def __init__(self):

        pass



    def validate_filename_argument(self,filename:str):
        """
          Validates whether the given filename is not None, it does not contain whitespaces and it's a valid string
          
          Args:
                filename: filepath (str)

          Returns:
                  None

          Raises:
                      EmptyArgumentException if argument is None  or it's: "" 
                    
                      InvalidTypeArgumentException if variable type is not string
                    
                      ArgumentContainsWhiteSpacesException if input contains whitespaces

        """

        if filename is None or filename == '':
                raise EmptyArgumentException(f'{filename} cannot be empty')
        
        if not isinstance(filename, str):
                raise InvalidTypeArgumentException(f'{filename} must be a valid string')
                   
        if any(char.isspace() for char in filename) or filename.isspace(): 
                raise ArgumentContainsWhiteSpacesException(f'{filename} cannot contain whitespaces')

        
    def _file_exists(self,filename:str)->bool:
        """
           Validates whether the requested file exists or not
           Calls validate_filename_argument() to validate input argument
        
           Args:
                filename: filepath (str)

           Returns:
                   True if file exists

           Raises:
                     FileDoesNotExistException if file does not exist
            
               

        """

        #validate input argument
        self.validate_filename_argument(filename)

        if not os.path.exists(filename):
              raise FileDoesNotExistException('The given file does not exist')

        return True

    def load_playlist(self,filename:str)->None:
          """
                 Reads the given filename and loads the playlist be reading the file if file exists
                 Calls validate_filename_argument() to validate filename input argument
                 Calls _file_exists() to validate whther file exists or not
          """

          #validate input argument
          self.validate_filename_argument(filename)

          #search if file exists
          self._file_exists(filename)

          #read file if exists

          try:
               with open(filename, 'r',encoding="utf-8") as file:
                     read = file.readlines()
                     print(read)

          except (IOError) as e: 
                raise IOError(f'Error cannot load the file: {e}')
          


filname = "C:/Users/Overkill/Desktop/dei_college/year_3/S.E/assignment_2/bi89qc_system_source_code/PLAYLIST-CLI/HOW_TO_RUN.txt"
file = File()

print(file.load_playlist(filname))
