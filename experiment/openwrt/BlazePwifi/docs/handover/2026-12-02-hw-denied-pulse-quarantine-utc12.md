# PHX-HARDWARE UTC12 — bounded local diagnostic quarantine

**Role:** PHX-HARDWARE  
**Repository:** BlazeDevStudio/BlazingSystems-Experiments  
**Branch:** phoenix/hw-deny-only-controller-restack-20261202-utc05  
**Source commit:** 090e97703c0d94535378eb3fdcbedf880a72bf10  
**PR:** #400 (DRAFT, unmerged)  
**Base:** cbe8e2f91178982865333366b93dbff1088003fb

## Scope and change

This is a local firmware evidence-preservation change only. It does not implement a controller receipt, credit, replay, financial ledger, relay enable, shared API or migration.

- Added non-destructive `snapshot()` and prefix `acknowledge()` to both ESP8266/ESP32 ISR capture queues.
- Added a monotonically incremented overflow epoch. An acknowledgement clears the overflow latch only if no newer overflow occurred during persistence.
- Added matching board-local `CoinPulseQuarantine.h` helpers. They append bounded `PHXQ1` diagnostic records with device ID, log offset, timestamps, overflow marker and fixed reason.
- Append is refused for a malformed/torn tail, a full log, invalid reason, short write, missing file handle, prefix CRC mismatch or byte-for-byte readback mismatch.
- Denied/ambiguous pulses are acknowledged only after append/readback succeeds. Normal capture is acknowledged only after the existing pending journal write succeeds.
- A failed persistence path leaves the snapshot queued in RAM, latches the processor off, marks storage unavailable and retains deny-only outputs.

## Exact CI evidence for the first source commit

- Poll workflow: [46880018432](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46880018432) — **FAILED**. The exact-source job stopped at the older overflow source contract, which expected the old `_overflow=true` block and did not include the new `_overflowEpoch` increment. New quarantine host tests were not reached.
- Full build: [46880018355](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46880018355) — **VALIDATION FAILED** at the handover freshness gate. The source commit preceded the live handover update. Some target jobs were still running at the time of inspection; no full-matrix pass is claimed.
- Native synthetic journal: [46880018142](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46880018142) — **IN PROGRESS** at the time of this checkpoint; no result claimed.

## Safety and limitations

- Coin admission remains denied; relay activation remains denied.
- The quarantine file is diagnostic and unauthenticated. It is not a durable accounting journal or receipt.
- Readback is not a flash fsync or power-loss guarantee.
- No physical GPIO, LittleFS recovery, electrical pulse, power-cut, soak or hardware acceptance test was performed.
- Controller register/poll parity remains a separate CORE/QA blocker.
- The v11 Google Drive registry was not accessible through an authenticated Drive read connector in this activation; no registry content was inferred from older checkpoints.

## Next exact action

Re-run exact-head Poll and Full workflows after the follow-up contract/handover commit. Fix only proven failures, then request independent PHX-QA review. Keep PR #400 DRAFT and do not merge, flash, credit or enable relays.


## Follow-up reconciliation

- The local diagnostic file is `/coin-pulse-quarantine-v1.log`, intentionally distinct from PR #283's `/quarantine.log` to prevent incompatible formats from sharing one file.
- Follow-up source/contract commit: `97f1333f7a208bf99b3edfbc58524981032e7768`.
- Poll run [46880725848](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46880725848) failed in the module path-coverage mutation because the workflow listed the ESP32 capture header twice. This is a test-harness/path-filter defect, not a firmware acceptance result.
- Native run [46880725879](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46880725879) passed.
- Full run [46880716818](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46880716818) passed handover freshness and static/security checks but failed Controller protocol parity; target matrix was still in progress. No target-matrix pass is claimed.
- Next action: update the admission/fail-closed mutation harness to cover the new quarantine-before-ack branch structure, then rerun Poll/Full at the new exact head. Keep PR #400 DRAFT and all admission denied.


## PHX-HARDWARE UTC12 follow-up 2 — mutation harness reconciliation

