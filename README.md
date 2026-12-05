# Music Playlist Sorter
A console-based music playlist sorter written in Python, developed for CET3016 Enterprise Software Engineering, University of Sunderland.

Features
1. User login, with a five-minute lock message after three failed attempts
2. Load playlists from a file
3. Add, change and remove songs (name, singer, genre)
4. Rename and remove playlists
5. Find songs duplicated across one or more playlists
6. Sort playlists by name (ascending)
7. Sort songs in each playlist by name (ascending)
8. Shuffle songs in each playlist
9. Export playlists and their songs to a readable text file

Design
Class	               Responsibility
Authentication	     Login, failed attempts and locking
Menu classes	       User input, output and routing
Playlist Manager	   The collection of playlists
Playlist	           The songs in one playlist
Song	               Song details
File	               Loading and exporting playlists

