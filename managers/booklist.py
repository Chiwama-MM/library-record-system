"""
BookList - Collection manager for Book objects in the ABC Library system.

Author: Chiwama Michael Mwela

Description:
    Defines the BookList class which stores Book instances in a dictionary
    keyed by book_id. Provides methods to add, search (by title, author,
    publisher, or publication date), remove by title or book_id,
    count, and retrieve by book_id.
"""

from models.book import Book


class BookList:
    """Manages a collection of Book objects.

    Stores books in a dictionary keyed by book_id for efficient lookup.
    Provides search, removal, and counting operations.

    Attributes:
        books (dict): Dictionary mapping book_id (str) to Book objects.
    """

    def __init__(self):
        """Create a new empty BookList collection."""
        self.books = {}

    # ------------------------------------------------------------------
    # Add
    # ------------------------------------------------------------------

    def add_book(self, book):
        """Add a Book instance to the collection.

        Args:
            book (Book): The Book object to add.

        Raises:
            TypeError: If the argument is not a Book instance.
            ValueError: If a book with the same book_id already exists.
        """
        if not isinstance(book, Book):
            raise TypeError("Only Book instances can be added to BookList.")
        if book.book_id in self.books:
            raise ValueError(
                f"A book with ID '{book.book_id}' already exists in the collection."
            )
        self.books[book.book_id] = book

    # ------------------------------------------------------------------
    # Search methods (one per criterion)
    # ------------------------------------------------------------------

    def find_by_title(self, title):
        """Search the collection for books matching a title.

        The search is case-insensitive and matches partial titles.

        Args:
            title (str): The title (or partial title) to search for.

        Returns:
            list[Book]: List of matching Book objects (may be empty).

        Raises:
            ValueError: If the search term is empty.
        """
        if not title or not title.strip():
            raise ValueError("Search title cannot be empty.")
        term = title.strip().lower()
        return [
            book for book in self.books.values()
            if term in book.get_title().lower()
        ]

    def find_by_author(self, author):
        """Search the collection for books by a given author.

        The search is case-insensitive and matches partial names.

        Args:
            author (str): The author name (or partial) to search for.

        Returns:
            list[Book]: List of matching Book objects (may be empty).

        Raises:
            ValueError: If the search term is empty.
        """
        if not author or not author.strip():
            raise ValueError("Search author cannot be empty.")
        term = author.strip().lower()
        return [
            book for book in self.books.values()
            if term in book.get_author().lower()
        ]

    def find_by_publisher(self, publisher):
        """Search the collection for books by a given publisher.

        The search is case-insensitive and matches partial names.

        Args:
            publisher (str): The publisher name (or partial) to search for.

        Returns:
            list[Book]: List of matching Book objects (may be empty).

        Raises:
            ValueError: If the search term is empty.
        """
        if not publisher or not publisher.strip():
            raise ValueError("Search publisher cannot be empty.")
        term = publisher.strip().lower()
        return [
            book for book in self.books.values()
            if term in book.get_publisher().lower()
        ]

    def find_by_publication_date(self, date):
        """Search the collection for books by publication date.

        Matches the exact date string (DD/MM/YYYY).

        Args:
            date (str): The publication date to search for.

        Returns:
            list[Book]: List of matching Book objects (may be empty).

        Raises:
            ValueError: If the search term is empty.
        """
        if not date or not date.strip():
            raise ValueError("Search date cannot be empty.")
        term = date.strip()
        return [
            book for book in self.books.values()
            if book.get_publication_date() == term
        ]

    # ------------------------------------------------------------------
    # Remove
    # ------------------------------------------------------------------

    def remove_book_by_title(self, title):
        """Remove a book from the collection by its exact title.

        If multiple books share the same title, all are removed.

        Args:
            title (str): The exact title of the book to remove.

        Returns:
            list[Book]: List of Book objects that were removed.

        Raises:
            ValueError: If the title is empty or no book with that
                title is found.
        """
        if not title or not title.strip():
            raise ValueError("Title cannot be empty.")
        title_lower = title.strip().lower()

        to_remove = [
            book for book in self.books.values()
            if book.get_title().lower() == title_lower
        ]

        if not to_remove:
            raise ValueError(
                f"No book with title '{title.strip()}' found in the collection."
            )

        for book in to_remove:
            del self.books[book.book_id]

        return to_remove

    def remove_book_by_id(self, book_id):
        """Remove a single book from the collection by its book_id.

        Args:
            book_id (str): The unique identifier of the book to remove.

        Returns:
            Book: The Book object that was removed.

        Raises:
            ValueError: If no book with that ID is found.
        """
        if book_id not in self.books:
            raise ValueError(f"No book found with ID '{book_id}'.")
        return self.books.pop(book_id)

    # ------------------------------------------------------------------
    # Count & lookup
    # ------------------------------------------------------------------

    def total_books(self):
        """Return the total number of books in the collection.

        Returns:
            int: Number of Book objects stored.
        """
        return len(self.books)

    def get_by_book_id(self, book_id):
        """Retrieve a book by its unique book_id.

        Args:
            book_id (str): The book's unique identifier.

        Returns:
            Book: The matching Book object.

        Raises:
            ValueError: If no book with that ID is found.
        """
        if book_id not in self.books:
            raise ValueError(f"No book found with ID '{book_id}'.")
        return self.books[book_id]

    def get_all_books(self):
        """Return all books in the collection as a list.

        Returns:
            list[Book]: All Book objects in the collection.
        """
        return list(self.books.values())
