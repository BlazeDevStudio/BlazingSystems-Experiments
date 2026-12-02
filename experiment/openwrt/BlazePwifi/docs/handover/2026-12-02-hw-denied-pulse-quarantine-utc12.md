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
- Next action: remove the duplicate path, include the quarantine files in the workflow path-coverage contract, then rerun Poll/Full at the new exact head. Keep PR #400 DRAFT and all admission denied.
