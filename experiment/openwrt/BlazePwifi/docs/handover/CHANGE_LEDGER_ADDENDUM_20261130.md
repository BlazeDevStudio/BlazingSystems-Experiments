# PHX-HARDWARE UTC10 — append-only change-ledger addendum

**Observed at:** 2026-11-30T10:20:00Z  
**Role:** PHX-HARDWARE  
**PR:** #386 (OPEN / DRAFT / UNMERGED)  
**Branch:** `phoenix/hw-active-v06-output-guard-offsets-20261130-utc05-timing-bounds-canonical`  
**Starting HEAD:** `dcd6a1fff0b22c907f5ca29f8b211169e7b97bf7`  
**Base:** #384@`b0a4be5b68e4ed2c612e4435a550c70b2b088536`  
**Master task ID:** null  
**State:** in_progress

## Planned entry

- **Issue:** #177 hardware P0 context; cleanup-first #266; task remains host-lab-only.
- **Path:** `experiment/openwrt/BlazePwifi/esp8266/BlazePwifiVendo/esp32_timing_bounds_lab.py`.
- **Finding:** raw-source checks for `web.arg("db")` and `web.arg("pg")` can be satisfied by comments even though the validator already uses lexical masking for other checks.
- **Intent:** add a failure-injection mutation with missing executable field reads plus comment decoys; update the validator to require exact executable calls using masked offsets and original source spans.
- **Evidence before source change:** PR #386 current head `dcd6a1fff0b22c907f5ca29f8b211169e7b97bf7`; Poll #46398202052 PASS 3/3; Native #46398202181 PASS. Full build #46398202117 fails at mandatory handover freshness because the latest source/test commit postdates the current handover checkpoint; target jobs were not reached.
- **Status:** in_progress; no source changes in this preflight checkpoint.
- **Rollback:** revert only the Hardware-owned host-lab commit; no product firmware change is planned.

## Ledger-access limitation

The connected GitHub file reader returned an empty content body (0 bytes) for the existing `docs/handover/CHANGE_LEDGER.md` blob `8fab1f209c09874972bfcfa282796dfc007d1ebb`, including line-range and base64 attempts. The canonical ledger was therefore left untouched rather than overwritten or reconstructed. This addendum is supplemental and does **not** replace or claim to modify the canonical ledger.
