# PHX-HARDWARE — POSIX process API boundary

**Updated:** 2026-12-01T21:43:00Z  
**Role:** PHX-HARDWARE  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**PR:** [#395 DRAFT](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/395), child of [#393](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/393)  
**Branch:** `phoenix/hw-first-pulse-capture-restack-runtime-pin-modules-20261201-utc17`  
**Base SHA:** `da107d04c9606e420624e1b5e9bce22b8ad7389d`  
**Source/test SHA:** `a2e9133dc238922fab7348f39bcc90fb716be8d6`  
**Canonical docs predecessor:** `731c0d4eed4dfccbaf66f6766449436863e798af`

## Defect and fix

The runtime GPIO host-lab AST boundary rejected common subprocess and dynamic-execution APIs but allowed Python's built-in `posix` module and CPython's low-level `_posixsubprocess` module. `posix.system` and `posix.fork` can create processes outside the shared bounded process runner; `_posixsubprocess` exposes the lower-level fork/exec primitive.

The guard now rejects both import roots. Three AST-only failure-injection fixtures cover `posix.system`, `posix.fork` and `_posixsubprocess.fork_exec`. The test snippets are parsed, never executed.

## Test-first evidence

- Test-only commit: `83587bbee4dd7eb0a501bfab3bf9806c92e61164`.
- Expected RED: [Poll #46750701051](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46750701051), exact-source job `143012681097`, failed at **Verify runtime GPIO lab module ownership boundaries**.
- Fix commit: `a2e9133dc238922fab7348f39bcc90fb716be8d6`.
- Source-head GREEN: [Poll #46750809782](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46750809782) COMPLETED SUCCESS 3/3: exact-source `143013073865`, ESP32 PSA 3.3.13 `143013075560`, ESP32 PSA 4.0.0 `143013074676` all PASS.

## Docs-predecessor CI and freshness correction

- Push Poll [#46750996178](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46750996178): exact-source `143013759989` PASS and PSA 3.3.13 `143013760425` PASS; PSA 4.0.0 `143013760631` still running at last readback.
- PR Poll [#46751009612](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46751009612): exact-source `143013813007` PASS and PSA 3.3.13 `143013812456` PASS; PSA 4.0.0 `143013812933` still running at last readback.
- Full [#46751009597](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46751009597): CI-0701 docs-sync job `143013984918` PASS; validation job `143014263897` failed the mandatory handover-freshness gate because the source/test SHA had not yet been recorded in canonical `PROJECT_HANDOVER.md`, `CURRENT_STATE.md` and `CHANGE_LEDGER.md`. Target builds were still running; no terminal target-matrix or controller-parity result is claimed.
- This commit records the exact source/test SHA in the canonical handovers and appends to the ledger while preserving its entire prior byte prefix. A new docs-head Full is required to re-evaluate freshness.

## Scope and readiness

No `.ino` or `.h` firmware, shared controller API, CGI, journal, finance, signer, witness, migration, relay or coin-admission source changed. No hardware was flashed or reset; no customer data, live money, production migration, signing or deployment was touched.

Source-head host-lab regression: **CI VERIFIED**. Docs-predecessor Poll: exact-source and PSA 3.3.13 PASS; PSA 4.0.0 still running at last readback. Docs-predecessor Full: **BLOCKED at handover freshness**, not controller parity. Physical GPIO/electrical acceptance, LittleFS power-loss recovery, 150 power cuts and 30-device/24-hour soak: **NOT TESTED**. Protected anti-rollback signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff: **NOT ACCEPTED**. Coin/relay remain DENIED; HARDWARE ACCEPTED = NO; PRODUCTION READY = NO-GO.

## Next exact action

Verify docs-head Poll and Full on the new canonical-docs commit. If the freshness gate passes, record the true terminal Full result (including any remaining controller-parity failure) and request independent PHX-QA / PHX-MASTER review. Do not weaken controller parity or add unauthenticated placeholders.
