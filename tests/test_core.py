import pytest
from lmlm_datasethub.schema import validate_record
from lmlm_datasethub.normalize import normalize_record
from lmlm_datasethub.deduplicate import unique_records
from lmlm_datasethub.jsonl import read_jsonl, write_jsonl
from lmlm_datasethub.validation import validate_jsonl

def test_valid_and_invalid_schema():
    good = {"messages": [{"role": "user", "content": "Hi"}]}
    assert validate_record(good) == []
    assert validate_record({"messages": []})

def test_normalization_preserves_source_fields():
    source = {"messages": [{"role": "user", "content": "Q"}], "category": "science"}
    result = normalize_record(source, "fixture")
    assert result["metadata"]["source_fields"]["category"] == "science"
    assert result["metadata"]["source_id"] == "fixture"
    assert result["messages"] == source["messages"]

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
