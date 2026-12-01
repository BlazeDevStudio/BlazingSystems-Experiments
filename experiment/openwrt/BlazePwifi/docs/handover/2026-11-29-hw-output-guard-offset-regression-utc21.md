# PHX-HARDWARE UTC21 GPIO GUARD CONTINUATION OFFSETS

**Role:** PHX-HARDWARE  
**Task ID:** `PHX-HW-383-CPP-GUARD-OFFSET-20261129T21Z`  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**PR:** [#384](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/384) — OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-active-v06-output-guard-offsets-20261129-utc21`  
**source/test SHA:** `3ab47c2acf6649745ce71c739cdabe0a70686a93`  
**Parent PR #383:** `47dd4c91a68a5184b9ba0daccb391a34965cd4dd`  
**Upstream PR #382:** deny-only at `89660598ea4d375a4c4b249c87e9e0cae2814c4d`

## Defect and correction

`assert_gpio_writer_macro_compile_guards()` normalizes preprocessor line continuations before locating includes and compile guards. The previous implementation then used offsets from that shortened logical view to slice the original source. A legal continued include before the guard block shifted those offsets and returned a truncated block.

The first RED fixture added checks that the continued include must not truncate the returned `#ifdef/#error/#endif` block and that the exact returned block remains removable by the missing-guard mutation. Poll [#46313818338](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46313818338), exact-source job `141506005050`, failed at the expected continued-include offset assertion.

The first attempted correction (`01a237e0a6f111e955440540864049018e962bca`) used `match.group(0)`. That was insufficient because `mask_non_code()` deliberately blanks string literals in the normalized view; the compile-time diagnostic text was therefore absent. Exact-source job `141506353209` rejected that intermediate attempt. It was not counted as passing.

The final correction builds an explicit mapping from each normalized character offset back to its original source offset. The validator now slices the original source using the mapped start/end positions, preserving the literal diagnostic while correctly accounting for removed line continuations.

## Exact-head evidence

- RED [Poll #46313818338](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46313818338), exact-source job `141506005050`: expected failure at `continued include shifted compile-guard source offsets: writeLogical`.
- Intermediate attempt: exact-source job `141506353209` failed because the normalized match omitted the masked diagnostic literal; fixed by offset mapping.
- GREEN [Poll #46314107587](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46314107587):
  - Exact-source job `141506913191`: PASS.
  - ESP32 core 3.3.13 job `141506912971`: PASS.
  - ESP32 core 4.0.0 job `141506913187`: PASS.
  - Logs show continued-include guard/mutation rejection for both ESP8266 and ESP32, 4/4 output sequence checks, timeout failure injections, poll/startup deny checks, PSA SHA-256 failure injections and append-only ledger prefix verification.
- Pre-sync Full [#46314107585](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46314107585), validate job `141507053639`, failed at the handover freshness gate and is superseded.
- Final synchronized docs-head Full [#46314600730](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46314600730), docs head `a92678cb8c17864fffd0ee4432a89fe64dab808f`: CI-0701 job `141508504304` PASS; HND-0700 and CI-0701 PASS in validate job `141508567696`; Controller protocol parity then FAILS in that job at `tests/controllers.sh:21`. Candidate ESP8266 blob `a5751ab8c870027101af2626bfce539f5c5d99b2` and ESP32 blob `97bc0678e0a67dc00ecc53589cef4c42eeec7f6a` each contain zero `config_revision` tokens; current main has one in each sketch. All 14/14 target/platform jobs PASS, including Android job `141508567723`. Update bundle, simulations, signing and publication remain skipped. This remains a CORE/QA contract blocker; do not add a decoy field or weaken the assertion.

## Scope and safety

This child changes only the Hardware-owned host-lab validator, its regression fixture, the Hardware Poll path filter and handovers. No production `.ino` behavior was changed by this child. No shared API, controller, coin/relay admission, pending journal, finance, signer, witness, migration, QA-owned source or CoinOperatedEcosystem destination changed.

The upstream #382 candidate remains deny-only. P0 #177 poll-before-first-sample remains unresolved. Physical GPIO/relay/coin/electrical behavior, 150 power cuts, 30-device/24-hour soak and recovery remain **NOT TESTED**. Protected signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff remain **NOT ACCEPTED**. **PRODUCTION NO-GO.**

## Next exact action

Re-read the synchronized exact-head Poll and Full workflows. If Full proceeds past HND-0700, retain the independent CORE/QA controller-parity blocker without adding decoy fields or weakening assertions. Master must register the new #384 child in its own role-assignment/integration files; Hardware does not edit those Master-owned files.
