"""Week 12: Automatic tests for the project."""

import pandas as pd

from app_model.ai import ask_ai, build_data_summary
from app_model.db import connect_database
from app_model.records import (
    add_record, count_records, delete_record,
    get_all_records, search_records, update_record
)
from app_model.schema import create_user_table
from app_model.users import (
    get_user,
    login_user,
    register_user,
    create_recovery_code,
    reset_password
)


def make_db(tmp_path):
    """Create a temporary database for testing."""
    conn = connect_database(tmp_path / "test.db")
    create_user_table(conn)
    return conn


def make_records(tmp_path):
    """Create sample records for testing."""
    conn = make_db(tmp_path)
    pd.DataFrame({
        "name": ["a", "b"],
        "score": [1.0, 2.0]
    }).to_sql("records", conn, index=False)
    return conn


# User tests

def test_register_then_login(tmp_path):
    conn = make_db(tmp_path)
    assert register_user(conn, "anna", "Longenough1!")[0] is True
    assert login_user(conn, "anna", "Longenough1!")[0] is True


def test_wrong_password_is_refused(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "anna", "Longenough1!")
    assert login_user(conn, "anna", "not-the-password")[0] is False


def test_duplicate_username_is_refused(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "anna", "Longenough1!")
    assert register_user(conn, "ANNA", "Longenough1!")[0] is False


def test_password_is_not_stored_as_plain_text(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "anna", "Longenough1!")
    assert "Longenough1!" not in get_user(conn, "anna")[2]


# Data tests

def test_add_update_delete(tmp_path):
    conn = make_records(tmp_path)
    add_record(conn, {"name": "c", "score": 3.0})
    assert count_records(conn) == 3

    update_record(conn, 1, "score", 9.0)
    assert get_all_records(conn).iloc[0]["score"] == 9.0

    delete_record(conn, 1)
    assert count_records(conn) == 2


def test_search_finds_a_known_row(tmp_path):
    conn = make_records(tmp_path)
    assert len(search_records(conn, "name", "a")) == 1


def test_unknown_column_is_blocked(tmp_path):
    conn = make_records(tmp_path)

    try:
        search_records(conn, "score; DROP TABLE records", "x")
        assert False, "Should have raised an error"
    except ValueError:
        pass


# AI tests without internet

class FakeClient:
    """Imitate the AI client without making an API call."""

    def __init__(self):
        self.sent = None
        self.chat = self
        self.completions = self

    def create(self, **kwargs):
        self.sent = kwargs["messages"]
        message = type("Message", (), {"content": "fake answer"})()
        choice = type("Choice", (), {"message": message})()
        return type("Response", (), {"choices": [choice]})()


def test_summary_mentions_rows_and_columns():
    text = build_data_summary(pd.DataFrame({"x": [1, 2, 3]}))
    assert "3 rows" in text and "x" in text


def test_summary_counts_the_categories():
    text = build_data_summary(
        pd.DataFrame({"kind": ["cat", "cat", "dog"]})
    )
    assert "cat: 2" in text and "dog: 1" in text


def test_ask_ai_sends_the_question_and_returns_the_answer():
    client = FakeClient()
    answer = ask_ai(
        "How many rows?",
        pd.DataFrame({"x": [1, 2]}),
        client=client
    )

    assert answer == "fake answer"
    assert client.sent[-1] == {
        "role": "user",
        "content": "How many rows?"
    }


def test_ask_ai_without_a_key_does_not_crash():
    assert "No API key" in ask_ai(
        "hi", pd.DataFrame({"x": [1]})
    )


# Additional test

def test_short_password_is_refused(tmp_path):
    conn = make_db(tmp_path)
    assert register_user(conn, "alex", "123")[0] is False


# Password recovery tests

def test_recovery_code_is_hashed(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "anna", "Longenough1!")

    code = create_recovery_code(conn, "anna")
    user = get_user(conn, "anna")

    assert user[4] is not None
    assert code != user[4]


def test_password_reset_works(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "anna", "Longenough1!")

    code = create_recovery_code(conn, "anna")

    ok, new_code = reset_password(
        conn, "anna", code, "Newpassword1!"
    )

    assert ok is True
    assert new_code != code
    assert login_user(conn, "anna", "Newpassword1!")[0] is True
    assert login_user(conn, "anna", "Longenough1!")[0] is False


def test_wrong_recovery_code_is_refused(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "anna", "Longenough1!")
    create_recovery_code(conn, "anna")

    ok, message = reset_password(
        conn, "anna", "wrong-code", "Newpassword1!"
    )

    assert ok is False


def test_old_recovery_code_cannot_be_reused(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "anna", "Longenough1!")

    code = create_recovery_code(conn, "anna")

    assert reset_password(
        conn, "anna", code, "Newpassword1!"
    )[0] is True

    assert reset_password(
        conn, "anna", code, "Anotherpassword1!"
    )[0] is False