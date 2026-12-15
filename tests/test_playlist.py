"""
Test suite for the Playlist class.

Tests:
    - Constructor:
        a. test that a Playlist is initialized with the given name and creation date, an empty songs list
           and a generated UUID as playlist_id.
    - add_song:
        a. test that a valid Song object is added to the playlist.
        b. test that a non-Song object raises InvalidTypeArgumentException.
    - count_songs:
        a. test that the number of songs is returned correctly for an empty and a non-empty playlist.
    - remove_song:
        a. test that an existing song is removed by its name.
    - remove_all_songs:
        a. test that all songs are removed from a non-empty playlist.
        b. test that an empty playlist raises SongNotFoundException.
        c. test that removing all songs in empty playlist does nothing.
    - sort_songs_by_name_ascendingly:
        a. test that songs are sorted alphabetically by name.
        b. test that a playlist with a single song prints the "nothing to sort" message.
        c. test that an empty playlist raises SongNotFoundException.
    - shuffle_songs:
        a. test that a list of songs is shuffled and keeps all its songs.
        b. test that a list with a single song prints the "nothing to shuffle" message.
        c. test that an empty list raises SongNotFoundException.
        d. test that a non-list argument or a list containing non-Song objects raises InvalidTypeArgumentException.
    - __str__:
        a. test the string representation of an empty and a non-empty playlist.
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

    def test_remove_all_songs_on_empty_playlist_does_nothing(self):
        """Test that remove_all_songs on an empty playlist completes without raising."""
        playlist = Playlist("Favorites", "2020-01-01")
        playlist.remove_all_songs("Favorites")
        assert playlist.count_songs() == 0



    def test_sort_songs_by_name_ascendingly_success(self):
        """Test that sort_songs_by_name_ascendingly sorts songs alphabetically by name."""
        playlist = Playlist("Favorites", "2020-01-01")
        song1 = Song("Zebra", "Artist Z", "Pop", 200, "2000-01-01")
        song2 = Song("Apple", "Artist A", "Pop", 200, "2000-01-01")
        playlist.add_song(song1)
        playlist.add_song(song2)

        sorted_songs = playlist.sort_songs_by_name_ascendingly()
        assert sorted_songs[0].song_name == "Apple"
        assert sorted_songs[1].song_name == "Zebra"

    def test_sort_songs_single_song(self, capsys):
        """Test sorting when there is exactly one song in the playlist."""
        playlist = Playlist("Favorites", "2020-01-01")
        song = Song("Apple", "Artist A", "Pop", 200, "2000-01-01")
        playlist.add_song(song)

        playlist.sort_songs_by_name_ascendingly()
        captured = capsys.readouterr()
        assert "There's only one song in the playlist. Nothing to sort" in captured.out

    def test_sort_songs_empty_raises_exception(self):
        """Test that sorting an empty playlist raises SongNotFoundException."""
        playlist = Playlist("Favorites", "2020-01-01")
        with pytest.raises(SongNotFoundException):
            playlist.sort_songs_by_name_ascendingly()

    def test_shuffle_songs_success(self):
        """Test that shuffle_songs successfully shuffles a list of songs."""
        playlist = Playlist("Favorites", "2020-01-01")
        song1 = Song("Song One", "Artist", "Pop", 200, "2000-01-01")
        song2 = Song("Song Two", "Artist", "Pop", 200, "2000-01-01")
        songs_list = [song1, song2]

        shuffled = playlist.shuffle_songs(songs_list)
        assert len(shuffled) == 2

    def test_shuffle_songs_single_song(self, capsys):
        """Test that shuffle_songs prints a message when list has only 1 song."""
        playlist = Playlist("Favorites", "2020-01-01")
        song = Song("Song One", "Artist", "Pop", 200, "2000-01-01")

        playlist.shuffle_songs([song])
        captured = capsys.readouterr()
        assert "There's only one song in this playlist, nothing to shuffle" in captured.out

    def test_shuffle_songs_empty_raises_song_not_found(self):
        """Test that shuffle_songs raises SongNotFoundException when list is empty."""
        playlist = Playlist("Favorites", "2020-01-01")

        with pytest.raises(SongNotFoundException, match="No songs to shuffle in this playlist"):
            playlist.shuffle_songs([])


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
