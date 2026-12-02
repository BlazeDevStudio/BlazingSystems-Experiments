# PHX-HARDWARE UTC12 — durable denied-pulse quarantine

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
