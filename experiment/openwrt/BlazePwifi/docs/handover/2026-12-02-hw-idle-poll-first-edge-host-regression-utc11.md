# PHX-HARDWARE UTC11 — idle synchronous-poll first-edge host regression

**Status:** source/test committed; exact-head Poll 3/3 PASS, Native PASS / LAB ONLY, Full terminal failure at controller parity. PR #400 remains OPEN / DRAFT / UNMERGED.

- Repository: `BlazeDevStudio/BlazingSystems-Experiments`
- Role: `PHX-HARDWARE`
- Branch: `phoenix/hw-deny-only-controller-restack-20261202-utc05`
- Source/test commit: `7a19d7b45de10cff497677104397584fd3cf80e7`
- Stacked base: #398 @ `cbe8e2f91178982865333366b93dbff1088003fb`
- Scope: Hardware-owned host test and lifecycle mutation module only; no shared API or runtime firmware edit.

## Source audit

At the current #400 candidate, both ESP8266 and ESP32 sketches:
- configure the selected GPIO and call `denyRemoteControl()` before `coinPulseCapture.begin(...)`;
- attach the ISR before `connectSta()` can block;
- run `processCapturedCoinPulses()` after the synchronous `post("poll")`, following another deny call;
- do not rely on loop-side `digitalRead(runCoinPin)` sampling.

This is a source-level candidate path, not physical GPIO evidence. The older P0 narrative in issue #177 still points to PR #389's active-window guard and must be reconciled against the current #400 candidate; this checkpoint does not independently close issue #177 or authorize admission.

## Actual changes in this stack

1. `tests/host/coin_pulse_capture_host_test.cpp`
   - Adds a host schedule helper that invokes the registered ISR callback while the loop task is modeled as blocked in a synchronous poll.
   - Adds a first-edge case and a two-burst timestamp-preservation case against the actual board-specific `CoinPulseCapture.h`.
   - Host scenario totals become ESP8266 18 and ESP32 16.

2. `coin_pulse_capture_lifecycle_mutations.py`
   - Adds `ISR-edge-not-enqueued` failure injection.
   - Adds `interrupt-attach-removed` failure injection.
   - Both mutations must be rejected by the source contract for each board; expected aggregate capture mutation count increases from 80 to 84.

No `.ino` or `.h` runtime source changed. No coin credit, relay, pending disposition, finance, journal, migration, signer or witness behavior changed.

## Exact-head CI evidence

- Hardware Poll [#46869089807](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46869089807): 3/3 PASS; exact-source `143418175251`, PSA 3.3.13 `143418174686`, PSA 4.0.0 `143418175336`.
- Exact-source: 84/84 capture mutations rejected (42 per board); host ESP8266 18 / ESP32 16; path coverage 16/16; module boundary PASS; model cases 5 + 1.
- Native [#46869089842](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46869089842), job `143418175357`: PASS — SIMULATED / LAB ONLY.
- Full [#46869090236](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46869090236): terminal failure at validation `143418316097`, step 14 Controller protocol parity. CI-0701 `143418177206` PASS; target/platform matrix 14/14 PASS; downstream release/signing/simulation skipped.

## Test/evidence plan

- Exact-head Hardware Poll: source contract, 84/84 expected mutation rejections, host queue 18/16, ESP32 PSA 3.3.13 and 4.0.0.
- Native synthetic: classify SIMULATED / LAB ONLY.
- Full integration: retain the separate controller parity gate and report all target jobs independently.
- Physical GPIO pulse/electrical recovery remains NOT TESTED.

## BLAZE-COMMS/1

```json
{
  "protocol": "BLAZE-COMMS/1",
  "message_id": "PHX-HW-20261202T11Z-IDLE-POLL-FIRST-EDGE-HOST-REGRESSION-001",
  "from": "PHX-HARDWARE",
  "to": ["PHX-MASTER", "PHX-QA", "PHX-CORE"],
  "type": "REQUEST_REVIEW",
  "priority": "P0",
  "task_id": null,
  "branch": "phoenix/hw-deny-only-controller-restack-20261202-utc05",
  "base_sha": "0970b4e536bd7cd8568a26706d20240bc3e81fb6",
  "scope": [
    "experiment/openwrt/BlazePwifi/tests/host/coin_pulse_capture_host_test.cpp",
    "experiment/openwrt/BlazePwifi/esp8266/BlazePwifiVendo/coin_pulse_capture_lifecycle_mutations.py",
    "experiment/openwrt/BlazePwifi/docs/handover/2026-12-02-hw-idle-poll-first-edge-host-regression-utc11.md",
    "Hardware-owned handover append-only records"
  ],
  "status": "VERIFIED",
  "evidence": [
    "Current #400 candidate source readback at 0970b4e536bd7cd8568a26706d20240bc3e81fb6",
    "Poll 46869089807 PASS 3/3; Native 46869089842 PASS LAB ONLY; Full 46869090236 FAIL at Controller protocol parity; target matrix 14/14 PASS"
  ],
  "blockers": [
    "PHX-QA independent review of first-edge/two-burst host regression",
    "PHX-MASTER reconciliation of stale issue #177 P0 text against current #400 ISR path",
    "CORE/QA controller register/poll parity contract remains separate"
  ],
  "next_action": "Master reconciles issue #177 P0 against #400; QA reviews the host regression; CORE publishes the authenticated register/poll contract. Keep coin and relay denied.",
  "updated_utc": "2026-12-02T11:04:31Z"
}
```

**Acceptance boundary:** host/CI evidence only. HARDWARE ACCEPTED = NO. PRODUCTION READY = NO-GO. Coin admission and relay activation remain DENIED.
