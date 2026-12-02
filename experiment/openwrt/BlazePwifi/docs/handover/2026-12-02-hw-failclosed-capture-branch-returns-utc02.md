<!-- PHX-HW-20261202T02Z-FAILCLOSED-CAPTURE-RETURNS:START -->
## PHX-HARDWARE UTC02 — every fail-closed capture branch returns

**Task ID:** null (no Master task ID assigned; self-selected reversible regression-contract work)  
**Status:** **CI VERIFIED** — corrected docs-head push Poll and PR Poll both 3/3 PASS; Full validation failed at shared Controller parity; 13/14 target jobs passed and Android remained in progress at last readback  
**PR:** [#398](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/398), DRAFT / UNMERGED, child of #397  
**Branch:** `phoenix/hw-first-pulse-capture-restack-failclosed-returns-20261202-utc02`  
**Current docs head:** `c1326304e49cb8bb1b193d416550c1f66defb9d8`  
**Functional source-contract fix:** `4f8dc171e10e56f5f5fac7f9d1bdbf3226ed3295` (current source file also has a Python-only explanatory comment)  
**Parent #397 base:** `843b96d3c5dadf8e8b3bc0b6edfacc3207595454`

### Finding and change
The ESP8266/ESP32 source already returned after every fail-closed call. The previous source contract required the helper call for overflow, unresolved pending, multiple groups, capacity, target mismatch and pending-journal write failure, but did not require the return. The denied-admission branch alone had a return-specific assertion. This was a regression-test coverage gap, not an observed runtime defect.

The source contract now requires every `failClosedCoinCapture()` call in `processCapturedCoinPulses()` to be followed by `return;` before its branch closes. The mutation harness removes each of seven returns independently on both boards.

### Test-first and exact-head Poll evidence
- Corrected RED commit `aa3d533b8587f08b4beb0486a7f428f5ec68e281`; Poll [#46797164752](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46797164752), exact-source job `143174020696`, failed as intended because the old contract accepted `fail-closed-return-removed-1`.
- Earlier matcher/source-regex commits `c98c7242` and `460b90d9` had over-escaped regex anchors; those harness-authoring failures are retained and documented, not presented as intended RED evidence.
- Corrected docs-head push Poll [#46797768346](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46797768346): **3/3 PASS** — exact-source `143175998619`, ESP32 PSA 4.0.0 `143175998151`, PSA 3.3.13 `143175998546`.
- Corrected docs-head PR Poll [#46797773923](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46797773923): **3/3 PASS** — exact-source `143176015256`, PSA 3.3.13 `143176015526`, PSA 4.0.0 `143176015814`.
- Exact-source output on `c1326304`: **64/64 mutations rejected** (32 per board), 5 blocked-poll model cases, 1 drain-race model case; actual bounded C++ queue host compile/run for ESP8266 and ESP32 passed.

### Full integration
Full [#46797773930](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46797773930) is still in progress at last readback. Validation job `143176197230` failed at Controller protocol parity step 14 (`tests/controllers.sh`); mandatory handover freshness, fail-closed handover regression, HND-0700, CI-0701, form decoder, static, v0.3, admin security, config API and template gallery passed. **13/14** target/platform jobs had passed; Android job `143176197173` was still building. ESP32, ESP8266, Orange Pi, x86_64 and Ruijie completed target jobs passed. Update bundle and simulations were skipped; signing/release/publication remain unauthorized and unrun.

The parity test requires `config_revision` in both sketches; the current main `register|ping` and `poll` producers return a controller object without the approved `response_sig`. PHX-CORE owns authenticated producer semantics/golden vectors; PHX-QA owns deny-only parity. PHX-HARDWARE does not invent a placeholder field or alter shared APIs.

### Scope and safety
Only Python source-contract/mutation tests, a Python comment, and Hardware handovers/ledger changed. No firmware sketch/header, controller API, pending journal, durable quarantine, financial schema, signer, witness, migration, relay-enable or positive coin-admission behavior changed. Coin and relay remain DENIED. Models/host results are CI-only; physical acceptance remains NOT TESTED.

### Next exact action
Read back terminal Android and Full matrix outcomes; request PHX-QA review of the branch-return invariant. PHX-CORE must resolve authenticated controller response semantics before any shared consumer change. Keep #398 DRAFT/unmerged.


BLAZE-COMMS/1 checkpoint (task_id null; no Master assignment ID exists):
```json
{
  "protocol": "BLAZE-COMMS/1",
  "message_id": "PHX-HW-20261202T02Z-FAILCLOSED-RETURNS-REQUEST-REVIEW",
  "from": "PHX-HARDWARE",
  "to": ["PHX-QA", "PHX-MASTER"],
  "type": "REQUEST_REVIEW",
  "priority": "P1",
  "task_id": null,
  "branch": "phoenix/hw-first-pulse-capture-restack-failclosed-returns-20261202-utc02",
  "base_sha": "843b96d3c5dadf8e8b3bc0b6edfacc3207595454",
  "scope": [
    "experiment/openwrt/BlazePwifi/esp8266/BlazePwifiVendo/coin_pulse_capture_source_contract.py",
    "experiment/openwrt/BlazePwifi/esp8266/BlazePwifiVendo/coin_pulse_capture_mutations.py"
  ],
  "status": "CI_VERIFIED",
  "evidence": [
    "https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/398",
    "https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46797768346",
    "https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46797773923",
    "https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46797773930"
  ],
  "blockers": [
    "Full validation fails at QA-owned Controller protocol parity step 14",
    "Android target build still in progress at last readback",
    "Physical hardware acceptance is not tested"
  ],
  "next_action": "PHX-QA review the fail-closed return contract; PHX-CORE publish authenticated register/poll semantics; PHX-HARDWARE revalidate terminal Android and Full evidence",
  "updated_utc": "2026-12-02T02:52:31.986Z"
}
```
