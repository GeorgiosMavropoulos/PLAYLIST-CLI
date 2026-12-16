"""
Test suite for the Song class functionality.

Tests:
    - Successful constructor initialization with valid attributes and UUID generation.
    - Argument validation for empty strings, None values, non-string types, and whitespaces.
    - Release date validation for future dates.
    - Duration validation for invalid types, non-finite numbers, and non-positive values.
    - Unique ID generation via _generate_id and graceful error handling when UUID generation fails.
    - Successful metadata updates via update_song method.
    - Validation checks for update_song method (empty arguments, invalid types, whitespaces, future dates, invalid duration).
"""
import uuid

import pytest
from unittest.mock import patch
from song.song import Song
from exceptions.argument_exceptions import (
    EmptyArgumentException,
    InvalidTypeArgumentException,
    ArgumentContainsWhiteSpacesException,
)


class TestSong:
    """Unit tests for the Song class."""

    def test_constructor_initialization_success(self):
        """Test that the Song constructor initializes successfully with valid attributes and generates a valid UUID."""
        song = Song("Bohemian Rhapsody", "Queen", "Rock", 354, "1975-10-31")

        assert song.song_name == "Bohemian Rhapsody"
        assert song.singer_name == "Queen"
        assert song.genre == "Rock"
        assert song.duration == 354
        assert song.release_time == "1975-10-31"
        assert song.song_id is not None
        assert isinstance(song.song_id, uuid.UUID)

    # Parametrize runs this test once per argument set below, each with a None or empty string, to verify EmptyArgumentException.
    @pytest.mark.parametrize(
        "song_name, singer_name, genre, duration, release_time",
        [
            (None, "Queen", "Rock", 354, "1975-10-31"),
            ("", "Queen", "Rock", 354, "1975-10-31"),
            ("Bohemian Rhapsody", None, "Rock", 354, "1975-10-31"),
            ("Bohemian Rhapsody", "", "Rock", 354, "1975-10-31"),
            ("Bohemian Rhapsody", "Queen", None, 354, "1975-10-31"),
            ("Bohemian Rhapsody", "Queen", "", 354, "1975-10-31"),
            ("Bohemian Rhapsody", "Queen", "Rock", 354, None),
            ("Bohemian Rhapsody", "Queen", "Rock", 354, ""),
        ],
    )
    def test_constructor_raises_empty_exception(self, song_name, singer_name, genre, duration, release_time):
        """Test that initialization raises EmptyArgumentException when any string argument is None or empty."""
        with pytest.raises(EmptyArgumentException):
            Song(song_name, singer_name, genre, duration, release_time)

    # Parametrize runs this test once per argument set below, each with a non-string value, to verify InvalidTypeArgumentException.
    @pytest.mark.parametrize(
        "song_name, singer_name, genre, duration, release_time",
        [
            (123, "Queen", "Rock", 354, "1975-10-31"),
            ("Bohemian Rhapsody", 456, "Rock", 354, "1975-10-31"),
            ("Bohemian Rhapsody", "Queen", ["Rock"], 354, "1975-10-31"),
            ("Bohemian Rhapsody", "Queen", "Rock", 354, 1975),
        ],
    )
    def test_constructor_raises_invalid_type_exception(self, song_name, singer_name, genre, duration, release_time):
        """Test that initialization raises InvalidTypeArgumentException when string arguments are not strings."""
        with pytest.raises(InvalidTypeArgumentException):
            Song(song_name, singer_name, genre, duration, release_time)

    # Parametrize runs this test once per argument set below, each with leading/trailing whitespace, to verify ArgumentContainsWhiteSpacesException.
    @pytest.mark.parametrize(
        "song_name, singer_name, genre, duration, release_time",
        [
            (" Bohemian Rhapsody", "Queen", "Rock", 354, "1975-10-31"),
            ("Bohemian Rhapsody ", "Queen", "Rock", 354, "1975-10-31"),
            ("Bohemian Rhapsody", "\tQueen", "Rock", 354, "1975-10-31"),
            ("Bohemian Rhapsody", "Queen", "Rock ", 354, "1975-10-31"),
            ("Bohemian Rhapsody", "Queen", "Rock", 354, " 1975-10-31"),
        ],
    )
    def test_constructor_raises_whitespace_exception(self, song_name, singer_name, genre, duration, release_time):
        """Test that initialization raises ArgumentContainsWhiteSpacesException when string arguments contain leading or trailing whitespaces."""
        with pytest.raises(ArgumentContainsWhiteSpacesException):
            Song(song_name, singer_name, genre, duration, release_time)

    def test_constructor_future_release_date_raises_value_error(self):
        """Test that initialization raises ValueError when release_time is a future date."""
        with pytest.raises(ValueError, match="Release date cannot be a future date"):
            Song("Future Song", "Artist", "Pop", 200, "2099-01-01")

    # Parametrize runs this test once per duration below, verifying non-integer or boolean durations raise InvalidTypeArgumentException.
    @pytest.mark.parametrize(
        "duration",
        [
            True,
            False,
            180.5,
            "354",
            None,
            float('inf'),
            float('-inf'),
        ],
    )
    def test_constructor_duration_raises_invalid_type_exception(self, duration):
        """Test that initialization raises InvalidTypeArgumentException when duration is not an integer or is a boolean."""
        with pytest.raises(InvalidTypeArgumentException):
            Song("Bohemian Rhapsody", "Queen", "Rock", duration, "1975-10-31")

    # Parametrize runs this test once per non-positive duration below, verifying ValueError is raised.
    @pytest.mark.parametrize(
        "duration",
        [
            0,
            -1,
            -354,
        ],
    )
    def test_constructor_duration_raises_value_exception(self, duration):
        """Test that initialization raises ValueError when duration is non-positive."""
        with pytest.raises(ValueError):
            Song("Bohemian Rhapsody", "Queen", "Rock", duration, "1975-10-31")

    def test_generate_id_success(self):
        """Test that _generate_id successfully generates and returns a valid UUID."""
        song = Song("Bohemian Rhapsody", "Queen", "Rock", 354, "1975-10-31")
        generated_id = song._generate_id()

        assert generated_id is not None
        assert isinstance(generated_id, uuid.UUID)

    @patch("uuid.uuid1", side_effect=Exception("UUID generation failed"))
    def test_generate_id_handles_exception(self, mock_uuid, capsys):
        """Test that _generate_id prints the error message and re-raises the exception."""
        with pytest.raises(Exception, match="UUID generation failed"):
            Song("Bohemian Rhapsody", "Queen", "Rock", 354, "1975-10-31")

        captured = capsys.readouterr()

        assert mock_uuid.called
        assert "An error occured. Cannot generate user id:UUID generation failed" in captured.out

    def test_update_song_success(self):
        """Test that update_song successfully updates song's attributes when valid arguments are provided."""
        #initialize a song instance with initial values
        song = Song("Old Song", "Old Artist", "Pop", 200, "2000-01-01")

        #update song details with new valid values
        song.update_song("New Song", "New Artist", "Pop", 250, "2020-05-15")

        #verify that all attributes updated by update_song have been successfully updated
        assert song.song_name == "New Song"
        assert song.singer_name == "New Artist"
        assert song.duration == 250
        assert song.release_time == "2020-05-15"

    # Parametrize runs this test once per argument set below, each with an empty string, to verify EmptyArgumentException.
    @pytest.mark.parametrize(
        "new_song_name, new_singer_name, new_genre, new_duration, new_release_date",
        [
            ("", "New Artist", "Pop", 250, "2020-05-15"),
            
            ("New Song", "", "Pop", 250, "2020-05-15"),
            
            ("New Song", "New Artist", "", 250, "2020-05-15"),
            
            ("New Song", "New Artist", "Pop", 250, ""),
            
        ],
    )
    def test_update_song_raises_empty_exception(self, new_song_name, new_singer_name, new_genre, new_duration, new_release_date):
        """Test that update_song raises EmptyArgumentException when any string argument is None or empty."""
        song = Song("Original Song", "Original Artist", "Pop", 200, "2000-01-01")
        with pytest.raises(EmptyArgumentException):
            song.update_song(new_song_name, new_singer_name, new_genre, new_duration, new_release_date)

    # Parametrize runs this test once per argument set below, each with a non-string value, to verify InvalidTypeArgumentException.
    @pytest.mark.parametrize(
        "new_song_name, new_singer_name, new_genre, new_duration, new_release_date",
        [
            (123, "New Artist", "Pop", 250, "2020-05-15"),
            ("New Song", 456, "Pop", 250, "2020-05-15"),
            ("New Song", "New Artist", ["Pop"], 250, "2020-05-15"),
            ("New Song", "New Artist", "Pop", 250, 2020),
        ],
    )

    
    def test_update_song_raises_invalid_type_exception(self, new_song_name, new_singer_name, new_genre, new_duration, new_release_date):
        """Test that update_song raises InvalidTypeArgumentException when string arguments are not of type str."""
        song = Song("Original Song", "Original Artist", "Pop", 200, "2000-01-01")
        with pytest.raises(InvalidTypeArgumentException):
            song.update_song(new_song_name, new_singer_name, new_genre, new_duration, new_release_date)

    # Parametrize runs this test once per argument set below, each with leading/trailing whitespace, to verify ArgumentContainsWhiteSpacesException.
    @pytest.mark.parametrize(
        "new_song_name, new_singer_name, new_genre, new_duration, new_release_date",
        [
            (" New Song", "New Artist", "Pop", 250, "2020-05-15"),
            ("New Song ", "New Artist", "Pop", 250, "2020-05-15"),
            ("New Song", "\tNew Artist", "Pop", 250, "2020-05-15"),
            ("New Song", "New Artist", "Pop ", 250, "2020-05-15"),
            ("New Song", "New Artist", "Pop", 250, " 2020-05-15"),
        ],
    )
    def test_update_song_raises_whitespace_exception(self, new_song_name, new_singer_name, new_genre, new_duration, new_release_date):
        """Test that update_song raises ArgumentContainsWhiteSpacesException when string arguments contain leading or trailing whitespaces."""
        song = Song("Original Song", "Original Artist", "Pop", 200, "2000-01-01")
        with pytest.raises(ArgumentContainsWhiteSpacesException):
            song.update_song(new_song_name, new_singer_name, new_genre, new_duration, new_release_date)

    
    def test_update_song_future_release_date_raises_value_error(self):
        """Test that update_song raises ValueError when the new release date is in the future."""
        song = Song("Original Song", "Original Artist", "Pop", 200, "2000-01-01")
        with pytest.raises(ValueError, match="Release date cannot be a future date"):
            song.update_song("New Song", "New Artist", "Pop", 250, "2099-01-01")

    # Parametrize runs this test once per new_duration below, verifying non-integer or boolean durations raise InvalidTypeArgumentException.
    @pytest.mark.parametrize(
        "new_duration",
        [
            True,
            False,
            180.5,
            "250",
            "",
            float('inf'),
            float('-inf'),
        ],
    )
    def test_update_song_duration_raises_invalid_type_exception(self, new_duration):
        """Test that update_song raises InvalidTypeArgumentException when the new duration is not an integer or is a boolean."""
        song = Song("Original Song", "Original Artist", "Pop", 200, "2000-01-01")
        with pytest.raises(InvalidTypeArgumentException):
            song.update_song("New Song", "New Artist", "Pop", new_duration, "2020-05-15")

    # Parametrize runs this test once per non-positive new_duration below, verifying ValueError is raised.
    @pytest.mark.parametrize(
        "new_duration",
        [
            0,
            -1,
            -250,
        ],
    )
    def test_update_song_duration_raises_value_exception(self, new_duration):
        """Test that update_song raises ValueError when the new duration is non-positive."""
        song = Song("Original Song", "Original Artist", "Pop", 200, "2000-01-01")
        with pytest.raises(ValueError):
            song.update_song("New Song", "New Artist", "Pop", new_duration, "2020-05-15")

    def test_validate_release_date_valid(self):
        song = Song("Song", "Artist", "Pop", 200, "2000-01-01")
        song._validate_release_date("2020-05-15")

    # Parametrize runs this test once per invalid_date below, verifying malformed dates raise ValueError.
    @pytest.mark.parametrize(
        "invalid_date",
        [
            "1975-13-01",
            "2023-02-30",
            "invalid-date",
            "1975/10/31",
        ],
    )
    def test_validate_release_date_invalid_format(self, invalid_date):
        song = Song("Song", "Artist", "Pop", 200, "2000-01-01")
        with pytest.raises(ValueError, match="Release date must be in valid YYYY-MM-DD format"):
            song._validate_release_date(invalid_date)

    def test_validate_release_date_future(self):
        song = Song("Song", "Artist", "Pop", 200, "2000-01-01")
        with pytest.raises(ValueError, match="Release date cannot be a future date"):
            song._validate_release_date("2099-01-01")

    # Parametrize runs this test once per release_time below (None or empty), verifying EmptyArgumentException is raised.
    @pytest.mark.parametrize(
        "release_time",
        [
            None,
            "",
        ],
    )
    def test_validate_release_date_empty(self, release_time):
        song = Song("Song", "Artist", "Pop", 200, "2000-01-01")
        with pytest.raises(EmptyArgumentException):
            song._validate_release_date(release_time)

    # Parametrize runs this test once per non-string release_time below, verifying InvalidTypeArgumentException is raised.
    @pytest.mark.parametrize(
        "release_time",
        [
            1975,
            20200101,
            ["1975-10-31"],
        ],
    )
    def test_validate_release_date_invalid_type(self, release_time):
        song = Song("Song", "Artist", "Pop", 200, "2000-01-01")
        with pytest.raises(InvalidTypeArgumentException):
            song._validate_release_date(release_time)

    # Parametrize runs this test once per whitespace-padded release_time below, verifying ArgumentContainsWhiteSpacesException is raised.
    @pytest.mark.parametrize(
        "release_time",
        [
            " 1975-10-31",
            "1975-10-31 ",
            "	1975-10-31",
        ],
    )
    def test_validate_release_date_whitespace(self, release_time):
        song = Song("Song", "Artist", "Pop", 200, "2000-01-01")
        with pytest.raises(ArgumentContainsWhiteSpacesException):
            song._validate_release_date(release_time)
