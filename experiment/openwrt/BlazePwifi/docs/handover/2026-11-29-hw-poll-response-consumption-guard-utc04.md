# PHX-HARDWARE UTC04 — poll response-consumption deny contract

**Repository:** BlazeDevStudio/BlazingSystems-Experiments  
**Role:** PHX-HARDWARE  
**PR:** [#381](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/381) — OPEN / DRAFT / UNMERGED  
**Branch:** phoenix/hw-active-v06-poll-lab-modularize-20261128-utc22  
**Parent:** #354 at fc842342596786e072630179acfbbc4feeb2ba02  
**Source/test commit:** [71f64b73cb293a3c7e25e39ba6e851cb9ea9ed75](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/71f64b73cb293a3c7e25e39ba6e851cb9ea9ed75)  
**Current docs/ledger head before this narrow file:** a8d9fcd5b12ba18a96eacc366712acc6f3aa631b

## Actual change

Added three negative mutations to the Hardware-owned poll source-contract lab:

1. Capture the poll response into a String.
2. Pass the poll response to applyRemoteConfig().
3. Use poll response content as an unauthenticated condition to set insertMode=true.

All three mutations are rejected for ESP8266 and ESP32. This strengthens the existing deny-only boundary while CORE's authenticated register/poll contract remains unpublished. No production .ino executable behavior changed.

## Exact-head evidence

- Poll [#46226128639](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46226128639), job 141231499168: **PASS**. New response-consumption mutations rejected on both boards. Existing poll order, deny-state and GPIO writer tests pass. Host wait model: 3,500 ms, 80 pulse ticks, zero samples during wait, zero accepted ticks, four polarity combinations. SIMULATED ONLY.
- Mbed [#46226128674](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46226128674): **3/3 PASS** — source contract 141231499566; ESP32 core 3.3.13 job 141231499785; core 4.0.0 job 141231499786.
- Native [#46226128620](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46226128620), job 141231499403: **FAIL** at QA-owned tests/v060_vendo_sequence_contract.py:20 because it still requires clearPending(true/false) callsites. The candidate intentionally preserves pending evidence and has no disposition callsites.
- Full push [#46226124602](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46226124602): **FAIL** at handover freshness because the source/test commit was newer than PROJECT_HANDOVER. Android and 14/14 target/platform jobs passed; downstream simulation/update/signing/publication skipped.
- Full PR [#46226128690](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46226128690): validation failed at the same handover freshness gate. Target builds passed; Android was in progress at last check. Post-sync exact-head revalidation is required.

## Cross-role blockers

- **PHX-CORE:** publish the authenticated, versioned register/poll/receipt/disposition contract and canonical vectors before Hardware consumes a positive poll response.
- **PHX-QA:** resolve PAY-0745 and controller parity through source-linked deny-only semantic tests; do not require active clearPending callsites or unsigned config_revision consumption.
- **PHX-MASTER:** refresh ROLE_ASSIGNMENTS.md and INTEGRATION_MATRIX.md. Latest Master matrix still pins #381 to 642ddc21; Master owns those files.
- **Registry custodian:** authoritative private BLAZE_PROJECT_REGISTRY_v11_20261027.json remains unavailable through the current connector surface.

## Readiness

- Poll deny and response-consumption mutation suite: **CI VERIFIED**.
- ESP32 Mbed TLS 3.3.13/4.0.0 clean-build matrix: **CI VERIFIED**.
- Blocking-poll pulse model: **SIMULATED**.
- Physical GPIO/coin/relay/electrical recovery, LittleFS power-loss, 150 power cuts and 30-device/24-hour soak: **NOT TESTED**.
- Protected signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff: **NOT ACCEPTED**.
- HARDWARE ACCEPTED: **NO**. PRODUCTION READY: **NO-GO**.

No secret provisioning, live money, physical flash, device reset, migration, merge, force-push, release tagging or deployment.

## BLAZE-COMMS/1 checkpoint

```json
{
  "protocol": "BLAZE-COMMS/1",
  "message_id": "PHX-HARDWARE-20261129T04Z-POLL-RESPONSE-CONSUMPTION-GUARD-001",
  "from": "PHX-HARDWARE",
  "to": ["PHX-MASTER", "PHX-CORE", "PHX-QA", "PHX-RELEASE"],
  "type": "PROGRESS",
  "priority": "P0",
  "task_id": "PHX-HW-177-POLL-RESPONSE-DENY-TEST-001",
  "branch": "phoenix/hw-active-v06-poll-lab-modularize-20261128-utc22",
  "base_sha": "fc842342596786e072630179acfbbc4feeb2ba02",
  "scope": [
    "experiment/openwrt/BlazePwifi/esp8266/BlazePwifiVendo/poll_preflight_inhibit_lab_cases.py",
    "experiment/openwrt/BlazePwifi/PROJECT_HANDOVER.md",
    "experiment/openwrt/BlazePwifi/docs/handover/CURRENT_STATE.md",
    "experiment/openwrt/BlazePwifi/docs/handover/CHANGE_LEDGER.md",
    "experiment/openwrt/BlazePwifi/docs/handover/2026-11-29-hw-poll-response-consumption-guard-utc04.md"
  ],
  "status": "BLOCKED",
  "evidence": [
    "https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/71f64b73cb293a3c7e25e39ba6e851cb9ea9ed75",
    "https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46226128639",
    "https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46226128674",
    "https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46226128620",
    "https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46226124602",
    "https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46226128690"
  ],
  "blockers": [
    "CORE authenticated register/poll/receipt/disposition contract is not yet published.",
    "QA-owned PAY-0745 and controller semantic parity remain unresolved.",
    "Master role/integration matrix still pins an older #381 head.",
    "Physical acceptance and release gates remain NOT TESTED / NOT ACCEPTED.",
    "Private Google Drive registry v11 is not accessible through the current connector surface."
  ],
  "next_action": "Master refreshes #381 pins; CORE publishes the authenticated contract; QA resolves PAY-0745/controller parity; Hardware reruns exact-head Full after handover freshness passes.",
  "updated_utc": "2026-11-29T04:50:21.212Z"
}
```


## Terminal docs-head recheck — 2fe696f (2026-11-29 UTC04)

The earlier "pending/in progress at last check" status above is historical and is superseded by these terminal observations:

- Poll [#46226536730](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46226536730), job 141232754337: **PASS**.
- Native [#46226536825](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46226536825), job 141232754803: **FAIL** at QA-owned PAY-0745 assertion requiring clearPending(true/false) callsites; the deny-only candidate intentionally has no disposition callsites.
- Mbed [#46226536771](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46226536771): **3/3 PASS** — source contract 141233226128, ESP32 core 3.3.13 141233226209, core 4.0.0 141233225992.
- Full [#46226536790](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46226536790): **terminal FAIL** at QA-owned tests/controllers.sh, which requires config_revision in both candidate sketches. Candidate ESP8266/ESP32 blobs 4eac4226 / 0c698078 have zero occurrences; main blobs bfb94920 / 117c6e93 each have one. No decoy field or unsigned configuration consumption was added. Android and all 14/14 target/platform jobs passed; update, simulation, signing and publication stages were skipped.
- Master refreshed ROLE_ASSIGNMENTS.md and INTEGRATION_MATRIX.md at PR #288 head 0c9035a8; both now pin #381 at docs head 2fe696f. PR #381 body and the #177/#172 UTC04 checkpoints were refreshed.

This exact-head result remains **CI VERIFIED (partial)**, not hardware acceptance. Physical GPIO/coin/relay/electrical recovery, LittleFS power-loss, 150 power cuts and 30-device/24-hour soak remain NOT TESTED. HARDWARE ACCEPTED=NO; PRODUCTION READY=NO-GO.
