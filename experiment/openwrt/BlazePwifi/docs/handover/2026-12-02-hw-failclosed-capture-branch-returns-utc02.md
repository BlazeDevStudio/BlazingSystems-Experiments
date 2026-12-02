<!-- PHX-HW-20261202T02Z-FAILCLOSED-CAPTURE-RETURNS:START -->
## PHX-HARDWARE UTC02 — every fail-closed capture branch returns

**Task ID:** null (no Master task ID assigned; self-selected reversible regression-contract work)  
**Status:** CI VERIFIED for exact-source and push Poll; PR Poll/Full terminal readback pending  
**PR:** [#398](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/398), DRAFT / UNMERGED, child of #397  
**Branch:** `phoenix/hw-first-pulse-capture-restack-failclosed-returns-20261202-utc02`  
**Parent #397 base:** `843b96d3c5dadf8e8b3bc0b6edfacc3207595454`  
**Source/test head:** `4f8dc171e10e56f5f5fac7f9d1bdbf3226ed3295`

### Finding and bounded change
The ESP8266/ESP32 source already returned after every fail-closed call. The prior source contract required the helper call for overflow, unresolved pending, multiple groups, capacity, target mismatch and pending-journal write failure, but did not require the return. The denied-admission branch alone had a return-specific assertion. This was a test-coverage gap, not a newly observed runtime defect.

The source contract now requires every `failClosedCoinCapture()` call in `processCapturedCoinPulses()` to be followed by `return;` before the branch closes. The mutation suite removes each return independently on both boards.

### Test-first and correction history
- Marker-first handover commit: `bc8d8bcaaa652a0cc312a3563f089c5e01668327`.
- Initial mutation matcher commit `c98c7242` had over-escaped regex anchors; its Poll [#46797124312](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46797124312), exact-source job `143173885940`, failed before the intended mutation with “no fail-closed capture branches were found”.
- Corrected mutation matcher commit: `aa3d533b8587f08b4beb0486a7f428f5ec68e281`. RED Poll [#46797164752](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46797164752), exact-source job `143174020696`, failed as intended because the old contract accepted `fail-closed-return-removed-1`.
- First source-contract regex commit `460b90d9` also had over-escaped regex anchors; exact-source job `143174293752` failed at regex compilation. Corrected source-contract commit: `4f8dc171e10e56f5f5fac7f9d1bdbf3226ed3295`.
- Exact-head push Poll [#46797273082](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46797273082): **3/3 PASS** — exact-source job `143174378660`, ESP32 PSA 3.3.13 job `143174378604`, ESP32 PSA 4.0.0 job `143174378293`.
- Exact-source output: **64/64 mutations rejected** (32 per board), blocked-poll model 5 cases, drain-race model 1 case; C++ bounded queue host compile/run for ESP8266 and ESP32 passed.
- PR Poll [#46797367802](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46797367802): exact-source job `143174693763` PASS; PSA jobs were still running at this checkpoint.
- Initial Full [#46797367846](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46797367846) failed mandatory handover freshness at validation job `143174778047`, step 3, because the three canonical records had not yet been updated after the source commits. It did **not** reach controller parity; target matrix was not terminal at that readback. This commit advances all three canonical records and changes a source-contract comment so a fresh Full is triggered.

### Scope and safety
Only Python host source-contract/mutation tests, a source comment, and Hardware handovers/ledger are changed. No firmware sketch/header, controller API, pending journal, durable quarantine, financial schema, signer, witness, migration, relay-enable or positive coin-admission behavior changed. Coin and relay remain DENIED. All models/host results are CI-only; physical acceptance remains NOT TESTED.

### Next exact action
Read back the fresh docs-head Poll and Full triggered by this commit. PHX-QA should independently review the return invariant. PHX-CORE remains owner of authenticated controller response semantics and golden vectors. Keep #398 DRAFT/unmerged.


BLAZE-COMMS/1 checkpoint (task_id null; no Master task assignment ID exists):
```json
{
  "protocol": "BLAZE-COMMS/1",
  "message_id": "PHX-HW-20261202T02Z-FAILCLOSED-RETURNS-REQUEST-REVIEW",
  "from": "PHX-HARDWARE",
  "to": "PHX-QA",
  "type": "REQUEST_REVIEW",
  "priority": "P1",
  "task_id": null,
  "branch": "phoenix/hw-first-pulse-capture-restack-failclosed-returns-20261202-utc02",
  "base_sha": "843b96d3c5dadf8e8b3bc0b6edfacc3207595454",
  "scope": [
    "experiment/openwrt/BlazePwifi/esp8266/BlazePwifiVendo/coin_pulse_capture_source_contract.py",
    "experiment/openwrt/BlazePwifi/esp8266/BlazePwifiVendo/coin_pulse_capture_mutations.py"
  ],
  "status": "PR_READY",
  "evidence": [
    "https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/398",
    "https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46797164752",
    "https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46797273082"
  ],
  "blockers": [
    "Full validation rerun after canonical handover freshness correction is pending",
    "Physical hardware acceptance is not tested"
  ],
  "next_action": "PHX-QA independently review every fail-closed branch-return assertion and mutation case without changing deny-default behavior",
  "updated_utc": "2026-12-02T02:46:25.370Z"
}
```
