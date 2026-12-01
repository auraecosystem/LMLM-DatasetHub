#!/usr/bin/env bash
set -Eeuo pipefail

usage() {
  echo "Usage: $0 INPUT.jsonl [OUTPUT_DIR]" >&2
  echo "Runs DatasetHub validation, statistics, normalization, and manifest generation." >&2
}

INPUT="${1:-}"
OUTPUT_DIR="${2:-data/processed}"
if [[ -z "$INPUT" || ! -f "$INPUT" ]]; then
  usage
  exit 2
fi

python -m pip install -e .
mkdir -p "$OUTPUT_DIR" reports
lmlm-dataset validate "$INPUT"
lmlm-dataset stats "$INPUT" --output reports/dataset-stats.json
lmlm-dataset normalize "$INPUT" --output "$OUTPUT_DIR/train.jsonl"
lmlm-dataset manifest "$INPUT" --dataset-id local-dataset --output reports/manifest.json
