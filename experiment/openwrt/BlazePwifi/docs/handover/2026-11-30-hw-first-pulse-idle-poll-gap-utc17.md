# PHX-HARDWARE UTC17 — first-pulse idle-poll gap characterization

**Role:** PHX-HARDWARE  
**Repository:** BlazeDevStudio/BlazingSystems-Experiments  
**PR:** [#389](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/389), OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-poll-window-deferral-20261201-utc16`  
**Parent:** #388@\`490c71e67c75a9c33b430759459d87689c7c244e\`  
**Source/test commit:** `85f25ceb3e0b946ba0cb7fd0a4bc85fcde2ef33a`  
**Master task ID:** null — self-directed Hardware test/audit.

## Finding

The current #389 firmware guard defers the synchronous poll only when `insertMode` is already active or pending pulse/journal evidence exists. In the idle path, both ESP8266 and ESP32 still execute synchronous `post("poll")` before the first `digitalRead(runCoinPin)`. Neither sketch has a coin GPIO ISR/interrupt capture path.

The source-linked host model therefore reproduces this gap:

- Poll becomes due at 1502 ms.
- Configured HTTP timeout is 3500 ms.
- Synthetic 40 ms pulse begins at 2000 ms during that blocking interval.
- Idle schedule observes 0 samples and 1 poll.
- A nonblocking reference schedule observes 20/20 samples.
- An already-active window still defers the poll and observes 20/20 samples.

This is a timing-model result only. It is not a claim that a physical pulse was captured or lost on hardware. In the current deny-only candidate, coin/relay admission remains disabled. The gap must be resolved before any positive coin admission is considered.

## Changes

Only `poll_window_deferral_lab.py` changed in the source/test commit. Added a source-linked assertion that the synchronous poll precedes the first loop coin sample and that no coin interrupt capture path is present, plus explicit idle-gap and nonblocking-reference model output. No firmware sketch, API, schema, credit logic or relay behavior changed.

## Exact CI

- Test-first RED: [Poll #46476212160](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46476212160), exact-source job `142050961547`, failed because the first validator draft used over-escaped regexes. Corrected in `85f25ceb`.
- [Push Poll #46476359782](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46476359782): exact-source `142051478248`, ESP32 PSA 4.0.0 `142051478762`, PSA 3.3.13 `142051478772` — PASS 3/3.
- [PR Poll #46476370216](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46476370216): exact-source `142051514898`, ESP32 PSA 4.0.0 `142051514115`, PSA 3.3.13 `142051514474` — PASS 3/3.
- [Native #46476370160](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46476370160), job `142051673148` — PASS.
- Source-head Full [#46476370152](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46476370152), validation job `142051888346`, failed mandatory handover freshness before controller parity because this docs sync had not yet been committed.

## Coordination / next action

CORE owns authenticated controller producer semantics; QA owns independent protocol assertions; MASTER owns cross-role integration. Hardware requests a coordinated decision between nonblocking poll scheduling and an approved interrupt-capture design. Do not add a dummy API field, weaken QA, or enable coin/relay admission.

**Classification:** source-linked host lab CI VERIFIED; synthetic schedule SIMULATED; physical pulse/electrical recovery, 150 power cuts and 30-device/24-hour soak NOT TESTED; HARDWARE ACCEPTED NO; PRODUCTION NO-GO.


## Terminal docs-head Full result — #46477143896

> **Terminal docs-head Full:** [#46477143896](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46477143896) completed FAILURE at exact docs HEAD `33195eb5215d958e849400857689a059d497820c`. CI-0701 job `142054294822` and mandatory handover freshness gate passed; validation job `142054412820` failed at QA-owned Controller protocol parity. All **14/14 target/platform jobs passed**, including Android job `142054412835`; downstream update bundle, simulations, signing, release, candidate and publication stages were skipped. The controller parity blocker remains CORE/QA-owned; no dummy `config_revision` was added and no QA assertion was weakened.

All 14/14 target/platform jobs passed, including Android. The validation failure is the independent QA controller-parity gate, not a target build failure. Downstream update/simulation/signing/release/candidate/publication stages skipped. P0 first-pulse gap remains unresolved and model-only; coin/relay remain denied.
