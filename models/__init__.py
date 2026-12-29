"""
Models package for the ABC Library system.

Contains the core data entity classes:
    - Book: Represents a title-level book in the library catalogue.
    - BookCopy: Represents a single physical copy of a book.
    - User: Base class for all system users.
    - Loan: Represents a book loan record.
    - Member: Library member (inherits User).
    - Staff: Staff base class (inherits User).
    - MakerLibrarian: Maker role (inherits Staff).
    - ChiefLibrarian: Checker role (inherits Staff).
    - Payment: Membership payment record — Phase 4.
    - Request: Maker/checker approval request — Phase 4.
"""

from models.book import Book
from models.book_copy import BookCopy
from models.user import User
from models.loan import Loan
from models.member import Member
from models.staff import Staff, MakerLibrarian, ChiefLibrarian
from models.payment import Payment
from models.request import Request
