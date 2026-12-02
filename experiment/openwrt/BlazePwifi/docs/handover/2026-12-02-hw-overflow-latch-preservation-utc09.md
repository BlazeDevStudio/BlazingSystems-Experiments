# PHX-HARDWARE UTC09 — overflow-latch preservation after rejected drain

**Role:** PHX-HARDWARE  
**Task ID:** null — self-selected, bounded Hardware-owned regression hardening; no Master numeric assignment  
**PR:** [#400](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/400), OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-deny-only-controller-restack-20261202-utc05`  
**Base:** #398@`cbe8e2f91178982865333366b93dbff1088003fb`  
**Source/test commit:** `ed0bd5a1832cb81054c3c96e1d98c29a0d0e85d4`

## Finding

The current bounded queue drain rejects an undersized output buffer without consuming queued timestamps. It also preserves the overflow flag in the invalid-output branch. Existing host coverage separately tested queue overflow and insufficient capacity, but did not combine them. That left the "overflow remains latched until a successful full drain" invariant without a direct source-linked host scenario.

This is a test-coverage gap, not a confirmed runtime defect.

## Changes

- tests/host/coin_pulse_capture_host_test.cpp
  - Adds testOverflowLatchSurvivesRejectedDrain().
  - Enqueues 21 accepted edges into the 20-entry queue, causing a latched overflow.
  - Attempts a drain with capacity 19 and asserts count == 0 and overflow == true.
  - Retries with full capacity and asserts all 20 original timestamps are returned and overflow remains true.
  - Updates expected board scenario totals to ESP8266 16 / ESP32 14.
- esp8266/BlazePwifiVendo/coin_pulse_capture_source_contract.py
  - Requires timestamp copy, queue reset, overflow reset, then unlock ordering.
- esp8266/BlazePwifiVendo/coin_pulse_capture_mutations.py
  - Adds one mutation that clears the overflow latch in the invalid-output branch.
  - Adds one mutation that moves overflow reset before the output copy.
  - Both must be rejected on ESP8266 and ESP32. Expected total is 40 rejections per board / 80 total if all prior 38-per-board cases remain unchanged.

## Test status

- Poll: NOT RUN on this source commit yet.
- Native synthetic: NOT RUN on this source commit yet.
- Full: NOT RUN on this source commit yet.
- Local compiler execution: NOT RUN; connected GitHub Actions are the authoritative next test.
- Physical GPIO, electrical pulse and LittleFS recovery: NOT TESTED.

## Safety and scope

No .ino or .h runtime file changed. No controller API, config_revision, response_sig, coin admission, relay, pending journal, financial state, v1-to-v2 migration, signer or witness changed. Coin and relay remain DENIED. This is CI regression coverage only, not hardware acceptance.

## Exact next action

Run Poll, Native and Full on the post-handover exact PR head. If Full fails at Controller protocol parity, retain that as a shared CORE/QA blocker and do not alter the shared contract. Keep #400 DRAFT and unmerged.



## UTC09 count reconciliation — dynamic mutation accounting

The first exact-source run on docs head f1ff5df had 80 actual CAPTURE_MUTATION_REJECTED log lines (40 per board) and host tests 16/14, but the aggregate summary still printed 76. The old return value in verify_mutations was a manually maintained constant and had not been adjusted for all emitted mutations. The correction commit c0c9b96 replaces that constant with a local tracked_expect_rejected wrapper: it increments only after expect_rejected succeeds and returns the observed count. This makes the aggregate derived from executed rejections rather than a second hand-maintained number.

- Prior exact-source job: 143369115974 PASS on f1ff5df; 80 log lines / summary 76. This evidence is not transferred to c0c9b96.
- Current c0c9b96 Poll/Native/Full: NOT RUN at this handover point.
- Next: rerun all exact-head jobs and verify aggregate count and actual log line count agree.


## UTC09 callback-count correction

The first dynamic wrapper counted direct mutation callsites but did not count the seven fail-closed-return mutations per board because verify_fail_closed_return_mutations was still passed the original expect_rejected callback. Commit 57604efd65589a39eb6a80c888628c921f55a13b passes tracked_expect_rejected into that helper, so the count should include both direct and helper-generated rejections. This commit has not yet been tested; prior aggregate counts 76 and 66 are explicitly superseded as count-implementation defects, while their actual log lines (80) remain historical.

Next: run exact-head Poll, Native and Full on the post-handover docs head and require aggregate count = actual rejection lines = 80.
