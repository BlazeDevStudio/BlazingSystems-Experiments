<!-- PHX-HW-20261202T02Z-FAILCLOSED-CAPTURE-RETURNS:START -->
## PHX-HARDWARE UTC02 — every fail-closed capture branch returns

**Task ID:** null (no Master task ID assigned; self-selected reversible regression-contract work)  
**Status:** Source contract CI VERIFIED at functional head `4f8dc171`; latest docs head `9efec35c` exposed a Python comment syntax error, corrected in this commit; fresh Poll/Full pending  
**PR:** [#398](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/398), DRAFT / UNMERGED, child of #397  
**Branch:** `phoenix/hw-first-pulse-capture-restack-failclosed-returns-20261202-utc02`  
**Current parent #397 base:** `843b96d3c5dadf8e8b3bc0b6edfacc3207595454`

### Finding and bounded change
The ESP8266/ESP32 source already returned after every fail-closed call. The prior source contract required the helper call for overflow, unresolved pending, multiple groups, capacity, target mismatch and pending-journal write failure, but did not require the return. The denied-admission branch alone had a return-specific assertion. This was a regression-test coverage gap, not an observed runtime defect.

The source contract now requires every `failClosedCoinCapture()` call in `processCapturedCoinPulses()` to be followed by `return;` before its branch closes. The mutation suite removes each of the seven returns independently on both boards.

### Test-first and correction history
- Marker-first handover commit: `bc8d8bcaaa652a0cc312a3563f089c5e01668327`.
- Initial mutation matcher commit `c98c7242` had over-escaped regex anchors; Poll [#46797124312](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46797124312), exact-source job `143173885940`, failed before the intended mutation with “no fail-closed capture branches were found”.
- Corrected mutation matcher commit `aa3d533b8587f08b4beb0486a7f428f5ec68e281`; RED Poll [#46797164752](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46797164752), exact-source job `143174020696`, failed as intended because the old contract accepted `fail-closed-return-removed-1`.
- First source-contract regex commit `460b90d9` had over-escaped anchors and failed exact-source job `143174293752`; corrected functional fix is `4f8dc171e10e56f5f5fac7f9d1bdbf3226ed3295`.
- Push Poll [#46797273082](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46797273082): **3/3 PASS** — exact-source `143174378660`, ESP32 PSA 3.3.13 `143174378604`, PSA 4.0.0 `143174378293`.
- PR Poll [#46797367802](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46797367802): **3/3 PASS** — exact-source `143174693763`, PSA 4.0.0 `143174694049`, PSA 3.3.13 `143174694102`.
- Exact-source output: **64/64 mutations rejected** (32 per board), 5 blocked-poll model cases, 1 drain-race model case; actual bounded C++ queue host compile/run for ESP8266 and ESP32 passed.
- Full [#46797367846](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46797367846) failed handover freshness at validation job `143174778047`, step 3, because canonical records had not yet been advanced after source commits. Canonical `PROJECT_HANDOVER.md`, `CURRENT_STATE.md` and append-only `CHANGE_LEDGER.md` were updated at docs head `9efec35c`.
- On `9efec35c`, push Poll [#46797608665](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46797608665) and PR Poll [#46797614461](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46797614461) failed at module-boundary step 8 because the explanatory comment was accidentally written with C++ `//` syntax in a Python file. This commit corrects it to Python `#` syntax. Full [#46797614616](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46797614616) is still in progress; its terminal result is not yet claimed.

### Scope and safety
Only Python host source-contract/mutation tests, an explanatory Python comment, and Hardware handovers/ledger are changed. No firmware sketch/header, controller API, pending journal, durable quarantine, financial schema, signer, witness, migration, relay-enable or positive coin-admission behavior changed. Coin and relay remain DENIED. Models/host tests are CI-only; physical acceptance remains NOT TESTED.

### Next exact action
Read back the corrected docs-head Poll and Full. PHX-QA should independently review the branch-return assertion. PHX-CORE remains owner of authenticated controller response semantics/golden vectors. Keep #398 DRAFT/unmerged.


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
  "status": "IN_PROGRESS",
  "evidence": [
    "https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/398",
    "https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46797164752",
    "https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46797273082",
    "https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46797367802"
  ],
  "blockers": [
    "Corrected docs-head Poll/Full terminal readback pending",
    "Physical hardware acceptance is not tested"
  ],
  "next_action": "Verify corrected docs-head Poll and Full, then request independent PHX-QA review of every fail-closed return mutation",
  "updated_utc": "2026-12-02T02:47:44.601Z"
}
```
