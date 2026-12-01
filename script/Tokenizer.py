from transformers import AutoTokenizer
from datasets import load_dataset

TOKENIZER_PATH = "./LmlmTokenizer"

tokenizer = AutoTokenizer.from_pretrained(
    TOKENIZER_PATH
)

dataset = load_dataset(
    "json",
    data_files="data/processed/instruct.jsonl",
    split="train"
)

def tokenize_conversation(example):
    rendered = tokenizer.apply_chat_template(
        example["messages"],
        tokenize=False,
        add_generation_prompt=False
    )

    return tokenizer(
        rendered,
        truncation=True,
        max_length=2048
    )

tokenized = dataset.map(
    tokenize_conversation,
    remove_columns=dataset.column_names
)

print(tokenized[0])
