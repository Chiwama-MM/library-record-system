"""
CopyList - Collection manager for BookCopy objects in the ABC Library.

Author: Chiwama Michael Mwela

Description:
    Defines the CopyList class which stores BookCopy instances in a
    dictionary keyed by copy_id. Provides methods to add, remove,
    query, and manage the availability of individual physical copies
    linked to title-level Book records.
"""

from models.book_copy import BookCopy


class CopyList:
    """Manages a collection of BookCopy objects.

    Stores copies in a dictionary keyed by copy_id for efficient lookup.
    Provides methods to query copies by book_id, manage availability,
    and auto-assign copies for borrowing.

    Attributes:
        copies (dict): Dictionary mapping copy_id (str) to BookCopy objects.
    """

    def __init__(self):
        """Create a new empty CopyList collection."""
        self.copies = {}

    # ------------------------------------------------------------------
    # Add / Remove
    # ------------------------------------------------------------------

    def add_copy(self, copy):
        """Add a BookCopy instance to the collection.

        Args:
            copy (BookCopy): The BookCopy object to add.

        Raises:
            TypeError: If the argument is not a BookCopy instance.
            ValueError: If a copy with the same copy_id already exists.
        """
        if not isinstance(copy, BookCopy):
            raise TypeError("Only BookCopy instances can be added to CopyList.")
        if copy.copy_id in self.copies:
            raise ValueError(
                f"A copy with ID '{copy.copy_id}' already exists."
            )
        self.copies[copy.copy_id] = copy

    def remove_copies_for_book(self, book_id):
        """Remove all copies associated with a given book_id.

        Args:
            book_id (str): The parent Book's unique identifier.

        Returns:
            list[BookCopy]: The copies that were removed.
        """
        to_remove = [
            c for c in self.copies.values()
            if c.book_id == book_id
        ]
        for c in to_remove:
            del self.copies[c.copy_id]
        return to_remove

    # ------------------------------------------------------------------
    # Query
    # ------------------------------------------------------------------

    def get_copies_for_book(self, book_id):
        """Return all copies for a given book_id.

        Args:
            book_id (str): The parent Book's unique identifier.

        Returns:
            list[BookCopy]: All copies linked to the book.
        """
        return [
            c for c in self.copies.values()
            if c.book_id == book_id
        ]

    def get_available_copies_for_book(self, book_id):
        """Return all available copies for a given book_id.

        Args:
            book_id (str): The parent Book's unique identifier.

        Returns:
            list[BookCopy]: Available copies linked to the book.
        """
        return [
            c for c in self.copies.values()
            if c.book_id == book_id and c.is_available()
        ]

    def count_total(self, book_id):
        """Count total copies for a given book_id.

        Args:
            book_id (str): The parent Book's unique identifier.

        Returns:
            int: Total number of copies.
        """
        return len(self.get_copies_for_book(book_id))

    def count_available(self, book_id):
        """Count available copies for a given book_id.

        Args:
            book_id (str): The parent Book's unique identifier.

        Returns:
            int: Number of available copies.
        """
        return len(self.get_available_copies_for_book(book_id))

    # ------------------------------------------------------------------
    # Borrow / Return helpers
    # ------------------------------------------------------------------

    def assign_available_copy(self, book_id):
        """Auto-assign the first available copy for borrowing.

        Finds the first available copy for the given book, marks it
        as ON_LOAN, and returns it.

        Args:
            book_id (str): The parent Book's unique identifier.

        Returns:
            BookCopy: The copy that was assigned.

        Raises:
            ValueError: If no available copies exist for the book.
        """
        available = self.get_available_copies_for_book(book_id)
        if not available:
            raise ValueError(
                f"No available copies for book '{book_id}'."
            )
        copy = available[0]
        copy.mark_on_loan()
        return copy

    def release_copy(self, copy_id):
        """Mark a copy as available when returned.

        Args:
            copy_id (str): The copy's unique identifier.

        Raises:
            ValueError: If the copy_id is not found.
        """
        if copy_id not in self.copies:
            raise ValueError(f"No copy found with ID '{copy_id}'.")
        self.copies[copy_id].mark_available()

    # ------------------------------------------------------------------
    # Lookup
    # ------------------------------------------------------------------

    def get_by_copy_id(self, copy_id):
        """Retrieve a copy by its unique copy_id.

        Args:
            copy_id (str): The copy's unique identifier.

        Returns:
            BookCopy: The matching BookCopy object.

        Raises:
            ValueError: If no copy with that ID is found.
        """
        if copy_id not in self.copies:
            raise ValueError(f"No copy found with ID '{copy_id}'.")
        return self.copies[copy_id]

    def get_all_copies(self):
        """Return all copies in the collection as a list.

        Returns:
            list[BookCopy]: All BookCopy objects in the collection.
        """
        return list(self.copies.values())
