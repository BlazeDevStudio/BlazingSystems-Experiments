# PHX-HARDWARE — pending-event overlap fail-closed correction

**Recorded:** 2026-12-01 UTC12  
**Task:** `PHX-HW-PENDING-READY-FAIL-CLOSED-20261201T12Z-001`  
**Role:** PHX-HARDWARE  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**PR:** [#392](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/392) — OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-first-pulse-capture-restack-20261201-utc09`  
**Base:** #389@ `32547c0ca8d5d64894df95423edcbd19878528f6`

## Source changes

- Test-first commit `6988a6b21f3a8d78eb8ae7bf91fcf46362beef9c` added a source assertion requiring a dedicated `pendingReady` fail-closed branch and a mutation that removes the fail-closed call.
- RED Poll [#46648440258](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46648440258), exact-source job `142645821461`, failed at the new assertion as intended.
- Source fix commit `d68c5968577bd7266b82014b906e6024a5db8c5b` updates both:
  - `experiment/openwrt/BlazePwifi/esp8266/BlazePwifiVendo/BlazePwifiVendo.ino`
  - `experiment/openwrt/BlazePwifi/esp32/BlazePwifiVendo32/BlazePwifiVendo32.ino`
- A captured pulse arriving while an earlier event is `pendingReady` now invokes `failClosedCoinCapture()` before the ordinary deny/discard branch. The helper disables further storage/intake, keeps outputs OFF, and preserves the existing pending journal. No `clearPending()`, ACK, credit, or new financial schema is introduced.
- `coin_pulse_capture_contract.py` now asserts this invariant and injects the corresponding removal mutation. The contract has 16 mutations per board (32 total).

## CI at source head

- Push Poll [#46648612342](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46648612342): exact-source `142646414818` PASS; PSA 3.3.13 `142646415303` PASS; PSA 4.0.0 `142646415402` failed at core installation.
- PR Poll [#46648624734](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46648624734): exact-source `142646456767` PASS; PSA 3.3.13 `142646457406` PASS; PSA 4.0.0 `142646457312` pending at last read.
- Native [#46648624784](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46648624784): PASS.
- Full [#46648624762](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46648624762): mandatory handover freshness failed because this source commit preceded the synchronized docs commit. No controller-parity result is inferred.

## Limits

This is fail-closed firmware hardening, not paid admission or durable quarantine for the additional edge. Idle deny-only poll pulses remain discarded. No CORE producer semantics, QA assertions, authentication envelope, journal schema, or release authority changed. Physical GPIO/electrical acceptance and production gates remain NOT TESTED / NOT ACCEPTED.

Coin/relay admission remains DENIED. No hardware flashing, device reset, live payment, production migration, signer provisioning, release tagging, deployment or cutover. No Codex.

## Next

Rerun exact-head Poll/Native/Full after synchronized docs. Resolve authenticated `config_revision` producer/golden vectors with CORE and independent QA before any positive admission or consumer implementation.


## PHX-HARDWARE UTC12 terminal exact-head reconciliation

Recorded: 2026-12-01T12:50Z

- **Terminal docs HEAD:** `1db0f006891166c799102b2e6d6a5e3cd974636d`.
- Poll [#46649060411](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46649060411): **PASS 3/3** — exact-source job `142648002930`, ESP32 PSA 4.0.0 job `142648003385`, ESP32 PSA 3.3.13 job `142648003582`.
- Native [#46649060574](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46649060574): **PASS**, job `142648003573`.
- Full [#46649060682](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46649060682): **TERMINAL FAIL**. Mandatory handover freshness passed (validation job `142648279430`, step 3); controller protocol parity failed (same job, step 14). All **14/14 target/platform jobs PASS**: ESP8266, ESP32, Android, Ruijie, x86_64 and Orange Pi variants. Update bundle, V04 simulations, signing and release/publication remain skipped after validation failure.
- Exact parity recheck: candidate ESP8266 blob `0f5061c04c80b01ed15b2fa04aa9699e315724ea` and ESP32 blob `a919f6d85b13c67c0019fd6d30fefb2416e0cd3b` have zero `config_revision` occurrences; main blobs `bfb94920eb0a189ca01d52e5443954fa133f5423` and `117c6e937e8f12f3890ace2ae23b3a23ff1c3df0` have one each. QA check is lexical; CORE owns authenticated producer semantics/golden vectors, QA owns independent semantic parity, HARDWARE owns consumers.
- The pending-event fail-closed source change remains CI VERIFIED; it does not resolve idle-poll deny/discard, protocol parity, or physical acceptance.
- Coin/relay remain DENIED. Physical GPIO/electrical acceptance, 150 power cuts, 30-device/24-hour soak remain NOT TESTED. Signer/witness, anti-rollback, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff remain NOT ACCEPTED.
- **Next exact action:** CORE publishes the authenticated versioned controller producer contract and golden vectors; QA independently validates semantic parity; MASTER resolves stack selection; HARDWARE implements only the reviewed consumer and reruns exact-head Full.

