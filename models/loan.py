"""
Loan - Represents a single book loan record in the ABC Library system.

Author: Chiwama Michael Mwela

Description:
    Defines the Loan class which tracks the lending of a book to a
    member, including borrow date, due date, return date, extension
    tracking, overdue status, and penalty calculation.
"""

import uuid
from datetime import datetime, timedelta


class Loan:
    """Represents a single loan of a book to a library member.

    Tracks the lifecycle of a book loan from borrowing through to
    return, including extensions, overdue detection, and penalties.

    Attributes:
        loan_id (str): Randomly generated unique identifier.
        card_id (str): The borrowing member's card ID.
        book_id (str): The borrowed book's ID.
        copy_id (str): The specific physical copy's ID.
        borrow_date (str): Date the book was borrowed (DD/MM/YYYY).
        due_date (str): Date the book is due for return (DD/MM/YYYY).
        return_date (str or None): Date the book was returned, or None.
        status (str): 'ACTIVE' or 'RETURNED'.
        extension_count (int): Number of times the loan has been extended.
        penalty_amount (float): Accumulated penalty in GBP.
    """

    # Date format used throughout the system
    DATE_FORMAT = "%d/%m/%Y"

    # Default loan period in days
    DEFAULT_LOAN_DAYS = 7

    # Maximum total borrowing period in days (including extensions)
    MAX_TOTAL_DAYS = 21

    # Penalty rate per overdue day in GBP
    PENALTY_RATE = 10.0

    # Overdue days threshold for automatic blacklisting
    BLACKLIST_THRESHOLD = 7

    def __init__(self, card_id, book_id, borrow_date, due_date=None,
                 loan_id=None, return_date=None, status="ACTIVE",
                 extension_count=0, penalty_amount=0.0, copy_id=""):
        """Create a new Loan record.

        Args:
            card_id (str): Member's card ID.
            book_id (str): Book's unique ID.
            borrow_date (str): Borrow date (DD/MM/YYYY).
            due_date (str, optional): Due date. If None, calculated as
                borrow_date + 7 days.
            loan_id (str, optional): Pre-existing ID (for CSV loading).
                If None, a new ID is generated.
            return_date (str, optional): Return date if already returned.
            status (str, optional): Loan status. Defaults to 'ACTIVE'.
            extension_count (int, optional): Number of extensions granted.
            penalty_amount (float, optional): Accumulated penalty.
            copy_id (str, optional): The specific physical copy's ID.

        Raises:
            ValueError: If card_id or book_id is empty, or if
                borrow_date format is invalid.
        """
        if not card_id or not str(card_id).strip():
            raise ValueError("Card ID cannot be empty.")
        if not book_id or not str(book_id).strip():
            raise ValueError("Book ID cannot be empty.")

        self.loan_id = loan_id if loan_id else uuid.uuid4().hex[:8]
        self.card_id = str(card_id).strip()
        self.book_id = str(book_id).strip()
        self.copy_id = str(copy_id).strip() if copy_id else ""
        self.borrow_date = borrow_date.strip()
        self.extension_count = int(extension_count)
        self.penalty_amount = float(penalty_amount)
        self.status = status.strip().upper()
        self.return_date = return_date.strip() if return_date else None

        # Calculate due date if not provided
        if due_date:
            self.due_date = due_date.strip()
        else:
            borrow_dt = self._parse_date(self.borrow_date)
            due_dt = borrow_dt + timedelta(days=self.DEFAULT_LOAN_DAYS)
            self.due_date = due_dt.strftime(self.DATE_FORMAT)

    # ------------------------------------------------------------------
    # Date helper
    # ------------------------------------------------------------------

    def _parse_date(self, date_str):
        """Parse a date string in DD/MM/YYYY format.

        Args:
            date_str (str): The date string to parse.

        Returns:
            datetime: Parsed datetime object.

        Raises:
            ValueError: If the date string is not valid DD/MM/YYYY.
        """
        try:
            return datetime.strptime(date_str, self.DATE_FORMAT)
        except ValueError:
            raise ValueError(
                f"Invalid date format: '{date_str}'. "
                "Expected DD/MM/YYYY."
            )

    # ------------------------------------------------------------------
    # Core loan operations
    # ------------------------------------------------------------------

    def mark_returned(self, return_date):
        """Mark this loan as returned and compute any penalty.

        Args:
            return_date (str): The date the book was returned (DD/MM/YYYY).

        Raises:
            ValueError: If the loan is already returned or the date
                format is invalid.
        """
        if self.status == "RETURNED":
            raise ValueError("This loan has already been returned.")

        self._parse_date(return_date)  # validate format
        self.return_date = return_date.strip()
        self.status = "RETURNED"
        self.penalty_amount = self.compute_penalty(return_date)

    def is_overdue(self, as_of_date):
        """Check whether this loan is overdue as of a given date.

        Args:
            as_of_date (str): Date to check against (DD/MM/YYYY).

        Returns:
            bool: True if the loan is active and past its due date.
        """
        if self.status != "ACTIVE":
            return False
        as_of_dt = self._parse_date(as_of_date)
        due_dt = self._parse_date(self.due_date)
        return as_of_dt > due_dt

    def compute_penalty(self, as_of_date, rate_per_day=None):
        """Calculate the penalty amount based on overdue days.

        Penalty is £10 per day for every day past the due date.

        Args:
            as_of_date (str): The date to compute penalty up to
                (DD/MM/YYYY). Typically the return date.
            rate_per_day (float, optional): Override penalty rate.
                Defaults to PENALTY_RATE (£10).

        Returns:
            float: Penalty amount in GBP (0.0 if not overdue).
        """
        if rate_per_day is None:
            rate_per_day = self.PENALTY_RATE

        as_of_dt = self._parse_date(as_of_date)
        due_dt = self._parse_date(self.due_date)
        overdue_days = (as_of_dt - due_dt).days

        if overdue_days <= 0:
            return 0.0
        return overdue_days * rate_per_day

    def get_overdue_days(self, as_of_date):
        """Return the number of days this loan is overdue.

        Args:
            as_of_date (str): The date to check (DD/MM/YYYY).

        Returns:
            int: Number of overdue days (0 if not overdue).
        """
        as_of_dt = self._parse_date(as_of_date)
        due_dt = self._parse_date(self.due_date)
        overdue_days = (as_of_dt - due_dt).days
        return max(0, overdue_days)

    def should_blacklist(self, as_of_date):
        """Check if the member should be blacklisted due to this loan.

        A member is blacklisted if the book is returned more than 7 days
        past the due date.

        Args:
            as_of_date (str): The return date (DD/MM/YYYY).

        Returns:
            bool: True if overdue days exceed the blacklist threshold.
        """
        return self.get_overdue_days(as_of_date) > self.BLACKLIST_THRESHOLD

    # ------------------------------------------------------------------
    # Extension logic
    # ------------------------------------------------------------------

    def can_extend(self):
        """Check if this loan can be extended.

        Extension is allowed only if the total borrowing period would
        not exceed 21 days from the original borrow date.

        Returns:
            bool: True if extension is permitted.
        """
        if self.status != "ACTIVE":
            return False

        borrow_dt = self._parse_date(self.borrow_date)
        due_dt = self._parse_date(self.due_date)
        current_period = (due_dt - borrow_dt).days

        # Can extend only if adding another 7 days stays within limit
        return (current_period + self.DEFAULT_LOAN_DAYS) <= self.MAX_TOTAL_DAYS

    def apply_extension(self):
        """Extend the loan by another loan period (7 days).

        Updates the due_date and increments extension_count.

        Raises:
            ValueError: If the loan cannot be extended (would exceed
                the 21-day maximum).
        """
        if not self.can_extend():
            raise ValueError(
                "Cannot extend loan. Maximum borrowing period of "
                f"{self.MAX_TOTAL_DAYS} days would be exceeded."
            )
        due_dt = self._parse_date(self.due_date)
        new_due_dt = due_dt + timedelta(days=self.DEFAULT_LOAN_DAYS)
        self.due_date = new_due_dt.strftime(self.DATE_FORMAT)
        self.extension_count += 1

    def __str__(self):
        """Return a human-readable summary of the loan.

        Returns:
            str: Formatted loan information.
        """
        status_info = f"[{self.status}]"
        if self.return_date:
            status_info += f" returned {self.return_date}"
        return (
            f"Loan {self.loan_id}: Book {self.book_id} → "
            f"Member {self.card_id} | "
            f"Borrowed: {self.borrow_date} | Due: {self.due_date} "
            f"{status_info}"
        )
