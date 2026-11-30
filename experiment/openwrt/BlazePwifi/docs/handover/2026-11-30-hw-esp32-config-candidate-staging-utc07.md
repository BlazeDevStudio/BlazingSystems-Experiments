# PHX-HARDWARE UTC07 — ESP32 setup candidate configuration staging

**Role:** PHX-HARDWARE  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**PR:** [#386](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/386) — OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-active-v06-output-guard-offsets-20261130-utc05-timing-bounds-canonical`  
**Parent:** #384@`b0a4be5b68e4ed2c612e4435a550c70b2b088536`  
**Pre-documentation head:** `b028296dea10373c39e6c98286baec611508cfb3`  
**Firmware source commit:** `964e704ea1a8c15bd2c445364b426d4cdf4fceab`  
**Final host-lab test commit:** `b028296dea10373c39e6c98286baec611508cfb3`  
**Task ID:** null — no Hardware task ID assigned by Master.

## Defect and correction

The ESP32 setup POST previously mutated global `cfg` before calling `saveConfig()`. If one of the 13 Preferences writes failed, the handler returned HTTP 500 and did not reboot, but the running session retained the new, uncommitted credentials and settings. Subsequent poll attempts could therefore use settings that had not been fully persisted.

The firmware now:

1. Validates timing input and verifies the candidate Wi-Fi connection before any active-config change.
2. Copies the submitted values into a local `Config candidate`.
3. Calls `saveConfig(const Config &candidate)`, which writes only candidate fields and stops at the first zero/false Preferences result.
4. Assigns global `cfg=candidate` only after all 13 writes report success.
5. On failure, reasserts `denyRemoteControl()`, disconnects the candidate network, reconnects the previous `cfg.ssid/cfg.pass`, restarts the setup AP, returns HTTP 500 and does not reboot.

The response explicitly warns that persisted NVS keys may be partially updated. This is a running-session rollback, **not** an atomic multi-key NVS transaction. A power cut or later write failure can still leave mixed persisted keys; NVS transactionality and physical recovery remain NOT TESTED.

## Test-first evidence

- RED commit [`56b883c`](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/56b883ce1d19874a4069c9d7641a1d2858e87983): Poll [#46372196038](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46372196038), exact-source job `141691381845`, failed as expected because the candidate-staging contract was absent.
- Firmware fix [`964e704`](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/964e704ea1a8c15bd2c445364b426d4cdf4fceab): intermediate Poll [#46372375820](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46372375820), exact-source job `141691946152`, exposed a test assertion mismatch between “partially persisted” and the firmware's “partially updated” wording. This was a harness-text mismatch, not a firmware compilation failure.
- Test correction [`b028296`](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/b028296dea10373c39e6c98286baec611508cfb3).

## Exact-SHA focused evidence

Final Poll [#46372585749](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46372585749):

| Job | Exact job ID | Result |
|---|---:|---|
| Exact source | `141692631117` | PASS |
| ESP32 PSA 3.3.13 | `141692631299` | PASS |
| ESP32 PSA 4.0.0 | `141692630742` | PASS |

Native synthetic journal [#46372585760](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46372585760), job `141692631192`: PASS.

Exact-source output includes `ESP32_CONFIG_SAVE_FAILURE_INJECTION_PASS 13 NVS write failure points`. The C++ harness asserts the active `cfg` remains unchanged for each of the 13 injected write failures and after the persistence helper returns success. Source checks enforce that candidate activation occurs only after the guarded save returns successfully.

## Full integration and blockers

Pre-documentation Full [#46372586250](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46372586250) validate job `141692833765` failed the handover-freshness gate because the firmware and host-lab commits were newer than `PROJECT_HANDOVER.md`. This report and the synchronized handovers are committed to address that freshness gate. A new docs-head Full is required; controller parity must be evaluated from its own result.

Other live blockers:

- P0 #177 poll-before-first-sample remains unresolved; coin and relay admission remain DENIED.
- CORE authenticated `config_revision` producer semantics and QA's independent parity assertion remain unresolved.
- NVS writes are sequential and may partially persist; atomicity/power-loss recovery NOT TESTED.
- Physical coin pulse, GPIO/relay electrical behavior, Preferences/NVS recovery, 150 power cuts and 30-device/24-hour soak NOT TESTED.
- Protected anti-rollback signer/witness, v1→v2 migration, durable accounting/replay and independent QA/release signoff NOT ACCEPTED.
- Private Google Drive registry v11/newer corrections remain unavailable through the exposed connector/Library surface.

No ESP8266 sketch, shared controller API, QA-owned source, financial journal, signer/witness, migration, COE destination, production device or live payment path was changed. No flash, reset, merge, release, tag or deployment occurred.

## Next exact action

Inspect the new docs-head Full at the resulting PR head. If controller parity still fails, preserve the exact job evidence and request CORE/QA resolution; do not add a placeholder `config_revision` or weaken the assertion. Keep coin and relay admission denied.
