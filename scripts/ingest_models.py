from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from config.settings import DATABASE_PATH, FAMILY_CONFIG
from src.discovery import discover_models
from src.storage import ModelStore


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Ingest Hugging Face model metadata.")
    parser.add_argument("--limit", type=int, default=100, help="Records per family")
    parser.add_argument("--database", type=Path, default=DATABASE_PATH)
    parser.add_argument("--family", action="append", choices=FAMILY_CONFIG, dest="families")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    records = discover_models(
        limit_per_family=args.limit,
        token=os.getenv("HF_TOKEN"),
        families=args.families,
    )
    store = ModelStore(args.database)
    processed = store.upsert_many(records)
    print(f"Processed {processed} records; database contains {store.count()} unique models.")


if __name__ == "__main__":
    main()

