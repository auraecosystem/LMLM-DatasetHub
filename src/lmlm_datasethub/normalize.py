"""Non-destructive canonical record normalization."""
from copy import deepcopy
from .schema import validate_record

def normalize_record(record: dict, source_id: str | None = None) -> dict:
    issues = validate_record(record)
    if issues:
        raise ValueError("; ".join(x.message for x in issues))
    metadata = deepcopy(record.get("metadata", {}))
    if not isinstance(metadata, dict):
        metadata = {"source_metadata": metadata}
    extra = {k: deepcopy(v) for k, v in record.items() if k not in {"messages", "metadata"}}
    if extra:
        metadata.setdefault("source_fields", {}).update(extra)
    if source_id:
        metadata["source_id"] = source_id
    return {"schema_version": "1.0", "messages": deepcopy(record["messages"]), "metadata": metadata}
