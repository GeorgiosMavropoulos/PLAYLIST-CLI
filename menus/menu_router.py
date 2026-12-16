"""
MenuRouter module.

The MenuRouter class connects the user's menu choices to the application's logic.
It receives the main menu, the playlist manager and the file handler (dependency
injection), and maps each menu option to a method that prompts the user for input,
delegates the work to the Playlist_Manager, Playlist, Song or File classes, and
prints the result.

Menu options:
    0.  Exit the application.
    1.  Load playlists from a file.
    2.  Add a song to a playlist.
    3.  Update a song's details.
    4.  Rename a playlist.
    5.  Remove a playlist and all its songs.
    6.  Remove a song from a playlist.
    7.  Display duplicated songs across playlists.
    8.  Sort playlists by name ascendingly.
    9.  Sort songs in each playlist by name ascendingly.
    10. Shuffle songs in each playlist.
    11. Display all playlists.
    12. Export playlists and their songs to a file.

Error handling:
    Business logic classes raise custom exceptions (e.g. PlaylistNotFoundException,
    DuplicatePlaylistException, SongNotFoundException and the argument/file exceptions).
    The route method catches them and prints their message, so invalid input returns the
    user to the main menu instead of crashing the program.

"""
import sys
import datetime
from exceptions.song_exceptions import SongNotFoundException 
from exceptions.argument_exceptions import (
    EmptyArgumentException,
    InvalidTypeArgumentException,
    ArgumentContainsWhiteSpacesException,
    
)
from exceptions.playlist_exceptions import PlaylistNotFoundException, EmptyPlaylistException, DuplicatePlaylistException
from exceptions.file_exceptions import (FileDoesNotExistException,InvalidFileTypeException)
from menus.menu_input_helper import InputHelper

