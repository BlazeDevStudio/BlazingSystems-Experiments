## PHX-HARDWARE UTC06 — capture queue begin lifecycle guard (test-first RED)

**Role:** PHX-HARDWARE  
**PR:** #400 OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-deny-only-controller-restack-20261202-utc05`  
**Pre-RED HEAD:** `f7dc0ea2ee5b8c04c79a0d4169df2052a5593863`  
**Test-only RED commit:** `1fd4f0b9a29dd80f60d877dc090b53fca1263f03`  
**Base:** #398@`cbe8e2f91178982865333366b93dbff1088003fb`

### Finding and scope

The Hardware-owned `CoinPulseCapture::begin()` method resets `_count`, `_overflow`, and the debounce state on every successful call. A second successful call while the ISR remains attached can therefore erase already captured edge timestamps. Current ESP8266/ESP32 sketches call `begin()` once during setup; no repeated production callsite was found. This is a latent lifecycle/data-loss hazard in the reusable queue API, not an observed live call path.

A new host regression, `testValidReattachDoesNotDiscardQueuedEdge()`, was added first. It attaches a valid pin, queues a timestamp, then attempts a second valid begin. The expected safe behavior is rejection without remapping, reattaching, detaching, or losing the queued timestamp.

### Test-first RED evidence

- Poll run: https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46827345594
- Exact-source job: `143275569045` — expected FAIL at the C++ host assertion that the second begin must be rejected.
- Log: `coin-capture-ESP8266` aborted at `coin_pulse_capture_host_test.cpp:153`; current implementation returned success.
- The source-contract, module-boundary, existing mutation and deterministic-model checks preceding the host compile passed.
- ESP32 host execution was not reached because the workflow's `set -e` loop stopped on the ESP8266 assertion.
- Native synthetic run `46827345705` and target Full runs were still in progress at the last read; no terminal result is transferred.

### Planned bounded fix

Make `begin()` one-shot per object: reject a second call before pin mapping or queue reset, preserving the existing ISR attachment and pending timestamps. Remove the now-unneeded detach/reinitialize path and stored interrupt ID. Update both board headers, the source-linked contract, its failure-injection mutations, and the host harness to use independent queue objects per scenario.

No shared controller API, finance, journal, migration, signer, witness, relay, or positive coin-admission behavior is in scope. Coin and relay remain DENIED.

### Acceptance classification

- Regression: **SIMULATED / CI RED reproduced**.
- Runtime firmware fix: **NOT YET APPLIED**.
- Physical GPIO/electrical behavior and LittleFS power-loss recovery: **NOT TESTED**.
- 150 power cuts / 30-device 24-hour soak: **NOT TESTED**.
- HARDWARE ACCEPTED: **NO**; PRODUCTION READY: **NO-GO**.

**Next exact action:** implement the one-shot guard in both `CoinPulseCapture.h` copies, align source/mutation contracts and host object lifetimes, then run exact-head Poll and Full.
