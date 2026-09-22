from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Iterable

from huggingface_hub import HfApi

from config.settings import FAMILY_CONFIG
from src.classification import classify_model, publisher_from_model_id
from src.schemas import ModelRecord


def _iso(value: object) -> str | None:
    if value is None:
        return None
    if hasattr(value, "isoformat"):
        return value.isoformat()  # type: ignore[union-attr]
    return str(value)


def normalize_model(model: object, family: str, discovered_at: str) -> ModelRecord:
    model_id = str(getattr(model, "id"))
    classified_family, official = classify_model(model_id, family)
    gated_value = getattr(model, "gated", None)
    return ModelRecord(
        model_id=model_id,
        publisher=publisher_from_model_id(model_id),
        family=classified_family,
        is_official=official,
        source_url=f"https://huggingface.co/{model_id}",
        discovered_at=discovered_at,
        last_modified=_iso(getattr(model, "last_modified", None)),
        created_at=_iso(getattr(model, "created_at", None)),
        pipeline_tag=getattr(model, "pipeline_tag", None),
        library_name=getattr(model, "library_name", None),
        likes=getattr(model, "likes", None),
        downloads=getattr(model, "downloads", None),
        gated=None if gated_value is None else str(gated_value),
        private=bool(getattr(model, "private", False)),
        tags_json=json.dumps(sorted(getattr(model, "tags", None) or [])),
    )


def discover_models(
    *,
    limit_per_family: int = 100,
    token: str | None = None,
    api: HfApi | None = None,
    families: Iterable[str] | None = None,
) -> list[ModelRecord]:
    """Discover Hub repositories for configured families and normalize records."""
    if limit_per_family < 1:
        raise ValueError("limit_per_family must be at least 1")
    client = api or HfApi(token=token)
    selected = list(families or FAMILY_CONFIG)
    unknown = set(selected) - set(FAMILY_CONFIG)
    if unknown:
        raise ValueError(f"Unknown families: {', '.join(sorted(unknown))}")

    discovered_at = datetime.now(timezone.utc).isoformat()
    records: dict[str, ModelRecord] = {}
    for family in selected:
        config = FAMILY_CONFIG[family]
        searches = [
            {"search": config["query"]},
            *({"search": config["query"], "author": publisher}
              for publisher in sorted(config["official_publishers"])),
        ]
        for search in searches:
            models = client.list_models(
                **search,
                limit=limit_per_family,
                full=True,
                sort="lastModified",
            )
            for model in models:
                record = normalize_model(model, family, discovered_at)
                records.setdefault(record.model_id, record)
    return list(records.values())
