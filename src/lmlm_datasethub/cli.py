"""Command-line interface."""
import argparse
import json
from pathlib import Path
from .deduplicate import unique_records
from .jsonl import read_jsonl, write_jsonl
from .normalize import normalize_record
from .provenance import build_manifest, write_manifest
from .statistics import dataset_stats
from .validation import validate_jsonl

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="lmlm-dataset")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("validate", "stats"):
        p = sub.add_parser(name)
        p.add_argument("input")
        p.add_argument("--output")
    p = sub.add_parser("normalize")
    p.add_argument("input")
    p.add_argument("--output", required=True)
    p.add_argument("--source-id")
    p.add_argument("--keep-duplicates", action="store_true")
    p = sub.add_parser("manifest")
    p.add_argument("input")
    p.add_argument("--dataset-id", required=True)
    p.add_argument("--source-url")
    p.add_argument("--license")
    p.add_argument("--output", required=True)
    args = parser.parse_args(argv)
    if args.command == "validate":
        result = validate_jsonl(args.input)
        rendered = json.dumps(result, indent=2) + "\n"
        if args.output:
            Path(args.output).parent.mkdir(parents=True, exist_ok=True)
            Path(args.output).write_text(rendered, encoding="utf-8")
        else:
            print(rendered, end="")
        return 0 if result["ok"] else 1
    if args.command == "stats":
        result = dataset_stats(args.input)
        rendered = json.dumps(result, indent=2) + "\n"
        if args.output:
            Path(args.output).parent.mkdir(parents=True, exist_ok=True)
            Path(args.output).write_text(rendered, encoding="utf-8")
        else:
            print(rendered, end="")
        return 0
    if args.command == "normalize":
        records = (normalize_record(r, args.source_id) for _, r in read_jsonl(args.input))
        if not args.keep_duplicates:
            records = unique_records(records)
        print(f"Wrote {write_jsonl(records, args.output)} records to {args.output}")
        return 0
    if args.command == "manifest":
        manifest = build_manifest(args.input, args.dataset_id, args.source_url, args.license)
        write_manifest(manifest, args.output)
        print(f"Wrote manifest to {args.output}")
        return 0
    return 2

if __name__ == "__main__":
    raise SystemExit(main())
