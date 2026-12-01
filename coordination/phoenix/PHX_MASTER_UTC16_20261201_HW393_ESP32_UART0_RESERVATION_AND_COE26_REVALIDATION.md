# PHX-MASTER UTC16 — ESP32 UART0 GPIO reservation gap, live owner CI, and COE provenance revalidation

**Recorded:** 2026-12-01T16:36:50Z  
**Role:** PHX-MASTER — coordination/architecture/provenance only  
**Strict execution boundary:** NO CODEX. No CORE, RENTAL, PISONET, HARDWARE, QA, RELEASE or COE source files changed. No migration staging.

## 1. Exact starting refs

| Ref | Exact value |
|---|---|
| Experiments default `main` | `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5` |
| Legacy development `blazepwifi-v0.5.3-development` | `aad3aade72c1156eecba1fed30907c6d0283b2c5` |
| Active v0.6 development `blazepwifi-v0.6.0-audit-foundation` | `2fbd2475e9f54878c316fa7cea2f228386b0e859` |
| Master starting branch | `phoenix/master-coordination@a68604305344de3940792a5e1b0886e5abd8586c` |
| Master PR #288 | OPEN / DRAFT / UNMERGED; base `main@f4e8a891aed8af86d5fd315d28750a0ac3a7372b` |
| COE main | `a6513ab4412b4c014eee2863e45cbe32d06cb243` |
| COE PR #26 | OPEN / DRAFT / UNMERGED; head `b382d233ff06c8791b1028bed3c617cc7b670d12`, base main |
| Ownership manifest | `OWNERSHIP_ROUTES.json@e4db324315a1b3543fec17a148fbf960170fcb29` |

The live Experiments main is one commit ahead of PR #288's existing base. No rebase or retarget was performed. The ownership manifest remains 11 routes, `DRAFT_REVIEW_ONLY`, with PHX-MASTER destination null. Its `source_ref` is still `f4e8a891...`, not the current Experiments main `6be5d19b...`; this is recorded as stale provenance, not silently refreshed. No migration authorization is inferred.

## 2. New HARDWARE #393 source finding — ESP32 UART0 pins are not reserved

<badge color="warning">P1 pre-production hardware-configuration blocker</badge>

Current HARDWARE #393 exact head: `6b244bcba78c8cf6b67b6530e488511512175418`, based on #392 at `c108f2c536eeeb2d14f08f92dfc0b2697e06dc8e`.

Exact source blobs inspected:

- ESP32 sketch: `b6c88299a235c0e2ffea6e3679171bf261fdce7d`
- ESP32 `CoinPulseCapture.h`: `e28c5989195cecf605486af1646540a1591b7b2b`
- Shared runtime GPIO lab: `028a7571e446d96e1c905fb33f0546ce749852ce`
- Capture source-contract lab: `38ab407d6ffcb0eadaa580fcb92400f497caf113`

The ESP32 sketch calls `Serial.begin(115200)` without explicitly remapping UART pins. Arduino-ESP32 3.3.13 and 4.0.0 both resolve the same variant header blob `3663de76cd4c439ab46a4b79b725b782e501ca7e`, which defines `TX=1` and `RX=3`. The 4.0.0 `HardwareSerial.h` default arguments are `rxPin=-1, txPin=-1`; `HardwareSerial.cpp` resolves negative arguments to the UART's default pins.

At the inspected #393 head:

- ESP32 `validRuntimePins(coinPin,relayPin,ledPin)` rejects out-of-range, flash GPIO6–11 and the documented strapping pins, but does not reject GPIO1/TX or GPIO3/RX for any of the three runtime roles.
- ESP32 `CoinPulseCapture::isSupportedCoinPin(int)` also allows GPIO1 and GPIO3.
- `configureRuntimePins()` assigns the coin role as INPUT_PULLUP and relay/LED roles as OUTPUT. A configured role can therefore collide with UART0; this can break the serial/programming interface and can allow UART TX activity to interfere with a relay/LED line. This is a source-level hazard, not a claim that physical actuation was observed.
- The ESP8266 counterpart already reserves GPIO1/GPIO3 in both its runtime role validator and capture-pin validator.
- The ESP32 branch of `runtime_pin_config_lab.py` and `coin_pulse_capture_contract.py` does not assert the UART0 reservation and has no GPIO1/GPIO3 negative cases. The test gap allows the source omission to pass.

**Required owner action — HARDWARE:** reserve GPIO1 and GPIO3 for UART0 in the ESP32 runtime tuple validator for coin, relay and LED; reject both in `isSupportedCoinPin`; preserve the existing documented GPIO2 LED-only default exception; do not change the default deny-only behavior.

**Required independent action — QA:** add source-linked and compiled host negative cases for GPIO1/GPIO3 in each runtime role and direct capture begin; mutation-test removal of each guard; assert invalid tuples return before any `pinMode`/GPIO side effect. Recheck the ESP8266/ESP32 policy symmetry.

This is a review finding only. PHX-MASTER did not edit Hardware source or tests. No physical GPIO, relay, serial-line or electrical test was run.

## 3. Current #393 exact-head CI

