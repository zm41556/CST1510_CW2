"""
auth.py - Week 9: register and log in from the terminal.

Passwords are hashed with bcrypt. Users are kept in DATA/users.txt, one per line: username,hash

Run it:  python auth.py
"""

from pathlib import Path

import bcrypt

USERS_FILE = Path(__file__).parent / "DATA" / "users.txt"


# Create a salted bcrypt hash that can be stored as text.
def generate_hash(password):
    """Turn a password into a bcrypt hash (returned as text)."""
    # bcrypt accepts bytes, so encode the password before hashing.
    byte_password = password.encode("utf-8")
    # A fresh salt makes each stored hash unique.
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(byte_password, salt)
    return hashed.decode("utf-8")


# Check a password against its saved bcrypt hash.
def is_valid_hash(password, hashed):
    """True if the password matches the stored hash."""
    return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))


# Search the user file for a case-insensitive username match.
def user_exists(username, path=USERS_FILE):
    """True if this username is already in the file."""
    # A missing file means no users have been registered yet.
    if not path.exists():
        return False
    with open(path, "r") as file:
        for line in file:
            # Each record stores the username before its hash.
            stored_name, _ = line.strip().split(",", 1)
            if stored_name.lower() == username.lower():
                return True
    return False


# Validate and append a new username and password hash.
def register_user(username, password, path=USERS_FILE):
    """Add a new user. Returns (True or False, a message)."""
    # Trim surrounding whitespace before validating or saving the username.
    username = username.strip()
    if username == "" or "," in username:
        return False, "Username cannot be empty or contain a comma."
    if len(password) < 8:
        return False, "Password must be at least 8 characters."
    if user_exists(username, path):
        return False, "That username is already taken."

    # Ensure the data directory exists before opening the user file.
    path.parent.mkdir(exist_ok=True)
    # Append the new account without replacing existing user records.
    with open(path, "a") as file:
        file.write(f"{username},{generate_hash(password)}\n")
    return True, "Registered. You can log in now."


# Find the user and verify the submitted password.
def login_user(username, password, path=USERS_FILE):
    """Check a username and password. Returns (True or False, a message)."""
    if path.exists():
        with open(path, "r") as file:
            for line in file:
                stored_name, stored_hash = line.strip().split(",", 1)
                # Normalize usernames so lookup matches registration behavior.
                if stored_name.lower() == username.strip().lower():
                    if is_valid_hash(password, stored_hash):
                        return True, "Welcome back!"
                    break
    return False, "Wrong username or password."      # the same message for both problems, on purpose


# Run the interactive registration and login menu.
def main():
    """A small menu to try it out."""
    while True:
        # Read the menu choice and leave when the user selects Exit.
        print("\n1. Register\n2. Log in\n3. Exit")
        choice = input("> ")
        if choice == "3":
            print("Goodbye!")
            break
        if choice in ("1", "2"):
            # Collect credentials and call the selected account action.
            name = input("Username: ")
            password = input("Password: ")
            if choice == "1":
                ok, message = register_user(name, password)
            else:
                ok, message = login_user(name, password)
            # Report the result returned by registration or login.
            print(("OK: " if ok else "NO: ") + message)


# Start the menu only when this file is run directly.
if __name__ == "__main__":
    main()