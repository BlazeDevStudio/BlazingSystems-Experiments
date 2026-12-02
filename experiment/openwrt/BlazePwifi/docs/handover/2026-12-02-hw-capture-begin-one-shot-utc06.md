## PHX-HARDWARE UTC06 — capture queue begin lifecycle guard (source fix)

**Role:** PHX-HARDWARE  
**PR:** #400 OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-deny-only-controller-restack-20261202-utc05`  
**Source/test HEAD:** `1dc395bc769b776f2ea9770403f7e0e3343a9fd6`  
**Test-first RED:** `1fd4f0b9a29dd80f60d877dc090b53fca1263f03`  
**Pre-fix docs checkpoint:** `be2637f6f1d6885e5b60a9d58e89042ce956d4ba`

### Source changes

- Both ESP8266 and ESP32 `CoinPulseCapture.h` now make `begin()` one-shot per object. A second call returns false before pin mapping, detach, or queue reset; the original ISR attachment and queued timestamp remain intact.
- Removed the now-unused stored interrupt ID and detach/reinitialize helper. This makes the queue lifecycle explicit; runtime pin reconfiguration is not supported by this object and would require a separately reviewed stop/reconfigure API.
- Updated the source-linked contract to enforce guard-before-validation/mapping/reset ordering and reject detach/reinitialization paths.
- Replaced obsolete detach/storage mutation injections with two regressions: removing the one-shot guard and moving queue reset ahead of the guard.
- Refactored the host harness to use an independent queue object per scenario, and changed valid/invalid reattach tests to verify the original handler and queued edge are preserved.

### Exact-head test evidence

- RED: [Poll #46827345594](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46827345594), exact-source job `143275569045` failed at the new valid-reattach assertion on ESP8266, proving the prior implementation returned success and reset the queue.
- Fix: [Poll #46828201939](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46828201939), exact-source job `143278445848` **PASS**. Source/module/mutation/model checks passed; host queue binaries passed ESP8266 **11 scenarios** and ESP32 **9 scenarios**. Capture failure injection remained **64 rejected mutations**.
- [Native synthetic #46828201847](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46828201847), job `143278445837`: PASS, LAB ONLY.
- Full/Build run [#46828194649](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46828194649) terminally failed at mandatory handover freshness because this documentation checkpoint preceded source commit `1dc395bc`. Controller parity was **not reached** on that run. This post-source handover update is required before a new Full run.
- ESP32 PSA Poll jobs and the target matrix were still running at the last read; no terminal matrix result is transferred to this head.

### Safety and acceptance boundary

The change does not enable positive coin admission, relay activation, financial disposition, quarantine acknowledgement, controller response semantics, migration, signer or witness. Coin and relay remain DENIED. Current sketches call `begin()` once in setup; no repeated live callsite was found.

- Source/host regression: **CI VERIFIED** at exact source/test head.
- Native synthetic: **SIMULATED / LAB ONLY**.
- Poll ESP32 PSA matrix: **IN PROGRESS at last read**.
- Full: **FAILED at stale-handover freshness; controller parity not reached**.
- Physical GPIO/electrical recovery, LittleFS power-loss, 150 power cuts, 30-device/24-hour soak: **NOT TESTED**.
- HARDWARE ACCEPTED: **NO**; PRODUCTION READY: **NO-GO**.

**Next exact action:** rerun exact-head Poll and Full on the post-source handover head; keep CORE/QA-owned controller parity blocked until the authenticated producer contract and golden vectors are approved.

