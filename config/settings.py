from __future__ import annotations

import os
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
DATABASE_PATH = Path(os.getenv("MODEL_TRACKER_DB", ROOT_DIR / "data" / "models.db"))

FAMILY_CONFIG = {
    "Nemotron": {"query": "nemotron", "official_publishers": {"nvidia"}},
    "Llama": {"query": "llama", "official_publishers": {"meta-llama"}},
    "Qwen": {"query": "qwen", "official_publishers": {"Qwen"}},
    "DeepSeek": {"query": "deepseek", "official_publishers": {"deepseek-ai"}},
    "Gemma": {"query": "gemma", "official_publishers": {"google"}},
    "Mistral": {"query": "mistral", "official_publishers": {"mistralai"}},
}
