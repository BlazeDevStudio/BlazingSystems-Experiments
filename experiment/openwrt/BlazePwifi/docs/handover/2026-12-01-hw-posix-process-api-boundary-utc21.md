# PHX-HARDWARE — POSIX process API boundary

**Updated:** 2026-12-01T21:47:00Z  
**Role:** PHX-HARDWARE  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**PR:** [#395 DRAFT](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/395), child of [#393](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/393)  
**Branch:** `phoenix/hw-first-pulse-capture-restack-runtime-pin-modules-20261201-utc17`  
**Base SHA:** `da107d04c9606e420624e1b5e9bce22b8ad7389d`  
**Source/test SHA:** `a2e9133dc238922fab7348f39bcc90fb716be8d6`  
**Docs predecessor:** `76f33e01e7fb30828ba0d0fdfc8829efc386ab4b`

## Defect and fix

The runtime GPIO host-lab AST boundary rejected common subprocess and dynamic-execution APIs but allowed Python's built-in `posix` module and CPython's low-level `_posixsubprocess` module. `posix.system` and `posix.fork` can create processes outside the shared bounded process runner; `_posixsubprocess` exposes the lower-level fork/exec primitive.

The guard now rejects both import roots. Three AST-only failure-injection fixtures cover `posix.system`, `posix.fork` and `_posixsubprocess.fork_exec`. The snippets are parsed, never executed.

## Test-first and exact-source evidence

- Test-only commit: `83587bbee4dd7eb0a501bfab3bf9806c92e61164`; expected RED [Poll #46750701051](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46750701051), exact-source job `143012681097`, failed at the new module-boundary mutation as intended.
- Fix commit: `a2e9133dc238922fab7348f39bcc90fb716be8d6`.
- Source-head Poll [#46750809782](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46750809782) COMPLETED SUCCESS 3/3: exact-source `143013073865`, PSA 3.3.13 `143013075560`, PSA 4.0.0 `143013074676`.
- Docs-predecessor Polls [#46750996178](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46750996178) and [#46751009612](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46751009612) both COMPLETED SUCCESS 3/3.
- Current docs-head Polls [#46751708827](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46751708827) and [#46751718620](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46751718620) both COMPLETED SUCCESS 3/3, including ESP32 PSA 3.3.13 and 4.0.0.

## Full integration and target status

- Full [#46751718769](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46751718769) attempt 1 is terminal FAILURE: CI-0701 `143016356644` PASS; mandatory handover freshness PASS; validation `143016502621` fails **Controller protocol parity**.
- 13/14 target builds passed. ESP32 job `143016502741` failed only during package installation due server HTTP 500 downloading `esp32:riscv32-esp-elf-gdb@17.1_20260402`. A targeted retry was accepted after run completion; attempt-2 job `143018856650` is IN PROGRESS at ESP32 core installation. No 14/14 claim yet.
- Controller parity audit: `tests/controllers.sh:21` positively requires `config_revision` in both candidate sketches. The candidate sketches intentionally omit it, explicitly state register/poll are not authenticated configuration envelopes, and keep `coinEnabled=false`. Main CGI register/poll returns nested `config_revision` via `bp_controller_json` but no controller `response_sig`; member `response_sig` belongs to member snapshot/auth/mutation only. QA owns deny-only test correction; CORE owns the authenticated controller response contract/golden vectors.

## Scope and readiness

No `.ino` or `.h` firmware, shared controller API, CGI, journal, finance, signer, witness, migration, relay or coin-admission source changed. No device flashing/reset, live money, customer data, production migration, signing or deployment occurred.

Host-lab AST regression: **CI VERIFIED**. Docs-head Polls: **CI VERIFIED**. Full integration: **BLOCKED at controller protocol parity**. Target matrix: **13/14 PASS; ESP32 package-install retry IN PROGRESS**. Physical GPIO/electrical acceptance, LittleFS power-loss recovery, 150 power cuts and 30-device/24-hour soak: **NOT TESTED**. Protected anti-rollback signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff: **NOT ACCEPTED**. Coin/relay remain DENIED; HARDWARE ACCEPTED = NO; PRODUCTION READY = NO-GO.

## Next exact action

Complete ESP32 retry job `143018856650`; record final target matrix. Request PHX-QA correction of the deny-only assertion and PHX-CORE publication of the authenticated controller response contract. Re-run Full after canonical docs update, keep PR #395 DRAFT, and do not merge/deploy.
