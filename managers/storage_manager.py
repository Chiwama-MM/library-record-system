"""
StorageManager - CSV persistence layer for the ABC Library system.

Author: Chiwama Michael Mwela

Description:
    Handles reading from and writing to CSV files for all data entities
    (books, users, loans, payments, requests). Ensures data files exist
    with correct headers before any operation.
"""

import csv
import os
import json


class StorageManager:
    """Manages CSV file persistence for all library system data.

    Provides methods to load and save each entity type (books, users,
    loans, payments, requests) as CSV files in the data/ directory.

    Attributes:
        data_dir (str): Absolute path to the data directory.
        csv_schemas (dict): Maps filename to list of column headers.
    """

    # CSV column headers for each data file
    CSV_SCHEMAS = {
        "books.csv": [
            "book_id", "title", "author", "year",
            "publisher", "publication_date"
        ],
        "copies.csv": [
            "copy_id", "book_id", "isbn", "status"
        ],
        "users.csv": [
            "username", "user_type", "role", "firstname", "surname",
            "house_number", "street_name", "postcode", "email",
            "date_of_birth", "card_id", "is_blacklisted"
        ],
        "loans.csv": [
            "loan_id", "card_id", "book_id", "copy_id", "borrow_date",
            "due_date", "return_date", "status", "extension_count",
            "penalty_amount"
        ],
        "payments.csv": [
            "payment_id", "card_id", "amount", "payment_date",
            "membership_expiry"
        ],
        "requests.csv": [
            "request_id", "request_type", "created_by", "status",
            "created_at", "payload_json", "decision_by", "decision_at"
        ],
    }

    def __init__(self, data_dir=None):
        """Initialise the StorageManager with the path to the data directory.

        If no directory is given, defaults to a 'data' folder alongside
        this module's parent package.

        Args:
            data_dir (str, optional): Absolute path to the data directory.
        """
        if data_dir is None:
            # Default: <project_root>/data
            base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            data_dir = os.path.join(base, "data")
        self.data_dir = data_dir

    # ------------------------------------------------------------------
    # File bootstrap
    # ------------------------------------------------------------------

    def ensure_files_exist(self):
        """Create the data directory and all CSV files with headers if missing.

        Iterates over CSV_SCHEMAS and creates any file that does not yet
        exist, writing only the header row.
        """
        os.makedirs(self.data_dir, exist_ok=True)
        for filename, headers in self.CSV_SCHEMAS.items():
            filepath = os.path.join(self.data_dir, filename)
            if not os.path.exists(filepath):
                with open(filepath, "w", newline="", encoding="utf-8") as f:
                    writer = csv.writer(f)
                    writer.writerow(headers)

    # ------------------------------------------------------------------
    # Generic helpers
    # ------------------------------------------------------------------

    def _read_csv(self, filename):
        """Read all rows from a CSV file and return them as a list of dicts.

        Args:
            filename (str): The CSV filename (e.g. 'books.csv').

        Returns:
            list[dict]: Each row as an OrderedDict keyed by column header.

        Raises:
            FileNotFoundError: If the CSV file does not exist.
        """
        filepath = os.path.join(self.data_dir, filename)
        try:
            with open(filepath, "r", newline="", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                return list(reader)
        except FileNotFoundError:
            raise FileNotFoundError(
                f"Data file '{filename}' not found. "
                "Run ensure_files_exist() first."
            )

    def _write_csv(self, filename, rows):
        """Overwrite a CSV file with the given rows.

        Args:
            filename (str): The CSV filename (e.g. 'books.csv').
            rows (list[dict]): Each row as a dict keyed by column header.
        """
        filepath = os.path.join(self.data_dir, filename)
        headers = self.CSV_SCHEMAS[filename]
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=headers)
            writer.writeheader()
            writer.writerows(rows)

    # ------------------------------------------------------------------
    # Books
    # ------------------------------------------------------------------

    def load_books(self):
        """Load all book records from books.csv.

        Returns:
            list[dict]: Raw book rows from CSV.
        """
        return self._read_csv("books.csv")

    def save_books(self, rows):
        """Save book records to books.csv, overwriting existing data.

        Args:
            rows (list[dict]): Book records to write.
        """
        self._write_csv("books.csv", rows)

    # ------------------------------------------------------------------
    # Copies (physical copies of books)
    # ------------------------------------------------------------------

    def load_copies(self):
        """Load all copy records from copies.csv.

        Returns:
            list[dict]: Raw copy rows from CSV.
        """
        return self._read_csv("copies.csv")

    def save_copies(self, rows):
        """Save copy records to copies.csv, overwriting existing data.

        Args:
            rows (list[dict]): Copy records to write.
        """
        self._write_csv("copies.csv", rows)

    # ------------------------------------------------------------------
    # Users (members + staff)
    # ------------------------------------------------------------------

    def load_users(self):
        """Load all user records from users.csv.

        Returns:
            list[dict]: Raw user rows from CSV.
        """
        return self._read_csv("users.csv")

    def save_users(self, rows):
        """Save user records to users.csv, overwriting existing data.

        Args:
            rows (list[dict]): User records to write.
        """
        self._write_csv("users.csv", rows)

    # ------------------------------------------------------------------
    # Loans
    # ------------------------------------------------------------------

    def load_loans(self):
        """Load all loan records from loans.csv.

        Returns:
            list[dict]: Raw loan rows from CSV.
        """
        return self._read_csv("loans.csv")

    def save_loans(self, rows):
        """Save loan records to loans.csv, overwriting existing data.

        Args:
            rows (list[dict]): Loan records to write.
        """
        self._write_csv("loans.csv", rows)

    # ------------------------------------------------------------------
    # Payments
    # ------------------------------------------------------------------

    def load_payments(self):
        """Load all payment records from payments.csv.

        Returns:
            list[dict]: Raw payment rows from CSV.
        """
        return self._read_csv("payments.csv")

    def save_payments(self, rows):
        """Save payment records to payments.csv, overwriting existing data.

        Args:
            rows (list[dict]): Payment records to write.
        """
        self._write_csv("payments.csv", rows)

    # ------------------------------------------------------------------
    # Requests (maker/checker)
    # ------------------------------------------------------------------

    def load_requests(self):
        """Load all request records from requests.csv.

        Returns:
            list[dict]: Raw request rows from CSV.
        """
        return self._read_csv("requests.csv")

    def save_requests(self, rows):
        """Save request records to requests.csv, overwriting existing data.

        Args:
            rows (list[dict]): Request records to write.
        """
        self._write_csv("requests.csv", rows)
