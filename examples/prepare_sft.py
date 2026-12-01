"""Optional TRL SFT example; requires a compatible local causal LM."""
from datasets import load_dataset
from transformers import AutoModelForCausalLM, AutoTokenizer
from trl import SFTConfig, SFTTrainer

model_path = "./LMLM-Base"
tokenizer = AutoTokenizer.from_pretrained(model_path)
model = AutoModelForCausalLM.from_pretrained(model_path)
dataset = load_dataset("json", data_files="data/processed/train.jsonl", split="train")

def render(example):
    return {"text": tokenizer.apply_chat_template(
        example["messages"], tokenize=False, add_generation_prompt=False
    )}

dataset = dataset.map(render)
trainer = SFTTrainer(
    model=model,
    args=SFTConfig(output_dir="./outputs/lmlm-sft", dataset_text_field="text",
                   max_length=2048, per_device_train_batch_size=1,
                   gradient_accumulation_steps=8, learning_rate=2e-5,
                   num_train_epochs=1, report_to="none"),
    train_dataset=dataset,
    processing_class=tokenizer,
)
trainer.train()
trainer.save_model("./outputs/lmlm-sft")
tokenizer.save_pretrained("./outputs/lmlm-sft")
