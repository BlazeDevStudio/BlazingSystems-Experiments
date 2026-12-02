# PHX-HARDWARE UTC10 — capture mutation module separation

**Status:** SOURCE REFACTOR COMMITTED — exact-head CI pending.

- Role: PHX-HARDWARE
- Task ID: null (self-selected, bounded Hardware-owned cleanup-first task)
- Repository: `BlazeDevStudio/BlazingSystems-Experiments`
- PR: https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/400 (OPEN / DRAFT / UNMERGED)
- Branch: `phoenix/hw-deny-only-controller-restack-20261202-utc05`
- Starting HEAD: `834b469e5dbd9046d1254679724fff89806fec03`
- Base: #398@`cbe8e2f91178982865333366b93dbff1088003fb`

## Why this task

The current `coin_pulse_capture_mutations.py` combines three distinct failure domains in one 346-line function: capture setup/ISR lifecycle, queue drain/timestamp preservation, and admission/fail-closed behavior. The queue's host runtime and source contract already have focused modules. This task makes the mutation harness follow the same human-debuggable boundaries without changing its public runner API or the firmware.

## Implemented change

1. Move setup/pin/ISR mutations into `coin_pulse_capture_lifecycle_mutations.py`.
2. Move drain/capacity/overflow/timestamp mutations into `coin_pulse_capture_drain_mutations.py`.
3. Move poll/admission/fail-closed mutations into `coin_pulse_capture_admission_mutations.py`.
4. Keep `coin_pulse_capture_mutations.py` as a thin coordinator with the existing dynamic rejection counter.
5. Extend `coin_pulse_capture_module_contract.py` and the Poll workflow path filter to enforce module ownership and imports.

## Boundaries

No runtime `.ino/.h`, controller API/schema, coin admission, relay, finance, journal, migration, signer, witness, hardware flash, or release changes. Do not touch CORE/QA-owned parity tests or Master coordination files.

## Evidence plan

Exact-head Poll must pass module-boundary validation, all existing source mutations for ESP8266/ESP32, host queue tests, and ESP32 PSA 3.3.13/4.0.0 builds. Native synthetic remains SIMULATED. Full's known controller parity blocker remains separately reported. Rollback is a normal revert of the isolated module-split commit.

## Exact validation pending

Run exact-head Poll, Native, and Full workflows. Expected invariants: coordinator returns the exact rejected-mutation count; module contract rejects missing modules and cross-module imports; no runtime firmware or behavior changed.
