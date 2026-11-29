#!/usr/bin/env python3
"""Fail-closed verifier for the append-only BlazePwifi change ledger.

The candidate ledger must preserve the exact bytes from the PR base and may
only append new records. The self-test includes truncation and in-place-edit
mutations so a broken guard cannot silently accept a destructive rewrite.
"""
from __future__ import annotations

import argparse
import hashlib
import subprocess
import sys
from pathlib import Path

LEDGER_PATH = (
    "experiment/openwrt/BlazePwifi/docs/handover/CHANGE_LEDGER.md"
)


def preserves_prefix(base: bytes, candidate: bytes) -> bool:
    return candidate.startswith(base)


def run_self_test() -> int:
    cases = (
        ("unchanged", b"ledger", b"ledger", True),
        ("append", b"ledger", b"ledger\nnew entry", True),
        ("truncate", b"ledger", b"ledge", False),
        ("middle-edit", b"ledger", b"ledgEr", False),
        ("prepend", b"ledger", b"new\nledger", False),
    )
    for name, base, candidate, expected in cases:
        actual = preserves_prefix(base, candidate)
        if actual is not expected:
            print(
                f"CHANGE_LEDGER_APPEND_ONLY_SELF_TEST_FAIL "
                f"case={name} expected={expected} actual={actual}",
                file=sys.stderr,
            )
            return 1
    print(
        "CHANGE_LEDGER_APPEND_ONLY_SELF_TEST_PASS "
        "cases=5 positive=2 negative=3"
    )
    return 0


def verify_base(base_sha: str) -> int:
    if not base_sha:
        print("CHANGE_LEDGER_APPEND_ONLY_FAIL missing base SHA", file=sys.stderr)
        return 2
    spec = f"{base_sha}:{LEDGER_PATH}"
    result = subprocess.run(
        ["git", "show", spec],
        check=False,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    if result.returncode != 0:
        print(
            "CHANGE_LEDGER_APPEND_ONLY_FAIL cannot read exact base blob: "
            + result.stderr.decode("utf-8", errors="replace").strip(),
            file=sys.stderr,
        )
        return result.returncode or 2
    base = result.stdout
    candidate = Path(LEDGER_PATH).read_bytes()
    if not preserves_prefix(base, candidate):
        limit = min(len(base), len(candidate))
        mismatch = next(
            (index for index in range(limit) if base[index] != candidate[index]),
            limit,
        )
        print(
            "CHANGE_LEDGER_APPEND_ONLY_FAIL "
            f"base_bytes={len(base)} candidate_bytes={len(candidate)} "
            f"first_mismatch_or_end={mismatch}",
            file=sys.stderr,
        )
        return 1
    base_hash = hashlib.sha256(base).hexdigest()
    candidate_hash = hashlib.sha256(candidate).hexdigest()
    print(
        "CHANGE_LEDGER_APPEND_ONLY_PASS "
        f"base_bytes={len(base)} candidate_bytes={len(candidate)} "
        f"appended_bytes={len(candidate) - len(base)} "
        f"base_sha256={base_hash} candidate_sha256={candidate_hash}"
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--base-sha")
    args = parser.parse_args()
    if args.self_test:
        result = run_self_test()
        if result:
            return result
    if args.base_sha:
        return verify_base(args.base_sha)
    if args.self_test:
        return 0
    parser.error("supply --self-test and/or --base-sha")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
