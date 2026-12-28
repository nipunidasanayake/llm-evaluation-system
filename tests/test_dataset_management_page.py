import gc
from pathlib import Path

from streamlit.testing.v1 import AppTest

from src.database import db_connection


def test_dataset_import_button_shows_success(tmp_path, monkeypatch):
    monkeypatch.setattr(db_connection, "DATABASE_PATH", tmp_path / "test.db")

    app = AppTest.from_file(
        str(Path(__file__).resolve().parents[1] / "pages" / "1_Dataset_Management.py"),
        default_timeout=30,
    ).run()
    app.button[0].click().run()

    assert not app.exception
    assert any("Imported 100 questions and 200 responses." in item.value for item in app.success)

    del app
    gc.collect()
