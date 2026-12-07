"""Zero-cost SQLite demo storage. Switch to PostgreSQL for the extended build."""
import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
DB_PATH = Path(os.getenv("INTELLIOPT_DB", "data/intelliopt.db"))

def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(DB_PATH, timeout=10)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA journal_mode=WAL")
    db.execute("""CREATE TABLE IF NOT EXISTS observations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        request_id TEXT UNIQUE NOT NULL,
        created_at TEXT NOT NULL,
        cell_id TEXT NOT NULL,
        source TEXT NOT NULL,
        probability REAL NOT NULL,
        policy TEXT NOT NULL,
        metrics TEXT NOT NULL
    )""")
    db.commit()
    return db

def store(request_id, cell_id, source, probability, policy, metrics):
    with connect() as db:
        db.execute("""INSERT OR IGNORE INTO observations
        (request_id, created_at, cell_id, source, probability, policy, metrics)
        VALUES (?, ?, ?, ?, ?, ?, ?)""", (
            request_id, datetime.now(timezone.utc).isoformat(), cell_id, source, probability,
            json.dumps(policy), json.dumps(metrics)
        ))
        db.commit()
        row = db.execute("SELECT id FROM observations WHERE request_id=?", (request_id,)).fetchone()
        return int(row["id"])

def latest(limit=20):
    with connect() as db:
        rows = db.execute("SELECT * FROM observations ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        return [{**dict(r), "policy": json.loads(r["policy"]), "metrics": json.loads(r["metrics"])} for r in rows]
