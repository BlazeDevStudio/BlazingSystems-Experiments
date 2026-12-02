# PHX-HARDWARE UTC02 — fail-closed capture branch return contract

**Task ID:** PHX-HW-20261202T02Z-FAILCLOSED-BRANCH-RETURNS-001  
**Status:** IN_PROGRESS — test-first work authorized within PHX-HARDWARE ownership  
**Repository:** BlazeDevStudio/BlazingSystems-Experiments  
**Role:** PHX-HARDWARE  
**Parent PR:** [#397](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/397), current exact head `843b96d3c5dadf8e8b3bc0b6edfacc3207595454`  
**Branch:** `phoenix/hw-first-pulse-capture-restack-failclosed-returns-20261202-utc02`  
**Scope:** ESP8266/ESP32 coin-pulse capture source-contract and mutation tests only

## Source-audited gap

The current firmware processor already returns after its fail-closed calls. The source contract, however, only requires the immediate return for the denied-admission branch. Other failure branches — queue overflow, unresolved pending event, multiple pulse groups, pending capacity, target/session mismatch and pending-journal persistence failure — are checked for the helper call but not for the return that prevents later loop-side mutations in the same processor invocation.

This is a **regression-test coverage gap**, not a claim that the current sketches omit those returns. The current sketch source and both board-specific headers were read at the parent PR head before this task.

## Planned test-first change

1. Add one failure-injection mutation for each fail-closed call in `processCapturedCoinPulses()`, removing only its following `return;`.
2. Confirm the old contract accepts the first unsafe mutation (expected RED).
3. Extend the source contract so every fail-closed call in the processor must be followed by `return;` before its branch closes.
4. Re-run exact-source Poll, ESP32 PSA compatibility (3.3.13 and 4.0.0), and native host queue compilation.

## Safety boundary

No ESP8266/ESP32 runtime sketch, capture queue header, controller API, pending journal, durable quarantine, finance, signer, witness, migration, relay-enable or positive coin-admission behavior is changed. No hardware flashing, device reset, live money, production migration, release tagging or deployment is authorized. Coin and relay remain DENIED. Host tests are CI evidence only; physical acceptance remains NOT TESTED.

## Evidence

RED/GREEN commits, exact Poll job IDs, Full integration outcome, final PR and BLAZE-COMMS/1 checkpoint will be appended here only after the corresponding GitHub results are read back.
