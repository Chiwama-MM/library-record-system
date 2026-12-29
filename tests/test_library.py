"""Tests for loan rules, penalties, the maker/checker workflow and CSV persistence."""

import pytest

from main import load_data
from managers.booklist import BookList
from managers.cli import _save_all
from managers.copylist import CopyList
from managers.loans import Loans
from managers.request_queue import RequestQueue
from managers.storage_manager import StorageManager
from managers.userlist import UserList
from models.book import Book
from models.book_copy import BookCopy
from models.loan import Loan
from models.member import Member
from models.payment import Payment
from models.staff import ChiefLibrarian, MakerLibrarian


def make_member(card_id="MEM-TEST01"):
    return Member("Charlie", "Brown", "42", "Library Lane", "AB1 2CD",
                  "charlie@example.com", "01/06/1995", card_id=card_id)


@pytest.fixture
def library():
    """A small in-memory library: one title with two copies and one member."""
    book = Book("Clean Code", "Robert C. Martin", 2008, "Prentice Hall",
                "01/08/2008", book_id="b1")
    books = BookList()
    books.add_book(book)
    copies = CopyList()
    copies.add_copy(BookCopy("b1", "978-0132350884", copy_id="c1"))
    copies.add_copy(BookCopy("b1", "978-0132350884", copy_id="c2"))
    member = make_member()
    users = UserList()
    users.add_user(member)
    return book, books, copies, member, users, Loans()


# ---------------------------------------------------------------- loans

@pytest.mark.parametrize("returned, penalty, blacklisted", [
    ("08/01/2026", 0.0, False),   # returned on the due date
    ("11/01/2026", 30.0, False),  # 3 days late
    ("15/01/2026", 70.0, False),  # 7 days late: at the threshold, not over
    ("16/01/2026", 80.0, True),   # 8 days late: auto-blacklist
])
def test_return_penalty_and_blacklist(library, returned, penalty, blacklisted):
    book, _, copies, member, _, loans = library
    loan = loans.borrow_book(member, book, "01/01/2026", copies)
    assert loan.due_date == "08/01/2026"

    amount, was_blacklisted = loans.return_book(member, book, loan.loan_id,
                                                returned, copies)
    assert amount == penalty
    assert was_blacklisted is blacklisted
    assert member.get_blacklist_status() is blacklisted
    assert copies.get_by_copy_id(loan.copy_id).is_available()


def test_borrow_assigns_a_copy_until_none_left(library):
    book, _, copies, member, _, loans = library
    first = loans.borrow_book(member, book, "01/01/2026", copies)
    second = loans.borrow_book(member, book, "01/01/2026", copies)
    assert {first.copy_id, second.copy_id} == {"c1", "c2"}
    assert copies.count_available("b1") == 0
    with pytest.raises(ValueError, match="No available copies"):
        loans.borrow_book(member, book, "01/01/2026", copies)


def test_borrow_rules_blacklist_membership_and_loan_limit(library):
    book, _, copies, member, _, loans = library
    with pytest.raises(ValueError, match="active membership"):
        loans.borrow_book(member, book, "01/01/2026", copies,
                          is_membership_active=False)

    for i in range(Loans.MAX_ACTIVE_LOANS):
        loans.add_loan(Loan(member.get_card_id(), f"other{i}", "01/01/2026"))
    with pytest.raises(ValueError, match="Maximum is 3"):
        loans.borrow_book(member, book, "01/01/2026", copies)

    member.blacklist()
    with pytest.raises(ValueError, match="blacklisted"):
        loans.borrow_book(member, book, "01/01/2026", copies)


def test_extensions_cap_total_loan_at_21_days():
    loan = Loan("MEM-TEST01", "b1", "01/01/2026")
    loan.apply_extension()
    loan.apply_extension()
    assert loan.due_date == "22/01/2026"
    assert loan.extension_count == 2
    assert not loan.can_extend()
    with pytest.raises(ValueError):
        loan.apply_extension()


def test_membership_lasts_30_days():
    payments = [Payment("MEM-TEST01", 10.0, "01/03/2026")]
    assert payments[0].membership_expiry == "31/03/2026"
    assert Payment.is_membership_active(payments, "MEM-TEST01", "31/03/2026")
    assert not Payment.is_membership_active(payments, "MEM-TEST01", "01/04/2026")
    assert not Payment.is_membership_active(payments, "MEM-OTHER", "15/03/2026")


# ---------------------------------------------------------- maker/checker

def test_approved_extension_moves_due_date(library):
    book, _, copies, member, _, loans = library
    loan = loans.borrow_book(member, book, "01/01/2026", copies)
    queue = RequestQueue()
    req = queue.submit_extension("librarian1", loan.loan_id, "MEM-TEST01",
                                 "b1", "02/01/2026")
    assert queue.get_pending_requests() == [req]

    ok, _ = queue.approve_request(req.request_id, "admin1", "03/01/2026",
                                  loans_mgr=loans)
    assert ok
    assert req.is_approved() and req.decision_by == "admin1"
    assert loan.due_date == "15/01/2026"
    assert queue.get_pending_requests() == []


