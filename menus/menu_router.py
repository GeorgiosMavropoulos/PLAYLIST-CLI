"""
  MenuRouter Module
  Handles all routing logic between user's choices
"""
import sys
from exceptions.argument_exceptions import (
    EmptyArgumentException,
    InvalidTypeArgumentException,
    ArgumentContainsWhiteSpacesException,
)
from exceptions.playlist_exceptions import PlaylistNotFoundException, EmptyPlaylistException, DuplicatePlaylistException
from exceptions.file_exceptions import (FileDoesNotExistException,InvalidFileTypeException)


class MenuRouter:
    def __init__(self, main_menu, playlist_manager, file):

        #validate that inputs are actually objects
        
        self.main_menu = main_menu
        self.playlist_manager = playlist_manager
        self.file = file

        #each selections points to a method
        self._routes = {
            1: self.load_playlist,
            2: self.add_song,
            #3: self.update_song,
            #4: self.rename_playlist,
            #5: self.remove_playlist,
            #6: self.remove_song_from_playlist,
            #7: self.display_duplicate_songs,
            #8: self.sort_playlists_by_name_ascendingly,
            #9: self.sort_songs_in_each_playlist_ascendingly,
            #10:self.shuffle_songs_in_each_playlist,
            #13:self.display_all_playlistts,
            #12:self.export_playlist_and_their_songs,
           
            
        }

    def run(self) -> None:
        """
           Runs the routing functionality
        """
        while True:
            choice = int(self.main_menu.display_main_menu())
            if choice == 0:
                print('THANKS FOR USING SUNDERFY. HAVE A NICE DAY !')

                sys.exit(0)
                break
            self.route(choice)

    def route(self, choice: int) -> None:
        """
            Routes the prefered actions
        """
        action = self._routes[choice]
        try:
            action()

        #catch exceptions and print the message to avoid crashing the app
        except (ValueError, TypeError, InvalidTypeArgumentException,
                FileDoesNotExistException, InvalidFileTypeException,
                EmptyArgumentException, ArgumentContainsWhiteSpacesException,
                PlaylistNotFoundException, EmptyPlaylistException, DuplicatePlaylistException) as e:
            print(e)

    def load_playlist(self) -> None:
        """Calls load_playlist_action from playlist_manager"""
        filename = input('Please provide the name of the file to load the playlist: ')
        self.playlist_manager.load_playlist_action(filename)

    def add_song(self)-> None:
        """
           Gets user's input to add a new song.
           Calls add_song from playlist manager to add a new song to a selected playlist
        """
        
        #display all playlists so user can select
        print(self.playlist_manager.display_all_playlists())

        #method validates internally for invalid inputs (e.g. none string etc)

        playlist_name = input("Insert playlist's name: ")

        song_name = input("Insert song's name: ")

        singer_name = input("Insert singer's name: ")

        genre = input("Insert genre name: ")

        duration = int(input("Insert duration in seconds (e.g. 300): "))

        release_date = input("Insert release date in ISO format (e.g. YYYY-MM-DD): ")

        #call add_song_to_playlist from playlist_manager to apply logic
        playlist = self.playlist_manager.add_song_to_playlist(playlist_name,song_name,singer_name,genre,duration,release_date)

        print(playlist)


