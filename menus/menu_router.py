"""
  MenuRouter Module
  Handles all routing logic between user's choices
"""

from exceptions.argument_exceptions import (
    EmptyArgumentException,
    InvalidTypeArgumentException,
    ArgumentContainsWhiteSpacesException,
)
from exceptions.playlist_exceptions import PlaylistNotFoundException, EmptyPlaylistException, DuplicatePlaylistException
from exceptions.file_exceptions import (FileDoesNotExistException,InvalidFileTypeException)
from menus.main_menu import MainMenu
from file_handler.file import File
from playlist_manager.playlist_manager import Playlist_Manager

class MenuRouter:
    def __init__(self, main_menu:MainMenu, playlist_manager:Playlist_Manager, file:File):

        #validate that inputs are actually objects
        
        self.main_menu = main_menu
        self.playlist_manager = playlist_manager
        self.file = file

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
            13:self.display_all_playlistts,
            12:self.export_playlist_and_their_songs,
           
            
        }

    def run(self) -> None:
        """
           Runs the routing functionality
        """
        while True:
            choice = int(self.main_menu.display_main_menu())
            if choice == 0:
                print('THANKS FOR USING SUNDERFY. HAVE A NICE DAY !')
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
        self.main_menu.load_playlist_action(filename)