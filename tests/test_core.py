import pytest

from lmlm_datasethub.deduplicate import unique_records
from lmlm_datasethub.jsonl import read_jsonl, write_jsonl
from lmlm_datasethub.normalize import normalize_record
from lmlm_datasethub.schema import validate_record
from lmlm_datasethub.validation import validate_jsonl


def test_valid_and_invalid_schema():
    good = {"messages": [{"role": "user", "content": "Hi"}]}
    assert validate_record(good) == []
    assert validate_record({"messages": []})


def test_unsupported_payload_fields_are_rejected():
    record = {"messages": [{"role": "assistant", "content": "hello", "tool_calls": []}]}
    assert any(issue.code == "unsupported_message_field" for issue in validate_record(record))
    record_with_image = {"messages": [{"role": "user", "content": "Hi"}], "image": "x"}
    assert any(issue.code == "unsupported_record_field" for issue in validate_record(record_with_image))


def test_normalization_preserves_source_fields():
    source = {"messages": [{"role": "user", "content": "Q"}], "category": "science"}
    result = normalize_record(source, "fixture")
    assert result["metadata"]["source_fields"]["category"] == "science"
    assert result["metadata"]["source_id"] == "fixture"
    assert result["messages"] == source["messages"]


def test_normalization_handles_malformed_source_fields_safely():
    source = {
        "messages": [{"role": "user", "content": "Q"}],
        "metadata": {"source_fields": "legacy value"},
        "category": "science",
    }
    result = normalize_record(source)
    assert result["metadata"]["source_fields"]["source_fields_original"] == "legacy value"
    assert result["metadata"]["source_fields"]["category"] == "science"


def test_invalid_record_rejected():
    with pytest.raises(ValueError):
        normalize_record({"messages": []})


def test_jsonl_roundtrip_and_validation(tmp_path):
    path = tmp_path / "sample.jsonl"
    records = [{"messages": [{"role": "user", "content": "héllo"}]}]
    assert write_jsonl(records, path) == 1
    assert list(read_jsonl(path)) == [(1, records[0])]
    assert validate_jsonl(path)["ok"]


def test_exact_deduplication():
    item = {"messages": [{"role": "user", "content": "x"}]}
    assert list(unique_records([item, item])) == [item]


def test_bad_json_has_line_number(tmp_path):
    path = tmp_path / "bad.jsonl"
    path.write_text('{"x":1}\nnot-json\n', encoding="utf-8")
    with pytest.raises(ValueError, match="line 2"):
        list(read_jsonl(path))


def test_validator_reports_all_bad_lines_and_continues(tmp_path):
    path = tmp_path / "mixed.jsonl"
    path.write_text(
        '{"messages":[{"role":"user","content":"ok"}]}\n'
        'not-json\n'
        '{"messages":[{"role":"user","content":"also ok"}]}\n'
        '{"messages":[{"role":"user","content":"bad","image":"x"}]}\n'
        '{broken-json\n',
        encoding="utf-8",
    )
    result = validate_jsonl(path)
    assert result["valid_records"] == 2
    assert result["invalid_records"] == 3
    assert result["total_records"] == 5
    assert [issue["line"] for issue in result["issues"]] == [2, 4, 5]


def test_validator_reports_missing_file(tmp_path):
    result = validate_jsonl(tmp_path / "missing.jsonl")
    assert result["ok"] is False
    assert result["issues"][0]["code"] == "file_error"
