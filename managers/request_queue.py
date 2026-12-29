"""
RequestQueue - Manages maker/checker approval requests for the ABC Library system.

Author: Chiwama Michael Mwela

Description:
    Defines the RequestQueue class which stores Request objects and
    orchestrates the maker/checker workflow. Makers submit requests
    for restricted actions; Checkers review pending requests and
    approve or reject them. Approval triggers execution of the
    corresponding action (delete member, delete book, extend loan,
    unblacklist member).
"""

from models.request import Request


class RequestQueue:
    """Manages the queue of restricted action requests.

    Provides methods for Makers to submit requests and for Checkers
    to review, approve, or reject them. On approval, executes the
    action using the appropriate manager objects.

    Attributes:
        requests (dict): Dictionary mapping request_id to Request objects.
    """

    def __init__(self):
        """Create a new empty RequestQueue."""
        self.requests = {}

    # ------------------------------------------------------------------
    # Add (used internally and when loading from CSV)
    # ------------------------------------------------------------------

    def add_request(self, request):
        """Add a Request instance to the queue.

        Args:
            request (Request): The Request object to add.

        Raises:
            TypeError: If the argument is not a Request instance.
        """
        if not isinstance(request, Request):
            raise TypeError("Only Request instances can be added.")
        self.requests[request.request_id] = request

    # ------------------------------------------------------------------
    # Maker: submit requests
    # ------------------------------------------------------------------

    def submit_delete_member(self, maker_username, card_id, created_at):
        """Submit a request to delete a member (Maker action).

        Args:
            maker_username (str): The Maker's username.
            card_id (str): The member's card ID to delete.
            created_at (str): Date of request (DD/MM/YYYY).

        Returns:
            Request: The created request.
        """
        req = Request(
            request_type="DELETE_MEMBER",
            created_by=maker_username,
            payload={"card_id": card_id},
            created_at=created_at
        )
        self.requests[req.request_id] = req
        return req

    def submit_delete_book(self, maker_username, book_id, book_title,
                           created_at):
        """Submit a request to delete a book (Maker action).

        Args:
            maker_username (str): The Maker's username.
            book_id (str): The book's unique ID.
            book_title (str): The book's title (for display).
            created_at (str): Date of request (DD/MM/YYYY).

        Returns:
            Request: The created request.
        """
        req = Request(
            request_type="DELETE_BOOK",
            created_by=maker_username,
            payload={"book_id": book_id, "book_title": book_title},
            created_at=created_at
        )
        self.requests[req.request_id] = req
        return req

    def submit_extension(self, maker_username, loan_id, card_id,
                         book_id, created_at):
        """Submit a request to extend a loan (Maker action).

        Args:
            maker_username (str): The Maker's username.
            loan_id (str): The loan to extend.
            card_id (str): The borrowing member's card ID.
            book_id (str): The borrowed book's ID.
            created_at (str): Date of request (DD/MM/YYYY).

        Returns:
            Request: The created request.
        """
        req = Request(
            request_type="EXTENSION",
            created_by=maker_username,
            payload={
                "loan_id": loan_id,
                "card_id": card_id,
                "book_id": book_id
            },
            created_at=created_at
        )
        self.requests[req.request_id] = req
        return req

    def submit_unblacklist(self, maker_username, card_id, created_at):
        """Submit a request to unblacklist a member (Maker action).

        Args:
            maker_username (str): The Maker's username.
            card_id (str): The blacklisted member's card ID.
            created_at (str): Date of request (DD/MM/YYYY).

        Returns:
            Request: The created request.
        """
        req = Request(
            request_type="UNBLACKLIST",
            created_by=maker_username,
            payload={"card_id": card_id},
            created_at=created_at
        )
        self.requests[req.request_id] = req
        return req

    # ------------------------------------------------------------------
    # Checker: review and decide
    # ------------------------------------------------------------------

    def get_pending_requests(self):
        """Return all pending requests for Checker review.

        Returns:
            list[Request]: List of Request objects with PENDING status.
        """
        return [
            req for req in self.requests.values()
            if req.is_pending()
        ]

    def approve_request(self, request_id, checker_username, decision_at,
                        book_list=None, user_list=None, loans_mgr=None,
                        copy_list=None):
        """Approve a pending request and execute the action.

        Pre-checks run before anything changes. The request is marked
        APPROVED only if the action succeeds; if a check or the action
        fails, it stays PENDING and the failure reason is returned.

        The action depends on the request type:
        - DELETE_MEMBER: Remove member from UserList.
        - DELETE_BOOK: Remove book and copies from BookList/CopyList.
        - EXTENSION: Extend the loan due date.
        - UNBLACKLIST: Remove blacklist from member.

        Args:
            request_id (str): The request to approve.
            checker_username (str): The Checker's username.
            decision_at (str): Decision date (DD/MM/YYYY).
            book_list (BookList, optional): Book collection (needed for
                DELETE_BOOK).
            user_list (UserList, optional): User collection (needed for
                DELETE_MEMBER, UNBLACKLIST).
            loans_mgr (Loans, optional): Loans manager (needed for
                EXTENSION).
            copy_list (CopyList, optional): Copy collection (needed for
                DELETE_BOOK).

        Returns:
            tuple: (success: bool, message: str)

        Raises:
            ValueError: If request_id is invalid or the request is not
                PENDING.
        """
        if request_id not in self.requests:
            raise ValueError(f"No request found with ID '{request_id}'.")

        req = self.requests[request_id]
        if not req.is_pending():
            raise ValueError(
                f"Request '{request_id}' is already {req.status}."
            )

        # Run the pre-checks and the action first. Only record the
        # approval once it has succeeded; otherwise the request stays
        # PENDING so it can be approved later or rejected.
        success, message = self._execute_action(req, book_list, user_list,
                                                loans_mgr, copy_list)
        if success:
            req.approve(checker_username, decision_at)
        return success, message

    def reject_request(self, request_id, checker_username, decision_at):
        """Reject a pending request.

        Args:
            request_id (str): The request to reject.
            checker_username (str): The Checker's username.
            decision_at (str): Decision date (DD/MM/YYYY).

        Returns:
            str: Confirmation message.

        Raises:
            ValueError: If request_id is invalid.
        """
        if request_id not in self.requests:
            raise ValueError(f"No request found with ID '{request_id}'.")

        req = self.requests[request_id]
        req.reject(checker_username, decision_at)
        return f"Request '{request_id}' ({req.request_type}) rejected."

    # ------------------------------------------------------------------
    # Action execution (internal)
    # ------------------------------------------------------------------

    def _execute_action(self, req, book_list, user_list, loans_mgr,
                         copy_list):
        """Run the pre-checks and execute the action for a request.

        Each branch checks before it changes anything, so a False result
        means nothing was executed.

        Args:
            req (Request): The request being approved.
            book_list (BookList): Book collection.
            user_list (UserList): User collection.
            loans_mgr (Loans): Loans manager.
            copy_list (CopyList): Copy collection.

        Returns:
            tuple: (success: bool, message: str)
        """
        try:
            if req.request_type == "DELETE_MEMBER":
                card_id = req.payload.get("card_id", "")
                # Check for active loans before deleting
                if loans_mgr and loans_mgr.count_active_loans(card_id) > 0:
                    return False, (
                        f"Cannot delete member '{card_id}': "
                        "they have active loans. Return books first."
                    )
                if user_list:
                    user_list.remove_user_by_username(card_id)
                return True, f"Member '{card_id}' deleted."

            elif req.request_type == "DELETE_BOOK":
                book_id = req.payload.get("book_id", "")
                book_title = req.payload.get("book_title", "")
                # Check for active loans before deleting
                if loans_mgr:
                    active = loans_mgr.get_expected_return_dates(book_id)
                    if active:
                        return False, (
                            f"Cannot delete book '{book_title}': "
                            "there are active loans. Return books first."
                        )
                # Remove the catalogue entry by ID first (raises if it is
                # missing), then only that entry's copies.
                if book_list:
                    book_list.remove_book_by_id(book_id)
                if copy_list:
                    copy_list.remove_copies_for_book(book_id)
                return True, f"Book '{book_title}' deleted."

            elif req.request_type == "EXTENSION":
                loan_id = req.payload.get("loan_id", "")
                if loans_mgr:
                    loans_mgr.apply_extension(loan_id)
                return True, f"Loan '{loan_id}' extended."

            elif req.request_type == "UNBLACKLIST":
                card_id = req.payload.get("card_id", "")
                if user_list:
                    user = user_list.get_user_by_username(card_id)
                    if hasattr(user, 'unblacklist'):
                        user.unblacklist()
                return True, f"Member '{card_id}' unblacklisted."

            else:
                return False, f"Unknown request type: {req.request_type}"

        except ValueError as e:
            return False, f"Action failed: {e}"

    # ------------------------------------------------------------------
    # Lookup
    # ------------------------------------------------------------------

    def get_request_by_id(self, request_id):
        """Retrieve a request by its unique request_id.

        Args:
            request_id (str): The request's unique identifier.

        Returns:
            Request: The matching Request object.

        Raises:
            ValueError: If no request with that ID is found.
        """
        if request_id not in self.requests:
            raise ValueError(f"No request found with ID '{request_id}'.")
        return self.requests[request_id]

    def get_all_requests(self):
        """Return all requests in the queue as a list.

        Returns:
            list[Request]: All Request objects.
        """
        return list(self.requests.values())
