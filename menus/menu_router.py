"""
MenuRouter module.

Connects the user's menu choices to the application's logic. The MenuRouter receives
the main menu, the playlist manager and the file handler through dependency injection.
Each menu option maps to one method, which asks the user for input, delegates the work
to Playlist_Manager, Playlist, Song or File, and prints the result.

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
    Business logic raises custom exceptions (for example PlaylistNotFoundException,
    DuplicatePlaylistException, SongNotFoundException and the argument and file
    exceptions). Most menu methods catch the exceptions they expect and print the
    message. Invalid playlist or song names, and invalid dates or durations, are
    re-requested from the user instead of ending the action. Each method that asks
    for input then shows a "Press any key" prompt and clears the console before
    returning to the main menu.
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

        """
            Stores the collaborators the menu actions need and builds the option table.

            Args:
                main_menu (MainMenu): Used to clear the console and to read the menu choice.
                playlist_manager (Playlist_Manager): Holds the playlists and runs their operations.
                file (File): Used to export playlists to a file.

            Attributes:
                input_helper (InputHelper): Validates user input (non-empty text, positive
                    integers, ISO dates) and re-asks until the input is valid.
                _routes (dict[int, Callable]): Maps each menu option number to its method.
        
        """
        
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
            Runs the main menu loop until the user chooses option 0.
            Each pass displays the menu, reads the choice and sends it to route().
            The loop only ends when exit_application() calls sys.exit().
        """
        while True:
            choice = int(self.main_menu.display_main_menu())
            
            self.route(choice)

    def route(self, choice: int) -> None:
        """
            Calls the method mapped to a menu option and prints any error it reports.

            Args:
                choice (int): The menu option number, from 0 to 12.

            Raises:
                KeyError: If choice is not a key in the routing table. This is not caught.

            Exceptions from the action that are in the except block (validation and
            playlist errors) are printed, so the app returns to the menu. Exceptions not
            in that list propagate. SystemExit from option 0 is not caught.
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
            Option 1. Loads playlists from a file and shows them.

            Asks for a filename (re-asking while it is empty), calls
            playlist_manager.load_playlist_action(), and prints every loaded playlist.

            Prints the error instead of raising it for: validation errors, a missing file,
            an invalid file type, a duplicate playlist, or a playlist that is not found.
            Then shows the "Press any key" prompt and clears the console.
                        
         """
        
        try:
            #use the input helper to validate against empty or invalid inputs
            filename = self.input_helper.get_non_empty_input('Please provide the name of the file to load the playlist: ',"filename")
            
            #force user to input filename without whitespaces
            while any(char.isspace() for char in filename):
                    print("The filename cannot contain spaces.")
                    filename = self.input_helper.get_non_empty_input('Please provide the name of the file to load the playlist: ',"filename")

            #load playlist if all ok!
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
            Option 2. Adds a new song to an existing playlist.

            Shows all playlists, then asks for the playlist name (re-asking until it exists),
            the song name, singer, genre, a positive duration in seconds, and a release date
            in YYYY-MM-DD format. Each input is checked by InputHelper. Calls
            playlist_manager.add_song_to_playlist() and prints the updated playlist.

            Prints the error for: playlist not found, invalid arguments, ValueError and
            TypeError. Then shows the "Press any key" prompt and clears the console.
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
            Option 3. Changes the details of one song in a playlist.

            Shows all playlists, then asks for the playlist name (re-asking until it exists)
            and the name of the song to update (re-asking until the song is in that playlist).
            For each field the user can press Enter to keep the current value:
                - song name, singer, genre: any text
                - duration: a whole number greater than 0
                - release date: YYYY-MM-DD

            Calls Song.update_song() with the values entered, where None means "keep the
            current value". Prints the updated playlist.

            Prints the error for: playlist or song not found, invalid arguments, and ValueError
            from the song's validation. Then shows the "Press any key" prompt and clears the console.
                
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
            Option 4. Renames an existing playlist.

            Shows all playlists, asks for the playlist to rename (re-asking until it exists),
            then asks for the new name. Calls playlist_manager.rename_playlist() and prints
            the renamed playlist. Validates against duplicate names.

            Prints the error for: invalid arguments, playlist not found, empty playlist errors,
            duplicate playlist, and ValueError or TypeError.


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
            
            new_playlist_name = self.input_helper.get_non_empty_input(f"Insert new name for the playlist `{playlist_name}`:  ","New playlist name")


            #however, if  self.playlist_manager._playlist_exists(new_playlist_name) return  True
            #it means that another playlist holds the same name and this is forbidden.
            while new_playlist_name != playlist_name  and self.playlist_manager._playlist_exists(new_playlist_name):
                print("Playlist's name already exists. Try another one.")
                new_playlist_name = self.input_helper.get_non_empty_input(
                    f"Insert new name for the playlist `{playlist_name}`: ", "New playlist name")

            
            #if new name == old name it inform the user.
            if new_playlist_name == playlist_name:
                print("The new name is the same as the current one. The playlist was not changed.")
            else:         
                #rename playlist
                self.playlist_manager.rename_playlist(playlist.playlist_name,new_playlist_name)

                print("--------------------------------------------------------------------------")
                print("Printing the playlist to see it has been renamed")
                print(playlist)
        #print the exceptions instead of raising them
        except (ValueError,TypeError,InvalidFileTypeException, DuplicatePlaylistException, EmptyArgumentException, ArgumentContainsWhiteSpacesException, PlaylistNotFoundException, EmptyPlaylistException) as e:
            print(e)

        #display the option to return to menu after an exception to avoid brutal redirections
        finally:
            key = input("Press any key to return to the main menu: ")
            self.main_menu.clear_console()

    def remove_playlist(self)->None:
        """
            Option 5. Deletes a playlist and all of its songs.

            Shows all playlists, asks for the playlist name (re-asking until it exists), and
            calls playlist_manager.delete_playlist(). If any playlists remain, prints them so
            the user can check the deletion.

            Prints the error for: invalid arguments, playlist not found, and ValueError or
            TypeError. Then shows the "Press any key" prompt and clears the console.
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
            Option 6. Removes one song from a playlist.

            Shows all playlists, asks for the playlist name (re-asking until it exists), and
            stops with an error if the playlist is empty. Prints the playlist, then asks for
            the song name (re-asking until the song is in that playlist). Calls
            Playlist.remove_song() and prints the playlist again to confirm the deletion.

            Prints the error for: an empty playlist ("This playlist is empty"), playlist or
            song not found, invalid arguments, ValueError and TypeError. Then shows the
            "Press any key" prompt and clears the console.
        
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
                    raise EmptyPlaylistException("This playlist is empty")
                    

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
            Option 7. Shows songs that appear more than once across the playlists.

            Calls playlist_manager.find_duplicate_songs(), which prints each duplicated song
            with the playlists it appears in and their counts, or "No duplicates found".

            Prints the error for: no playlists, and an empty playlist. Then shows the
            "Press any key" prompt and clears the console.

        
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
            Option 8. Sorts the playlists by name, A to Z, ignoring case.

            Calls playlist_manager.sort_playlists_ascendingly(), then prints all playlists.
            If there is only one playlist, the manager prints that there is nothing to sort.

            Prints the error for: no playlists, empty playlist, and duplicate playlist. Then
            shows the "Press any key" prompt and clears the console.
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
            Option 9. Sorts the songs inside every playlist by song name, A to Z.

            Prints all playlists, calls playlist_manager.sort_songs_action(), and then:
                - if the manager reports something was sorted, prints the playlists again
                under "AFTER SORTING";
                - otherwise prints that there is only one song available, so nothing to sort.

            Prints the error for: no playlists, empty playlist, and song errors. Then shows
            the "Press any key" prompt and clears the console.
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
            Option 10. Shuffles the songs inside every playlist.

            Three outcomes:
                - No playlists: prints "There aren't any playlists available."
                - No playlist has more than one song: prints that there is nothing to shuffle,
                and does not call the manager.
                - Otherwise: prints the playlists, calls playlist_manager.suffle_songs_action(),
                then prints the playlists again under "AFTER SHUFFLED".

            Prints the error for: playlist, empty playlist, duplicate playlist and song errors.
            Then shows the "Press any key" prompt and clears the console
        """
        try:

                #print an error if no playlists exist
                if len(self.playlist_manager.playlists) ==0:
                        print("There aren't any playlists available.")

                #print an error if available playlists have only 1 song
                elif not any(playlist.count_songs() > 1 for playlist in self.playlist_manager.playlists.values()):
                     print("Currently there's nothing to shuffle. Every playlist has at most one song.")
                else:    
                    #display songs before shuffled
                    print("------BEFORE SHUFFLED------")
                    print(self.playlist_manager.display_all_playlists())
                    #make sure there's more than 1 song in each playlist
                
                    #shuffle songs
                    self.playlist_manager.suffle_songs_action()
                    print("------AFTER SHUFFLED------")
                    print(self.playlist_manager.display_all_playlists())                                       

        except (PlaylistNotFoundException,EmptyPlaylistException,DuplicatePlaylistException,SongNotFoundException) as e:
                    print(e)
        finally:
            key = input("Press any key to return to the main menu: ")
            self.main_menu.clear_console()        
    


    def display_all_playlists(self)->None:
        """
            Option 11. Shows every playlist and its songs.

            Prints the playlists from playlist_manager.display_all_playlists(). If there are
            none, prints the error message from the manager instead.

            Prints the error for: no playlists, and empty playlist. Then shows the
            "Press any key" prompt and clears the console.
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
            Option 12. Exports all playlists to a file, then clears them from memory.

            If no playlists exist, prints that there is nothing to export and stops.
            Otherwise asks for a filename, re-asking until it is not empty and ends with
            .txt. Calls File.export_playlist(), which writes the file in
            the same format the loader reads. Then empties playlist_manager.playlists and
            prints "Playlists removed from memory".

            Prints the error for: invalid arguments, invalid file type, and ValueError or
            TypeError. Then shows the "Press any key" prompt and clears the console.
        
        """
        try:
            valid_file_extension = ".txt"
            playlists:dict[str,str] = self.playlist_manager.playlists # get all playlists

            #only if atleast 1 playlist exists allow the operation
            if len(playlists) > 0:                
                #request from user to input file's name. validate using validator input
                filename = self.input_helper.get_non_empty_input("Insert the filename you want to create with all the playlists (Playlists will be removed from memory): " \
                "","Filename")
                #force user to input a valid extension (.txt)
                while True:
                    if not filename.lower().endswith(valid_file_extension):
                        print("Please provide a valid file extension  (.txt)")
                    elif any(char.isspace() for char in filename):
                        print("The filename cannot contain spaces.")
                    else:
                        break
                    filename = self.input_helper.get_non_empty_input(
                        "Insert the filename you want to create with all the playlists (Playlists will be removed from memory): ",
                        "Filename")
                 
                #call the method from file class to export the playlists
                self.file.export_playlist(filename,playlists)

                #delete exported playlists from memory
                self.playlist_manager.playlists.clear()
                print("Playlists removed from memory")
             
            else:
                 print("Currently there isn't atleast one playlist available to export.")
        except (PlaylistNotFoundException, EmptyArgumentException,InvalidFileTypeException, InvalidTypeArgumentException, ArgumentContainsWhiteSpacesException, ValueError, TypeError
                , EmptyPlaylistException) as e:
            print(e)
        finally:
            key = input("Press any key to return to the main menu: ")
            self.main_menu.clear_console()


    def exit_application(self)->None:
        """
            Option 0. Prints a goodbye message and ends the program.

            Calls sys.exit(0), which raises SystemExit. route() does not catch SystemExit,
            so it stops the application.
            """
        
        print('THANKS FOR USING SUNDERFY. HAVE A NICE DAY !')
        
        sys.exit(0)
                        



        



