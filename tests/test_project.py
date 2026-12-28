"""
tests/test_project.py - Week 12: checks that need no internet or API key.

Run from the project folder:  python -m pytest
"""

import pandas as pd

from app_model.ai import ask_ai, build_data_summary
from app_model.db import connect_database
from app_model.records import (
    add_record,
    count_records,
    delete_record,
    get_all_records,
    search_records,
    update_record,
)
from app_model.schema import create_user_table
from app_model.users import get_user, login_user, register_user


def make_database(tmp_path):
    """Create a fresh user database for one test."""
    conn = connect_database(tmp_path / "test.db")
    create_user_table(conn)
    return conn


def make_records(tmp_path):
    conn = make_database(tmp_path)
    pd.DataFrame({"name": ["alpha", "beta"], "score": [1.0, 2.0]}).to_sql(
        "records", conn, index=False
    )
    return conn


def test_register_then_login(tmp_path):
    conn = make_database(tmp_path)
    assert register_user(conn, "anna", "longenough1")[0] is True
    assert login_user(conn, "anna", "longenough1")[0] is True
    conn.close()


def test_password_and_duplicate_username_are_refused(tmp_path):
    conn = make_database(tmp_path)
    assert register_user(conn, "anna", "short")[0] is False
    assert register_user(conn, "anna", "longenough1")[0] is True
    assert register_user(conn, "ANNA", "longenough1")[0] is False
    assert login_user(conn, "anna", "wrong-password")[0] is False
    assert "longenough1" not in get_user(conn, "anna")[2]
    conn.close()


def test_records_can_be_searched_changed_and_deleted(tmp_path):
    conn = make_records(tmp_path)
    assert len(search_records(conn, "name", "alpha")) == 1
    add_record(conn, {"name": "gamma", "score": 3.0})
    assert count_records(conn) == 3
    assert update_record(conn, 1, "score", 9.0) == 1
    assert get_all_records(conn).iloc[0]["score"] == 9.0
    assert delete_record(conn, 1) == 1
    assert count_records(conn) == 2
    conn.close()


def test_unknown_record_column_is_rejected(tmp_path):
    conn = make_records(tmp_path)
    try:
        search_records(conn, "score; DROP TABLE records", "x")
    except ValueError:
        pass
    else:
        raise AssertionError("An unknown column should be rejected.")
    conn.close()


def test_data_summary_includes_rows_columns_and_categories():
    df = pd.DataFrame({"kind": ["cat", "cat", "dog"], "score": [1, 2, 3]})
    summary = build_data_summary(df)
    assert "3 rows" in summary
    assert "kind" in summary
    assert "cat: 2" in summary


def test_ai_call_uses_fake_client_without_network():
    class FakeClient:
        def __init__(self):
            self.chat = self
            self.completions = self
            self.sent = None

        def create(self, **kwargs):
            self.sent = kwargs["messages"]
            message = type("Message", (), {"content": "fake answer"})()
            choice = type("Choice", (), {"message": message})()
            return type("Response", (), {"choices": [choice]})()

    client = FakeClient()
    answer = ask_ai("How many rows?", pd.DataFrame({"score": [1, 2]}), client=client)
    assert answer == "fake answer"
    assert client.sent[-1] == {"role": "user", "content": "How many rows?"}


def test_ai_without_key_returns_a_helpful_message():
    answer = ask_ai("Hello", pd.DataFrame({"score": [1]}))
    assert "No API key" in answer
