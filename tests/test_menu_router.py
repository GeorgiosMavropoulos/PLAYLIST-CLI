"""
Test suite for the MenuRouter class.

Tests:
    - load_playlist:
        a. test that successfully self.playlist_manager.load_playlist_action(filename) is being called.
        b. test that print(self.playlist_manager.display_all_playlists()) successfully prints the playlists after playlists are being loaded.
        c. test that falsed filename returns the imported argument exceptions.
        d. test that filename which does not exist returns FileDoesNotExistException.
        e. test that if no playlist was loaded PlaylistNotFoundException will be returned calling print(self.playlist_manager.display_all_playlists()).
    - add_song:
        a. test that successfully prints all playlists then accepts playlist's name to add songs, user's inputs and finally adds a song to playlist.
        b. test against falsed inputs.
        c. test if playlist does not exists PlaylistNotFoundException will be returned.
        d. test if playlist wasn't loaded print(self.playlist_manager.display_all_playlists()) will raise PlaylistNotFoundException exceptions.
    - update_song:
        a. test that update_song works (success, partial updates).
        b. test that falsed inputs return the exceptions.
        c. test against None input for all the inputs.
        d. test if playlist does not exist or wasn't loaded raises appropriate exceptions.
"""
import pytest
from unittest.mock import patch, MagicMock

from menus.menu_router import MenuRouter
from menus.main_menu import MainMenu
from playlist_manager.playlist_manager import Playlist_Manager
from file_handler.file import File
from playlist.playlist import Playlist
from song.song import Song
from exceptions.argument_exceptions import (
    EmptyArgumentException,
    InvalidTypeArgumentException,
    ArgumentContainsWhiteSpacesException,
)
from exceptions.file_exceptions import FileDoesNotExistException, InvalidFileTypeException
from exceptions.playlist_exceptions import PlaylistNotFoundException, EmptyPlaylistException, DuplicatePlaylistException
from exceptions.song_exceptions import SongNotFoundException


