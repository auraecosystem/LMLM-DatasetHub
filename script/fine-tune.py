from datasets import load_dataset
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer
)
from trl import SFTConfig, SFTTrainer

MODEL_PATH = "./LMLM-Base"

tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)

model = AutoModelForCausalLM.from_pretrained(
    MODEL_PATH
)

dataset = load_dataset(
    "json",
    data_files="data/processed/instruct.jsonl",
    split="train"
)

def format_data(example):
    return {
        "text": tokenizer.apply_chat_template(
            example["messages"],
            tokenize=False,
            add_generation_prompt=False
        )
    }

dataset = dataset.map(format_data)

training_args = SFTConfig(
    output_dir="./LMLM-Claude-SFT",
    dataset_text_field="text",
    max_length=2048,
    per_device_train_batch_size=1,
    gradient_accumulation_steps=8,
    learning_rate=2e-5,
    num_train_epochs=1,
    logging_steps=10,
    save_steps=250,
    report_to="none"
)

trainer = SFTTrainer(
    model=model,
    args=training_args,
    train_dataset=dataset,
    processing_class=tokenizer
)

trainer.train()

trainer.save_model("./LMLM-Claude-SFT")
tokenizer.save_pretrained("./LMLM-Claude-SFT")
