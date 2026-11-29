# PHX-HARDWARE UTC16 — CHANGE_LEDGER append-only recovery and guard

**Role:** PHX-HARDWARE  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**Issue:** [#177](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/issues/177)  
**Draft PR:** [#382](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/382)  
**Branch:** `phoenix/hw-active-v06-poll-intake-inhibit-20261129-utc12`  
**Base:** `blazepwifi-v0.6.0-audit-foundation@2fbd2475e9f54878c316fa7cea2f228386b0e859`  
**Parent before this change:** `d417230f4c376fdc8dcae0a456cc59c2c6ed003d`

## Proven preservation defect

At parent `d417230f4c376fdc8dcae0a456cc59c2c6ed003d`, the branch `CHANGE_LEDGER.md` blob `c6979035a31301c05ff3bf64a101f98c64975328` was only 1,841 characters / 32 lines. The exact base blob `f16d5774366cf3a4c358dd2a0c2e7ee5e945f668` was 1,080,830 characters / 3,390 lines. The PR diff therefore showed 3,377 deletions: historical records had been replaced, not appended.

## Repair

- Restored the exact base blob as the byte-for-byte prefix.
- Recovered the branch-local UTC13–UTC15 records from the short replacement ledger.
- Appended a UTC16 recovery record.
- Added `tools/verify_change_ledger_append_only.py`, which compares the current ledger against the exact PR base blob.
- Added self-test mutations for truncation, in-place edit and prepend, plus positive unchanged/append cases.
- Added the verifier to the Hardware Poll workflow, fetching the exact PR base SHA before comparison.

## Verification boundary

The remote readback confirms the repaired ledger is 1,083,804 characters / 3,436 lines and begins with the exact base blob. The PR diff now reports `CHANGE_LEDGER.md` additions 46 / deletions 0.

The new guard and exact-head Poll/Native/Full workflows are pending at this checkpoint. No test result is claimed before GitHub Actions completes.

No production .ino, controller API, financial state, pending journal semantics, signer/witness, QA-owned source, COE destination, or release configuration changed. No flash, reset, migration, live money, merge, release tag or deployment.

## Next exact action

Wait for exact-head Poll, Native and Full jobs at the new commit; inspect the guard's base-prefix and failure-injection output; then append terminal evidence without rewriting the restored ledger.
