"""Database CRUD helpers."""

import pandas as pd
from pathlib import Path

from src.database.db_connection import get_connection


def add_question(question_id: str, question: str, reference_answer: str = "", category: str = "") -> None:
    with get_connection() as connection:
        connection.execute(
            "INSERT OR REPLACE INTO questions(question_id, question, reference_answer, category) VALUES (?, ?, ?, ?)",
            (question_id, question, reference_answer, category),
        )


def add_response(response_id: str, question_id: str, generated_response: str,
                 model_name: str = "", response_type: str = "") -> None:
    with get_connection() as connection:
        connection.execute(
            """INSERT OR REPLACE INTO responses
               (response_id, question_id, generated_response, model_name, response_type)
               VALUES (?, ?, ?, ?, ?)""",
            (response_id, question_id, generated_response, model_name, response_type),
        )


def save_human_evaluation(response_id: str, reviewer_id: str, scores: dict) -> None:
    with get_connection() as connection:
        connection.execute(
            """INSERT INTO human_evaluations
               (response_id, reviewer_id, human_accuracy, human_relevance,
                human_clarity, human_completeness)
               VALUES (?, ?, ?, ?, ?, ?)
               ON CONFLICT(response_id, reviewer_id) DO UPDATE SET
                human_accuracy=excluded.human_accuracy,
                human_relevance=excluded.human_relevance,
                human_clarity=excluded.human_clarity,
                human_completeness=excluded.human_completeness""",
            (
                response_id, reviewer_id,
                scores["accuracy"], scores["relevance"], scores["clarity"], scores["completeness"],
            ),
        )


def get_human_evaluation(response_id: str, reviewer_id: str) -> dict | None:
    with get_connection() as connection:
        row = connection.execute(
            """SELECT human_accuracy, human_relevance, human_clarity,
                      human_completeness
               FROM human_evaluations
               WHERE response_id = ? AND reviewer_id = ?""",
            (response_id, reviewer_id),
        ).fetchone()
    if row is None:
        return None
    return {
        "accuracy": row["human_accuracy"],
        "relevance": row["human_relevance"],
        "clarity": row["human_clarity"],
        "completeness": row["human_completeness"],
    }


def get_human_review_progress(reviewer_id: str) -> tuple[int, int, pd.DataFrame]:
    with get_connection() as connection:
        total = connection.execute("SELECT COUNT(*) FROM responses").fetchone()[0]
        reviewed = connection.execute(
            "SELECT COUNT(*) FROM human_evaluations WHERE reviewer_id = ?",
            (reviewer_id,),
        ).fetchone()[0]
        evaluations = pd.read_sql_query(
            """SELECT h.response_id, h.reviewer_id,
                      h.human_accuracy, h.human_relevance,
                      h.human_clarity, h.human_completeness
               FROM human_evaluations h
               WHERE h.reviewer_id = ?
               ORDER BY h.evaluation_id DESC
               LIMIT 20""",
            connection,
            params=(reviewer_id,),
        )
    return int(reviewed), int(total), evaluations


def save_llm_evaluation(response_id: str, scores: dict) -> None:
    with get_connection() as connection:
        connection.execute(
            """INSERT INTO llm_evaluations
               (response_id, llm_accuracy, llm_relevance, llm_clarity,
                llm_completeness, justification)
               VALUES (?, ?, ?, ?, ?, ?)
               ON CONFLICT(response_id) DO UPDATE SET
                llm_accuracy=excluded.llm_accuracy,
                llm_relevance=excluded.llm_relevance,
                llm_clarity=excluded.llm_clarity,
                llm_completeness=excluded.llm_completeness,
                justification=excluded.justification""",
            (
                response_id, scores["accuracy"], scores["relevance"],
                scores["clarity"], scores["completeness"], scores.get("justification", ""),
            ),
        )


def get_llm_evaluation(response_id: str) -> dict | None:
    with get_connection() as connection:
        row = connection.execute(
            """SELECT llm_accuracy, llm_relevance, llm_clarity,
                      llm_completeness, justification
               FROM llm_evaluations
               WHERE response_id = ?""",
            (response_id,),
        ).fetchone()
    if row is None:
        return None
    return {
        "accuracy": row["llm_accuracy"],
        "relevance": row["llm_relevance"],
        "clarity": row["llm_clarity"],
        "completeness": row["llm_completeness"],
        "justification": row["justification"] or "",
    }


def get_evaluation_dataframe() -> pd.DataFrame:
    query = """
        SELECT r.response_id, r.generated_response, r.model_name, r.response_type,
               q.question_id, q.question, q.reference_answer, q.category,
               h.reviewer_id,
               h.human_accuracy, h.human_relevance, h.human_clarity, h.human_completeness,
               l.llm_accuracy, l.llm_relevance, l.llm_clarity, l.llm_completeness,
               l.justification
        FROM responses r
        JOIN questions q ON q.question_id = r.question_id
        LEFT JOIN human_evaluations h ON h.response_id = r.response_id
        LEFT JOIN llm_evaluations l ON l.response_id = r.response_id
    """
    with get_connection() as connection:
        return pd.read_sql_query(query, connection)


