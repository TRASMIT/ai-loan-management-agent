
from uuid import uuid4
from getpass import getpass

from app.database.db import (
    create_users_table,
    create_user_db,
    get_user_by_username_db
)

from app.core.security import hash_password


def create_officer():

    print("\n=== LOAN OFFICER ACCOUNT SETUP ===\n")

    # Ensure the users table exists.
    create_users_table()

    username = input("Choose your officer username: ").strip()

    if len(username) < 3:
        print("Username must contain at least 3 characters.")
        return

    # Prevent duplicate usernames.
    existing_user = get_user_by_username_db(username)

    if existing_user is not None:
        print("This username already exists. Choose another.")
        return

    password = getpass("Choose your password (minimum 8 characters): ")

    if len(password) < 8:
        print("Password must contain at least 8 characters.")
        return

    confirm_password = getpass("Confirm your password: ")

    if password != confirm_password:
        print("Passwords do not match.")
        return

    # Hash password before database insertion.
    password_hash = hash_password(password)

    user_data = {
        "user_id": str(uuid4()),
        "username": username,
        "password_hash": password_hash,
        "role": "LOAN_OFFICER"
    }

    create_user_db(user_data)

    print("\nOfficer account created successfully!")
    print("Username:", username)
    print("Role: LOAN_OFFICER")
    print("Password: securely hashed and stored.")


if __name__ == "__main__":
    create_officer()
