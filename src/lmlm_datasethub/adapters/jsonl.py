"""JSONL source adapter."""
from pathlib import Path
from typing import Iterator
from ..jsonl import read_jsonl

class JsonlAdapter:
    def iter_records(self, source: str | Path) -> Iterator[dict]:
        for line, record in read_jsonl(source):
            if not isinstance(record, dict):
                raise ValueError(f"Line {line}: expected a JSON object.")
            yield record
