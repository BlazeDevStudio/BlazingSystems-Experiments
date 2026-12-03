# PHX-MASTER UTC14 — HARDWARE #393 pin-width decision and route-verifier repair

**Recorded:** 2026-12-01T14:34:19Z  
**Role:** PHX-MASTER — coordination, architecture contracts, integration provenance  
**Repository:** BlazeDevStudio/BlazingSystems-Experiments  
**Branch:** phoenix/master-coordination  
**Starting HEAD:** 09597c6c3ce7e7cf496368eb20cbbc0afed24e03  
**Disposition:** coordination change only; PR #288 remains draft/unmerged; COE #26 remains frozen; PRODUCTION NO-GO.

## 1. Live refs and authority

| Ref | Exact SHA / state |
|---|---|
| Experiments main | `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5` |
| Legacy development | `aad3aade72c1156eecba1fed30907c6d0283b2c5` |
| Active v0.6 development | `2fbd2475e9f54878c316fa7cea2f228386b0e859` |
| Master branch before this commit | `09597c6c3ce7e7cf496368eb20cbbc0afed24e03` |
| COE main | `a6513ab4412b4c014eee2863e45cbe32d06cb243` |
| COE PR #26 head | `b382d233ff06c8791b1028bed3c617cc7b670d12` |
| Routing manifest blob | `e4db324315a1b3543fec17a148fbf960170fcb29` — 11 routes, DRAFT_REVIEW_ONLY |

PR #288 remains OPEN / DRAFT / UNMERGED, base `main@f4e8a891aed8af86d5fd315d28750a0ac3a7372b`. Live main is `6be5d19b...`; the base is behind and was not rebased or retargeted. All Master PR paths remain under `coordination/phoenix/`.

The manifest keeps PHX-MASTER target null. Route coverage is not migration authorization.

## 2. Canonical first-pulse review spine — MASTER decision

**Canonical review lineage for the current first-pulse capture/attachment work:** HARDWARE PR **#389 → #392 → #393**.

This is a review spine only, not a selected production firmware stack, merge approval, or release candidate. #392 is based on the current #389 head; #393 is based on #392. Keep this ancestry for the next bounded Hardware correction.

PRs **#357**, **#358**, and **#352** remain separate Hardware evidence branches on older parent lineages. They are reference material for board-specific pin rules/toolchain constraints, not branches to cherry-pick or rebase automatically. Their current exact heads and CI are recorded below. No Hardware branch was changed by MASTER.

### Current HARDWARE evidence

| PR | Exact current head | Exact-head Actions |
|---|---|---|
| #389 | `32547c0ca8d5d64894df95423edcbd19878528f6` | [Poll #46611649964](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46611649964) PASS; [Native #46611649801](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46611649801) PASS; [Build #46611650243](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46611650243) FAIL |
| #390 | `ede0ae2bdfc44197f193a14d875d7beac179cfa3` | [Native #46587190311](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46587190311) PASS; [Poll #46587190341](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46587190341) FAIL; [Build #46587190287](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46587190287) FAIL |
| #392 | `c108f2c536eeeb2d14f08f92dfc0b2697e06dc8e` | [Poll #46649965241](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46649965241) PASS 3/3; [Native #46649965291](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46649965291) PASS; [Build #46649965459](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46649965459) FAIL at controller parity |
| #393 | `4ea9fe9233f8a7ee51cece32b1dd779a0bba9e74` (docs HEAD; source/test `f5a7943040d7142d20e323979fb516c207968e13`) | [Poll #46667038106](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46667038106) PASS 3/3; [Native #46667037394](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46667037394) PASS; [Full #46667037418](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46667037418) terminal FAIL at Controller protocol parity, validation step 14. Handover freshness passed; 14/14 target/platform jobs passed; update/simulation/sign/release stages skipped. |
| #357 | `963c37135797e0d570ef910596c098bb9d902779` | [Poll #46067421658](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46067421658) PASS; [Mbed TLS #46067421664](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46067421664) PASS; [Native #46067421738](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46067421738) FAIL; [Build #46067421812](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46067421812) FAIL |
| #358 | `fc8b429b9c73a6fee0b0732f6d82b2c5c550e75c` | [Relay #46001496577](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46001496577) PASS; [Quarantine #46001496578](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46001496578) PASS; [Build #46001496571](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46001496571) FAIL |
| #352 | `2fa3b7db1161ddb531ed94bcf60617947fa1a7bd` | [ESP32 compile #45745420963](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45745420963), [quarantine #45745420973](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45745420973), [relay #45745420891](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45745420891), [ESP8266 compile #45745420983](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45745420983) PASS; [Build #45745420916](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45745420916) FAIL |

## 3. #393 pin-width defect — source-grounded

At current #393 source blobs:

