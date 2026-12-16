"""
Input Helper Module.

Provides utility methods for capturing and validating console user inputs,
ensuring clean data before passing values to the business logic layer.
"""

from datetime import date


class InputHelper:
    """
    Utility class containing static methods for validated user input handling.
    """

    @staticmethod
    def get_non_empty_input(prompt: str, field_name: str = "Field") -> str:
        """
        Prompts the user for a non-empty string input.

        Repeatedly prompts the user until a non-whitespace string is provided.

        Args:
            prompt (str): The message displayed to the user.
            field_name (str, optional): The name of the field used in error messages.
                Defaults to "Field".

        Returns:
            str: A stripped, non-empty string entered by the user.
        """
        value = input(prompt).strip()
        while not value:
            print(f"{field_name} cannot be empty. Please try again.")
            value = input(prompt).strip()
        return value

    @staticmethod
    def get_positive_int(prompt: str, field_name: str = "Value") -> int:
        """
        Prompts the user for a positive integer greater than zero.

        Repeatedly prompts the user until a valid positive integer is entered.

        Args:
            prompt (str): The message displayed to the user.
            field_name (str, optional): The name of the field used in error messages.
                Defaults to "Value".

        Returns:
            int: A validated positive integer (> 0).
        """
        value = input(prompt).strip()
        while not (value.isdigit() and int(value) > 0):
            print(f"{field_name} must be a valid positive number (e.g. 300).")
            value = input(prompt).strip()
        return int(value)

    @staticmethod
    def get_valid_iso_date(prompt: str, field_name: str = "Date") -> str:
        """
        Prompts the user for a valid date string in strict ISO format (YYYY-MM-DD).

        Validates both the 10-character YYYY-MM-DD structure and calendar validity
        (e.g., rejects invalid days or months like 2024-02-30).

        Args:
            prompt (str): The message displayed to the user.
            field_name (str, optional): The name of the field used in error messages.
                Defaults to "Date".

        Returns:
            str: A validated date string in YYYY-MM-DD format.
        """
        while True:
            value = input(prompt).strip()
            try:
                # Enforce exact 10-character length to reject compact formats like YYYYMMDD
                if len(value) == 10:
                    date.fromisoformat(value)
                    return value
            except ValueError:
                pass
            print(f"{field_name} must be in valid YYYY-MM-DD format (e.g. 2024-05-15).")
