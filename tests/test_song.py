"""
Test suite for the Song class functionality.

Tests:
    - Successful constructor initialization with valid attributes and UUID generation.
    - Argument validation (_validate_init_args) for empty strings, None values, non-string types, and whitespaces.
    - Release date validation for future dates.
    - Duration validation for invalid types, non-finite numbers, and non-positive values.
    - Unique ID generation via _generate_id and graceful error handling when UUID generation fails.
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
