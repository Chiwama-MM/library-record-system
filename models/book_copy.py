"""
BookCopy - Represents a single physical copy of a book in the ABC Library.

Author: Chiwama Michael Mwela

Description:
    Defines the BookCopy class representing an individual physical copy
    of a title in the library catalogue. Each copy has a unique copy_id,
    references a parent book_id, carries its own ISBN, and tracks its
    current availability status.
"""

import uuid


class BookCopy:
    """Represents a single physical copy of a book.

    Each copy is linked to a title-level Book record via book_id
    and has its own unique copy_id and ISBN.

    Attributes:
        copy_id (str): Randomly generated unique identifier for this copy.
        book_id (str): The parent Book's unique identifier (foreign key).
        isbn (str): International Standard Book Number for this copy.
        status (str): Current status — 'AVAILABLE' or 'ON_LOAN'.
    """

    def __init__(self, book_id, isbn="", copy_id=None, status="AVAILABLE"):
        """Create a new BookCopy record.

        Args:
            book_id (str): The parent Book's unique identifier.
            isbn (str, optional): ISBN for this copy. Defaults to "".
            copy_id (str, optional): Pre-existing ID (for CSV loading).
                If None, a new ID is generated.
            status (str, optional): Current status. Defaults to 'AVAILABLE'.

        Raises:
            ValueError: If book_id is empty.
        """
        if not book_id or not str(book_id).strip():
            raise ValueError("Book ID cannot be empty.")

        self.copy_id = copy_id if copy_id else uuid.uuid4().hex[:8]
        self.book_id = str(book_id).strip()
        self.isbn = isbn.strip() if isbn else ""
        self.status = status.strip().upper()

    # ------------------------------------------------------------------
    # Setter methods
    # ------------------------------------------------------------------

    def set_isbn(self, isbn):
        """Set the ISBN for this copy.

        Args:
            isbn (str): New ISBN value.
        """
        self.isbn = isbn.strip() if isbn else ""

    def set_status(self, status):
        """Set the status of this copy.

        Args:
            status (str): New status ('AVAILABLE' or 'ON_LOAN').

        Raises:
            ValueError: If status is not a valid value.
        """
        status = status.strip().upper()
        if status not in ("AVAILABLE", "ON_LOAN"):
            raise ValueError("Status must be 'AVAILABLE' or 'ON_LOAN'.")
        self.status = status

    # ------------------------------------------------------------------
    # Getter methods
    # ------------------------------------------------------------------

    def get_copy_id(self):
        """Return the unique copy ID.

        Returns:
            str: The copy's unique identifier.
        """
        return self.copy_id

    def get_book_id(self):
        """Return the parent book ID.

        Returns:
            str: The parent Book's unique identifier.
        """
        return self.book_id

    def get_isbn(self):
        """Return the ISBN.

        Returns:
            str: The ISBN for this copy.
        """
        return self.isbn

    def get_status(self):
        """Return the current status.

        Returns:
            str: 'AVAILABLE' or 'ON_LOAN'.
        """
        return self.status

    # ------------------------------------------------------------------
    # Utility methods
    # ------------------------------------------------------------------

    def is_available(self):
        """Check whether this copy is available for loan.

        Returns:
            bool: True if status is 'AVAILABLE'.
        """
        return self.status == "AVAILABLE"

    def mark_on_loan(self):
        """Mark this copy as on loan.

        Raises:
            ValueError: If the copy is already on loan.
        """
        if self.status == "ON_LOAN":
            raise ValueError(
                f"Copy '{self.copy_id}' is already on loan."
            )
        self.status = "ON_LOAN"

    def mark_available(self):
        """Mark this copy as available.

        Raises:
            ValueError: If the copy is already available.
        """
        if self.status == "AVAILABLE":
            raise ValueError(
                f"Copy '{self.copy_id}' is already available."
            )
        self.status = "AVAILABLE"

    def __str__(self):
        """Return a human-readable summary of this copy.

        Returns:
            str: Formatted copy information.
        """
        return (
            f"[{self.copy_id}] Book: {self.book_id} | "
            f"ISBN: {self.isbn} | Status: {self.status}"
        )
