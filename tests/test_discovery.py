from datetime import datetime, timezone
from types import SimpleNamespace

from src.discovery import discover_models, normalize_model


def test_normalize_model_preserves_metadata_and_source():
    model = SimpleNamespace(
        id="Qwen/Qwen3-8B", tags=["transformers", "text-generation"],
        last_modified=datetime(2026, 1, 1, tzinfo=timezone.utc), downloads=42,
        likes=7, pipeline_tag="text-generation", library_name="transformers",
        gated=False, private=False,
    )
    record = normalize_model(model, "Qwen", "2026-09-22T00:00:00+00:00")
    assert record.is_official is True
    assert record.source_url == "https://huggingface.co/Qwen/Qwen3-8B"
    assert record.downloads == 42


def test_discovery_deduplicates_results_from_queries():
    class FakeApi:
        calls = []

        def list_models(self, **kwargs):
            self.calls.append(kwargs)
            return [SimpleNamespace(id="user/shared-model", tags=[])]

    api = FakeApi()
    records = discover_models(api=api, families=["Llama", "Qwen"], limit_per_family=1)
    assert len(records) == 1
    assert any(call.get("author") == "meta-llama" for call in api.calls)
    assert any(call.get("author") == "Qwen" for call in api.calls)
