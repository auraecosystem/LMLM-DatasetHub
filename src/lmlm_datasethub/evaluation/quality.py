"""Simple heuristic flags; these do not establish semantic correctness."""
from ..schema import validate_record

def quality_flags(record: dict) -> list[str]:
    if validate_record(record):
        return ["invalid_chat_schema"]
    messages = record["messages"]
    flags = []
    if not any(m["role"] == "user" for m in messages):
        flags.append("missing_user_message")
    if not any(m["role"] == "assistant" for m in messages):
        flags.append("missing_assistant_message")
    if any("<reasoning>" in m["content"].lower() for m in messages):
        flags.append("reasoning_tag_requires_review")
    return flags