- ESP8266 sketch: `ea2b30579fb26086c5a9ce0182933f3f66b966a7`
- ESP32 sketch: `44632fa8c978e47ed6a72fac5b7adc4be07429d9`
- Shared capture header: `41af755ee36028ac23dd83bddaada12fb6d868f3`

The header's `CoinPulseCapture.begin(int pin, ...)` rejects negative pins, null handlers and negative interrupt mappings, but does not reject `pin > UINT8_MAX` or enforce a board-specific maximum before `digitalPinToInterrupt(pin)`. ESP32 core 4.0.0 maps through a cast in the macro but returns the original value; `attachInterrupt` takes a `uint8_t` pin argument, so a value such as 256 can narrow to GPIO0. References: [ESP32 Arduino.h](https://github.com/espressif/arduino-esp32/blob/4.0.0/cores/esp32/Arduino.h#L147) and [esp32-hal-gpio.h](https://github.com/espressif/arduino-esp32/blob/4.0.0/cores/esp32/esp32-hal-gpio.h#L78).

The ESP8266 sketch stores coin/LED/relay pins in `uint8_t` fields and assigns `web.arg("coin").toInt()` directly into `cfg.coinPin`. Thus 256 can wrap to 0 before validation. The #393 setup then calls `configureRuntimePins()` (including `pinMode`) before `CoinPulseCapture.begin()`; the current #393 branch has no `validRuntimePins`/raw-input guard in that path. The #393 issue handover explicitly records that the pin=256 failure injection was NOT RUN.

Existing reference policy:
- #357 contains board-specific `validRuntimePins(int,...)` checks before candidate persistence: ESP8266 range/flash/strap/coin-input-pull-up/role-collision rules; ESP32 range/flash/strap/role-collision rules.
- #358 contains ESP8266 `runtimePinsSafe`, INPUT_PULLUP capability, UART0 GPIO1/3 reservation, and boot-strap GPIO0/2/15 restrictions.
These branches have different bases and their own CI failures. They are not automatically safe to merge into #393.

**MASTER decision:** HARDWARE must consolidate the reviewed board-role rules into the #393 lineage, validate signed/raw integer values before any narrowing, before persistence, and before `configureRuntimePins`/pinMode/interrupt mapping. `CoinPulseCapture.begin` must also reject values outside the supported integer/pin domain before calling `digitalPinToInterrupt`. Invalid configuration must keep outputs denied, attach no new ISR, and preserve unresolved queued/pending evidence. QA must independently test negative, out-of-range, 255/256, integer-overflow, strap/UART/flash, role-collision and board-capability cases on both targets. Preserve the existing default pin tuples. Because `attachInterrupt` returns void, host precondition tests do not prove electrical attachment or physical acceptance.

## 4. Controller parity correction — deny-only candidate, not a missing CORE field

Exact source counts:
- Current main ESP8266/ESP32 blobs `bfb94920eb0a189ca01d52e5443954fa133f5423` / `117c6e937e8f12f3890ace2ae23b3a23ff1c3df0`: one `config_revision` each.
- Active v0.6 development blobs `12c4bb82b6fddafe813674a0b5f692c1d3634073` / `29f1125d52ff474a0d028ad41f7af201be1f0f9d`: one each.
- #393 deny-only candidate blobs above: zero each.

Both #393 candidate sketches implement `applyRemoteConfig` as an inert deny-only stub (`(void)response; denyRemoteControl();`). QA's current `tests/controllers.sh` blob `53a7af25fdee9a650e10e870c4204e0fb43239c6` requires the literal token at line 21 with `grep -q`. The #393 Full failure is therefore a lexical assertion mismatch against the intentionally deny-only candidate, not evidence that CORE omitted a field from this candidate.

**Ownership correction:** QA owns replacing the lexical assertion with a source-linked deny-only candidate contract. Do not add a dummy `config_revision`, weaken the fail-closed assertion, or enable remote configuration. CORE's authenticated positive revision semantics/golden vectors remain a separate future interface requirement before any positive remote admission.

## 5. Master-owned route verifier defect reproduced and fixed

The current committed `verify_ownership_route_coverage.py` blob `66d8fddf1084e6f5cf04fa8639d7dc5849c803b2` contains a malformed expression at the `manifest_status` field: `manifest.get("status),`. Exact-source `py_compile` reproduced a SyntaxError at line 42. The earlier UTC13 claim of 9/9 and py_compile PASS was not reproducible against this exact blob.

This commit fixes the missing quote and adds a regression asserting that `manifest_status` is returned. Local verification on the exact source text plus the corrected file:
- Current source py_compile: FAIL as expected (reproduced).
- Corrected py_compile: PASS.
- Route verifier unit tests: **10/10 PASS**.
- Existing read-only behavior retained: `migration_authorized=false`; no copy/move/stage operation exists.

