# PHX-HARDWARE — GPIO guard continued-include line-ending regressions

**Role:** PHX-HARDWARE  
**Task ID:** Unassigned by MASTER; current assignment index has not registered PR #384  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**PR:** [#384](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/384) — OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-active-v06-output-guard-offsets-20261129-utc21`  
**Source/test commit:** `cf24f4052c1a7a743033eb58b399b0f5992d23c8`  
**Parent:** PR #383 at `47dd4c91a68a5184b9ba0daccb391a34965cd4dd`; upstream #382 remains deny-only.

## Proven coverage gap

The prior guard-offset correction exercised one LF continued include. The implementation explicitly removes both LF and CRLF preprocessor continuations, but the regression did not exercise CRLF or multiple continued includes before the guard block. Those cases shorten the logical source view by different amounts and are precisely where an un-mapped offset can select the wrong original bytes.

## Actual source/test change

Updated only:

`experiment/openwrt/BlazePwifi/esp8266/BlazePwifiVendo/output_enable_sequence_lab.py`

The regression now runs three fixture prefixes for each board:

1. One LF continued include.
2. One CRLF continued include.
3. Two mixed CRLF/LF continued includes.

For every fixture and each of `writeLogical`, `digitalWrite`, and `pinMode`, the test verifies:

- The extracted guard is the unique exact original-source block and retains its quoted `#error` diagnostic.
- The normalized match has masked the diagnostic and its offsets differ from the original-source offsets, so the fixture genuinely exercises the old failure mode.
- Slicing the original source with normalized offsets does not accidentally equal the real guard.
- Removing the exact original guard is rejected by the source contract.

That is 3 line-ending/continuation fixtures × 3 guards × 2 boards = **18 missing-guard failure injections**, plus the existing compiled included-header macro overrides.

## Exact-source CI

- Source/test commit: `cf24f4052c1a7a743033eb58b399b0f5992d23c8`.
- Poll run [#46316652789](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46316652789).
- Exact-source job `141514969101`: **PASS**.
- Logs explicitly report LF, CRLF, and mixed-multiple continuation checks for both ESP8266 and ESP32; 4/4 output-enable sequencing checks remain PASS; append-only ledger self-test 5/5 and prefix verification PASS.
- ESP32 Mbed TLS core 3.3.13 job `141514969271` and core 4.0.0 job `141514968846` were still in progress at the initial source checkpoint; no pass claim is made here.
- Pre-sync Full run [#46316652791](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46316652791) passed CI-0701 but stopped at the expected handover-freshness gate before this documentation sync. It is superseded.

## Documentation correction

The first docs commit `fba8567f6766ebb996be24ca85b246d17730e170` temporarily wrote an empty `CHANGE_LEDGER.md` because the oversized `fetch_file` response returned empty content. This corrective commit restores the exact prior blob `7aae93274d50eb2d3e0db342d7d14c48fcde17ce` (1,112,472 bytes), verifies it is the exact prefix, and appends the UTC22 entry only. The intermediate commit remains unmerged; no history rewrite or force-push was used.

## Ownership and safety

- PHX-HARDWARE owns this host-lab validator and its fixtures.
- PHX-MASTER owns `ROLE_ASSIGNMENTS.md` and `INTEGRATION_MATRIX.md`; Hardware requested registration of #384 and did not edit Master-owned files.
- PHX-CORE owns the authenticated/versioned controller producer and event contract.
- PHX-QA owns semantic parity assertions. Hardware did not add a decoy `config_revision` field or weaken QA checks.
- Protected PRs #239, #254 and #283 remain separate OPEN / DRAFT / UNMERGED work.
- PR #382 remains deny-only; #383 remains the parent output-preload review child.
- No coin/relay admission, controller API, pending journal, finance, replay, signer, witness, migration, COE destination, physical flash, device reset, live money, release tag, merge or deployment occurred.

P0 #177 poll-before-first-sample remains OPEN / NOT ACCEPTED. Physical GPIO/relay/coin/electrical behavior, 150 power cuts and 30-device/24-hour soak remain **NOT TESTED**. Protected signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff remain **NOT ACCEPTED**. **PRODUCTION NO-GO.**

## Next exact action

Complete exact-head Poll/Mbed/Full reruns on the synchronized documentation head. Keep the P0 coin path denied until PHX-CORE publishes the approved event/receipt contract and PHX-QA independently reviews it. MASTER must register PR #384 in its own assignment/integration files.


## Final synchronized docs-head CI — 2026-11-29 UTC22

**Docs head at terminal read:** `3aa6cf4dbd87b80b4deb1bed6d90f2c21623c500`  
**Source/test SHA:** `cf24f4052c1a7a743033eb58b399b0f5992d23c8`

- Poll [#46317026722](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46317026722): exact-source `141516148293` PASS; Mbed TLS 3.3.13 `141516148545` PASS; core 4.0.0 `141516148581` PASS.
- Full [#46317026769](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46317026769): CI-0701 `141516226711` PASS; HND-0700 and CI-0701 PASS; validate `141516299936` FAILS at QA-owned `tests/controllers.sh` / controller protocol parity. All 14/14 target/platform jobs PASS; downstream update/simulation/signing/publication stages are SKIPPED.
- Candidate sketches lack `config_revision`, while current main has one in each. CORE owns the authenticated/versioned producer contract; QA owns semantic parity. No decoy field or weakened assertion was introduced.
- Poll logs confirm LF, CRLF and mixed-multiple continuation fixtures on both boards, 18 missing-guard failure injections, output-enable 4/4, bounded-process timeout injections, PSA SHA-256 failure injections, and append-only ledger verification.
- Ledger recovery: docs commit `fba8567f6766ebb996be24ca85b246d17730e170` temporarily wrote an empty ledger due an oversized fetch response. Corrective commit `3aa6cf4dbd87b80b4deb1bed6d90f2c21623c500` restored the exact parent blob and appended the UTC22 record only. The intermediate commit remains unmerged.
