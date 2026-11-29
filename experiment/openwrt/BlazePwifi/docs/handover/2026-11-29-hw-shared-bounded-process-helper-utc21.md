# PHX-HARDWARE UTC21 — shared bounded process helper

**Role:** PHX-HARDWARE  
**Task:** `PHX-HW-383-SHARED-BOUNDED-PROCESS-HELPER-20261129T21Z`  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**PR:** [#383](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/383) — OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-active-v06-output-preload-20261129-utc17`  
**Current source/test head:** `a7e68b8bae32d5b8571abeaf39da16dc0744144e`  
**Parent:** #382@ `89660598ea4d375a4c4b249c87e9e0cae2814c4d` (deny-only)

## Bounded change

The output-enable host lab had five direct `subprocess.run` call sites with no hard timeout: three compiler invocations and two generated-harness executions. A stuck compiler or generated harness could hold the Hardware Poll job indefinitely.

- Added `firmware_lab_process.py` with shared 30-second compile and 5-second harness limits, a 4,000-character cap for partial timeout diagnostics, and deterministic timeout failure injections.
- Refactored `poll_preflight_inhibit_lab.py` to import the shared `compile_and_run` and timeout regression helpers; removed the duplicated timeout implementation (about 5 KB).
- Refactored all five output-enable compile/run call sites to use `run_with_timeout`; no direct `subprocess.run` remains in that lab.
- Extended the structural guard to require the shared helper imports, exact 3-compile/2-harness timeout callsite classes, and no duplicate poll helper.
- Added the shared helper to the Hardware Poll workflow path filter.

### Commit sequence

- Test-first structural guard: `d56b80fdcf5c7a4d9d763828f756b1a6fb18af8f`. At this pre-fix point, the output lab still contained five unbounded direct subprocess calls; this is the expected RED condition. No separate Actions run was observed for this intermediate commit.
- Shared helper: `55b6a524c12e64e6505d55b5865f33a80378b0cb`.
- Poll lab deduplication: `9edde25240591e177ad76647320f817f7bfc6ad7`.
- Output lab bounded execution: `890cc855f0b549086e9f1f3429c78e73230dcb15`.
- Workflow path filter: `a7e68b8bae32d5b8571abeaf39da16dc0744144e`.

## Exact-head evidence

- Poll run [#46311236282](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46311236282), exact-source job `141497865984`: **PASS** at the source/test head. The log reports:
  - append-only ledger self-test 5/5 and exact parent prefix preserved (base 1,091,352 bytes; candidate 1,108,885 bytes; 17,533 appended);
  - compile-timeout, harness-timeout and nonpositive-timeout failure injections rejected;
  - `OUTPUT_PROCESS_BOUNDARY_PASS` with shared helper and 30s/5s bounds;
  - both-board output-enable sequence checks 4/4;
  - ESP8266/ESP32 poll-intake deny and startup-discard checks pass;
  - PSA SHA-256 failure-injection checks pass.
- At this handover creation, Poll Mbed core 3.3.13 and 4.0.0 jobs, Native Synthetic Journal, and Full integration were still running/queued. Their terminal results must be added only after re-reading the exact run/job IDs.

## Scope and safety

This is test infrastructure only. No production `.ino`, GPIO runtime, coin/relay admission, controller/API, pending journal, financial logic, signer, witness, migration, QA-owned source or CoinOperatedEcosystem destination changed. Parent #382 remains deny-only. P0 #177 remains OPEN; the synchronous poll-before-first-sample condition is not fixed by this work.

Physical GPIO/relay/coin/electrical acceptance, 150 power cuts, 30-device/24-hour soak and recovery remain **NOT TESTED**. Protected signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff remain **NOT ACCEPTED**. **PRODUCTION NO-GO.**

## Next exact action

Inspect the terminal Mbed, Native and Full runs at this exact head; then synchronize this handover with their final results. Master must refresh the stale #383 pins in its owned assignment/matrix files. CORE must publish the authenticated controller/event contract and QA must independently approve it before Hardware starts any ISR/event-capture integration.
