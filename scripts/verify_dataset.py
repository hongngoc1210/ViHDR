#!/usr/bin/env python3
"""Verify ViHDR dataset checksums, schema, split disjointness, and summary statistics."""

from collections import Counter
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"

VALID_DOMAINS = {"education", "finance", "legal", "medical", "news", "science"}
VALID_LABELS = {
    "no_hallucination",
    "intrinsic_hallucination",
    "extrinsic_hallucination",
    "mixed_hallucination",
}
VALID_SPAN_TYPES = {"contradicted", "unsupported"}
VALID_DIAGNOSES = {
    "circumstance_error",
    "entity_substitution",
    "numerical_distortion",
    "predicate_error",
    "unsupported_addition",
}
VALID_ACTIONS = {"replace_span", "delete_span", "delete_claim", "rewrite_claim"}


def verify_checksums() -> None:
    checksum_file = DATA_DIR / "checksums.sha256"
    for line in checksum_file.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        expected, rel_path = line.split()
        actual = hashlib.sha256((DATA_DIR / rel_path).read_bytes()).hexdigest()
        assert actual == expected, f"Checksum mismatch for {rel_path}: {actual} != {expected}"
    print("[OK] SHA-256 checksums verified for all 6 split files.")


def verify_task(task: str, id_key: str) -> dict:
    split_docs: dict[str, set[str]] = {}
    totals = {
        "responses": 0,
        "docs": set(),
        "chunks": set(),
        "spans": 0,
        "labels": Counter(),
        "domains": Counter(),
        "span_types": Counter(),
        "diagnoses": Counter(),
        "actions": Counter(),
    }

    for split in ("train", "dev", "test"):
        path = DATA_DIR / task / f"{split}.json"
        rows = json.loads(path.read_text(encoding="utf-8"))
        docs = set()
        for r in rows:
            assert id_key in r and r[id_key], f"Missing {id_key} in {task}/{split}"
            assert r["domain"] in VALID_DOMAINS, f"Invalid domain: {r['domain']}"
            assert r["label"] in VALID_LABELS, f"Invalid label: {r['label']}"
            docs.add(r["doc_id"])
            totals["docs"].add(r["doc_id"])
            totals["chunks"].add(r["chunk_id"])
            totals["labels"][r["label"]] += 1
            totals["domains"][r["domain"]] += 1
            spans = r.get("span_label") or []
            totals["spans"] += len(spans)
            for s in spans:
                assert s["label"] in VALID_SPAN_TYPES, f"Invalid span type: {s['label']}"
                assert s["diagnosis"] in VALID_DIAGNOSES, f"Invalid diagnosis: {s['diagnosis']}"
                assert s["repair_action"] in VALID_ACTIONS, f"Invalid action: {s['repair_action']}"
                totals["span_types"][s["label"]] += 1
                totals["diagnoses"][s["diagnosis"]] += 1
                totals["actions"][s["repair_action"]] += 1
        split_docs[split] = docs
        totals["responses"] += len(rows)

    for a, b in (("train", "dev"), ("train", "test"), ("dev", "test")):
        overlap = split_docs[a] & split_docs[b]
        assert not overlap, f"Document overlap in {task} between {a} and {b}: {len(overlap)}"

    print(
        f"[OK] {task.upper():3s}: {totals['responses']:,} responses | "
        f"{len(totals['docs']):,} docs | {len(totals['chunks']):,} passages | "
        f"{totals['spans']:,} spans | 0 doc overlap across splits"
    )
    return {"totals": totals, "split_docs": split_docs}


def main() -> None:
    verify_checksums()
    qa = verify_task("qa", "qa_id")
    sm = verify_task("sum", "sum_id")

    # Verify cross-task shared document split alignment
    shared_docs = qa["totals"]["docs"] & sm["totals"]["docs"]
    misaligned = 0
    for doc in shared_docs:
        qa_sp = next(sp for sp, ds in qa["split_docs"].items() if doc in ds)
        sm_sp = next(sp for sp, ds in sm["split_docs"].items() if doc in ds)
        if qa_sp != sm_sp:
            misaligned += 1
    assert misaligned == 0, f"Misaligned shared docs: {misaligned}"
    print(
        f"[OK] Total ViHDR: {qa['totals']['responses'] + sm['totals']['responses']:,} responses | "
        f"{qa['totals']['spans'] + sm['totals']['spans']:,} spans | "
        f"{len(shared_docs):,} shared QA-SUM docs (0 split mismatches)"
    )


if __name__ == "__main__":
    main()
