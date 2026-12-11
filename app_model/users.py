"""Week 10 - User management."""

import bcrypt
import sqlite3
import secrets


def generate_hash(password):
    """Hash a password using bcrypt."""
    byte_password = password.encode("utf-8")
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(byte_password, salt)
    return hashed.decode("utf-8")


def is_valid_hash(password, hashed):
    """Check if the password matches the hash."""
    return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))


def add_user(conn, username, password_hash, role="user"):
    """Add a new user."""
    cur = conn.cursor()

    # Use placeholders instead of putting values directly into SQL
    cur.execute(
        "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
        (username, password_hash, role)
    )
    conn.commit()


def get_user(conn, username):
    """Find a user by username."""
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username = ?", (username,))
    return cur.fetchone()


def get_all_users(conn):
    """Get all users."""
    cur = conn.cursor()
    cur.execute("SELECT * FROM users")
    return cur.fetchall()


def update_role(conn, username, new_role):
    """Change the role of a user."""
    cur = conn.cursor()
    cur.execute(
        "UPDATE users SET role = ? WHERE username = ?",
        (new_role, username)
    )
    conn.commit()


def delete_user(conn, username):
    """Remove a user."""
    cur = conn.cursor()
    cur.execute("DELETE FROM users WHERE username = ?", (username,))
    conn.commit()


def register_user(conn, username, password):
    """Register a new account."""

    # Remove extra spaces from the username
    username = username.strip()

    if username == "":
        return False, "Username cannot be empty."

    if len(password) < 8:
        return False, "Password must be at least 8 characters."
    
    # Check that the password meets the security requirements
    if not any(char.isupper() for char in password):
        return False, "Password must contain an uppercase letter."

    if not any(char.islower() for char in password):
        return False, "Password must contain a lowercase letter."

    if not any(char.isdigit() for char in password):
        return False, "Password must contain a number."

    if not any(not char.isalnum() and not char.isspace() for char in password):
        return False, "Password must contain a special character."

    # Bcrypt has a limit of 72 bytes
    if len(password.encode("utf-8")) > 72:
        return False, "Password is too long."

    # Check if the username already exists
    if get_user(conn, username) is not None:
        return False, "That username is already taken."

    try:
        hashed = generate_hash(password)
        add_user(conn, username, hashed)

    except sqlite3.IntegrityError:
        return False, "That username is already taken."

    return True, "Registered. You can log in now."


def login_user(conn, username, password):
    """Log in to an existing account."""

    if len(password.encode("utf-8")) > 72:
        return False, "Wrong username or password."

    user = get_user(conn, username.strip())

    # Index 2 contains the password hash
    if user is not None and is_valid_hash(password, user[2]):
        return True, "Welcome back!"

    return False, "Wrong username or password."


def migrate_users_file(conn, path):
    """Move Week 9 users into the database."""

    if not path.exists():
        return 0

    added = 0

    with open(path, "r", encoding="utf-8") as file:
        for line in file:

            # Skip empty lines
            if line.strip() == "":
                continue

            name, password_hash = line.strip().split(",", 1)

            # Only add users who are not already in the database
            if get_user(conn, name) is None:
                add_user(conn, name, password_hash)
                added += 1

    return added


def create_recovery_code(conn, username):
    """Generate and store a secure recovery code."""

    code = secrets.token_urlsafe(24)
    hashed = generate_hash(code)

    # Store the hashed recovery code
    cur = conn.cursor()
    cur.execute(
        "UPDATE users SET recovery_hash = ? WHERE username = ?",
        (hashed, username)
    )
    conn.commit()

    return code


def reset_password(conn, username, code, new_password):
    """Reset a password using a valid recovery code."""

    user = get_user(conn, username.strip())

    # Check the recovery code
    if user is None or user[4] is None:
        return False, "Invalid username or recovery code."

    if len(code.encode("utf-8")) > 72:
        return False, "Invalid username or recovery code."

    if not is_valid_hash(code, user[4]):
        return False, "Invalid username or recovery code."

    # Check the new password requirements
    if len(new_password) < 8:
        return False, "Password must be at least 8 characters."

    if not any(char.isupper() for char in new_password):
        return False, "Password must contain an uppercase letter."

    if not any(char.islower() for char in new_password):
        return False, "Password must contain a lowercase letter."

    if not any(char.isdigit() for char in new_password):
        return False, "Password must contain a number."

    if not any(not char.isalnum() and not char.isspace()
               for char in new_password):
        return False, "Password must contain a special character."

    if len(new_password.encode("utf-8")) > 72:
        return False, "Password is too long."

    # Generate a new password hash and recovery code
    hashed = generate_hash(new_password)
    new_code = secrets.token_urlsafe(24)
    recovery_hash = generate_hash(new_code)

    # Update the password and replace the old recovery code
    cur = conn.cursor()
    cur.execute(
        """UPDATE users
           SET password_hash = ?, recovery_hash = ?
           WHERE id = ? AND recovery_hash = ?""",
        (hashed, recovery_hash, user[0], user[4])
    )

    if cur.rowcount != 1:
        conn.rollback()
        return False, "Invalid or already used recovery code."

    conn.commit()

    return True, new_code