"""
Book - Represents a title-level book record in the ABC Library system.

Author: Chiwama Michael Mwela

Description:
    Defines the Book class with a randomly generated book ID, descriptive
    metadata attributes, and setter/getter methods for each attribute.
    Individual physical copies are
    tracked separately by the BookCopy model.
"""

import uuid


class Book:
    """Represents a title-level book record in the library catalogue.

    Each book has a unique randomly generated ID and descriptive metadata.
    Physical copies and their ISBNs are tracked separately via BookCopy.

    Attributes:
        book_id (str): Randomly generated unique identifier.
        title (str): Title of the book.
        author (str): Author of the book.
        year (int): Year of publication.
        publisher (str): Publisher of the book.
        publication_date (str): Full publication date (DD/MM/YYYY).
    """

    def __init__(self, title, author, year, publisher,
                 publication_date, book_id=None):
        """Create a new Book record with a randomly generated book ID.

        Args:
            title (str): Title of the book.
            author (str): Author of the book.
            year (int): Year of publication.
            publisher (str): Publisher name.
            publication_date (str): Full publication date (DD/MM/YYYY).
            book_id (str, optional): Pre-existing ID (used when loading
                from CSV). If None, a new ID is generated.

        Raises:
            ValueError: If title or author is empty, or year is not a
                positive integer.
        """
        # Validate required fields
        if not title or not title.strip():
            raise ValueError("Book title cannot be empty.")
        if not author or not author.strip():
            raise ValueError("Book author cannot be empty.")
        if not isinstance(year, int) or year <= 0:
            raise ValueError("Year must be a positive integer.")

        # Generate or restore book ID
        self.book_id = book_id if book_id else uuid.uuid4().hex[:8]
        self.title = title.strip()
        self.author = author.strip()
        self.year = year
        self.publisher = publisher.strip() if publisher else ""
        self.publication_date = publication_date.strip() if publication_date else ""

    # ------------------------------------------------------------------
    # Setter methods (one per attribute)
    # ------------------------------------------------------------------

    def set_title(self, title):
        """Set the book title.

        Args:
            title (str): New title.

        Raises:
            ValueError: If title is empty.
        """
        if not title or not title.strip():
            raise ValueError("Book title cannot be empty.")
        self.title = title.strip()

    def set_author(self, author):
        """Set the book author.

        Args:
            author (str): New author name.

        Raises:
            ValueError: If author is empty.
        """
        if not author or not author.strip():
            raise ValueError("Book author cannot be empty.")
        self.author = author.strip()

    def set_year(self, year):
        """Set the publication year.

        Args:
            year (int): New year value.

        Raises:
            ValueError: If year is not a positive integer.
        """
        if not isinstance(year, int) or year <= 0:
            raise ValueError("Year must be a positive integer.")
        self.year = year

    def set_publisher(self, publisher):
        """Set the publisher name.

        Args:
            publisher (str): New publisher name.
        """
        self.publisher = publisher.strip() if publisher else ""

    def set_publication_date(self, date):
        """Set the publication date.

        Args:
            date (str): New publication date string (DD/MM/YYYY).
        """
        self.publication_date = date.strip() if date else ""

    # ------------------------------------------------------------------
    # Getter methods (one per attribute)
    # ------------------------------------------------------------------

    def get_title(self):
        """Return the book title.

        Returns:
            str: The book title.
        """
        return self.title

    def get_author(self):
        """Return the book author.

        Returns:
            str: The author name.
        """
        return self.author

    def get_year(self):
        """Return the publication year.

        Returns:
            int: The year of publication.
        """
        return self.year

    def get_publisher(self):
        """Return the publisher name.

        Returns:
            str: The publisher name.
        """
        return self.publisher

    def get_publication_date(self):
        """Return the publication date.

        Returns:
            str: The publication date string.
        """
        return self.publication_date

    # ------------------------------------------------------------------
    # Utility methods
    # ------------------------------------------------------------------

    def __str__(self):
        """Return a human-readable summary of the book.

        Returns:
            str: Formatted book information.
        """
        return (
            f"[{self.book_id}] \"{self.title}\" by {self.author} "
            f"({self.year})"
        )
