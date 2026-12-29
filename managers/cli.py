"""
CLI - Command-line interface menus for the ABC Library system.

Author: Chiwama Michael Mwela

Description:
    Provides two role-based menu loops:
    - MakerMenu: day-to-day operations (register member, record payment,
      add/search books, borrow/return, request restricted actions).
    - CheckerMenu: approval operations (view/approve/reject requests,
      overdue report).
    Each menu option collects validated input, delegates to the
    appropriate manager, and persists changes to CSV via StorageManager.
"""

from datetime import datetime

from models.book import Book
from models.book_copy import BookCopy
from models.member import Member
from models.payment import Payment
from managers.storage_manager import StorageManager


# ======================================================================
# Helpers
# ======================================================================

DATE_FORMAT = "%d/%m/%Y"


def _today():
    """Return today's date as DD/MM/YYYY."""
    return datetime.now().strftime(DATE_FORMAT)


def _get_non_empty(prompt, allow_cancel=False):
    """Prompt repeatedly until a non-empty string is entered.

    Args:
        prompt (str): The input prompt to display.
        allow_cancel (bool): If True, an empty input returns None
            instead of re-prompting (used for first-prompt cancel).

    Returns:
        str: The stripped, non-empty input, or None if cancelled.
    """
    while True:
        value = input(prompt).strip()
        if value:
            return value
        if allow_cancel:
            return None
        print("  Input cannot be empty. Try again.")


def _get_positive_int(prompt):
    """Prompt repeatedly until a positive integer is entered.

    Args:
        prompt (str): The input prompt to display.

    Returns:
        int: The validated positive integer.
    """
    while True:
        value = input(prompt).strip()
        try:
            num = int(value)
            if num > 0:
                return num
            print("  Must be a positive integer. Try again.")
        except ValueError:
            print("  Invalid number. Try again.")


def _get_date(prompt):
    """Prompt repeatedly until a valid DD/MM/YYYY date is entered.

    Args:
        prompt (str): The input prompt to display.

    Returns:
        str: The validated date string.
    """
    while True:
        value = input(prompt).strip()
        try:
            datetime.strptime(value, DATE_FORMAT)
            return value
        except ValueError:
            print("  Invalid date format. Use DD/MM/YYYY. Try again.")


def _save_all(storage, book_list, user_list, loans_mgr, payments,
              request_queue, copy_list=None):
    """Persist all in-memory state to CSV files.

    Args:
        storage (StorageManager): The persistence layer.
        book_list (BookList): Book collection.
        user_list (UserList): User collection.
        loans_mgr (Loans): Loans manager.
        payments (list[Payment]): All payment records.
        request_queue (RequestQueue): Request queue.
        copy_list (CopyList, optional): Copy collection.
    """
    # Books
    book_rows = []
    for b in book_list.get_all_books():
        book_rows.append({
            "book_id": b.book_id,
            "title": b.get_title(),
            "author": b.get_author(),
            "year": str(b.get_year()),
            "publisher": b.get_publisher(),
            "publication_date": b.get_publication_date(),
        })
    storage.save_books(book_rows)

    # Copies
    if copy_list:
        copy_rows = []
        for c in copy_list.get_all_copies():
            copy_rows.append({
                "copy_id": c.copy_id,
                "book_id": c.book_id,
                "isbn": c.isbn,
                "status": c.status,
            })
        storage.save_copies(copy_rows)

    # Users
    user_rows = []
    for u in user_list.get_all_users():
        is_member = isinstance(u, Member)
        from models.staff import Staff as _Staff
        is_staff = isinstance(u, _Staff)
        user_rows.append({
            "username": u.get_username(),
            "user_type": "MEMBER" if is_member else ("STAFF" if is_staff else "USER"),
            "role": u.get_role() if is_staff else "",
            "firstname": u.get_firstname(),
            "surname": u.get_surname(),
            "house_number": u.house_number,
            "street_name": u.street_name,
            "postcode": u.postcode,
            "email": u.get_email(),
            "date_of_birth": u.get_date_of_birth(),
            "card_id": u.get_card_id() if is_member else "",
            "is_blacklisted": str(u.get_blacklist_status()) if is_member else "",
        })
    storage.save_users(user_rows)

    # Loans
    loan_rows = []
    for ln in loans_mgr.get_all_loans():
        loan_rows.append({
            "loan_id": ln.loan_id,
            "card_id": ln.card_id,
            "book_id": ln.book_id,
            "copy_id": ln.copy_id,
            "borrow_date": ln.borrow_date,
            "due_date": ln.due_date,
            "return_date": ln.return_date if ln.return_date else "",
            "status": ln.status,
            "extension_count": str(ln.extension_count),
            "penalty_amount": str(ln.penalty_amount),
        })
    storage.save_loans(loan_rows)

    # Payments
    pay_rows = []
    for p in payments:
        pay_rows.append({
            "payment_id": p.payment_id,
            "card_id": p.card_id,
            "amount": str(p.amount),
            "payment_date": p.payment_date,
            "membership_expiry": p.membership_expiry,
        })
    storage.save_payments(pay_rows)

    # Requests
    req_rows = []
    for r in request_queue.get_all_requests():
        req_rows.append({
            "request_id": r.request_id,
            "request_type": r.request_type,
            "created_by": r.created_by,
            "status": r.status,
            "created_at": r.created_at,
            "payload_json": r.get_payload_json(),
            "decision_by": r.decision_by if r.decision_by else "",
            "decision_at": r.decision_at if r.decision_at else "",
        })
    storage.save_requests(req_rows)


