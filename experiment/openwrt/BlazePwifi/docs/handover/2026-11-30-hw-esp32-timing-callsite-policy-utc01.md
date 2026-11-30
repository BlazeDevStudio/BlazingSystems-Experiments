# PHX-HARDWARE — ESP32 persisted timing call-site policy guard (UTC01)

**Updated:** 2026-11-30T01:47Z  
**Role:** PHX-HARDWARE  
**Task ID:** null — MASTER has not assigned one  
**Repository:** BlazeDevStudio/BlazingSystems-Experiments  
**PR:** [#385](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/385) — OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-active-v06-output-guard-offsets-20261130-utc00-timing-bounds`  
**Source/test HEAD:** `d11fb40e4ff61ef1f267b18b618f2614e4e046fa`  
**Inherited functional firmware fix:** `78414f7e31818cdab7690d3bb51b701f25f16a21`  
**Parent PR #384 pin:** `f47d95e3855586a0350b1e7b4ef8c8755719c92d`

## Defect reproduced

The prior `esp32_timing_bounds_lab.py` validator proved that `loadConfig()` called `boundedTimingMs(prefs.getUInt(...))`, but it did not verify the actual Preferences key, fallback default, minimum or maximum. The C++ helper could be correct while a caller passed an unsafe range.

Test-first commit [aed5bcc](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/aed5bcc901a7321ffa4f84848b4943f159b0553d) added a lower-bound mutation changing debounce minimum from 1 to 0. Exact-source job `141578063510` in [Poll #46336538333](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46336538333) failed as expected because the old validator did not reject the mutation.

## Correction

Commit [d11fb40](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/d11fb40e4ff61ef1f267b18b618f2614e4e046fa) now validates:

- Exactly one persisted debounce assignment and one pulse-group assignment.
- The actual Preferences keys: `debounce` and `groupms`.
- Defaults: 40 ms debounce and 400 ms pulse grouping.
- Exact allowed ranges: debounce 1..2000 ms and pulse grouping 10..10000 ms.
- The code structure using offset-preserving `mask_non_code()` output, while checking key literals against the corresponding raw source slice.

Six additional call-site mutations cover minimum, maximum and default values for both settings. Existing direct-narrowing and upper/lower helper-clamp mutations remain. The C++ harness still covers 12 boundary/overflow cases including `UINT32_MAX`.

An intermediate validator attempt at `640be0d` incorrectly expected string literals to remain in `mask_non_code()`; the exact-source Poll exposed this immediately. The final implementation uses the mask's preserved offsets to inspect the raw call-site slice, and the final Poll is green.

## Exact CI evidence

- **RED:** [Poll #46336538333](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46336538333), exact-source job `141578063510` — failed at `DEBOUNCE_MIN_POLICY mutation was not rejected`, proving the gap.
- **Intermediate failed attempt:** [Poll #46336674375](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46336674375), exact-source job `141578496396` — failed because the first validator revision matched string literals in masked source. This was corrected; no production code changed.
- **GREEN:** [Poll #46336814737](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46336814737), exact source `141578925420`, ESP32 PSA 3.3.13 `141578925076`, ESP32 PSA 4.0.0 `141578925363` — **3/3 PASS**.
- Exact-source log confirms:
  - `ESP32_TIMING_BOUNDS_DEBOUNCE_MIN_POLICY_MUTATION_REJECTED`
  - `ESP32_TIMING_BOUNDS_DEBOUNCE_MAX_POLICY_MUTATION_REJECTED`
  - `ESP32_TIMING_BOUNDS_GROUP_MIN_POLICY_MUTATION_REJECTED`
  - `ESP32_TIMING_BOUNDS_GROUP_MAX_POLICY_MUTATION_REJECTED`
  - `ESP32_TIMING_BOUNDS_DEBOUNCE_DEFAULT_POLICY_MUTATION_REJECTED`
  - `ESP32_TIMING_BOUNDS_GROUP_DEFAULT_POLICY_MUTATION_REJECTED`
  - Direct-narrowing and upper/lower helper mutations rejected; 12 C++ boundary/overflow cases pass.
- **Full at source head:** [#46336814743](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46336814743), validate job `141579103101` — failed HND freshness because the source commit was newer than the documentation. This is not a controller-parity result and no target-build pass is claimed from this run. The documentation commits in this activation trigger a fresh Full.

## Coordination and release blockers

- Master PR [#288](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/288) is OPEN / DRAFT at `9f25ab1cf5f1da6d023b59872123d6455f8b0d54`. Its role/matrix files do not register #385.
- #385 duplicates older OPEN/DRAFT [#299](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/299). Master must choose the canonical timing stack. #385 retains base pin #384@`f47d95e`, while #384's current head is `2f727246b78292efe6ec88c8457c5cf549de3095`; Hardware will not rebase/retarget independently.
- Protected #239 Phase A deny, #254 ControllerAuthV1Lab and #283 parallel sketch drafts remain separate and unmerged.
- P0 [#177](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/issues/177) poll-before-first-sample remains unresolved. Coin and relay admission remain denied.
- #266 cleanup-first remains 0/7 accepted. Physical GPIO/coin/relay/electrical behavior, 150 controlled power cuts, 30-device/24-hour soak and electrical recovery are NOT TESTED. Protected signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff are NOT ACCEPTED.
- Canonical `CHANGE_LEDGER.md`: `fetch_file` returned an empty body for the oversized blob, but `fetch_blob` returned the complete 1,138,663-byte content. Its exact prefix was preserved and the UTC01 source record appended at `dce40e7`; this co-commit appends the nested ESP32 README and documentation synchronization record.
- Private Drive `BLAZE_PROJECT_REGISTRY_v11_20261027.json` is not available through the connected file surface. No older registry snapshot was substituted.

## Scope and safety

This follow-up changes only the Hardware-owned host-lab validator. No production `.ino`, controller/event/receipt schema, finance, GPIO/relay behavior, signer, witness or migration code changed. No flash, reset, live payment, production migration, merge, release tag or deployment occurred.

**Classification:** timing policy validator and Poll jobs CI VERIFIED; physical timing/Preferences corruption acceptance NOT TESTED; HARDWARE ACCEPTED: NO; PRODUCTION READY: NO-GO.

**Next exact action:** inspect the docs-head Poll and Full; request Master registration/canonical-stack decision for #385 versus #299 and reconciliation of the #384 base pin; keep coin/relay fail-closed.


## Source/docs synchronization

The docs-head commit co-commits a comment-only clarification in `esp32_timing_bounds_lab.py`: `mask_non_code()` blanks literals while preserving offsets, so the validator checks the matched raw source slice for the Preferences key. The functional validator and six new mutation tests remain those tested at `d11fb40e4ff61ef1f267b18b618f2614e4e046fa`. This co-commit is intended to trigger a Full run on a source-and-handover-synchronized exact SHA; no production firmware behavior changes.


## ESP32 README and Full-gate synchronization

The nested `experiment/openwrt/BlazePwifi/esp32/README.md` now documents the v0.6 candidate sketch, Preferences keys/defaults/clamp ranges, the host-lab validator path and the explicit physical-test boundary. The nested README is covered by the build workflow's positive path filter (unlike `docs/**` and the project-root README). This co-commit updates the README, PROJECT_HANDOVER, CURRENT_STATE, this dated report and the canonical CHANGE_LEDGER together. The HND gate accepts the checkpoint commit itself; inspect the resulting exact-head Full before claiming validation.
