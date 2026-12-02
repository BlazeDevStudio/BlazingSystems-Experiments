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