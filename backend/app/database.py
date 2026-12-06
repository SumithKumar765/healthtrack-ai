import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import List

from app.schemas import ConditionPrediction, SavedResultItem

DB_PATH = Path(__file__).resolve().parent.parent / "healthtrack.db"


def init_db(db_path: Path = DB_PATH) -> None:
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS saved_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                symptoms_json TEXT NOT NULL,
                predictions_json TEXT NOT NULL
            )
            """
        )
        conn.commit()


def save_result(
    symptoms: List[str],
    predictions: List[ConditionPrediction],
    db_path: Path = DB_PATH,
) -> SavedResultItem:
    created_at = datetime.now(timezone.utc).isoformat()
    symptoms_json = json.dumps(symptoms)
    predictions_json = json.dumps([p.model_dump() for p in predictions])

    with sqlite3.connect(db_path) as conn:
        cursor = conn.execute(
            """
            INSERT INTO saved_results (created_at, symptoms_json, predictions_json)
            VALUES (?, ?, ?)
            """,
            (created_at, symptoms_json, predictions_json),
        )
        conn.commit()
        row_id = cursor.lastrowid

    return SavedResultItem(
        id=int(row_id),
        created_at=created_at,
        symptoms=symptoms,
        predictions=predictions,
    )


def list_results(db_path: Path = DB_PATH) -> List[SavedResultItem]:
    with sqlite3.connect(db_path) as conn:
        rows = conn.execute(
            """
            SELECT id, created_at, symptoms_json, predictions_json
            FROM saved_results
            ORDER BY id DESC
            """
        ).fetchall()

    items: List[SavedResultItem] = []
    for row_id, created_at, symptoms_json, predictions_json in rows:
        items.append(
            SavedResultItem(
                id=row_id,
                created_at=created_at,
                symptoms=json.loads(symptoms_json),
                predictions=[
                    ConditionPrediction(**p) for p in json.loads(predictions_json)
                ],
            )
        )
    return items


def delete_result(result_id: int, db_path: Path = DB_PATH) -> bool:
    with sqlite3.connect(db_path) as conn:
        cursor = conn.execute(
            "DELETE FROM saved_results WHERE id = ?",
            (result_id,),
        )
        conn.commit()
        return cursor.rowcount > 0