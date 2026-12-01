# PHX-MASTER UTC15 — #393 pin-guard oracle mismatch, cleanup-child divergence, and COE #26 revalidation

**Recorded:** 2026-12-01T15:40Z  
**Role:** PHX-MASTER — coordination, architecture contracts, integration provenance  
**Repository:** BlazeDevStudio/BlazingSystems-Experiments  
**Branch:** phoenix/master-coordination  
**Starting HEAD:** 35289bef3ae60ebb7b355547ecae138916753dba  
**Disposition:** coordination-only update; PR #288 remains draft/unmerged; COE #26 remains frozen; PRODUCTION NO-GO.

## 1. Live refs and authority

| Ref | Exact live value |
|---|---|
| Experiments default branch | main@6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5 |
| Legacy development | blazepwifi-v0.5.3-development@aad3aade72c1156eecba1fed30907c6d0283b2c5 |
| Active v0.6 development | blazepwifi-v0.6.0-audit-foundation@2fbd2475e9f54878c316fa7cea2f228386b0e859 |
| Master starting branch | phoenix/master-coordination@35289bef3ae60ebb7b355547ecae138916753dba |
| COE main | a6513ab4412b4c014eee2863e45cbe32d06cb243 |
| COE integration PR #26 | b382d233ff06c8791b1028bed3c617cc7b670d12 |
| Ownership manifest | OWNERSHIP_ROUTES.json blob e4db324315a1b3543fec17a148fbf960170fcb29; 11 routes; DRAFT_REVIEW_ONLY; PHX-MASTER target null |

