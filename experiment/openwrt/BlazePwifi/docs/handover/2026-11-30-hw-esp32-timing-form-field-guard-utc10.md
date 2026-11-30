# PHX-HARDWARE UTC10 — ESP32 timing-form field-read guard

**Status:** IN_PROGRESS  
**Date:** 2026-11-30  
**PR:** [#386](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/386)  
**Branch:** `phoenix/hw-active-v06-output-guard-offsets-20261130-utc05-timing-bounds-canonical`  
**Starting source/test HEAD:** `dcd6a1fff0b22c907f5ca29f8b211169e7b97bf7`  
**Parent/base:** #384@`b0a4be5b68e4ed2c612e4435a550c70b2b088536`  
**Master task ID:** null

## Observed issue

The timing-form validator uses `mask_non_code()` for the POST handler and parser call locations, but two required form-field checks still search the unmasked `save_handler` text:

- `web.arg("db")`
- `web.arg("pg")`

A comment can satisfy those raw substring checks even when the executable field read is absent. This is a test-harness false-negative risk. No production firmware defect is claimed.

## Planned regression and correction

1. Remove the executable debounce and pulse-group form reads in a mutated source fixture.
2. Insert comment decoys containing the same `web.arg("db")` and `web.arg("pg")` text.
3. Require `validate_form_contract()` to reject the mutation.
4. Locate `web.arg` calls in masked executable code, verify exact keys against the corresponding original source spans, require one call per field, and keep the calls before parser use.
5. Preserve the existing parser-before-Wi-Fi, candidate-mutation and persistence ordering checks; reject permissive `.toInt()` conversions.

## Scope and safety

Only the Hardware-owned host lab and its narrow handover are in scope. ESP8266/ESP32 production sketches, controller API, CORE/QA files, finance, pending journal, signer, witness, migrations and CoinOperatedEcosystem remain untouched. Coin and relay admission remain DENIED. No flash, reset, physical test, live payment, migration, merge, release or deployment.

## Acceptance

- Expected RED from the new comment-decoy mutation against the current validator.
- Corrected exact-source Poll passes with the mutation rejected.
- ESP32 PSA 3.3.13 and 4.0.0 compile jobs pass.
- Native synthetic journal passes.
- Full integration is classified separately; it does not inherit a pass from focused CI.

## Ledger note

The connected GitHub file reader returns an empty content body for the existing large `docs/handover/CHANGE_LEDGER.md` blob, including range and base64 reads. The canonical ledger is left untouched rather than reconstructed or overwritten. A supplemental addendum is used for this activation and is not represented as a canonical-ledger append.
