from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Iterable

from src.schemas import ModelRecord


SCHEMA = """
CREATE TABLE IF NOT EXISTS models (
    model_id TEXT PRIMARY KEY,
    publisher TEXT NOT NULL,
    family TEXT NOT NULL,
    is_official INTEGER NOT NULL CHECK (is_official IN (0, 1)),
    source_url TEXT NOT NULL,
    discovered_at TEXT NOT NULL,
    last_modified TEXT,
    created_at TEXT,
    pipeline_tag TEXT,
    library_name TEXT,
    likes INTEGER,
    downloads INTEGER,
    gated TEXT,
    private INTEGER NOT NULL DEFAULT 0 CHECK (private IN (0, 1)),
    tags_json TEXT NOT NULL DEFAULT '[]'
);
CREATE INDEX IF NOT EXISTS idx_models_family ON models(family);
CREATE INDEX IF NOT EXISTS idx_models_publisher ON models(publisher);
"""

UPSERT = """
INSERT INTO models (
    model_id, publisher, family, is_official, source_url, discovered_at,
    last_modified, created_at, pipeline_tag, library_name, likes, downloads,
    gated, private, tags_json
) VALUES (
    :model_id, :publisher, :family, :is_official, :source_url, :discovered_at,
    :last_modified, :created_at, :pipeline_tag, :library_name, :likes, :downloads,
    :gated, :private, :tags_json
)
ON CONFLICT(model_id) DO UPDATE SET
    publisher=excluded.publisher,
    family=excluded.family,
    is_official=excluded.is_official,
    source_url=excluded.source_url,
    last_modified=excluded.last_modified,
    created_at=COALESCE(excluded.created_at, models.created_at),
    pipeline_tag=excluded.pipeline_tag,
    library_name=excluded.library_name,
    likes=excluded.likes,
    downloads=excluded.downloads,
    gated=excluded.gated,
    private=excluded.private,
    tags_json=excluded.tags_json
"""


class ModelStore:
    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        return connection

    def initialize(self) -> None:
        with self.connect() as connection:
            connection.executescript(SCHEMA)

    def upsert_many(self, records: Iterable[ModelRecord]) -> int:
        payload = [record.as_dict() for record in records]
        if not payload:
            return 0
        with self.connect() as connection:
            connection.executescript(SCHEMA)
            connection.executemany(UPSERT, payload)
        return len(payload)

    def count(self) -> int:
        self.initialize()
        with self.connect() as connection:
            return int(connection.execute("SELECT COUNT(*) FROM models").fetchone()[0])

