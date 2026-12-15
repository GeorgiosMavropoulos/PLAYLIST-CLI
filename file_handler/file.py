"""
      File management module for playlist persistence.

      This module defines the `File` class, which provides validation and file I/O
      operations for loading, exporting, and deleting serialized playlist files.

      Classes:
      File: Handles reading, writing, validating, and deleting playlist files.
"""
import os
from pathlib import Path
from exceptions.file_exceptions import FileDoesNotExistException,InvalidFileTypeException
from exceptions.argument_exceptions import (
    EmptyArgumentException,
    InvalidTypeArgumentException,
    ArgumentContainsWhiteSpacesException,
)
from typing import Any

class File:
    filename: str = ''
    def __init__(self):

        self.filename = self.filename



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

                      InvalidFileTypeException if file's suffix isn't .txt

        """
        ##allowed file's extensions
        allowed_suffixes = {".txt", ".csv", ".md", ".json"}

        if filename is None or filename == '':
                raise EmptyArgumentException(f'{filename} cannot be empty')
        
        if not isinstance(filename, str):
                raise InvalidTypeArgumentException(f'{filename} must be a valid string')
                   
        if any(char.isspace() for char in filename) or filename.isspace(): 
                raise ArgumentContainsWhiteSpacesException(f'{filename} cannot contain whitespaces')

        if not Path(filename).suffix.lower() in allowed_suffixes:
              raise InvalidFileTypeException('Please provide a valid file extension (.txt,.csv,.md,.json).')

        
    def _file_exists(self,filename:str)->bool:
        """
           Validates whether the requested file exists or not
           Calls validate_filename_argument() to validate input argument
           Accepts only txt files
        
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

    def load_playlist(self,filename:str)->list[str]:
          """
                 Reads the given filename and loads the playlist be reading the file if file exists
                 Calls validate_filename_argument() to validate filename input argument
                 Calls _file_exists() to validate whether file exists or not. It returns a list
                 with playlist's details which I will save them outside of the class in a playlist object 
                 and later into playlist_manager's add playlist

                 Returns:
                          list[str]: the list with playlist's details.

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
          playlist = []
          try:
               with open(filename, 'r',encoding="utf-8") as file:
                     read = file.readlines()
                     for line in read:
                           #read each line separately and exclude the empty lines
                           if line.strip():
                              playlist.append(line.strip())

               return playlist
          except (IOError) as e: 
                raise IOError(f'Error cannot load the file: {e}')

   
    def export_playlist(self,filename:str,data:dict[str,Any])->None:
          """
            Writes a playlist into the given filename
            Calls validate_filename_argument() to validate filename input argument
          

            Args:
                   filename: filename to write playlist (str)

                   data: playlist's data (dict[str,str]) 

            Returns:
                   None

            Raises:
                            
                    FileDoesNotExistException if file does not exist
                             
                    EmptyArgumentException if argument is None  or it's: "" or if data is empty
                                                                      
                    InvalidTypeArgumentException if variable type is not string
                                                                      
                    ArgumentContainsWhiteSpacesException if input contains whitespaces
                    
          """

          #validate input argument
          self.validate_filename_argument(filename)
          
          if data is None or (isinstance(data, dict) and len(data) == 0):
                  raise EmptyArgumentException("There is nothing to export")
          if not isinstance(data, dict):
                  raise InvalidTypeArgumentException("data must be a dict")

          try:
                with open(filename, 'w',encoding='utf-8') as file:
                      #break the dictionary into str since write() accepts only strings
                      for k,v in data.items():
                        #keep only the value since I am going to export it via playlist_manager which saves them
                        #in format key = playlist name, value= Playlist object
                        file.write("\n") 
                        file.write("\n".join(v.export_playlists()) + "\n")
                      print("Saved here:", os.path.abspath(filename))
          except IOError as e:
                raise IOError(f'Error, cannot write the data: {e}')


  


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





