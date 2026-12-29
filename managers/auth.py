"""
Auth - Staff authentication helper for the ABC Library system.

Author: Chiwama Michael Mwela

Description:
    Provides a simple username-based login for staff members.
    Looks up the entered username in the UserList and verifies
    that the user is a Staff instance with a valid role.
"""

from models.staff import Staff


def login(user_list):
    """Authenticate a staff member by username.

    Prompts the user for their username and checks the UserList.
    Only Staff instances (MakerLibrarian / ChiefLibrarian) are
    accepted. Members cannot log in.

    Args:
        user_list (UserList): The collection of all users.

    Returns:
        Staff: The authenticated Staff object.

    Raises:
        KeyboardInterrupt: If the user presses Ctrl+C.
    """
    while True:
        username = input("\n  Enter staff username: ").strip()

        if not username:
            print("  Username cannot be empty. Try again.")
            continue

        try:
            user = user_list.get_user_by_username(username)
        except ValueError:
            print(f"  No user found with username '{username}'. Try again.")
            continue

        if not isinstance(user, Staff):
            print("  That account is not a staff account. Try again.")
            continue

        print(f"\n  Welcome, {user.get_firstname()}! "
              f"Role: {user.get_role()}")
        return user
