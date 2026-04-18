from __future__ import annotations

import hashlib
import re
from collections import defaultdict


def canonicalize(text: str) -> str:
    lowered = text.lower()
    lowered = re.sub(r"[^a-z0-9\s]", "", lowered)
    lowered = re.sub(r"\s+", " ", lowered).strip()
    return lowered


def deduplicate(records: list[dict]) -> list[dict]:
    buckets: defaultdict[str, list[dict]] = defaultdict(list)
    for rec in records:
        canonical_text = canonicalize(f'{rec.get("title", "")} {rec.get("body", "")}')
        if not canonical_text:
            continue
        key = hashlib.md5(canonical_text.encode("utf-8")).hexdigest()
        buckets[key].append(rec)

    output = []
    for key, rows in buckets.items():
        representative = min(rows, key=lambda r: r["id"])
        output.append(
            {
                "canonical_key": key,
                "raw_record_ids": sorted([r["id"] for r in rows]),
                "representative_raw_record_id": representative["id"],
                "duplicate_count": len(rows),
            }
        )
    return output
