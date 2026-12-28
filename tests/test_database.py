"""Tests for database operations."""

from src.database.db_connection import initialize_database
from src.database.db_operations import (
    save_bias_experiment,
    save_human_evaluation,
    get_human_evaluation,
)
from src.database import db_connection


def test_database_initialization(tmp_path):
    initialize_database()
    assert True


def test_human_evaluation_round_trip(tmp_path, monkeypatch):
    database_path = tmp_path / "human_evaluation.db"
    monkeypatch.setattr(db_connection, "DATABASE_PATH", database_path)
    db_connection.initialize_database()

    with db_connection.get_connection() as connection:
        connection.execute(
            "INSERT INTO questions (question_id, question) VALUES (?, ?)",
            ("Q_TEST", "Test question"),
        )
        connection.execute(
            """INSERT INTO responses
               (response_id, question_id, generated_response)
               VALUES (?, ?, ?)""",
            ("R_TEST", "Q_TEST", "Test response"),
        )

    save_human_evaluation("R_TEST", "reviewer_test", {
        "accuracy": 5,
        "relevance": 4,
        "clarity": 3,
        "completeness": 2,
    })

    assert get_human_evaluation("R_TEST", "reviewer_test") == {
        "accuracy": 5,
        "relevance": 4,
        "clarity": 3,
        "completeness": 2,
    }
