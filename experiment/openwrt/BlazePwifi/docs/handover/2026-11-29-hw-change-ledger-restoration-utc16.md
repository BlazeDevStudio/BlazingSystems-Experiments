# PHX-HARDWARE UTC16 — CHANGE_LEDGER append-only recovery and guard

**Role:** PHX-HARDWARE  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**Issue:** [#177](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/issues/177)  
**Draft PR:** [#382](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/382)  
**Branch:** `phoenix/hw-active-v06-poll-intake-inhibit-20261129-utc12`  
**Base:** `blazepwifi-v0.6.0-audit-foundation@2fbd2475e9f54878c316fa7cea2f228386b0e859`  
**Parent before this change:** `d417230f4c376fdc8dcae0a456cc59c2c6ed003d`

## Proven preservation defect

At parent `d417230f4c376fdc8dcae0a456cc59c2c6ed003d`, the branch `CHANGE_LEDGER.md` blob `c6979035a31301c05ff3bf64a101f98c64975328` was only 1,841 characters / 32 lines. The exact base blob `f16d5774366cf3a4c358dd2a0c2e7ee5e945f668` was 1,080,830 characters / 3,390 lines. The PR diff therefore showed 3,377 deletions: historical records had been replaced, not appended.

## Repair

- Restored the exact base blob as the byte-for-byte prefix.
- Recovered the branch-local UTC13–UTC15 records from the short replacement ledger.
- Appended a UTC16 recovery record.
- Added `tools/verify_change_ledger_append_only.py`, which compares the current ledger against the exact PR base blob.
- Added self-test mutations for truncation, in-place edit and prepend, plus positive unchanged/append cases.
- Added the verifier to the Hardware Poll workflow, fetching the exact PR base SHA before comparison.

## Verification boundary

The remote readback confirms the repaired ledger is 1,083,804 characters / 3,436 lines and begins with the exact base blob. The PR diff now reports `CHANGE_LEDGER.md` additions 46 / deletions 0.

The new guard and exact-head Poll/Native/Full workflows are pending at this checkpoint. No test result is claimed before GitHub Actions completes.

No production .ino, controller API, financial state, pending journal semantics, signer/witness, QA-owned source, COE destination, or release configuration changed. No flash, reset, migration, live money, merge, release tag or deployment.

## Next exact action

Wait for exact-head Poll, Native and Full jobs at the new commit; inspect the guard's base-prefix and failure-injection output; then append terminal evidence without rewriting the restored ledger.


## Exact-head CI at docs SHA 737b95f19cabf638e9114923e158f34e8656ff29

**PR:** [#382](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/382)  
**Source/test SHA:** `f37013165b7b589aed0028705379d116810fc420`  
**Firmware source SHA:** `3e19848071ce10874f18c25ace1106aac3e33e1c`  
**Docs head tested:** `737b95f19cabf638e9114923e158f34e8656ff29`

- Poll [#46282834664](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46282834664): **PASS** — exact-source job `141408679170`; append-only self-test `5/5` (2 positive, 3 negative); exact PR-base ledger prefix `1,082,274` bytes preserved with `2,984` appended bytes; ESP32 core 3.3.13 job `141408679402` PASS; core 4.0.0 job `141408679503` PASS.
- Native Synthetic Journal [#46282834667](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46282834667), job `141408679335`: **PASS**.
- Full [#46282834755](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46282834755): CI-0701 job `141408755185` PASS; validation job `141408833124` **FAIL** at HND-0700 because this tool/workflow commit postdated the previous ledger checkpoint; 13/14 target/platform jobs PASS at checkpoint, Android still running. This run is not terminal acceptance; rerun after this ledger checkpoint.

The current candidate remains deny-only. Controller protocol parity is still unapproved; do not add a decoy `config_revision` or positive response signature. Physical coin/relay/electrical acceptance, power-cut trials and device soak remain NOT TESTED. Production remains NO-GO.




## Exact-docs-head Full terminal at b6658514

**Docs/ledger HEAD:** `b6658514ff18c7d149c8e3e13ba7b91bf9b8c7e6`  
**Guard/workflow source:** `737b95f19cabf638e9114923e158f34e8656ff29`  
**Firmware candidate source:** `3e19848071ce10874f18c25ace1106aac3e33e1c`  
**PR:** [#382](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/382)

Full [#46283379338](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46283379338) terminal: CI-0701 job `141410397425` PASS; HND-0700 PASS; validation job `141410456034` FAIL at QA-owned `tests/controllers.sh` controller protocol parity. All 13 firmware/ESP target jobs and Android PASS. Dependent simulations, update bundle, signing and publication skipped.

The exact-head failure is not a hardware acceptance result and does not authorize positive coin admission. Candidate sketches remain deny-only; the controller producer/consumer contract remains CORE/QA-owned. Physical coin/relay/electrical acceptance, 150 power cuts, 30-device/24-hour soak, migration/replay, signer/witness and independent release acceptance remain NOT TESTED or NOT ACCEPTED. Production NO-GO.
