#!/usr/bin/env python3
"""Read-only exact Git-tree verifier for a pinned Phoenix SOURCE_INTAKE manifest.

The caller supplies full, non-truncated recursive GitHub tree snapshots wrapped as:
{
  "commit_sha": "<commit used to request this tree>",
  "requested_ref": "<same full commit SHA>",
  "truncated": false,
  "tree": [{"path": "...", "mode": "100644", "type": "blob", "sha": "..."}]
}

Usage:
  python3 verify_source_intake_tree.py SOURCE_INTAKE.json SOURCE_TREE.json DEST_TREE.json \
      --destination-commit <exact-destination-commit>

This checks only the manifest's runtime file blob/mode identities. It does not
verify licenses, test inventories, functionality, CI, physical acceptance,
financial durability, or release authorization. Snapshot commit labels are
caller-supplied provenance and must be checked against the GitHub request URL.
No network, Git writes, payment operations, or release actions are performed.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

_SHA1 = re.compile(r"^[0-9a-f]{40}$")


def _safe_relative_path(value: object) -> bool:
    return (
        isinstance(value, str)
        and bool(value)
        and not value.startswith("/")
        and "\\" not in value
        and not any(ord(char) < 32 or ord(char) == 127 for char in value)
        and not any(part in ("", ".", "..") for part in value.split("/"))
    )


def _valid_sha(value: object) -> bool:
    return isinstance(value, str) and bool(_SHA1.fullmatch(value))


def _tree_index(snapshot: object, label: str) -> tuple[dict[str, dict[str, Any]], list[str]]:
    errors: list[str] = []
    if not isinstance(snapshot, dict):
        return {}, [f"{label} snapshot root must be an object"]
    if snapshot.get("truncated") is not False:
        errors.append(f"{label} tree must explicitly declare truncated=false")
    entries = snapshot.get("tree")
    if not isinstance(entries, list):
        return {}, errors + [f"{label} snapshot tree must be an array"]

    index: dict[str, dict[str, Any]] = {}
    for number, entry in enumerate(entries):
        if not isinstance(entry, dict):
            errors.append(f"{label} tree[{number}] must be an object")
            continue
        path = entry.get("path")
        if not _safe_relative_path(path):
            errors.append(f"{label} tree[{number}] has an unsafe or invalid path")
            continue
        if entry.get("type") != "blob":
            continue
        if not _valid_sha(entry.get("sha")):
            errors.append(f"{label} tree[{number}] has an invalid blob SHA for {path}")
            continue
        if path in index:
            errors.append(f"{label} tree contains duplicate blob path: {path}")
            continue
        index[path] = entry
    return index, errors


def verify(
    manifest: object,
    source_snapshot: object,
    destination_snapshot: object,
    destination_commit: str,
) -> tuple[dict[str, int], list[str]]:
    """Compare every runtime row to exact-path blobs and modes in both snapshots."""
    errors: list[str] = []
    if not isinstance(manifest, dict):
        return {}, ["manifest root must be an object"]

    source = manifest.get("source")
    destination = manifest.get("destination")
    runtime = manifest.get("runtime")
    if not isinstance(source, dict) or not isinstance(destination, dict):
        return {}, ["manifest source and destination must be objects"]
    if not isinstance(runtime, list) or not runtime:
        return {}, ["manifest runtime must be a non-empty array"]

    source_commit = source.get("commit")
    source_root = source.get("project_root")
    destination_root = destination.get("root")
    if not _valid_sha(source_commit):
        errors.append("manifest source.commit must be a full Git commit SHA-1")
    if not _safe_relative_path(source_root):
        errors.append("manifest source.project_root must be a safe relative path")
    if not isinstance(destination_root, str):
        errors.append("manifest destination.root must be a relative path prefix")
    else:
        destination_root = destination_root.rstrip("/")
        if not _safe_relative_path(destination_root):
            errors.append("manifest destination.root must be a safe relative path prefix")

    source_index, source_errors = _tree_index(source_snapshot, "source")
    destination_index, destination_errors = _tree_index(destination_snapshot, "destination")
    errors.extend(source_errors)
    errors.extend(destination_errors)

    for label, snapshot, expected in (
        ("source", source_snapshot, source_commit),
        ("destination", destination_snapshot, destination_commit),
    ):
        if not isinstance(snapshot, dict):
            continue
        if not _valid_sha(snapshot.get("commit_sha")):
            errors.append(f"{label} snapshot commit_sha must be a full Git commit SHA-1")
        elif snapshot.get("commit_sha") != expected:
            errors.append(
                f"{label} snapshot commit mismatch: expected {expected}, got {snapshot.get('commit_sha')}"
            )
        if snapshot.get("requested_ref") != expected:
            errors.append(f"{label} snapshot requested_ref must equal the expected full commit SHA")

    if not _valid_sha(destination_commit):
        errors.append("destination_commit must be a full Git commit SHA-1")

    seen_paths: set[str] = set()
    source_matches = destination_matches = mode_matches = 0
    source_missing = destination_missing = 0
    source_mismatches = destination_mismatches = 0

    for number, row in enumerate(runtime):
        if not isinstance(row, dict):
            errors.append(f"runtime[{number}] must be an object")
            continue
        relative = row.get("path")
        if not _safe_relative_path(relative):
            errors.append(f"runtime[{number}] has an unsafe or invalid relative path")
            continue
        if relative in seen_paths:
            errors.append(f"duplicate runtime path: {relative}")
            continue
        seen_paths.add(relative)

        source_blob = row.get("source_git_blob")
        destination_blob = row.get("destination_git_blob")
        expected_mode = row.get("git_mode")
        if not _valid_sha(source_blob) or not _valid_sha(destination_blob):
            errors.append(f"runtime[{number}] has an invalid recorded blob SHA: {relative}")
            continue
        if not isinstance(expected_mode, str) or not expected_mode:
            errors.append(f"runtime[{number}] has no recorded git_mode: {relative}")
            continue

        if not isinstance(source_root, str) or not isinstance(destination_root, str):
            continue
        source_path = f"{source_root.rstrip('/')}/{relative}"
        destination_path = f"{destination_root}/{relative}"
        source_entry = source_index.get(source_path)
        destination_entry = destination_index.get(destination_path)

        if source_entry is None:
            source_missing += 1
            errors.append(f"SOURCE_MISSING {source_path}")
        elif source_entry.get("sha") != source_blob:
            source_mismatches += 1
            errors.append(
                f"SOURCE_BLOB_MISMATCH {source_path}: expected {source_blob}, got {source_entry.get('sha')}"
            )
        else:
            source_matches += 1

        if destination_entry is None:
            destination_missing += 1
            errors.append(f"DESTINATION_MISSING {destination_path}")
        elif destination_entry.get("sha") != destination_blob:
            destination_mismatches += 1
            errors.append(
                f"DESTINATION_BLOB_MISMATCH {destination_path}: expected {destination_blob}, got {destination_entry.get('sha')}"
            )
        else:
            destination_matches += 1

        if source_entry is not None and destination_entry is not None:
            source_mode = source_entry.get("mode")
            destination_mode = destination_entry.get("mode")
            if source_mode != expected_mode or destination_mode != expected_mode:
                errors.append(
                    f"MODE_MISMATCH {relative}: manifest={expected_mode}, source={source_mode}, destination={destination_mode}"
                )
            else:
                mode_matches += 1

    summary = {
        "runtime_rows": len(seen_paths),
        "source_blob_matches": source_matches,
        "destination_blob_matches": destination_matches,
        "mode_matches": mode_matches,
        "source_missing": source_missing,
        "destination_missing": destination_missing,
        "source_blob_mismatches": source_mismatches,
        "destination_blob_mismatches": destination_mismatches,
    }
    return summary, errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("source_tree", type=Path)
    parser.add_argument("destination_tree", type=Path)
    parser.add_argument("--destination-commit", required=True)
    args = parser.parse_args()

    try:
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        source_snapshot = json.loads(args.source_tree.read_text(encoding="utf-8"))
        destination_snapshot = json.loads(args.destination_tree.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"BLOCKED: unable to read valid JSON inputs: {exc}", file=sys.stderr)
        return 2

    summary, errors = verify(manifest, source_snapshot, destination_snapshot, args.destination_commit)
    if summary:
        print(
            "Runtime rows: {runtime_rows}; source blobs: {source_blob_matches}; "
            "destination blobs: {destination_blob_matches}; modes: {mode_matches}".format(**summary)
        )
    for error in errors:
        print(f"ERROR: {error}", file=sys.stderr)
    if errors:
        print(f"BLOCKED: {len(errors)} tree/provenance error(s); no migration or release authorization", file=sys.stderr)
        return 1
    print("PASS: recorded runtime blob/mode identities match both supplied exact-commit tree snapshots.")
    print("LIMIT: licenses, test identities, functionality, CI, hardware acceptance and release gates are not checked.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