# ======================================================================
# Maker Menu
# ======================================================================

class MakerMenu:
    """Command-line menu for Maker (Librarian) operations.

    Provides options for member registration, payment recording,
    book management, borrowing/returning, and submitting restricted
    action requests for checker approval.

    Attributes:
        staff (Staff): The logged-in Maker staff member.
        storage (StorageManager): CSV persistence layer.
        book_list (BookList): Book collection.
        user_list (UserList): User collection.
        loans_mgr (Loans): Loan manager.
        payments (list): All Payment records.
        request_queue (RequestQueue): Request queue.
    """

    def __init__(self, staff, storage, book_list, user_list,
                 loans_mgr, payments, request_queue, copy_list):
        """Initialise the Maker menu with all system components."""
        self.staff = staff
        self.storage = storage
        self.book_list = book_list
        self.user_list = user_list
        self.loans_mgr = loans_mgr
        self.payments = payments
        self.request_queue = request_queue
        self.copy_list = copy_list

    def run(self):
        """Display the Maker menu and process user choices."""
        while True:
            print("\n" + "=" * 50)
            print("  MAKER MENU (Librarian)")
            print("=" * 50)
            print("  1. Register new member")
            print("  2. Record membership payment")
            print("  3. Add new book")
            print("  4. Search books")
            print("  5. Borrow book")
            print("  6. Return book")
            print("  7. View member details")
            print("  8. Edit member details")
            print("  9. Request: Delete member")
            print("  10. Request: Delete book")
            print("  11. Request: Loan extension")
            print("  12. Request: Unblacklist member")
            print("  13. View active loans for member")
            print("  14. Overdue report")
            print("  15. List all members")
            print("  0. Logout")
            print("-" * 50)

            choice = input("  Enter choice: ").strip()

            if choice == "1":
                self._register_member()
            elif choice == "2":
                self._record_payment()
            elif choice == "3":
                self._add_book()
            elif choice == "4":
                self._search_books()
            elif choice == "5":
                self._borrow_book()
            elif choice == "6":
                self._return_book()
            elif choice == "7":
                self._view_member()
            elif choice == "8":
                self._edit_member()
            elif choice == "9":
                self._request_delete_member()
            elif choice == "10":
                self._request_delete_book()
            elif choice == "11":
                self._request_extension()
            elif choice == "12":
                self._request_unblacklist()
            elif choice == "13":
                self._view_active_loans()
            elif choice == "14":
                self._overdue_report()
            elif choice == "15":
                self._list_all_members()
            elif choice == "0":
                print("  Logging out...")
                break
            else:
                print("  Invalid choice. Try again.")

    # ----- 1. Register member -----

    def _register_member(self):
        """Register a new library member."""
        print("\n  --- Register New Member ---")
        print("  (Press Enter on first prompt to cancel)")
        firstname = _get_non_empty("  First name: ", allow_cancel=True)
        if firstname is None:
            print("  Cancelled.")
            return
        surname = _get_non_empty("  Surname: ")
        house_number = _get_non_empty("  House number: ")
        street_name = _get_non_empty("  Street name: ")
        postcode = _get_non_empty("  Postcode: ")
        email = _get_non_empty("  Email: ")
        dob = _get_date("  Date of birth (DD/MM/YYYY): ")

        try:
            member = Member(
                firstname=firstname,
                surname=surname,
                house_number=house_number,
                street_name=street_name,
                postcode=postcode,
                email=email,
                date_of_birth=dob
            )
            self.user_list.add_user(member)
            _save_all(self.storage, self.book_list, self.user_list,
                      self.loans_mgr, self.payments, self.request_queue, self.copy_list)
            print(f"\n  Member registered successfully!")
            print(f"  Card ID: {member.get_card_id()}")
            print(f"  Name: {member.get_firstname()} {member.get_surname()}")
        except ValueError as e:
            print(f"\n  Error: {e}")

    # ----- 2. Record payment -----

    def _record_payment(self):
        """Record a membership payment for a member."""
        print("\n  --- Record Membership Payment ---")
        print("  (Press Enter to go back)")
        card_id = _get_non_empty("  Member card ID: ", allow_cancel=True)
        if card_id is None:
            print("  Cancelled.")
            return

        try:
            member = self.user_list.get_user_by_username(card_id)
            if not isinstance(member, Member):
                print("  That is not a member account.")
                return
        except ValueError:
            print(f"  No member found with card ID '{card_id}'.")
            return

        print(f"  Member: {member.get_firstname()} {member.get_surname()}")

        # Show current membership status
        today = _today()
        active = Payment.is_membership_active(self.payments, card_id, today)
        if active:
            expiry = Payment.get_latest_expiry(self.payments, card_id)
            print(f"  Current membership: ACTIVE (expires {expiry})")
        else:
            print("  Current membership: EXPIRED or NONE")

        amount = Payment.STANDARD_FEE
        confirm = input(
            f"  Record payment of £{amount:.2f} for today ({today})? (y/n): "
        ).strip().lower()

        if confirm != "y":
            print("  Payment cancelled.")
            return

        payment = Payment(
            card_id=card_id,
            amount=amount,
            payment_date=today
        )
        self.payments.append(payment)
        _save_all(self.storage, self.book_list, self.user_list,
                  self.loans_mgr, self.payments, self.request_queue, self.copy_list)
        print(f"\n  Payment recorded: {payment.payment_id}")
        print(f"  Membership valid until: {payment.membership_expiry}")

    # ----- 3. Add book -----

    def _add_book(self):
        """Add a new book to the catalogue."""
        print("\n  --- Add New Book ---")
        print("  (Press Enter on first prompt to cancel)")
        title = _get_non_empty("  Title: ", allow_cancel=True)
        if title is None:
            print("  Cancelled.")
            return
        author = _get_non_empty("  Author: ")
        year = _get_positive_int("  Year of publication: ")
        publisher = _get_non_empty("  Publisher: ")
        num_copies = _get_positive_int("  Number of copies: ")
        pub_date = _get_date("  Publication date (DD/MM/YYYY): ")
        isbn = input("  ISBN (optional, press Enter to skip): ").strip()

        try:
            book = Book(
                title=title,
                author=author,
                year=year,
                publisher=publisher,
                publication_date=pub_date,
            )
            self.book_list.add_book(book)

            # Create individual physical copies
            for _ in range(num_copies):
                copy = BookCopy(book_id=book.book_id, isbn=isbn)
                self.copy_list.add_copy(copy)

            _save_all(self.storage, self.book_list, self.user_list,
                      self.loans_mgr, self.payments, self.request_queue, self.copy_list)
            print(f"\n  Book added successfully!")
            print(f"  Book ID: {book.book_id}")
            print(f"  Title: {book.get_title()}")
            print(f"  Copies created: {num_copies}")
        except ValueError as e:
            print(f"\n  Error: {e}")

    # ----- 4. Search books -----

    def _search_books(self):
        """Search books by title, author, publisher, or publication date."""
        print("\n  --- Search Books ---")
        print("  1. Search by title")
        print("  2. Search by author")
        print("  3. Search by publisher")
        print("  4. Search by publication date")
        print("  5. View all books")
        print("  0. Back")

        choice = input("  Enter choice: ").strip()

        if choice == "0":
            return

        results = []

        try:
            if choice == "1":
                term = _get_non_empty("  Enter title: ")
                results = self.book_list.find_by_title(term)
            elif choice == "2":
                term = _get_non_empty("  Enter author: ")
                results = self.book_list.find_by_author(term)
            elif choice == "3":
                term = _get_non_empty("  Enter publisher: ")
                results = self.book_list.find_by_publisher(term)
            elif choice == "4":
                term = _get_date("  Enter publication date (DD/MM/YYYY): ")
                results = self.book_list.find_by_publication_date(term)
            elif choice == "5":
                results = self.book_list.get_all_books()
            else:
                print("  Invalid choice.")
                return
        except ValueError as e:
            print(f"\n  Error: {e}")
            return

        if not results:
            print("\n  No books found.")
        else:
            print(f"\n  {len(results)} book(s):\n")
            for book in results:
                total = self.copy_list.count_total(book.book_id)
                avail = self.copy_list.count_available(book.book_id)
                print(f"    [{book.book_id}] {book.get_title()}")
                print(f"      Author: {book.get_author()} | "
                      f"Publisher: {book.get_publisher()}")
                print(f"      Year: {book.get_year()} | "
                      f"Copies: {avail}/{total} available")
                print()

    # ----- 5. Borrow book -----

    def _borrow_book(self):
        """Process a book borrowing for a member."""
        print("\n  --- Borrow Book ---")
        print("  (Press Enter to go back)")
        card_id = _get_non_empty("  Member card ID: ", allow_cancel=True)
        if card_id is None:
            print("  Cancelled.")
            return

        try:
            member = self.user_list.get_user_by_username(card_id)
            if not isinstance(member, Member):
                print("  That is not a member account.")
                return
        except ValueError:
            print(f"  No member found with card ID '{card_id}'.")
            return

        book_id = _get_non_empty("  Book ID: ")

        try:
            book = self.book_list.get_by_book_id(book_id)
        except ValueError:
            print(f"  No book found with ID '{book_id}'.")
            return

        today = _today()
        is_active = Payment.is_membership_active(
            self.payments, card_id, today
        )

        try:
            loan = self.loans_mgr.borrow_book(
                member=member,
                book=book,
                borrow_date=today,
                copy_list=self.copy_list,
                is_membership_active=is_active
            )
            _save_all(self.storage, self.book_list, self.user_list,
                      self.loans_mgr, self.payments, self.request_queue, self.copy_list)
            print(f"\n  Book borrowed successfully!")
            print(f"  Loan ID: {loan.loan_id}")
            print(f"  Copy ID: {loan.copy_id}")
            print(f"  Book: {book.get_title()}")
            print(f"  Due date: {loan.due_date}")
        except ValueError as e:
            print(f"\n  Error: {e}")

    # ----- 6. Return book -----

    def _return_book(self):
        """Process a book return for a member."""
        print("\n  --- Return Book ---")
        print("  (Press Enter to go back)")
        card_id = _get_non_empty("  Member card ID: ", allow_cancel=True)
        if card_id is None:
            print("  Cancelled.")
            return

        try:
            member = self.user_list.get_user_by_username(card_id)
            if not isinstance(member, Member):
                print("  That is not a member account.")
                return
        except ValueError:
            print(f"  No member found with card ID '{card_id}'.")
            return

        # Show active loans for this member
        active = self.loans_mgr.get_active_loans_for_member(card_id)
        if not active:
            print("  This member has no active loans.")
            return

        print(f"\n  Active loans for {member.get_firstname()}:")
        for ln in active:
            try:
                bk = self.book_list.get_by_book_id(ln.book_id)
                title = bk.get_title()
            except ValueError:
                title = f"(Book ID: {ln.book_id})"
            print(f"    Loan: {ln.loan_id} | Copy: {ln.copy_id} | "
                  f"Book: {title} | Due: {ln.due_date}")

        loan_id = _get_non_empty("\n  Enter loan ID to return: ")

        try:
            loan = self.loans_mgr.get_loan_by_id(loan_id)
            book = self.book_list.get_by_book_id(loan.book_id)
        except ValueError as e:
            print(f"  Error: {e}")
            return

        today = _today()
        try:
            penalty, blacklisted = self.loans_mgr.return_book(
                member=member,
                book=book,
                loan_id=loan_id,
                return_date=today,
                copy_list=self.copy_list
            )
            _save_all(self.storage, self.book_list, self.user_list,
                      self.loans_mgr, self.payments, self.request_queue, self.copy_list)
            print(f"\n  Book '{book.get_title()}' returned successfully!")
            if penalty > 0:
                print(f"  Penalty: £{penalty:.2f}")
            if blacklisted:
                print(f"  WARNING: Member has been auto-blacklisted "
                      f"(overdue > 7 days).")
        except ValueError as e:
            print(f"\n  Error: {e}")

    # ----- 7. View member -----

    def _view_member(self):
        """Display details for a specific member."""
        print("\n  --- View Member Details ---")
        print("  (Press Enter to go back)")
        card_id = _get_non_empty("  Member card ID: ", allow_cancel=True)
        if card_id is None:
            print("  Cancelled.")
            return

        try:
            member = self.user_list.get_user_by_username(card_id)
            if not isinstance(member, Member):
                print("  That is not a member account.")
                return
        except ValueError:
            print(f"  No member found with card ID '{card_id}'.")
            return

        today = _today()
        active = Payment.is_membership_active(
            self.payments, card_id, today
        )
        expiry = Payment.get_latest_expiry(self.payments, card_id)
        active_loans = self.loans_mgr.count_active_loans(card_id)

        print(f"\n  Card ID:      {member.get_card_id()}")
        print(f"  Name:         {member.get_firstname()} "
              f"{member.get_surname()}")
        print(f"  Email:        {member.get_email()}")
        print(f"  DOB:          {member.get_date_of_birth()}")
        print(f"  Address:      {member.house_number} "
              f"{member.street_name}, {member.postcode}")
        print(f"  Blacklisted:  {'Yes' if member.get_blacklist_status() else 'No'}")
        print(f"  Membership:   {'ACTIVE' if active else 'EXPIRED/NONE'}"
              + (f" (expires {expiry})" if expiry else ""))
        print(f"  Active loans: {active_loans}")

    # ----- 8. Edit member -----

    def _edit_member(self):
        """Edit a member's personal details."""
        print("\n  --- Edit Member Details ---")
        print("  (Press Enter to go back)")
        card_id = _get_non_empty("  Member card ID: ", allow_cancel=True)
        if card_id is None:
            print("  Cancelled.")
            return

        try:
            member = self.user_list.get_user_by_username(card_id)
            if not isinstance(member, Member):
                print("  That is not a member account.")
                return
        except ValueError:
            print(f"  No member found with card ID '{card_id}'.")
            return

        print(f"  Current: {member.get_firstname()} {member.get_surname()}")
        print("  1. Edit first name")
        print("  2. Edit surname")
        print("  3. Edit email")
        print("  4. Edit date of birth")
        print("  0. Cancel")

        choice = input("  Enter choice: ").strip()

        try:
            if choice == "1":
                new_val = _get_non_empty("  New first name: ")
                member.edit_firstname(new_val)
            elif choice == "2":
                new_val = _get_non_empty("  New surname: ")
                member.edit_surname(new_val)
            elif choice == "3":
                new_val = _get_non_empty("  New email: ")
                member.edit_email(new_val)
            elif choice == "4":
                new_val = _get_date("  New DOB (DD/MM/YYYY): ")
                member.edit_date_of_birth(new_val)
            elif choice == "0":
                return
            else:
                print("  Invalid choice.")
                return

            _save_all(self.storage, self.book_list, self.user_list,
                      self.loans_mgr, self.payments, self.request_queue, self.copy_list)
            print("  Member details updated successfully.")
        except ValueError as e:
            print(f"\n  Error: {e}")

    # ----- 9. Request delete member -----

    def _request_delete_member(self):
        """Submit a request to delete a member (requires checker approval)."""
        print("\n  --- Request: Delete Member ---")
        print("  (Press Enter to go back)")
        card_id = _get_non_empty("  Member card ID to delete: ", allow_cancel=True)
        if card_id is None:
            print("  Cancelled.")
            return

        try:
            member = self.user_list.get_user_by_username(card_id)
            if not isinstance(member, Member):
                print("  That is not a member account.")
                return
        except ValueError:
            print(f"  No member found with card ID '{card_id}'.")
            return

        # Check for active loans
        active_count = self.loans_mgr.count_active_loans(card_id)
        if active_count > 0:
            print(f"  WARNING: This member has {active_count} active loan(s).")
            print("  Return all books before requesting deletion.")
            return

        print(f"  Member: {member.get_firstname()} {member.get_surname()}")
        confirm = input("  Submit deletion request? (y/n): ").strip().lower()
        if confirm != "y":
            print("  Request cancelled.")
            return

        req = self.request_queue.submit_delete_member(
            maker_username=self.staff.get_username(),
            card_id=card_id,
            created_at=_today()
        )
        _save_all(self.storage, self.book_list, self.user_list,
                  self.loans_mgr, self.payments, self.request_queue, self.copy_list)
        print(f"\n  Request submitted: {req.request_id}")
        print("  Awaiting checker approval.")

    # ----- 10. Request delete book -----

    def _request_delete_book(self):
        """Submit a request to delete a book (requires checker approval)."""
        print("\n  --- Request: Delete Book ---")
        print("  (Press Enter to go back)")
        book_id = _get_non_empty("  Book ID to delete: ", allow_cancel=True)
        if book_id is None:
            print("  Cancelled.")
            return

        try:
            book = self.book_list.get_by_book_id(book_id)
        except ValueError:
            print(f"  No book found with ID '{book_id}'.")
            return

        # Check for active loans
        active_dates = self.loans_mgr.get_expected_return_dates(book_id)
        if active_dates:
            print(f"  WARNING: This book has {len(active_dates)} active loan(s).")
            print("  Return all copies before requesting deletion.")
            return

        print(f"  Book: {book.get_title()} by {book.get_author()}")
        confirm = input("  Submit deletion request? (y/n): ").strip().lower()
        if confirm != "y":
            print("  Request cancelled.")
            return

        req = self.request_queue.submit_delete_book(
            maker_username=self.staff.get_username(),
            book_id=book_id,
            book_title=book.get_title(),
            created_at=_today()
        )
        _save_all(self.storage, self.book_list, self.user_list,
                  self.loans_mgr, self.payments, self.request_queue, self.copy_list)
        print(f"\n  Request submitted: {req.request_id}")
        print("  Awaiting checker approval.")

    # ----- 11. Request extension -----

    def _request_extension(self):
        """Submit a request to extend a loan (requires checker approval)."""
        print("\n  --- Request: Loan Extension ---")
        print("  (Press Enter to go back)")
        card_id = _get_non_empty("  Member card ID: ", allow_cancel=True)
        if card_id is None:
            print("  Cancelled.")
            return

        try:
            member = self.user_list.get_user_by_username(card_id)
            if not isinstance(member, Member):
                print("  That is not a member account.")
                return
        except ValueError:
            print(f"  No member found with card ID '{card_id}'.")
            return

        active = self.loans_mgr.get_active_loans_for_member(card_id)
        if not active:
            print("  This member has no active loans.")
            return

        print(f"\n  Active loans for {member.get_firstname()}:")
        for ln in active:
            try:
                bk = self.book_list.get_by_book_id(ln.book_id)
                title = bk.get_title()
            except ValueError:
                title = f"(Book ID: {ln.book_id})"
            print(f"    Loan: {ln.loan_id} | Book: {title} | "
                  f"Due: {ln.due_date} | Extensions: {ln.extension_count}")

        loan_id = _get_non_empty("\n  Enter loan ID to extend: ")

        try:
            can_ext = self.loans_mgr.request_extension(loan_id)
            if not can_ext:
                print("  This loan cannot be extended (max 21 days reached).")
                return
        except ValueError as e:
            print(f"  Error: {e}")
            return

        loan = self.loans_mgr.get_loan_by_id(loan_id)
        req = self.request_queue.submit_extension(
            maker_username=self.staff.get_username(),
            loan_id=loan_id,
            card_id=card_id,
            book_id=loan.book_id,
            created_at=_today()
        )
        _save_all(self.storage, self.book_list, self.user_list,
                  self.loans_mgr, self.payments, self.request_queue, self.copy_list)
        print(f"\n  Extension request submitted: {req.request_id}")
        print("  Awaiting checker approval.")

    # ----- 12. Request unblacklist -----

    def _request_unblacklist(self):
        """Submit a request to unblacklist a member (requires checker approval)."""
        print("\n  --- Request: Unblacklist Member ---")
        print("  (Press Enter to go back)")
        card_id = _get_non_empty("  Member card ID: ", allow_cancel=True)
        if card_id is None:
            print("  Cancelled.")
            return

        try:
            member = self.user_list.get_user_by_username(card_id)
            if not isinstance(member, Member):
                print("  That is not a member account.")
                return
        except ValueError:
            print(f"  No member found with card ID '{card_id}'.")
            return

        if not member.get_blacklist_status():
            print("  This member is not blacklisted.")
            return

        print(f"  Member: {member.get_firstname()} {member.get_surname()} "
              f"[BLACKLISTED]")
        confirm = input("  Submit unblacklist request? (y/n): ").strip().lower()
        if confirm != "y":
            print("  Request cancelled.")
            return

        req = self.request_queue.submit_unblacklist(
            maker_username=self.staff.get_username(),
            card_id=card_id,
            created_at=_today()
        )
        _save_all(self.storage, self.book_list, self.user_list,
                  self.loans_mgr, self.payments, self.request_queue, self.copy_list)
        print(f"\n  Request submitted: {req.request_id}")
        print("  Awaiting checker approval.")

    # ----- 13. View active loans -----

    def _view_active_loans(self):
        """Display all active loans for a specific member."""
        print("\n  --- Active Loans ---")
        print("  (Press Enter to go back)")
        card_id = _get_non_empty("  Member card ID: ", allow_cancel=True)
        if card_id is None:
            print("  Cancelled.")
            return

        try:
            member = self.user_list.get_user_by_username(card_id)
            if not isinstance(member, Member):
                print("  That is not a member account.")
                return
        except ValueError:
            print(f"  No member found with card ID '{card_id}'.")
            return

        active = self.loans_mgr.get_active_loans_for_member(card_id)
        if not active:
            print(f"  {member.get_firstname()} has no active loans.")
            return

        print(f"\n  Active loans for {member.get_firstname()} "
              f"{member.get_surname()}:\n")
        for ln in active:
            try:
                bk = self.book_list.get_by_book_id(ln.book_id)
                title = bk.get_title()
            except ValueError:
                title = f"(Book ID: {ln.book_id})"
            overdue = ln.is_overdue(_today())
            status = "OVERDUE" if overdue else "OK"
            print(f"    Loan: {ln.loan_id} | Copy: {ln.copy_id}")
            print(f"      Book: {title}")
            print(f"      Due: {ln.due_date} | Status: {status}")
            print(f"      Extensions: {ln.extension_count}")
            print()

    # ----- 14. Overdue report -----

    def _overdue_report(self):
        """Display the overdue books report."""
        print("\n  --- Overdue Report ---")
        today = _today()
        self.loans_mgr.print_overdue_report(
            as_of_date=today,
            user_list=self.user_list,
            book_list=self.book_list
        )

    # ----- 15. List all members -----

    def _list_all_members(self):
        """Display a summary of all registered members."""
        members = self.user_list.get_all_members()
        if not members:
            print("\n  No members registered.")
            return

        today = _today()
        print(f"\n  All Members ({len(members)}):\n")
        for m in members:
            active = Payment.is_membership_active(
                self.payments, m.get_card_id(), today
            )
            bl = "BLACKLISTED" if m.get_blacklist_status() else "OK"
            ms = "ACTIVE" if active else "EXPIRED/NONE"
            print(f"    {m.get_card_id()} | "
                  f"{m.get_firstname()} {m.get_surname()} | "
                  f"Status: {bl} | Membership: {ms}")
        print()


