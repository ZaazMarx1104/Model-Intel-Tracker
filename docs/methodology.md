# Discovery methodology

The ingestion command runs a broad Hugging Face search plus an official-publisher search for each supported family, requests complete repository metadata, and records the UTC discovery timestamp. This ensures that community activity cannot crowd official releases out of a small result window. Results are normalized before an atomic SQLite upsert keyed by the exact Hub model ID.

Official status is based on an exact, explicit publisher namespace allowlist. Every other result is treated as a community repository. This is a publisher classification, not proof that a repository is a fine-tune or quantization. Establishing upstream ancestry requires model-card and configuration evidence and is reserved for the next milestone.

The database preserves the first discovery timestamp on updates while refreshing mutable Hub metadata. Repeated runs therefore update records without increasing the row count for an unchanged set of model IDs.
