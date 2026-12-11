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

    # Check the existing columns
    cur.execute("PRAGMA table_info(users)")
    columns = [column[1] for column in cur.fetchall()]

    # Add the recovery column if it does not exist
    if "recovery_hash" not in columns:
        cur.execute(
            "ALTER TABLE users ADD COLUMN recovery_hash TEXT"
        )

    # Save the changes to the database
    conn.commit()