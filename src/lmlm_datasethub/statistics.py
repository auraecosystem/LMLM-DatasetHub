"""Dependency-free dataset statistics."""
from collections import Counter
from pathlib import Path
from .jsonl import read_jsonl

def dataset_stats(path: str | Path) -> dict:
    total = chars = 0
    roles, categories = Counter(), Counter()
    message_counts = []
    for _, record in read_jsonl(path):
        total += 1
        messages = record.get("messages", []) if isinstance(record, dict) else []
        if isinstance(messages, list):
            message_counts.append(len(messages))
            for message in messages:
                if isinstance(message, dict):
                    roles[str(message.get("role", "unknown"))] += 1
                    if isinstance(message.get("content"), str):
                        chars += len(message["content"])
        metadata = record.get("metadata", {}) if isinstance(record, dict) else {}
        if isinstance(metadata, dict) and metadata.get("category"):
            categories[str(metadata["category"])] += 1
    return {"records": total, "messages_by_role": dict(sorted(roles.items())),
            "categories": dict(sorted(categories.items())),
            "average_messages_per_record": sum(message_counts) / total if total else 0.0,
            "total_content_characters": chars, "estimated_tokens": None,
            "token_note": "Use the target tokenizer for token counts; characters are not tokens."}
