# PHX-HARDWARE UTC04 — Commented function decoy source-offset regression

**Role:** PHX-HARDWARE  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**PR:** [#384](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/384) — OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-active-v06-output-guard-offsets-20261129-utc21`  
**Parent:** #383@`47dd4c91a68a5184b9ba0daccb391a34965cd4dd`  
**Source/test SHA:** `464eefec0a24b975c6a79c1bffa69fd6749d5647`  
**Master task ID:** null (no Master assignment found)

## Proven defect

The preprocessor-guard audit extracted the real `void loop()` body using the lexical source masker, but then calculated its absolute source offset with `source.find(function)`. A block comment placed before the real function and containing an identical function copy caused the raw search to select the comment. A deny call wrapped in `#if 0` in the real function could therefore evade the conditional-span check.

## Test-first evidence

- RED commit [`139ecf86`](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/139ecf86ee4c31f5939b510740e014356321f4b6).
- Push Poll [#46352188798](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46352188798), exact-source job `141628011779`: expected failure:
  `ESP8266: commented function decoy hid a preprocessor-conditional deny call`.
- The regression uses a full commented copy of the guarded function before the actual source, so the prior raw substring search is exercised directly.

## Correction

Fix commit [`464eefec`](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/464eefec0a24b975c6a79c1bffa69fd6749d5647) now computes the offset by locating `mask_non_code(function)` inside `mask_non_code(source)`. The regression passes for both board sketches and logs:

- `DENY_PREPROCESSOR_COMMENT_DECOY_OFFSET_REJECTED ESP8266`
- `DENY_PREPROCESSOR_COMMENT_DECOY_OFFSET_REJECTED ESP32`

## CI

- Push Poll [#46352253048](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46352253048): exact-source `141628219658`, PSA 3.3.13 `141628219912`, PSA 4.0.0 `141628219949` — 3/3 PASS.
- PR Poll [#46352264097](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46352264097): exact-source `141628252258` PASS; PSA 3.3.13 `141628252373` PASS; PSA 4.0.0 `141628251901` pending at this report's initial preparation.
- Source-only Full [#46352264034](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46352264034) failed HND freshness because documentation had not yet followed the source commit. The documentation update in this commit triggers a new docs-head Full; terminal result will be recorded in the PR checkpoint after readback.

## Scope and limitations

Only the Hardware-owned host-lab regression file changed. No production ESP8266/ESP32 sketch, controller contract, coin/relay admission, pending journal, finance, signer, witness, migration, QA-owned source or CoinOperatedEcosystem destination changed. Coin/relay admission remains denied. The test is CI/source simulation, not physical hardware acceptance.

P0 #177 poll-before-first-sample remains open. Physical coin/GPIO/relay/electrical acceptance, 150 controlled power cuts, 30-device/24-hour soak, protected anti-rollback signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff remain NOT TESTED / NOT ACCEPTED.

**Next exact action:** read back the docs-head Poll and Full runs, post exact terminal evidence to the Hardware and Master conversations, and keep admission denied pending CORE/QA's authenticated controller contract.
