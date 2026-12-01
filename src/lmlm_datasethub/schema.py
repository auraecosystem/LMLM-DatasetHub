"""Canonical text-chat record schema.

Supported message payloads are text-only. Multimodal payloads and tool-call
structures must be normalized by a dedicated adapter before validation.
"""
from dataclasses import dataclass
from typing import Any

ALLOWED_ROLES = {"system", "developer", "user", "assistant", "tool"}
RECORD_FIELDS = {"schema_version", "messages", "metadata", "category", "model"}
MESSAGE_FIELDS = {"role", "content", "name", "tool_call_id"}


@dataclass(slots=True)
class Issue:
    code: str
    message: str
    line: int = 0


def validate_record(record: Any, line: int = 0) -> list[Issue]:
    if not isinstance(record, dict):
        return [Issue("record_type", "Record must be a JSON object.", line)]

    issues: list[Issue] = []
    for field in sorted(set(record) - RECORD_FIELDS):
        issues.append(Issue("unsupported_record_field", f"Unsupported record field: {field!r}.", line))

    version = record.get("schema_version")
    if version is not None and not isinstance(version, str):
        issues.append(Issue("schema_version", "'schema_version' must be a string.", line))

    metadata = record.get("metadata")
    if metadata is not None and not isinstance(metadata, dict):
        issues.append(Issue("metadata_type", "'metadata' must be an object.", line))

    for field in ("category", "model"):
        value = record.get(field)
        if value is not None and not isinstance(value, str):
            issues.append(Issue(f"{field}_type", f"'{field}' must be a string.", line))

    messages = record.get("messages")
    if not isinstance(messages, list) or not messages:
        issues.append(Issue("messages", "'messages' must be a non-empty array.", line))
        return issues

    for index, message in enumerate(messages):
        prefix = f"messages[{index}]"
        if not isinstance(message, dict):
            issues.append(Issue("message_type", f"{prefix} must be an object.", line))
            continue
        for field in sorted(set(message) - MESSAGE_FIELDS):
            issues.append(Issue("unsupported_message_field", f"Unsupported field {field!r} in {prefix}.", line))
        role = message.get("role")
        if not isinstance(role, str) or role not in ALLOWED_ROLES:
            issues.append(Issue("message_role", f"{prefix}.role is unsupported.", line))
        content = message.get("content")
        if not isinstance(content, str) or not content.strip():
            issues.append(Issue("message_content", f"{prefix}.content must be non-empty text.", line))
        for field in ("name", "tool_call_id"):
            value = message.get(field)
            if value is not None and not isinstance(value, str):
                issues.append(Issue(f"{field}_type", f"{prefix}.{field} must be a string.", line))
    return issues
