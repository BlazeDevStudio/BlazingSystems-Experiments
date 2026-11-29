# PHX-HARDWARE UTC19 — shared lexical-safe C++ extractor reuse

**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**Role:** PHX-HARDWARE  
**PR:** [#383](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/383) — OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-active-v06-output-preload-20261129-utc17`  
**Parent:** #382 at `89660598ea4d375a4c4b249c87e9e0cae2814c4d`  
**Source/test commit:** [`f568179d42baca7bd07b0041754e329cf02f8720`](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/f568179d42baca7bd07b0041754e329cf02f8720)

## Defect and test-first proof

The output-enable lab carried its own C++ function scanner. Its signature regex used `[^)]*`, which stops at the first closing parenthesis. A valid function with a nested call in a default argument, such as `void fixture(int value = choose(1, 2))`, was rejected.

- RED test commit: [`e759456a6a8792880ddc4d0116835d0eaf44eac2`](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/e759456a6a8792880ddc4d0116835d0eaf44eac2)
- Poll [#46301938200](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46301938200), exact-source job `141468582997`: expected failure `RuntimeError: missing production function: fixture` at the new nested-parameter fixture.

## Correction

Only `experiment/openwrt/BlazePwifi/esp8266/BlazePwifiVendo/output_enable_sequence_lab.py` changed.

- Reuse the shared `extract_function()` from `firmware_source_extract.py`.
- Remove the duplicated comment/string/raw-string/brace scanner (81 deletions, 6 additions).
- Keep the local `extract(source, name)` façade and convert the shared helper's `AssertionError` into the existing `RuntimeError` contract.
- Extend the lexical regression fixture with nested default-argument parentheses and a prefixed `u8R` raw string.

This centralizes function extraction across Hardware host labs and avoids parser drift. No production firmware or shared API changed.

## Exact-source CI at `f568179d`

- Poll [#46302047931](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46302047931), exact-source job `141468939016`: **PASS**. Log: `SOURCE_EXTRACTOR_LEXICAL_REGRESSION_PASS comments strings chars raw-strings nested-parameters malformed-input`; both boards retain 4/4 output-enable sequencing checks; existing deny/GPIO/preprocessor/PSA mutation checks pass; append-only self-test 5/5 and exact parent ledger prefix pass.
- Mbed TLS core 3.3.13 job `141468938736`: **PASS**.
- Mbed TLS core 4.0.0 job `141468938953`: **PASS**.
- Native Synthetic Journal [#46302047936](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46302047936), job `141468938796`: **PASS**.
- Preliminary Full [#46302043315](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46302043315) stopped at mandatory HND-0700 because the source commit was not yet recorded in the handovers. It is not a controller-parity result; rerun Full on the synchronized docs head.

## Safety and release boundary

- PR #383 remains OPEN / DRAFT / UNMERGED; parent #382 remains deny-only.
- Active v0.6 poll-before-first-sample P0 #177 remains OPEN.
- No coin/relay admission, controller API, pending journal, finance, signer, witness, migration, QA-owned source or CoinOperatedEcosystem destination changed.
- Host parser and output sequence checks are SIMULATED / CI VERIFIED only. Physical GPIO/relay/coin/electrical acceptance, 150 power cuts and 30-device/24-hour soak remain **NOT TESTED**.
- Protected signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff remain **NOT ACCEPTED**.
- Private `BLAZE_PROJECT_REGISTRY_v11_20261027.json` remains unavailable through the current Library/connector surface; no older snapshot was substituted.

**Next exact action:** rerun Full on the synchronized docs head; keep coin and relay admission denied.


## Synchronized Full integration evidence — docs head 77778dc

- Full [#46302359722](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46302359722): mandatory HND-0700 and CI-0701 PASS; controller protocol parity fails in validation job `141470044870`.
- All 14/14 target/platform jobs PASS: ESP8266, ESP32, Android and 11 firmware targets.
- Update bundle, simulations, signing handoff, candidate gate and publication are SKIPPED after the controller parity failure.
- Source comparison at this run: candidate ESP8266/ESP32 blobs each contain zero `config_revision`; main counterparts each contain one; QA-owned `tests/controllers.sh` requires the field. CORE owns the authenticated producer contract; QA owns semantic parity.
- This does not change the Hardware cleanup result: the shared extractor refactor remains Poll/Mbed/Native CI VERIFIED. The next docs-only sync will re-run the same source and integration checks at its new exact HEAD.
