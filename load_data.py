"""Load records and users into the database."""

from pathlib import Path

from app_model.db import connect_database
from app_model.records import count_records, load_csv
from app_model.schema import create_user_table
from app_model.users import migrate_users_file

DATA_FOLDER = Path(__file__).parent / "DATA"


def main():
    """Set up and fill the database."""
    conn = connect_database()

    try:
        # Create the users table
        create_user_table(conn)

        # Load the data from Week 8
        csv_file = DATA_FOLDER / "raw.csv"

        if csv_file.exists():
            load_csv(conn, csv_file)
            print(f"Loaded {count_records(conn)} rows into the records table.")
        else:
            print("DATA/raw.csv not found - run fetch_data.py first.")

        # Move the users from Week 9
        moved = migrate_users_file(conn, DATA_FOLDER / "users.txt")
        print(f"Moved {moved} user(s) from users.txt into the users table.")

    finally:
        # Always close the database connection
        conn.close()


if __name__ == "__main__":
    main()