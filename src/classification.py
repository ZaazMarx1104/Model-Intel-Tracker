from __future__ import annotations

from config.settings import FAMILY_CONFIG


def publisher_from_model_id(model_id: str) -> str:
    """Return the Hub namespace; un-namespaced IDs use an explicit marker."""
    return model_id.split("/", 1)[0] if "/" in model_id else "unknown"


def classify_model(model_id: str, requested_family: str | None = None) -> tuple[str, bool]:
    """Classify a model using its ID and the query that discovered it."""
    publisher = publisher_from_model_id(model_id)
    lowered = model_id.casefold()

    family = requested_family
    if family not in FAMILY_CONFIG:
        family = next(
            (name for name, cfg in FAMILY_CONFIG.items() if cfg["query"] in lowered),
            "Unknown",
        )

    official = (
        family in FAMILY_CONFIG
        and publisher.casefold()
        in {name.casefold() for name in FAMILY_CONFIG[family]["official_publishers"]}
    )
    return family, official
