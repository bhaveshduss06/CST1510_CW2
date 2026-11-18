
"""
Week 9: Register and log in from the terminal.

Passwords are hashed using bcrypt.
User details are saved in DATA/users.txt.
"""

from pathlib import Path
import bcrypt

# File used to store usernames and password hashes
USERS_FILE = Path(__file__).parent / "DATA" / "users.txt"


def generate_hash(password):
    """Turn a password into a bcrypt hash."""
    byte_password = password.encode("utf-8")
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(byte_password, salt)
    return hashed.decode("utf-8")


def is_valid_hash(password, hashed):
    """Check if a password matches the stored hash."""
    return bcrypt.checkpw(
        password.encode("utf-8"),
        hashed.encode("utf-8")
    )


def user_exists(username, path=USERS_FILE):
    """True if this username is already in the file."""
    # Check if the file exists
    if not path.exists():
        return False

    # Read the usernames from the file
    with open(path, "r") as file:
        for line in file:
            stored_name, _ = line.strip().split(",", 1)

            # Check if the username is already taken
            if stored_name.lower() == username.lower():
                return True

    return False


def register_user(username, password, path=USERS_FILE):
    """Add a new user. Returns (True or False, a message)."""

    # Remove extra spaces from the username
    username = username.strip()

    # Check if the username is valid
    if username == "" or "," in username:
        return False, "Username cannot be empty or contain a comma."

    # Check the password length
    if len(password) < 8:
        return False, "Password must be at least 8 characters."

    # Check if the username already exists
    if user_exists(username, path):
        return False, "That username is already taken."

    # Create the DATA folder if needed
    path.parent.mkdir(exist_ok=True)

    # Save the username and hashed password
    with open(path, "a") as file:
        file.write(f"{username},{generate_hash(password)}\n")

    return True, "Registered. You can log in now."


def login_user(username, password, path=USERS_FILE):
    """Check a username and password. Returns (True or False, a message)."""

    # Check if the users file exists
    if path.exists():

        # Open the file to read the saved users
        with open(path, "r") as file:
            for line in file:

                # Separate the username and password hash
                stored_name, stored_hash = line.strip().split(",", 1)

                # Check if the username matches
                if stored_name.lower() == username.strip().lower():

                    # Check if the password is correct
                    if is_valid_hash(password, stored_hash):
                        return True, "Welcome back!"

                    break

    # Same message for an incorrect username or password
    return False, "Wrong username or password."


def main():
    """A small menu to try it out."""

    while True:
        # Display the menu
        print("\n1. Register\n2. Log in\n3. Exit")

        # Ask the user to choose an option
        choice = input("> ")

        # Exit the program
        if choice == "3":
            print("Goodbye!")
            break

        # Register or log in
        if choice in ("1", "2"):
            name = input("Username: ")
            password = input("Password: ")

            # Register a new user
            if choice == "1":
                ok, message = register_user(name, password)

            # Log in to an existing account
            else:
                ok, message = login_user(name, password)

            # Display the result
            print(("OK: " if ok else "NO: ") + message)


# Run the program
if __name__ == "__main__":
    main()
