"""Exact overlap check; paraphrase contamination is out of scope."""
from ..deduplicate import fingerprint

def exact_overlap(candidate_records, evaluation_records) -> dict:
    reference = {fingerprint(x) for x in evaluation_records}
    count = overlap = 0
    for record in candidate_records:
        count += 1
        overlap += fingerprint(record) in reference
    return {"checked": count, "exact_overlaps": overlap,
            "overlap_rate": overlap / count if count else 0.0,
            "method": "exact canonical JSON SHA-256; does not detect paraphrases"}
