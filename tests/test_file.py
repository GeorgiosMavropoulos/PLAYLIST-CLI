"""
Test suite for the File class.

Contains:
    Filename validation (validate_filename_argument) for empty, non-string types, whitespaces, and invalid  extensions.
    File existence checking (_file_exists) and FileDoesNotExistException handling.
    Loading a playlist (load_playlist) successfully and handling IOError.
    Exporting a playlist (export_playlist) successfully and handling IOError and data validation errors.
    Deleting a file (delete_file) successfully and handling IOError.
"""
import os
import pytest
from unittest.mock import patch
from pathlib import Path
from file_handler.file import File
from exceptions.file_exceptions import FileDoesNotExistException, InvalidFileTypeException
from exceptions.argument_exceptions import (
    EmptyArgumentException,
    InvalidTypeArgumentException,
    ArgumentContainsWhiteSpacesException,
)
from song.song import Song
from playlist.playlist import Playlist

class TestFileClass:
    """Unit tests for the File class."""

    def setup_method(self):
        """Create a fresh File instance before each test."""
        self.file_handler = File()

    #test validate_filename_argument

    # Parametrize runs this test once per empty filename below (None or empty), verifying EmptyArgumentException is raised.
    @pytest.mark.parametrize(
        "filename",
        [
            None,
            "",
        ],
    )
    def test_validate_filename_argument_raises_empty_exception(self, filename):
        """Test that validate_filename_argument raises EmptyArgumentException when filename is None or empty."""
        with pytest.raises(EmptyArgumentException):
            self.file_handler.validate_filename_argument(filename)

    # Parametrize runs this test once per non-string filename below, verifying InvalidTypeArgumentException is raised.
    @pytest.mark.parametrize(
        "filename",
        [
            12345,
            ["playlist.txt"],
            {"name": "playlist.txt"},
        ],
    )
    def test_validate_filename_argument_raises_invalid_type_exception(self, filename):
        """Test that validate_filename_argument raises InvalidTypeArgumentException when filename is not a string."""
        with pytest.raises(InvalidTypeArgumentException):
            self.file_handler.validate_filename_argument(filename)

    # Parametrize runs this test once per whitespace-containing filename below, verifying ArgumentContainsWhiteSpacesException is raised.
    @pytest.mark.parametrize(
        "filename",
        [
            "   ",
            "playlist .txt",
            "playlist\t.txt",
            "playlist\n.txt",
        ],
    )
    def test_validate_filename_argument_raises_whitespace_exception(self, filename):
        """Test that validate_filename_argument raises ArgumentContainsWhiteSpacesException when filename contains spaces."""
        with pytest.raises(ArgumentContainsWhiteSpacesException):
            self.file_handler.validate_filename_argument(filename)

    # Parametrize runs this test once per unsupported filename suffix below, verifying InvalidFileTypeException is raised.
    @pytest.mark.parametrize(
        "filename",
        [
            "playlist.exe",
            "playlist.pdf",
            "playlist",
        ],
    )
    def test_validate_filename_argument_raises_invalid_file_type_exception(self, filename):
        """Test that validate_filename_argument raises InvalidFileTypeException when filename has an unsupported suffix."""
        with pytest.raises(InvalidFileTypeException):
            self.file_handler.validate_filename_argument(filename)

    # Parametrize runs this test once per valid filename below, verifying validation succeeds for supported suffixes.
    @pytest.mark.parametrize(
        "filename",
        [
            "playlist.txt",
            "playlist.csv",
            "playlist.md",
            "playlist.json",
        ],
    )
    def test_validate_filename_argument_success(self, filename):
        """Test that validate_filename_argument succeeds for valid filenames and supported suffixes."""
        self.file_handler.validate_filename_argument(filename)


    #test _file_exists() method

    def test_file_exists_success(self, tmp_path):
        """Test that _file_exists returns True when the file exists on disk."""
        d = tmp_path / "sub"
        d.mkdir()
        p = d / "playlist.txt"
        p.write_text("Song 1\nSong 2")

        assert self.file_handler._file_exists(str(p)) is True

    def test_file_exists_raises_not_found(self, tmp_path):
        """Test that _file_exists raises FileDoesNotExistException when the file does not exist."""
        p = tmp_path / "nonexistent.txt"

        with pytest.raises(FileDoesNotExistException):
            self.file_handler._file_exists(str(p))

    def test_file_exists_propagates_validation_error(self):
        """Test that _file_exists propagates validation exceptions when given an invalid filename."""
        with pytest.raises(EmptyArgumentException):
            self.file_handler._file_exists("")


    #test load_playlist() method

    def test_load_playlist_success(self, tmp_path):
        """Test that load_playlist correctly reads non-empty lines from an existing file and returns them as a list."""
        p = tmp_path / "playlist.txt"
        p.write_text("Song 1\n\n  Song 2  \nSong 3\n")

        result = self.file_handler.load_playlist(str(p))
        assert result == ["Song 1", "Song 2", "Song 3"]

    def test_load_playlist_raises_file_does_not_exist(self, tmp_path):
        """Test that load_playlist raises FileDoesNotExistException when trying to load a non-existent file."""
        p = tmp_path / "missing.txt"

        with pytest.raises(FileDoesNotExistException):
            self.file_handler.load_playlist(str(p))

    def test_load_playlist_raises_io_error(self, tmp_path):
        """Test that load_playlist raises IOError when an OSError occurs during reading."""
        p = tmp_path / "playlist.txt"
        p.write_text("Song 1")

        with pytest.raises(IOError), patch("builtins.open", side_effect=OSError("Disk error")):
            self.file_handler.load_playlist(str(p))


    #test export_playlist()

    def test_export_playlist_success(self, tmp_path):
        """Test that export_playlist successfully appends data to a file."""
        p = tmp_path / "playlist.txt"
        song = Song("Song1", "Artist1", "Rock", 333, '2020-10-10')
        playlist = Playlist("MyPlaylist", '2020-10-10')
        playlist.add_song(song)

        data = {"MyPlaylist": playlist}
        self.file_handler.export_playlist(str(p), data)
        

        content = p.read_text(encoding="utf-8")
        assert content == '\nPlaylist_Name: MyPlaylist\nCreation_Date: 2020-10-10\nSong_Name: Song1\nSinger: Artist1\nGenre: Rock\nDuration: 333\nRelease_Time: 2020-10-10\n'

    def test_export_playlist_raises_validation_error(self):
        """Test that export_playlist validates the filename and raises exception on invalid input."""
        with pytest.raises(EmptyArgumentException):
            self.file_handler.export_playlist("", {"Summer": "Song A"})

    # Parametrize runs this test once per (bad_data, expected_exc) pair below, verifying the matching exception is raised.
    @pytest.mark.parametrize(
    ("bad_data", "expected_exc"),
    [
        (None, EmptyArgumentException),
        ({}, EmptyArgumentException),
        ("Song A\n", InvalidTypeArgumentException),
    ],
)
    def test_export_playlist_raises_data_validation_error(
    self, tmp_path, bad_data, expected_exc
):
        """Test that export_playlist raises the expected exception when data is empty or not a dict."""
        p = tmp_path / "playlist.txt"

        with pytest.raises(expected_exc):
            self.file_handler.export_playlist(str(p), bad_data)

    def test_export_playlist_raises_io_error(self, tmp_path):
        """Test that export_playlist raises IOError when writing fails."""
        p = tmp_path / "playlist.txt"
        data = {"file": "test"}
        
        with pytest.raises(IOError), patch("builtins.open", side_effect=OSError("Write error")):
            self.file_handler.export_playlist(str(p), data)


    #test delete_file

    def test_delete_file_success(self, tmp_path):
        """Test that delete_file successfully deletes an existing file."""
        p = tmp_path / "playlist.txt"
        p.write_text("Song 1")

        assert p.exists() is True
        self.file_handler.delete_file(str(p))
        assert p.exists() is False

    def test_delete_file_raises_file_does_not_exist(self, tmp_path):
        """Test that delete_file raises FileDoesNotExistException if the file does not exist."""
        p = tmp_path / "nonexistent.txt"

        with pytest.raises(FileDoesNotExistException):
            self.file_handler.delete_file(str(p))

    def test_delete_file_raises_io_error(self, tmp_path):
        """Test that delete_file raises IOError when os.remove fails."""
        p = tmp_path / "playlist.txt"
        p.write_text("Song 1")

        with pytest.raises(IOError), patch("os.remove", side_effect=OSError("Permission denied")):
            self.file_handler.delete_file(str(p))
