# PHX-HARDWARE UTC10 — capture mutation module separation

**Status:** CI VERIFIED for the scoped Hardware-owned test harness; Full integration remains BLOCKED by shared controller parity. PR #400 remains OPEN / DRAFT / UNMERGED.

- **Repository:** BlazeDevStudio/BlazingSystems-Experiments
- **PR:** https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/400
- **Branch:** phoenix/hw-deny-only-controller-restack-20261202-utc05
- **Base:** #398@cbe8e2f91178982865333366b93dbff1088003fb
- **Source/test commit:** 43333455bc8df9a312e39586d1cf1add5565521f
- **Evidence/docs head:** 148e0a9737eb6e663f91ec89268949d1a108d5bc
- **Final handover sync:** this commit; exact SHA is in branch history.

## Change

The previous 346-line coin_pulse_capture_mutations.py function combined three failure domains. It is now split into:
1. coin_pulse_capture_lifecycle_mutations.py — pin validation, one-shot begin, ISR registration and setup ordering
2. coin_pulse_capture_drain_mutations.py — null status pointers, capacity, queue preservation, overflow latch, lock/reset order and timestamp grouping
3. coin_pulse_capture_admission_mutations.py — blocked-poll, admission denial and fail-closed callsite mutations
4. coin_pulse_capture_mutations.py — thin coordinator preserving verify_mutations(source, header, board) and the dynamic rejection callback/count

The module contract enforces function ownership and one-way imports. Poll path filters include all new modules. No runtime firmware or public runner signature changed.

## Exact source/test-head evidence — commit 43333455

- **Poll:** https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46859150740 — 3/3 PASS; exact-source job 143383494339; ESP32 PSA 3.3.13 job 143383494765; PSA 4.0.0 job 143383495134.
- **Failure injection:** 80/80 rejected (40 ESP8266, 40 ESP32), counted from successful rejection callbacks.
- **Module boundary:** COIN_PULSE_CAPTURE_MODULE_BOUNDARY_PASS lifecycle=1 drain=1 admission=1 fail_closed=1.
- **Host queue:** ESP8266 16 scenarios; ESP32 14 scenarios.
- **Models:** 5 blocked-poll cases and 1 drain-race case.
- **Native:** https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46859150613 — job 143383493977 PASS, SIMULATED / LAB ONLY.
- **Full:** https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46859150729 — terminal FAILURE at validation job 143383817159, step 14 Controller protocol parity. CI-0701 job 143383662193 PASS. All 14/14 target/platform jobs PASS.

## Exact docs-head evidence — 148e0a

- **Poll:** https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46860137266 — 3/3 PASS; exact-source 143386937509; PSA 3.3.13 143386937786; PSA 4.0.0 143386937025.
- **Native:** https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46860137242 — job 143386937433 PASS, SIMULATED / LAB ONLY.
- **Full:** https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46860137205 — terminal FAILURE at validation job 143387076905, step 14 Controller protocol parity. CI-0701 job 143386937905 PASS. All 14/14 target/platform jobs PASS:
  - ESP32 143387077204; Android 143387077252; ESP8266 143387076957
  - Orange Pi Zero3 143387077215; Ruijie 143387077220; x86_64 143387077126
  - Orange Pi PC 143387077292; One 143387077408; PC Plus 143387077423; PC2 143387077504
  - Zero 143387077417; Zero2 143387077300; Zero2W 143387077288; One Plus 143387077450

## Full blocker diagnosis

Candidate ESP8266 and ESP32 sketches at this PR head each have zero config_revision occurrences; current main sketches each have one. The unchanged tests/controllers.sh exits 1 at the controller parity step. Main Vendo register/poll still has no approved controller response_sig producer. This task did not modify those shared interfaces. CORE owns the authenticated response contract/golden vectors; QA owns independent parity assertions; Master coordinates.

## Safety and limitations

No runtime .ino/.h, controller/API schema, coin admission, relay, finance, journal, migration, signer, witness or release behavior changed. Coin and relay remain DENIED. Native evidence is simulated only. Physical GPIO/electrical recovery, LittleFS power-loss, 150 controlled power cuts and 30-device/24-hour soak are NOT TESTED. HARDWARE ACCEPTED: NO. PRODUCTION READY: NO-GO.

## Next exact action

PHX-MASTER coordinates PHX-CORE and PHX-QA on the authenticated register/poll response contract and parity assertions. PHX-HARDWARE then implements only the approved consumer and reruns exact-head Poll and Full CI. Keep PR #400 DRAFT and unmerged.


## UTC10 follow-up — Poll path-filter coverage regression

**Activation time:** 2026-12-02T10:xxZ. This is an in-place UTC10 update; no second PHX-HARDWARE hourly checkpoint is being created.

### Proven defect

The capture module contract includes and imports `coin_pulse_capture_fail_closed_mutations.py`, but `.github/workflows/phx-hw-poll-preflight-inhibit.yml` did not include that exact file in its `pull_request.paths` filter. A change limited to the fail-closed mutation module could therefore bypass the focused Poll workflow.

### Test-first reproduction

- Test-first commit: `fb77211bba1310df5e169ebb3dddc9feffa2fa4a`.
- Expected RED: [Poll #46864464368](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46864464368), exact-source job `143402023518`.
- Exact diagnostic: `Poll workflow path filter omits required coin-capture inputs: experiment/openwrt/BlazePwifi/esp8266/BlazePwifiVendo/coin_pulse_capture_fail_closed_mutations.py`.

### Fix and verified focused result

- Fix commit: `0c0f76541d2f37a9d2b8af5cc997928f2131fa90`.
- Added the omitted fail-closed mutation module to the Poll PR path filter.
- Extended `coin_pulse_capture_module_contract.py` to require all 16 capture-lab source/test/workflow inputs in the Poll path filter and failure-inject removal of each required path.
- [Poll #46864677789](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46864677789): exact-source job `143402776859` PASS; ESP32 PSA 3.3.13 job `143402777380` PASS; ESP32 PSA 4.0.0 job `143402777449` PASS — **3/3 PASS**.
- Exact-source output: `POLL_PATH_FILTER_COVERAGE_PASS required=16 failure_injections=16`; module boundary PASS; capture mutations 80/80 rejected; ESP8266 host 16 scenarios; ESP32 host 14 scenarios; blocked-poll models 5; drain-race model 1.
- [Native synthetic #46864677760](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46864677760), job `143402776918`: PASS, **SIMULATED / LAB ONLY**.

### Full-workflow freshness note

[Full/build run #46864677828](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46864677828), validation job `143403083915`, failed at step 3, **Mandatory handover freshness gate**, because this exact handover update had not yet been committed when that run started. Controller parity was skipped in that run; it is not evidence of a new parity result. Target jobs were still running at the time this note was written. A docs-head Full run is required after this update.

### Scope and safety

No runtime `.ino`/`.h`, controller/API contract, coin admission, relay, finance, journal, migration, signer, witness or release behavior changed. The fix only closes a CI trigger gap. Coin and relay remain DENIED. No hardware acceptance is inferred from host tests or CI.
