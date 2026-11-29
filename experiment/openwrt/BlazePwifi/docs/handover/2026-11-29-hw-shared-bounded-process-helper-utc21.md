# PHX-HARDWARE UTC21 — shared bounded process helper

**Role:** PHX-HARDWARE  
**Activity label:** shared bounded process helper for Hardware host labs  
**Master-assigned task_id:** `null` (no Master-assigned ID was found in the live assignment index)  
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

- Poll [#46311668905](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46311668905): exact-source job `141499221839` PASS; Mbed TLS 3.3.13 job `141499222024` PASS; Mbed TLS 4.0.0 job `141499221909` PASS.
- Native [#46311668860](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46311668860), job `141499222040`: PASS.
- Full [#46311668837](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46311668837): HND-0700 PASS and CI-0701 PASS; validate job `141499367462` FAILS at `tests/controllers.sh:21` because the candidate ESP8266/ESP32 sketches have zero `config_revision` tokens while current main has one in each. All 14/14 target/platform jobs PASS, including Android job `141499367435`; no target failures. Update/simulation/signing/publication stages are skipped after validation failure.
- Exact-source logs include `FIRMWARE_LAB_COMPILE_TIMEOUT_FAILURE_INJECTION_REJECTED`, `FIRMWARE_LAB_HARNESS_TIMEOUT_FAILURE_INJECTION_REJECTED`, `FIRMWARE_LAB_NONPOSITIVE_TIMEOUT_REJECTED`, `OUTPUT_PROCESS_BOUNDARY_PASS`, poll/startup deny checks, 4/4 output sequencing, PSA SHA-256 failure injection and append-only ledger prefix preservation.
- Latest docs-head Full [#46312272956](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46312272956) at docs head `6deb44d82e4ce7429a5b4cc885486735b9460025`: HND-0700 and CI-0701 PASS; validate job `141501230263` fails at the same QA-owned `config_revision` parity assertion; all 14/14 target/platform jobs PASS, including ESP32, Android and x86_64.
- The earlier Full [#46311535512](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46311535512) failed at the handover freshness gate because CHANGE_LEDGER had not yet been appended. It is superseded by #46311668837, whose HND-0700 and CI-0701 gates pass.
- Append-only ledger check: the CI guard measured UTF-8 bytes — base 1,091,352; candidate 1,111,674; 20,322 appended; exact base prefix preserved. **Correction:** the appended CHANGE_LEDGER record's displayed 1,089,880 / 1,107,387 figures came from decoded JavaScript string lengths, not UTF-8 byte counts; do not treat those labels as byte sizes. The CI guard's byte counts are authoritative. No historical ledger bytes were rewritten.

## Scope and safety

This is test infrastructure only. No production `.ino`, GPIO runtime, coin/relay admission, controller/API, pending journal, financial logic, signer, witness, migration, QA-owned source or CoinOperatedEcosystem destination changed. Parent #382 remains deny-only. P0 #177 remains OPEN; the synchronous poll-before-first-sample condition is not fixed by this work.

Physical GPIO/relay/coin/electrical acceptance, 150 power cuts, 30-device/24-hour soak and recovery remain **NOT TESTED**. Protected signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff remain **NOT ACCEPTED**. **PRODUCTION NO-GO.**

## Next exact action

Inspect the terminal Mbed, Native and Full runs at this exact head; then synchronize this handover with their final results. Master must refresh the stale #383 pins in its owned assignment/matrix files. CORE must publish the authenticated controller/event contract and QA must independently approve it before Hardware starts any ISR/event-capture integration.
