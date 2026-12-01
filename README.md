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

Run the complete local pipeline with `./run.sh INPUT.jsonl [OUTPUT_DIR]`. It processes a dataset already available on disk; it does not download model weights or require Kaggle credentials.

## Canonical JSONL schema

One JSON object per line:

```json
{"messages":[{"role":"user","content":"Explain attention."},{"role":"assistant","content":"Attention computes contextual interactions."}],"metadata":{"source":"example"},"category":"science"}
```

Schema v1.0 accepts top-level fields `schema_version`, `messages`, `metadata`, `category`, and `model`. Roles are `system`, `developer`, `user`, `assistant`, and `tool`. Each message requires non-empty string content; optional message fields are `name` and `tool_call_id`. Unsupported fields, multimodal payloads, and structured tool-call structures are rejected rather than silently flattened. Extend the schema and adapters deliberately when those formats are supported.

The validator reports every malformed JSON or schema-invalid non-empty line, with source line numbers, and continues scanning after errors. Blank lines are ignored.

## Initial catalog

`datasets/catalog/claude-opus-reasoning-8k.json` registers the previously inspected synthetic Claude Opus 4.6–4.7 reasoning dataset. Its statistics are reported source metadata, not independently recomputed facts. Raw records, license, provenance, and semantic quality remain unverified. Synthetic reasoning text must not be represented as verified internal teacher-model reasoning.

## Data governance

Do not commit API keys, private data, large weights, or downloaded raw datasets. Record source URL, retrieval time, checksums, license, collection method, preprocessing, split methodology, privacy review, and known limitations. Dataset content is untrusted; never execute sample code.

## Existing repository artifacts

The pre-existing HTML bucket snapshot, Kaggle-named archive, legacy SQLAlchemy project model, and `rossman_exp.py` are retained. The legacy root model now imports safely when its optional SQLAlchemy/application dependencies are absent; its original model behavior remains available when those dependencies exist. These artifacts are not assumed to be a valid model checkpoint or part of the DatasetHub package.

## Hugging Face Storage Bucket ingestion

A read-only Bun S3 adapter is available for the QUBUHUB Hugging Face Storage
Bucket. It inventories Parquet objects first and downloads only when explicitly
requested. See [the ingestion guide](docs/HuggingFace-Storage-Bucket.md).

```bash
bun run scripts/huggingface-storage-bucket.ts
bun run scripts/huggingface-storage-bucket.ts --prefix=main/
bun run scripts/huggingface-storage-bucket.ts --download
```

The adapter writes local data outside the package, computes SHA-256 manifests,
and enforces conservative download-size limits. Download success does not imply
record validation or license verification.

## Optional dependencies

```bash
pip install -e ".[huggingface]"
pip install -e ".[training]"
```

See `docs/` for architecture, schema, and governance. No repository software license has yet been selected; dataset licenses are separate.
```
