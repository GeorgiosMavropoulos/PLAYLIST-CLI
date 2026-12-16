"""
    Unit test suite for the `LoginMenu` CLI class.

    This module verifies the interactive login menu presentation, credential
    prompting, retry loop handling, account lock messaging, and custom exception
    catching for `LoginMenu`.

    Classes:
        TestLoginMenu: Pytest suite covering `LoginMenu` display and login flows.
    """



import pytest
from unittest.mock import patch
from authentication.authentication import Authentication
from menus.login_menu import LoginMenu  # Adjust import path to match your project structure
from exceptions.locked_account_exception import LockedAccountException
from exceptions.argument_exceptions import (
    EmptyArgumentException,
    InvalidTypeArgumentException,
    ArgumentContainsWhiteSpacesException,
)


class TestLoginMenu:
    """Unit tests for the LoginMenu CLI presentation and interaction logic."""

    def setup_method(self):
        """Initialize a fresh Authentication and LoginMenu instance before each test."""
        self.auth = Authentication()
        self.menu = LoginMenu(self.auth)

    def test_display_login_calls_login(self, capsys):
        """Test that display_login prints the welcome banner and calls self.login()."""
        with patch.object(self.menu, "login") as mock_login:
            self.menu.display_login()

        captured = capsys.readouterr()
        #assert it displays the welcome message
        assert "HERE YOU CAN SAVE AND LISTEN YOUR PLAYLISTS" in captured.out
        mock_login.assert_called_once()

    def test_login_calls_authenticate_login_user_and_prints_success(self, capsys):
        """Test that login calls self.authenticate.login_user with exact keyword args and prints success."""
        with patch("builtins.input", return_value="user123"), \
             patch("pwinput.pwinput", return_value="Givemetheykey123"), \
             patch.object(self.auth, "login_user", return_value=True) as mock_login_user:
            
            self.menu.login()

        captured = capsys.readouterr()
        mock_login_user.assert_called_once_with(username="user123", password="Givemetheykey123")
        assert "You have been logged in." in captured.out
        

    def test_login_succeeds_on_first_try(self, capsys):
        """Test that a user can log in on the first attempt."""
        with patch("builtins.input", side_effect=["user123"]), \
             patch("pwinput.pwinput", side_effect=["Givemetheykey123"]):
            
            self.menu.login()

        captured = capsys.readouterr()
        #assert it returns success message upon successfull login
        assert "You have been logged in." in captured.out
        
        assert self.auth.user.is_logged_in is True
 
    def test_login_succeeds_on_second_try(self, capsys):
        """Test that a user fails the first attempt and logs in on the second attempt."""
        with patch("builtins.input", side_effect=["wrong_user", "user123"]), \
             patch("pwinput.pwinput", side_effect=["wrong_pass", "Givemetheykey123"]):
            
            self.menu.login()

        captured = capsys.readouterr()
        assert "Wrong credentials" in captured.out
        assert "You have been logged in." in captured.out
       
        assert self.auth.login_counter == 0

    def test_login_succeeds_on_last_try(self, capsys):
        """Test that a user fails twice and succeeds on the third (final) attempt before lock."""
        with patch("builtins.input", side_effect=["wrong1", "wrong2", "user123"]), \
             patch("pwinput.pwinput", side_effect=["pass1", "pass2", "Givemetheykey123"]):
            
            self.menu.login()

        captured = capsys.readouterr()
        assert captured.out.count("Wrong credentials") == 2
        assert "You have been logged in." in captured.out
        
        assert self.auth.account_locked is False

    def test_login_locks_account_after_three_failed_tries(self, capsys):
        """Test that 3 consecutive wrong credential attempts lock the account and print the lock message."""
        with patch("builtins.input", side_effect=["wrong1", "wrong2", "wrong3"]), \
             patch("pwinput.pwinput", side_effect=["pass1", "pass2", "pass3"]):
            
            self.menu.login()

        captured = capsys.readouterr()
        assert captured.out.count("Wrong credentials") == 3 #assert that Wrong credentials are being displayed 3 times
        assert "Your account has been locked. You exceeded your login tries. Try again in 5 minutes" in captured.out
        
        assert self.auth.account_locked is True

    # Parametrize runs this test once per (exception_instance, expected_message) pair below, verifying each custom exception is caught and printed.
    @pytest.mark.parametrize(
        "exception_instance, expected_message",
        [
            (EmptyArgumentException("username cannot be empty"), "username cannot be empty"),
            (InvalidTypeArgumentException("username must be a valid string"), "username must be a valid string"),
            (ArgumentContainsWhiteSpacesException("password cannot contain whitespaces"), "password cannot contain whitespaces"),
            (LockedAccountException("Your account is locked. Please contact support"), "Your account is locked. Please contact support"),
        ],
    )
    def test_login_catches_and_prints_all_exceptions(self, capsys, exception_instance, expected_message):
        """Test that all custom exceptions raised during login_user are caught and printed without crashing."""
        # Side effect raises the exception on the 1st loop iteration, then returns True on the 2nd to exit the while loop
        with patch("builtins.input", side_effect=["user123", "user123"]), \
             patch("pwinput.pwinput", side_effect=["Givemetheykey123", "Givemetheykey123"]), \
             patch.object(self.auth, "login_user", side_effect=[exception_instance, True]):
            
            self.menu.login()

        captured = capsys.readouterr()
        assert expected_message in captured.out
        
