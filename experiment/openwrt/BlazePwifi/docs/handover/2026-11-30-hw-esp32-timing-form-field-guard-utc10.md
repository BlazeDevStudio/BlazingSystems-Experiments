# PHX-HARDWARE UTC10 — ESP32 timing-form field-read guard

**Status:** focused CI VERIFIED; docs-head Full integration pending  
**Date:** 2026-11-30  
**PR:** [#386](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/386) — OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-active-v06-output-guard-offsets-20261130-utc05-timing-bounds-canonical`  
**Source/test SHA:** `e0136ff9248dfeb550bf2a35d0370a40c15619ae`  
**Current handover sync:** `7418ea1bb4ca877041925d6f053cc6d4d29c4b70`  
**Parent/base:** #384@`b0a4be5b68e4ed2c612e4435a550c70b2b088536`  
**Master task ID:** null

## Defect and test-first reproduction

`validate_form_contract()` used lexical masking for the POST handler and parser-call locations, but raw-source substring checks for `web.arg("db")` and `web.arg("pg")`. Removing the executable field reads and inserting comments containing the same text caused the old validator to accept the mutation.

Local Python reproduction used the actual validator/source-extractor functions and the current ESP32 parser/setupPortal source:
- Baseline old validator: PASS.
- Missing executable reads + comment decoys: ACCEPTED by old validator (expected RED).
- Corrected validator: baseline PASS, comment-decoy rejected, permissive `.toInt()` rejected (3/3 targeted local cases).

A first mutation-authoring commit `c8c9564d792f5970214c748e44c7e39129fd92d0` over-escaped newline anchors; corrected in `acde959be36c084ba447eb4ba5440c046dd6eddb`. A first fix commit `d332e7bcdaff22ef2874175e7569990b4adf65c3` over-escaped regexes; corrected in `e0136ff9248dfeb550bf2a35d0370a40c15619ae`. These are test-authoring corrections, not product firmware defects.

## Source change

Only `experiment/openwrt/BlazePwifi/esp8266/BlazePwifiVendo/esp32_timing_bounds_lab.py` changed.

The validator now:
1. Enumerates `web.arg` calls in `mask_non_code(save_handler)`, so comments/literals cannot impersonate calls.
2. Checks the exact `"db"` / `"pg"` key in the corresponding original source span.
3. Requires exactly one executable read per timing field.
4. Requires each field read to precede its parser call.
5. Rejects immediate `.toInt()` conversion for either timing field.
6. Checks candidate timing assignments in masked executable code.

No production ESP8266/ESP32 sketch, controller API, finance, pending journal, signer, witness, migration, QA-owned source or COE file changed. Coin and relay admission remain DENIED.

## Exact GitHub Actions evidence

- Poll [#46401271307](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46401271307)
  - exact-source job `141788071601`: **PASS**
  - ESP32 PSA 3.3.13 job `141788072177`: **PASS**
  - ESP32 PSA 4.0.0 job `141788072040`: **PASS**
- Native synthetic journal [#46401271494](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46401271494)
  - job `141788091058`: **PASS**
- Exact-source log includes:
  - `ESP32_TIMING_BOUNDS_FORM_FIELD_COMMENT_DECOY_MUTATION_REJECTED`
  - 12 timing boundary/overflow cases
  - 13 NVS write-failure injection points
  - 3 boot fail-closed mutations

Full source-head [#46401271411](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46401271411):
- validation job `141788205965`: **FAIL** at mandatory `handover_gate.sh`, because source/test `e0136ff` postdated the prior PROJECT_HANDOVER checkpoint `b0319d9`
- this is a freshness failure, not a firmware/parser/controller-parity assertion
- target jobs continued independently; exact target outcomes are to be recorded after completion
- handover was synchronized in `7418ea1bb4ca877041925d6f053cc6d4d29c4b70`; docs-head Full rerun is pending

## Coordination and blockers

- P0 #177 synchronous poll-before-first-sample coin pulse loss remains open and unmodified by this task.
- Current Master PR #288 HEAD is `b028b16f33ef32d233410ddf45a8457029dfb7eb`; its ROLE_ASSIGNMENTS pin for #386 is stale relative to live source/test SHA `e0136ff`. Master refresh requested in the next BLAZE-COMMS checkpoint.
- #239 remains Phase A deny; #254 and #283 remain OPEN / DRAFT / UNMERGED and were revalidated without modification.
- #283: failed quarantine append returns before clear; helper remains definition-only/no active callsite; current main register/poll still lacks an approved `response_sig`. Firmware remains deny-only.
- Cleanup-first #266 remains OPEN; current Master report lists 0/7 accepted.
- #31/#32/#34/#43 remain open P0 gates.
- Canonical `CHANGE_LEDGER.md` is >1 MB and the connected GitHub reader returned a 0-byte body for blob `8fab1f209c09874972bfcfa282796dfc007d1ebb`, even with range/base64 attempts. It was not overwritten. `CHANGE_LEDGER_ADDENDUM_20261130.md` is supplemental only.

## Acceptance classification

| Gate | Status |
|---|---|
| Host source-contract comment-decoy mutation | CI VERIFIED |
| ESP32 PSA core 3.3.13 / 4.0.0 | CI VERIFIED |
| Native synthetic journal | CI VERIFIED |
| Physical coin pulse capture | NOT TESTED |
| GPIO/relay electrical behavior | NOT TESTED |
| NVS power-loss recovery | NOT TESTED |
| 150 power cuts | NOT TESTED |
| 30-device / 24-hour soak | NOT TESTED |
| Protected anti-rollback signer/witness | NOT ACCEPTED |
| v1→v2 migration and durable accounting/replay | NOT ACCEPTED |
| Independent QA/release signoff | NOT ACCEPTED |

**Disposition:** production NO-GO. No merge, flash, reset, real payment, migration, signer provisioning, release tag or deployment.
