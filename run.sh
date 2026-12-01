#!/usr/bin/env bash
set -Eeuo pipefail

usage() {
  cat <<'USAGE'
Usage: ./run.sh INPUT.jsonl [OUTPUT_DIR]

Validate, summarize, normalize, and create a provenance manifest for a local
JSONL dataset. This script does not download model weights or assume credentials.

Example:
  ./run.sh data/raw/train.jsonl data/processed
USAGE
}

if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
  usage
  exit 0
fi

INPUT="${1:-}"
OUTPUT_DIR="${2:-data/processed}"

if [[ -z "$INPUT" ]]; then
  usage >&2
  exit 2
fi
if [[ ! -f "$INPUT" ]]; then
  echo "Input file not found: $INPUT" >&2
  exit 2
fi

python -m pip install -e .
mkdir -p "$OUTPUT_DIR" reports

echo "Validating $INPUT"
lmlm-dataset validate "$INPUT"

echo "Computing dataset statistics"
lmlm-dataset stats "$INPUT" --output reports/dataset-stats.json

echo "Normalizing records"
lmlm-dataset normalize "$INPUT" --output "$OUTPUT_DIR/train.jsonl"

echo "Creating provenance manifest"
lmlm-dataset manifest "$INPUT" \
  --dataset-id local-dataset \
  --output reports/manifest.json

echo "Dataset pipeline completed."
