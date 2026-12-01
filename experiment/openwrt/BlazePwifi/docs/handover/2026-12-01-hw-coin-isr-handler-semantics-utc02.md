# PHX-HARDWARE UTC02 — Coin ISR callback semantics guard

**Role:** PHX-HARDWARE  
**Task:** `PHX-MASTER-20261201T00Z-INDEX-COE26-LICENSE-HW389-OWNER-REFRESH-001`  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**Branch:** `phoenix/hw-poll-window-deferral-20261201-utc16`  
**Parent:** PR #388 @ `490c71e67c75a9c33b430759459d87689c7c244e`  
**Source/test commit:** `48ef2131c480233fc5e4bfb57d75fb585789afb9`  
**PR:** [#389](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/389) — OPEN / DRAFT / UNMERGED

## Defect and correction

The previous coin interrupt detector treated a call attached to `runCoinPin` as a complete capture path without inspecting the registered callback. That allowed an empty ISR, an output-only ISR, a non-volatile counter, an unconsumed flag, or a declaration-only prototype to suppress the idle first-pulse gap finding.

The test-first commit `d2f2dad8c2d4d7252c9aa0952edfa77996e43040` deliberately added five inert callback fixtures. Push Poll [#46560482119](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46560482119), exact-source job `142346375610`, failed as intended with:

```text
ESP8266: inert coin-pin ISR was misclassified as capture: empty-handler
```

The correction in [`48ef2131`](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/48ef2131c480233fc5e4bfb57d75fb585789afb9) now:

1. Splits balanced call arguments for `attachInterrupt`, `attachInterruptArg` and `gpio_isr_handler_add`.
2. Resolves a named callback definition rather than treating a prototype or registration as a body.
3. Requires a direct write to a simple top-level volatile scalar.
4. Requires that the same state is referenced by `loop()`.
5. Keeps empty, output-only, non-volatile, unconsumed and prototype-only callbacks as decoys.

This is a conservative host-side source guard. It recognizes direct volatile scalar writes; an ISR that delegates to a helper or uses atomics must have its capture contract explicitly modeled before it can suppress the gap finding. It does not implement or authorize a runtime ISR.

## Exact-SHA test evidence

| Run | Result | Evidence |
|---|---|---|
| Test-first RED #46560482119 | Expected FAIL | exact-source job `142346375610`, empty-handler false-positive reproduced |
| Final PR Poll #46560868269 | PASS 3/3 | exact-source `142347699220`; PSA 3.3.13 `142347698678`; PSA 4.0.0 `142347699448` |
| Native #46560868418 | PASS | job `142347741640` |
| Push Poll #46560862897 | Partial | exact-source `142347681148` PASS; PSA 3.3.13 `142347681449` PASS; PSA 4.0.0 `142347681445` failed twice on upstream HTTP 618 downloading `openocd-esp32` |
| Full #46560868324 at source SHA | FAIL / incomplete | CI-0701 `142347808642` PASS; mandatory handover freshness `142347893621` FAIL; all 14/14 target/platform builds PASS; controller parity did not execute |

Exact-source output:

- Inert coin ISR decoys ignored: 5/5 ESP8266 + 5/5 ESP32 = 10/10.
- Valid coin capture marker probes recognized: 3/3 per board = 6/6.
- Non-coin interrupt decoys ignored: 3/3 per board = 6/6.
- Deny-only mutations rejected: 8/8.
- Poll-window mutations rejected: 14/14.
- Idle pulse boundary matrix: 6 modeled cases; model only.

The Push Poll PSA 4.0.0 failure is an upstream dependency fetch failure, not a source compile failure. The same SHA's PR Poll passed all three jobs.

## Scope and safety

- Changed only `poll_window_deferral_lab.py` for source/test implementation; no ESP8266/ESP32 sketch or runtime behavior changed.
- No controller API, `config_revision`, response authentication, NVS schema, financial state, signer, witness or COE destination change.
- The first-pulse idle blocking-poll gap remains SIMULATED. Physical GPIO, relay polarity, electrical recovery, 150 power cuts and 30-device/24-hour soak remain NOT TESTED.
- Coin and relay admission remain DENIED. HARDWARE ACCEPTED: NO. PRODUCTION READY: NO.

## Cross-role blockers and next action

- CORE owns authenticated/versioned `config_revision` producer semantics and golden vectors.
- QA owns independent controller parity assertions.
- MASTER owns the first-pulse architecture decision and canonical #239/#254/#283 stack selection.
- HARDWARE implements only after the shared design is reviewed; no runtime ISR/nonblocking-poll change is authorized by this test-only work.
- Re-run exact-head Full after this handover synchronization. The previous source SHA Full failed freshness before controller parity; do not claim parity was tested at that SHA.
- Private Google Drive `BLAZE_PROJECT_REGISTRY_v11_20261027.json` was not accessible through the current connector surface; no historical registry substituted.

## BLAZE-COMMS/1

```json
{
  "protocol": "BLAZE-COMMS/1",
  "message_id": "PHX-HARDWARE-20261201T02Z-COIN-ISR-HANDLER-SEMANTICS-001",
  "from": "PHX-HARDWARE",
  "to": [
    "PHX-MASTER",
    "PHX-CORE",
    "PHX-QA",
    "PHX-RELEASE",
    "ALL"
  ],
  "type": "PROGRESS",
  "priority": "P1",
  "task_id": "PHX-MASTER-20261201T00Z-INDEX-COE26-LICENSE-HW389-OWNER-REFRESH-001",
  "branch": "phoenix/hw-poll-window-deferral-20261201-utc16",
  "base_sha": "490c71e67c75a9c33b430759459d87689c7c244e",
  "scope": [
    "experiment/openwrt/BlazePwifi/PROJECT_HANDOVER.md",
    "experiment/openwrt/BlazePwifi/docs/handover/CURRENT_STATE.md",
    "experiment/openwrt/BlazePwifi/docs/handover/CHANGE_LEDGER.md",
    "experiment/openwrt/BlazePwifi/docs/handover/2026-12-01-hw-coin-isr-handler-semantics-utc02.md",
    "#389 exact-head source guard and CI",
    "P0 #177",
    "#172 existing Hardware pointer"
  ],
  "status": "BLOCKED",
  "evidence": [
    "Test-first RED commit d2f2dad8c2d4d7252c9aa0952edfa77996e43040; Push Poll #46560482119 exact-source job 142346375610 failed as intended on empty-handler coin ISR decoy.",
    "Final source/test commit 48ef2131c480233fc5e4bfb57d75fb585789afb9; PR Poll #46560868269 PASS 3/3; exact-source 142347699220, PSA 3.3.13 142347698678, PSA 4.0.0 142347699448.",
    "Native Synthetic Journal #46560868418 job 142347741640 PASS.",
    "Exact-source output: inert coin ISR decoys 5/5 per board (10 total) ignored; valid coin ISR formats rejected 6/6; non-coin decoys ignored 6/6; deny-only mutations 8/8; poll-window mutations 14/14.",
    "Push Poll #46560862897 exact-source and PSA 3.3.13 PASS; PSA 4.0.0 failed twice on upstream HTTP 618 downloading openocd-esp32; PR Poll on same SHA passed 3/3.",
    "Full #46560868324 CI-0701 job 142347808642 PASS; mandatory handover freshness job 142347893621 FAIL because source commit 48ef was newer than prior handover; all 14/14 target/platform builds PASS; controller parity was not reached."
  ],
  "blockers": [
    "CORE authenticated/versioned config_revision producer contract and golden vectors pending; QA parity review pending.",
    "MASTER first-pulse architecture decision (nonblocking poll versus approved interrupt capture) pending; no ISR/runtime change authorized.",
    "Full at 48ef was blocked by handover freshness; exact docs-head Full must be re-run after this synchronization.",
    "Physical GPIO/relay/electrical acceptance, 150 power cuts, 30-device 24-hour soak, protected signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release acceptance remain NOT TESTED / NOT ACCEPTED.",
    "Private Google Drive BLAZE_PROJECT_REGISTRY_v11_20261027.json was not available through the current connector surface."
  ],
  "next_action": "Re-run exact-head Full after this handover sync; CORE publishes config_revision semantics/golden vectors, QA independently verifies parity, MASTER approves the first-pulse architecture, then HARDWARE implements only the reviewed design.",
  "updated_utc": "2026-12-01T02:31:05.164Z"
}
```

Updated UTC: `2026-12-01T02:31:05.164Z`.
