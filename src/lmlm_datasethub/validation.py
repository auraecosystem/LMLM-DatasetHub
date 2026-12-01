"""Dataset-level JSONL validation with line-by-line error recovery."""
import json
from pathlib import Path

from .schema import validate_record


def validate_jsonl(path: str | Path) -> dict:
    source = Path(path)
    valid = 0
    invalid = 0
    issues: list[dict] = []
    try:
        stream = source.open(encoding="utf-8")
    except OSError as exc:
        return {
            "path": str(source),
            "valid_records": 0,
            "invalid_records": 0,
            "total_records": 0,
            "ok": False,
            "issues": [{"line": None, "code": "file_error", "message": f"Cannot read input file: {exc}"}],
        }

    with stream:
        for line_number, raw_line in enumerate(stream, 1):
            if not raw_line.strip():
                continue
            try:
                record = json.loads(raw_line)
            except json.JSONDecodeError as exc:
                invalid += 1
                issues.append({
                    "line": line_number,
                    "code": "invalid_json",
                    "message": f"Invalid JSON at column {exc.colno}: {exc.msg}",
                })
                continue
            found = validate_record(record, line_number)
            if found:
                invalid += 1
                issues.extend(
                    {"line": issue.line, "code": issue.code, "message": issue.message}
                    for issue in found
                )
            else:
                valid += 1

    return {
        "path": str(source),
        "valid_records": valid,
        "invalid_records": invalid,
        "total_records": valid + invalid,
        "ok": invalid == 0,
        "issues": issues,
    }