def test_rejected_request_changes_nothing_and_cannot_be_reapproved(library):
    _, _, _, member, users, _ = library
    member.blacklist()
    queue = RequestQueue()
    req = queue.submit_unblacklist("librarian1", "MEM-TEST01", "02/01/2026")

    queue.reject_request(req.request_id, "admin1", "03/01/2026")
    assert req.is_rejected()
    assert member.get_blacklist_status() is True
    with pytest.raises(ValueError, match="already REJECTED"):
        queue.approve_request(req.request_id, "admin1", "04/01/2026",
                              user_list=users)


def test_delete_member_blocked_while_loans_are_active(library):
    book, _, copies, member, users, loans = library
    loans.borrow_book(member, book, "01/01/2026", copies)
    queue = RequestQueue()
    req = queue.submit_delete_member("librarian1", "MEM-TEST01", "02/01/2026")

    ok, msg = queue.approve_request(req.request_id, "admin1", "03/01/2026",
                                    user_list=users, loans_mgr=loans)
    assert not ok
    assert "active loans" in msg
    assert users.get_user_by_username("MEM-TEST01") is member


def test_failed_precheck_leaves_request_pending_and_retryable(library):
    book, _, copies, member, users, loans = library
    loan = loans.borrow_book(member, book, "01/01/2026", copies)
    queue = RequestQueue()
    req = queue.submit_delete_member("librarian1", "MEM-TEST01", "02/01/2026")

    ok, _ = queue.approve_request(req.request_id, "admin1", "03/01/2026",
                                  user_list=users, loans_mgr=loans)
    assert not ok
    assert req.is_pending() and req.decision_by is None
    assert queue.get_pending_requests() == [req]

    # Once the book is back, the same request can be approved.
    loans.return_book(member, book, loan.loan_id, "05/01/2026", copies)
    ok, _ = queue.approve_request(req.request_id, "admin1", "06/01/2026",
                                  user_list=users, loans_mgr=loans)
    assert ok
    assert req.is_approved() and req.decision_at == "06/01/2026"
    with pytest.raises(ValueError):
        users.get_user_by_username("MEM-TEST01")


def test_delete_book_removes_only_that_edition(library):
    _, books, copies, _, _, loans = library
    books.add_book(Book("Clean Code", "Robert C. Martin", 2009,
                        "Pearson", "01/01/2009", book_id="b2"))
    copies.add_copy(BookCopy("b2", "978-0136083252", copy_id="c3"))
    queue = RequestQueue()
    req = queue.submit_delete_book("librarian1", "b1", "Clean Code",
                                   "02/01/2026")

    ok, _ = queue.approve_request(req.request_id, "admin1", "03/01/2026",
                                  book_list=books, loans_mgr=loans,
                                  copy_list=copies)
    assert ok
    assert [b.book_id for b in books.get_all_books()] == ["b2"]
    assert copies.count_total("b1") == 0
    assert copies.count_total("b2") == 1


# ------------------------------------------------------------ persistence

def test_csv_round_trip(tmp_path, library):
    book, books, copies, member, users, loans = library
    users.add_user(MakerLibrarian("librarian1", "Alice", "Smith",
                                  "alice@example.com", "15/03/1985"))
    users.add_user(ChiefLibrarian("admin1", "Bob", "Jones",
                                  "bob@example.com", "20/07/1980"))
    loan = loans.borrow_book(member, book, "01/01/2026", copies)
    member.blacklist()
    payments = [Payment("MEM-TEST01", 10.0, "01/01/2026")]
    queue = RequestQueue()
    req = queue.submit_extension("librarian1", loan.loan_id, "MEM-TEST01",
                                 "b1", "02/01/2026")

    storage = StorageManager(str(tmp_path))
    storage.ensure_files_exist()
    _save_all(storage, books, users, loans, payments, queue, copies)
    b2, c2, u2, l2, p2, q2 = load_data(storage)

    assert b2.get_by_book_id("b1").get_title() == "Clean Code"
    assert c2.count_total("b1") == 2 and c2.count_available("b1") == 1
    assert u2.get_user_by_username("MEM-TEST01").get_blacklist_status() is True
    assert u2.get_user_by_username("admin1").is_checker()
    restored = l2.get_loan_by_id(loan.loan_id)
    assert (restored.copy_id, restored.due_date, restored.status) == \
        (loan.copy_id, "08/01/2026", "ACTIVE")
    assert p2[0].membership_expiry == "31/01/2026"
    assert q2.get_request_by_id(req.request_id).payload == req.payload
