"""Dataset-level JSONL validation."""
from pathlib import Path
from .jsonl import read_jsonl
from .schema import validate_record

def validate_jsonl(path: str | Path) -> dict:
    valid = invalid = 0
    issues = []
    try:
        for line, record in read_jsonl(path):
            found = validate_record(record, line)
            if found:
                invalid += 1
                issues.extend({"line": x.line, "code": x.code, "message": x.message} for x in found)
            else:
                valid += 1
    except ValueError as exc:
        invalid += 1
        issues.append({"line": None, "code": "invalid_json", "message": str(exc)})
    return {"path": str(path), "valid_records": valid, "invalid_records": invalid,
            "total_records": valid + invalid, "ok": invalid == 0, "issues": issues}
