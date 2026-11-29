# PHX-HARDWARE UTC19 — compile-time GPIO writer macro guards

**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**Role:** PHX-HARDWARE  
**PR:** [#383](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/383) — OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-active-v06-output-preload-20261129-utc17`  
**Parent:** #382 at `89660598ea4d375a4c4b249c87e9e0cae2814c4d`  
**Firmware commit:** [`33b7e8f14a1206e156d7d79594075a12c23ddfa7`](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/33b7e8f14a1206e156d7d79594075a12c23ddfa7)  
**Final source/test commit:** [`132c409fbfe9ae7214dfc509aaa587540ebd7eb3`](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/132c409fbfe9ae7214dfc509aaa587540ebd7eb3)

## Proven gap

The output-enable host lab extracts `writeLogical()` and `configureRuntimePins()` bodies and compiles them without the sketch's actual include/preprocessor context. Its local-source scan cannot detect a GPIO writer macro introduced by an included Arduino/library header. Such a macro could rewrite a real call while the extracted harness still compiles the original function body.

## Source correction

Both ESP8266 and ESP32 sketches now place three compile-time guards immediately after their final include:

- `#ifdef writeLogical` / `#error`
- `#ifdef digitalWrite` / `#error`
- `#ifdef pinMode` / `#error`

These guards do not change runtime behavior. If any included header defines one of these names as a macro, the actual board compile stops with an explicit diagnostic rather than silently altering the GPIO writer path.

The output-enable lab now:

- Requires each guard exactly once, after all includes and before the first declaration.
- Compiles synthetic included-header macro overrides for all three names and requires the exact guard diagnostic.
- Removes each guard in turn and requires the source contract to reject the missing guard.
- Normalizes C/C++ preprocessor line splices before checking directives.
- Rejects `#define` continuations where either the `define` keyword or macro name begins on the continued line.
- Preserves comment/string decoys, active-high/active-low OFF-before-OUTPUT checks and unsafe-order rejection.

## Exact-head CI

- Poll [#46299473002](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46299473002): exact-source job `141460824338` PASS; ESP32 core 3.3.13 job `141460824612` PASS; core 4.0.0 job `141460824566` PASS.
- Native Synthetic Journal [#46299473000](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46299473000), job `141460824364`: PASS.
- Poll logs show each included-header override rejected for both boards, each missing-guard mutation rejected, continued macro-name/directive-keyword mutations rejected, and the existing output-sequence checks PASS.
- Full [#46299473029](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46299473029): CI-0701 PASS; mandatory HND-0700 failed because the code change had not yet been recorded in the canonical handovers. This is expected pre-sync failure, not final integration evidence. A new Full run is required after this document commit.

## Safety and remaining blockers

- No coin admission, relay authorization, poll/receipt API, pending journal, financial state, signer, witness, migration, QA-owned test or CoinOperatedEcosystem destination changed.
- Parent #382 remains deny-only. Active-v0.6 poll-before-first-sample P0 #177 remains OPEN.
- Host/source and target builds are SIMULATED / CI VERIFIED only. Physical GPIO, relay contacts, coin pulse/recovery, electrical acceptance, 150 power cuts and 30-device/24-hour soak remain NOT TESTED.
- Protected signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff remain NOT ACCEPTED.
- Master still needs to register #382/#383 in the role and integration matrices and decide the canonical active-v0.6 child versus the older #320→#322→#323 lineage.
- Private `BLAZE_PROJECT_REGISTRY_v11_20261027.json` was not accessible through the available file/connector surface; no older snapshot was substituted.

**Next exact action:** rerun Full after this handover synchronization; request Master stack registration/selection and CORE/QA controller-contract review; keep coin and relay admission denied.