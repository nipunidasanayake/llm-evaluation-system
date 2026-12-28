import gc
from pathlib import Path

from streamlit.testing.v1 import AppTest

from src.database import db_connection
from src.database.db_operations import import_csv_dataset, save_human_evaluation, save_llm_evaluation


def test_overview_renders_with_one_human_llm_pair(tmp_path, monkeypatch):
    monkeypatch.setattr(db_connection, "DATABASE_PATH", tmp_path / "dashboard.db")
    project_root = Path(__file__).resolve().parents[1]

    db_connection.initialize_database()
    import_csv_dataset(
        project_root / "data" / "raw" / "questions.csv",
        project_root / "data" / "raw" / "responses.csv",
    )
    save_human_evaluation("R001", "reviewer_test", {
        "accuracy": 5,
        "relevance": 4,
        "clarity": 4,
        "completeness": 3,
    })
    save_llm_evaluation("R001", {
        "accuracy": 5,
        "relevance": 5,
        "clarity": 4,
        "completeness": 4,
        "justification": "Test evaluation",
    })

    app = AppTest.from_file(str(project_root / "app.py"), default_timeout=30).run()
    assert not app.exception

    del app
    gc.collect()
