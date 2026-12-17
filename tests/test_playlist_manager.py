"""
Test suite for the Playlist_Manager class.

Tests:
    - Initialization:
        a. test that a new Playlist_Manager starts with an empty playlists dictionary.
        b. test that a non-File argument (None, str, int, list, Playlist) raises InvalidTypeArgumentException.
        c. test that multiple Playlist_Manager instances keep independent playlists dictionaries.
    - _validate_objects:
        a. test that valid Playlist/Song objects of the expected type are accepted.
        b. test that None, wrong types, or mixed types raise InvalidTypeArgumentException.
    - _validate_string_arguments:
        a. test that valid strings (including strings with internal spaces or hyphens) are accepted.
        b. test that None and empty strings raise EmptyArgumentException.
        c. test that leading/trailing spaces and whitespace-only strings raise ArgumentContainsWhiteSpacesException.
        d. test that non-string types (int, list, bool) raise InvalidTypeArgumentException.
    - add_playlist:
        a. test that a valid playlist is stored under its name (single and multiple playlists).
        b. test that None and non-Playlist objects raise InvalidTypeArgumentException.
        c. test that a duplicate playlist name raises DuplicatePlaylistException and does not overwrite the original.
    - get_playlist and _playlist_exists:
        a. test that an existing playlist is returned.
        b. test that a missing playlist raises PlaylistNotFoundException.
        c. test that invalid names (None, empty, leading whitespace, wrong type) raise the validation exceptions.
        d. test that _playlist_exists returns True for existing and False for missing playlists.
    - rename_playlist:
        a. test that renaming updates the dictionary key and keeps the playlist object and its songs.
        b. test renaming a playlist to its own current name.
        c. test that a missing playlist raises PlaylistNotFoundException.
        d. test that invalid old/new names raise the validation exceptions.
        e. test that renaming to an existing playlist name raises DuplicatePlaylistException.
    - delete_playlist:
        a. test that the playlist is removed and the other playlists remain.
        b. test that a missing playlist raises PlaylistNotFoundException.
        c. test that each invalid input raises its exact expected exception.
        d. test that delete an empty playlist succeeds.
    - sort_playlists_ascendingly:
        a. test that multiple playlists are sorted alphabetically (case-insensitive).
        b. test the behaviour when only one playlist exists (nothing to sort, returns None).
        c. test that no playlists raises PlaylistNotFoundException.
    - find_duplicate_songs:
        a. test that a song duplicated across playlists is detected together with the playlists containing it.
        b. test that playlists without duplicate songs return an empty dictionary.
        c. test that no playlists raises PlaylistNotFoundException.
    - display_all_playlists:
        a. test that the returned string contains all playlists and their songs.
        b. test that no playlists raises PlaylistNotFoundException.
    - _parse_playlist_lines:
        a. test that valid raw lines are parsed into Playlist and Song objects.
        b. test that invalid format or content (unknown fields, song without playlist, empty input) raises ValueError.
    - load_playlist_action:
        a. test that the filename is validated, the file existence is checked, the lines are loaded
           and the playlists are parsed (File methods are mocked).
        b. test that an empty file raises EmptyPlaylistException and leaves existing playlists unchanged.
        c. test that a file with invalid content raises ValueError and the playlists stored before the
           call are restored (rollback).
    - sort_songs_action:
        a. test that sort_songs_by_name_ascendingly is called once on every playlist.
        b. test that songs are actually sorted alphabetically and that a playlist with one song prints
           the "nothing to sort" message.
        c. test that no playlists raises PlaylistNotFoundException.
        d. test that SongNotFoundException propagates when one of the playlists has no songs.
"""
import pytest
from unittest.mock import patch

from playlist_manager.playlist_manager import Playlist_Manager
from playlist.playlist import Playlist
from song.song import Song
from file_handler.file import File
from exceptions.playlist_exceptions import (
    PlaylistNotFoundException,
    DuplicatePlaylistException,
   
)
from exceptions.argument_exceptions import (
    EmptyArgumentException,
    InvalidTypeArgumentException,
    ArgumentContainsWhiteSpacesException,
)


