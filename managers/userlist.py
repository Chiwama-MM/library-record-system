"""
UserList - Collection manager for User objects in the ABC Library system.

Author: Chiwama Michael Mwela

Description:
    Defines the UserList class which stores User instances (including
    Member and Staff subclasses) in a dictionary keyed by username.
    Provides methods to add, remove by firstname (with duplicate
    warning), count, and retrieve by username.
"""

from models.user import User


class UserList:
    """Manages a collection of User objects (members and staff).

    Stores users in a dictionary keyed by username for efficient lookup.
    Supports removal by first name with a warning when multiple users
    share the same first name.

    Attributes:
        users (dict): Dictionary mapping username (str) to User objects.
    """

    def __init__(self):
        """Create a new empty UserList collection."""
        self.users = {}

    # ------------------------------------------------------------------
    # Add
    # ------------------------------------------------------------------

    def add_user(self, user):
        """Add a User instance to the collection.

        Args:
            user (User): The User (or subclass) object to add.

        Raises:
            TypeError: If the argument is not a User instance.
            ValueError: If a user with the same username already exists.
        """
        if not isinstance(user, User):
            raise TypeError("Only User instances can be added to UserList.")
        if user.get_username() in self.users:
            raise ValueError(
                f"A user with username '{user.get_username()}' "
                "already exists in the collection."
            )
        self.users[user.get_username()] = user

    # ------------------------------------------------------------------
    # Search helpers
    # ------------------------------------------------------------------

    def find_users_by_firstname(self, firstname):
        """Find all users with a matching first name.

        The search is case-insensitive and matches exact first names.

        Args:
            firstname (str): The first name to search for.

        Returns:
            list[User]: List of matching User objects (may be empty).

        Raises:
            ValueError: If the search term is empty.
        """
        if not firstname or not firstname.strip():
            raise ValueError("First name cannot be empty.")
        term = firstname.strip().lower()
        return [
            user for user in self.users.values()
            if user.get_firstname().lower() == term
        ]

    # ------------------------------------------------------------------
    # Remove
    # ------------------------------------------------------------------

    def remove_user_by_firstname(self, firstname):
        """Remove a user from the collection by first name.

        If multiple users share the same first name, the operation
        warns the caller and returns the list of matches without
        removing anyone. The caller must then specify which user
        to remove by username.

        Args:
            firstname (str): The first name of the user to remove.

        Returns:
            tuple: (removed_user or None, message_str)
                - If exactly one match: (User, success message).
                - If multiple matches: (None, warning message with
                  list of matching usernames).
                - If no match: raises ValueError.

        Raises:
            ValueError: If firstname is empty or no user is found.
        """
        if not firstname or not firstname.strip():
            raise ValueError("First name cannot be empty.")

        matches = self.find_users_by_firstname(firstname)

        if not matches:
            raise ValueError(
                f"No user with first name '{firstname.strip()}' "
                "found in the collection."
            )

        if len(matches) > 1:
            # Warn about duplicates — do NOT remove automatically
            usernames = [u.get_username() for u in matches]
            msg = (
                f"WARNING: {len(matches)} users found with first name "
                f"'{firstname.strip()}':\n"
            )
            for u in matches:
                msg += (
                    f"  - {u.get_username()}: "
                    f"{u.get_firstname()} {u.get_surname()}\n"
                )
            msg += "Please specify the username to remove."
            return None, msg

        # Exactly one match — remove
        user = matches[0]
        del self.users[user.get_username()]
        return user, f"User '{user.get_firstname()} {user.get_surname()}' removed."

    def remove_user_by_username(self, username):
        """Remove a user from the collection by username.

        Args:
            username (str): The username of the user to remove.

        Returns:
            User: The removed User object.

        Raises:
            ValueError: If no user with that username is found.
        """
        if not username or not username.strip():
            raise ValueError("Username cannot be empty.")
        username = username.strip()
        if username not in self.users:
            raise ValueError(
                f"No user with username '{username}' found in the collection."
            )
        return self.users.pop(username)

    # ------------------------------------------------------------------
    # Count & lookup
    # ------------------------------------------------------------------

    def count_users(self):
        """Return the total number of users in the collection.

        Returns:
            int: Number of User objects stored.
        """
        return len(self.users)

    def get_user_by_username(self, username):
        """Retrieve a user's details by their username.

        Args:
            username (str): The user's unique username.

        Returns:
            User: The matching User object.

        Raises:
            ValueError: If no user with that username is found.
        """
        if not username or not username.strip():
            raise ValueError("Username cannot be empty.")
        username = username.strip()
        if username not in self.users:
            raise ValueError(
                f"No user with username '{username}' found in the collection."
            )
        return self.users[username]

    def get_all_users(self):
        """Return all users in the collection as a list.

        Returns:
            list[User]: All User objects in the collection.
        """
        return list(self.users.values())

    def get_all_members(self):
        """Return all Member instances in the collection.

        Returns:
            list[Member]: All Member objects in the collection.
        """
        from models.member import Member
        return [u for u in self.users.values() if isinstance(u, Member)]
