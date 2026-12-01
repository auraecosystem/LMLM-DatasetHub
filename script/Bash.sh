cd lmlm_claude_dataset_toolkit

# Download the complete dataset
python lmlm_dataset.py download \
  --out data/raw

# Audit all training splits
python lmlm_dataset.py audit \
  data/raw/full_train.jsonl \
  data/raw/full_train_no_reasoning.jsonl \
  data/raw/instruct_train.jsonl \
  --report reports/audit.json

# Prepare instruction training data
python lmlm_dataset.py prepare \
  data/raw/instruct_train.jsonl \
  --out data/processed/instruct.jsonl

# Prepare coding training data
python lmlm_dataset.py prepare \
  data/raw/code_train.jsonl \
  --out data/processed/code.jsonl
