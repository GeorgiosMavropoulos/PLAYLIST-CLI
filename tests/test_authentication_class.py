"""
Test suite for the Authentication class.

Contains:
    Input validation (_validate_inputs) for None, non-string types, and whitespaces

    Credential verification (_validate_credentials) and delegation to _validate_inputs

    Login flow (login), counter resets, counter increments, and account locking after 3 failed attempts

    Account locking (lock_account) and logout state updates (logout)
"""
import pytest
from unittest.mock import patch
from authentication.authentication import Authentication
from exceptions.locked_account_exception import LockedAccountException
from exceptions.argument_exceptions import (
    EmptyArgumentException,
    InvalidTypeArgumentException,
    ArgumentContainsWhiteSpacesException,
)
class TestAuthenticationClass:
    """Unit tests for the Authentication class."""

    def setup_method(self):
        """Create a fresh Authentication instance before each test."""
        self.auth = Authentication()


    #TEST _validate_inputs
    
    #create the paremeters in order to run 3 concurrent tests writting only one function in order not to write so many lines. following the DRY (Don't Repeat Yourself) principle.
    #this paremeters are being used to test that EmptyArgumentException will be called if username or password is None.
    @pytest.mark.parametrize(
        "username, password",
        [
            (None, "Givemetheykey123"),
            ("user123", None),
            (None, None),
        ],
    )
    def test_validate_inputs_raises_empty_exception(self, username, password):
        """Test that _validate_inputs raises EmptyArgumentException when username or password is None."""
        with pytest.raises(EmptyArgumentException):
            self.auth._validate_inputs(username, password)


    
    #this paremeters are being used to test that InvalidTypeArgumentException will be called if username or password are not strings.
    @pytest.mark.parametrize(
        "username, password",
        [
            (12345, "Givemetheykey123"),
            ("user123", 98765),
            (["user123"], {"pass": "123"}),
        ],
    )
    def test_validate_inputs_raises_invalid_type_exception(self, username, password):
        """Test that _validate_inputs raises InvalidTypeArgumentException when inputs are not strings."""
        with pytest.raises(InvalidTypeArgumentException):
            self.auth._validate_inputs(username, password)

   
    #this paremeters are being used to test that ArgumentContainsWhiteSpacesException will be called if username or password contain spaces.
    @pytest.mark.parametrize(
        "username, password",
        [
            ("   ", "Givemetheykey123"),
            ("user 123", "Givemetheykey123"),
            ("user123", "\t"),
            ("user123", "Giveme theykey123"),
        ],
    )
    def test_validate_inputs_raises_whitespace_exception(self, username, password):
        """Test that _validate_inputs raises ArgumentContainsWhiteSpacesException when inputs contain spaces."""
        with pytest.raises(ArgumentContainsWhiteSpacesException):
            self.auth._validate_inputs(username, password)



    #Test validate credentials function

    #use this paremeters to validate that validate_credentials will triggers _validate_inputs function
    @pytest.mark.parametrize(
        "username, password",
        [
            (None, "Givemetheykey123"),
            (123, "Givemetheykey123"),
            ("user 123", "Givemetheykey123"),
        ],
    )
    def test_validate_credentials_calls_validate_inputs_on_invalid_data(self, username, password):
        """Test that _validate_credentials triggers _validate_inputs and propagates validation errors."""
        with patch.object(self.auth, "_validate_inputs", wraps=self.auth._validate_inputs) as mock_validate:
            with pytest.raises((EmptyArgumentException, InvalidTypeArgumentException, ArgumentContainsWhiteSpacesException)):
                self.auth._validate_credentials(username, password)
            mock_validate.assert_called_once_with(username, password)


    #use these paremeters to validate that _validate_credentials will return false if username is wrong but password is correct
    #username is correct but password is wrong
    #both are wrong
    @pytest.mark.parametrize(
        "username, password",
        [
            ("wrong_user", "Givemetheykey123"),
            ("user123", "wrong_password"),
            ("wrong_user", "wrong_password"),
        ],
    )
    def test_validate_credentials_returns_false_on_mismatch(self, username, password):
        """Test that _validate_credentials returns False when credentials do not match user123 / Givemetheykey123."""
        assert self.auth._validate_credentials(username, password) is False



    def test_validate_credentials_returns_true_on_match(self):
        """Test that _validate_credentials returns True when credentials match the user's constants."""
        assert self.auth._validate_credentials("user123", "Givemetheykey123") is True


    #Test login, lock_account and logout
    
    #use thes paremeters to check against  falsed inputs in login method
    @pytest.mark.parametrize(
            "username, password",
            [
                (None, "Givemetheykey123"),
                (123, "Givemetheykey123"),
                ("user 123", "Givemetheykey123"),
            ],
        )

    def test_login_calls_validate_inputs(self, username, password):
        """Test that login calls _validate_inputs first and raises the appropriate exception for all invalid inputs."""
        with patch.object(self.auth, "_validate_inputs", wraps=self.auth._validate_inputs) as mock_validate:
            with pytest.raises((EmptyArgumentException, InvalidTypeArgumentException, ArgumentContainsWhiteSpacesException)):
                self.auth.login_user(username, password)
            mock_validate.assert_called_once_with(username, password)


    def test_login_success_resets_counter_and_logs_user_in(self):
        """Test that successful login calls _validate_credentials, resets counter to 0, and sets is_logged_in to True."""
        self.auth.login_counter = 2  #simulate 2 previous failed attempts

        with patch.object(self.auth, "_validate_credentials", wraps=self.auth._validate_credentials) as mock_creds, \
             patch.object(self.auth, "_set_user_to_logged_in", wraps=self.auth._set_user_to_logged_in) as mock_set_login:
            
            result = self.auth.login_user("user123", "Givemetheykey123")

            assert result is True
            mock_creds.assert_called_once_with("user123", "Givemetheykey123")
            mock_set_login.assert_called_once()
            assert self.auth.login_counter == 0
            assert self.auth.user.is_logged_in is True

    def test_login_failure_increments_counter(self):
        """Test that a failed login attempt increments login_counter by 1 and returns False."""
        result = self.auth.login_user("user123", "wrong_pass")

        assert result is False
        assert self.auth.login_counter == 1
        assert self.auth.account_locked is False
        assert self.auth.user.is_logged_in is False


    def test_login_locks_account_on_third_failure(self):
        """Test that 3 consecutive failed attempts increment counter to 3 and call lock_account."""
        with patch.object(self.auth, "lock_account", wraps=self.auth.lock_account) as mock_lock:
            assert self.auth.login_user("user123", "wrong1") is False
            assert self.auth.login_counter == 1

            assert self.auth.login_user("user123", "wrong2") is False
            assert self.auth.login_counter == 2

            assert self.auth.login_user("user123", "wrong3") is False
            assert self.auth.login_counter == 3
            mock_lock.assert_called_once()
            assert self.auth.account_locked is True


    def test_login_blocked_when_account_is_locked(self):
        """Test that login skips credential checks, returns False if account_locked is True and raises LockedAccountException."""
        self.auth.account_locked = True

        with patch.object(self.auth, "_validate_credentials") as mock_creds:
            with pytest.raises(LockedAccountException) as exc_info:
                self.auth.login_user("user123", "Givemetheykey123")

            #verify the correct error message will get returned
            assert "Your account is locked. Please contact support" in str(exc_info.value)
            mock_creds.assert_not_called()           
            assert self.auth.user.is_logged_in is False    


    def test_lock_account_sets_flag_to_true(self):
        """Test that lock_account sets self.account_locked to True."""
        assert self.auth.account_locked is False
        self.auth.lock_account()
        assert self.auth.account_locked is True 


    def test_logout_sets_user_logged_in_to_false(self):
        """Test that logout sets self.user.is_logged_in to False."""
        self.auth.user.is_logged_in = True
        self.auth.logout()
        assert self.auth.user.is_logged_in is False       
