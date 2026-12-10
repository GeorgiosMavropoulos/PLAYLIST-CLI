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
from playlist_manager.playlist_manager import Playlist_Manager
class File:
    filename: str = ''
    def __init__(self):

        self.p_manager = Playlist_Manager()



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

                     EmptyArgumentException if argument is None  or it's: "" 
                                         
                     InvalidTypeArgumentException if variable type is not string
                                         
                     ArgumentContainsWhiteSpacesException if input contains whitespaces
            
               

        """

        #validate input argument
        self.validate_filename_argument(filename)

        if not os.path.exists(filename):
              raise FileDoesNotExistException('The given file does not exist')

        return True

    def load_playlist(self,filename:str)->str:
          """
                 Reads the given filename and loads the playlist be reading the file if file exists
                 Calls validate_filename_argument() to validate filename input argument
                 Calls _file_exists() to validate whther file exists or not

                 Returns:
                          PLAYLIST object

                 Raises:
                
                        FileDoesNotExistException if file does not exist
                 
                        EmptyArgumentException if argument is None  or it's: "" 
                                                          
                        InvalidTypeArgumentException if variable type is not string
                                                          
                        ArgumentContainsWhiteSpacesException if input contains whitespaces
                          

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

    #add playlist object
    def export_playlist(self,filename:str,data:str)->None:
          """
            Writes a playlist into the given filename
            Calls validate_filename_argument() to validate filename input argument
          

            Args:
                   filename: filename to write playlist (str)

            Returns:
                   None

            Raises:
                            
                    FileDoesNotExistException if file does not exist
                             
                    EmptyArgumentException if argument is None  or it's: "" 
                                                                      
                    InvalidTypeArgumentException if variable type is not string
                                                                      
                    ArgumentContainsWhiteSpacesException if input contains whitespaces
                    
          """

          #validate input argument
          self.validate_filename_argument(filename)
          
      

          try:
                with open(filename, 'a',encoding='utf-8') as file:
                      file.write(data)
                      print("Saved here:", os.path.abspath(filename))
          except IOError as e:
                raise IOError(f'Error, cannot write the data: {e}')


    def load_playlist(self,filename:str)->None:
          """   
              Reads Playlist's details from the given file and calls playlist_manager to load it in memory.

          
          """


    def delete_file(self,filename:str)->None:
          """
             Delete the given playlist
             Calls validate_filename_argument() to validate filename input argument
             Calls _file_exists() to validate whther file exists or not

             Returns:
                      None
            
            Raises:
                                        
                    FileDoesNotExistException if file does not exist
                                         
                    EmptyArgumentException if argument is None  or it's: "" 
                                                                                  
                    InvalidTypeArgumentException if variable type is not string
                                                                                  
                    ArgumentContainsWhiteSpacesException if input contains whitespaces

          """

          #validate input argument
          self.validate_filename_argument(filename)
          
          #search if file exists
          self._file_exists(filename)

          try:
                os.remove(filename)
                print('File deleted!')

          except IOError as e:
                raise IOError(f'Error, cannot delete the file')          



