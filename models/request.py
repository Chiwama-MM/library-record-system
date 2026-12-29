"""
Request - Represents a maker/checker approval request in the ABC Library system.

Author: Chiwama Michael Mwela

Description:
    Defines the Request class which models restricted action requests
    in the maker/checker workflow. A Maker submits a request (e.g.,
    delete member, delete book, loan extension, unblacklist member)
    and a Checker approves or rejects it. Approval triggers the
    corresponding action.
"""

import uuid
import json
from datetime import datetime


class Request:
    """Represents a restricted action request in the maker/checker workflow.

    Makers submit requests for actions that require Checker approval.
    The Checker can then approve or reject each request from a queue.

    Supported request types:
        - DELETE_MEMBER: Request to remove a member.
        - DELETE_BOOK: Request to remove a book.
        - EXTENSION: Request to extend a loan.
        - UNBLACKLIST: Request to remove a member's blacklist.

    Attributes:
        request_id (str): Randomly generated unique identifier.
        request_type (str): Type of restricted action.
        created_by (str): Username of the Maker who submitted.
        status (str): 'PENDING', 'APPROVED', or 'REJECTED'.
        created_at (str): Timestamp when request was created (DD/MM/YYYY).
        payload (dict): Action-specific data (e.g., card_id, book_id).
        decision_by (str or None): Username of the Checker who decided.
        decision_at (str or None): Timestamp of the decision.
    """

    VALID_TYPES = (
        "DELETE_MEMBER", "DELETE_BOOK", "EXTENSION", "UNBLACKLIST"
    )
    VALID_STATUSES = ("PENDING", "APPROVED", "REJECTED")

    DATE_FORMAT = "%d/%m/%Y"

    def __init__(self, request_type, created_by, payload, created_at,
                 request_id=None, status="PENDING", decision_by=None,
                 decision_at=None):
        """Create a new Request record.

        Args:
            request_type (str): One of VALID_TYPES.
            created_by (str): Maker's username.
            payload (dict or str): Action data. If str, parsed as JSON.
            created_at (str): Creation date (DD/MM/YYYY).
            request_id (str, optional): Pre-existing ID (for CSV loading).
            status (str, optional): Request status. Defaults to 'PENDING'.
            decision_by (str, optional): Checker's username.
            decision_at (str, optional): Decision date.

        Raises:
            ValueError: If request_type is invalid or required fields
                are empty.
        """
        request_type = request_type.strip().upper() if request_type else ""
        if request_type not in self.VALID_TYPES:
            raise ValueError(
                f"Invalid request type: '{request_type}'. "
                f"Must be one of {self.VALID_TYPES}."
            )
        if not created_by or not created_by.strip():
            raise ValueError("Created-by username cannot be empty.")

        self.request_id = request_id if request_id else "REQ-" + uuid.uuid4().hex[:6].upper()
        self.request_type = request_type
        self.created_by = created_by.strip()
        self.created_at = created_at.strip() if created_at else ""
        self.status = status.strip().upper() if status else "PENDING"

        # Parse payload — accept dict or JSON string
        if isinstance(payload, str):
            try:
                self.payload = json.loads(payload) if payload.strip() else {}
            except json.JSONDecodeError:
                self.payload = {}
        elif isinstance(payload, dict):
            self.payload = payload
        else:
            self.payload = {}

        self.decision_by = decision_by.strip() if decision_by else None
        self.decision_at = decision_at.strip() if decision_at else None

    # ------------------------------------------------------------------
    # Approval / Rejection
    # ------------------------------------------------------------------

    def approve(self, checker_username, decision_at):
        """Approve this request (Checker action).

        Args:
            checker_username (str): The Checker's username.
            decision_at (str): Decision date (DD/MM/YYYY).

        Raises:
            ValueError: If the request is not in PENDING status.
        """
        if self.status != "PENDING":
            raise ValueError(
                f"Request '{self.request_id}' is already {self.status}."
            )
        self.status = "APPROVED"
        self.decision_by = checker_username.strip()
        self.decision_at = decision_at.strip()

    def reject(self, checker_username, decision_at):
        """Reject this request (Checker action).

        Args:
            checker_username (str): The Checker's username.
            decision_at (str): Decision date (DD/MM/YYYY).

        Raises:
            ValueError: If the request is not in PENDING status.
        """
        if self.status != "PENDING":
            raise ValueError(
                f"Request '{self.request_id}' is already {self.status}."
            )
        self.status = "REJECTED"
        self.decision_by = checker_username.strip()
        self.decision_at = decision_at.strip()

    # ------------------------------------------------------------------
    # Status checks
    # ------------------------------------------------------------------

    def is_pending(self):
        """Check if this request is still pending.

        Returns:
            bool: True if status is PENDING.
        """
        return self.status == "PENDING"

    def is_approved(self):
        """Check if this request has been approved.

        Returns:
            bool: True if status is APPROVED.
        """
        return self.status == "APPROVED"

    def is_rejected(self):
        """Check if this request has been rejected.

        Returns:
            bool: True if status is REJECTED.
        """
        return self.status == "REJECTED"

    # ------------------------------------------------------------------
    # Payload serialisation (for CSV storage)
    # ------------------------------------------------------------------

    def get_payload_json(self):
        """Return the payload as a JSON string for CSV storage.

        Returns:
            str: JSON-encoded payload.
        """
        return json.dumps(self.payload)

    def __str__(self):
        """Return a human-readable summary of the request.

        Returns:
            str: Formatted request information.
        """
        return (
            f"[{self.request_id}] {self.request_type} | "
            f"By: {self.created_by} | Status: {self.status} | "
            f"Created: {self.created_at}"
        )
