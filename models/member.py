"""
Member - Represents a library member in the ABC Library system.

Author: Chiwama Michael Mwela

Description:
    Defines the Member class which inherits from User. Members are
    library patrons who borrow books. They have an auto-generated
    card_id (used as their username/primary key) and a blacklist
    status that restricts borrowing privileges.

    Members do not log into the system — staff operate on their behalf.
"""

import uuid
from models.user import User


class Member(User):
    """Represents a library member who can borrow books.

    Inherits all personal information attributes and methods from User.
    Adds a unique card_id (auto-generated) and blacklist tracking.

    The card_id is used as the member's username internally.

    Attributes:
        card_id (str): Auto-generated unique member card identifier.
        is_blacklisted (bool): Whether the member is currently blacklisted.
    """

    def __init__(self, firstname, surname, house_number, street_name,
                 postcode, email, date_of_birth, card_id=None,
                 is_blacklisted=False):
        """Create a new Member with an auto-generated card ID.

        The card_id is also used as the username for the parent User class.

        Args:
            firstname (str): Member's first name.
            surname (str): Member's surname.
            house_number (str): House number.
            street_name (str): Street name.
            postcode (str): Postal code.
            email (str): Email address.
            date_of_birth (str): Date of birth (DD/MM/YYYY).
            card_id (str, optional): Pre-existing card ID (for CSV loading).
                If None, a new ID is generated.
            is_blacklisted (bool, optional): Blacklist status. Defaults
                to False.

        Raises:
            ValueError: If required fields are empty or email is invalid
                (inherited from User).
        """
        # Generate or restore card ID
        self.card_id = card_id if card_id else "MEM-" + uuid.uuid4().hex[:6].upper()

        # Parse blacklist status (handles string 'True'/'False' from CSV)
        if isinstance(is_blacklisted, str):
            self.is_blacklisted = is_blacklisted.strip().lower() == "true"
        else:
            self.is_blacklisted = bool(is_blacklisted)

        # Initialise parent User with card_id as the username
        super().__init__(
            username=self.card_id,
            firstname=firstname,
            surname=surname,
            house_number=house_number,
            street_name=street_name,
            postcode=postcode,
            email=email,
            date_of_birth=date_of_birth
        )

    # ------------------------------------------------------------------
    # Card ID
    # ------------------------------------------------------------------

    def get_card_id(self):
        """Return the member's card ID.

        Returns:
            str: The unique card identifier.
        """
        return self.card_id

    # ------------------------------------------------------------------
    # Blacklist management
    # ------------------------------------------------------------------

    def blacklist(self):
        """Blacklist this member, preventing them from borrowing books."""
        self.is_blacklisted = True

    def unblacklist(self):
        """Remove the blacklist from this member, restoring privileges."""
        self.is_blacklisted = False

    def get_blacklist_status(self):
        """Return whether this member is currently blacklisted.

        Returns:
            bool: True if the member is blacklisted.
        """
        return self.is_blacklisted

    def __str__(self):
        """Return a human-readable summary of the member.

        Returns:
            str: Formatted member information including blacklist status.
        """
        status = "BLACKLISTED" if self.is_blacklisted else "Active"
        return (
            f"[{self.card_id}] {self.firstname} {self.surname} | "
            f"{self.email} | DOB: {self.date_of_birth} | "
            f"Status: {status}"
        )
