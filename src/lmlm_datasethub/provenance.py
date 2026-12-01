"""SHA-256 provenance manifests."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

def sha256_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def build_manifest(path: str | Path, dataset_id: str, source_url: str | None = None,
                   license_name: str | None = None) -> dict:
    source = Path(path)
    return {"dataset_id": dataset_id, "file": source.name, "sha256": sha256_file(source),
            "size_bytes": source.stat().st_size, "source_url": source_url,
            "license": license_name, "retrieved_at": datetime.now(timezone.utc).isoformat(),
            "verification": {"checksum_computed": True, "license_verified": False,
                             "records_validated": False}}

def write_manifest(manifest: dict, path: str | Path) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
