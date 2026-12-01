# PHX-HARDWARE — POSIX process API boundary

**Updated:** 2026-12-01T21:38:00Z  
**Role:** PHX-HARDWARE  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**PR:** [#395 DRAFT](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/395), child of [#393](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/393)  
**Branch:** `phoenix/hw-first-pulse-capture-restack-runtime-pin-modules-20261201-utc17`  
**Base SHA:** `da107d04c9606e420624e1b5e9bce22b8ad7389d`  
**Source/test SHA:** `a2e9133dc238922fab7348f39bcc90fb716be8d6`

## Defect and scope

The Hardware-owned runtime GPIO host-lab AST boundary rejected subprocess, os, sys, multiprocessing, pty, asyncio, ctypes and concurrent-process APIs, but did not reject Python's built-in `posix` module or CPython's low-level `_posixsubprocess` module. The `posix` module exposes `system` and `fork`; `_posixsubprocess` exposes the lower-level fork/exec primitive. These imports could bypass the bounded process-tree runner rule.

This is a host-lab structural guard only. It does not execute mutation snippets, alter the firmware sketches, or change coin/relay behavior.

## Test-first evidence

- Test-only commit: `83587bbee4dd7eb0a501bfab3bf9806c92e61164`.
- Push Poll [#46750701051](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46750701051), exact-source job `143012681097`: expected RED at **Verify runtime GPIO lab module ownership boundaries**.
- PR Poll [#46750714401](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46750714401), exact-source job `143012726789`: same expected RED at the module-boundary step.

Three AST mutation fixtures cover:
1. `import posix as process_api; process_api.system('true')`
2. `from posix import fork as spawn; spawn()`
3. `import _posixsubprocess as native_api; native_api.fork_exec(...)`

The fixtures are inspected as AST only; no process is launched by the tests.

## Fix

Commit `a2e9133dc238922fab7348f39bcc90fb716be8d6` adds `posix` and `_posixsubprocess` to the forbidden import roots in `uses_unbounded_execution_api()`. The three failure-injection mutations remain in the same structural contract runner and must all be rejected.

## Exact-head CI status

- Poll [#46750809782](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46750809782), exact source/test SHA `a2e9133dc238922fab7348f39bcc90fb716be8d6`: module-boundary step passed at the last readback; exact-source job and ESP32 PSA 3.3.13 / 4.0.0 jobs were still running. **No terminal Poll PASS is claimed yet.**
- Full integration at this source SHA is not yet terminal. Existing controller parity failure remains a separate QA/CORE-owned blocker.

## Boundaries and acceptance

No `.ino` or `.h` firmware, controller API, CGI, journal, finance, signer, witness, migration, relay or coin-admission source changed. No hardware was flashed or reset; no customer data, live money, production migration, signing or deployment was touched.

Host-lab AST regression: **IN PROGRESS pending terminal exact-head Poll**. Physical GPIO/electrical acceptance, LittleFS power-loss recovery, 150 power cuts and 30-device/24-hour soak: **NOT TESTED**. Protected anti-rollback signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff: **NOT ACCEPTED**. Coin/relay remain DENIED; HARDWARE ACCEPTED = NO; PRODUCTION READY = NO-GO.

## Next exact action

Wait for Poll `#46750809782` to complete on the exact source SHA. If all three jobs pass, append the terminal exact-head result to the PR handover, update PR #395, and request independent PHX-QA / PHX-MASTER review. Do not weaken controller parity or add an unauthenticated placeholder.