## 6. COE #26 — revalidated, still frozen

COE main remains `a6513ab4412b4c014eee2863e45cbe32d06cb243`; PR #26 remains OPEN / DRAFT / UNMERGED at `b382d233ff06c8791b1028bed3c617cc7b670d12`, base main. The five exact-head workflows remain CANCELLED: #43096752563, #43096752800, #43096752557, #43096752609, #43096752632.

- 205 changed paths; 102 explicit non-broad route matches; 103 uncovered.
- Runtime provenance 61/61 recorded source/destination blob and mode matches.
- Actual row statuses 46 identical / 15 derived conflict with intake summary 47 / 14.
- 149 source tests / 19 destination tests; 15 derived listed / 14 map rows; `voucher_txn_journal.sh` unmapped; two stale hashes; 145/149 source tests lack individual disposition.
- jsQR test license and Tabler UI license blobs absent; QRCode and TailAdmin license/notice blobs exist at runtime paths. Source root NOTICE is not present at the pinned source tree.
- Intake source pin remains 1,854 ahead / 22 behind manifest source_ref and 1,854 ahead / 23 behind live main.
- Intake admission, release authorization, hardware-tested and Full-CI-tested flags remain false.

No COE destination file was copied, moved, overwritten, cherry-picked or staged. No migration proposal is authorized.

## 7. Other role CI and ownership

| Role / PR | Exact head | Evidence |
|---|---|---|
| CORE #252 | `c82705f2de865c89ab733b10efa84f26f56a5cc4` | [Build #42698139210](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/42698139210) PASS |
| RENTAL #289 | `68928774d0d7cf65adb26bc6b54199a3159d066c` | [Build #43653329229](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43653329229) + [native-auth #43653329235](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43653329235) PASS |
| RENTAL #328 | `10fc200b6dbf470a95e679d3acc58aff4ab2a67f` | [Full #45622918468](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918468) FAIL; API21/23, native-auth and APK identity focused runs PASS |
| PISONET #255 | `d01fd1642c105b3b0f6cd3343d1c9b67291f6e09` | [Windows Release #42462978704](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/42462978704) PASS |
| QA #290 | `5c29d15994cee1279058f1eca12f2a3180704292` | [Synthetic #43633486963](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43633486963) PASS |
| QA #292 | `75a3f66d9563e38a0a48b9cf487b0b057a91ea96` | No exact-head Actions run returned |
| RELEASE #291 | `bf339a76964a1abe2412fac45392fe06a8e66418` | No exact-head Actions run returned |

CORE, RENTAL, PISONET, HARDWARE, QA and RELEASE source branches were not modified.

## 8. Governance, tools and next owner actions

- Control plane #172 remains OPEN; this run will post one UTC14 BLAZE-COMMS/1 checkpoint. Cleanup #266 remains OPEN / 0-of-7.
- Ownership manifest remains 11 routes / DRAFT_REVIEW_ONLY. PHX-MASTER has no migration target.
- The automation inventory exposes a separate enabled hourly task titled `Blaze Hourly Production Development`; the exact title `Blaze Production Continuation` was not surfaced. This run did not invoke or modify that task. CORE remained untouched.
- The private Drive `BLAZE_PROJECT_REGISTRY_v11_20261027.json` and newer corrections remain NOT_RECOVERED. Library search found older registry snapshots only; no Google Drive read connector was exposed. No older snapshot was substituted and no private registry contents were published.
- Experiments and COE main branch metadata report `protected=false`; repository rulesets endpoints returned empty lists. Branch-protection detail endpoints returned 403, so required-check protection could not be independently verified.
- Physical GPIO/electrical acceptance, 150 real power cuts and 30-device/24-hour soak were NOT TESTED.

### Exact next actions

1. HARDWARE: implement the consolidated raw/pre-narrowing board pin guard on #393, with tests before any pinMode/attach side effect; refresh its own PR/P0 handover and rerun exact-head Poll/Native/Full.
2. QA: replace the lexical `config_revision` grep for the deny-only candidate with source-linked deny-only semantic assertions; keep independent positive/negative vectors.
3. CORE: keep positive authenticated revision producer semantics/golden vectors as a separate interface deliverable; do not change source for the deny-only candidate.
4. COE owner: resolve the 103 route gaps, row summary, test mapping/hashes/dispositions, license gaps and source pin before any staging proposal.
5. Registry custodian: provide authorized v11 and newer corrections through a supported Drive read path.
6. Repository administrator: complete cleanup #266 and establish/verify required branch protections.

**Final disposition:** PHX-MASTER ACTIVE; PR #288 OPEN / DRAFT / UNMERGED; COE #26 FROZEN / NO STAGING; PRODUCTION NO-GO. No merge, release, flash, secret provisioning, physical test, real payment operation, financial migration or customer cutover occurred.