class TestPlaylistManager:
    """Unit tests for the Playlist_Manager class."""

    @pytest.fixture
    def sample_manager(self):
        """Fixture that provides a fresh Playlist_Manager populated with 2-3 Playlist objects and sample songs."""
        manager = Playlist_Manager(File())
        
        p1 = Playlist("Workout", "2023-01-01")
        p1.add_song(Song("test1", "Survivor", "Rock", 240, "1982-05-01"))
        p1.add_song(Song("test_dup", "Mozart", "Classic", 310, "2007-07-31"))

        p2 = Playlist("Chill Vibes", "2023-02-01")
        p2.add_song(Song("test2", "Marconi Union", "Ambient", 480, "2011-10-01"))
        p2.add_song(Song("test_dup", "Mozart", "Classic", 310, "2007-07-31"))

        p3 = Playlist("Roadtrip", "2023-03-01")
        p3.add_song(Song("test3", "Tom Cochrane", "Rock", 260, "1991-09-01"))

        manager.add_playlist(p1)
        manager.add_playlist(p2)
        manager.add_playlist(p3)

        return manager

    def test_init_success(self):
        """Test that a new Playlist_Manager initializes with an empty playlists dictionary."""
        manager = Playlist_Manager(File())
        assert manager.playlists == {}
        assert isinstance(manager.playlists, dict)

    # Parametrize runs this test once per invalid_file value below, verifying non-File arguments raise InvalidTypeArgumentException.
    @pytest.mark.parametrize(
    "invalid_file",
    [
        None,
        "playlist.txt",
        123,
        [],
        Playlist("Test", "2026-01-01"),
    ],
)
    def test_init_invalid_file_type(self, invalid_file):
        """Test that Playlist_Manager raises InvalidTypeArgumentException when file is not a File instance."""
        with pytest.raises(InvalidTypeArgumentException):
            Playlist_Manager(invalid_file)

    def test_init_independence(self):
        """Test that multiple Playlist_Manager instances have independent playlists dictionaries."""
        m1 = Playlist_Manager(File())
        m2 = Playlist_Manager(File())
        p = Playlist("Test", "2023-01-01")
        m1.add_playlist(p)

        assert "Test" in m1.playlists
        assert "Test" not in m2.playlists


    # Parametrize runs this test once per (expected_type, args) pair below, verifying valid objects are accepted.
    @pytest.mark.parametrize(
        "expected_type, args",
        [
            (Playlist, (Playlist("A", "2023-01-01"),)),
            (Playlist, (Playlist("A", "2023-01-01"), Playlist("B", "2023-01-01"))),
            (Song, (Song("test", "Ar", "G", 100, "2020-01-01"),)),
        ],
    )
    def test_validate_objects_happy(self, expected_type, args):
        """Test that _validate_objects accepts valid objects of the expected type."""
        manager = Playlist_Manager(File())
        manager._validate_objects(expected_type, *args)

    # Parametrize runs this test once per (expected_type, args) pair below, verifying invalid objects raise InvalidTypeArgumentException.
    @pytest.mark.parametrize(
        "expected_type, args",
        [
            (Playlist, (None,)),
            (Playlist, ("not a playlist",)),
            (Playlist, (Playlist("A", "2023-01-01"), "invalid")),
            (Song, (Playlist("A", "2023-01-01"),)),
        ],
    )


    def test_validate_objects_failure(self, expected_type, args):
        """Test that _validate_objects rejects invalid objects or None with InvalidTypeArgumentException."""
        manager = Playlist_Manager(File())
        with pytest.raises(InvalidTypeArgumentException):
            manager._validate_objects(expected_type, *args)

    # Parametrize runs this test once per valid_string below, verifying valid strings are accepted.
    @pytest.mark.parametrize(
        "valid_string",
        [
            "Playlist",
            "My Playlist",
            "Workout 101",
            "chill-vibes",
        ],
    )
    def test_validate_string_arguments_happy(self, valid_string):
        """Test that _validate_string_arguments accepts valid non-empty strings and strings with internal spaces."""
        manager = Playlist_Manager(File())
        manager._validate_string_arguments(valid_string=valid_string)

    # Parametrize runs this test once per (invalid_arg, expected_exception) pair below, verifying the matching exception is raised.
    @pytest.mark.parametrize(
        "invalid_arg, expected_exception",
        [
            (None, EmptyArgumentException),
            ("", EmptyArgumentException),
            (" Playlist", ArgumentContainsWhiteSpacesException),
            ("Playlist ", ArgumentContainsWhiteSpacesException),
            ("  ", ArgumentContainsWhiteSpacesException),
            ("\t", ArgumentContainsWhiteSpacesException),
            ("\n", ArgumentContainsWhiteSpacesException),
            (123, InvalidTypeArgumentException),
            (['list'], InvalidTypeArgumentException),
            (True, InvalidTypeArgumentException),
        ],
    )
    def test_validate_string_arguments_invalid(self, invalid_arg, expected_exception):
        """Test that _validate_string_arguments raises the appropriate exception for invalid inputs."""
        manager = Playlist_Manager(File())
        with pytest.raises(expected_exception):
            manager._validate_string_arguments(invalid_arg=invalid_arg)

    def test_add_playlist_success(self):
        """Test that add_playlist successfully adds a valid Playlist object and stores it under its name."""
        manager = Playlist_Manager(File())
        playlist = Playlist("Favorites", "2023-01-01")
        manager.add_playlist(playlist)

        assert "Favorites" in manager.playlists
        assert manager.playlists["Favorites"] == playlist

    def test_add_multiple_playlists_success(self):
        """Test adding multiple playlists with different names successfully stores all of them."""
        manager = Playlist_Manager(File())
        p1 = Playlist("A", "2023-01-01")
        p2 = Playlist("B", "2023-01-01")
        manager.add_playlist(p1)
        manager.add_playlist(p2)

        assert len(manager.playlists) == 2
        assert manager.playlists["A"] == p1
        assert manager.playlists["B"] == p2

    # Parametrize runs this test once per invalid_input below, verifying non-Playlist values raise InvalidTypeArgumentException.
    @pytest.mark.parametrize(
        "invalid_input",
        [
            None,
            "NotAPlaylist",
            123,
        ],
    )
    def test_add_playlist_invalid_type(self, invalid_input):
        """Test that add_playlist rejects non-Playlist objects and None."""
        manager = Playlist_Manager(File())
        with pytest.raises(InvalidTypeArgumentException):
            manager.add_playlist(invalid_input)

    def test_add_playlist_duplicate_raises_exception(self):
        """Test that adding a playlist with a duplicate name raises DuplicatePlaylistException and does not overwrite original."""
        manager = Playlist_Manager(File())
        
        p1_original = Playlist("Workout", "2023-01-01")
        p1_original.add_song(Song("test", "Artist", "Genre", 200, "2020-01-01"))

        manager.add_playlist(p1_original)
        
        p_duplicate = Playlist("Workout", "2023-01-01")

        with pytest.raises(DuplicatePlaylistException):
            manager.add_playlist(p_duplicate)

        assert manager.playlists["Workout"] == p1_original

    def test_get_playlist_success(self, sample_manager):
        """Test that get_playlist returns the correct Playlist object when its name exists."""
        playlist = sample_manager.get_playlist("Workout")
        assert playlist is not None
        assert playlist.playlist_name == "Workout"

    def test_get_playlist_not_found(self, sample_manager):
        """Test that get_playlist raises PlaylistNotFoundException when the playlist name does not exist."""
        with pytest.raises(PlaylistNotFoundException):
            sample_manager.get_playlist("NonExistentName")

    
    # Parametrize runs this test once per invalid_name below, verifying get_playlist raises a validation exception.
    @pytest.mark.parametrize(
        "invalid_name",
        [
            None,
            "",
            " Workout",
            123,
        ],
    )
    def test_get_playlist_validation_failures(self, sample_manager, invalid_name):
        """Test that get_playlist correctly validates arguments and raises appropriate validation exceptions."""
        with pytest.raises((EmptyArgumentException, ArgumentContainsWhiteSpacesException, InvalidTypeArgumentException)):
            sample_manager.get_playlist(invalid_name)

    def test_playlist_exists_true_and_false(self, sample_manager):
        """Test that _playlist_exists returns True for existing playlists and False for non-existing ones."""
        assert sample_manager._playlist_exists("Workout") is True
        assert sample_manager._playlist_exists("NonExistent") is False

    def test_rename_playlist_success(self, sample_manager):
        """Test that rename_playlist successfully renames an existing playlist, updates dictionary keys, and retains playlist object and songs."""
        playlist_obj = sample_manager.get_playlist("Workout")
        song_count = len(playlist_obj.songs)

        sample_manager.rename_playlist("Workout", "Extreme Workout")

        assert "Workout" not in sample_manager.playlists
        assert "Extreme Workout" in sample_manager.playlists
        assert sample_manager.playlists["Extreme Workout"] == playlist_obj
        assert playlist_obj.playlist_name == "Extreme Workout"
        assert len(playlist_obj.songs) == song_count

    def test_rename_playlist_same_name(self, sample_manager):
        """Test renaming a playlist to its own current name."""
        sample_manager.rename_playlist("Workout", "Workout")
        assert "Workout" in sample_manager.playlists

    def test_rename_playlist_not_found(self, sample_manager):
        """Test that rename_playlist raises PlaylistNotFoundException if the old name does not exist."""
        with pytest.raises(PlaylistNotFoundException):
            sample_manager.rename_playlist("GhostPlaylist", "NewName")

    # Parametrize runs this test once per (old_name, new_name) pair below, verifying rename_playlist raises a validation exception.
    @pytest.mark.parametrize(
        "old_name, new_name",
        [
            (None, "New"),
            ("Workout", None),
            ("", "New"),
            ("Workout", ""),
            (" Workout ", "New"),
            ("Workout", " New "),
            (123, "New"),
            ("Workout", 456),
        ],
    )
    def test_rename_playlist_validation_failures(self, sample_manager, old_name, new_name):
        """Test that rename_playlist rejects invalid, empty, None, or whitespace-containing names with appropriate exceptions."""
        with pytest.raises((EmptyArgumentException, ArgumentContainsWhiteSpacesException, InvalidTypeArgumentException)):
            sample_manager.rename_playlist(old_name, new_name)

    def test_rename_playlist_duplicate_target(self, sample_manager):
        """Test that renaming a playlist to a name already used by another playlist raises DuplicatePlaylistException."""
        with pytest.raises(DuplicatePlaylistException):
            sample_manager.rename_playlist("Workout", "Chill Vibes")

    def test_delete_playlist_success(self, sample_manager):
        """Test that delete_playlist successfully removes the playlist from the manager."""
        sample_manager.delete_playlist("Workout")
        assert "Workout" not in sample_manager.playlists
        assert sample_manager._playlist_exists("Chill Vibes") is True

    
    def test_delete_empty_playlist_succeeds(self):
        """Test that deleting a playlist with no songs removes it without raising an error."""
        manager = Playlist_Manager(File())
        manager.add_playlist(Playlist("Empty", "2023-01-01"))

        manager.delete_playlist("Empty")

        assert "Empty" not in manager.playlists

    def test_delete_playlist_not_found(self, sample_manager):
        """Test that delete_playlist raises PlaylistNotFoundException when the playlist does not exist."""
        with pytest.raises(PlaylistNotFoundException):
            sample_manager.delete_playlist("Missing")

    # Parametrize runs this test once per (invalid_name, expected_exception) pair below, verifying the matching exception is raised.
    @pytest.mark.parametrize(
    "invalid_name, expected_exception",
    [
        (None, EmptyArgumentException),
        ("", EmptyArgumentException),
        (" Workout ", ArgumentContainsWhiteSpacesException),
        (789, InvalidTypeArgumentException),
    ],
)
    def test_delete_playlist_validation_failures(
        self, sample_manager, invalid_name, expected_exception
    ):
        """Test that delete_playlist rejects each invalid input with its exact expected exception."""
        with pytest.raises(expected_exception):
            sample_manager.delete_playlist(invalid_name)


    def test_sort_playlists_ascendingly_success(self):
        """Test that sort_playlists_ascendingly sorts multiple playlists alphabetically in a case-insensitive manner."""
        manager = Playlist_Manager(File())
        manager.add_playlist(Playlist("z", "2023-01-01"))
        manager.add_playlist(Playlist("A", "2023-01-01"))
        manager.add_playlist(Playlist("m", "2023-01-01"))

        sorted_dict = manager.sort_playlists_ascendingly()
        keys = list(sorted_dict.keys())

        assert keys == ["A", "m", "z"]

    def test_sort_playlists_ascendingly_single_playlist(self,capsys):
        """Test sort_playlists_ascendingly when exactly one playlist exists does not sort the playlist."""
        manager = Playlist_Manager(File())
        manager.add_playlist(Playlist("OnlyOne", "2023-01-01"))
        result = manager.sort_playlists_ascendingly()
        captured = capsys.readouterr()
        assert result is None
        assert "There's only one playlists available. Nothing to sort" in captured.out

    def test_sort_playlists_ascendingly_empty(self):
        """Test that sort_playlists_ascendingly raises PlaylistNotFoundException when no playlists exist."""
        manager = Playlist_Manager(File())
        with pytest.raises(PlaylistNotFoundException):
            manager.sort_playlists_ascendingly()

    def test_find_duplicate_songs_success(self, sample_manager):
        """Test that find_duplicate_songs successfully detects song duplicates across playlists."""
        duplicates = sample_manager.find_duplicate_songs()
        assert "test_dup" in duplicates
        assert set(duplicates["test_dup"]) == {"Workout", "Chill Vibes"}

    def test_find_duplicate_songs_empty_playlist(self):
        """Test that find_duplicate_songs raises PlaylistNotFoundException when no playlists exist."""
        manager = Playlist_Manager(File())
        with pytest.raises(PlaylistNotFoundException):
            manager.find_duplicate_songs()

    def test_find_duplicate_songs_no_duplicates(self):
        """Test find_duplicate_songs when playlists exist but have no duplicate songs."""
        manager = Playlist_Manager(File())
        p1 = Playlist("P1", "2023-01-01")
        p1.add_song(Song("test1", "Artist1", "Genre", 200, "2020-01-01"))
        p2 = Playlist("P2", "2023-01-01")
        p2.add_song(Song("test2", "Artist2", "Genre", 200, "2020-01-01"))
        manager.add_playlist(p1)
        manager.add_playlist(p2)

        duplicates = manager.find_duplicate_songs()
        assert duplicates == {}

    def test_display_all_playlists_success(self, sample_manager):
        """Test that display_all_playlists returns a formatted string containing all playlists and their songs."""
        output = sample_manager.display_all_playlists()
        assert isinstance(output, str)
        assert "Workout" in output
        assert "Chill Vibes" in output
        assert "Roadtrip" in output
        assert "test1" in output

    def test_display_all_playlists_empty(self):
        """Test that display_all_playlists raises PlaylistNotFoundException when no playlists exist."""
        manager = Playlist_Manager(File())
        with pytest.raises(PlaylistNotFoundException):
            manager.display_all_playlists()

    def test_parse_playlist_lines_success(self):
        """Test that _parse_playlist_lines successfully parses raw lines into Playlist and Song objects."""
        manager = Playlist_Manager(File())
        lines = [
            "Playlist: test",
            "Creation_Date: 2023-01-01",
            "Song_Name: test",
            "Singer: Artist",
            "Genre: Genre",
            "Duration: 200",
            "Release_Time: 2020-01-01"
        ]
        manager._parse_playlist_lines(lines)
        assert "test" in manager.playlists
        assert manager.playlists["test"].count_songs() == 1

    # Parametrize runs this test once per invalid_lines input below, verifying parsing raises ValueError.
    @pytest.mark.parametrize(
        "invalid_lines",
        [
            ["invalid line"],
            ["Song_Name: test"],
            ["Playlist: test", "UnknownField: value"],
            [],
        ],
    )
    def test_parse_playlist_lines_failure(self, invalid_lines):
        """Test that _parse_playlist_lines raises ValueError for invalid format or content."""
        manager = Playlist_Manager(File())
        with pytest.raises(ValueError):
            manager._parse_playlist_lines(invalid_lines)

    @patch('file_handler.file.File.load_playlist')
    @patch('file_handler.file.File._file_exists')
    @patch('file_handler.file.File.validate_filename_argument')
    def test_load_playlist_action_success(self, mock_validate, mock_exists, mock_load):
        """Test that load_playlist_action successfully validates file, loads lines, and parses playlists."""
        manager = Playlist_Manager(File())
        mock_load.return_value = [
            "Playlist: test",
            "Creation_Date: 2023-01-01",
            "Song_Name: test",
            "Singer: Artist",
            "Genre: Genre",
            "Duration: 200",
            "Release_Time: 2020-01-01"
        ]
        manager.load_playlist_action("test.txt")
        assert "test" in manager.playlists
        mock_validate.assert_called_once_with("test.txt")
        mock_exists.assert_called_once_with("test.txt")
        mock_load.assert_called_once_with("test.txt")

    @pytest.mark.parametrize(
    "lines",
    [
        # Duration missing before Release_Time
        ["Playlist_Name: P", "Creation_Date: 2023-01-01",
         "Song_Name: s", "Singer: a", "Genre: g", "Release_Time: 2020-01-01"],
        # Duration not a number
        ["Playlist_Name: P", "Creation_Date: 2023-01-01",
         "Song_Name: s", "Singer: a", "Genre: g", "Duration: abc", "Release_Time: 2020-01-01"],
        # Creation_Date before Playlist_Name
        ["Creation_Date: 2023-01-01", "Playlist_Name: P"],
        # Song without Release_Time at the end of the file
        ["Playlist_Name: P", "Creation_Date: 2023-01-01",
         "Song_Name: s", "Singer: a", "Genre: g", "Duration: 200"],
    ],
)
    def test_parse_incomplete_or_invalid_data_raises_value_error(self, lines):
        manager = Playlist_Manager(File())
        with pytest.raises(ValueError):
            manager._parse_playlist_lines(lines)

    def test_song_fields_do_not_leak_into_next_song(self):
        manager = Playlist_Manager(File())
        lines = [
            "Playlist_Name: P", "Creation_Date: 2023-01-01",
            "Song_Name: s1", "Singer: a", "Genre: g", "Duration: 200", "Release_Time: 2020-01-01",
            "Song_Name: s2", "Singer: b", "Genre: h", "Release_Time: 2020-01-01",
        ]
        with pytest.raises(ValueError):
            manager._parse_playlist_lines(lines)

    def test_load_with_empty_genre_rolls_back(self, tmp_path):
        manager = Playlist_Manager(File())
        manager.add_playlist(Playlist("Existing", "2023-01-01"))
        p = tmp_path / "bad.txt"
        p.write_text(
            "Playlist_Name: New\nCreation_Date: 2023-01-01\n"
            "Song_Name: s\nSinger: a\nGenre:\nDuration: 200\nRelease_Time: 2020-01-01\n"
        )
        with pytest.raises(Exception):
            manager.load_playlist_action(str(p))
        assert list(manager.playlists) == ["Existing"]



    def test_sort_songs_action_calls_playlist_sort(self, sample_manager):
            """Test that sort_songs_action calls sort_songs_by_name_ascendingly on each playlist in sample_manager."""
            p1 = sample_manager.playlists["Workout"]
            p2 = sample_manager.playlists["Chill Vibes"]
            p3 = sample_manager.playlists["Roadtrip"]

            with (
                patch.object(p1, "sort_songs_by_name_ascendingly", wraps=p1.sort_songs_by_name_ascendingly) as spy_p1,
                patch.object(p2, "sort_songs_by_name_ascendingly", wraps=p2.sort_songs_by_name_ascendingly) as spy_p2,
                patch.object(p3, "sort_songs_by_name_ascendingly", wraps=p3.sort_songs_by_name_ascendingly) as spy_p3,
            ):
                sample_manager.sort_songs_action()

                spy_p1.assert_called_once()
                spy_p2.assert_called_once()
                spy_p3.assert_called_once()



    def test_sort_songs_action_calls_and_sorts_multiple_playlists(self, sample_manager, capsys):
        """Test that sort_songs_action calls sort_songs_by_name_ascendingly on each playlist and sorts songs properly."""
        #add a song starting with 'a' to verify that the song order actually changes
        sample_manager.playlists["Workout"].add_song(Song("alpha", "Artist", "Rock", 200, "2020-01-01"))

        p1 = sample_manager.playlists["Workout"]
        p2 = sample_manager.playlists["Chill Vibes"]
        p3 = sample_manager.playlists["Roadtrip"]

        with (
            patch.object(p1, "sort_songs_by_name_ascendingly", wraps=p1.sort_songs_by_name_ascendingly) as spy_p1,
            patch.object(p2, "sort_songs_by_name_ascendingly", wraps=p2.sort_songs_by_name_ascendingly) as spy_p2,
            patch.object(p3, "sort_songs_by_name_ascendingly", wraps=p3.sort_songs_by_name_ascendingly) as spy_p3,
        ):
            sample_manager.sort_songs_action()
            captured = capsys.readouterr()

            #verify that the manager called the sort method on every playlist
            spy_p1.assert_called_once()
            spy_p2.assert_called_once()
            spy_p3.assert_called_once()

            #verify that the songs inside the playlists were actually sorted alphabetically
            assert [s.song_name for s in p1.songs] == ["alpha", "test1", "test_dup"]
            assert [s.song_name for s in p2.songs] == ["test2", "test_dup"]

            #verify that p3 ("Roadtrip"), which has only 1 song, printed the expected Playlist message
            assert "There's only one song in the playlist. Nothing to sort" in captured.out


    def test_sort_songs_action_no_playlists_raises(self):
        """Test that sort_songs_action does not call sort when no playlist exists."""
        manager = Playlist_Manager(File())
        with pytest.raises(PlaylistNotFoundException) as exc_info:
                manager.sort_songs_action()
        
             
        assert "Currently there are not any playlists to lookup."  in str(exc_info.value)



    def test_sort_songs_action_raises_when_a_playlist_has_no_songs(self):
        """Test that SongNotFoundException propagates if >1 playlists exist and one of them is empty."""
        from exceptions.song_exceptions import SongNotFoundException  

        manager = Playlist_Manager(File())
        p1 = Playlist("EmptyPlaylist", "2023-01-01")
        p2 = Playlist("PopulatedPlaylist", "2023-01-01")
        p2.add_song(Song("song1", "Artist", "Rock", 200, "2020-01-01"))
        p2.add_song(Song("song2", "Artist", "Rock", 200, "2020-01-01"))

        manager.add_playlist(p1)
        manager.add_playlist(p2)

        with pytest.raises(SongNotFoundException):
            manager.sort_songs_action()



    def test_shuffle_songs_action_multiple_playlists(self, sample_manager):
        """Test that suffle_songs_action calls shuffle_songs(k.songs) on every playlist when multiple playlists exist."""
        p1 = sample_manager.playlists["Workout"]
        p2 = sample_manager.playlists["Chill Vibes"]
        p3 = sample_manager.playlists["Roadtrip"]

        with (
            patch.object(p1, "shuffle_songs", wraps=p1.shuffle_songs) as spy_p1,
            patch.object(p2, "shuffle_songs", wraps=p2.shuffle_songs) as spy_p2,
            patch.object(p3, "shuffle_songs", wraps=p3.shuffle_songs) as spy_p3,
        ):
            result = sample_manager.suffle_songs_action()

            assert result is None
            spy_p1.assert_called_once_with(p1.songs)
            spy_p2.assert_called_once_with(p2.songs)
            spy_p3.assert_called_once_with(p3.songs)

    def test_shuffle_songs_action_single_playlist(self):
        """Test that suffle_songs_action calls shuffle_songs when only 1 playlist exists."""
        manager = Playlist_Manager(File())
        p1 = Playlist("Workout", "2023-01-01")
        p1.add_song(Song("Song1", "Artist", "Rock", 200, "2020-01-01"))
        p1.add_song(Song("Song2", "Artist", "Rock", 200, "2020-01-01"))
        manager.add_playlist(p1)

        with patch.object(p1, "shuffle_songs", wraps=p1.shuffle_songs) as spy_p1:
            result = manager.suffle_songs_action()

            assert result is None
            spy_p1.assert_called_once_with(p1.songs)
            assert len(p1.songs) == 2

    def test_suffle_songs_action_empty_playlist_raises(self):
        """Test that suffle_songs_action raises PlaylistNotFoundException when no playlists exist."""
        manager = Playlist_Manager(File())

        with pytest.raises(PlaylistNotFoundException) as exc_info:
            manager.suffle_songs_action()

        assert "Currently there are not any playlists to lookup." in str(exc_info.value)

    def test_suffle_songs_action_propagates_empty_playlist_exception(self):
        """Test that exception from shuffle_songs propagates when a playlist has 0 songs."""
        from exceptions.song_exceptions import SongNotFoundException
        from exceptions.playlist_exceptions import EmptyPlaylistException

        manager = Playlist_Manager(File())
        empty_playlist = Playlist("Empty", "2023-01-01")
        manager.add_playlist(empty_playlist)

        with pytest.raises((SongNotFoundException, EmptyPlaylistException)):
            manager.suffle_songs_action()


