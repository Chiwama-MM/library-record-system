"""
Managers package for the ABC Library system.

Contains the collection managers and utility classes:
    - StorageManager: CSV persistence layer.
    - BookList: Collection manager for books (title-level).
    - CopyList: Collection manager for physical book copies.
    - UserList: Collection manager for users.
    - Loans: Loan management and business rules.
    - RequestQueue: Maker/checker request handling — Phase 4.
    - Auth: Staff authentication — Phase 5.
    - CLI: Command-line interface menus — Phase 5.
"""

from managers.storage_manager import StorageManager
from managers.booklist import BookList
from managers.copylist import CopyList
from managers.userlist import UserList
from managers.loans import Loans
from managers.request_queue import RequestQueue
