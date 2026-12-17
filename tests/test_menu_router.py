"""
Test suite for the MenuRouter class.

Tests:
    - load_playlist:
        a. test that a valid filename calls load_playlist_action, prints the loaded playlists, then shows the "Press any key" prompt and clears the console.
        b. test that an empty filename is re-requested until a non-empty value is provided.
        c. test that caught load errors (missing file, invalid file type, duplicate playlist, invalid file format) are printed and the menu is returned to instead of being raised.
        d. test that PlaylistNotFoundException raised while displaying playlists is printed instead of being raised.
    - add_song:
        a. test that a valid playlist name and song inputs call add_song_to_playlist, print the updated playlist, then show the "Press any key" prompt and clear the console.
        b. test that an empty playlist name is re-requested until a non-empty value is provided.
        c. test that a non-existent playlist name is re-requested until an existing playlist is provided.
        d. test that an invalid duration and release date are re-requested until valid values are provided.
        e. test that caught errors (missing playlists on display, or errors from add_song_to_playlist) are printed and the menu is returned to instead of being raised.
    - update_song:
        a. test that a valid playlist and song selection updates a song and prints the updated playlist.
        b. test that skipping all optional fields keeps every field unchanged.
        c. test that a non-existent playlist name is re-requested until an existing playlist is provided.
        d. test that a non-existent song name is re-requested until an existing song is provided.
        e. test that an invalid duration and release date are re-requested until valid values are provided.
        f. test that caught errors (missing playlists on display, or errors from get_playlist / song.update_song) are printed and the menu is returned to instead of being raised.

    - rename_playlist:
        a. test that display_all_playlists is called and prints available playlists.
        b. test that PlaylistNotFoundException from display_all_playlists is printed and the menu is returned to instead of being raised.
        c. test that get_playlist is called with the exact playlist name typed by the user.
        d. test that a non-existent playlist name is re-requested until an existing playlist is provided.
        e. test that rename_playlist is called with the old and new names and prints the success message and updated playlist.
        f. test that an empty playlist name and new name are re-requested until a non-empty value is provided.
        g. test that multi-word target playlist names with spaces between words are allowed.
        h. test that a duplicate new name is re-requested until a non-duplicate name is provided.

    - remove_playlist:
        a. test that display_all_playlists is called and prints available playlists before prompting.
        b. test that an empty playlist name is re-requested until a non-empty value is provided.
        c. test that a non-existent playlist name is re-requested until an existing playlist is provided.
        d. test that delete_playlist removes the playlist and its songs, prints the verification message, and reprints the remaining playlists.
        e. test that caught errors (missing playlists on display, or errors from delete_playlist) are printed and the menu is returned to instead of being raised.

    - remove_song_from_playlist:
        a. test that the method removes a song from a playlist (calls display_all_playlists, get_playlist, remove_song, and prints).
        b. test that a non-existent song name is re-requested until an existing song is provided.
        c. test that an empty playlist name is re-requested until a non-empty value is provided.
        d. test that a non-existent playlist name is re-requested until an existing playlist is provided.
        e. test that caught errors (missing playlists on display, or errors from playlist.remove_song) are printed and the menu is returned to instead of being raised.

    - display_duplicate_songs:
        a. test that the method delegates directly to find_duplicate_songs() and returns None.
        b. test that PlaylistNotFoundException from find_duplicate_songs is printed and the menu is returned to instead of being raised.
        c. test that the method prints 'No duplicates found' when all songs are unique.
        d. test that the method detects duplicate songs spanning multiple playlists and prints the count per playlist.

    - sort_playlists_by_name_ascendingly:
        a. test that PlaylistNotFoundException from sort_playlists_ascendingly is printed and the menu is returned to instead of being raised.
        b. test that the method prints the single-playlist notice when only one playlist exists.
        c. test that sort_playlists_ascendingly returns None and prints the single-playlist notice when only one playlist is stored.
        d. test that the method sorts multiple playlists ascending by name and prints the output of display_all_playlists.

    - sort_songs_in_each_playlist_ascendingly:
        a. test that the method displays playlists before and after sorting, calls sort_songs_action(), and returns None.
        b. test that PlaylistNotFoundException is printed and no BEFORE/AFTER headers are shown when no playlists exist.
        c. test that the method sorts songs in the only playlist and displays it before and after.
        d. test that SongNotFoundException is printed when a playlist has no songs.

    - shuffle_songs_in_each_playlist:
        a. test that the method prints BEFORE/AFTER SHUFFLED headers, delegates to suffle_songs_action(), displays playlists before and after, and returns None.
        b. test that the method prints the no-playlists notice and does not shuffle when no playlists exist.
        c. test that the method prints the nothing-to-shuffle notice when every playlist has at most one song.
        d. test that caught errors from suffle_songs_action are printed and the menu is returned to instead of being raised.

    - display_all_playlists:
        a. test that the method delegates to display_all_playlists(), prints the playlists separated by blank lines, and returns None.
        b. test that display_all_playlists() returns a single playlist string without extra blank separators.
        c. test that PlaylistNotFoundException is printed and the menu is returned to instead of being raised when no playlists exist.

    - export_playlist_and_their_songs:
        a. test that the method prompts for a filename, calls self.file.export_playlist(filename, playlists), clears memory, and returns None.
        b. test that the method prints the no-playlists notice without exporting when no playlists exist.
        c. test that an empty filename is re-requested until a non-empty value is provided.
        d. test that a filename with an unsupported extension is re-requested until a valid extension is provided.
        e. test that caught errors from self.file.export_playlist are printed and the menu is returned to instead of being raised.

    - test_export_then_load_round_trip:
        a. test that successfully exports and re-imports the same file.

    - exit_application:
        a. test that the program terminates with exit code 0 and says goodbye.

    - test_route_returns_to_menu_on_playlist_error:
        a. test that exceptions are caught rather than crashing the app.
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
        """Loads a playlist from a valid filename, prints it, then shows the return prompt and clears the console."""
        p = Playlist("Workout", "2023-01-01")
        self.playlist_manager.add_playlist(p)

        with patch("builtins.input", side_effect=["playlist1.txt", ""]) as mock_input, \
             patch.object(self.playlist_manager, "load_playlist_action") as mock_load:
            self.router.load_playlist()

        mock_load.assert_called_once_with("playlist1.txt")
        mock_input.assert_any_call("Press any key to return to the main menu: ")
        self.main_menu.clear_console.assert_called_once()
        captured = capsys.readouterr()
        assert "Workout" in captured.out

    def test_load_playlist_empty_filename_reprompts(self, capsys):
        """Re-requests the filename while it is empty, then continues loading and returns to the menu."""
        p = Playlist("Workout", "2023-01-01")
        self.playlist_manager.add_playlist(p)

        with patch("builtins.input", side_effect=["", "playlist1.txt", ""]), \
             patch.object(self.playlist_manager, "load_playlist_action") as mock_load:
            self.router.load_playlist()

        mock_load.assert_called_once_with("playlist1.txt")
        self.main_menu.clear_console.assert_called_once()
        captured = capsys.readouterr()
        assert "filename cannot be empty. Please try again." in captured.out
        assert "Workout" in captured.out

    # Parametrize runs this test once per exception below, verifying load_playlist prints the caught error and returns to the menu.
    @pytest.mark.parametrize(
        "exception",
        [
            FileDoesNotExistException("The given file does not exist"),
            InvalidFileTypeException("Please provide a valid file extension"),
            DuplicatePlaylistException("Playlist already exists"),
            ValueError("Invalid file format"),
        ],
    )
    def test_load_playlist_prints_caught_exception(self, exception, capsys):
        """Prints a caught load error and returns to the menu instead of raising it."""
        with patch("builtins.input", side_effect=["playlist1.txt", ""]), \
             patch.object(self.playlist_manager, "load_playlist_action", side_effect=exception):
            self.router.load_playlist()

        self.main_menu.clear_console.assert_called_once()
        assert str(exception) in capsys.readouterr().out

    def test_load_playlist_not_found_exception_on_display(self, capsys):
        """Prints PlaylistNotFoundException raised while displaying playlists instead of raising it."""
        with patch("builtins.input", side_effect=["playlist1.txt", ""]), \
             patch.object(self.playlist_manager, "load_playlist_action"), \
             patch.object(self.playlist_manager, "display_all_playlists",
                          side_effect=PlaylistNotFoundException("No playlists found")):
            self.router.load_playlist()

        self.main_menu.clear_console.assert_called_once()
        assert "No playlists found" in capsys.readouterr().out

    def test_add_song_success(self, capsys):
        """Adds a song to an existing playlist with valid inputs, prints the updated playlist, and returns to the menu."""
        p = Playlist("Workout", "2023-01-01")
        self.playlist_manager.add_playlist(p)

        with patch("builtins.input", side_effect=["Workout", "Song1", "Artist1", "Rock", "300", "2020-01-01", ""]) as mock_input, \
             patch.object(self.playlist_manager, "add_song_to_playlist", return_value=p) as mock_add:
            self.router.add_song()

        mock_add.assert_called_once_with("Workout", "Song1", "Artist1", "Rock", 300, "2020-01-01")
        mock_input.assert_any_call("Press any key to return to the main menu: ")
        self.main_menu.clear_console.assert_called_once()
        captured = capsys.readouterr()
        assert "Displaying the playlist with the new song added" in captured.out
        assert "Workout" in captured.out

    def test_add_song_empty_playlist_name_reprompts(self, capsys):
        """Re-requests the playlist name while it is empty before continuing with the song details."""
        p = Playlist("Workout", "2023-01-01")
        self.playlist_manager.add_playlist(p)

        inputs = ["", "Workout", "Song1", "Artist1", "Rock", "300", "2020-01-01", ""]
        with patch("builtins.input", side_effect=inputs), \
             patch.object(self.playlist_manager, "add_song_to_playlist", return_value=p) as mock_add:
            self.router.add_song()

        mock_add.assert_called_once_with("Workout", "Song1", "Artist1", "Rock", 300, "2020-01-01")
        self.main_menu.clear_console.assert_called_once()
        captured = capsys.readouterr()
        assert "Playlist name cannot be empty. Please try again." in captured.out
        assert "Displaying the playlist with the new song added" in captured.out

    def test_add_song_playlist_not_found_reprompts(self, capsys):
        """Re-requests the playlist name until an existing playlist is provided."""
        p = Playlist("Workout", "2023-01-01")
        self.playlist_manager.add_playlist(p)

        inputs = ["Nonexistent", "Workout", "Song1", "Artist1", "Rock", "300", "2020-01-01", ""]
        with patch("builtins.input", side_effect=inputs), \
             patch.object(self.playlist_manager, "add_song_to_playlist", return_value=p) as mock_add:
            self.router.add_song()

        mock_add.assert_called_once_with("Workout", "Song1", "Artist1", "Rock", 300, "2020-01-01")
        self.main_menu.clear_console.assert_called_once()
        captured = capsys.readouterr()
        assert "Playlist does not exist. Please provide a valid playlist's name." in captured.out
        assert "Displaying the playlist with the new song added" in captured.out

    def test_add_song_invalid_duration_reprompts(self, capsys):
        """Re-requests the duration until a positive integer is provided."""
        p = Playlist("Workout", "2023-01-01")
        self.playlist_manager.add_playlist(p)

        inputs = ["Workout", "Song1", "Artist1", "Rock", "abc", "-5", "0", "300", "2020-01-01", ""]
        with patch("builtins.input", side_effect=inputs), \
             patch.object(self.playlist_manager, "add_song_to_playlist", return_value=p) as mock_add:
            self.router.add_song()

        mock_add.assert_called_once_with("Workout", "Song1", "Artist1", "Rock", 300, "2020-01-01")
        self.main_menu.clear_console.assert_called_once()
        captured = capsys.readouterr()
        assert "Duration must be a valid positive number (e.g. 300)." in captured.out

    def test_add_song_invalid_release_date_reprompts(self, capsys):
        """Re-requests the release date until a valid YYYY-MM-DD date is provided."""
        p = Playlist("Workout", "2023-01-01")
        self.playlist_manager.add_playlist(p)

        inputs = ["Workout", "Song1", "Artist1", "Rock", "300", "15-05-2020", "2020-13-01", "2020-01-01", ""]
        with patch("builtins.input", side_effect=inputs), \
             patch.object(self.playlist_manager, "add_song_to_playlist", return_value=p) as mock_add:
            self.router.add_song()

        mock_add.assert_called_once_with("Workout", "Song1", "Artist1", "Rock", 300, "2020-01-01")
        self.main_menu.clear_console.assert_called_once()
        captured = capsys.readouterr()
        assert "Release date must be in valid YYYY-MM-DD format (e.g. 2024-05-15)." in captured.out

    def test_add_song_display_not_found_prints_error(self, capsys):
        """Prints PlaylistNotFoundException from display_all_playlists and returns to the menu instead of raising."""
        with patch("builtins.input", side_effect=[""]), \
             patch.object(self.playlist_manager, "display_all_playlists",
                          side_effect=PlaylistNotFoundException("No playlists")):
            self.router.add_song()

        self.main_menu.clear_console.assert_called_once()
        assert "No playlists" in capsys.readouterr().out

    # Parametrize runs this test once per exception below, verifying add_song prints the caught error and returns to the menu.
    @pytest.mark.parametrize(
        "exception",
        [
            PlaylistNotFoundException("Playlist does not exist"),
            ValueError("Release date cannot be a future date"),
            TypeError("Duration must be a valid number in format (e.g. 300)"),
            EmptyArgumentException("Song name cannot be empty"),
            InvalidTypeArgumentException("Song name must be a valid string"),
            ArgumentContainsWhiteSpacesException("Song name cannot contain whitespaces"),
        ],
    )
    def test_add_song_prints_caught_exception(self, exception, capsys):
        """Prints a caught error from add_song_to_playlist and returns to the menu instead of raising it."""
        p = Playlist("Workout", "2023-01-01")
        self.playlist_manager.add_playlist(p)

        with patch("builtins.input", side_effect=["Workout", "Song1", "Artist1", "Rock", "300", "2020-01-01", ""]), \
             patch.object(self.playlist_manager, "add_song_to_playlist", side_effect=exception):
            self.router.add_song()

        self.main_menu.clear_console.assert_called_once()
        assert str(exception) in capsys.readouterr().out

    def test_update_song_success(self, capsys):
        """Updates a song's name with valid inputs, prints the updated playlist, and returns to the menu."""
        p = Playlist("Workout", "2023-01-01")
        song = Song("Song1", "Artist1", "Rock", 200, "2020-01-01")
        p.add_song(song)
        self.playlist_manager.add_playlist(p)

        with patch("builtins.input", side_effect=["Workout", "Song1", "NewSong", "", "", "", "", ""]) as mock_input:
            self.router.update_song()

        mock_input.assert_any_call("Press any key to return to the main menu: ")
        self.main_menu.clear_console.assert_called_once()
        captured = capsys.readouterr()
        assert "Workout" in captured.out
        assert "Song updated" in captured.out
        assert song.song_name == "NewSong"

    def test_update_song_none_inputs(self):
        """Keeps every field unchanged when the user skips all optional update fields."""
        p = Playlist("Workout", "2023-01-01")
        song = Song("Song1", "Artist1", "Rock", 200, "2020-01-01")
        p.add_song(song)
        self.playlist_manager.add_playlist(p)

        with patch("builtins.input", side_effect=["Workout", "Song1", "", "", "", "", "", ""]):
            self.router.update_song()

        self.main_menu.clear_console.assert_called_once()
        assert song.song_name == "Song1"
        assert song.singer_name == "Artist1"

    def test_update_song_playlist_not_found_reprompts(self, capsys):
        """Re-requests the playlist name until an existing playlist is provided."""
        p = Playlist("Workout", "2023-01-01")
        song = Song("Song1", "Artist1", "Rock", 200, "2020-01-01")
        p.add_song(song)
        self.playlist_manager.add_playlist(p)

        inputs = ["Missing", "Workout", "Song1", "", "", "", "", "", ""]
        with patch("builtins.input", side_effect=inputs):
            self.router.update_song()

        self.main_menu.clear_console.assert_called_once()
        captured = capsys.readouterr()
        assert "Playlist does not exist. Please provide a valid playlist's name." in captured.out
        assert "Song updated" in captured.out

    def test_update_song_song_not_found_reprompts(self, capsys):
        """Re-requests the song name until an existing song in the playlist is provided."""
        p = Playlist("Workout", "2023-01-01")
        song = Song("Song1", "Artist1", "Rock", 200, "2020-01-01")
        p.add_song(song)
        self.playlist_manager.add_playlist(p)

        inputs = ["Workout", "MissingSong", "Song1", "", "", "", "", "", ""]
        with patch("builtins.input", side_effect=inputs):
            self.router.update_song()

        self.main_menu.clear_console.assert_called_once()
        captured = capsys.readouterr()
        assert "Song does not exist. Please choose a valid song." in captured.out
        assert "Song updated" in captured.out

    def test_update_song_invalid_duration_reprompts(self, capsys):
        """Re-requests the duration until a valid positive integer is provided."""
        p = Playlist("Workout", "2023-01-01")
        song = Song("Song1", "Artist1", "Rock", 200, "2020-01-01")
        p.add_song(song)
        self.playlist_manager.add_playlist(p)

        inputs = ["Workout", "Song1", "", "", "", "abc", "300", "", ""]
        with patch("builtins.input", side_effect=inputs):
            self.router.update_song()

        self.main_menu.clear_console.assert_called_once()
        captured = capsys.readouterr()
        assert "Duration must be greater than 0 (or press Enter to skip)." in captured.out
        assert song.duration == 300

    def test_update_song_invalid_release_date_reprompts(self, capsys):
        """Re-requests the release date until a valid YYYY-MM-DD date is provided."""
        p = Playlist("Workout", "2023-01-01")
        song = Song("Song1", "Artist1", "Rock", 200, "2020-01-01")
        p.add_song(song)
        self.playlist_manager.add_playlist(p)

        inputs = ["Workout", "Song1", "", "", "", "", "2020-13-01", "2020-05-05", ""]
        with patch("builtins.input", side_effect=inputs):
            self.router.update_song()

        self.main_menu.clear_console.assert_called_once()
        captured = capsys.readouterr()
        assert "Release date must be in valid YYYY-MM-DD format (e.g. 2024-05-15), or press Enter to skip." in captured.out
        assert song.release_time == "2020-05-05"

    def test_update_song_get_playlist_not_found_prints_error(self, capsys):
        """Prints PlaylistNotFoundException from get_playlist and returns to the menu instead of raising."""
        p = Playlist("Workout", "2023-01-01")
        self.playlist_manager.add_playlist(p)

        with patch("builtins.input", side_effect=["Workout", ""]), \
             patch.object(self.playlist_manager, "get_playlist",
                          side_effect=PlaylistNotFoundException("Workout does not exist")):
            self.router.update_song()

        self.main_menu.clear_console.assert_called_once()
        assert "Workout does not exist" in capsys.readouterr().out

    def test_update_song_display_not_found_prints_error(self, capsys):
        """Prints PlaylistNotFoundException from display_all_playlists and returns to the menu instead of raising."""
        with patch("builtins.input", side_effect=[""]), \
             patch.object(self.playlist_manager, "display_all_playlists",
                          side_effect=PlaylistNotFoundException("No playlists")):
            self.router.update_song()

        self.main_menu.clear_console.assert_called_once()
        assert "No playlists" in capsys.readouterr().out

    # Parametrize runs this test once per exception below, verifying update_song prints the caught error and returns to the menu.
    @pytest.mark.parametrize(
        "exception",
        [
            ValueError("Release date cannot be a future date"),
            EmptyArgumentException("You have to input song_name."),
            InvalidTypeArgumentException("song_name must be a valid string"),
            ArgumentContainsWhiteSpacesException("song_name cannot contain whitespaces"),
        ],
    )
    def test_update_song_prints_caught_exception(self, exception, capsys):
        """Prints a caught error from song.update_song and returns to the menu instead of raising it."""
        p = Playlist("Workout", "2023-01-01")
        song = Song("Song1", "Artist1", "Rock", 200, "2020-01-01")
        p.add_song(song)
        self.playlist_manager.add_playlist(p)

        with patch("builtins.input", side_effect=["Workout", "Song1", "", "", "", "", "", ""]), \
             patch.object(song, "update_song", side_effect=exception):
            self.router.update_song()

        self.main_menu.clear_console.assert_called_once()
        assert str(exception) in capsys.readouterr().out


    def test_rename_playlist_display_all_playlists_called(self, capsys):
        """Calls display_all_playlists and prints the available playlists before prompting."""
        p = Playlist("Workout", "2023-01-01")
        self.playlist_manager.add_playlist(p)

        with patch("builtins.input", side_effect=["Workout", "Cardio", ""]), \
            patch.object(
                self.playlist_manager,
                "display_all_playlists",
                wraps=self.playlist_manager.display_all_playlists,
            ) as mock_display:
            self.router.rename_playlist()

        mock_display.assert_called_once()
        self.main_menu.clear_console.assert_called_once()
        captured = capsys.readouterr()
        assert "Workout" in captured.out

    def test_rename_playlist_display_not_found_prints_error(self, capsys):
        """Prints PlaylistNotFoundException from display_all_playlists and returns to the menu instead of raising."""
        with patch("builtins.input", side_effect=[""]), \
             patch.object(
                 self.playlist_manager,
                 "display_all_playlists",
                 side_effect=PlaylistNotFoundException("No playlists"),
             ):
            self.router.rename_playlist()

        self.main_menu.clear_console.assert_called_once()
        assert "No playlists" in capsys.readouterr().out

    def test_rename_playlist_get_playlist_called_with_user_input(self):
        """Calls get_playlist with the exact playlist name typed by the user."""
        p = Playlist("Workout", "2023-01-01")
        self.playlist_manager.add_playlist(p)

        with patch("builtins.input", side_effect=["Workout", "Cardio", ""]), \
             patch.object(
                 self.playlist_manager,
                 "get_playlist",
                 wraps=self.playlist_manager.get_playlist,
             ) as mock_get:
            self.router.rename_playlist()

        mock_get.assert_called_once_with("Workout")

    def test_rename_playlist_not_found_reprompts(self, capsys):
        """Re-requests the playlist name until an existing playlist is provided."""
        p = Playlist("Workout", "2023-01-01")
        self.playlist_manager.add_playlist(p)

        inputs = ["Nonexistent", "Workout", "Cardio", ""]
        with patch("builtins.input", side_effect=inputs):
            self.router.rename_playlist()

        self.main_menu.clear_console.assert_called_once()
        captured = capsys.readouterr()
        assert "Nonexistent does not exist. Please provide a valid playlist's name." in captured.out
        assert "Playlist's name changed to: Cardio" in captured.out

    def test_rename_playlist_success_calls_rename_and_prints_output(self, capsys):
        """Calls rename_playlist with the current and new names and prints the renamed playlist."""
        p = Playlist("Workout", "2023-01-01")
        self.playlist_manager.add_playlist(p)

        with patch("builtins.input", side_effect=["Workout", "Cardio", ""]), \
             patch.object(
                 self.playlist_manager,
                 "rename_playlist",
                 wraps=self.playlist_manager.rename_playlist,
             ) as mock_rename:
            self.router.rename_playlist()

        mock_rename.assert_called_once_with("Workout", "Cardio")
        self.main_menu.clear_console.assert_called_once()
        captured = capsys.readouterr()
        assert "Playlist's name changed to: Cardio" in captured.out
        assert str(p) in captured.out

    def test_rename_playlist_empty_name_reprompts(self, capsys):
        """Re-requests the playlist name while it is empty before continuing."""
        p = Playlist("Workout", "2023-01-01")
        self.playlist_manager.add_playlist(p)

        inputs = ["", "Workout", "Cardio", ""]
        with patch("builtins.input", side_effect=inputs):
            self.router.rename_playlist()

        self.main_menu.clear_console.assert_called_once()
        captured = capsys.readouterr()
        assert "Playlist name cannot be empty. Please try again." in captured.out
        assert "Playlist's name changed to: Cardio" in captured.out

    def test_rename_playlist_empty_new_name_reprompts(self, capsys):
        """Re-requests the new name while it is empty before renaming."""
        p = Playlist("Workout", "2023-01-01")
        self.playlist_manager.add_playlist(p)

        inputs = ["Workout", "", "Cardio", ""]
        with patch("builtins.input", side_effect=inputs):
            self.router.rename_playlist()

        self.main_menu.clear_console.assert_called_once()
        captured = capsys.readouterr()
        assert "New playlist name cannot be empty. Please try again." in captured.out
        assert "Playlist's name changed to: Cardio" in captured.out

    def test_rename_playlist_allows_spaces_between_words(self, capsys):
        """Allows multi-word target playlist names such as 'New Name'."""
        p = Playlist("Workout", "2023-01-01")
        self.playlist_manager.add_playlist(p)

        with patch("builtins.input", side_effect=["Workout", "New Name", ""]):
            self.router.rename_playlist()

        captured = capsys.readouterr()
        assert "Playlist's name changed to: New Name" in captured.out
        assert "Playlist: New Name (0 songs)" in captured.out

    def test_rename_playlist_duplicate_target_name_reprompts(self, capsys):
        """Re-requests the new name when it is already used by another playlist."""
        self.playlist_manager.add_playlist(Playlist("Workout", "2023-01-01"))
        self.playlist_manager.add_playlist(Playlist("Cardio", "2023-01-02"))

        inputs = ["Workout", "Cardio", "Chill", ""]
        with patch("builtins.input", side_effect=inputs):
            self.router.rename_playlist()

        self.main_menu.clear_console.assert_called_once()
        captured = capsys.readouterr()
        assert "Playlist's name already exists. Try another one." in captured.out
        assert "Playlist's name changed to: Chill" in captured.out
        assert set(self.playlist_manager.playlists) == {"Chill", "Cardio"}

    def test_remove_playlist_success(self, capsys):
        """Deletes the chosen playlist and reprints the remaining playlists."""
        p1 = Playlist("Workout", "2023-01-01")
        p2 = Playlist("Favorites", "2023-01-02")
        song = Song("Song1", "Artist1", "Rock", 200, "2020-01-01")
        p1.add_song(song)
        self.playlist_manager.add_playlist(p1)
        self.playlist_manager.add_playlist(p2)

        with patch("builtins.input", side_effect=["Workout", ""]), \
             patch.object(
                 self.playlist_manager,
                 "delete_playlist",
                 wraps=self.playlist_manager.delete_playlist,
             ) as mock_delete:
            self.router.remove_playlist()

        mock_delete.assert_called_once_with("Workout")
        self.main_menu.clear_console.assert_called_once()
        captured = capsys.readouterr()
        assert "Printing the playlists again to verify deletion." in captured.out
        assert "Favorites" in captured.out

    def test_remove_playlist_empty_name_reprompts(self, capsys):
        """Re-requests the playlist name while it is empty before deleting."""
        p = Playlist("Workout", "2023-01-01")
        self.playlist_manager.add_playlist(p)

        with patch("builtins.input", side_effect=["", "Workout", ""]), \
             patch.object(
                 self.playlist_manager,
                 "delete_playlist",
                 wraps=self.playlist_manager.delete_playlist,
             ) as mock_delete:
            self.router.remove_playlist()

        mock_delete.assert_called_once_with("Workout")
        self.main_menu.clear_console.assert_called_once()
        captured = capsys.readouterr()
        assert "Playlist name cannot be empty. Please try again." in captured.out

    def test_remove_playlist_not_found_reprompts(self, capsys):
        """Re-requests the playlist name until an existing playlist is provided."""
        p = Playlist("Workout", "2023-01-01")
        self.playlist_manager.add_playlist(p)

        with patch("builtins.input", side_effect=["NonExistent", "Workout", ""]), \
             patch.object(
                 self.playlist_manager,
                 "delete_playlist",
                 wraps=self.playlist_manager.delete_playlist,
             ) as mock_delete:
            self.router.remove_playlist()

        mock_delete.assert_called_once_with("Workout")
        self.main_menu.clear_console.assert_called_once()
        captured = capsys.readouterr()
        assert "NonExistent does not exist. Please provide a valid playlist's name." in captured.out

    def test_remove_playlist_display_not_found_prints_error(self, capsys):
        """Prints PlaylistNotFoundException from display_all_playlists and returns to the menu instead of raising."""
        with patch("builtins.input", side_effect=[""]), \
             patch.object(
                 self.playlist_manager,
                 "display_all_playlists",
                 side_effect=PlaylistNotFoundException("No playlists found"),
             ):
            self.router.remove_playlist()

        self.main_menu.clear_console.assert_called_once()
        assert "No playlists found" in capsys.readouterr().out

    # Parametrize runs this test once per exception below, verifying remove_playlist prints the caught error and returns to the menu.
    @pytest.mark.parametrize(
        "exception",
        [
            PlaylistNotFoundException("Workout does not exist"),
            EmptyArgumentException("Playlist name cannot be empty"),
            ValueError("Invalid playlist"),
        ],
    )
    def test_remove_playlist_prints_caught_exception(self, exception, capsys):
        """Prints a caught error from delete_playlist and returns to the menu instead of raising it."""
        p = Playlist("Workout", "2023-01-01")
        self.playlist_manager.add_playlist(p)

        with patch("builtins.input", side_effect=["Workout", ""]), \
             patch.object(self.playlist_manager, "delete_playlist", side_effect=exception):
            self.router.remove_playlist()

        self.main_menu.clear_console.assert_called_once()
        assert str(exception) in capsys.readouterr().out

    def test_remove_song_from_playlist_success(self, capsys):
        """Removes a song from a playlist and prints the playlist to verify the deletion."""
        p = Playlist("Workout", "2023-01-01")
        song = Song("Song1", "Artist1", "Rock", 200, "2020-01-01")
        p.add_song(song)
        self.playlist_manager.add_playlist(p)

        with patch("builtins.input", side_effect=["Workout", "Song1", ""]), \
             patch.object(self.playlist_manager, "display_all_playlists", wraps=self.playlist_manager.display_all_playlists) as mock_display, \
             patch.object(self.playlist_manager, "get_playlist", wraps=self.playlist_manager.get_playlist) as mock_get, \
             patch.object(p, "remove_song", wraps=p.remove_song) as mock_remove:

            self.router.remove_song_from_playlist()

        assert mock_display.call_count >= 1
        mock_get.assert_called_once_with("Workout")
        mock_remove.assert_called_once_with("Song1")
        self.main_menu.clear_console.assert_called_once()
        captured = capsys.readouterr()
        assert "Song1 has been deleted!" in captured.out

    def test_remove_song_from_playlist_song_not_found_reprompts(self, capsys):
        """Re-requests the song name until an existing song in the playlist is provided."""
        p = Playlist("Workout", "2023-01-01")
        s = Song("Existing Song", "Artist", "Pop", 200, "2023-01-01")
        p.add_song(s)
        self.playlist_manager.add_playlist(p)

        with patch("builtins.input", side_effect=["Workout", "NonExistent Song", "Existing Song", ""]):
            self.router.remove_song_from_playlist()

        self.main_menu.clear_console.assert_called_once()
        captured = capsys.readouterr()
        assert "NonExistent Song does not exist. Please choose a valid song." in captured.out
        assert "Existing Song has been deleted!" in captured.out

    def test_remove_song_from_playlist_empty_name_reprompts(self, capsys):
        """Re-requests the playlist name while it is empty before selecting a song."""
        p = Playlist("Workout", "2023-01-01")
        p.add_song(Song("Song1", "Artist1", "Rock", 200, "2020-01-01"))
        self.playlist_manager.add_playlist(p)

        with patch("builtins.input", side_effect=["", "Workout", "Song1", ""]):
            self.router.remove_song_from_playlist()

        self.main_menu.clear_console.assert_called_once()
        captured = capsys.readouterr()
        assert "Playlist name cannot be empty. Please try again." in captured.out
        assert "Song1 has been deleted!" in captured.out

    def test_remove_song_from_playlist_playlist_not_found_reprompts(self, capsys):
        """Re-requests the playlist name until an existing playlist is provided."""
        p = Playlist("Workout", "2023-01-01")
        p.add_song(Song("Song1", "Artist1", "Rock", 200, "2020-01-01"))
        self.playlist_manager.add_playlist(p)

        with patch("builtins.input", side_effect=["NonExistent", "Workout", "Song1", ""]):
            self.router.remove_song_from_playlist()

        self.main_menu.clear_console.assert_called_once()
        captured = capsys.readouterr()
        assert "NonExistent does not exist. Please provide a valid playlist's name." in captured.out
        assert "Song1 has been deleted!" in captured.out

    def test_remove_song_from_playlist_display_not_found_prints_error(self, capsys):
        """Prints PlaylistNotFoundException from display_all_playlists and returns to the menu instead of raising."""
        with patch("builtins.input", side_effect=[""]), \
             patch.object(self.playlist_manager, "display_all_playlists",
                          side_effect=PlaylistNotFoundException("No playlists")):
            self.router.remove_song_from_playlist()

        self.main_menu.clear_console.assert_called_once()
        assert "No playlists" in capsys.readouterr().out

    # Parametrize runs this test once per exception below, verifying remove_song_from_playlist prints the caught error and returns to the menu.
    @pytest.mark.parametrize(
        "exception",
        [
            SongNotFoundException("Song1 does not exist"),
            EmptyArgumentException("Song name cannot be empty"),
            PlaylistNotFoundException("Workout does not exist"),
        ],
    )
    def test_remove_song_from_playlist_prints_caught_exception(self, exception, capsys):
        """Prints a caught error from playlist.remove_song and returns to the menu instead of raising it."""
        p = Playlist("Workout", "2023-01-01")
        p.add_song(Song("Song1", "Artist1", "Rock", 200, "2020-01-01"))
        self.playlist_manager.add_playlist(p)

        with patch("builtins.input", side_effect=["Workout", "Song1", ""]), \
             patch.object(p, "remove_song", side_effect=exception):
            self.router.remove_song_from_playlist()

        self.main_menu.clear_console.assert_called_once()
        assert str(exception) in capsys.readouterr().out

    def test_playlist_remove_song_on_empty_playlist_raises_song_not_found(self):
        """Test that Playlist.remove_song raises SongNotFoundException, not UnboundLocalError, on an empty playlist."""
        playlist = Playlist("Workout", "2023-01-01")
        with pytest.raises(SongNotFoundException, match="Missing Song does not exist"):
            playlist.remove_song("Missing Song")


    def test_display_duplicate_songs_delegates_to_find(self):
        """Delegates directly to playlist_manager.find_duplicate_songs and returns None."""
        with patch("builtins.input", return_value=""), \
             patch.object(
                 self.playlist_manager,
                 "find_duplicate_songs",
                 wraps=self.playlist_manager.find_duplicate_songs,
             ) as mock_find:
            p = Playlist("Workout", "2026-09-11")
            p.add_song(Song("Song1", "Artist1", "Rock", 200, "2020-01-01"))
            self.playlist_manager.add_playlist(p)

            result = self.router.display_duplicate_songs()

        mock_find.assert_called_once_with()
        self.main_menu.clear_console.assert_called_once()
        assert result is None

    def test_display_duplicate_songs_no_playlists_prints_error(self, capsys):
        """Prints PlaylistNotFoundException when no playlists exist instead of raising it."""
        with patch("builtins.input", side_effect=[""]):
            self.router.display_duplicate_songs()

        self.main_menu.clear_console.assert_called_once()
        assert "Currently there are not any playlists to lookup." in capsys.readouterr().out

    def test_display_duplicate_songs_no_duplicates(self, capsys):
        """Prints 'No duplicates found' when all songs are unique."""
        p = Playlist("Summer", "2026-09-11")
        p.add_song(Song("Hotel California", "Eagles", "Rock", 180, "1990-01-10"))
        p.add_song(Song("Dreams", "Fleetwood Mac", "Rock", 257, "1977-03-24"))
        self.playlist_manager.add_playlist(p)

        with patch("builtins.input", return_value=""):
            self.router.display_duplicate_songs()

        self.main_menu.clear_console.assert_called_once()
        captured = capsys.readouterr()
        assert "No duplicates found" in captured.out

    def test_display_duplicate_songs_across_playlists(self, capsys):
        """Detects duplicate songs spanning multiple playlists and counts them per playlist."""
        summer = Playlist("Summer", "2026-09-11")
        summer.add_song(Song("Hotel California", "Eagles", "Rock", 180, "1990-01-10"))
        summer.add_song(Song("Hotel California", "Eagles", "Rock", 180, "1990-01-10"))

        classic = Playlist("Classic", "2026-09-11")
        classic.add_song(Song("hotel california", "Eagles", "Rock", 180, "1990-01-10"))

        self.playlist_manager.add_playlist(summer)
        self.playlist_manager.add_playlist(classic)

        with patch("builtins.input", return_value=""):
            self.router.display_duplicate_songs()

        self.main_menu.clear_console.assert_called_once()
        captured = capsys.readouterr()
        assert (
            'The song "hotel california" appears in: Summer (2), Classic (1)'
            in captured.out
            )

    def test_sort_playlists_by_name_ascendingly_empty_prints_error(self, capsys):
        """Prints PlaylistNotFoundException when no playlists exist instead of raising it."""
        with patch("builtins.input", side_effect=[""]):
            self.router.sort_playlists_by_name_ascendingly()

        self.main_menu.clear_console.assert_called_once()
        assert "There aren't any playlists to sort." in capsys.readouterr().out

    def test_sort_playlists_by_name_ascendingly_single_playlist(self, capsys):
        """Prints the single-playlist notice when only one playlist exists."""
        summer = Playlist("Summer", "2026-09-11")
        self.playlist_manager.add_playlist(summer)

        with patch("builtins.input", return_value=""):
            self.router.sort_playlists_by_name_ascendingly()

        self.main_menu.clear_console.assert_called_once()
        assert "There's only one playlists available. Nothing to sort" in capsys.readouterr().out

    def test_sort_playlists_ascendingly_single_returns_none(self, capsys):
        """Returns None directly when only one playlist is stored."""
        self.playlist_manager.add_playlist(Playlist("Summer", "2026-09-11"))

        sorted_dict = self.playlist_manager.sort_playlists_ascendingly()

        assert sorted_dict is None
        captured = capsys.readouterr()
        assert "There's only one playlists available. Nothing to sort" in captured.out

    def test_sort_playlists_by_name_ascendingly_multiple(self, capsys):
        """Sorts multiple playlists ascending by name and prints display_all_playlists output."""
        for name in ("Summer", "Classic", "Roadtrip"):
            self.playlist_manager.add_playlist(Playlist(name, "2026-09-11"))
        with patch("builtins.input", return_value=""),\
            patch.object(
                self.playlist_manager,
                "sort_playlists_ascendingly",
                wraps=self.playlist_manager.sort_playlists_ascendingly,
            ) as mock_sort, patch.object(
                self.playlist_manager,
                "display_all_playlists",
                return_value="Classic\nRoadtrip\nSummer",
            ) as mock_display:
            self.router.sort_playlists_by_name_ascendingly()

        mock_sort.assert_called_once_with()
        mock_display.assert_called_once_with()
        self.main_menu.clear_console.assert_called_once()
        assert list(self.playlist_manager.playlists.keys()) == [
            "Classic",
            "Roadtrip",
            "Summer",
        ]
        captured = capsys.readouterr()
        assert "Classic\nRoadtrip\nSummer" in captured.out


    def test_sort_songs_in_each_playlist_ascendingly_success(self, capsys):
        """Displays BEFORE/AFTER headers, calls sort_songs_action, sorts songs ascendingly, and returns None."""
        p1 = Playlist("Workout", "2023-01-01")
        p1.add_song(Song("Zebra", "Artist1", "Rock", 200, "2020-01-01"))
        p1.add_song(Song("Alpha", "Artist1", "Rock", 200, "2020-01-01"))

        p2 = Playlist("Chill", "2023-01-01")
        p2.add_song(Song("Moon", "Artist2", "Ambient", 200, "2020-01-01"))
        p2.add_song(Song("Day", "Artist2", "Ambient", 200, "2020-01-01"))

        self.playlist_manager.add_playlist(p1)
        self.playlist_manager.add_playlist(p2)
        with patch("builtins.input", return_value=""),\
            patch.object(
                self.playlist_manager,
                "sort_songs_action",
                wraps=self.playlist_manager.sort_songs_action,
            ) as spy_sort:
            result = self.router.sort_songs_in_each_playlist_ascendingly()

        assert result is None
        spy_sort.assert_called_once_with()
        self.main_menu.clear_console.assert_called_once()

        captured = capsys.readouterr()
        assert "------BEFORE SORTING------" in captured.out
        assert "------AFTER SORTING------" in captured.out

        before_section, after_section = captured.out.split("------AFTER SORTING------")
        assert before_section.index("Zebra") < before_section.index("Alpha")
        assert after_section.index("Alpha") < after_section.index("Zebra")

    def test_sort_songs_in_each_playlist_ascendingly_no_playlist_prints_error(self, capsys):
        """Prints PlaylistNotFoundException when no playlists exist instead of raising it."""
        with patch("builtins.input", side_effect=[""]):
            self.router.sort_songs_in_each_playlist_ascendingly()

        self.main_menu.clear_console.assert_called_once()
        captured = capsys.readouterr()
        assert "------BEFORE SORTING------" not in captured.out
        assert "------AFTER SORTING------" not in captured.out
        assert "Currently there are not any playlists to lookup." in captured.out

    def test_sort_songs_in_each_playlist_ascendingly_single_playlist(self, capsys):
        """Sorts songs in the only playlist and displays it before and after."""
        p1 = Playlist("Workout", "2023-01-01")
        p1.add_song(Song("Zebra", "Artist1", "Rock", 200, "2020-01-01"))
        p1.add_song(Song("Alpha", "Artist1", "Rock", 200, "2020-01-01"))
        self.playlist_manager.add_playlist(p1)

        with patch("builtins.input", return_value=""), \
            patch.object(
                self.playlist_manager,
                "sort_songs_action",
                wraps=self.playlist_manager.sort_songs_action,
            ) as spy_sort:
            result = self.router.sort_songs_in_each_playlist_ascendingly()

        captured = capsys.readouterr()

        assert result is None
        spy_sort.assert_called_once_with()
        self.main_menu.clear_console.assert_called_once()
        assert "------BEFORE SORTING------" in captured.out
        assert "------AFTER SORTING------" in captured.out
        assert [song.song_name for song in p1.songs] == ["Alpha", "Zebra"]

    def test_sort_songs_in_each_playlist_ascendingly_empty_playlist_prints_error(self, capsys):
        """Prints SongNotFoundException when a playlist has no songs instead of raising it."""
        p1 = Playlist("EmptyPlaylist", "2023-01-01")
        p2 = Playlist("PopulatedPlaylist", "2023-01-01")
        p2.add_song(Song("Song1", "Artist1", "Rock", 200, "2020-01-01"))
        p2.add_song(Song("Song2", "Artist1", "Rock", 200, "2020-01-01"))

        self.playlist_manager.add_playlist(p1)
        self.playlist_manager.add_playlist(p2)

        with patch("builtins.input", side_effect=[""]):
            self.router.sort_songs_in_each_playlist_ascendingly()

        self.main_menu.clear_console.assert_called_once()
        captured = capsys.readouterr()
        assert "------BEFORE SORTING------" in captured.out
        assert "------AFTER SORTING------" not in captured.out
        assert "Currently this playlist has no songs" in captured.out


    def test_shuffle_songs_in_each_playlist_success(self, capsys):
        """Prints BEFORE/AFTER SHUFFLED headers, calls suffle_songs_action, displays playlists, and returns None."""
        p1 = Playlist("Workout", "2023-01-01")
        p1.add_song(Song("Song1", "Artist1", "Rock", 200, "2020-01-01"))
        p1.add_song(Song("Song2", "Artist1", "Rock", 200, "2020-01-01"))

        p2 = Playlist("Chill", "2023-01-01")
        p2.add_song(Song("Song3", "Artist2", "Ambient", 200, "2020-01-01"))
        p2.add_song(Song("Song4", "Artist2", "Ambient", 200, "2020-01-01"))

        self.playlist_manager.add_playlist(p1)
        self.playlist_manager.add_playlist(p2)
        with patch("builtins.input", return_value=""),\
            patch.object(
                self.playlist_manager,
                "suffle_songs_action",
                wraps=self.playlist_manager.suffle_songs_action,
            ) as spy_shuffle:
            result = self.router.shuffle_songs_in_each_playlist()

        assert result is None
        spy_shuffle.assert_called_once_with()
        self.main_menu.clear_console.assert_called_once()

        captured = capsys.readouterr()
        assert "------BEFORE SHUFFLED------" in captured.out
        assert "------AFTER SHUFFLED------" in captured.out

        before_section, after_section = captured.out.split("------AFTER SHUFFLED------")
        assert "Workout" in before_section and "Chill" in before_section
        assert "Workout" in after_section and "Chill" in after_section

    def test_shuffle_songs_in_each_playlist_no_playlists_prints_notice(self, capsys):
        """Prints the no-playlists notice and does not shuffle when no playlists exist."""
        with patch("builtins.input", side_effect=[""]), \
             patch.object(self.playlist_manager, "suffle_songs_action") as mock_shuffle:
            result = self.router.shuffle_songs_in_each_playlist()

        assert result is None
        mock_shuffle.assert_not_called()
        self.main_menu.clear_console.assert_called_once()
        captured = capsys.readouterr()
        assert "There aren't any playlists available." in captured.out
        assert "------BEFORE SHUFFLED------" not in captured.out
        assert "------AFTER SHUFFLED------" not in captured.out

    # Parametrize runs this test once per song_count value (0 or 1) below, covering playlists with no songs and one song.
    @pytest.mark.parametrize("song_count", [0, 1])
    def test_shuffle_songs_in_each_playlist_nothing_to_shuffle_prints_notice(self, song_count, capsys):
        """Prints the nothing-to-shuffle notice when every playlist has at most one song."""
        p1 = Playlist("Roadtrip", "2023-01-01")
        for i in range(song_count):
            p1.add_song(Song(f"Song{i}", "Artist1", "Rock", 200, "2020-01-01"))
        self.playlist_manager.add_playlist(p1)

        with patch("builtins.input", side_effect=[""]), \
             patch.object(self.playlist_manager, "suffle_songs_action") as spy_shuffle:
            result = self.router.shuffle_songs_in_each_playlist()

        assert result is None
        spy_shuffle.assert_not_called()
        self.main_menu.clear_console.assert_called_once()
        captured = capsys.readouterr()
        assert "Currently there's nothing to shuffle. Every playlist has at most one song." in captured.out
        assert "------BEFORE SHUFFLED------" not in captured.out
        assert "------AFTER SHUFFLED------" not in captured.out

    # Parametrize runs this test once per exception below, verifying shuffle_songs prints the caught error and returns to the menu.
    @pytest.mark.parametrize(
        "exception",
        [
            SongNotFoundException("No songs to shuffle in this playlist"),
            PlaylistNotFoundException("Currently there are not any playlists to lookup."),
        ],
    )
    def test_shuffle_songs_in_each_playlist_prints_caught_exception(self, exception, capsys):
        """Prints a caught error from suffle_songs_action and returns to the menu instead of raising it."""
        p1 = Playlist("Workout", "2023-01-01")
        p1.add_song(Song("Song1", "Artist1", "Rock", 200, "2020-01-01"))
        p1.add_song(Song("Song2", "Artist1", "Rock", 200, "2020-01-01"))
        self.playlist_manager.add_playlist(p1)

        with patch("builtins.input", side_effect=[""]), \
             patch.object(self.playlist_manager, "suffle_songs_action", side_effect=exception):
            self.router.shuffle_songs_in_each_playlist()

        self.main_menu.clear_console.assert_called_once()
        assert str(exception) in capsys.readouterr().out



    def test_display_all_playlists_success(self, capsys):
        """Delegates to display_all_playlists, prints the playlists separated by blank lines, and returns None."""
        summer = Playlist("Summer", "2026-09-11")
        classic = Playlist("Classic", "2026-09-11")
        self.playlist_manager.add_playlist(summer)
        self.playlist_manager.add_playlist(classic)
        with patch("builtins.input", return_value=""),\
            patch.object(
                self.playlist_manager,
                "display_all_playlists",
                wraps=self.playlist_manager.display_all_playlists,
            ) as mock_display:
            result = self.router.display_all_playlists()

        mock_display.assert_called_once_with()
        self.main_menu.clear_console.assert_called_once()
        assert result is None
        captured = capsys.readouterr()
        separator = "-" * 74
        assert f"{separator}\n{summer}\n\n{classic}\n" == captured.out

    def test_display_all_playlists_single_playlist(self):
        """Returns a single playlist string without extra blank separators."""
        summer = Playlist("Summer", "2026-09-11")
        self.playlist_manager.add_playlist(summer)

        output = self.playlist_manager.display_all_playlists()

        assert output == str(summer)

    def test_display_all_playlists_empty_prints_error(self, capsys):
        """Prints PlaylistNotFoundException when no playlists exist instead of raising it."""
        with patch("builtins.input", side_effect=[""]):
            self.router.display_all_playlists()

        self.main_menu.clear_console.assert_called_once()
        assert "Currently there are not any playlists to lookup." in capsys.readouterr().out



    def test_export_playlist_and_their_songs_success(self):
        """Test that the method prompts for a filename, exports the playlists as they were before
        memory was cleared, clears memory, and returns None."""
        summer = Playlist("Summer", "2026-09-11")
        summer.add_song(Song("Hotel California", "Eagles", "Rock", 180, "1990-01-10"))
        self.playlist_manager.add_playlist(summer)

        exported = {}

        def record_export(filename, data):
            # copy at call time, because the router clears the dict after exporting
            assert filename == "export.txt"
            exported.update(data)

        with patch("builtins.input", side_effect=["export.txt", ""]) as mock_input, \
            patch.object(self.file, "export_playlist", side_effect=record_export) as mock_export:
            result = self.router.export_playlist_and_their_songs()

        mock_input.assert_any_call(
            "Insert the filename you want to create with all the playlists (Playlists will be removed from memory): "
        )
        mock_input.assert_called_with("Press any key to return to the main menu: ")
        mock_export.assert_called_once()
        assert exported == {"Summer": summer}
        assert self.playlist_manager.playlists == {}
        self.main_menu.clear_console.assert_called_once()
        assert result is None


    def test_export_playlist_and_their_songs_empty_prints_notice(self, capsys):
        """Prints the no-playlists notice without exporting when no playlists exist."""
        with patch("builtins.input", side_effect=[""]), \
             patch.object(self.file, "export_playlist") as mock_export:
            self.router.export_playlist_and_their_songs()

        mock_export.assert_not_called()
        self.main_menu.clear_console.assert_called_once()
        assert "Currently there isn't atleast one playlist available to export." in capsys.readouterr().out

    def test_export_playlist_and_their_songs_empty_filename_reprompts(self, capsys):
        """Re-requests the filename while it is empty before exporting."""
        summer = Playlist("Summer", "2026-09-11")
        self.playlist_manager.add_playlist(summer)

        with patch("builtins.input", side_effect=["", "export.txt", ""]), \
             patch.object(self.file, "export_playlist") as mock_export:
            self.router.export_playlist_and_their_songs()

        mock_export.assert_called_once()
        self.main_menu.clear_console.assert_called_once()
        captured = capsys.readouterr()
        assert "Filename cannot be empty. Please try again." in captured.out
        assert "Playlists removed from memory" in captured.out

    def test_export_playlist_and_their_songs_invalid_extension_reprompts(self, capsys):
        """Re-requests the filename until it has a supported file extension."""
        summer = Playlist("Summer", "2026-09-11")
        self.playlist_manager.add_playlist(summer)

        with patch("builtins.input", side_effect=["playlist.pdf", "playlist.txt", ""]), \
             patch.object(self.file, "export_playlist") as mock_export:
            self.router.export_playlist_and_their_songs()

        mock_export.assert_called_once()
        self.main_menu.clear_console.assert_called_once()
        captured = capsys.readouterr()
        assert "Please provide a valid file extension  (.txt)" in captured.out
        assert "Playlists removed from memory" in captured.out

    def test_export_playlist_whitespace_error_message(self, capsys):
        #arrange
        playlist = Playlist("Workout","2020-10-10")
        self.router.playlist_manager.playlists = {"Rock": playlist}
        
        self.router.input_helper.get_non_empty_input = MagicMock(
            side_effect=["my playlist.txt", "valid_playlist.txt"]
        )

        #act
        with patch.object(self.router.file, "export_playlist"), \
         patch("builtins.input", return_value=""):
            self.router.export_playlist_and_their_songs()

        #assert
        captured = capsys.readouterr()
        assert "The filename cannot contain spaces." in captured.out

    # Parametrize runs this test once per exception below, verifying export_playlist prints the caught error and returns to the menu.
    @pytest.mark.parametrize(
        "exception",
        [
            EmptyArgumentException("Filename cannot be empty"),
            InvalidFileTypeException("Please provide a valid file extension"),
            ValueError("Invalid export data"),
        ],
    )
    def test_export_playlist_and_their_songs_prints_caught_exception(self, exception, capsys):
        """Prints a caught error from file.export_playlist and returns to the menu instead of raising it."""
        summer = Playlist("Summer", "2026-09-11")
        self.playlist_manager.add_playlist(summer)

        with patch("builtins.input", side_effect=["export.txt", ""]), \
             patch.object(self.file, "export_playlist", side_effect=exception):
            self.router.export_playlist_and_their_songs()

        self.main_menu.clear_console.assert_called_once()
        assert str(exception) in capsys.readouterr().out


    def test_export_then_load_round_trip(self, tmp_path, monkeypatch):
        """Test that a playlist exported to a file and loaded back keeps its name, date and every song field."""
        #chdir into tmp_path so the filename has no folder path, which avoids whitespace checks on the path
        monkeypatch.chdir(tmp_path)

        original = Playlist_Manager(File())
        jazz = Playlist("Jazz", "2023-01-01")
        jazz.add_song(Song("Dreams", "Fleetwood Mac", "Rock", 257, "1977-03-24"))
        jazz.add_song(Song("Hotel California", "Eagles", "Rock", 180, "1990-01-10"))
        original.add_playlist(jazz)
        original.add_playlist(Playlist("Empty List", "2023-02-01"))

        File().export_playlist("roundtrip.txt", original.playlists)

        loaded = Playlist_Manager(File())
        loaded.load_playlist_action("roundtrip.txt")

        def snapshot(manager):
            """Returns name -> (creation_date, [song fields]) so the two managers can be compared."""
            return {
                name: (
                    p.creation_date,
                    [(s.song_name, s.singer_name, s.genre, s.duration, s.release_time) for s in p.songs],
                )
                for name, p in manager.playlists.items()
            }

        assert snapshot(loaded) == snapshot(original)

    def test_exit_application_and_print_goodbye(self, capsys):
        """Tests that program goodbyes users and terminates"""
        
        with pytest.raises(SystemExit) as exc_info:
            self.router.exit_application()
        
        # Verify exit code is 0
        assert exc_info.value.code == 0
        
        # Verify printed output
        captured = capsys.readouterr()
        assert 'THANKS FOR USING SUNDERFY. HAVE A NICE DAY !' in captured.out



    def test_route_returns_to_menu_on_playlist_error(self, capsys):
        """Test that route() prints a caught exception instead of crashing the app."""
        with patch("builtins.input", side_effect=[""]), \
             patch.object(self.playlist_manager, "display_all_playlists",
                          side_effect=PlaylistNotFoundException("No playlists")):
            self.router.route(11)  # option 11 = display_all_playlists

        assert "No playlists" in capsys.readouterr().out