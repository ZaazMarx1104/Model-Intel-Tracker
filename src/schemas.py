from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(slots=True)
class ModelRecord:
    model_id: str
    publisher: str
    family: str
    is_official: bool
    source_url: str
    discovered_at: str
    last_modified: str | None = None
    created_at: str | None = None
    pipeline_tag: str | None = None
    library_name: str | None = None
    likes: int | None = None
    downloads: int | None = None
    gated: str | None = None
    private: bool = False
    tags_json: str = "[]"

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)

