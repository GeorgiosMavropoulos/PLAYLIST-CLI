"""
Test suite for the InputHelper class.

Tests every helper method in menus/menu_input_helper.py:

    - get_non_empty_input:
        a. returns a stripped non-empty value on the first attempt.
        b. re-requests the value while it is empty or whitespace-only.
        c. strips leading and trailing whitespace from a valid value.
        d. includes the given field name in the re-prompt message.

    - get_positive_int:
        a. returns a valid positive integer.
        b. re-requests the value while it is empty, non-numeric, zero, or negative.

    - get_valid_iso_date:
        a. returns a valid YYYY-MM-DD date.
        b. re-requests the value while it is empty, too short, or an invalid date.
"""
import pytest
from unittest.mock import patch

from menus.menu_input_helper import InputHelper


class TestInputHelper:
    """Unit tests for the InputHelper class."""

    def setup_method(self):
        """Create a fresh InputHelper instance for each test."""
        self.helper = InputHelper()

    # ---- get_non_empty_input ----

    def test_get_non_empty_input_returns_value(self):
        """Returns the non-empty value typed by the user."""
        with patch("builtins.input", return_value="playlist.txt"):
            result = self.helper.get_non_empty_input("Enter name: ")

        assert result == "playlist.txt"

    def test_get_non_empty_input_strips_whitespace(self):
        """Strips leading and trailing whitespace from the entered value."""
        with patch("builtins.input", return_value="  playlist.txt  "):
            result = self.helper.get_non_empty_input("Enter name: ")

        assert result == "playlist.txt"

    def test_get_non_empty_input_reprompts_until_non_empty(self, capsys):
        """Re-requests the value while it is empty, then returns the first non-empty value."""
        with patch("builtins.input", side_effect=["", "   ", "playlist.txt"]):
            result = self.helper.get_non_empty_input("Enter name: ", "Field")

        assert result == "playlist.txt"
        captured = capsys.readouterr()
        assert captured.out.count("Field cannot be empty. Please try again.") == 2

    def test_get_non_empty_input_uses_custom_field_name(self, capsys):
        """Uses the provided field name in the re-prompt message."""
        with patch("builtins.input", side_effect=["", "value"]):
            self.helper.get_non_empty_input("Enter name: ", "Playlist name")

        captured = capsys.readouterr()
        assert "Playlist name cannot be empty. Please try again." in captured.out

    # ---- get_positive_int ----

    def test_get_positive_int_returns_int(self):
        """Returns the entered value as an integer."""
        with patch("builtins.input", return_value="300"):
            result = self.helper.get_positive_int("Enter duration: ")

        assert result == 300
        assert isinstance(result, int)

    def test_get_positive_int_reprompts_until_valid(self, capsys):
        """Re-requests the value while it is empty, non-numeric, zero, or negative."""
        with patch("builtins.input", side_effect=["", "abc", "-5", "0", "300"]):
            result = self.helper.get_positive_int("Enter duration: ", "Duration")

        assert result == 300
        captured = capsys.readouterr()
        assert captured.out.count("Duration must be a valid positive number (e.g. 300).") == 4

    def test_get_positive_int_rejects_zero(self, capsys):
        """Rejects zero because a positive integer must be greater than zero."""
        with patch("builtins.input", side_effect=["0", "1"]):
            result = self.helper.get_positive_int("Enter duration: ", "Duration")

        assert result == 1
        assert "Duration must be a valid positive number (e.g. 300)." in capsys.readouterr().out

    # ---- get_valid_iso_date ----

    def test_get_valid_iso_date_returns_valid_date(self):
        """Returns the entered value when it is a valid YYYY-MM-DD date."""
        with patch("builtins.input", return_value="2024-05-15"):
            result = self.helper.get_valid_iso_date("Enter date: ")

        assert result == "2024-05-15"

    def test_get_valid_iso_date_reprompts_until_valid(self, capsys):
        """Re-requests the value while it is empty, wrongly formatted, or an invalid date."""
        with patch(
            "builtins.input",
            side_effect=["", "20200515", "15-05-2020", "2020-13-01", "2020-05-15"],
        ):
            result = self.helper.get_valid_iso_date("Enter date: ", "Release date")

        assert result == "2020-05-15"
        captured = capsys.readouterr()
        assert captured.out.count(
            "Release date must be in valid YYYY-MM-DD format (e.g. 2024-05-15)."
        ) == 4

    def test_get_valid_iso_date_rejects_impossible_date(self, capsys):
        """Rejects a syntactically valid but impossible date (e.g. month 13)."""
        with patch("builtins.input", side_effect=["2020-13-01", "2020-01-01"]):
            result = self.helper.get_valid_iso_date("Enter date: ", "Release date")

        assert result == "2020-01-01"
        assert "Release date must be in valid YYYY-MM-DD format (e.g. 2024-05-15)." in capsys.readouterr().out
