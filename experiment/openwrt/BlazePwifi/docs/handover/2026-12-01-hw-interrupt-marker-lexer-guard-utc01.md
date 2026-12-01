# PHX-HARDWARE UTC01 — interrupt-capture marker guard

**Observed:** 2026-12-01T01:12Z  
**Repository:** BlazeDevStudio/BlazingSystems-Experiments  
**Role:** PHX-HARDWARE  
**Master task:** PHX-MASTER-20261130T17Z-HW389-POLL-GAP-INDEX-LINK-COE26-001  
**PR:** #389, OPEN / DRAFT / UNMERGED  
**Branch:** phoenix/hw-poll-window-deferral-20261201-utc16  
**Base:** #388 at 490c71e67c75a9c33b430759459d87689c7c244e

## Scope chosen

A source-audit found a false-negative in the Hardware-owned poll_window_deferral_lab.py first-pulse gap guard. It recognized only exact call spellings:

- attachInterrupt(
- attachInterruptArg(
- gpio_isr_handler_add(

C++ permits whitespace/newlines between a function identifier and (. A future ISR capture implementation formatted as attachInterrupt ( or attachInterruptArg followed by a newline could therefore escape the source guard, while the lab still reported that no interrupt capture path existed. This could invalidate the first-pulse gap characterization.

## Test-first evidence

### RED commit

0e998837767e6372960a61f31779cd094671147a

Push Poll #46551083210, exact-source job 142314331860, failed as intended:

AssertionError: ESP8266: interrupt marker mutation accepted: attachInterrupt-space

This reproduces the test harness defect without changing firmware behavior.

### Fix commit

4c468305523ef32c6a2b21ee73bd68185c1e915b

File changed:

experiment/openwrt/BlazePwifi/esp8266/BlazePwifiVendo/poll_window_deferral_lab.py

The detector now uses the pattern \b(?:attachInterruptArg|attachInterrupt|gpio_isr_handler_add)\s*\( against mask_non_code(source), preserving comment/string exclusion. Failure-injection cases cover a space after attachInterrupt, a newline before attachInterruptArg(, and a newline before gpio_isr_handler_add(. Comment and string decoys are required not to trigger the detector.

The test is run against both ESP8266 and ESP32 sketches, so three call-format mutations produce six rejected cases.

## Exact-head CI

| Workflow | Result | Jobs |
|---|---|---|
| Push Poll #46551211776 | PASS 3/3 | exact-source 142314764964; PSA 3.3.13 142314765284; PSA 4.0.0 142314765299 |
| PR Poll #46551219833 | PASS 3/3 | exact-source 142314792998; PSA 3.3.13 142314793123; PSA 4.0.0 142314792568 |
| Native #46551219919 | PASS | synthetic-native 142314811092 |

Both exact-source jobs emitted:

- FIRST_PULSE_INTERRUPT_MARKER_MUTATIONS_REJECTED cases=6
- POLL_DENY_ONLY_PREFLIGHT_MUTATIONS_REJECTED cases=8
- POLL_WINDOW_DEFERRAL_MUTATIONS_REJECTED cases=14
- POLL_WINDOW_DEFERRAL_LAB_PASS MODEL_ONLY=1 HARDWARE_ACCEPTANCE=NOT_TESTED

### Full Build pre-sync result

Full #46551211786 passed CI-0701 but failed the mandatory handover-freshness gate before downstream validation. The run was triggered by the source-first commit, before the handover/ledger synchronization. This is an expected sequencing failure, not a controller-parity result. A synchronized documentation commit is required to produce a valid final Full result.

## Ownership and safety

- CORE still owns authenticated config_revision producer semantics and golden vectors.
- QA still owns independent controller parity assertions.
- HARDWARE owns this source-linked firmware test guard.
- MASTER still owns first-pulse runtime architecture and canonical #239/#254 stack selection.

No runtime firmware, coin/relay behavior, controller API, NVS schema, finance, signer, witness, migration or COE destination changed. No physical GPIO acceptance is inferred from this host test.

## Release classification

- Interrupt marker regression guard: CI VERIFIED
- Idle-poll pulse boundary model: SIMULATED
- Physical GPIO/pulse/relay/electrical acceptance: NOT TESTED
- 150 power cuts: NOT TESTED
- 30-device / 24-hour soak: NOT TESTED
- Protected signer/witness, v1-to-v2 migration, durable accounting/replay, independent QA/release signoff: NOT ACCEPTED
- HARDWARE ACCEPTED: NO
- PRODUCTION READY: NO
- Coin/relay admission: DENIED

## Next exact action

Complete the docs-synchronized exact-head Full run. Preserve any remaining controller parity failure for CORE/QA; do not insert a placeholder field or weaken assertions. Do not implement ISR/nonblocking runtime changes until MASTER records the architecture decision and CORE/QA review the shared interface.
