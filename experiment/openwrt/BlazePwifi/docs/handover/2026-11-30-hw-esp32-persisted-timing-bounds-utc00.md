# PHX-HARDWARE UTC00 — ESP32 persisted timing bounds

**Date:** 2026-11-30 (UTC hour 00; Asia/Manila)  
**Role:** PHX-HARDWARE  
**Task ID:** null — MASTER has not assigned one  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**PR:** [#385](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/385), OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-active-v06-output-guard-offsets-20261130-utc00-timing-bounds`  
**Parent:** #384@`f47d95e3855586a0350b1e7b4ef8c8755719c92d`  
**Source commit:** [`78414f7e31818cdab7690d3bb51b701f25f16a21`](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/78414f7e31818cdab7690d3bb51b701f25f16a21)

## 1. Why this task was selected

The live active-v0.6 branch `blazepwifi-v0.6.0-audit-foundation` still stored ESP32 Preferences `debounce` and `groupms` values by directly casting uint32 values to uint16. The current #384 candidate contained the same defect. An oversized persisted value could wrap before policy validation. This is a Hardware-owned, reversible timing-safety correction and does not require a shared CORE API change.

An older Hardware DRAFT [#299](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/299) contains an equivalent earlier implementation on a separate stale stack. It was not modified. MASTER must reconcile/supersede the duplicate before integration.

## 2. Exact source changes

Changed:
- `experiment/openwrt/BlazePwifi/esp32/BlazePwifiVendo32/BlazePwifiVendo32.ino`
- `experiment/openwrt/BlazePwifi/esp8266/BlazePwifiVendo/esp32_timing_bounds_lab.py` (new)
- `.github/workflows/phx-hw-poll-preflight-inhibit.yml`

The firmware now defines `boundedTimingMs(uint32_t raw, uint16_t minimum, uint16_t maximum)` and clamps before narrowing:
- coin debounce: 1..2000 ms;
- pulse grouping: 10..10000 ms.

The new host lab uses the shared lexical-safe `firmware_source_extract.py` and bounded `firmware_lab_process.py` helper. It verifies source callsites, runs 12 boundary/overflow cases, and injects three regressions:
- direct uint32-to-uint16 narrowing;
- removed upper clamp;
- removed lower clamp.

The existing exact-source Poll workflow now invokes the new lab. No new workflow or production release path was added.

## 3. Test-first RED / GREEN evidence

### RED

[Poll #46331085278](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46331085278), exact-source job `141560803249`, failed as expected at the absent `uint16_t boundedTimingMs(` source contract before the firmware helper was added.

### GREEN

[Poll #46331192930](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46331192930), exact head `78414f7e31818cdab7690d3bb51b701f25f16a21`:

| Job | Exact job ID | Result |
|---|---:|---|
| Exact-source / boundary and failure-injection lab | `141561157675` | PASS |
| ESP32 core 3.3.13 | `141561157316` | PASS |
| ESP32 core 4.0.0 | `141561157653` | PASS |

Exact-source log markers:
- `ESP32_TIMING_BOUNDS_DIRECT_NARROWING_MUTATION_REJECTED`
- `ESP32_TIMING_BOUNDS_UPPER_OVERFLOW_MUTATION_REJECTED`
- `ESP32_TIMING_BOUNDS_LOWER_UNDERFLOW_MUTATION_REJECTED`
- `ESP32_TIMING_BOUNDS_PASS 12 boundary/overflow cases`

Existing source gates also passed: process-group descendant handling, bounded output tails, poll/startup deny guards, output-enable ordering and PSA SHA-256 failure injections.

### Full integration attempt

[Full #46331192941](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46331192941) at source SHA `78414f7e31818cdab7690d3bb51b701f25f16a21` completed with FAILURE at the mandatory handover freshness gate. CI-0701 passed; all 14/14 target/platform build jobs passed, including ESP8266, ESP32, Android, OpenWrt boards and x86. Update/simulation/signing/release stages were skipped. This was a documentation-order failure, not a firmware compile failure. The post-source synchronization commit records this work; a docs-head Full rerun is still required.

Parallel [native synthetic journal run #46331192923](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46331192923) passed PAY-0715/PAY-0718 checks. It is not physical hardware evidence.

## 4. Scope and safety

No controller register/poll schema, event/receipt contract, pending journal, financial authority, accounting/replay, signer, witness, migration, GPIO polarity, relay admission or production update behavior changed.

Coin/relay admission remains fail-closed. No secrets, live money, physical flashing, device reset, production migration, signer provisioning, merge, release tag, deployment or cutover occurred.

## 5. Revalidated blockers

- [#177 Hardware P0](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/issues/177): poll-before-first-sample and physical coin ingress remain unresolved.
- [#266 cleanup-first](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/issues/266): 0/7 accepted.
- [#239](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/239), [#254](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/254), [#283](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/283): open protected DRAFTs, unchanged.
- [#288 Master](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/288): role/matrix pins need #385 registration and an explicit #299 duplicate-stack decision.
- [#31/#32 finance](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/issues/31): migration and durable accounting/replay not accepted.
- [#34 safety](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/issues/34): 150 power cuts, 30 devices/24-hour soak and electrical pulse/recovery NOT TESTED.
- [#43 witness](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/issues/43): protected anti-rollback signer/witness not accepted.
- Independent QA/release signoff not accepted.
- Private `BLAZE_PROJECT_REGISTRY_v11_20261027.json` could not be read through the current connected tool surface; no older registry was substituted.

## 6. Next exact action

Run docs-head Poll and Full against the post-source synchronization HEAD. If Full reaches controller parity and fails, coordinate with PHX-CORE and PHX-QA; do not insert a dummy `config_revision` field or weaken the assertion. MASTER registers #385 and decides how to retire/reconcile #299. Physical acceptance remains a separate noncustomer lab gate.


## Source+docs freshness co-commit

The post-source documentation sync is co-committed with a comment-only source clarification above the ESP32 persisted timing helper so the Full workflow is triggered on a head where source and handover checkpoints share the same commit. The functional fix remains source commit `78414f7e31818cdab7690d3bb51b701f25f16a21`. Exact-head Full result must be re-read before this record is promoted beyond IN_PROGRESS.


## Exact-head Full parity checkpoint — 2026-11-30 UTC00

- Head `6178ac644fce2ee9b617c3cd7172c1aa3c116bc8`: Poll #46332076331 PASS 3/3; Native synthetic #46332076377 PASS.
- Full #46332076338: HND-0700/CI-0701 PASS; validate `141564233805` FAIL at `tests/controllers.sh:21` (`config_revision`). Candidate ESP8266/ESP32 0 occurrences; main 1 each. At checkpoint 11/14 target jobs passed; ESP32, Android and optional Orange Pi Zero were still in progress. No downstream update, simulation, signing or release acceptance.
- This is a CORE producer / QA assertion contract blocker. Hardware did not add a dummy field or change the controller API. Re-read terminal target status next activation.
