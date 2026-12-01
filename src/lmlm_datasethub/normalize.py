"""Non-destructive canonical record normalization."""
from copy import deepcopy

from .schema import validate_record


def normalize_record(record: dict, source_id: str | None = None) -> dict:
    issues = validate_record(record)
    if issues:
        raise ValueError("; ".join(issue.message for issue in issues))

    metadata = deepcopy(record.get("metadata", {}))
    if not isinstance(metadata, dict):
        metadata = {"source_metadata": metadata}

    extra = {
        key: deepcopy(value)
        for key, value in record.items()
        if key not in {"messages", "metadata"}
    }
    if extra:
        source_fields = metadata.get("source_fields")
        if not isinstance(source_fields, dict):
            source_fields = (
                {"source_fields_original": source_fields}
                if source_fields is not None
                else {}
            )
        source_fields.update(extra)
        metadata["source_fields"] = source_fields

    if source_id:
        metadata["source_id"] = source_id
    return {
        "schema_version": "1.0",
        "messages": deepcopy(record["messages"]),
        "metadata": metadata,
    }
