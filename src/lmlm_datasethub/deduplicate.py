"""Exact duplicate detection."""
import hashlib
import json
from collections.abc import Iterable, Iterator

def fingerprint(record: dict) -> str:
    data = json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(data.encode()).hexdigest()

def unique_records(records: Iterable[dict]) -> Iterator[dict]:
    seen = set()
    for record in records:
        key = fingerprint(record)
        if key not in seen:
            seen.add(key)
            yield record
