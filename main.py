"""
main.py - Entry point for the ABC Library Record System.

Author: Chiwama Michael Mwela

Description:
    Initialises all system components, loads persisted data from CSV
    files, runs the staff login and role-based menu loop, and handles
    graceful shutdown via Ctrl+C.

Usage:
    python main.py
"""

from models.book import Book
from models.book_copy import BookCopy
from models.member import Member
from models.staff import MakerLibrarian, ChiefLibrarian
from models.loan import Loan
from models.payment import Payment
from models.request import Request

from managers.storage_manager import StorageManager
from managers.booklist import BookList
from managers.copylist import CopyList
from managers.userlist import UserList
from managers.loans import Loans
from managers.request_queue import RequestQueue
from managers.auth import login
from managers.cli import MakerMenu, CheckerMenu


def load_data(storage):
    """Load all CSV data and reconstruct live Python objects.

    Args:
        storage (StorageManager): The initialised persistence layer.

    Returns:
        tuple: (book_list, copy_list, user_list, loans_mgr, payments,
                request_queue)
    """
    # ---- Books ----
    book_list = BookList()
    for row in storage.load_books():
        book = Book(
            title=row["title"],
            author=row["author"],
            year=int(row["year"]),
            publisher=row["publisher"],
            publication_date=row["publication_date"],
            book_id=row["book_id"],
        )
        book_list.add_book(book)

    # ---- Copies ----
    copy_list = CopyList()
    for row in storage.load_copies():
        copy = BookCopy(
            book_id=row["book_id"],
            isbn=row.get("isbn", ""),
            copy_id=row["copy_id"],
            status=row.get("status", "AVAILABLE"),
        )
        copy_list.add_copy(copy)

    # ---- Users ----
    user_list = UserList()
    for row in storage.load_users():
        user_type = row.get("user_type", "").strip().upper()

        if user_type == "MEMBER":
            user = Member(
                firstname=row["firstname"],
                surname=row["surname"],
                house_number=row["house_number"],
                street_name=row["street_name"],
                postcode=row["postcode"],
                email=row["email"],
                date_of_birth=row["date_of_birth"],
                card_id=row["card_id"],
                is_blacklisted=row.get("is_blacklisted", "False"),
            )
        elif user_type == "STAFF":
            role = row.get("role", "").strip().upper()
            if role == "MAKER":
                user = MakerLibrarian(
                    username=row["username"],
                    firstname=row["firstname"],
                    surname=row["surname"],
                    email=row["email"],
                    date_of_birth=row["date_of_birth"],
                    house_number=row.get("house_number", ""),
                    street_name=row.get("street_name", ""),
                    postcode=row.get("postcode", ""),
                )
            elif role == "CHECKER":
                user = ChiefLibrarian(
                    username=row["username"],
                    firstname=row["firstname"],
                    surname=row["surname"],
                    email=row["email"],
                    date_of_birth=row["date_of_birth"],
                    house_number=row.get("house_number", ""),
                    street_name=row.get("street_name", ""),
                    postcode=row.get("postcode", ""),
                )
            else:
                continue  # skip unknown roles
        else:
            continue  # skip unknown user types

        user_list.add_user(user)

    # ---- Loans ----
    loans_mgr = Loans()
    for row in storage.load_loans():
        loan = Loan(
            card_id=row["card_id"],
            book_id=row["book_id"],
            borrow_date=row["borrow_date"],
            due_date=row["due_date"],
            loan_id=row["loan_id"],
            return_date=row["return_date"] if row["return_date"] else None,
            status=row["status"],
            extension_count=int(row["extension_count"]),
            penalty_amount=float(row["penalty_amount"]),
            copy_id=row.get("copy_id", ""),
        )
        loans_mgr.add_loan(loan)

    # ---- Payments ----
    payments = []
    for row in storage.load_payments():
        payment = Payment(
            card_id=row["card_id"],
            amount=float(row["amount"]),
            payment_date=row["payment_date"],
            membership_expiry=row["membership_expiry"],
            payment_id=row["payment_id"],
        )
        payments.append(payment)

    # ---- Requests ----
    request_queue = RequestQueue()
    for row in storage.load_requests():
        req = Request(
            request_type=row["request_type"],
            created_by=row["created_by"],
            payload=row.get("payload_json", "{}"),
            created_at=row["created_at"],
            request_id=row["request_id"],
            status=row["status"],
            decision_by=row.get("decision_by", ""),
            decision_at=row.get("decision_at", ""),
        )
        request_queue.add_request(req)

    return book_list, copy_list, user_list, loans_mgr, payments, request_queue


def main():
    """Main entry point: bootstrap, login, and run menu loop."""
    print("\n" + "=" * 58)
    print("       ABC LIBRARY RECORD SYSTEM")
    print("       Staff console")
    print("=" * 58)

    # Initialise persistence
    storage = StorageManager()
    storage.ensure_files_exist()

    # Load all data from CSV
    book_list, copy_list, user_list, loans_mgr, payments, request_queue = \
        load_data(storage)

    print(f"\n  Data loaded: {book_list.total_books()} books, "
          f"{len(copy_list.get_all_copies())} copies, "
          f"{user_list.count_users()} users, "
          f"{len(loans_mgr.get_all_loans())} loans, "
          f"{len(payments)} payments, "
          f"{len(request_queue.get_all_requests())} requests")

    # Main loop: login → menu → logout → repeat
    try:
        while True:
            staff = login(user_list)

            if staff.is_maker():
                menu = MakerMenu(
                    staff=staff,
                    storage=storage,
                    book_list=book_list,
                    user_list=user_list,
                    loans_mgr=loans_mgr,
                    payments=payments,
                    request_queue=request_queue,
                    copy_list=copy_list
                )
            elif staff.is_checker():
                menu = CheckerMenu(
                    staff=staff,
                    storage=storage,
                    book_list=book_list,
                    user_list=user_list,
                    loans_mgr=loans_mgr,
                    payments=payments,
                    request_queue=request_queue,
                    copy_list=copy_list
                )
            else:
                print("  Unknown staff role. Please contact admin.")
                continue

            menu.run()

    except KeyboardInterrupt:
        print("\n\n  System interrupted. Goodbye!")


if __name__ == "__main__":
    main()
