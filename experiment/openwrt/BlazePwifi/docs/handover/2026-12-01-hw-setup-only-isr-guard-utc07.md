# PHX-HARDWARE UTC07 — reject unreachable coin ISR registrations

- **Task:** `PHX-HW-ISR-SETUP-REACHABILITY-20261201T07Z-001`
- **Repository / branch / PR:** `BlazeDevStudio/BlazingSystems-Experiments` / `phoenix/hw-poll-window-deferral-20261201-utc16` / [#389](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/389), OPEN / DRAFT / UNMERGED.
- **Base:** #388@`490c71e67c75a9c33b430759459d87689c7c244e`.
- **Source/test fix:** [`2d44a2484225477bc7653b4fb417a3541dc659ae`](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/2d44a2484225477bc7653b4fb417a3541dc659ae).
- **Test-fixture commit:** [`d4d2e61d6da368173ff0e3e42a8f09220ec6c881`](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/d4d2e61d6da368173ff0e3e42a8f09220ec6c881).

## Concrete defect and correction

The host ISR-capture guard searched the entire translation unit for `attachInterrupt*` / `gpio_isr_handler_add`. A valid-looking registration inside an unreachable helper could therefore be mistaken for an active setup path and suppress the first-pulse gap finding.

- **RED:** [Poll #46598694493](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46598694493), exact-source job `142474159575`, failed at the new dead-helper negative fixture with `unreachable helper registration was misclassified as active capture`. This is the intended regression reproduction.
- The fixtures now put positive and inert registrations inside the actual `setup()` body, and add a valid volatile counter/ISR registered only by an uncalled `phxProbe()`.
- **Fix:** the scanner now searches only registration calls in `void setup()`; it still resolves the named callback body in the translation unit and requires loop-consumed volatile scalar state. A dead helper no longer satisfies the runtime-path guard.
- No ESP8266/ESP32 production `.ino`, GPIO, controller API, NVS schema, journal, finance, signer, witness or COE source changed.

## Exact-source verification

- **GREEN Poll #46598780817:** exact-source job `142474455461` PASS.
- ESP32 PSA 3.3.13 job `142475501774` PASS.
- ESP32 PSA 4.0.0 initial job `142474455697` failed on upstream HTTP 618 while fetching `openocd-esp32`; targeted retry `142475454904` PASS. Poll is **3/3 PASS after one targeted infrastructure retry**.
- Native Synthetic Journal [#46598780865](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46598780865), job `142474565919`: PASS.
- Failure-injection output on both sketches: inert ISR decoys 11/board (22 total) ignored; valid interrupt-marker mutations 6/6 rejected; non-coin interrupt decoys 6/6 ignored; deny-only mutations 8/8 rejected; poll-window mutations 14/14 rejected. The first-pulse schedule remains `MODEL_ONLY=1`.
- Pre-handover Full [#46598780900](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46598780900) failed the mandatory handover-freshness gate because this source/test change had not yet been entered in the canonical handovers. Its target matrix was not a terminal Full acceptance result; a fresh docs-head Full is required after this checkpoint.

## Ownership and blockers

- CORE owns authenticated/versioned `config_revision` producer semantics and golden vectors; QA owns independent parity assertions. Candidate ESP8266/ESP32 still lack the required field; do not insert a placeholder or weaken QA.
- MASTER owns first-pulse architecture and canonical #239/#254 stack selection. #239 remains Phase-A deny; #254 remains a separate lab-only legacy-base stack; #283 remains parallel and unmerged.
- P0 #177 remains OPEN. Cleanup #266 remains OPEN / 0-of-7. Financial #31/#32, physical safety #34 and witness #43 remain OPEN.
- COE #26 remains FROZEN / NO STAGING. No COE destination write.
- Private Drive `BLAZE_PROJECT_REGISTRY_v11_20261027.json` remains NOT RECOVERED; no Google Drive file-read connector is exposed. No older registry was substituted.

## Safety classification

- Host/source guard: **CI VERIFIED**.
- Idle first-pulse model: **SIMULATED** only.
- Physical GPIO/pulse/electrical/relay acceptance: **NOT TESTED**.
- 150 real power cuts and 30-device/24-hour soak: **NOT TESTED**.
- Protected signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff: **NOT ACCEPTED**.
- Coin and relay admission remain **DENIED**. HARDWARE ACCEPTED: **NO**. PRODUCTION READY: **NO**.

## Next exact action

CORE publishes the authenticated `config_revision` contract/golden vectors; QA independently reconciles parity; MASTER records the first-pulse architecture and canonical stack decision. HARDWARE then implements only the reviewed first-pulse capture/nonblocking-poll design and reruns exact-head Poll, Native and Full with failure injection.

```json
{
  "protocol": "BLAZE-COMMS/1",
  "message_id": "PHX-HARDWARE-20261201T07Z-ISR-SETUP-REACHABILITY-001",
  "from": "PHX-HARDWARE",
  "to": ["PHX-MASTER", "PHX-CORE", "PHX-QA", "PHX-RELEASE"],
  "type": "PROGRESS",
  "priority": "P1",
  "task_id": "PHX-HW-ISR-SETUP-REACHABILITY-20261201T07Z-001",
  "branch": "phoenix/hw-poll-window-deferral-20261201-utc16",
  "base_sha": "490c71e67c75a9c33b430759459d87689c7c244e",
  "scope": ["poll_window_deferral_lab.py", "ISR setup reachability guard", "failure-injection fixtures", "Hardware handovers"],
  "status": "VERIFIED",
  "evidence": [
    "RED Poll #46598694493 exact-source job 142474159575 failed on the unreachable-helper false positive",
    "GREEN Poll #46598780817 exact-source job 142474455461 PASS",
    "PSA 3.3.13 job 142475501774 PASS",
    "PSA 4.0.0 targeted retry job 142475454904 PASS after HTTP 618",
    "Native #46598780865 job 142474565919 PASS",
    "Fix commit 2d44a2484225477bc7653b4fb417a3541dc659ae"
  ],
  "blockers": [
    "CORE authenticated config_revision contract/golden vectors pending",
    "QA independent controller parity pending",
    "MASTER first-pulse architecture and canonical #239/#254 stack decision pending",
    "Physical GPIO/electrical acceptance, 150 power cuts, 30-device/24-hour soak, signer/witness, migration, durable accounting/replay and independent QA/release signoff not accepted",
    "Private Drive registry v11 not recovered"
  ],
  "next_action": "After CORE/QA/Master publish the reviewed contracts and architecture decision, implement only the approved first-pulse capture/nonblocking-poll design and rerun exact-head Poll/Native/Full.",
  "updated_utc": "2026-12-01T07:29:28Z"
}
```
