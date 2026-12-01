"""Canonical chat record schema."""
from dataclasses import dataclass
from typing import Any

ALLOWED_ROLES = {"system", "developer", "user", "assistant", "tool"}

@dataclass(slots=True)
class Issue:
    code: str
    message: str
    line: int = 0

def validate_record(record: Any, line: int = 0) -> list[Issue]:
    if not isinstance(record, dict):
        return [Issue("record_type", "Record must be a JSON object.", line)]
    messages = record.get("messages")
    if not isinstance(messages, list) or not messages:
        return [Issue("messages", "'messages' must be a non-empty array.", line)]
    issues = []
    for index, message in enumerate(messages):
        prefix = f"messages[{index}]"
        if not isinstance(message, dict):
            issues.append(Issue("message_type", f"{prefix} must be an object.", line))
            continue
        if message.get("role") not in ALLOWED_ROLES:
            issues.append(Issue("message_role", f"{prefix}.role is unsupported.", line))
        content = message.get("content")
        if not isinstance(content, str) or not content.strip():
            issues.append(Issue("message_content", f"{prefix}.content must be non-empty text.", line))
    return issues
