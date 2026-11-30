# PHX-HARDWARE — process-group permission-denied fail-closed regression

**Updated:** 2026-11-30T00:15Z  
**Role:** PHX-HARDWARE  
**Task ID:** null — MASTER has not assigned a task ID  
**Repository:** BlazeDevStudio/BlazingSystems-Experiments  
**PR:** [#384](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/384) — OPEN / DRAFT / UNMERGED  
**Branch:** phoenix/hw-active-v06-output-guard-offsets-20261129-utc21  
**PR base:** #383 @ `47dd4c91a68a5184b9ba0daccb391a34965cd4dd`  
**Source/test SHA:** `5064dc9623597fcd9ff9d45c3b0f21a032e99a02`

## Scoped change

Added a POSIX failure-injection regression to `firmware_lab_process.py` for the existing fail-closed `PermissionError` branch in `_process_group_has_members()`.

The injected `os.killpg` permission denial makes process-group emptiness unprovable. Even when a direct child exits successfully, `run_with_timeout()` must reject success, attempt the process-group cleanup path, and not report a completed command. The test asserts both the denial result and exactly two `killpg` attempts (probe + cleanup).

This is a **host-lab regression-coverage improvement**, not a new firmware behavior fix. No production `.ino`, controller schema, GPIO, coin/relay actuation, pending journal, finance, signer, witness, migration or CoinOperatedEcosystem file changed.

## Exact-source CI evidence

- Push Poll [#46327624254](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46327624254), exact-source job `141549958591`: PASS.
- Push Poll ESP32 PSA 3.3.13 job `141549958194`: PASS.
- Push Poll ESP32 PSA 4.0.0 job `141549958438`: PASS.
- PR Poll [#46327629637](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46327629637), exact-source job `141549975314`: PASS.
- PR Poll ESP32 PSA 3.3.13 job `141549975067`: PASS.
- PR Poll ESP32 PSA 4.0.0 job `141549975319`: PASS.
- Exact-source logs contain `FIRMWARE_LAB_PROCESS_GROUP_PERMISSION_FAILURE_INJECTION_REJECTED`, plus the existing compile/harness timeout, bounded-tail, inherited-pipe, closed-pipe descendant, handover-sync, both-board deny, output-sequence and PSA failure-injection markers.

## Full workflow / handover reconciliation

Full push [#46327624266](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46327624266) and Full PR [#46327629642](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46327629642) initially failed at **Mandatory handover freshness gate** because the code commit `5064dc9623597fcd9ff9d45c3b0f21a032e99a02` was newer than `PROJECT_HANDOVER.md`. Downstream validation was skipped; this was a stale-handover failure, not a new controller-contract result.

This report, `PROJECT_HANDOVER.md`, `CURRENT_STATE.md`, and the append-only `CHANGE_LEDGER.md` are now synchronized to the new source/test SHA. Exact-head Full must be rechecked after this documentation commit. The independent controller `config_revision` producer/consumer mismatch remains a CORE/QA coordination blocker; do not add a decoy field or weaken QA assertions.

## Status

- Process-group permission-denied behavior: **CI VERIFIED** (host-lab only).
- Firmware/coin/relay physical behavior: **NOT TESTED**.
- Output/coin sequencing: **SIMULATED** only.
- Hardware acceptance: **NO**.
- Production readiness: **NO-GO**.

P0 #177 remains unresolved on the active-v0.6 lineage. Keep coin/relay admission denied. The 150 controlled power cuts, 30-device/24-hour soak, electrical pulse/recovery, protected anti-rollback signer/witness, v1-to-v2 migration, durable accounting/replay, and independent QA/release signoff remain NOT TESTED / NOT ACCEPTED.

## Next exact action

PHX-MASTER refreshes the #384 role/matrix pins to the current docs and source/test heads; PHX-CORE and PHX-QA retain ownership of the authenticated controller producer contract and independent parity assertions. Hardware makes no positive-admission change without those reviewed contracts.
