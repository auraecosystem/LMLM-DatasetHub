
#!/usr/bin/env bash
set -Eeuo pipefail

MODEL_URL="https://www.kaggle.com/api/v1/models/web4app/claudeopus/transformers/default/1/download"
OUTPUT_DIR="$HOME/Downloads"
OUTPUT_FILE="$OUTPUT_DIR/model.tar.gz"

mkdir -p "$OUTPUT_DIR"

echo "Downloading Claude Opus Transformers artifact..."

curl --fail --location \
  --retry 3 \
  --retry-delay 3 \
  --progress-bar \
  --output "$OUTPUT_FILE" \
  "$MODEL_URL"

echo "Download completed."

ls -lh "$OUTPUT_FILE"

echo "Checking archive..."
tar -tzf "$OUTPUT_FILE" >/dev/null

echo "Archive integrity check passed."

git clone https://github.com/auraecosystem/LMLM-DatasetHub.git
cd LMLM-DatasetHub

python -m venv .venv
source .venv/bin/activate

pip install -e ".[dev]"

pytest -q
ruff check src tests

lmlm-dataset validate train.jsonl

lmlm-dataset stats train.jsonl

lmlm-dataset normalize train.jsonl \
  --output data/processed/train.jsonl

lmlm-dataset manifest train.jsonl \
  --dataset-id claude-opus-reasoning-8k \
  --output reports/manifest.json
export KAGGLE_USERNAME="your_username"
export KAGGLE_KEY="your_api_key"

curl --fail --location \
  -u "$KAGGLE_USERNAME:$KAGGLE_KEY" \
  -o ~/Downloads/model.tar.gz \
  https://www.kaggle.com/api/v1/models/web4app/claudeopus/transformers/default/1/download

mkdir -p ~/Models/ClaudeOpus

tar -xzf ~/Downloads/model.tar.gz \
  -C ~/Models/ClaudeOpus

#!/usr/bin/env bash
set -Eeuo pipefail

MODEL_URL="https://www.kaggle.com/api/v1/models/web4app/claudeopus/transformers/default/1/download"
OUTPUT_DIR="$HOME/Downloads"
OUTPUT_FILE="$OUTPUT_DIR/model.tar.gz"

mkdir -p "$OUTPUT_DIR"

echo "Downloading Claude Opus Transformers artifact..."

curl --fail --location \
  --retry 3 \
  --retry-delay 3 \
  --progress-bar \
  --output "$OUTPUT_FILE" \
  "$MODEL_URL"

echo "Download completed."

ls -lh "$OUTPUT_FILE"

echo "Checking archive..."
tar -tzf "$OUTPUT_FILE" >/dev/null

echo "Archive integrity check passed."

find ~/Models/ClaudeOpus -type f
