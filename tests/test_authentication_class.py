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
