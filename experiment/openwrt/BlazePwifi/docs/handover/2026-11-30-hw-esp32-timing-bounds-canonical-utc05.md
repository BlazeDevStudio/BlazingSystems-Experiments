# PHX-HARDWARE UTC05 — canonical ESP32 timing-bounds lineage refresh

**Updated:** 2026-11-30T05:27:09.360Z
**Role:** PHX-HARDWARE
**Task ID:** null — Master did not assign a task ID
**Repository:** BlazeDevStudio/BlazingSystems-Experiments
**Draft PR:** https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/386
**Branch:** phoenix/hw-active-v06-output-guard-offsets-20261130-utc05-timing-bounds-canonical
**Source/test commit:** 7209443a35783e5a573a2e457e5181885a6ca545
**Current parent:** #384 at b0a4be5b68e4ed2c612e4435a550c70b2b088536

## Canonical lineage decision

Selected the more complete #385 implementation and ported it onto the current #384 head as a new child PR. The original #385 branch remains OPEN/DRAFT/UNMERGED at 30b4684c003b2329539af6731a0bc9a3154f7a0b and is still based on stale #384@f47d95e3855586a0350b1e7b4ef8c8755719c92d. Older #299 remains OPEN/DRAFT/UNMERGED at 7e57ffdb3fc647beee484003922cf326b0016b4a.

#385 was selected over #299 because it includes both persisted Preferences clamping and strict setup-portal decimal validation, with source-linked boundary, overflow, null-pointer and malformed-input tests. #299 is the narrower NVS-only variant and also modifies QA-owned tests/controllers.sh; that QA file was not ported. Neither historical branch was rewritten or force-pushed.

PR #386 is the refreshed canonical child of #384's live head b0a4be5b68e4ed2c612e4435a550c70b2b088536. This preserves the newer #384 host-lab changes without retargeting a stale, divergent branch.

## Source changes

- ESP32 Preferences uint32 values are clamped before narrowing to uint16: debounce 1..2000 ms; pulse group 10..10000 ms.
- Setup-portal timing inputs must be nonempty whole decimal values within those ranges. The parser rejects null pointers, signs, whitespace, suffixes, fractions, uint32 overflow and invalid ranges.
- Invalid timing inputs return HTTP 400 before Wi-Fi verification, configuration mutation or persistence.
- Added source-linked C++ host-lab coverage for 12 persisted timing boundary/overflow cases and strict portal parser cases, plus mutation/failure injection.
- Added the lab to the exact-source Poll workflow and documented the policy in esp32/README.md.
- No ESP8266 sketch, shared controller/API contract, QA-owned source, journal/finance, signer/witness, migration or CoinOperatedEcosystem destination changed.

## Exact-SHA evidence

**Source/test SHA:** 7209443a35783e5a573a2e457e5181885a6ca545

