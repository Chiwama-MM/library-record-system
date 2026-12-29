"""
Payment - Represents a membership payment in the ABC Library system.

Author: Chiwama Michael Mwela

Description:
    Defines the Payment class which tracks membership fee payments.
    Each payment records the amount, date, and computed membership
    expiry (payment_date + 30 days). Provides a helper to check
    whether a member's membership is currently active.
"""

import uuid
from datetime import datetime, timedelta


class Payment:
    """Represents a single membership payment by a library member.

    Tracks the payment amount, date, and the resulting membership
    expiry date. Used to determine whether a member is eligible
    to borrow books.

    Attributes:
        payment_id (str): Randomly generated unique identifier.
        card_id (str): The paying member's card ID.
        amount (float): Payment amount in GBP.
        payment_date (str): Date of payment (DD/MM/YYYY).
        membership_expiry (str): Membership valid until (DD/MM/YYYY).
    """

    # Date format used throughout the system
    DATE_FORMAT = "%d/%m/%Y"

    # Membership duration in days
    MEMBERSHIP_DAYS = 30

    # Standard monthly membership fee in GBP
    STANDARD_FEE = 10.0

    def __init__(self, card_id, amount, payment_date,
                 membership_expiry=None, payment_id=None):
        """Create a new Payment record.

        Args:
            card_id (str): Member's card ID.
            amount (float): Payment amount in GBP.
            payment_date (str): Date of payment (DD/MM/YYYY).
            membership_expiry (str, optional): Expiry date. If None,
                calculated as payment_date + 30 days.
            payment_id (str, optional): Pre-existing ID (for CSV
                loading). If None, a new ID is generated.

        Raises:
            ValueError: If card_id is empty, amount is not positive,
                or date format is invalid.
        """
        if not card_id or not str(card_id).strip():
            raise ValueError("Card ID cannot be empty.")
        if not isinstance(amount, (int, float)) or amount <= 0:
            raise ValueError("Payment amount must be a positive number.")

        self.payment_id = payment_id if payment_id else "PAY-" + uuid.uuid4().hex[:6].upper()
        self.card_id = str(card_id).strip()
        self.amount = float(amount)
        self.payment_date = payment_date.strip()

        # Validate payment date format
        self._parse_date(self.payment_date)

        # Calculate or restore membership expiry
        if membership_expiry:
            self.membership_expiry = membership_expiry.strip()
        else:
            pay_dt = self._parse_date(self.payment_date)
            expiry_dt = pay_dt + timedelta(days=self.MEMBERSHIP_DAYS)
            self.membership_expiry = expiry_dt.strftime(self.DATE_FORMAT)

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
    # Membership status
    # ------------------------------------------------------------------

    @staticmethod
    def is_membership_active(payments, card_id, as_of_date):
        """Check whether a member has an active membership.

        Scans all payments for the given card_id and returns True if
        any payment's membership_expiry is on or after as_of_date.

        Args:
            payments (list[Payment]): All payment records.
            card_id (str): The member's card ID.
            as_of_date (str): The date to check (DD/MM/YYYY).

        Returns:
            bool: True if membership is active as of the given date.
        """
        date_format = "%d/%m/%Y"
        try:
            check_dt = datetime.strptime(as_of_date, date_format)
        except ValueError:
            return False

        for payment in payments:
            if payment.card_id == card_id:
                try:
                    expiry_dt = datetime.strptime(
                        payment.membership_expiry, date_format
                    )
                    if expiry_dt >= check_dt:
                        return True
                except ValueError:
                    continue

        return False

    @staticmethod
    def get_latest_expiry(payments, card_id):
        """Get the latest membership expiry date for a member.

        Args:
            payments (list[Payment]): All payment records.
            card_id (str): The member's card ID.

        Returns:
            str or None: The latest expiry date (DD/MM/YYYY), or
                None if no payments exist for this member.
        """
        date_format = "%d/%m/%Y"
        latest = None

        for payment in payments:
            if payment.card_id == card_id:
                try:
                    expiry_dt = datetime.strptime(
                        payment.membership_expiry, date_format
                    )
                    if latest is None or expiry_dt > latest:
                        latest = expiry_dt
                except ValueError:
                    continue

        return latest.strftime(date_format) if latest else None

    def __str__(self):
        """Return a human-readable summary of the payment.

        Returns:
            str: Formatted payment information.
        """
        return (
            f"Payment {self.payment_id}: Member {self.card_id} | "
            f"£{self.amount:.2f} on {self.payment_date} | "
            f"Expires: {self.membership_expiry}"
        )