class MenuRouter:
    def __init__(self, main_menu, playlist_manager, file):

        #validate that inputs are actually objects
        
        self.main_menu = main_menu
        self.playlist_manager = playlist_manager
        self.file = file
        self.input_helper = InputHelper() #create an object to access input helper methods

        #each selections points to a method
        self._routes = {
            1: self.load_playlist,
            2: self.add_song,
            3: self.update_song,
            4: self.rename_playlist,
            5: self.remove_playlist,
            6: self.remove_song_from_playlist,
            7: self.display_duplicate_songs,
            8: self.sort_playlists_by_name_ascendingly,
            9: self.sort_songs_in_each_playlist_ascendingly,
            10:self.shuffle_songs_in_each_playlist,
            11:self.display_all_playlists,
            12:self.export_playlist_and_their_songs,
            0:self.exit_application,
           
            
        }

    def run(self) -> None:
        """
           Runs the routing functionality
        """
        while True:
            choice = int(self.main_menu.display_main_menu())
            
            self.route(choice)

    def route(self, choice: int) -> None:
        """
            Routes the selected actions
        """
        action = self._routes[choice]
        try:
            action()

        #catch exceptions and print the message to avoid crashing the app
        except (ValueError, TypeError, InvalidTypeArgumentException,
                FileDoesNotExistException, InvalidFileTypeException,
                EmptyArgumentException, ArgumentContainsWhiteSpacesException,
                PlaylistNotFoundException, EmptyPlaylistException, DuplicatePlaylistException,SongNotFoundException) as e:
            print(e)

    def load_playlist(self) -> None:
        """ 
            Calls load_playlist_action from playlist_manager
            Validates against invalid filename inputs (e.g. empty inputs)

            Raises:
                   
         """
        
        try:
            #use the input helper to validate against empty or invalid inputs
            filename = self.input_helper.get_non_empty_input('Please provide the name of the file to load the playlist: ',"filename")
            
           
            self.playlist_manager.load_playlist_action(filename)
            #print the playlists so user can view them
            print("--------------------------------------------------------------------------")
            print(self.playlist_manager.display_all_playlists())

        except (ValueError,TypeError,InvalidTypeArgumentException,FileDoesNotExistException,InvalidTypeArgumentException,InvalidFileTypeException,EmptyArgumentException,
                ArgumentContainsWhiteSpacesException,DuplicatePlaylistException,PlaylistNotFoundException,EmptyArgumentException,FileDoesNotExistException,InvalidFileTypeException) as e:
            print(e)

        finally:   
            key = input("Press any key to return to the main menu: ")
            self.main_menu.clear_console()
    def add_song(self)-> None:
        """
           Gets user's input to add a new song.
           Calls add_song from playlist manager to add a new song to a selected playlist
        """
        try:
            #display all playlists so user can select
            print("--------------------------------------------------------------------------")
            print(self.playlist_manager.display_all_playlists())

            #method validates internally for invalid inputs (e.g. none string etc) but to harden the code I also added validations here.
            #use the input helper to validate against empty or invalid inputs
            playlist_name = self.input_helper.get_non_empty_input("Insert playlist's name: ","Playlist name")

            #call _playlist_exists() from playlist_manager to stop the flow if playlsit does not exist
            while not self.playlist_manager._playlist_exists(playlist_name):
                print("Playlist does not exist. Please provide a valid playlist's name.")
                playlist_name = self.input_helper.get_non_empty_input("Insert playlist's name: ","Playlist name")
                           
            #use the input helper to validate against empty or invalid inputs
            song_name = self.input_helper.get_non_empty_input("Insert song's name: ","Song name")
            #use the input helper to validate against empty or invalid inputs
            singer_name = self.input_helper.get_non_empty_input("Insert singer's name: ","Singer name")
            #use the input helper to validate against empty or invalid inputs
            genre = self.input_helper.get_non_empty_input("Insert genre name: ","Genre")

            #if duration is not a valid number (e.g. 100) force user to add a valid input using the helper get_positive_int method. 
           
            duration = self.input_helper.get_positive_int("Insert duration in seconds (e.g. 300): ","Duration")            

            #call get_valid_iso_date from input helper to validate against invalid date formats
            release_date = self.input_helper.get_valid_iso_date("Insert release date in ISO format (e.g. YYYY-MM-DD): ","Release date")

            #call add_song_to_playlist from playlist_manager to apply logic
            playlist = self.playlist_manager.add_song_to_playlist(playlist_name,song_name,singer_name,genre,duration,release_date)

            print("--------------------------------------------------------------------------")
            print("Displaying the playlist with the new song added")
            print(playlist)

        #catch all exceptions from song,playlist and playlist manager
        except (PlaylistNotFoundException,InvalidTypeArgumentException,EmptyArgumentException,ArgumentContainsWhiteSpacesException,ValueError,TypeError) as e:
            print(e)
        finally:

            key = input("Press any key to return to the main menu: ")
            self.main_menu.clear_console()


    def update_song(self)->None:
        """
          Updates a song if exists. Asks from users to select a playlist and prints the playlists with all its songs on screen.
          Users can choose a song. Calls get_song() from Playlist and if song exists requests from users to input new song details.
          Users can update which inputs they want and leave the other None. 
          Since pressing enter == "" I run a validation to update it to None so song.update_song do not crash.
          Class functions validate against falsed inputs
        
        """
        try:

            #display all the playlists with the songs so user can choose
            playlists = self.playlist_manager.display_all_playlists()
            print("--------------------------------------------------------------------------")
            
            print(playlists)
            #use the input helper to validate against empty or invalid inputs
            playlist_name = self.input_helper.get_non_empty_input("Insert playlist's name: ","Playlist name")
            
            
            #validate that playlist actually exists
            #call _playlist_exists() from playlist_manager to stop the flow if playlsit does not exist
            while not self.playlist_manager._playlist_exists(playlist_name):
                    print("Playlist does not exist. Please provide a valid playlist's name.")
                    playlist_name = self.input_helper.get_non_empty_input("Insert playlist's name: ","Playlist name")

            #get playlist
            playlist = self.playlist_manager.get_playlist(playlist_name)

           
            #if playlist exists select a song
            song_name = self.input_helper.get_non_empty_input("Insert song's name to update: ","Song name")
            #find the song object in playlist.songs (or None if not found)
            selected_song = next((song for song in playlist.songs if song.song_name == song_name), None)

            while selected_song is None:
                print("Song does not exist. Please choose a valid song.")
                song_name = self.input_helper.get_non_empty_input("Insert song's name to update: ", "Song name")
                selected_song = next((song for song in playlist.songs if song.song_name == song_name), None)
                            
            #fetch the song
            song = playlist.get_song(song_name)

            #if song exists update its fields

            print("You can choose to update your desired song's field. Leave empty any field you do not want to update")

             #I do not add input validations here since users can update only the wanted inputs and leave the other blank.
            new_song_name_input = input("Insert new song name: (press enter if you want to skip it): ")

            #convert the input to None if user presses enter
            new_song_name = None if new_song_name_input == "" else new_song_name_input
            

            new_singer_name_input  = input("Insert singer's name (press enter if you want to skip it): ")

            #convert the input to None if user presses enter
            new_singer_name = None if new_singer_name_input == "" else new_singer_name_input

            new_genre_input  = input("Insert genre (press enter if you want to skip it): ")

            #convert the input to None if user presses enter
            new_genre = None if new_genre_input == "" else new_genre_input
            
            new_duration = None
            while True:
                new_duration_input = input("Insert duration (format: 100, press Enter to skip): ").strip()
                if not new_duration_input:  # skip if user pressed enter. it means user does not want to update duration.
                    break
                if new_duration_input.isdigit() and int(new_duration_input) > 0:  #if new duration input is digit and > than zero save it.
                    new_duration = int(new_duration_input)
                    break
                 #return an error message if duration input is invalid
                print("Duration must be greater than 0 (or press Enter to skip).") 


            while True:
                new_release_date_input = input("Insert release date (format YYYY-MM-DD) (press enter if you want to skip it): ")
                #if user pressed enter brake the loop
                #convert the input to None if user presses enter
                new_release_date = None if new_release_date_input == "" else new_release_date_input
                if not new_release_date_input:
                    break
                #validate that date is formatted correct if user input a value 
                
                try:
                    if len(new_release_date_input) == 10:
                        datetime.date.fromisoformat(new_release_date_input)
                        new_release_date = new_release_date_input
                        break  # if release date is valid exit the loop  

                #catch the error from isoformat function and ignore it to continue to the print
                except ValueError:
                    pass             
                #print the error message if user tried to input date and it was in wrong format
                print("Release date must be in valid YYYY-MM-DD format (e.g. 2024-05-15), or press Enter to skip.")       


            #update song
            #Will handle validations internally too. Code is bullet-proof
            song.update_song(new_song_name,new_singer_name,new_genre,new_duration,new_release_date)

            print("--------------------------------------------------------------------------")
            print("Printing the playlist to see the updated song")
            print(playlist) #print the playlist to confirm update
        except (PlaylistNotFoundException,SongNotFoundException,EmptyPlaylistException,EmptyArgumentException,InvalidTypeArgumentException,ArgumentContainsWhiteSpacesException,ValueError) as e:
            print(e)
        finally:
            key = input("Press any key to return to the main menu: ")
            self.main_menu.clear_console()



    def rename_playlist(self)->None:
        """
            Displays all available playlists.
            Requests from users to input their playlist's name to change.
            Calls get_playlist(playlist_name) from Playlist_Manager class and delegate result to an object. 
            This method returns the playlist if exists else it returns an error message. 
            If exists calls rename_playlist from Playlsit_Manager to rename the playlist and then prints playlist's details on screen.
            All validatations against invalid inputs happpen inside the methods.


        """
        try:
            #display available playlists. if no playlist exists it returns an error message.
            print("--------------------------------------------------------------------------")
            print(self.playlist_manager.display_all_playlists())

            #get the playlist user wants to change
            #use the input helper to validate against empty or invalid inputs
            playlist_name = self.input_helper.get_non_empty_input("Insert playlist's name: ","Playlist name")

            #get the playlist if exists
            #call _playlist_exists() from playlist_manager to stop the flow if playlsit does not exist
            while not self.playlist_manager._playlist_exists(playlist_name):
                        print(f"{playlist_name} does not exist. Please provide a valid playlist's name.")
                        playlist_name = self.input_helper.get_non_empty_input("Insert playlist's name: ","Playlist name")
            
            #get playlist
            playlist = self.playlist_manager.get_playlist(playlist_name)

            #get new name
            new_playlist_name = self.input_helper.get_non_empty_input(f"Insert new name for the playlist `{playlist_name}` ","New playlist name")

            #rename playlist
            self.playlist_manager.rename_playlist(playlist.playlist_name,new_playlist_name)

            print("--------------------------------------------------------------------------")
            print("Printing the playlist to see it has been renamed")
            print(playlist)

        #print the exceptions instead of raising them
        except (ValueError,TypeError,InvalidFileTypeException, EmptyArgumentException, ArgumentContainsWhiteSpacesException, PlaylistNotFoundException, EmptyPlaylistException) as e:
            print(e)

        #display the option to return to menu after an exception to avoid brutal redirections
        finally:
            key = input("Press any key to return to the main menu: ")
            self.main_menu.clear_console()

    def remove_playlist(self)->None:
        """
           Calls playlist_manager.delete_playlist(playlist_name). delete_playlist() internally validates against invalid argument inputs 
           and validates if playlist exists. If playlist is available in memory it removes all songs and the playlist.
             It prints a success message if succeeds
        """
        try:
            #display playlists so user can pick his favorite to delete
            print("--------------------------------------------------------------------------")
            print(self.playlist_manager.display_all_playlists())
            #prompt user to choose a playlist
            #use the input helper to validate against empty or invalid inputs
            playlist_to_delete = self.input_helper.get_non_empty_input("Insert playlist's name: ","Playlist name")

            #verify the playlist actually exists
            #call _playlist_exists() from playlist_manager to stop the flow if playlsit does not exist
            while not self.playlist_manager._playlist_exists(playlist_to_delete):
                    print(f"{playlist_to_delete} does not exist. Please provide a valid playlist's name.")
                    playlist_to_delete = self.input_helper.get_non_empty_input("Insert playlist's name: ","Playlist name")


            #call the method to delete the playlist from memory
            self.playlist_manager.delete_playlist(playlist_to_delete)

            if len(self.playlist_manager.playlists) > 0:
                #re-print the playlists to verify the deletion
                print("--------------------------------------------------------------------------")
                print('Printing the playlists again to verify deletion.')
                print(self.playlist_manager.display_all_playlists())

        #print the exceptions instead of raising them
        except (ValueError,TypeError,InvalidFileTypeException, EmptyArgumentException, ArgumentContainsWhiteSpacesException, PlaylistNotFoundException, EmptyPlaylistException) as e:
                print(e)
        finally:
            key = input("Press any key to return to the main menu: ")
            self.main_menu.clear_console()

    def remove_song_from_playlist(self)->None:
        """
            Removes a song from a given playlist if playlist and song exist.
            Displays all playlists so the user can choose. Prompts user to input playlist's name 
            to delete. If playlist does not exist raises an exception.
            Prompts user to input song's name to delete. If song does not exist in selected playlist
            raises an error. If song was deleted it returns a message to aknowledge users and prints
            again the playlists.
        
        """

        #display all playlists
        print("--------------------------------------------------------------------------")
        try:
            print(self.playlist_manager.display_all_playlists())

            #request user to select a playlist to remove a song
            #use the input helper to validate against empty or invalid inputs
            playlist_name = self.input_helper.get_non_empty_input("Insert playlist's name: ","Playlist name")

            #if playlist does not exist, force user to input a valid playlist
            #call _playlist_exists() from playlist_manager to stop the flow if playlsit does not exist
            while not self.playlist_manager._playlist_exists(playlist_name):
                        print(f"{playlist_name} does not exist. Please provide a valid playlist's name.")
                        playlist_name = self.input_helper.get_non_empty_input("Insert playlist's name: ","Playlist name")

            #fetch playlist object
            #will raise an error if playlist does not exist
            playlist = self.playlist_manager.get_playlist(playlist_name)

            if playlist.count_songs() ==0:
                    raise SongNotFoundException("This playlist is empty")
                    

            #print playlist information
            print(playlist)        

            #request user to choose which song to delete
            song_to_delete = self.input_helper.get_non_empty_input("Select a song to delete: ","Song")

            #force user to insert a correct song if song does not exist.
            #find the song object in playlist.songs (or None if not found)
            #validation happens also inside delete method but I write defensive code and I also want to catch the errors here
            #and avoid brutally cut offs.
            selected_song = next((song for song in playlist.songs if song.song_name == song_to_delete), None)
            
            while selected_song is None:
                print(f"{song_to_delete} does not exist. Please choose a valid song.")
                song_to_delete = self.input_helper.get_non_empty_input("Insert song's name to delete: ", "Song name")
                selected_song = next((song for song in playlist.songs if song.song_name == song_to_delete), None)

            #call remove_song to delete the selected song
            #will raise an error if song does not exists
            #validates against invalid input parameters
            playlist.remove_song(song_to_delete)

            #print again the playlist to verify deletion
            print("--------------------------------------------------------------------------")
            print("Printing playlist to verify deletion")
            print(playlist)
        except (ValueError,TypeError,InvalidFileTypeException, SongNotFoundException, EmptyArgumentException, ArgumentContainsWhiteSpacesException, PlaylistNotFoundException, EmptyPlaylistException) as e:
            print(e)

        finally:            
            key = input("Press any key to return to the main menu: ")
            self.main_menu.clear_console()


    def display_duplicate_songs(self)->None:
        """
            Calls find_duplicate_songs which searches for duplicates inside the dictionary. 
            If no playlist exists it returns an error message.
            If it does not contain duplicate songs it informs users, otherwise returns the duplicate ones.

        
        """
        try:

            #search for duplicate songs and display them if any
            self.playlist_manager.find_duplicate_songs()

        except (PlaylistNotFoundException,SongNotFoundException,EmptyPlaylistException) as e:
             print(e)

        finally:
            key = input("Press any key to return to the main menu: ")
            self.main_menu.clear_console()


    def sort_playlists_by_name_ascendingly(self)->None:
        """
            Sorts all playlists by name ascendingly
            Calls sort_playlists_ascendingly from playlist_manager
            sort_playlists_ascendingly validates whether there are playlists and raises an error if not.
            If only one playlist exists it informs user that there's nothing to sort since only one playlist exists
            Finally it calls display_all_playlists() from playlist manager in order to show that playlists have been sorted
        """
        try:

            #call sort_playlists_ascendingly()
            self.playlist_manager.sort_playlists_ascendingly()

            #display all the playlists
            print("--------------------------------------------------------------------------")
            print(self.playlist_manager.display_all_playlists())
        except (PlaylistNotFoundException,EmptyPlaylistException,DuplicatePlaylistException) as e:
             print(e)
        finally:
            key = input("Press any key to return to the main menu: ")
            self.main_menu.clear_console()


    
    def sort_songs_in_each_playlist_ascendingly(self)->None:
        """
            Sorts songs in a playlist if songs exists and songs > 1.
            Otherwise it prints an error message or indicating that there's nothing to sort since there's only 1 song.
            Calls sort_songs_action() from playlist_manager.
            This function performs all the validation.
            Displays the songs before sorting and after sorting
        """
        try:

            
            #validate that atleast one playlist exists
            try:
                if len(self.playlist_manager.playlists) >= 1:
                    #display songs before sorted
                    print("------BEFORE SORTING------")
                    print(self.playlist_manager.display_all_playlists())
            except (PlaylistNotFoundException):
                        pass  
                     
            #sort songs by name ascendingly
            if self.playlist_manager.sort_songs_action():
                     
                print("------AFTER SORTING------")
                print(self.playlist_manager.display_all_playlists())           
                print("-------------------------------------------------------------")
           
            

        except (PlaylistNotFoundException,EmptyPlaylistException,DuplicatePlaylistException,SongNotFoundException) as e:
            print(e)
        finally:
            key = input("Press any key to return to the main menu: ")
            self.main_menu.clear_console()

    def shuffle_songs_in_each_playlist(self)->None:
        """
           Shuffles all songs across all playlists using playlist_manager's
           shuffle_songs_action method. Internally the method calls shuffle_songs(songs) 
           from playlist class.
           Both methods internally validate against playlists without songs or not available
           playlists.
           Prints the playlist before shuffle and after shuffling.
        """

        #display songs before shuffled
        print("------BEFORE SHUFFLED------")
        print(self.playlist_manager.display_all_playlists())

        #shuffle songs
        self.playlist_manager.suffle_songs_action()
        print("------AFTER SHUFFLED------")
        print(self.playlist_manager.display_all_playlists())

        key = input("Press any key to return to the main menu: ")
        self.main_menu.clear_console()

        
    


    def display_all_playlists(self)->None:
        """
            Displays all playlists if exists, otherwise it returns an error message.
            Calls self.playlist_manager.display_all_playlists()
        """
        try:
            print("--------------------------------------------------------------------------")
            print(self.playlist_manager.display_all_playlists())
        except (PlaylistNotFoundException,EmptyPlaylistException) as e:
             print(e)
        finally:
            key = input("Press any key to return to the main menu: ")
            self.main_menu.clear_console()


    def export_playlist_and_their_songs(self)->None:
        """
            Utilizes an object from class File to export the loaded playlists in a file.
            Requests users to input a filename to export the file. file.export_playlist(filename) 
            validates against invalid inputs
            It loads all playlists and assign them to a variable
            then this variable is getting exported.
            If no playlist exists raises an error.
        
        """

        
        playlists:dict[str,str] = self.playlist_manager.playlists # get all playlists

        #return an error if no playlist exists
        if len(playlists) == 0:
            raise PlaylistNotFoundException("Currently there isn't any playlist to export")
        #request from user to input file's name
        filename = input("Insert the filename you want to create with all the playlists (Playlists will be removed from memory): ")

        #call the method from file class to export the playlists
        self.file.export_playlist(filename,playlists)

        #delete exported playlists from memory
        self.playlist_manager.playlists.clear()
        print("Playlists removed from memory")

        key = input("Press any key to return to the main menu: ")
        self.main_menu.clear_console()


    def exit_application(self)->None:
        """Goodbyes user and terminates the application"""
        
        print('THANKS FOR USING SUNDERFY. HAVE A NICE DAY !')
        
        sys.exit(0)
                        



        



