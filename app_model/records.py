"""Load and manage records in the database."""

import pandas as pd

TABLE = "records"


def load_csv(conn, csv_path):
    """Load data from the CSV file."""
    df = pd.read_csv(csv_path)

    # Replace the old records with the CSV data
    df.to_sql(TABLE, conn, if_exists="replace", index=False)

    return len(df)


def get_columns(conn):
    """Return the column names."""
    cur = conn.cursor()
    cur.execute(f"SELECT * FROM {TABLE} LIMIT 0")

    return [column[0] for column in cur.description]


def get_all_records(conn):
    """Return all records as a DataFrame."""
    return pd.read_sql(
        f"SELECT rowid AS row_id, * FROM {TABLE}", conn
    )


def count_records(conn):
    """Count the number of records."""
    cur = conn.cursor()
    cur.execute(f"SELECT COUNT(*) FROM {TABLE}")

    return cur.fetchone()[0]


def _check_column(conn, column):
    """Check if the column exists."""
    if column not in get_columns(conn):
        raise ValueError(f"Unknown column: {column}")


def _quote_column(column):
    """Make column names safe to use in SQL."""
    return '"' + column.replace('"', '""') + '"'


def search_records(conn, column, text):
    """Search for records containing the given text."""
    _check_column(conn, column)
    column = _quote_column(column)

    # Use a placeholder for the search value
    sql = f"SELECT rowid AS row_id, * FROM {TABLE} WHERE {column} LIKE ?"

    return pd.read_sql(sql, conn, params=(f"%{text}%",))


def add_record(conn, values):
    """Add a new record to the table."""

    # Make sure there is data to insert
    if not values:
        raise ValueError("No values provided.")

    # Check each column before inserting
    for column in values:
        _check_column(conn, column)

    names = ", ".join(_quote_column(column) for column in values)
    marks = ", ".join("?" for _ in values)

    cur = conn.cursor()
    cur.execute(
        f"INSERT INTO {TABLE} ({names}) VALUES ({marks})",
        tuple(values.values())
    )

    conn.commit()


def update_record(conn, row_id, column, value):
    """Update a value in an existing record."""
    _check_column(conn, column)
    column = _quote_column(column)

    # Find the record using its row ID
    cur = conn.cursor()
    cur.execute(
        f"UPDATE {TABLE} SET {column} = ? WHERE rowid = ?",
        (value, row_id)
    )

    conn.commit()

    return cur.rowcount


def delete_record(conn, row_id):
    """Delete a record using its row ID."""
    cur = conn.cursor()

    cur.execute(
        f"DELETE FROM {TABLE} WHERE rowid = ?",
        (row_id,)
    )

    conn.commit()

    return cur.rowcount