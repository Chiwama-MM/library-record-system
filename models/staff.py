"""
Staff - Staff user classes for the ABC Library system.

Author: Chiwama Michael Mwela

Description:
    Defines the Staff base class (inherits User) and two specialised
    subclasses: MakerLibrarian and ChiefLibrarian. Staff members log
    into the system and operate it on behalf of library members.

    - MakerLibrarian (Maker): day-to-day operations, can request
      restricted actions.
    - ChiefLibrarian (Checker): approves/rejects restricted actions
      and controls sensitive permissions.
"""

from models.user import User


class Staff(User):
    """Represents a staff member who operates the library system.

    Inherits personal information from User and adds a role attribute
    to distinguish between Maker and Checker staff.

    Attributes:
        role (str): The staff role — 'MAKER' or 'CHECKER'.
    """

    VALID_ROLES = ("MAKER", "CHECKER")

    def __init__(self, username, firstname, surname, email,
                 date_of_birth, role, house_number="", street_name="",
                 postcode=""):
        """Create a new Staff member.

        Args:
            username (str): Staff login username.
            firstname (str): First name.
            surname (str): Surname.
            email (str): Email address.
            date_of_birth (str): Date of birth (DD/MM/YYYY).
            role (str): Staff role — must be 'MAKER' or 'CHECKER'.
            house_number (str, optional): House number. Defaults to "".
            street_name (str, optional): Street name. Defaults to "".
            postcode (str, optional): Postal code. Defaults to "".

        Raises:
            ValueError: If role is not 'MAKER' or 'CHECKER', or if
                inherited User validations fail.
        """
        role = role.strip().upper() if role else ""
        if role not in self.VALID_ROLES:
            raise ValueError(
                f"Invalid staff role: '{role}'. "
                f"Must be one of {self.VALID_ROLES}."
            )

        self.role = role

        # Initialise parent User
        super().__init__(
            username=username,
            firstname=firstname,
            surname=surname,
            house_number=house_number,
            street_name=street_name,
            postcode=postcode,
            email=email,
            date_of_birth=date_of_birth
        )

    def get_role(self):
        """Return the staff member's role.

        Returns:
            str: 'MAKER' or 'CHECKER'.
        """
        return self.role

    def is_maker(self):
        """Check if this staff member is a Maker (Librarian).

        Returns:
            bool: True if role is MAKER.
        """
        return self.role == "MAKER"

    def is_checker(self):
        """Check if this staff member is a Checker (Chief Librarian).

        Returns:
            bool: True if role is CHECKER.
        """
        return self.role == "CHECKER"

    def __str__(self):
        """Return a human-readable summary of the staff member.

        Returns:
            str: Formatted staff information including role.
        """
        return (
            f"[{self.username}] {self.firstname} {self.surname} | "
            f"Role: {self.role} | {self.email}"
        )


class MakerLibrarian(Staff):
    """Represents a Maker (Librarian) staff member.

    Handles day-to-day library operations: registering members,
    lending/returning books, and submitting restricted action requests.

    Inherits from Staff with the role fixed to 'MAKER'.
    """

    def __init__(self, username, firstname, surname, email,
                 date_of_birth, house_number="", street_name="",
                 postcode=""):
        """Create a new MakerLibrarian (role is automatically 'MAKER').

        Args:
            username (str): Staff login username.
            firstname (str): First name.
            surname (str): Surname.
            email (str): Email address.
            date_of_birth (str): Date of birth (DD/MM/YYYY).
            house_number (str, optional): House number.
            street_name (str, optional): Street name.
            postcode (str, optional): Postal code.
        """
        super().__init__(
            username=username,
            firstname=firstname,
            surname=surname,
            email=email,
            date_of_birth=date_of_birth,
            role="MAKER",
            house_number=house_number,
            street_name=street_name,
            postcode=postcode
        )


class ChiefLibrarian(Staff):
    """Represents a Checker (Chief Librarian / Admin) staff member.

    Handles approval/rejection of restricted actions: delete member,
    delete book, loan extensions, and unblacklisting.

    Inherits from Staff with the role fixed to 'CHECKER'.
    """

    def __init__(self, username, firstname, surname, email,
                 date_of_birth, house_number="", street_name="",
                 postcode=""):
        """Create a new ChiefLibrarian (role is automatically 'CHECKER').

        Args:
            username (str): Staff login username.
            firstname (str): First name.
            surname (str): Surname.
            email (str): Email address.
            date_of_birth (str): Date of birth (DD/MM/YYYY).
            house_number (str, optional): House number.
            street_name (str, optional): Street name.
            postcode (str, optional): Postal code.
        """
        super().__init__(
            username=username,
            firstname=firstname,
            surname=surname,
            email=email,
            date_of_birth=date_of_birth,
            role="CHECKER",
            house_number=house_number,
            street_name=street_name,
            postcode=postcode
        )
