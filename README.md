Music Playlist Sorter (PLAYLIST-CLI)

A console-based music playlist sorter and manager written in Python, developed for CET3016 Enterprise Software Engineering, University of Sunderland.

Features

1. User Authentication & Security: Secure user login with a 5-minute lockout mechanism (mocked via a message) after three consecutive failed authentication attempts.
2. Playlist File Management: Load playlists and songs from text/data files and export playlists along with their songs to readable text files.
3. Song Management: Add new songs (with name, singer, genre, duration, and ISO release date), update existing song details, and remove songs.
4. Playlist Management: Load, rename, and delete playlists (along with all contained songs).
5. Advanced Operations: 
   - Find songs duplicated across one or more playlists.
   - Sort playlists by name in ascending order.
   - Sort songs in each playlist by name in ascending order.
   - Shuffle songs within each playlist.
6. Robust Menu Routing & Error Handling: Interactive console menus routed via MenuRouter with comprehensive validation and exception handling for arguments, file operations, playlists, and songs.
7. Comprehensive Testing Suite: Full unit and integration testing suite built with pytest covering all core system components.


## PLAYLIST FORMAT IN .txt FILE FOR IMPORT/EXPORT

`
Playlist_Name: Workout
Creation_Date: 2023-01-01
Song_Name: Eye of the Tiger
Singer: Survivor
Genre: Rock
Duration: 240
Release_Time: 1982-05-01


`

System Design & Architecture

| Class / Module       | Responsibility                                                                          |
|----------------------|-----------------------------------------------------------------------------------------|
| Authentication       | Handles user verification, tracking failed login attempts, and account locking.         |
| User                 | Represents system user credentials and account state.                                   |
| LoginMenu / MainMenu | Handles user console input, output rendering, and menu interfaces.                      |
| MenuRouter           | Manages application control flow, menu selections, and action routing.                  |
| Menu Input Helper    | Validation methods for menu router user inputs
| Playlist Manager     | Manages the collection of playlists, file loading, and playlist-level operations.       |
| Playlist             | Manages individual playlists and their collection of songs.                             |
| Song                 | Encapsulates song details (name, singer, genre, duration, release date).                |
| File                 | Handles file reading, parsing, and exporting of playlist data.                          |
| Exceptions           | Custom exception hierarchy for files, playlists, arguments, songs, and locked accounts. |



Getting Started & Installation

Prerequisites
- Python 3.x installed on your system.

Setup Instructions

1. Navigate to the project source code directory (PLAYLIST-CLI).
2. Create a virtual environment:
   bash
   python -m venv .venv
   
3. Activate the virtual environment:
   - On Windows (PowerShell):
     powershell
     .venv/Scripts/Activate.ps1
     
   - On macOS/Linux:
     bash
     source .venv/bin/activate
     
4. Install dependencies (including pytest):
   bash
   pip install -r requirements.txt
   
5. Run the application:
   bash
   py -m main
   or py main.py
   
   (Alternatively: python main.py or python -m main depending on your Python installation environment).



Running Tests

The project includes an automated test suite using pytest. 

To run the entire test suite automatically:
bash
pytest


> Note: Do not modify pyproject.toml as it contains required test configurations and path settings.

Running Individual Tests
You can also run specific module tests independently:
- User Class Tests: pytest tests/test_user_class.py
- Authentication Tests: pytest tests/test_authentication_class.py
- Login Menu Tests: pytest tests/test_login_menu.py
- Song Tests: pytest tests/test_song.py
- Playlist Tests: pytest tests/test_playlist.py
- Playlist Manager Tests: pytest tests/test_playlist_manager.py
- Menu Router Tests: pytest tests/test_menu_router.py
- File Handler Tests: pytest tests/test_file.py
- Menu Input Helper Tests: pytest tests/test_menu_helper_methods.py