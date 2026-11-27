"""Create the users table for the project."""


def create_user_table(conn):
    """Create the users table if it does not exist."""

    cur = conn.cursor()

    # Create the table with the required columns
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            role TEXT DEFAULT 'user'
        )
    """)

    # Save the changes to the database
    conn.commit()