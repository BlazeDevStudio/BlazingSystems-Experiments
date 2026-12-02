<!-- PHX-HW-20261202T05Z-DENY-ONLY-CONTROLLER-RESTACK:START -->
# PHX-HARDWARE — deny-only controller restack (IN PROGRESS)

- **Task ID:** null (Master issued no new task ID; this is the explicitly requested Hardware restack/reconciliation).
- **Repository:** BlazeDevStudio/BlazingSystems-Experiments
- **Role:** PHX-HARDWARE
- **Branch:** phoenix/hw-deny-only-controller-restack-20261202-utc05
- **Base:** current PR #398 head cbe8e2f91178982865333366b93dbff1088003fb
- **Prior child:** PR #399 head 9ca2821975a9d4ac417069120bd307a918249115, based on stale #398 head 3ec0f6db04cf4fc00a6ccfd0afec4dc3f6981c8a; Master measured the branches 10/9 diverged.
- **Scope:** ESP8266/ESP32 Vendo transport/pending-disposition deny gate; Hardware-owned source contract, host lab, SHA-256 transport lab and Poll workflow; Hardware-owned handover only.

## Planned reconciliation

Restack the existing deny-only change on the current #398 head without rewriting or force-pushing #399. Preserve the compile-time kControllerReceiptDispositionEnabled=false hold, register/poll-only transport allowlist before Wi-Fi/HTTP setup, and clearPending() false return before sequence commit/abandon. The current implementation retains a dormant post("coin") callsite and the two disposition callsites behind the disabled gate; this continuation will describe that accurately as a deny-only gate, not claim literal source removal. The Hardware-owned contract must prove both gates and reject their unsafe removal. Do not modify CORE/QA-owned sequence or parity tests.

## Safety and test plan

- No positive coin/relay admission; no API/schema, finance, journal, migration, signer, witness or release change.
- Test-first/contract coverage: controller action allowlist, disabled disposition authority, pending evidence retention, deny outputs and poll/register discovery only.
- Run exact-head Hardware Poll (source contract + ESP32 PSA 3.3.13/4.0.0), Native synthetic and Full integration after the pre-source handover is present.
- Any Full Controller parity failure remains a separate CORE/QA-owned blocker; do not invent config_revision/response_sig or weaken assertions.
- Physical GPIO/electrical pulse, LittleFS power-loss, 150 power cuts and 30-device/24-hour soak remain NOT TESTED.

## Current status

IN_PROGRESS — pre-source handover committed before firmware/test edits. No source changes or test results are claimed by this entry. The prior #399 Poll/Native/Full evidence is historical to its stale head and will not be transferred to the restacked head.

## BLAZE-COMMS/1

```json
{
  "protocol": "BLAZE-COMMS/1",
  "message_id": "PHX-HW-20261202T05Z-DENY-ONLY-CONTROLLER-RESTACK-001",
  "from": "PHX-HARDWARE",
  "to": ["PHX-MASTER", "PHX-CORE", "PHX-QA"],
  "type": "PROGRESS",
  "priority": "P1",
  "task_id": null,
  "branch": "phoenix/hw-deny-only-controller-restack-20261202-utc05",
  "base_sha": "cbe8e2f91178982865333366b93dbff1088003fb",
  "scope": ["ESP8266/ESP32 deny-only controller transport and pending-disposition gate", "Hardware-owned source/host contracts and Poll workflow", "Hardware handovers"],
  "status": "IN_PROGRESS",
  "evidence": ["Master UTC04 assignment: #399 must be restacked on current #398 and its title/body reconciled to the actual deny-only gate"],
  "blockers": ["CORE authenticated event-bound receipt/disposition contract and golden vectors not approved", "QA independent controller parity remains failing on config_revision/response_sig semantics", "private Drive registry v11 not recovered"],
  "next_action": "Port the Hardware-owned deny-only source and contract onto current #398 head, then run exact-head Poll, Native and Full CI.",
  "updated_utc": "2026-12-02T05:34:00Z"
}
```
<!-- PHX-HW-20261202T05Z-DENY-ONLY-CONTROLLER-RESTACK:END -->
## Test-first RED — deny-only contract added before firmware

- Test-only commit: 05c7ae4002534b01513fffd9d80910ea49cfdd0b.
- Exact-head PR Poll: [#46818910934](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46818910934), exact-source job 143247400258.
- Exact-source step 6, source-extracted poll/startup-deny/GPIO writer regression, failed at `assert_pending_authority_hold()` because the current parent sketch has no `kControllerReceiptDispositionEnabled=false` authority hold. This is the expected RED before the firmware source change; it does not indicate a post-fix failure.
- Earlier exact-source steps 1–5 passed, including exact checkout and append-only ledger prefix verification (`CHANGE_LEDGER_APPEND_ONLY_PASS`, base bytes 1,304,778; candidate bytes 1,305,297; appended 519).
- ESP32 PSA 3.3.13 and 4.0.0 jobs were still installing cores at the time of this checkpoint; no terminal result is claimed.
- Exact current #398 source baselines were read back: ESP8266 blob `979f5620dc360c3f705a8892b125ff4c8a00c01f`; ESP32 blob `35f98c19d7661e2e8684b8036a5d36acf6e250c6`. They match the Master UTC04 candidate pins.
- Next: port the deny-only source gate to both sketches, preserving the disabled authority, register/poll-only HTTP allowlist, and pending evidence hold; then rerun Poll/Native/Full.

## Firmware deny-only source port committed — exact-head validation pending

- Firmware source commit: `beaf4f28f96ac0995a380468b72f5b36651c2966`.
- ESP8266 sketch blob: `f53e10982269c926c71898738531ecd6083bf208`.
- ESP32 sketch blob: `667d8b54421e3fc1133ce15445c4967bf872c948`.
- Both sketches now set `kControllerReceiptDispositionEnabled=false`; `post()` returns before Wi-Fi/HTTP unless action is `register` or `poll`; `clearPending()` returns false before sequence commit/abandon while disposition authority is disabled; pending coin dispatch remains behind the disabled authority gate.
- This is deny-only gating, not literal removal of the dormant `post("coin")` and pending disposition callsites. The PR title/body must remain precise.
- No CORE/QA-owned tests, API/schema, finance, journal, migration, signer, witness, positive coin/relay admission or physical operation changed.
- Test-first RED remains exact to prior test-only head `05c7ae4002534b01513fffd9d80910ea49cfdd0b`: Poll #46818910934 exact-source job 143247400258 failed at the expected missing-authority assertion. Do not transfer the old-head result to the source-fix head.
- Exact-head Poll/Native/Full and target-build results for `beaf4f28` are pending; no GREEN result is claimed yet.
