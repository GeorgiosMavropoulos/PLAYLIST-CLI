"""
Test module for the User class functionality.

Tests:
- Successful parameterless constructor initialization with default hardcoded credentials.
- Unique ID generation via _generate_id.
- Graceful error handling when UUID generation fails.
"""
import uuid
from unittest.mock import patch
from user.user import User


class TestUser:
    """Test suite for the hardcoded User class functionality."""

    def test_constructor_initialization_success(self):
        """Test that the User constructor initializes successfully with hardcoded credentials and default state."""
        user = User()

        assert user.username == "user123"
        assert user.password == "Givemetheykey123"
        assert user.is_logged_in is False
        assert user.user_id is not None
        assert isinstance(user.user_id, uuid.UUID)

    def test_generate_id_success(self):
        """Test that _generate_id successfully generates and returns a valid UUID."""
        user = User()
        generated_id = user._generate_id()

        assert generated_id is not None
        assert isinstance(generated_id, uuid.UUID)

    @patch("uuid.uuid1", side_effect=Exception("UUID generation failed"))
    def test_generate_id_handles_exception(self, mock_uuid):
        """Test that _generate_id catches exceptions and handles errors gracefully when UUID generation fails."""
        #since user's __init__ calls _generate_id(), the patched exception triggers during instantiation
        user = User()

        assert mock_uuid.called
        assert user.user_id is None