- PR Poll [#46358779491](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46358779491): exact-source job 141648942133 PASS; ESP32 PSA 3.3.13 job 141648941173 PASS; ESP32 PSA 4.0.0 job 141648941392 PASS — 3/3.
- Push Poll [#46358719038](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46358719038): exact-source job 141648752613 PASS; PSA 3.3.13 job 141648752526 PASS; PSA 4.0.0 job 141648752262 PASS — 3/3.
- Native synthetic journal [#46358779509](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46358779509), job 141648941510 PASS.
- Exact-source log markers include ESP32_TIMING_BOUNDS_PASS 12 boundary/overflow cases, ESP32_TIMING_FORM_PARSER_PASS, and rejected direct-narrowing, range/default-policy, upper/lower clamp, non-decimal, uint32-overflow, null-pointer and form-minimum mutations.

## Full integration result

Pre-documentation Full [#46358779486](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46358779486) stopped at the mandatory HND-0700 freshness gate: validate job 141649031010 FAILURE before controller parity or later validation steps ran. This is expected for the source-only commit before handover synchronization; it is not a controller-parity result.

All 14 target/platform build jobs in that run passed: ESP32 141649031051; ESP8266 141649031096; Android 141649031075; Orange Pi PC 141649031083; Orange Pi One 141649031095; Orange Pi PC Plus 141649031116; Orange Pi Zero 3 141649031117; Orange Pi Zero 2 141649031125; x86_64 141649031140; Ruijie 141649031147; Orange Pi Zero 141649031152; Orange Pi One Plus 141649031157; Orange Pi Zero 2W 141649031184; Orange Pi PC2 141649031224. CI-0701 job 141648941512 passed. Update bundle, simulations, candidate gate, signing and publication stages were skipped because validation stopped at HND-0700.

A documentation-synchronized Full run is required next. The existing controller config_revision parity mismatch remains a known CORE/QA boundary from the parent stack, but this pre-sync run did not reach that assertion.

## Safety and acceptance

- Source-linked parser and persisted timing bounds: CI VERIFIED.
- Actual ESP32 Preferences/NVS corruption recovery and physical coin-pulse timing: NOT TESTED.
- Poll-before-first-sample P0 #177 remains unresolved; this timing-bounds change does not fix pulse loss or authorize intake.
- Coin and relay admission remain DENIED.
- Electrical pulse/recovery, 150 power cuts, 30-device/24-hour soak, protected anti-rollback signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff remain NOT TESTED / NOT ACCEPTED.
- No flashing, reset, live money, production migration, merge, release tag or deployment.

## Next exact action

Run and inspect the docs-synchronized Full on PR #386. MASTER must refresh ROLE_ASSIGNMENTS/INTEGRATION_MATRIX to #386 and mark #385/#299 as historical alternatives; CORE/QA must still resolve the authenticated controller contract and config_revision semantics. Keep coin/relay admission denied.

## UTC05 host-lab ordering regression — additional Hardware work

**Current source/test SHA:** `29ef13513919188ce1595a2290b82d0923957f9d`

The first timing-form validator located only the first `parseBoundedTimingMs` occurrence. A valid source mutation could remove pulse-group validation from the pre-Wi-Fi condition, add a comment containing the expected call before `verifyWifi`, and move the actual pulse-group parser after Wi-Fi verification. The validator accepted this mutation.

### Test-first evidence

- RED commit: `2c3c9eb5cb5405ba1c3942ebcf25263184187f63`.
- PR Poll [#46362332905](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46362332905), exact-source job `141660059740`: **expected FAILURE** — `PULSE_GROUP_VALIDATION_AFTER_WIFI mutation was not rejected`.
- Initial lexical-mask implementation commit `d8842561c7d044afb72519a4e33b15cea80ac0d6` had an over-escaped raw-regex pattern; exact-source job `141660642833` failed with Python `re.error: missing ), unterminated subpattern`. This was corrected in the final source/test commit below.

### Final correction

The validator now:
- locates exactly one setup POST handler in `mask_non_code(setup_portal)`;
- locates each exact debounce and pulse-group parser call in masked executable code, exactly once;
- requires both calls to precede `verifyWifi`, and requires verification before configuration mutation and persistence;
- checks the invalid-input HTTP 400/return path before verification.

The regression includes a comment decoy before `verifyWifi` and the actual pulse-group parser after it. The corrected validator rejects it.

### Exact-head evidence

- Final source/test commit: `29ef13513919188ce1595a2290b82d0923957f9d`.
- PR Poll [#46362576616](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46362576616): exact-source `141660838719`, PSA 3.3.13 `141660839018`, PSA 4.0.0 `141660839000` — **3/3 PASS**.
- Push Poll [#46362571576](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46362571576): exact-source `141660822781`, PSA 3.3.13 `141660823008`, PSA 4.0.0 `141660823091` — **3/3 PASS**.
- Native synthetic journal [#46362576547](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46362576547), job `141660891396`: PASS.
- Full [#46362576698](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46362576698), validate job `141660922614`: HND-0700 freshness failure because the run started before this documentation update. No controller-parity conclusion is drawn from that run.

This additional activation changed only the host-lab validator and its regression. The ESP32 firmware timing clamp/parser remains the earlier #386 implementation. No ESP8266 source, shared controller API, QA-owned file, financial journal, signer/witness, migration or COE destination changed.

**Status:** host-lab parser ordering and both ESP32 PSA compatibility builds CI VERIFIED; physical NVS and electrical acceptance NOT TESTED; coin/relay admission DENIED; production NO-GO.


## Docs-synchronized Full result

At the pre-evidence-refresh docs head `dc42ca0c0738713e9ae34c932ac1e78a62eabc0f`, Full [#46363113521](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46363113521) completed:

- CI-0701 / docs sync job `141662553129`: PASS.
- Validate job `141662618543`: FAIL at QA-owned Controller protocol parity, after `tests/controllers.sh:21`.
- All 14/14 target/platform jobs PASS: ESP8266 `141662618523`; Android `141662618554`; ESP32 `141662618600`; Orange Pi PC `141662618615`; Zero `141662618626`; PC Plus `141662618636`; One Plus `141662618638`; Ruijie `141662618639`; One `141662618646`; Zero 3 `141662618667`; PC2 `141662618680`; x86_64 `141662618688`; Zero 2W `141662618697`; Zero 2 `141662618723`.
- Update-bundle, browser/ESP/x86/Orange Pi/Ruijie simulations, candidate gate, signing handoff and release/pre-release publication were skipped after validation failed.

The parity failure is independently reproducible from the exact source: QA's `tests/controllers.sh:21` requires `config_revision`; candidate ESP8266 and ESP32 sketches contain zero occurrences, while current main has one in each. CORE must define the authenticated producer/consumer semantics; QA owns the independent assertion. Hardware did not add a placeholder field or alter QA-owned tests.

The docs-synchronized Full confirms target compilation, not controller-contract integration or production readiness.
