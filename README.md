# Open Model Intelligence Tracker

A CPU-friendly Python application that discovers emerging open-model repositories on the Hugging Face Hub, distinguishes official publishers from community repositories, stores normalized metadata in SQLite, and presents it in a searchable Streamlit dashboard.

Milestone 1 tracks Nemotron, Llama, Qwen, DeepSeek, Gemma, and Mistral. It gathers metadata only; it does not download or run model weights.

## Requirements

- Python 3.11 or newer
- Internet access for ingestion
- Optional Hugging Face token for higher API limits and gated repository metadata

## Setup

PowerShell:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Optionally copy `.env.example` values into your shell environment. The application does not load `.env` automatically, which avoids silently adding another dependency.

## Ingest models

```bash
python scripts/ingest_models.py --limit 100
```

`--limit` applies to each broad family search and each corresponding official-publisher search (duplicates are merged). Repeat the command safely: `model_id` is the SQLite primary key, and existing records are updated rather than duplicated. Use `--family Llama` one or more times to restrict a run, or `--database path/to/models.db` to select another database.

## Run the dashboard

```bash
streamlit run app.py
```

The dashboard reads `data/models.db` and supports free-text model/publisher search, family filtering, official/community filtering, and direct Hugging Face source links.

## Test

```bash
pytest -q
```

Tests use a fake Hub client and temporary databases, so they run without network access.

## Classification methodology

Each search result is attached to the family query that found it. A repository is considered official only when its namespace exactly matches the configured publisher allowlist:

| Family | Official namespace |
| --- | --- |
| Nemotron | `nvidia` |
| Llama | `meta-llama` |
| Qwen | `Qwen` |
| DeepSeek | `deepseek-ai` |
| Gemma | `google` |
| Mistral | `mistralai` |

All other namespaces are labeled community. This deliberately conservative rule prevents a family name in a repository title from being treated as publisher verification. Search matching is broad and can contain false positives; Milestone 2 will add model-card extraction and stronger ancestry validation.

## Data captured

For each repository, the tracker records model ID, publisher namespace, family, official/community status, Hugging Face URL, discovery time, creation/modification time when available, task, library, likes, downloads, gating/privacy flags, and tags.

## Current scope

This repository implements Milestone 1 of the product requirements. Technical specification extraction, memory estimates, comparisons, evidence-grounded LLM reports, and scheduled monitoring are intentionally deferred.
