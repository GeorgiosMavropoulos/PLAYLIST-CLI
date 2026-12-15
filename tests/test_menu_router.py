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

    - rename_playlist:
        a. test that display_all_playlists is called and prints available playlists.
        b. test that PlaylistNotFoundException is raised and input is not prompted when no playlists are found.
        c. test that get_playlist is called with the exact playlist name typed by the user.
        d. test that PlaylistNotFoundException is raised and rename_playlist is not called when the target playlist does not exist.
        e. test that rename_playlist is called with the old and new names and prints the success message and updated playlist.
        f. test against invalid old playlist name inputs (empty, whitespace-only, spaces inside name, None).
        g. test against invalid new playlist name inputs (empty, whitespace-only, None) without printing success.
        h. test that multi-word target playlist names with spaces between words are allowed.
        i. test that DuplicatePlaylistException is raised when renaming to an existing playlist name without printing success.

    - remove_playlist:
        a. test that display_all_playlists is called and prints available playlists before prompting.
        b. test that PlaylistNotFoundException is raised and input is not prompted when no playlists are found.
        c. test that delete_playlist is called with the exact playlist name typed by the user.
        d. test that PlaylistNotFoundException is raised and the verification print does not run when the target playlist does not exist.
        e. test that delete_playlist removes the playlist and its songs, prints the verification message, and reprints the remaining playlists.
        f. test against invalid playlist name inputs (empty, whitespace-only, non-string type / None) raising argument exceptions.
        g. test that multi-word target playlist names with spaces between words are allowed.
        h. test that PlaylistNotFoundException is raised on the second display_all_playlists call when deleting the last remaining playlist.
        j. test that delete an empty playlist succeeds.

    - remove_song_from_playlist:
        a. test the method successfully removed a song from a playlist (calls display_all_playlists, get_playlist, remove_song, and prints).
        b. test that the method self.playlist_manager.get_playlist(playlist_name) raises the expected exceptions if input is invalid.
        c. test that the method self.playlist_manager.get_playlist(playlist_name) raises the expected exception if playlist does not exist.
        d. test that print(self.playlist_manager.display_all_playlists()) raises the expected exception if no playlist exists.
        e. test that playlist.remove_song(song_to_delete) raises the expected exceptions against invalid inputs or if song does not exist.
    
    -display_duplicate_songs:
        a. test that the method delegates directly to self.playlist_manager.find_duplicate_songs() and returns None.
        b. test that self.playlist_manager.find_duplicate_songs() raises PlaylistNotFoundException when no playlists exist.
        c. test that the method prints 'No duplicates found' when all songs are unique.
        d. test that self.playlist_manager.find_duplicate_songs() detects duplicate songs inside a single playlist (case-insensitive) and prints the count.
        e. test that the method detects duplicate songs spanning multiple playlists and prints the count per playlist.

    -sort_playlists_by_name_ascendingly:
        a. test that self.playlist_manager.sort_playlists_ascendingly() raises PlaylistNotFoundException when no playlists exist.
        b. test that the method prints the single-playlist notice, calls sort_playlists_ascendingly() and display_all_playlists(), and returns None when only one playlist exists.
        c. test that self.playlist_manager.sort_playlists_ascendingly() returns None and prints the single-playlist notice when only one playlist is stored.
        d. test that the method sorts multiple playlists ascending by name and prints the output of self.playlist_manager.display_all_playlists().


     - sort_songs_in_each_playlist_ascendingly:
        a. test that the method displays playlists before and after sorting, calls self.playlist_manager.sort_songs_action(), and returns None.
        b. test that the method raises PlaylistNotFoundException on the initial display_all_playlists() call without calling sort_songs_action() when no playlists exist.
        c. test that the method prints the "Currently there aren't any playlists available to sort songs" message and still displays playlists before and after when only 1 playlist exists.
        d. test that SongNotFoundException propagates when multiple playlists exist and at least one playlist is empty (0 songs).

    - shuffle_songs_in_each_playlist:
        a. test that the method prints BEFORE/AFTER SHUFFLED headers, delegates to self.playlist_manager.suffle_songs_action(), displays playlists before and after, and returns None.
        b. test that the method raises PlaylistNotFoundException on the initial display_all_playlists() call without calling suffle_songs_action() when no playlists exist.
        c. test that the method prints the single-song notice and still displays playlists before and after when a playlist has only 1 song.
        d. test that SongNotFoundException propagates when a playlist exists with 0 songs.

        
    - display_all_playlists:
        a. test that the method delegates to self.playlist_manager.display_all_playlists(), prints the playlists separated by blank lines, and returns None.
        b. test that self.playlist_manager.display_all_playlists() returns a single playlist string without extra blank separators.
        c. test that self.playlist_manager.display_all_playlists() raises PlaylistNotFoundException when no playlists exist.
    
    - export_playlist_and_their_songs:
        a. test that the method prompts for a filename, calls self.file.export_playlist(filename, playlists), and returns None.
        b. test that the method raises PlaylistNotFoundException without prompting or exporting when no playlists exist.
        c. test that self.file.export_playlist(filename, playlists) raises the expected exception (EmptyArgumentException, ArgumentContainsWhiteSpacesException, or InvalidTypeArgumentException) for invalid filenames.
    
    - test_export_then_load_round_trip
      a. test that successfully exports and re-imports the same file.


    - exit_application:
        a. thest that program terminates and goodbyes users.


    - test_route_returns_to_menu_on_playlist_error
      a. Test that exceptions are being caught rather crashing the app.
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

        with patch("builtins.input", side_effect=["Workout", "Song1", "Artist1", "Rock", "300", "2020-01-01", ""]), \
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

        with patch("builtins.input", side_effect=["Workout", "Song1", "NewSong", "", "", "", "",""]):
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

        with patch("builtins.input", side_effect=["Workout", "Song1", "", "", "", "", "",""]):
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


    def test_rename_playlist_display_all_playlists_called(self, capsys):
            """Calls display_all_playlists and prints available playlists."""
            p = Playlist("Workout", "2023-01-01")
            self.playlist_manager.add_playlist(p)

            with patch("builtins.input", side_effect=["Workout", "Cardio",""]), \
                patch.object(
                    self.playlist_manager,
                    "display_all_playlists",
                    wraps=self.playlist_manager.display_all_playlists,
                ) as mock_display:
                self.router.rename_playlist()

            mock_display.assert_called_once()
            captured = capsys.readouterr()
            assert "Workout" in captured.out

    def test_rename_playlist_2_display_all_playlists_not_found(self):
        """Stops with PlaylistNotFoundException if display_all_playlists finds no playlists."""
        with patch.object(
            self.playlist_manager,
            "display_all_playlists",
            side_effect=PlaylistNotFoundException("No playlists"),
        ), patch("builtins.input") as mock_input:
            with pytest.raises(PlaylistNotFoundException):
                self.router.rename_playlist()

        mock_input.assert_not_called()

    def test_rename_playlist_get_playlist_called_with_user_input(self):
        """Calls get_playlist with the exact playlist name typed by the user."""
        p = Playlist("Workout", "2023-01-01")
        self.playlist_manager.add_playlist(p)

        with patch("builtins.input", side_effect=["Workout", "Cardio",""]), \
             patch.object(
                 self.playlist_manager,
                 "get_playlist",
                 wraps=self.playlist_manager.get_playlist,
             ) as mock_get:
            self.router.rename_playlist()

        mock_get.assert_called_once_with("Workout")

    def test_rename_playlist_get_playlist_not_found(self):
        """Raises PlaylistNotFoundException when get_playlist cannot find the playlist."""
        p = Playlist("Workout", "2023-01-01")
        self.playlist_manager.add_playlist(p)

        with patch("builtins.input", side_effect=["Nonexistent", "Cardio"]) as mock_input, \
             patch.object(self.playlist_manager, "rename_playlist") as mock_rename:
            with pytest.raises(PlaylistNotFoundException):
                self.router.rename_playlist()

        assert mock_input.call_count == 1
        mock_rename.assert_not_called()

    def test_rename_playlist_success_calls_rename_and_prints_output(self, capsys):
        """5. Calls rename_playlist(playlist.playlist_name, new_playlist_name) and prints success and playlist."""
        p = Playlist("Workout", "2023-01-01")
        self.playlist_manager.add_playlist(p)

        with patch("builtins.input", side_effect=["Workout", "Cardio",""]) as mock_input, \
             patch.object(
                 self.playlist_manager,
                 "rename_playlist",
                 wraps=self.playlist_manager.rename_playlist,
             ) as mock_rename:
            self.router.rename_playlist()

        mock_input.assert_any_call("Insert playlist's name to change: ")
        mock_input.assert_any_call("Insert new name for the playlist Workout: ")
        mock_rename.assert_called_once_with("Workout", "Cardio")

        captured = capsys.readouterr()
        
        assert str(p) in captured.out

    @pytest.mark.parametrize(
        "bad_old_name",
        [
            "",
            "   ",
            "Bad Name",
            None,
        ],
    )
    def test_rename_playlist_invalid_old_name_inputs(self, bad_old_name):
        """Propagates validation exceptions from get_playlist for invalid playlist_name inputs."""
        p = Playlist("Workout", "2023-01-01")
        self.playlist_manager.add_playlist(p)

        with patch("builtins.input", side_effect=[bad_old_name, "Cardio"]):
            with pytest.raises(
                (
                    EmptyArgumentException,
                    InvalidTypeArgumentException,
                    ArgumentContainsWhiteSpacesException,
                    PlaylistNotFoundException,
                )
            ):
                self.router.rename_playlist()

    @pytest.mark.parametrize(
        "bad_new_name",
        [
            "",
            "   ",
            
            None,
        ],
    )
    def test_rename_playlist_invalid_new_name_inputs(self,  bad_new_name):
        """Propagates validation exceptions from rename_playlist and does not print success."""
        p = Playlist("Workout", "2023-01-01")
        self.playlist_manager.add_playlist(p)

        with patch("builtins.input", side_effect=["Workout", bad_new_name]):
            with pytest.raises(
                (
                    EmptyArgumentException,
                    InvalidTypeArgumentException,
                    ArgumentContainsWhiteSpacesException,
                )
            ):
                self.router.rename_playlist()

        
        assert set(self.playlist_manager.playlists) == {"Workout"}

    def test_rename_playlist_allows_spaces_between_words(self, capsys):
        """Allows multi-word target playlist names such as 'New Name'."""
        p = Playlist("Workout", "2023-01-01")
        self.playlist_manager.add_playlist(p)

        with patch("builtins.input", side_effect=["Workout", "New Name",""]):
            self.router.rename_playlist()

        captured = capsys.readouterr()
        assert "Playlist's name changed to: New Name" in captured.out
        assert "Playlist: New Name (0 songs)" in captured.out

    def test_rename_playlist_duplicate_target_name(self):
        """Raises DuplicatePlaylistException when renaming to an existing playlist name, and changes nothing."""
        self.playlist_manager.add_playlist(Playlist("Workout", "2023-01-01"))
        self.playlist_manager.add_playlist(Playlist("Cardio", "2023-01-02"))

        with patch("builtins.input", side_effect=["Workout", "Cardio"]):
            with pytest.raises(DuplicatePlaylistException):
                self.router.rename_playlist()

        assert set(self.playlist_manager.playlists) == {"Workout", "Cardio"}

    def test_remove_playlist_success(self, capsys):
        """Test that successfully calls delete_playlist and reprints remaining playlists."""
        p1 = Playlist("Workout", "2023-01-01")
        p2 = Playlist("Favorites", "2023-01-02")
        song = Song("Song1", "Artist1", "Rock", 200, "2020-01-01")
        p1.add_song(song)
        self.playlist_manager.add_playlist(p1)
        self.playlist_manager.add_playlist(p2)

        with patch("builtins.input", return_value="Workout"), \
             patch.object(
                 self.playlist_manager,
                 "delete_playlist",
                 wraps=self.playlist_manager.delete_playlist,
             ) as mock_delete:
            self.router.remove_playlist()

        mock_delete.assert_called_once_with("Workout")
        captured = capsys.readouterr()
        assert "Printing the playlists again to verify deletion." in captured.out
        assert "Favorites" in captured.out

    def test_delete_empty_playlist_succeeds(self):
        """Test that deleting a playlist with no songs removes it without raising an error."""
        manager = Playlist_Manager(File())
        manager.add_playlist(Playlist("Empty", "2023-01-01"))

        manager.delete_playlist("Empty")

        assert "Empty" not in manager.playlists


    def test_remove_playlist_falsed_name(self):
        """Test that falsed playlist name (e.g. empty, whitespace, invalid type) raises argument exceptions."""
        p = Playlist("Workout", "2023-01-01")
        song = Song("Song1", "Artist1", "Rock", 200, "2020-01-01")
        p.add_song(song)
        self.playlist_manager.add_playlist(p)

        for bad_input in ("", "   ", 123):
            with patch("builtins.input", return_value=bad_input):
                with pytest.raises((
                    EmptyArgumentException,
                    ArgumentContainsWhiteSpacesException,
                    InvalidTypeArgumentException,
                )):
                    self.router.remove_playlist()

    def test_remove_playlist_does_not_exist(self):
        """Test that playlist name which does not exist raises PlaylistNotFoundException."""
        p = Playlist("Workout", "2023-01-01")
        self.playlist_manager.add_playlist(p)

        with patch("builtins.input", return_value="NonExistent"):
            with pytest.raises(PlaylistNotFoundException):
                self.router.remove_playlist()


    def test_remove_playlist_not_found_exception_on_display(self):
        """Test that if no playlists exist to display PlaylistNotFoundException is raised."""
        with patch.object(
            self.playlist_manager,
            "display_all_playlists",
            side_effect=PlaylistNotFoundException("No playlists found"),
        ):
            with pytest.raises(PlaylistNotFoundException):
                self.router.remove_playlist()

    def test_remove_song_from_playlist_success(self, capsys):
        """Test the method successfully removed a song from a playlist."""
        p = Playlist("Workout", "2023-01-01")
        song = Song("Song1", "Artist1", "Rock", 200, "2020-01-01")
        p.add_song(song)
        self.playlist_manager.add_playlist(p)

        with patch("builtins.input", side_effect=["Workout", "Song1",""]), \
             patch.object(self.playlist_manager, "display_all_playlists", wraps=self.playlist_manager.display_all_playlists) as mock_display, \
             patch.object(self.playlist_manager, "get_playlist", wraps=self.playlist_manager.get_playlist) as mock_get, \
             patch.object(p, "remove_song", wraps=p.remove_song) as mock_remove:

            self.router.remove_song_from_playlist()

        assert mock_display.call_count >= 1
        mock_get.assert_called_once_with("Workout")
        mock_remove.assert_called_once_with("Song1")
        captured = capsys.readouterr()
        assert "Song1 has been deleted!" in captured.out

    def test_remove_song_from_playlist_song_does_not_exist(self):
        """Test that SongNotFoundException is raised when the song does not exist in the playlist."""
        p = Playlist("Workout", "2023-01-01")
        s = Song("Existing Song", "Artist", "Pop", 200, "2023-01-01")
        p.add_song(s)
        self.playlist_manager.add_playlist(p)

        with patch("builtins.input", side_effect=["Workout", "NonExistent Song"]):
            with pytest.raises(SongNotFoundException):
                self.router.remove_song_from_playlist()

    def test_remove_song_from_playlist_get_playlist_invalid_input(self):
        """Test that get_playlist raises the expected exceptions if input is invalid."""
        p = Playlist("Workout", "2023-01-01")
        self.playlist_manager.add_playlist(p)

        for bad_input in ("", "   ", None):
            with patch("builtins.input", side_effect=[bad_input, "Song1"]):
                with pytest.raises((EmptyArgumentException, ArgumentContainsWhiteSpacesException, InvalidTypeArgumentException)):
                    self.router.remove_song_from_playlist()

    def test_remove_song_from_playlist_get_playlist_not_found(self):
        """Test that get_playlist raises PlaylistNotFoundException if playlist does not exist."""
        with patch("builtins.input", side_effect=["NonExistent", "Song1"]):
            with pytest.raises(PlaylistNotFoundException):
                self.router.remove_song_from_playlist()

    def test_remove_song_from_playlist_display_not_found(self):
        """Test that display_all_playlists raises PlaylistNotFoundException if no playlist exists."""
        with patch.object(self.playlist_manager, "display_all_playlists", side_effect=PlaylistNotFoundException("No playlists")):
            with pytest.raises(PlaylistNotFoundException):
                self.router.remove_song_from_playlist()

    

    def test_remove_song_from_playlist_song_invalid_or_not_found(self):
        """Test that playlist.remove_song raises expected exceptions against invalid inputs or if song does not exist."""
        p = Playlist("Workout", "2023-01-01")
        song = Song("Song1", "Artist1", "Rock", 200, "2020-01-01")
        p.add_song(song)
        self.playlist_manager.add_playlist(p)

        with patch("builtins.input", side_effect=["Workout", "NonExistentSong"]):
            with pytest.raises(SongNotFoundException):
                self.router.remove_song_from_playlist()

        for bad_song in ("", "   ", None):
            with patch("builtins.input", side_effect=["Workout", bad_song]):
                with pytest.raises((EmptyArgumentException, ArgumentContainsWhiteSpacesException, InvalidTypeArgumentException)):
                    self.router.remove_song_from_playlist()

    def test_playlist_remove_song_on_empty_playlist_raises_song_not_found(self):
        """Test that Playlist.remove_song raises SongNotFoundException, not UnboundLocalError, on an empty playlist."""
        playlist = Playlist("Workout", "2023-01-01")
        with pytest.raises(SongNotFoundException, match="Missing Song does not exist"):
            playlist.remove_song("Missing Song")


    def test_display_duplicate_songs_delegates_to_find(self):
        """Router delegates directly to playlist_manager.find_duplicate_songs."""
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
        assert result is None



    def test_display_duplicate_songs_no_playlists_raises(self):
        """Raises PlaylistNotFoundException when no playlists exist."""
        with pytest.raises(
            PlaylistNotFoundException,
            match="Currently there are not any playlists to lookup.",
        ):
            self.router.display_duplicate_songs()

    def test_display_duplicate_songs_no_duplicates(self, capsys):
        """Prints 'No duplicates found' when all songs are unique."""
        p = Playlist("Summer", "2026-09-11")
        p.add_song(Song("Hotel California", "Eagles", "Rock", 180, "1990-01-10"))
        p.add_song(Song("Dreams", "Fleetwood Mac", "Rock", 257, "1977-03-24"))
        self.playlist_manager.add_playlist(p)

        with patch("builtins.input", return_value=""):
            self.router.display_duplicate_songs()

        captured = capsys.readouterr()
        assert "No duplicates found" in captured.out



    def test_display_duplicate_songs_across_playlists(self, capsys):
        """Detects duplicate songs spanning multiple playlists and counts per playlist."""
        summer = Playlist("Summer", "2026-09-11")
        summer.add_song(Song("Hotel California", "Eagles", "Rock", 180, "1990-01-10"))
        summer.add_song(Song("Hotel California", "Eagles", "Rock", 180, "1990-01-10"))

        classic = Playlist("Classic", "2026-09-11")
        classic.add_song(Song("hotel california", "Eagles", "Rock", 180, "1990-01-10"))

        self.playlist_manager.add_playlist(summer)
        self.playlist_manager.add_playlist(classic)

        with patch("builtins.input", return_value=""):
            self.router.display_duplicate_songs()

        captured = capsys.readouterr()
        assert (
            'The song "hotel california" appears in: Summer (2), Classic (1)'
            in captured.out
            )

    def test_sort_playlists_by_name_ascendingly_empty_raises(self):
        """Raises PlaylistNotFoundException when no playlists exist."""
        with pytest.raises(
            PlaylistNotFoundException,
            match="There aren't any playlists to sort.",
        ):
            self.router.sort_playlists_by_name_ascendingly() 


    def test_sort_playlists_by_name_ascendingly_single_playlist(self, capsys):
        """Prints the single-playlist notice when only one playlist exists."""
        summer = Playlist("Summer", "2026-09-11")
        self.playlist_manager.add_playlist(summer)

        with patch("builtins.input", return_value=""):
            self.router.sort_playlists_by_name_ascendingly()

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

        captured = capsys.readouterr()
        assert "------BEFORE SORTING------" in captured.out
        assert "------AFTER SORTING------" in captured.out

        before_section, after_section = captured.out.split("------AFTER SORTING------")
        assert before_section.index("Zebra") < before_section.index("Alpha")
        assert after_section.index("Alpha") < after_section.index("Zebra")

    def test_sort_songs_in_each_playlist_ascendingly_raises_if_no_playlist_exists(self, capsys):
        """Raises PlaylistNotFoundException with error message if no playlist exists."""
        with pytest.raises(PlaylistNotFoundException) as exc_info:
            self.router.sort_songs_in_each_playlist_ascendingly()

        captured = capsys.readouterr()
        assert "------BEFORE SORTING------" in captured.out
        assert "------AFTER SORTING------" not in captured.out
        assert "Currently there are not any playlists to lookup." in str(exc_info.value)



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
        assert "------BEFORE SORTING------" in captured.out
        assert "------AFTER SORTING------" in captured.out
        assert [song.song_name for song in p1.songs] == ["Alpha", "Zebra"]

    

    def test_sort_songs_in_each_playlist_ascendingly_empty_playlist_raises(self, capsys):
        """Propagates SongNotFoundException when >1 playlists exist and at least one has 0 songs."""
        p1 = Playlist("EmptyPlaylist", "2023-01-01")
        p2 = Playlist("PopulatedPlaylist", "2023-01-01")
        p2.add_song(Song("Song1", "Artist1", "Rock", 200, "2020-01-01"))
        p2.add_song(Song("Song2", "Artist1", "Rock", 200, "2020-01-01"))

        self.playlist_manager.add_playlist(p1)
        self.playlist_manager.add_playlist(p2)

        with pytest.raises(SongNotFoundException):
            self.router.sort_songs_in_each_playlist_ascendingly()

        captured = capsys.readouterr()
        assert "------BEFORE SORTING------" in captured.out
        assert "------AFTER SORTING------" not in captured.out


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

        captured = capsys.readouterr()
        assert "------BEFORE SHUFFLED------" in captured.out
        assert "------AFTER SHUFFLED------" in captured.out

        before_section, after_section = captured.out.split("------AFTER SHUFFLED------")
        assert "Workout" in before_section and "Chill" in before_section
        assert "Workout" in after_section and "Chill" in after_section

    def test_shuffle_songs_in_each_playlist_no_playlists_raises(self, capsys):
        """Raises PlaylistNotFoundException on initial display_all_playlists when no playlists exist."""
        with patch.object(self.playlist_manager, "suffle_songs_action") as mock_shuffle:
            with pytest.raises(PlaylistNotFoundException):
                self.router.shuffle_songs_in_each_playlist()

        mock_shuffle.assert_not_called()
        captured = capsys.readouterr()
        assert "------BEFORE SHUFFLED------" in captured.out
        assert "------AFTER SHUFFLED------" not in captured.out

    def test_shuffle_songs_in_each_playlist_single_song_playlist(self, capsys):
        """Prints single-song notice and displays playlists before and after when playlist has 1 song."""
        p1 = Playlist("Roadtrip", "2023-01-01")
        p1.add_song(Song("OnlySong", "Artist1", "Rock", 200, "2020-01-01"))
        self.playlist_manager.add_playlist(p1)
        with patch("builtins.input", return_value=""),\
            patch.object(
            self.playlist_manager,
            "suffle_songs_action",
            wraps=self.playlist_manager.suffle_songs_action,
        ) as spy_shuffle:
            result = self.router.shuffle_songs_in_each_playlist()

        assert result is None
        spy_shuffle.assert_called_once_with()

        captured = capsys.readouterr()
        assert "------BEFORE SHUFFLED------" in captured.out
        assert "There's only one song in this playlist, nothing to shuffle" in captured.out
        assert "------AFTER SHUFFLED------" in captured.out

    def test_shuffle_songs_in_each_playlist_empty_playlist_raises(self, capsys):
        """Propagates SongNotFoundException when a playlist has 0 songs."""
        p1 = Playlist("EmptyPlaylist", "2023-01-01")
        self.playlist_manager.add_playlist(p1)

        with pytest.raises(SongNotFoundException, match="No songs to shuffle in this playlist"):
            self.router.shuffle_songs_in_each_playlist()

        captured = capsys.readouterr()
        assert "------BEFORE SHUFFLED------" in captured.out
        assert "------AFTER SHUFFLED------" not in captured.out



    def test_display_all_playlists_success(self, capsys):
        """Test that the method delegates to self.playlist_manager.display_all_playlists(), prints the playlists separated by blank lines, and returns None."""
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
        assert result is None
        captured = capsys.readouterr()
        separator = "-" * 74
        assert f"{separator}\n{summer}\n\n{classic}\n" == captured.out


    def test_display_all_playlists_single_playlist(self):
        """Test that self.playlist_manager.display_all_playlists() returns a single playlist string without extra blank separators."""
        summer = Playlist("Summer", "2026-09-11")
        self.playlist_manager.add_playlist(summer)

        output = self.playlist_manager.display_all_playlists()

        assert output == str(summer)


    def test_display_all_playlists_empty_raises(self):
        """Test that self.playlist_manager.display_all_playlists() raises PlaylistNotFoundException when no playlists exist."""
        with pytest.raises(
            PlaylistNotFoundException,
            match="Currently there are not any playlists to lookup.",
        ):
            self.router.display_all_playlists()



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


    def test_export_playlist_and_their_songs_empty_raises(self):
        """Test that the method raises PlaylistNotFoundException without prompting or exporting when no playlists exist."""
        with patch("builtins.input") as mock_input, patch.object(
            self.file, "export_playlist"
        ) as mock_export:
            with pytest.raises(
                PlaylistNotFoundException,
                match="Currently there isn't any playlist to export",
            ):
                self.router.export_playlist_and_their_songs()

        mock_input.assert_not_called()
        mock_export.assert_not_called()


    @pytest.mark.parametrize(
    ("bad_filename", "expected_exc"),
        [
            ("", EmptyArgumentException),
            (None, EmptyArgumentException),
            ("   ", ArgumentContainsWhiteSpacesException),
            (123, InvalidTypeArgumentException),
        ],
    )

    def test_export_playlist_and_their_songs_invalid_filename(
        self, bad_filename, expected_exc
    ):
        """Test that self.file.export_playlist(filename, playlists) raises the expected exception for invalid filenames."""
        summer = Playlist("Summer", "2026-09-11")
        self.playlist_manager.add_playlist(summer)

        with patch("builtins.input", return_value=bad_filename):
            with pytest.raises(expected_exc):
                self.router.export_playlist_and_their_songs()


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
        with patch.object(self.playlist_manager, "display_all_playlists",
                        side_effect=PlaylistNotFoundException("No playlists")):
            self.router.route(11)  # option 11 = display_all_playlists

        assert "No playlists" in capsys.readouterr().out