"""
Test suite for the Playlist class functionality.

Tests:
    - Successful constructor initialization with valid attributes and UUID generation.
    - Adding valid Song objects to the playlist.
    - Adding invalid object types (raising InvalidTypeArgumentException).
    - Counting songs in the playlist.
    - Removing an individual song (happy path and SongNotFoundException).
    - Removing all songs with playlist_name argument.
    - Sorting songs by name ascendingly (happy path, single song, and empty playlist exceptions).
    - Shuffling songs in a playlist (happy path, single song, empty list, and invalid type).
    - String representation (__str__) for empty and non-empty playlists.
"""
import uuid
import pytest
from unittest.mock import patch
from playlist.playlist import Playlist
from song.song import Song
from exceptions.song_exceptions import SongNotFoundException
from exceptions.argument_exceptions import   InvalidTypeArgumentException

    



class TestPlaylist:
    """Unit tests for the Playlist class."""

    def test_constructor_initialization_success(self):
        """Test that the Playlist constructor initializes successfully with valid attributes and generates a valid UUID."""
        playlist = Playlist("Roadtrip", "1975-10-31")

        assert playlist.playlist_name == "Roadtrip"
        assert playlist.creation_date == "1975-10-31"
        assert playlist.songs == []
        assert playlist.playlist_id is not None
        assert isinstance(playlist.playlist_id, uuid.UUID)

    def test_add_song_success(self):
        """Test that add_song successfully adds a Song object to the playlist."""
        playlist = Playlist("Favorites", "2020-01-01")
        song = Song("Bohemian Rhapsody", "Queen", "Rock", 354, "1975-10-31")

        playlist.add_song(song)

        assert playlist.count_songs() == 1
        assert song in playlist.songs

    def test_add_song_raises_invalid_type_exception(self):
        """Test that add_song raises InvalidTypeArgumentException when attempting to add a non-Song object."""
        playlist = Playlist("Favorites", "2020-01-01")
        with pytest.raises(InvalidTypeArgumentException):
            playlist.add_song("Not a song object")

    def test_count_songs(self):
        """Test that count_songs returns the correct number of songs in the playlist."""
        playlist = Playlist("Favorites", "2020-01-01")
        assert playlist.count_songs() == 0

        song = Song("Bohemian Rhapsody", "Queen", "Rock", 354, "1975-10-31")
        playlist.add_song(song)
        assert playlist.count_songs() == 1

    def test_remove_song_success(self):
        """Test that remove_song successfully removes an existing song from the playlist."""
        playlist = Playlist("Favorites", "2020-01-01")
        song = Song("Bohemian Rhapsody", "Queen", "Rock", 354, "1975-10-31")
        playlist.add_song(song)

        playlist.remove_song("Bohemian Rhapsody")
        assert playlist.count_songs() == 0

    def test_remove_all_songs_success(self):
        """Test that remove_all_songs clears all songs from a non-empty playlist."""
        playlist = Playlist("Favorites", "2020-01-01")
        song = Song("Bohemian Rhapsody", "Queen", "Rock", 354, "1975-10-31")
        playlist.add_song(song)

        playlist.remove_all_songs("Favorites")
        assert playlist.count_songs() == 0

    def test_remove_all_songs_raises_song_not_found_exception(self):
        """Test that remove_all_songs raises SongNotFoundException when the playlist is already empty."""
        playlist = Playlist("Favorites", "2020-01-01")
        with pytest.raises(SongNotFoundException):
            playlist.remove_all_songs("Favorites")

    def test_sort_songs_by_name_ascendingly_success(self):
        """Test that sort_songs_by_name_ascendingly sorts songs alphabetically by name."""
        playlist = Playlist("Favorites", "2020-01-01")
        song1 = Song("Zebra", "Artist Z", "Pop", 200, "2000-01-01")
        song2 = Song("Apple", "Artist A", "Pop", 200, "2000-01-01")
        playlist.add_song(song1)
        playlist.add_song(song2)

        sorted_songs = playlist.sort_songs_by_name_ascendingly("Favorites")
        assert sorted_songs[0].song_name == "Apple"
        assert sorted_songs[1].song_name == "Zebra"

    def test_sort_songs_single_song(self, capsys):
        """Test sorting when there is exactly one song in the playlist."""
        playlist = Playlist("Favorites", "2020-01-01")
        song = Song("Apple", "Artist A", "Pop", 200, "2000-01-01")
        playlist.add_song(song)

        playlist.sort_songs_by_name_ascendingly("Favorites")
        captured = capsys.readouterr()
        assert "There's only one song in Favorites. Nothing to sort" in captured.out

    def test_sort_songs_empty_raises_exception(self):
        """Test that sorting an empty playlist raises SongNotFoundException."""
        playlist = Playlist("Favorites", "2020-01-01")
        with pytest.raises(SongNotFoundException):
            playlist.sort_songs_by_name_ascendingly("Favorites")

    def test_shuffle_songs_success(self):
        """Test that shuffle_songs successfully shuffles a list of songs."""
        playlist = Playlist("Favorites", "2020-01-01")
        song1 = Song("Song One", "Artist", "Pop", 200, "2000-01-01")
        song2 = Song("Song Two", "Artist", "Pop", 200, "2000-01-01")
        songs_list = [song1, song2]

        shuffled = playlist.shuffle_songs(songs_list)
        assert len(shuffled) == 2

    def test_shuffle_songs_single_or_empty(self, capsys):
        """Test shuffle messages when list has 1 or 0 songs."""
        playlist = Playlist("Favorites", "2020-01-01")
        song = Song("Song One", "Artist", "Pop", 200, "2000-01-01")

        playlist.shuffle_songs([song])
        captured1 = capsys.readouterr()
        assert "There's only one song in this playlist, nothing to shuffle" in captured1.out

        playlist.shuffle_songs([])
        captured2 = capsys.readouterr()
        assert "No songs to shuffle in this playlist" in captured2.out

    def test_shuffle_songs_invalid_type_raises_exception(self):
        """Test that shuffle_songs raises InvalidTypeArgumentException for non-list or invalid list items."""
        playlist = Playlist("Favorites", "2020-01-01")
        with pytest.raises(InvalidTypeArgumentException):
            playlist.shuffle_songs("not a list")
        with pytest.raises(InvalidTypeArgumentException):
            playlist.shuffle_songs(["not a song object"])

    def test_string_representation(self):
        """Test __str__ output for both empty and non-empty playlists."""
        playlist_empty = Playlist("Empty", "2020-01-01")
        assert str(playlist_empty) == "Playlist: Empty (0 songs)"

        playlist_full = Playlist("Full", "2020-01-01")
        song = Song("Bohemian Rhapsody", "Queen", "Rock", 354, "1975-10-31")
        playlist_full.add_song(song)
        assert "Playlist: Full (1 songs)" in str(playlist_full)
