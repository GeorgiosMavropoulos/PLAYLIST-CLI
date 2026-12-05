"""
Test class to test user's class functionality

This module tests that _validate_init_args raises:

EmptyArgumentException:  If input value  is None
InvalidTypeArgumentException: If value isn't string  
ArgumentContainsWhiteSpacesException: If input values contain whitespaces

Tests generate_id raises an exception if an error occurs while trying to create a user id

Tests generate_id successfully returns a new uuid for a new user

Tests that constructor is being initialized with success
  
"""
import pytest
from unittest.mock import patch
from user.user import User
from exceptions.argument_exceptions import ArgumentContainsWhiteSpacesException, InvalidTypeArgumentException,EmptyArgumentException
import uuid
class TestUser:
    """Test suite for the User class functionality and validation."""

    def test_constructor_initialization_success(self):
        """Test that the User constructor initializes successfully with valid credentials."""
        user = User("valid_user", "secure_password123")

        assert user.username == "valid_user"
        assert user.password == "secure_password123"
        assert user.user_id is not None # validate that user_id is a valid id
        assert isinstance(user.user_id, (str, uuid.UUID))



    """
      This decorator allows the system to run the empty exceptions test
      below 3 times with different arguments in order to avoid writting the test multiple times. 
      It aligns with the logic DRY (Don't Repeat Yourself)
    """
    @pytest.mark.parametrize(
        "username, password",
        [
            (None, "password123"),
            ("username", None),
            (None, None),
        ],
    )
    def test_validate_init_args_raises_empty_exception(self, username, password):
        """Test that EmptyArgumentException is raised when input arguments are None."""
        with pytest.raises(EmptyArgumentException):
            User(username, password)


    """
    The following decorator allows the system to run 3 times the test which validates that  
    InvalidTypeArgumentException will be returned if input arguments (__init__) are not strings
    """
    @pytest.mark.parametrize(
        "username, password",
        [
            (123, "password123"),
            ("username", 456),
            (["user"], "password"),
        ],
    )
    def test_validate_init_args_raises_type_exception(self, username, password):
        """Test that InvalidTypeArgumentException is raised when input arguments are not strings."""
        with pytest.raises(InvalidTypeArgumentException):
            User(username, password)


    """
    The following decorator allows the system to run 4 times the test which validates that  
    ArgumentContainsWhiteSpacesException will be raised if input arguments (__init__) are blank or contain whitespaces
    """
    @pytest.mark.parametrize(
        "username, password",
        [
            ("  ", "password123"),
            ("user name", "password123"),
            ("username", "\t"),
            ("username", "pass word"),
        ],
    )
    def test_validate_init_args_raises_whitespace_exception(self, username, password):
        """Test that ArgumentContainsWhiteSpacesException is raised when input arguments are blank or contain whitespaces."""
        with pytest.raises(ArgumentContainsWhiteSpacesException):
            User(username, password)

    def test_generate_id_success(self):
        """Test that _generate_id successfully generates and returns a unique identifier."""
        user = User("testuser", "testpass")
        generated_id = user._generate_id()

        assert generated_id is not None


    #use @patch to mock the uuid1 call
    @patch("uuid.uuid1", side_effect=Exception("UUID generation failed"))
    def test_generate_id_handles_exception(self, mock_uuid):
        """Test that _generate_id catches exceptions and handles errors gracefully when UUID generation fails."""
        user = User('username','password')
        user.user_id = ""

        result = user._generate_id()

        #it returns the exception: An error occured. Cannot generate user id:{error message}
        assert mock_uuid.called



    