# ======================================================================
# Checker Menu
# ======================================================================

class CheckerMenu:
    """Command-line menu for Checker (Chief Librarian) operations.

    Provides options for reviewing, approving, and rejecting
    pending requests, viewing overdue reports, and managing
    member blacklist status.

    Attributes:
        staff (Staff): The logged-in Checker staff member.
        storage (StorageManager): CSV persistence layer.
        book_list (BookList): Book collection.
        user_list (UserList): User collection.
        loans_mgr (Loans): Loan manager.
        payments (list): All Payment records.
        request_queue (RequestQueue): Request queue.
    """

    def __init__(self, staff, storage, book_list, user_list,
                 loans_mgr, payments, request_queue, copy_list):
        """Initialise the Checker menu with all system components."""
        self.staff = staff
        self.storage = storage
        self.book_list = book_list
        self.user_list = user_list
        self.loans_mgr = loans_mgr
        self.payments = payments
        self.request_queue = request_queue
        self.copy_list = copy_list

    def run(self):
        """Display the Checker menu and process user choices."""
        while True:
            print("\n" + "=" * 50)
            print("  CHECKER MENU (Chief Librarian)")
            print("=" * 50)
            print("  1. View pending requests")
            print("  2. Approve a request")
            print("  3. Reject a request")
            print("  4. Overdue report")
            print("  5. View all requests")
            print("  6. View member details")
            print("  7. List all members")
            print("  0. Logout")
            print("-" * 50)

            choice = input("  Enter choice: ").strip()

            if choice == "1":
                self._view_pending()
            elif choice == "2":
                self._approve_request()
            elif choice == "3":
                self._reject_request()
            elif choice == "4":
                self._overdue_report()
            elif choice == "5":
                self._view_all_requests()
            elif choice == "6":
                self._view_member()
            elif choice == "7":
                self._list_all_members()
            elif choice == "0":
                print("  Logging out...")
                break
            else:
                print("  Invalid choice. Try again.")

    # ----- 1. View pending -----

    def _view_pending(self):
        """Display all pending requests awaiting review."""
        pending = self.request_queue.get_pending_requests()
        if not pending:
            print("\n  No pending requests.")
            return

        print(f"\n  Pending Requests ({len(pending)}):\n")
        for req in pending:
            print(f"    [{req.request_id}] {req.request_type}")
            print(f"      Submitted by: {req.created_by} on {req.created_at}")
            print(f"      Details: {req.get_payload_json()}")
            print()

    # ----- 2. Approve -----

    def _approve_request(self):
        """Approve a pending request and execute the action."""
        pending = self.request_queue.get_pending_requests()
        if not pending:
            print("\n  No pending requests to approve.")
            return

        print(f"\n  Pending Requests ({len(pending)}):")
        for req in pending:
            print(f"    [{req.request_id}] {req.request_type} "
                  f"by {req.created_by}")

        request_id = _get_non_empty("\n  Enter request ID to approve: ")

        try:
            req = self.request_queue.get_request_by_id(request_id)
            if not req.is_pending():
                print(f"  Request '{request_id}' is already {req.status}.")
                return
        except ValueError:
            print(f"  No request found with ID '{request_id}'.")
            return

        print(f"\n  Request: {req.request_type}")
        print(f"  Details: {req.get_payload_json()}")
        confirm = input("  Confirm approval? (y/n): ").strip().lower()
        if confirm != "y":
            print("  Approval cancelled.")
            return

        try:
            success, msg = self.request_queue.approve_request(
                request_id=request_id,
                checker_username=self.staff.get_username(),
                decision_at=_today(),
                book_list=self.book_list,
                user_list=self.user_list,
                loans_mgr=self.loans_mgr,
                copy_list=self.copy_list
            )
            _save_all(self.storage, self.book_list, self.user_list,
                      self.loans_mgr, self.payments, self.request_queue, self.copy_list)
            if success:
                print(f"\n  APPROVED: {msg}")
            else:
                print(f"\n  Not approved: {msg}")
                print("  The request is still pending.")
        except ValueError as e:
            print(f"\n  Error: {e}")

    # ----- 3. Reject -----

    def _reject_request(self):
        """Reject a pending request."""
        pending = self.request_queue.get_pending_requests()
        if not pending:
            print("\n  No pending requests to reject.")
            return

        print(f"\n  Pending Requests ({len(pending)}):")
        for req in pending:
            print(f"    [{req.request_id}] {req.request_type} "
                  f"by {req.created_by}")

        request_id = _get_non_empty("\n  Enter request ID to reject: ")

        try:
            req = self.request_queue.get_request_by_id(request_id)
            if not req.is_pending():
                print(f"  Request '{request_id}' is already {req.status}.")
                return
        except ValueError:
            print(f"  No request found with ID '{request_id}'.")
            return

        confirm = input("  Confirm rejection? (y/n): ").strip().lower()
        if confirm != "y":
            print("  Rejection cancelled.")
            return

        try:
            msg = self.request_queue.reject_request(
                request_id=request_id,
                checker_username=self.staff.get_username(),
                decision_at=_today()
            )
            _save_all(self.storage, self.book_list, self.user_list,
                      self.loans_mgr, self.payments, self.request_queue, self.copy_list)
            print(f"\n  {msg}")
        except ValueError as e:
            print(f"\n  Error: {e}")

    # ----- 4. Overdue report -----

    def _overdue_report(self):
        """Display the overdue books report."""
        print("\n  --- Overdue Report ---")
        today = _today()
        self.loans_mgr.print_overdue_report(
            as_of_date=today,
            user_list=self.user_list,
            book_list=self.book_list
        )

    # ----- 5. View all requests -----

    def _view_all_requests(self):
        """Display all requests (pending, approved, rejected)."""
        all_reqs = self.request_queue.get_all_requests()
        if not all_reqs:
            print("\n  No requests in the system.")
            return

        print(f"\n  All Requests ({len(all_reqs)}):\n")
        for req in all_reqs:
            decided = ""
            if req.decision_by:
                decided = (f" | Decided by: {req.decision_by} "
                           f"on {req.decision_at}")
            print(f"    [{req.request_id}] {req.request_type} | "
                  f"Status: {req.status}")
            print(f"      By: {req.created_by} on {req.created_at}"
                  f"{decided}")
            print(f"      Details: {req.get_payload_json()}")
            print()

    # ----- 6. View member -----

    def _view_member(self):
        """Display details for a specific member."""
        print("\n  --- View Member Details ---")
        print("  (Press Enter to go back)")
        card_id = _get_non_empty("  Member card ID: ", allow_cancel=True)
        if card_id is None:
            print("  Cancelled.")
            return

        try:
            member = self.user_list.get_user_by_username(card_id)
            if not isinstance(member, Member):
                print("  That is not a member account.")
                return
        except ValueError:
            print(f"  No member found with card ID '{card_id}'.")
            return

        today = _today()
        active = Payment.is_membership_active(
            self.payments, card_id, today
        )
        expiry = Payment.get_latest_expiry(self.payments, card_id)
        active_loans = self.loans_mgr.count_active_loans(card_id)

        print(f"\n  Card ID:      {member.get_card_id()}")
        print(f"  Name:         {member.get_firstname()} "
              f"{member.get_surname()}")
        print(f"  Email:        {member.get_email()}")
        print(f"  DOB:          {member.get_date_of_birth()}")
        print(f"  Address:      {member.house_number} "
              f"{member.street_name}, {member.postcode}")
        print(f"  Blacklisted:  {'Yes' if member.get_blacklist_status() else 'No'}")
        print(f"  Membership:   {'ACTIVE' if active else 'EXPIRED/NONE'}"
              + (f" (expires {expiry})" if expiry else ""))
        print(f"  Active loans: {active_loans}")

    # ----- 7. List all members -----

    def _list_all_members(self):
        """Display a summary of all registered members."""
        members = self.user_list.get_all_members()
        if not members:
            print("\n  No members registered.")
            return

        today = _today()
        print(f"\n  All Members ({len(members)}):\n")
        for m in members:
            active = Payment.is_membership_active(
                self.payments, m.get_card_id(), today
            )
            bl = "BLACKLISTED" if m.get_blacklist_status() else "OK"
            ms = "ACTIVE" if active else "EXPIRED/NONE"
            print(f"    {m.get_card_id()} | "
                  f"{m.get_firstname()} {m.get_surname()} | "
                  f"Status: {bl} | Membership: {ms}")
        print()