class TestMenuRouter:
    """Unit tests for the MenuRouter class."""

    def setup_method(self):
        """Initialize a fresh MenuRouter instance with mocks for its dependencies."""
        self.main_menu = MagicMock(spec=MainMenu)
        self.playlist_manager = Playlist_Manager(File())
        self.file = File()
        self.router = MenuRouter(self.main_menu, self.playlist_manager, self.file)

    def test_load_playlist_success(self, capsys):
        """Test that successfully calls self.playlist_manager.load_playlist_action(filename) and prints playlists."""
        p = Playlist("Workout", "2023-01-01")
        self.playlist_manager.add_playlist(p)

        with patch("builtins.input", return_value="playlist1.txt"), \
             patch.object(self.playlist_manager, "load_playlist_action") as mock_load:
            
            self.router.load_playlist()

        mock_load.assert_called_once_with("playlist1.txt")
        captured = capsys.readouterr()
        assert "Workout" in captured.out

    def test_load_playlist_falsed_filename(self):
        """Test that falsed filename (e.g. empty, invalid type) returns imported argument exceptions."""
        with patch("builtins.input", return_value=""):
            with pytest.raises((EmptyArgumentException, InvalidTypeArgumentException)):
                self.router.load_playlist()

    def test_load_playlist_file_does_not_exist(self):
        """Test that filename which does not exist returns FileDoesNotExistException."""
        with patch("builtins.input", return_value="nonexistent_file.txt"):
            with pytest.raises(FileDoesNotExistException):
                self.router.load_playlist()

    def test_load_playlist_not_found_exception_on_display(self):
        """Test that if no playlist was loaded PlaylistNotFoundException will be returned calling display_all_playlists."""
        with patch("builtins.input", return_value="playlist1.txt"), \
             patch.object(self.playlist_manager, "load_playlist_action"), \
             patch.object(self.playlist_manager, "display_all_playlists", side_effect=PlaylistNotFoundException("No playlists found")):
            
            with pytest.raises(PlaylistNotFoundException):
                self.router.load_playlist()

    def test_add_song_success(self, capsys):
        """Test that successfully prints all playlists then accepts user's inputs and adds a song to playlist."""
        p = Playlist("Workout", "2023-01-01")
        self.playlist_manager.add_playlist(p)

        with patch("builtins.input", side_effect=["Workout", "Song1", "Artist1", "Rock", "300", "2020-01-01"]), \
             patch.object(self.playlist_manager, "add_song_to_playlist", return_value=p) as mock_add:
            
            self.router.add_song()

        mock_add.assert_called_once_with("Workout", "Song1", "Artist1", "Rock", 300, "2020-01-01")
        captured = capsys.readouterr()
        assert "Workout" in captured.out

    def test_add_song_falsed_inputs(self):
        """Test add_song against falsed inputs raising appropriate exceptions."""
        p = Playlist("Workout", "2023-01-01")
        self.playlist_manager.add_playlist(p)

        with patch("builtins.input", side_effect=["Workout", "", "Artist1", "Rock", "300", "2020-01-01"]):
            with pytest.raises((EmptyArgumentException, InvalidTypeArgumentException)):
                self.router.add_song()

    def test_add_song_playlist_not_found(self):
        """Test if playlist does not exist, PlaylistNotFoundException will be returned."""
        with patch("builtins.input", side_effect=["Nonexistent", "Song1", "Artist1", "Rock", "300", "2020-01-01"]):
            with pytest.raises(PlaylistNotFoundException):
                self.router.add_song()

    def test_add_song_playlist_not_loaded(self):
        """Test if playlist wasn't loaded, display_all_playlists raises PlaylistNotFoundException."""
        with patch.object(self.playlist_manager, "display_all_playlists", side_effect=PlaylistNotFoundException("No playlists")):
            with pytest.raises(PlaylistNotFoundException):
                self.router.add_song()

    def test_update_song_success(self, capsys):
        """Test that update_song successfully updates a song with valid inputs and partial skips."""
        p = Playlist("Workout", "2023-01-01")
        song = Song("Song1", "Artist1", "Rock", 200, "2020-01-01")
        p.add_song(song)
        self.playlist_manager.add_playlist(p)

        with patch("builtins.input", side_effect=["Workout", "Song1", "NewSong", "", "", "", ""]):
            self.router.update_song()

        captured = capsys.readouterr()
        assert "Workout" in captured.out
        assert song.song_name == "NewSong"

    def test_update_song_falsed_inputs(self):
        """Test that falsed inputs return the expected exceptions during update_song."""
        p = Playlist("Workout", "2023-01-01")
        song = Song("Song1", "Artist1", "Rock", 200, "2020-01-01")
        p.add_song(song)
        self.playlist_manager.add_playlist(p)

        with patch("builtins.input", side_effect=["Workout", "Song1", "", "", "", "invalid_duration", ""]):
            with pytest.raises((ValueError, TypeError, InvalidTypeArgumentException)):
                self.router.update_song()

    def test_update_song_none_inputs(self):
        """Test against None/empty input for all optional update fields."""
        p = Playlist("Workout", "2023-01-01")
        song = Song("Song1", "Artist1", "Rock", 200, "2020-01-01")
        p.add_song(song)
        self.playlist_manager.add_playlist(p)

        with patch("builtins.input", side_effect=["Workout", "Song1", "", "", "", "", ""]):
            self.router.update_song()

        assert song.song_name == "Song1"
        assert song.singer_name == "Artist1"

    def test_update_song_playlist_not_found(self):
        """Test update_song with non-existent playlist raises PlaylistNotFoundException."""
        with patch("builtins.input", return_value="Missing"):
            with pytest.raises(PlaylistNotFoundException):
                self.router.update_song()

    def test_update_song_not_loaded(self):
        """Test update_song when no playlist is loaded raises PlaylistNotFoundException."""
        with patch.object(self.playlist_manager, "display_all_playlists", side_effect=PlaylistNotFoundException("No playlists")):
            with pytest.raises(PlaylistNotFoundException):
                self.router.update_song()
