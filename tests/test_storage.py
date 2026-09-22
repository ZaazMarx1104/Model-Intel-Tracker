from src.schemas import ModelRecord
from src.storage import ModelStore


def make_record(downloads=1):
    return ModelRecord(
        model_id="meta-llama/Llama-test", publisher="meta-llama", family="Llama",
        is_official=True, source_url="https://huggingface.co/meta-llama/Llama-test",
        discovered_at="2026-09-22T00:00:00+00:00", downloads=downloads,
    )


def test_repeated_ingestion_does_not_duplicate_model_ids(tmp_path):
    store = ModelStore(tmp_path / "models.db")
    store.upsert_many([make_record(1)])
    store.upsert_many([make_record(2)])
    assert store.count() == 1
    with store.connect() as connection:
        assert connection.execute("SELECT downloads FROM models").fetchone()[0] == 2