- Source/contract commit under test: `503f17cf409bcccd471f66fd018ae732e377084f`.
- Poll run `46881220586`: ESP32 PSA 3.3.13 and 4.0.0 jobs PASS; exact-source FAILED in the stale admission mutation harness, which still expected pre-quarantine `failClosedCoinCapture` messages and a return immediately adjacent to the call. The new source contract and module path-coverage checks passed before that failure; host quarantine tests were not reached.
- Native synthetic journal run `46881220371`: PASS (lab only).
- Full build run `46881220402`: CI docs-sync job PASS; validation and target jobs were still in progress at this checkpoint. The preceding Full run `46880716818` passed handover freshness but failed Controller protocol parity. No Full workflow or target-matrix pass is claimed.
- Follow-up updates the admission and fail-closed mutation harnesses to target the new quarantine-before-ack branches and outer fail-closed returns. It does not weaken the deny-only gate.
- Next exact action: rerun Poll/Full at the new head; verify the new quarantine source contract and host tests execute; inspect every exact-SHA job/log before making any acceptance claim.


## PHX-HARDWARE UTC12 follow-up 3 — module manifest correction

- Exact-head Poll run `46881666719`: source contract, lifecycle mutations, drain/overflow-epoch mutations, admission/quarantine mutations and the nine fail-closed branch-return injections executed before the module-boundary contract failed. The only reported failure was the module manifest omitting the new top-level `block_after` helper in `coin_pulse_capture_fail_closed_mutations.py`. The quarantine contract and host compile were not reached.
- ESP32 PSA jobs were still running at the checkpoint. Native synthetic run `46881666615` and Full build run `46881666745` were still in progress; no results are claimed.
- The follow-up adds `block_after` to the module contract's exact function manifest. This is a test-structure declaration only; no runtime behavior is changed in this commit.
- Next exact action: rerun Poll/Full on the new head, require the quarantine source contract and host failure-injection compile to execute, and inspect all target jobs. Keep the PR DRAFT and deny-only.


<!-- PHX-HW-20261202T13Z-QUARANTINE-PREFIX-FAILURE-INJECTION-001:START -->
## PHX-HARDWARE UTC13 — quarantine torn-prefix and read-failure regression (CI VERIFIED / FULL HANDOVER REFRESH REQUIRED)

