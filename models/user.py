"""
User - Base class for all users in the ABC Library system.

Author: Chiwama Michael Mwela

Description:
    Defines the User base class with its core attributes
    (username, firstname, surname, house_number, street_name, postcode,
    email, date_of_birth). Provides getter methods for every attribute
    and setter/edit methods for firstname, surname, email, and
    date_of_birth. Member and Staff inherit from this class.
"""

import re
from datetime import datetime


class User:
    """Base class representing a user in the library system.

    Both library members and staff inherit from this class. Contains
    personal information attributes and methods to access and update them.

    Attributes:
        username (str): Unique identifier for the user.
        firstname (str): User's first name.
        surname (str): User's surname / last name.
        house_number (str): House number in the user's address.
        street_name (str): Street name in the user's address.
        postcode (str): Postal code.
        email (str): Email address.
        date_of_birth (str): Date of birth (DD/MM/YYYY).
    """

    def __init__(self, username, firstname, surname, house_number,
                 street_name, postcode, email, date_of_birth):
        """Initialise a User with personal information.

        Args:
            username (str): Unique identifier.
            firstname (str): First name.
            surname (str): Surname / last name.
            house_number (str): House number.
            street_name (str): Street name.
            postcode (str): Postal code.
            email (str): Email address.
            date_of_birth (str): Date of birth (DD/MM/YYYY).

        Raises:
            ValueError: If username, firstname, or surname is empty,
                or if the email format is invalid.
        """
        # Validate required fields
        if not username or not username.strip():
            raise ValueError("Username cannot be empty.")
        if not firstname or not firstname.strip():
            raise ValueError("First name cannot be empty.")
        if not surname or not surname.strip():
            raise ValueError("Surname cannot be empty.")

        self.username = username.strip()
        self.firstname = firstname.strip()
        self.surname = surname.strip()
        self.house_number = str(house_number).strip() if house_number else ""
        self.street_name = street_name.strip() if street_name else ""
        self.postcode = postcode.strip() if postcode else ""
        self.email = email.strip() if email else ""
        self.date_of_birth = date_of_birth.strip() if date_of_birth else ""

        # Validate email format if provided
        if self.email:
            self._validate_email(self.email)

    # ------------------------------------------------------------------
    # Validation helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _validate_email(email):
        """Validate that an email address has a basic valid format.

        Args:
            email (str): The email address to validate.

        Raises:
            ValueError: If the email does not match a basic pattern.
        """
        pattern = r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$"
        if not re.match(pattern, email):
            raise ValueError(f"Invalid email format: '{email}'.")

    @staticmethod
    def _validate_date(date_str):
        """Validate that a date string is in DD/MM/YYYY format.

        Args:
            date_str (str): The date string to validate.

        Raises:
            ValueError: If the date is not in DD/MM/YYYY format or is
                not a valid calendar date.
        """
        try:
            datetime.strptime(date_str, "%d/%m/%Y")
        except ValueError:
            raise ValueError(
                f"Invalid date format: '{date_str}'. "
                "Expected DD/MM/YYYY."
            )

    # ------------------------------------------------------------------
    # Getter methods (one per attribute)
    # ------------------------------------------------------------------

    def get_username(self):
        """Return the username.

        Returns:
            str: The user's username.
        """
        return self.username

    def get_firstname(self):
        """Return the first name.

        Returns:
            str: The user's first name.
        """
        return self.firstname

    def get_surname(self):
        """Return the surname.

        Returns:
            str: The user's surname.
        """
        return self.surname

    def get_house_number(self):
        """Return the house number.

        Returns:
            str: The user's house number.
        """
        return self.house_number

    def get_street_name(self):
        """Return the street name.

        Returns:
            str: The user's street name.
        """
        return self.street_name

    def get_postcode(self):
        """Return the postcode.

        Returns:
            str: The user's postcode.
        """
        return self.postcode

    def get_email(self):
        """Return the email address.

        Returns:
            str: The user's email address.
        """
        return self.email

    def get_date_of_birth(self):
        """Return the date of birth.

        Returns:
            str: The user's date of birth (DD/MM/YYYY).
        """
        return self.date_of_birth

    # ------------------------------------------------------------------
    # Setter / edit methods
    # ------------------------------------------------------------------

    def set_firstname(self, firstname):
        """Update the user's first name.

        Args:
            firstname (str): New first name.

        Raises:
            ValueError: If firstname is empty.
        """
        if not firstname or not firstname.strip():
            raise ValueError("First name cannot be empty.")
        self.firstname = firstname.strip()

    def set_surname(self, surname):
        """Update the user's surname.

        Args:
            surname (str): New surname.

        Raises:
            ValueError: If surname is empty.
        """
        if not surname or not surname.strip():
            raise ValueError("Surname cannot be empty.")
        self.surname = surname.strip()

    def set_email(self, email):
        """Update the user's email address.

        Args:
            email (str): New email address.

        Raises:
            ValueError: If email format is invalid.
        """
        email = email.strip() if email else ""
        if email:
            self._validate_email(email)
        self.email = email

    def set_date_of_birth(self, dob):
        """Update the user's date of birth.

        Args:
            dob (str): New date of birth in DD/MM/YYYY format.

        Raises:
            ValueError: If the date format is invalid.
        """
        dob = dob.strip() if dob else ""
        if dob:
            self._validate_date(dob)
        self.date_of_birth = dob

    def __str__(self):
        """Return a human-readable summary of the user.

        Returns:
            str: Formatted user information.
        """
        return (
            f"[{self.username}] {self.firstname} {self.surname} | "
            f"{self.email} | DOB: {self.date_of_birth}"
        )
