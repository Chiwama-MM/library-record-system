# ABC Library Record System

A role-based console application for running a small lending library. Librarians do the day-to-day work, and a chief librarian signs off anything destructive.

[![tests](https://github.com/Chiwama-MM/library-record-system/actions/workflows/tests.yml/badge.svg)](https://github.com/Chiwama-MM/library-record-system/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-555?style=flat-square)
![Licence](https://img.shields.io/badge/licence-MIT-555?style=flat-square)

## Why

Library records look simple until two people share a login and someone deletes a member who still has three books out. I built this to model the parts that usually go wrong: tracking physical copies rather than titles, applying late penalties consistently, and making sure no single person can delete records or waive a blacklist alone. The pattern is the same maker/checker control I worked with in banking operations.

## What it does

- **Titles and copies are separate.** A `Book` is a catalogue entry (title, author, publisher, dates). Each `BookCopy` is a physical item with its own ID, ISBN and `AVAILABLE` / `ON_LOAN` status. When a member borrows a title, the system assigns the first free copy, so loans are always tied to a specific item.
- **Loans with penalties.** A loan runs for 7 days. Returns after the due date cost £10 per day. A return more than 7 days late automatically blacklists the member. Members need an active membership (a £10 payment covers 30 days), can hold at most 3 active loans, and can't borrow while blacklisted.
- **Maker/checker approval.** Four actions are restricted: delete member, delete book, extend loan (7 days at a time, never beyond 21 days from the borrow date) and remove a blacklist. A librarian (maker) can only *request* them. The chief librarian (checker) approves or rejects each one from a queue, and approved deletes are still refused while loans are active.
- **CSV persistence.** Six CSV files under `data/` hold all state. Missing files are created with headers on first run, and every state-changing operation saves straight away.

## Architecture

The code is split into three layers, and dependencies point downward only.

```mermaid
flowchart LR
    CLI["CLI<br/>main.py, cli.py, auth.py"] --> MGR["Managers<br/>BookList, CopyList, UserList,<br/>Loans, RequestQueue"]
    MGR --> MOD["Models<br/>Book, BookCopy, User, Member,<br/>Staff, Loan, Payment, Request"]
    CLI --> STORE["StorageManager"]
    STORE --> CSV[("data/*.csv")]
```

- **Models** (`models/`) are entities with validated getters and setters. Rules that belong to one object live here. For example, `Loan` knows its due date, penalty, overdue days and whether it can be extended.
- **Managers** (`managers/`) hold collections in dictionaries keyed by ID and enforce rules that span objects. For example, `Loans.borrow_book` checks the blacklist, membership, loan limit and copy availability before creating a `Loan`.
- **CLI** (`main.py`, `managers/cli.py`) loads the CSVs into objects, logs staff in, and routes them to `MakerMenu` (15 operations) or `CheckerMenu` (7 operations). After each change it writes everything back through `StorageManager`.

### Maker/checker request flow

Taken from `MakerMenu`, `CheckerMenu`, `RequestQueue` and `Request`:

```mermaid
sequenceDiagram
    actor Maker as Librarian (maker)
    participant MM as MakerMenu
    participant RQ as RequestQueue
    participant R as Request
    participant S as StorageManager
    actor Checker as Chief librarian (checker)
    participant CM as CheckerMenu
    participant M as Loans / UserList / BookList

    Maker->>MM: Request: delete member
    MM->>RQ: submit_delete_member(maker, card_id, today)
    RQ->>R: new Request(type, payload), status PENDING
    MM->>S: save all (requests.csv)

    Checker->>CM: Approve a request
    CM->>RQ: get_pending_requests()
    CM->>RQ: get_request_by_id(id), still pending?
    Checker->>CM: confirm (y)
    CM->>RQ: approve_request(id, checker, today, managers)
    RQ->>M: pre-checks (e.g. count_active_loans)
    alt pre-checks pass
        RQ->>M: execute (remove user, extend loan, ...)
        RQ->>R: approve(), status APPROVED
        RQ-->>CM: (True, "Member deleted")
    else active loans
        RQ-->>CM: (False, "Cannot delete member ..."), still PENDING
    end
    CM->>S: save all
    Note over CM,R: Reject path: reject_request() sets REJECTED, nothing executes
```

The status changes to `APPROVED` only after the action has run. If a pre-check fails, the request stays `PENDING`, so the checker can approve it again once the loans are returned, or reject it. A decided request can't be decided again: `Request.approve` and `Request.reject` both raise if the status is no longer `PENDING`.

### Class diagram

An overview of the main classes and how they relate:

```mermaid
classDiagram
    User <|-- Member
    User <|-- Staff
    Staff <|-- MakerLibrarian
    Staff <|-- ChiefLibrarian
    Book "1" -- "0..*" BookCopy : has copies
    BookCopy "1" -- "0..*" Loan : tracked in
    Member "1" -- "0..*" Loan : borrows
    Member "1" -- "0..*" Payment : pays
    BookList *-- Book
    CopyList *-- BookCopy
    UserList *-- User
    Loans *-- Loan
    RequestQueue *-- Request
```

The full diagram, with every attribute and method, is in [`docs/images/class-diagram.svg`](docs/images/class-diagram.svg) (PlantUML source: [`docs/class-diagram.puml`](docs/class-diagram.puml)).

## Run it

Python 3.10 or later. The app uses only the standard library.

```bash
python main.py
```

Run from the repository root so the `models` and `managers` packages resolve. Staff log in by **username only**: `managers/auth.py` looks the name up in `users.csv` and accepts it only if the account is a `Staff` record. There are no passwords, and members can't log in.

| Username | Name | Role |
|---|---|---|
| `librarian1` | Alice Smith | Maker (librarian) |
| `admin1` | Bob Jones | Checker (chief librarian) |

The bundled data has 6 titles, 15 physical copies, 3 members and a short request history. Logging out returns to the login prompt, and `Ctrl+C` exits. Running the app edits the files in `data/` in place, so make a copy first if you want to keep the demo state.

To run the tests:

```bash
pip install -r requirements-dev.txt
pytest
```

The suite covers penalty and blacklist thresholds, copy allocation, borrowing rules, the 21-day extension cap, membership expiry, the approve and reject transitions (including a blocked delete that stays pending and can be retried), deleting one edition of a shared title, and a full CSV save-and-reload using a temporary directory.

## Design decisions

- **Title vs copy, like a dimension and its facts.** Catalogue details are stored once per title, and each copy carries only what varies (ID, ISBN, status). This is the same split as a dimension table and its fact rows in dimensional modelling. It makes "how many copies are free?" a simple count and keeps each loan pointing at one physical item.
- **Segregation of duties.** Destructive or rule-bending actions go through a queue that a second role must approve. The request stores its payload as JSON, so adding a new request type means adding a branch to the executor, not a new table.
- **Rules close to the data.** Per-object rules (penalty maths, extension limits, payment expiry) sit on the model, and cross-object rules sit in managers. The CLI only collects input and reports results, so the rules are testable without a terminal.
- **Plain CSV storage.** It needs no setup, the files are readable in any spreadsheet, and that suits a single-user desk application. The trade-off is that the whole dataset is rewritten on every save.

## Limitations and next steps

- Authentication is by username only, with no passwords and no audit of failed attempts. Real use would need hashed credentials.
- CSV writes aren't atomic or locked, so two people running the app against the same folder can overwrite each other. SQLite would solve both problems.

## Further reading

- Ralph Kimball and Margy Ross, *The Data Warehouse Toolkit* (3rd ed.), for the dimension and fact split behind titles and copies.
- Ian Sommerville, *Software Engineering* (10th ed.), on designing dependable and secure systems.
- Gamma, Helm, Johnson and Vlissides, *Design Patterns*, and Robert C. Martin, *Clean Code*, on encapsulation and the open/closed principle.

## Data & credits

All names, addresses and emails in `data/` are fictional demo records. The class diagram is rendered with [PlantUML](https://plantuml.com).

## Licence

MIT. See [LICENSE](LICENSE).
