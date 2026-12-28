"""SQLite database connection and schema helpers."""

import sqlite3
from pathlib import Path

from config.settings import DATABASE_PATH


def get_connection() -> sqlite3.Connection:
    Path(DATABASE_PATH).parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database() -> None:
    with get_connection() as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS questions (
                question_id TEXT PRIMARY KEY,
                question TEXT NOT NULL,
                reference_answer TEXT,
                category TEXT
            );

            CREATE TABLE IF NOT EXISTS responses (
                response_id TEXT PRIMARY KEY,
                question_id TEXT NOT NULL,
                generated_response TEXT NOT NULL,
                model_name TEXT,
                response_type TEXT,
                FOREIGN KEY(question_id) REFERENCES questions(question_id)
            );

            CREATE TABLE IF NOT EXISTS human_evaluations (
                evaluation_id INTEGER PRIMARY KEY AUTOINCREMENT,
                response_id TEXT NOT NULL,
                reviewer_id TEXT NOT NULL,
                human_accuracy INTEGER NOT NULL CHECK(human_accuracy BETWEEN 1 AND 5),
                human_relevance INTEGER NOT NULL CHECK(human_relevance BETWEEN 1 AND 5),
                human_clarity INTEGER NOT NULL CHECK(human_clarity BETWEEN 1 AND 5),
                human_completeness INTEGER NOT NULL CHECK(human_completeness BETWEEN 1 AND 5),
                UNIQUE(response_id, reviewer_id),
                FOREIGN KEY(response_id) REFERENCES responses(response_id)
            );

            CREATE TABLE IF NOT EXISTS llm_evaluations (
                evaluation_id INTEGER PRIMARY KEY AUTOINCREMENT,
                response_id TEXT NOT NULL UNIQUE,
                llm_accuracy INTEGER NOT NULL CHECK(llm_accuracy BETWEEN 1 AND 5),
                llm_relevance INTEGER NOT NULL CHECK(llm_relevance BETWEEN 1 AND 5),
                llm_clarity INTEGER NOT NULL CHECK(llm_clarity BETWEEN 1 AND 5),
                llm_completeness INTEGER NOT NULL CHECK(llm_completeness BETWEEN 1 AND 5),
                justification TEXT,
                FOREIGN KEY(response_id) REFERENCES responses(response_id)
            );

            CREATE TABLE IF NOT EXISTS bias_experiments (
                experiment_id INTEGER PRIMARY KEY AUTOINCREMENT,
                response_id TEXT NOT NULL,
                experiment_type TEXT NOT NULL CHECK(
                    experiment_type IN ('length', 'confidence', 'style')
                ),
                experiment_variant TEXT NOT NULL,
                matched_pair_id TEXT,
                FOREIGN KEY(response_id) REFERENCES responses(response_id),
                UNIQUE(response_id, experiment_type)
            );
            """
        )
