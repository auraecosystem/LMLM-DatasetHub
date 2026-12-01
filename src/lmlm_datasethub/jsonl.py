"""Streaming JSONL I/O."""
import json
from pathlib import Path
from typing import Any, Iterable, Iterator

def read_jsonl(path: str | Path) -> Iterator[tuple[int, Any]]:
    source = Path(path)
    with source.open(encoding="utf-8") as stream:
        for number, line in enumerate(stream, 1):
            if not line.strip():
                continue
            try:
                yield number, json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{source}:line {number}: invalid JSON: {exc.msg}") from exc

def write_jsonl(records: Iterable[dict], path: str | Path) -> int:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with target.open("w", encoding="utf-8", newline="\n") as stream:
        for record in records:
            stream.write(json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n")
            count += 1
    return count
