"""
 PLAYLIST MODULE

"""
import uuid
from song.song import SONG

#import song exceptions
from exceptions.song_exceptions import (SongNotFoundException)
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
            #validate that playlist_name, creation_date are valid string inputs with no whitespaces
            self._validate_str_arguments(playlist_name, creation_date)
    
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
           """
           Adds a new song into the playlist.
           
           On purpose I never check if song already exists since the assignments requires to perform a lookup operation 
           for duplicates  
           
           Args:
                 song -> object from class SONG
           
           Returns:
                    None
           
           Raises:
                   InvalidTypeArgumentException: If song is not an object of class SONG

                    
           """
           if not isinstance(song, SONG):
                  raise InvalidTypeArgumentException('Invalid song type.')

           #on purpose I never check if song already exists since the assignments requires to perform a lookup operation 
           #for duplicate songs
           self.songs.append(song)
           


    def count_songs(self) -> int:
        """Returns the number of songs which belong in a specific playlist"""
        return len(self.songs)


    def _validate_str_arguments(self,*args):
           """
             Validates a dynamic number of string arguments and raises:

             EmptyArgumentException: If argument name is empty
             
             InvalidTypeArgumentException: If argument is not string

             ArgumentContainsWhiteSpacesException: If argument contains null or whitespaces

           """

           for arg in args:
                  if arg is None or arg is "":
                          raise EmptyArgumentException(f"You have to input {arg}.")

                  if not isinstance(arg, str):
                                      raise InvalidTypeArgumentException(f"{arg} must be a valid string")

                  #allow whitespaces in the middle since an argument can contain spaces in the middle if is
                  # song name. e.g. Sweet Symphony
                  if arg != arg.strip():
                                      raise ArgumentContainsWhiteSpacesException(f"{arg} cannot contain whitespaces")

    def _song_exists(self,song_name:str)->bool:
          """
             Performs a lookup operation in memory to validate whether the given song exists or not.
             It can also easily changed in order to lookup on files and in a database if the app expands in the future.

             Args:
                   song_name: song name (str).

             
             Returns:
                     True if song exists.
                     False If requested song does not exist.

             Raises:
                      EmptyArgumentException: If song's name has not been provided.

                      InvalidTypeArgumentException: If song's name is not a valid string.

                      ArgumentContainsWhiteSpacesException: If song's name contains whitespaces.

                      LookupError: If lookup operation fails.
                    
          """

          #validate that song name is not null, does not contain whitespaces and it's a valid string
          self.validate_str_arguments(song_name)


          try:
                 if not song_name in self.songs:
                        return False
                 else:
                        return True
          except LookupError as e:
                 raise LookupError("Error while searching for the requested song. {e}") from e


    def remove_all_songs(self,playlist_name: str)-> None:
           """
              Removes all songs from the given playlist
              
              Args:
                    playlist_name: (str), specify from which playlist to remove all songs.

              Returns: 
                         None
              
              Raises:

               
                       
                        EmptyArgumentException: If argument name is empty
                                    
                        InvalidTypeArgumentException: If argument is not string
                       
                        ArgumentContainsWhiteSpacesException: If argument contains null or whitespaces
                      

           """

           #validate that playlist_name is a valid string with no whitespaces
           self._validate_str_arguments(playlist_name)

           
           #validate that playlist is not empy
           if self.count_songs() > 0:
                   #if a real DB was exist the operation would be a sql query to remove the songs
                   self.songs.clear() 
                   print(f'All songs from {playlist_name} have been removed')
           else:
                   #raise an error if playlist is empty
                   raise  SongNotFoundException('This playlist has no songs')

    def remove_song(self,song_name:str)-> None:
            """
               Removes a requested song from a playlist.

               Validates whether requested song actually exists.

               Playlist 

               Returns:
                        None

               Raises:
                       
                                      
                        EmptyArgumentException: If song_name is empty
                                                   
                        InvalidTypeArgumentException: If song_name is not a string
                                      
                        ArgumentContainsWhiteSpacesException: If song_name contains null or whitespaces                     

            
            """
            #validate that playlist_name and song_name are valid strings with no whitespaces
            self._validate_str_arguments(song_name)

            if self._song_exists():
                    self.songs.remove(song_name)
                    print(f'{song_name} has been deleted!')
            else:
                    raise SongNotFoundException(f'{song_name} does not exist')



    def sort_songs_by_name_ascendingly(self,playlist_name:str)-> list[SONG]:
        """
               Sorts songs by ascending order if more than one song exists

               Else returns that there's only one song available
               
               Args:
                      None
               
               Raises:
                       SongNotFoundException: If no song found


            
        """
        #validate that playlist_name is a valid string with no whitespaces
        self._validate_str_arguments(playlist_name)

        if self.count_songs() > 1:
                #use a lambda expression to access list and sort by song name. sorting happens in lowercase
                self.songs.sort(key=lambda s: s.song_name.lower()) 
        elif self.count_songs == 1:
                print(f"There's only one song in {playlist_name}")
        else:
                raise SongNotFoundException(f'Currently there are no songs in {playlist_name}')



    


          
                        
                        
                 

    