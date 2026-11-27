"""Connect the project to the SQLite database."""

import sqlite3
from pathlib import Path

# Set the database location
DB_PATH = Path(__file__).resolve().parent.parent / "DATA" / "app.db"


def connect_database(path=DB_PATH):
    """Open and return a connection to the database."""

    # Create the parent folder if it does not exist
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    # Connect to the SQLite database
    conn = sqlite3.connect(path)

    return conn