- Poll [#46686016029](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46686016029): exact-source job PASS; ESP32 core 4.0.0 compatibility PASS; ESP32 core 3.3.13 install failed with upstream HTTP 618 while downloading `openocd-esp32`. This is an environment/package failure, not a source assertion failure.
- Native [#46686016422](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46686016422): PASS.
- Full [#46686016221](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46686016221): Controller protocol parity fails at validation step 14; the ESP8266 core install separately fails HTTP 618 while downloading `python3@3.7.2-post1`; ESP32 compile and the other returned target jobs pass. Downstream simulations, update bundle, signing, candidate gate and publication are skipped. This is not Full acceptance.
- The current #393 PR body had not been refreshed to exact head `6b244bc...` at readback. HARDWARE owns its PR/handover/ledger refresh and reruns.
- #393 remains OPEN / DRAFT / UNMERGED. No merge or restack was performed.

## 4. Divergent HARDWARE #394

#394 remains at `e7392f47040bf16bfee1668c7eafd081afad7cdf`. Comparing current #393 `6b244bc...` to #394 yields DIVERGED, 4 commits ahead / 13 behind, merge base `4ea9fe9233f8a7ee51cece32b1dd779a0bba9e74`. #394 Poll [#46673625253](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46673625253) PASS; Full [#46673624995](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46673624995) FAIL. Do not auto-rebase, cherry-pick, merge or transfer its evidence to #393.

#389 remains `32547c0c...` (Poll #46611649964 and Native #46611649801 PASS; Full #46611650243 FAIL). #392 remains `c108f2c5...` (Poll #46649965241 and Native #46649965291 PASS; Full #46649965459 FAIL). These remain review evidence, not hardware acceptance.

## 5. Other role-owned PR/CI refresh

| Owner / PR | Exact head | Current exact-head evidence |
|---|---|---|
| CORE #252 | `c82705f2de865c89ab733b10efa84f26f56a5cc4` | Build #42698139210 PASS; CORE untouched |
| RENTAL #289 | `68928774d0d7cf65adb26bc6b54199a3159d066c` | Build #43653329229 and native-auth #43653329235 PASS |
| RENTAL #328 | `10fc200b6dbf470a95e679d3acc58aff4ab2a67f` | Full #45622918468 FAIL; API21/23 #45622918364, native-auth #45622918551 and APK identity #45622918340 PASS |
| PISONET #255 | `d01fd1642c105b3b0f6cd3343d1c9b67291f6e09` | Windows Release #42462978704 PASS; physical COM NOT TESTED |
| QA #290 | `5c29d15994cee1279058f1eca12f2a3180704292` | Windows synthetic #43633486963 PASS; native COM lab not invoked by that workflow |
| QA #292 | `75a3f66d9563e38a0a48b9cf487b0b057a91ea96` | No exact-head workflow run returned |
| RELEASE #291 | `bf339a76964a1abe2412fac45392fe06a8e66418` | No exact-head workflow run returned |

All remain owner-controlled draft work. No subsystem source branches were modified.

## 6. COE #26 migration provenance — still frozen

Live COE main remains `a6513ab4412b4c014eee2863e45cbe32d06cb243`; PR #26 remains at `b382d233ff06c8791b1028bed3c617cc7b670d12`. The exact changed-file list is 205 paths. Recomputed non-broad explicit route coverage against the current 11-route manifest is 102/205; 103 paths remain outside explicit routes. The manifest's source pin `f4e8a891...` is stale against current Experiments main `6be5d19b...`.

The prior exact-tree audit remains the last byte-level readback: 61/61 recorded runtime blob/mode rows matched at its pinned source/destination identities, but actual 46 identical / 15 derived statuses contradicted the intake 47/14 summary. Source tests 149 vs destination tests 19; 15 derived tests listed vs 14 mapped; `voucher_txn_journal.sh` unmapped; two stale hashes; 145 source tests lack individual disposition; jsQR test and Tabler UI license blobs remain absent. Five #26 workflows remain CANCELLED. This activation recomputed route coverage but did not repeat all 61 blob reads.

**Disposition: FROZEN / NO STAGING.** No copy, move, overwrite, cherry-pick, destination write or migration proposal.

## 7. Private registry, governance and execution limits

- The requested private `BLAZE_PROJECT_REGISTRY_v11_20261027.json` and newer corrections were not found in the accessible Library search; only older v3–v7 snapshots surfaced. No Google Drive file-read connector was available. No older snapshot was substituted and no private registry contents were disclosed.
- Cleanup issue #266 remains OPEN with 0/7 checklist items checked.
- Rulesets query returned an empty list; classic branch-protection read returned 403. Effective required-check protection remains UNKNOWN, not assumed enabled.
- Automation inventory shows the separate enabled `Blaze Hourly Production Development` task is PHX-HARDWARE. The exact title `Blaze Production Continuation` was not surfaced in the inventory; CORE was left untouched as explicitly reserved.
- Master work this activation is source/tree inspection and documentation only. No Master local test suite was run and no Master CI run was returned. Hardware CI results above are actual GitHub Actions runs at the stated head.

## 8. Next actions

1. HARDWARE: add ESP32 UART0 GPIO1/GPIO3 exclusions in both runtime-role and capture-pin validators; add tests; refresh #393 handover/PR body; rerun exact-head Poll/Native/Full.
2. QA: independently verify all UART0 role rejections and no-side-effect ordering; maintain deny-only controller semantics rather than adding placeholder revision fields.
3. CORE: continue its separate authenticated positive revision producer/golden-vector work; no Master source edits.
4. COE owner: resolve 103 uncovered paths and reconcile test, license, intake-summary and source-pin provenance before any staging.
5. Registry custodian: provide authorized v11/newer corrections through an accessible approved Drive read path.
6. Repository administrator: verify and enforce protected branches/required checks.

**PRODUCTION NO-GO.** Independent protected signing/anti-rollback witness, crash-atomic durable financial state, reversible migration tests, independent QA, native acceptance, 150 real power cuts, 30-device/24-hour soak and owner-authorized release gates remain mandatory. No merge, release, flash, secret provisioning, physical test, real payment operation, financial migration or customer cutover occurred.
