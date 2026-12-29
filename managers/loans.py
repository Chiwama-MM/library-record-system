"""
Loans - Loan collection manager for the ABC Library system.

Author: Chiwama Michael Mwela

Description:
    Defines the Loans class which manages a collection of Loan objects.
    Implements business rules for borrowing (membership active, not
    blacklisted, max 3 active loans, copies available), returning
    (penalty calculation, auto-blacklist), counting active loans,
    overdue reporting, and extension logic.
"""

from models.loan import Loan


class Loans:
    """Manages a collection of Loan objects and enforces business rules.

    Stores loans in a dictionary keyed by loan_id. Coordinates with
    Book and Member objects to validate borrowing constraints and
    apply penalties on return.

    Attributes:
        loans (dict): Dictionary mapping loan_id (str) to Loan objects.
    """

    # Maximum number of active loans a member can hold
    MAX_ACTIVE_LOANS = 3

    def __init__(self):
        """Create a new empty Loans collection."""
        self.loans = {}

    # ------------------------------------------------------------------
    # Add (used internally and when loading from CSV)
    # ------------------------------------------------------------------

    def add_loan(self, loan):
        """Add a Loan instance to the collection.

        Args:
            loan (Loan): The Loan object to add.

        Raises:
            TypeError: If the argument is not a Loan instance.
        """
        if not isinstance(loan, Loan):
            raise TypeError("Only Loan instances can be added.")
        self.loans[loan.loan_id] = loan

    # ------------------------------------------------------------------
    # Borrow
    # ------------------------------------------------------------------

    def borrow_book(self, member, book, borrow_date, copy_list,
                    is_membership_active=True):
        """Create a new loan — assign a book copy to a member.

        Validates all business rules before creating the loan:
        1. Member must not be blacklisted.
        2. Membership must be active (checked via flag passed in).
        3. Member must have fewer than 3 active loans.
        4. Book must have available copies.

        On success, auto-assigns an available copy, creates a Loan,
        and adds the loan to the collection.

        Args:
            member (Member): The borrowing member.
            book (Book): The book to borrow.
            borrow_date (str): The borrow date (DD/MM/YYYY).
            copy_list (CopyList): The copy collection.
            is_membership_active (bool): Whether the member's membership
                is currently active. Defaults to True.

        Returns:
            Loan: The newly created Loan object.

        Raises:
            ValueError: If any business rule is violated.
        """
        # Rule 1: Not blacklisted
        if member.get_blacklist_status():
            raise ValueError(
                f"Member '{member.get_card_id()}' is blacklisted and "
                "cannot borrow books."
            )

        # Rule 2: Membership active
        if not is_membership_active:
            raise ValueError(
                f"Member '{member.get_card_id()}' does not have an active "
                "membership. Please record a payment first."
            )

        # Rule 3: Max active loans
        active_count = self.count_active_loans(member.get_card_id())
        if active_count >= self.MAX_ACTIVE_LOANS:
            raise ValueError(
                f"Member '{member.get_card_id()}' already has "
                f"{active_count} active loan(s). Maximum is "
                f"{self.MAX_ACTIVE_LOANS}."
            )

        # Rule 4: Available copies (via copy_list)
        if copy_list.count_available(book.book_id) <= 0:
            raise ValueError(
                f"No available copies of '{book.get_title()}' to loan."
            )

        # All checks passed — assign a copy and create the loan
        assigned_copy = copy_list.assign_available_copy(book.book_id)
        loan = Loan(
            card_id=member.get_card_id(),
            book_id=book.book_id,
            borrow_date=borrow_date,
            copy_id=assigned_copy.copy_id
        )
        self.loans[loan.loan_id] = loan
        return loan

    # ------------------------------------------------------------------
    # Return
    # ------------------------------------------------------------------

    def return_book(self, member, book, loan_id, return_date, copy_list):
        """Process a book return — close the loan and compute penalties.

        Marks the loan as returned, computes penalty if overdue,
        releases the physical copy back to available, and checks
        whether the member should be auto-blacklisted (overdue > 7 days).

        Args:
            member (Member): The returning member.
            book (Book): The book being returned.
            loan_id (str): The loan ID to close.
            return_date (str): The return date (DD/MM/YYYY).
            copy_list (CopyList): The copy collection.

        Returns:
            tuple: (penalty_amount: float, blacklisted: bool)
                - penalty_amount: GBP penalty (0.0 if on time).
                - blacklisted: True if the member was auto-blacklisted.

        Raises:
            ValueError: If the loan_id is invalid, already returned,
                or does not match the member/book.
        """
        if loan_id not in self.loans:
            raise ValueError(f"No loan found with ID '{loan_id}'.")

        loan = self.loans[loan_id]

        # Validate loan belongs to this member and book
        if loan.card_id != member.get_card_id():
            raise ValueError(
                f"Loan '{loan_id}' does not belong to member "
                f"'{member.get_card_id()}'."
            )
        if loan.book_id != book.book_id:
            raise ValueError(
                f"Loan '{loan_id}' is not for book '{book.book_id}'."
            )

        # Mark returned — this also computes the penalty internally
        loan.mark_returned(return_date)

        # Release the physical copy back to available
        if loan.copy_id:
            copy_list.release_copy(loan.copy_id)

        # Check auto-blacklist rule
        blacklisted = False
        if loan.should_blacklist(return_date):
            member.blacklist()
            blacklisted = True

        return loan.penalty_amount, blacklisted

    # ------------------------------------------------------------------
    # Counting
    # ------------------------------------------------------------------

    def count_active_loans(self, card_id):
        """Count the number of active (unreturned) loans for a member.

        Args:
            card_id (str): The member's card ID.

        Returns:
            int: Number of active loans.
        """
        return sum(
            1 for loan in self.loans.values()
            if loan.card_id == card_id and loan.status == "ACTIVE"
        )

    # ------------------------------------------------------------------
    # Overdue reporting
    # ------------------------------------------------------------------

    def get_overdue_loans(self, as_of_date):
        """Return all active loans that are overdue as of a given date.

        Args:
            as_of_date (str): The date to check (DD/MM/YYYY).

        Returns:
            list[Loan]: List of overdue Loan objects.
        """
        return [
            loan for loan in self.loans.values()
            if loan.is_overdue(as_of_date)
        ]

    def print_overdue_report(self, as_of_date, user_list, book_list):
        """Print a report of all overdue books with member details.

        Displays book title, due date, member card_id and firstname
        for each overdue loan, using the appropriate getter methods
        on User and Book.

        Args:
            as_of_date (str): The date to check (DD/MM/YYYY).
            user_list (UserList): The user collection to look up members.
            book_list (BookList): The book collection to look up titles.

        Returns:
            list[dict]: List of overdue report entries (also printed).
        """
        overdue = self.get_overdue_loans(as_of_date)

        if not overdue:
            print("\n  No overdue loans found.")
            return []

        print(f"\n  === Overdue Books Report (as of {as_of_date}) ===\n")
        report = []

        for loan in overdue:
            # Retrieve user details via User methods
            try:
                user = user_list.get_user_by_username(loan.card_id)
                username = user.get_username()
                firstname = user.get_firstname()
            except ValueError:
                username = loan.card_id
                firstname = "(unknown)"

            # Retrieve book title via Book methods
            try:
                book = book_list.get_by_book_id(loan.book_id)
                title = book.get_title()
            except ValueError:
                title = f"(Book ID: {loan.book_id})"

            overdue_days = loan.get_overdue_days(as_of_date)
            penalty = loan.compute_penalty(as_of_date)

            entry = {
                "loan_id": loan.loan_id,
                "book_title": title,
                "due_date": loan.due_date,
                "overdue_days": overdue_days,
                "penalty": penalty,
                "username": username,
                "firstname": firstname,
            }
            report.append(entry)

            print(
                f"  Book: {title}\n"
                f"    Due: {loan.due_date} | Overdue: {overdue_days} day(s)\n"
                f"    Penalty: £{penalty:.2f}\n"
                f"    Member: {username} ({firstname})\n"
            )

        print(f"  Total overdue loans: {len(report)}")
        return report

    # ------------------------------------------------------------------
    # Extension
    # ------------------------------------------------------------------

    def get_expected_return_dates(self, book_id):
        """Return the due dates of all active loans for a specific book.

        Useful for showing when copies might become available.

        Args:
            book_id (str): The book's unique ID.

        Returns:
            list[str]: Sorted list of due dates (DD/MM/YYYY).
        """
        dates = [
            loan.due_date for loan in self.loans.values()
            if loan.book_id == book_id and loan.status == "ACTIVE"
        ]
        return sorted(dates)

    def request_extension(self, loan_id):
        """Check whether a loan is eligible for extension.

        This method only validates — actual extension is applied by
        the checker via apply_extension().

        Args:
            loan_id (str): The loan ID to check.

        Returns:
            bool: True if the loan can be extended.

        Raises:
            ValueError: If the loan_id is invalid.
        """
        if loan_id not in self.loans:
            raise ValueError(f"No loan found with ID '{loan_id}'.")
        return self.loans[loan_id].can_extend()

    def apply_extension(self, loan_id):
        """Apply an extension to a loan (checker-approved).

        Extends the due date by 7 days, respecting the 21-day max.

        Args:
            loan_id (str): The loan ID to extend.

        Raises:
            ValueError: If the loan cannot be extended.
        """
        if loan_id not in self.loans:
            raise ValueError(f"No loan found with ID '{loan_id}'.")
        self.loans[loan_id].apply_extension()

    # ------------------------------------------------------------------
    # Lookup
    # ------------------------------------------------------------------

    def get_loan_by_id(self, loan_id):
        """Retrieve a loan by its unique loan_id.

        Args:
            loan_id (str): The loan's unique identifier.

        Returns:
            Loan: The matching Loan object.

        Raises:
            ValueError: If no loan with that ID is found.
        """
        if loan_id not in self.loans:
            raise ValueError(f"No loan found with ID '{loan_id}'.")
        return self.loans[loan_id]

    def get_active_loans_for_member(self, card_id):
        """Return all active loans for a specific member.

        Args:
            card_id (str): The member's card ID.

        Returns:
            list[Loan]: Active Loan objects for this member.
        """
        return [
            loan for loan in self.loans.values()
            if loan.card_id == card_id and loan.status == "ACTIVE"
        ]

    def get_all_loans(self):
        """Return all loans in the collection as a list.

        Returns:
            list[Loan]: All Loan objects in the collection.
        """
        return list(self.loans.values())