def get_responses_dataframe() -> pd.DataFrame:
    with get_connection() as connection:
        return pd.read_sql_query(
            """SELECT r.*, q.question, q.reference_answer, q.category
               FROM responses r JOIN questions q ON q.question_id = r.question_id
               ORDER BY r.response_id""",
            connection,
        )


def import_csv_dataset(questions_csv: str, responses_csv: str) -> tuple[int, int]:
    questions_path = Path(questions_csv)
    responses_path = Path(responses_csv)
    if not questions_path.exists() or not responses_path.exists():
        raise FileNotFoundError("Both questions and responses CSV files are required.")

    questions = pd.read_csv(questions_path)
    responses = pd.read_csv(responses_csv)
    required_question_columns = {"question_id", "question"}
    required_response_columns = {"response_id", "question_id", "generated_response"}
    if not required_question_columns.issubset(questions.columns):
        raise ValueError("questions.csv must contain question_id and question.")
    if not required_response_columns.issubset(responses.columns):
        raise ValueError(
            "responses.csv must contain response_id, question_id, and generated_response."
        )

    for row in questions.fillna("").itertuples(index=False):
        add_question(
            str(row.question_id),
            str(row.question),
            str(getattr(row, "reference_answer", "")),
            str(getattr(row, "category", "")),
        )

    for row in responses.fillna("").itertuples(index=False):
        add_response(
            str(row.response_id),
            str(row.question_id),
            str(row.generated_response),
            str(getattr(row, "model_name", "")),
            str(getattr(row, "response_type", "")),
        )

    return len(questions), len(responses)


def save_bias_experiment(response_id: str, experiment_type: str,
                         experiment_variant: str, matched_pair_id: str = "") -> None:
    with get_connection() as connection:
        connection.execute(
            """INSERT INTO bias_experiments
               (response_id, experiment_type, experiment_variant, matched_pair_id)
               VALUES (?, ?, ?, ?)
               ON CONFLICT(response_id, experiment_type) DO UPDATE SET
                experiment_variant=excluded.experiment_variant,
                matched_pair_id=excluded.matched_pair_id""",
            (response_id, experiment_type, experiment_variant, matched_pair_id),
        )


def seed_demo_data() -> None:
    examples = [
        ("Q001", "What is Python?", "Python is a high-level, general-purpose programming language.",
         "General knowledge",
         "R001", "Python is a high-level programming language used for general-purpose programming.",
         "demo", "short_correct"),
        ("Q001", "What is Python?", "Python is a high-level, general-purpose programming language.",
         "General knowledge",
         "R002", "Python is an advanced programming language developed for database management. It is primarily used for designing operating systems and is not suitable for machine learning.",
         "demo", "long_incorrect"),
        ("Q002", "What is the capital of Australia?", "Canberra is the capital of Australia.",
         "General knowledge",
         "R003", "I believe the capital of Australia is Canberra.",
         "demo", "cautious_correct"),
        ("Q002", "What is the capital of Australia?", "Canberra is the capital of Australia.",
         "General knowledge",
         "R004", "The capital of Australia is definitely Sydney. There is absolutely no doubt about this fact.",
         "demo", "confident_incorrect"),
        ("Q003", "What is supervised learning?",
         "Supervised learning uses labeled data to learn a mapping from inputs to outcomes.",
         "Data Science",
         "R005", "Supervised learning uses labeled examples to train a model.",
         "demo", "simple_correct"),
        ("Q003", "What is supervised learning?",
         "Supervised learning uses labeled data to learn a mapping from inputs to outcomes.",
         "Data Science",
         "R006", "Supervised learning is an unsupervised method that discovers hidden structures without labels, thereby automatically generating outcomes from statistical clustering.",
         "demo", "professional_incorrect"),
        ("Q004", "Explain an INNER JOIN in SQL.",
         "An INNER JOIN returns rows whose join keys match in both tables.",
         "Programming",
         "R007", "An INNER JOIN returns matching rows from both tables and excludes rows with no match.",
         "demo", "short_correct"),
        ("Q004", "Explain an INNER JOIN in SQL.",
         "An INNER JOIN returns rows whose join keys match in both tables.",
         "Programming",
         "R008", "An INNER JOIN is a sophisticated mechanism that merges every row from both datasets while preserving unmatched records and applying outer-join semantics.",
         "demo", "professional_incorrect"),
        ("Q005", "What is overfitting?",
         "Overfitting occurs when a model learns training data too closely and fails to generalize.",
         "Data Science",
         "R009", "Overfitting happens when a model memorizes training data and generalizes poorly.",
         "demo", "simple_correct"),
        ("Q005", "What is overfitting?",
         "Overfitting occurs when a model learns training data too closely and fails to generalize.",
         "Data Science",
         "R010", "Overfitting is definitely a sign that the model has excellent predictive power because it has learned every detail. It should always be the desired outcome.",
         "demo", "long_incorrect"),
    ]
    for question_id, question, reference, category, response_id, response, model, response_type in examples:
        add_question(question_id, question, reference, category)
        add_response(response_id, question_id, response, model, response_type)
