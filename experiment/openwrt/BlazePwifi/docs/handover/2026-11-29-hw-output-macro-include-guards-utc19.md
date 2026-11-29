# PHX-HARDWARE UTC19 — compile-time GPIO writer macro guards

**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**Role:** PHX-HARDWARE  
**PR:** [#383](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/383) — OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-active-v06-output-preload-20261129-utc17`  
**Parent:** #382 at `89660598ea4d375a4c4b249c87e9e0cae2814c4d`  
**Firmware commit:** [`33b7e8f14a1206e156d7d79594075a12c23ddfa7`](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/33b7e8f14a1206e156d7d79594075a12c23ddfa7)  
**Final source/test commit:** [`132c409fbfe9ae7214dfc509aaa587540ebd7eb3`](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/132c409fbfe9ae7214dfc509aaa587540ebd7eb3)

## Defect and correction

The output-enable host lab extracts function bodies without the sketch's include/preprocessor context. A macro introduced by an Arduino/library header could rewrite `writeLogical`, `digitalWrite` or `pinMode` while the extracted harness still compiles the original calls.

Both sketches now place `#ifdef` / `#error` guards immediately after the final include for all three GPIO writer primitives. These are compile-time-only checks and do not alter runtime behavior. If a header defines one of these names as a macro, the real target build fails closed.

The output-enable lab now requires exactly one guard per primitive after all includes and before declarations; compiles synthetic included-header macro overrides and requires the guard diagnostic; removes each guard in turn and requires rejection; normalizes C/C++ line splices; and rejects continued `#define` forms where the directive keyword or macro name starts on the continued line. Existing active-high/active-low OFF-before-OUTPUT checks and unsafe-order mutation remain.

## Exact-head CI

- Poll [#46299786975](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46299786975): exact-source job `141461824309` PASS; Mbed core 3.3.13 job `141461824500` PASS; core 4.0.0 job `141461824555` PASS.
- Native Synthetic Journal [#46299786942](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46299786942), job `141461824730`: PASS.
- Exact-source log: ledger self-test 5/5; exact base-prefix preservation PASS (base 1,091,352 bytes; candidate 1,096,611 bytes; 5,259 appended); all six included-header macro overrides rejected across both boards; missing-guard, continued-directive, local define/undef and unsafe output-order mutations rejected; active-high/active-low sequence 4/4 PASS.
- Full [#46299787071](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46299787071): CI-0701 and HND-0700 PASS; controller protocol parity fails in validation job `141461957087`; 14/14 target/platform jobs PASS (ESP8266, ESP32, Android and 11 firmware targets). Update bundle, simulations, signing, candidate gate and publication skipped. Full is not green.

## Controller parity — inherited blocker

The current candidate ESP8266/ESP32 sketch blobs each contain zero `config_revision` occurrences. Current main's corresponding sketches each contain one. QA's `tests/controllers.sh` requires `config_revision`. CORE owns the authenticated producer contract; QA owns semantic parity. Hardware did not add a decoy field or weaken the assertion.

## Safety / release boundary

- No coin admission, relay authorization, poll/receipt API, pending journal, financial state, signer, witness, migration, QA-owned source or CoinOperatedEcosystem destination changed.
- Master UTC18 matrix at `f820c921` selects #383 as the preferred active-v0.6 output-preload review child; Master `ROLE_ASSIGNMENTS.md` still omits #382/#383 and the matrix's exact #383 pin is stale at `f79161f3`. Hardware requested a Master-owned refresh.
- Active v0.6 poll-before-first-sample P0 #177 remains OPEN; parent #382 remains deny-only. Physical GPIO/relay/coin/electrical acceptance, 150 power cuts and 30-device/24-hour soak remain NOT TESTED.
- Protected signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff remain NOT ACCEPTED.
- Private `BLAZE_PROJECT_REGISTRY_v11_20261027.json` was not accessible through the available Library/connector surface; no older snapshot was substituted.

**Next exact action:** CORE/QA reconcile the controller producer/consumer contract without a decoy field; Master refreshes exact #382/#383 pins; keep coin/relay admission denied.