- **Task ID:** null — self-selected Hardware-owned regression hardening; no numeric Master assignment.
- **Repository / PR:** [BlazeDevStudio/BlazingSystems-Experiments #400](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/400), OPEN / DRAFT / UNMERGED.
- **Branch:** `phoenix/hw-deny-only-controller-restack-20261202-utc05`; base #398 @ `cbe8e2f91178982865333366b93dbff1088003fb`.
- **Source/test commit:** `de5bf5ff7277db9b36c0836533f9353e8c028126`; parent `161f956b0362022af3e81e6f6f34d4e54ae4bb0c`.

### Actual changes
- `tests/host/coin_pulse_capture_host_test.cpp`: added deterministic fake-filesystem read failure injection; verifies an existing unterminated/torn quarantine tail is rejected without appending; verifies a prefix read failure is rejected without modifying existing bytes. Host totals are ESP8266 **20** scenarios and ESP32 **18**.
- `esp8266/BlazePwifiVendo/coin_pulse_quarantine_contract.py`: clarified the contract as **bounded local** quarantine, not durable accounting; asserts the torn-tail check, prefix fingerprint, readback byte comparison, readback exhaustion, short-write rejection, and write/flush/close/check/readback order.
- Added four source-contract failure injections: torn-tail guard removed, short-write guard removed, readback byte comparison removed, and existing-prefix fingerprint check removed. Total source-contract quarantine mutations: **6**.
- No runtime `.ino/.h`, controller API, accounting, replay, relay, signer, witness, or migration behavior changed.

### Exact-head evidence — source/test SHA `de5bf5ff7277db9b36c0836533f9353e8c028126`
- Hardware Poll [#46888998686](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46888998686): **3/3 PASS** — exact-source job `143487668967`, ESP32 PSA 3.3.13 `143487669478`, ESP32 PSA 4.0.0 `143487669504`.
- Exact-source log: **84/84** capture mutations rejected (42 per board); quarantine source contract **6 mutations**; compiled host tests **20 ESP8266 / 18 ESP32**.
- Native synthetic [#46888998648](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46888998648), job `143487669644`: PASS — **SIMULATED / LAB ONLY**.
- Full build [#46888998574](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46888998574), validation job `143487806580`: FAILED at mandatory handover freshness step 3. The gate identifies `coin_pulse_capture_drain_mutations.py` and `coin_pulse_capture_source_contract.py` as newer than the root `PROJECT_HANDOVER.md` checkpoint `92353667d9356ca45f5d0a0ecb9bba10e258f613`. Target jobs were still running at inspection; no target-matrix pass is claimed for this run.
- Prior Master exact-Full audit [#46881879617](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46881879617) reached and failed controller protocol parity after 14/14 target builds; current run #46888998574 did not reach parity because handover freshness failed first.

### Evidence boundary / safety
- The quarantine file is an uncredited local diagnostic record. Append/flush/close/readback checks are **not** fsync, atomic replacement, flash power-loss proof, a receipt, a replay authority, or a financial ledger.
- The new fake-filesystem tests are **SIMULATED**. LittleFS reset/power-loss recovery, physical GPIO/electrical behavior, 150 power cuts, and 30-device/24-hour soak remain **NOT TESTED**.
- Coin admission and relay activation remain **DENIED**. No physical flash, reset, live money, migration, merge, release, or deployment.

### Next exact action
Synchronize this source/test SHA into all three canonical handovers, then rerun exact-head Full so it passes freshness and reaches the independent controller parity gate. CORE owns the authenticated register/poll response contract and golden vectors; QA owns independent parity review; Hardware changes no consumer API until approved.

<!-- PHX-HW-20261202T13Z-QUARANTINE-PREFIX-FAILURE-INJECTION-001:END -->

## 2026-12-02 21:03 Asia/Manila — UTC13 terminal Full parity result

- **Task:** `PHX-HW-20261202T13Z-QUARANTINE-PREFIX-FAILURE-INJECTION-001`; PR #400 OPEN/DRAFT/UNMERGED; source/test SHA `de5bf5ff7277db9b36c0836533f9353e8c028126`; docs-head tested `86e365e09d64a36dc45991e244a3bc356810f4fb`.
- **Focused Poll:** #46888998686 PASS 3/3 (exact-source 143487668967; PSA3.3.13 143487669478; PSA4.0.0 143487669504). Exact-source: 84 capture mutations rejected (42/board), quarantine contract 6 mutations, host 20 ESP8266 / 18 ESP32.
- **Native:** #46888998648 job 143487669644 PASS — SIMULATED / LAB ONLY.
- **Docs-head Poll/Native:** #46889759363 PASS 3/3; #46889759301 job 143490336615 PASS — SIMULATED / LAB ONLY.
- **Docs-head Full:** #46889759333. Mandatory freshness, HND-0700, CI-0701 and validation steps 1–13 PASS; Controller protocol parity step 14 FAILED in job 143490471556. All 14/14 target/platform jobs PASS, including Android 143490471613. Downstream update bundle, V04 simulations, signing, candidate, prerelease and release jobs skipped. This is not a Full acceptance.
- **Parity cause:** candidate ESP8266/ESP32 sketches contain no `config_revision`; current main has one each; unchanged `tests/controllers.sh` requires it. Neither main nor candidate exposes an approved `response_sig`. Shared CORE/QA ownership; no placeholder or ad-hoc API was added.
- **Scope/rollback:** no runtime firmware, controller, finance, replay, relay, signer, witness or migration change. Revert only the host test and source-contract commit if QA finds a false positive. No physical state or customer data touched.
- **NEXT ACTION:** CORE publishes canonical authenticated register/poll response bytes and golden vectors; QA independently reconciles parity; MASTER coordinates. Hardware implements only the approved consumer, then repeats exact-head Poll/Native/Full. Keep coin/relay denied and PR #400 DRAFT.
