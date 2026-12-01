# LMLM-DatasetHub

**Author:** Seriki walter Yakub  
**Status:** Experimental — initial infrastructure

LMLM-DatasetHub is the dataset registry, ingestion, validation, preprocessing, provenance, evaluation, and export layer for the Large Multimodal Local Model (LMLM) ecosystem. It manages data artifacts; it does not implement model inference or contain model weights.

## Features

- Dataset catalog entries with explicit verification states.
- Streaming JSONL ingestion and chat-schema validation.
- Non-destructive normalization to a stable LMLM chat envelope.
- Exact duplicate detection, dataset statistics, and SHA-256 manifests.
- Optional Hugging Face adapter; optional downstream Transformers/TRL example.
- CLI and automated tests; no mandatory runtime dependencies.

## Quick start

Python 3.10+:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
lmlm-dataset validate path/to/train.jsonl
lmlm-dataset stats path/to/train.jsonl --output reports/stats.json
lmlm-dataset normalize path/to/train.jsonl --output data/processed/train.jsonl
pytest -q
```

Canonical JSONL record (one object per line):

```json
{"messages":[{"role":"user","content":"Explain attention."},{"role":"assistant","content":"Attention computes contextual interactions."}],"metadata":{"source":"example","category":"science"}}
```

Schema v1.0 accepts roles `system`, `developer`, `user`, `assistant`, and `tool`; each message must have non-empty string content. Multimodal payloads and structured tool calls require explicit adapters/schema extensions and are rejected rather than flattened.

## Initial catalog

`datasets/catalog/claude-opus-reasoning-8k.json` registers the previously inspected synthetic Claude Opus 4.6–4.7 reasoning dataset. Its statistics are reported source metadata, not independently recomputed facts. Raw records, license, provenance, and semantic quality remain unverified. Synthetic reasoning text must not be represented as verified internal teacher-model reasoning.

## Data governance

Do not commit API keys, private data, large weights, or downloaded raw datasets. Record source URL, retrieval time, checksums, license, collection method, preprocessing, split methodology, privacy review, and known limitations. Dataset content is untrusted; never execute sample code.

## Existing repository artifacts

The pre-existing HTML bucket snapshot, Kaggle-named archive, `__init__.py`, and `rossman_exp.py` are preserved unchanged. Their contents are not assumed to be a valid model checkpoint or part of this package.

## Optional dependencies

```bash
pip install -e ".[huggingface]"
pip install -e ".[training]"
```

See `docs/` for architecture, schema, and governance. No repository software license has yet been selected; dataset licenses are separate.
