# PHX-HARDWARE UTC10 — capture mutation module separation

**Status:** CI VERIFIED for the scoped Hardware-owned test harness; Full integration remains BLOCKED by shared controller parity. PR #400 remains OPEN / DRAFT / UNMERGED.

- **Repository:** BlazeDevStudio/BlazingSystems-Experiments
- **PR:** https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/400
- **Branch:** phoenix/hw-deny-only-controller-restack-20261202-utc05
- **Base:** #398@cbe8e2f91178982865333366b93dbff1088003fb
- **Source/test commit:** 43333455bc8df9a312e39586d1cf1add5565521f
- **Docs sync commit:** created after this source/test commit; exact SHA is in branch history.

## Change

The previous 346-line coin_pulse_capture_mutations.py function combined three failure domains. It is now split into:
1. coin_pulse_capture_lifecycle_mutations.py — pin validation, one-shot begin, ISR registration and setup ordering
2. coin_pulse_capture_drain_mutations.py — null status pointers, capacity, queue preservation, overflow latch, lock/reset order and timestamp grouping
3. coin_pulse_capture_admission_mutations.py — blocked-poll, admission denial and fail-closed callsite mutations
4. coin_pulse_capture_mutations.py — thin coordinator preserving verify_mutations(source, header, board) and the dynamic rejection callback/count

The module contract enforces function ownership and one-way imports. Poll path filters include all new modules. No runtime firmware or public runner signature changed.

## Exact-head evidence

- **Poll:** https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46859150740 — 3/3 PASS on source/test commit 43333455. Exact-source job 143383494339; ESP32 PSA 3.3.13 job 143383494765; PSA 4.0.0 job 143383495134.
- **Failure injection:** 80/80 rejected (40 ESP8266, 40 ESP32), counted from successful rejection callbacks.
- **Module boundary:** COIN_PULSE_CAPTURE_MODULE_BOUNDARY_PASS lifecycle=1 drain=1 admission=1 fail_closed=1.
- **Host queue:** ESP8266 16 scenarios; ESP32 14 scenarios.
- **Models:** 5 blocked-poll cases and 1 drain-race case.
- **Native:** https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46859150613 — job 143383493977 PASS, SIMULATED / LAB ONLY.
- **Full:** https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46859150729 — terminal FAILURE at validation job 143383817159, step 14 Controller protocol parity. CI-0701 job 143383662193 PASS. All 14/14 target/platform jobs PASS, including ESP8266, ESP32, Android, Ruijie, x86_64 and Orange Pi targets.

## Full blocker diagnosis

The exact candidate sketches at this PR head contain zero config_revision occurrences each; current main sketches contain one each. The unchanged tests/controllers.sh exits 1 at the controller parity step. Main Vendo register/poll still lacks an approved controller response_sig producer contract. This task did not modify those shared interfaces. CORE owns the authenticated response contract and golden vectors; QA owns independent parity assertions; Master coordinates.

## Safety and limitations

No .ino/.h runtime source, controller/API schema, coin admission, relay, finance, journal, migration, signer, witness or release behavior changed. Coin and relay remain DENIED. Native evidence is simulated only. Physical GPIO/electrical recovery, LittleFS power-loss, 150 controlled power cuts and 30-device/24-hour soak are NOT TESTED. HARDWARE ACCEPTED: NO. PRODUCTION READY: NO-GO.

## Next exact action

PHX-MASTER coordinates PHX-CORE and PHX-QA on the authenticated register/poll response contract and parity assertions. PHX-HARDWARE then implements only the approved consumer and reruns exact-head Poll and Full CI. Keep PR #400 DRAFT and unmerged.
