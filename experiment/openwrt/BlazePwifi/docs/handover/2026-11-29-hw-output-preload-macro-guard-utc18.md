# PHX-HARDWARE UTC18 — GPIO writer macro override guard in output-enable lab

**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**Role:** PHX-HARDWARE  
**PR:** [#383](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/383) — OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-active-v06-output-preload-20261129-utc17`  
**Parent:** #382 at `89660598ea4d375a4c4b249c87e9e0cae2814c4d`  
**Source/test commit:** [`2a1e5672acd8a03199f537e1cb2777eb4d652283`](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/2a1e5672acd8a03199f537e1cb2777eb4d652283)  
**Source blob:** `172a0f97598921d1e96c485be748935d4fc13f6d`

## Defect

The output-enable host lab extracts `writeLogical()` and `configureRuntimePins()` bodies from the ESP8266/ESP32 sketches, then compiles them in a stub harness. The harness does not include the sketch's earlier preprocessor context. A local macro could therefore rewrite a real GPIO call to a no-op while the extracted harness continued to test the unmodified function text.

## Correction

Only `experiment/openwrt/BlazePwifi/esp8266/BlazePwifiVendo/output_enable_sequence_lab.py` changed.

- Imported the existing `mask_non_code()` helper from `firmware_source_extract.py` so comments, strings and character/raw-string decoys do not become directives.
- Normalized backslash-newline continuations before directive matching.
- Rejected local `#define` and `#undef` directives for `writeLogical`, `digitalWrite` and `pinMode` before extracting functions.
- Added compiled no-op macro mutations for `writeLogical`, `digitalWrite`, `pinMode` and continued `digitalWrite`.
- Added source-only `#undef pinMode` mutation and comment/string decoy checks.
- Retained active-high and active-low OFF-before-OUTPUT ordering tests and missing-preload rejection.

## Exact-head evidence

- Poll [#46297456302](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46297456302): exact-source job `141454552006` PASS; Mbed core 3.3.13 job `141454551738` PASS; core 4.0.0 job `141454551984` PASS.
- Native [#46297456255](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46297456255), job `141454551906`: PASS.
- Poll log proves four compiled no-op macro variants rejected on each board (8 compiled mutations), five source-level macro mutations rejected per board, comment/string decoys ignored, and existing output sequence checks PASS on both boards.
- Intermediate failures were recorded: #46296967763 exposed directive-fixture escaping; #46297074533, #46297147711 and #46297281413 exposed `-Werror` unused-parameter failures in the macro test fixture. The final warning-clean fixtures passed at source/test SHA `2a1e5672acd8a03199f537e1cb2777eb4d652283`.
- Full [#46297456287](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46297456287): CI-0701 PASS; HND-0700 failed because this source change had not yet been recorded in `PROJECT_HANDOVER.md`; all 14/14 target/platform jobs passed, including Android. A fresh Full run is required after this handover sync.

## Boundaries and remaining blockers

No production ESP8266/ESP32 `.ino`, shared controller API, finance, pending journal, signer, witness, migration, QA-owned source or CoinOperatedEcosystem destination changed. The lab is SIMULATED / CI VERIFIED only.

- Active v0.6 poll-before-first-sample P0 [#177](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/issues/177) remains OPEN.
- Parent #382 remains deny-only; coin and relay admission stay denied.
- Physical GPIO/relay/coin/electrical acceptance, 150 power cuts and 30-device/24-hour soak remain NOT TESTED.
- Protected signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff remain NOT ACCEPTED.
- Master has not yet registered the #382/#383 stack or decided between #383 and the older #320→#322→#323 lineage.
- Private `BLAZE_PROJECT_REGISTRY_v11_20261027.json` remains unavailable through the current tools; no older registry snapshot was substituted.

**Next exact action:** rerun Full on the handover-synchronized head; obtain Master stack registration and CORE/QA controller-contract review; keep coin/relay admission denied.