PR [#288](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/288) was OPEN / DRAFT / UNMERGED at starting HEAD 35289bef3ae60ebb7b355547ecae138916753dba, base main@f4e8a891aed8af86d5fd315d28750a0ac3a7372b. Live main is 6be5d19b..., one commit ahead of the PR base. No rebase or retarget was performed. Existing PR paths were verified as coordination/phoenix-only before this change.

## 2. HARDWARE #393 — exact-head pin guard and test-oracle failure

PR [#393](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/393) is OPEN / DRAFT / UNMERGED at exact head `2eb05f4f6fd782a8d835685e271eff74fc0ac582`, based on #392@c108f2c536eeeb2d14f08f92dfc0b2697e06dc8e.

### Source inspection

The latest source now contains the intended pre-narrowing guard path:

- Both board portal handlers parse raw decimal GPIO strings into signed `int` locals and validate the complete role tuple before persistence.
- The ESP32 save handler checks `validRuntimePins(coinPin,relayPin,ledPin)`, returns HTTP 400 on invalid roles, then performs `verifyWifi(...)`, then persists with `saveConfig(candidate)`.
- Both setup paths validate stored pin tuples before `configureRuntimePins`; the runtime configurator validates before GPIO writer/pinMode effects.
- ESP32 `CoinPulseCapture.begin` checks the board-supported range and reserved pins before `digitalPinToInterrupt`.
- ESP8266 source-contract and mutation checks completed before the ESP32 assertion failed.

### Exact CI

| Workflow | Run | Result |
|---|---:|---|
| Poll | [#46678620061](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46678620061) | FAIL at exact-source step 10 |
| Native synthetic journal | [#46678620203](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46678620203) | PASS |
| Full | [#46678620218](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46678620218) | FAIL at mandatory handover freshness step 3; ESP32 core install also failed |

Poll job `142753406488` passed the capture checks and the ESP8266 runtime-pin contract. The ESP32 runtime-pin assertion then failed in `runtime_pin_config_lab.py:137`:

```python
persist = max(save_block.find("saveCfg()"), save_block.find("saveConfig()"))
require(0 <= role_guard < invalid_response < invalid_return < wifi_verify < persist, ...)
```

The actual ESP32 source calls `saveConfig(candidate)`, not the zero-argument spelling `saveConfig()`. Both searched strings therefore return -1 and the ordering assertion fails even though the source order is role validation → HTTP 400 + return → Wi-Fi verification → `saveConfig(candidate)`. This is a **test-harness false negative**, not evidence that the ESP32 portal guard is ordered after persistence.

Full validation job `142753747148` failed the mandatory handover freshness gate at step 3, so downstream validation (including Controller protocol parity) was skipped. ESP32 install job `142753747183` failed while downloading `esp32:openocd-esp32` with HTTP 618; the ESP32 compile step was skipped. Do not claim an ESP32 compile or a complete target matrix at this head.

**Owner action:** HARDWARE fixes its own test oracle to recognize the actual `saveConfig(candidate)` call (or parse the call expression/argument list), adds a regression that protects the order, updates its own handover/ledger/PR body after the source/test change, then reruns exact-head Poll, Native and Full. MASTER does not edit Hardware source or test files.

## 3. HARDWARE #394 — cleanup child is divergent from current #393

PR [#394](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/394) is OPEN / DRAFT / UNMERGED at `e7392f47040bf16bfee1668c7eafd081afad7cdf`. Its base SHA is #393's former head `4ea9fe9233f8a7ee51cece32b1dd779a0bba9e74`.

GitHub compare current #393 `2eb05f4f...` to #394 `e7392f4...` reports **diverged**, 4 commits ahead / 5 behind, merge base `4ea9fe9233f8a7ee51cece32b1dd779a0bba9e74`. #394 is a behavior-preserving test/module cleanup candidate, not a child based on the current #393 head. Do not auto-rebase, cherry-pick, merge or treat its CI as current #393 evidence.

- Poll [#46673625253](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46673625253): 3/3 PASS.
- Full [#46673624995](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46673624995): terminal FAIL at QA-owned Controller protocol parity step 14 after handover freshness and 14/14 target/platform jobs passed; downstream simulation/sign/release/publication stages skipped.
- Native synthetic journal: not triggered by this cleanup path set.

HARDWARE owns any restack decision and exact-head reruns. QA owns the deny-only semantic parity contract. No Master source change to either Hardware PR.

## 4. Other owner heads and CI re-read

| Role / PR | Exact head | Exact-head evidence |
|---|---|---|
| CORE #252 | c82705f2de865c89ab733b10efa84f26f56a5cc4 | Build #42698139210 PASS; CORE source untouched |
| RENTAL #289 | 68928774d0d7cf65adb26bc6b54199a3159d066c | Build #43653329229 + native-auth #43653329235 PASS |
| RENTAL #328 | 10fc200b6dbf470a95e679d3acc58aff4ab2a67f | Full #45622918468 FAIL; API21/23 #45622918364, native-auth #45622918551 and APK identity #45622918340 PASS |
| PISONET #255 | d01fd1642c105b3b0f6cd3343d1c9b67291f6e09 | Windows Release #42462978704 PASS; physical COM adapter NOT TESTED |
| HARDWARE #389 | 32547c0ca8d5d64894df95423edcbd19878528f6 | Poll #46611649964 + Native #46611649801 PASS; Full #46611650243 FAIL |
| HARDWARE #390 | ede0ae2bdfc44197f193a14d875d7beac179cfa3 | Native #46587190311 PASS; Poll #46587190341 + Full #46587190287 FAIL |
| HARDWARE #392 | c108f2c536eeeb2d14f08f92dfc0b2697e06dc8e | Poll #46649965241 PASS 3/3; Native #46649965291 PASS; Full #46649965459 FAIL at Controller parity |
| HARDWARE #357 | 963c37135797e0d570ef910596c098bb9d902779 | Poll #46067421658 + Mbed #46067421664 PASS; Native #46067421738 + Full #46067421812 FAIL |
| HARDWARE #358 | fc8b429b9c73a6fee0b0732f6d82b2c5c550e75c | Relay #46001496577 + Quarantine #46001496578 PASS; Full #46001496571 FAIL |
| HARDWARE #352 | 2fa3b7db1161ddb531ed94bcf60617947fa1a7bd | ESP32/ESP8266 compile, quarantine and relay focused runs PASS; Full #45745420916 FAIL |
| HARDWARE #393 | 2eb05f4f6fd782a8d835685e271eff74fc0ac582 | Poll #46678620061 FAIL (test oracle); Native #46678620203 PASS; Full #46678620218 FAIL freshness / ESP32 HTTP 618 |
| HARDWARE #394 | e7392f47040bf16bfee1668c7eafd081afad7cdf | Poll #46673625253 PASS 3/3; Full #46673624995 FAIL Controller parity; stale/diverged base |
| QA #290 | 5c29d15994cee1279058f1eca12f2a3180704292 | Synthetic #43633486963 PASS; workflow does not execute the new native COM lab |
| QA #292 | 75a3f66d9563e38a0a48b9cf487b0b057a91ea96 | No exact-head workflow run returned |
| RELEASE #291 | bf339a76964a1abe2412fac45392fe06a8e66418 | No exact-head workflow run returned |

#357/#358/#352 remain separate reference branches; the #389 → #392 → #393 review lineage remains a review spine only, not a production stack. CORE, RENTAL, PISONET, HARDWARE, QA and RELEASE retain all source ownership.

## 5. COE #26 and registry revalidation

COE main remains `a6513ab4412b4c014eee2863e45cbe32d06cb243`; integration PR #26 remains OPEN / DRAFT / FROZEN at `b382d233ff06c8791b1028bed3c617cc7b670d12`, with five exact-head workflows CANCELLED: #43096752563, #43096752800, #43096752557, #43096752609 and #43096752632.

- 205 candidate paths; 102 explicit non-broad route matches; 103 uncovered.
- 61/61 recorded runtime source/destination blob and Git-mode rows match; actual row statuses 46 identical / 15 derived conflict with the 47/14 intake summary.
- 149 source tests / 19 destination tests; 15 derived tests listed / 14 mapped; `voucher_txn_journal.sh` unmapped; two stale hashes; 145/149 source tests lack individual disposition.
- jsQR test and Tabler UI license blobs remain absent at destination. No staging or destination write is authorized.

The private Drive `BLAZE_PROJECT_REGISTRY_v11_20261027.json` and newer corrections remain **NOT_RECOVERED**. Library search surfaced older v3–v7 snapshots and a 2026-11-09 checkpoint that merely references v11; none is a substitute. The connected tools expose no Google Drive file-read action. No private registry content or identifiers were published.

The cleanup-first issue [#266](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/issues/266) remains OPEN / 0-of-7.

## 6. Governance, execution and next actions

- The automation inventory shows enabled `Phoenix Master Hourly Development` and a separate `Blaze Hourly Production Development`. The exact title `Blaze Production Continuation` was not present in the inventory. No other automation was invoked or modified; CORE source remained untouched.
- The Master-owned verifier/test suite was not executed locally in this run; no authenticated local checkout is available. The reported test results above are GitHub Actions results on their exact stated heads.
- No firmware flash, GPIO electrical test, real payment operation, financial migration, secret provisioning, merge, release, signing or customer cutover occurred.

### Next exact owner actions

1. HARDWARE correct the #393 ESP32 persistence-call matcher, refresh its own handover/ledger/PR, and rerun exact-head Poll/Native/Full.
2. HARDWARE decides whether #394 remains a separate cleanup reference or is restacked; MASTER does not rebase it.
3. QA independently reviews pre-narrowing/no-side-effect cases and replaces the deny-only lexical parity assertion with a source-linked semantic contract.
4. COE integration owner maps/excludes all 103 uncovered paths and resolves test identity, hash, licensing and source-pin discrepancies before proposing staging.
5. Registry custodian provides authorized v11 and newer corrections; repository administrator addresses cleanup #266 and verifies branch protection.

**Final disposition:** PR #288 OPEN / DRAFT / UNMERGED; COE #26 FROZEN / NO STAGING; physical GPIO, 150 power cuts and 30-device/24-hour soak NOT TESTED; protected signer/anti-rollback witness, crash-atomic durable state, reversible migration and independent QA not accepted. **PRODUCTION NO-GO.**
