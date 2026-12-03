# PHX-MASTER UTC00 — controller parity test-fidelity audit

**Audit:** 2026-12-03T00:37Z | **Role:** PHX-MASTER | **Scope:** coordination and interface contracts only  
**Safety:** STRICT NO CODEX. No subsystem source, firmware, COE destination, secrets, payment systems or hardware changed.

## Exact repository pins

| Ref | SHA |
|---|---|
| Experiments main | `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5` |
| Development `blazepwifi-v0.5.3-development` | `aad3aade72c1156eecba1fed30907c6d0283b2c5` |
| Active v0.6 `blazepwifi-v0.6.0-audit-foundation` | `2fbd2475e9f54878c316fa7cea2f228386b0e859` |
| Master starting head | `8de7939aade611075d78cc6389fd52c2d8a69b0c` |
| PR #288 base | `f4e8a891aed8af86d5fd315d28750a0ac3a7372b` |
| COE main | `a6513ab4412b4c014eee2863e45cbe32d06cb243` |
| COE PR #26 candidate | `b382d233ff06c8791b1028bed3c617cc7b670d12` |

PR #288 base is one commit behind main (0 behind): the sole commit adds only root file `promp CallerID` (+943 lines); no existing source path/blob/mode changed. No rebase/retarget. PR #288 was OPEN / DRAFT / UNMERGED at starting head with 374 changed paths, all under `coordination/phoenix/`.

## New finding — Full validation fails on a stale static consumer assertion

HARDWARE #400 is OPEN / DRAFT / UNMERGED:

- Docs/PR HEAD: `169f4981b9435ccaca5be25c1e68254103ead1fd`
- Source/test SHA: `ccb9a2665d55836c151c043ddba38c512fe0720d`
- ESP8266 candidate blob: `bb3198137dc85156c5b6cf9a2292b54419fee900`
- ESP32 candidate blob: `6e2b8a95d1c9cffe385ced7fde6a7fa9f1cb4658`
- Active v0.6 `tests/controllers.sh` blob: `53a7af25fdee9a650e10e870c4204e0fb43239c6`

The script at `experiment/openwrt/BlazePwifi/tests/controllers.sh:21` requires literal `config_revision` in each sketch. Exact reads show all twelve preceding per-sketch strings exist in both candidate sketches, but `config_revision` does not. ESP32-specific Preferences/LittleFS/debounce/group checks and ESP8266 LittleFS check are present.

Actual GitHub Actions evidence:
- [PR Poll #46990152310](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46990152310) PASS.
- [Native Synthetic #46990152443](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46990152443) PASS / LAB only.
- [Build/Full #46990152379](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46990152379) FAIL; validation job [143854794569](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46990152379/job/143854794569) fails at Controller protocol parity step 14. Its log shows `sh experiment/openwrt/BlazePwifi/tests/controllers.sh` then exit code 1. Handover freshness, HND-0700, CI-0701 and preceding checks pass. All 14/14 target/platform jobs pass; downstream update/simulation/signing/candidate/release stages are skipped.

This is a test/source-contract mismatch, not proof the deny-only firmware correction is defective. Both candidate sketches deliberately make `applyRemoteConfig()` a no-op and invoke `denyRemoteControl()`; remote configuration is not consumed while the authenticated controller response contract is unapproved.

The producer's `bp_controller_json` includes `config_revision`. But CGI register/ping returns `ok/server_time/controller`, and poll returns `ok/insert/target_nonce/expires/controller`; those register/poll response bodies do not include `response_sig`. Separate member endpoint signatures do not authenticate the controller register/poll configuration envelope.

Source evidence:
- [Parity test line 21](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/blob/blazepwifi-v0.6.0-audit-foundation/experiment/openwrt/BlazePwifi/tests/controllers.sh#L21)
- [ESP32 deny-only response handler](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/blob/ccb9a2665d55836c151c043ddba38c512fe0720d/experiment/openwrt/BlazePwifi/esp32/BlazePwifiVendo32/BlazePwifiVendo32.ino#L290)
- [ESP8266 deny-only response handler](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/blob/ccb9a2665d55836c151c043ddba38c512fe0720d/experiment/openwrt/BlazePwifi/esp8266/BlazePwifiVendo/BlazePwifiVendo.ino#L290)
- [CGI register/poll producer](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/blob/blazepwifi-v0.6.0-audit-foundation/experiment/openwrt/BlazePwifi/openwrt/rootfs/www/blazepwifi/cgi-bin/vendo#L63)
- [Controller JSON producer](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/blob/blazepwifi-v0.6.0-audit-foundation/experiment/openwrt/BlazePwifi/openwrt/rootfs/usr/lib/blazepwifi/controller.sh#L85)

## Owner routing — no source takeover

1. **PHX-QA:** review `tests/controllers.sh:21`. Replace the legacy consumer-side literal requirement with an independent fail-closed test: register/poll responses must not change runtime configuration or enable admission before an authenticated envelope exists. Keep producer schema checks separate.
2. **PHX-CORE:** publish approved authenticated register/poll response schema, canonical bytes, key identity, nonce/device/action binding, revision semantics and golden vectors. Do not invent `response_sig` or weaken deny-default.
3. **PHX-HARDWARE:** keep both consumers deny-only until CORE's contract is reviewed; rerun exact-source Poll/Native/Full after QA/CORE owner changes.
4. **PHX-MASTER:** track the dependency and evidence only; no firmware, test, CGI or CORE source file is edited here.

## Current exact-head role CI

| Role / PR | Exact PR head | Workflow evidence |
|---|---|---|
| CORE #252 | `c82705f2de865c89ab733b10efa84f26f56a5cc4` | Build #42698139210 PASS |
| RENTAL #289 | `68928774d0d7cf65adb26bc6b54199a3159d066c` | Build #43653329229 + native-auth #43653329235 PASS |
| RENTAL #328 | `10fc200b6dbf470a95e679d3acc58aff4ab2a67f` | Build #45622918468 FAIL; API21/23 #45622918364, native-auth #45622918551, APK identity #45622918340 PASS |
| PISONET #255 | `d01fd1642c105b3b0f6cd3343d1c9b67291f6e09` | Windows Release #42462978704 PASS; physical COM untested |
| HARDWARE #254 | `aeade756a10894e1d653be2584190bbf9a4388f2` | Build #46876319967, Mbed TLS #46876319693, Native Synthetic #46876319729, focused header #46876320015 PASS |
| HARDWARE #283 | `4dd0b01bf04cf80aec6d4dd6fc93b2fdc633da30` | Build #45057637196 FAIL; quarantine readback #45057637178 PASS |
| HARDWARE #383 | `47dd4c91a68a5184b9ba0daccb391a34965cd4dd` | Build #46312937554 FAIL; Native Synthetic #46312937482 + Poll #46312937511 PASS |
| HARDWARE #395 | `e9d6497cda49f7d7c49cda391a3d4dfc8737acd2` | Build #46773226282 FAIL; Poll #46773226289 PASS |
| HARDWARE #400 | `169f4981b9435ccaca5be25c1e68254103ead1fd` | PR Poll #46990152310 + Native Synthetic #46990152443 PASS; Build #46990152379 FAIL at Controller parity |
| QA #290 | `5c29d15994cee1279058f1eca12f2a3180704292` | Windows Release #43633486963 PASS; synthetic only |
| QA #292 | `75a3f66d9563e38a0a48b9cf487b0b057a91ea96` | No exact-head run |
| RELEASE #291 | `bf339a76964a1abe2412fac45392fe06a8e66418` | No exact-head run |

Master #288 at starting head had no PR-triggered Actions runs and empty combined status; Master tests NOT RUN.

## COE #26 and private registry

COE main `a6513ab4412b4c014eee2863e45cbe32d06cb243`; PR #26 remains OPEN / DRAFT / FROZEN at `b382d233ff06c8791b1028bed3c617cc7b670d12`, based on main. Five candidate workflows (Rental, Hardware/Shared, Pisowifi, case-collision, Pisonet) are CANCELLED. COE README was read; root AGENTS.md returned 404. Prior exact recursive-tree/import/license counts are carried forward, not rescanned this activation. No staging or destination write.

The full available Library listing was paged (15 pages). It contains v3-v7 and a generic registry file, but not canonical v11 or newer corrections. The v11 source was not available from connected Drive tools; no older snapshot or private checkpoint was substituted or published.

## Governance and execution classification

- Cleanup #266 OPEN / 0-of-7; Master canonical/duplicate/dead-code inventory remains incomplete.
- Automation inventory shows this PHX-MASTER continuation and a separate active `Blaze Hourly Production Development` prompt explicitly acting as PHX-HARDWARE. The exact title `Blaze Production Continuation` was not returned. Per owner instruction, MASTER did no CORE source work and did not reassign CORE.
- Experiments AGENTS.md, Library README_FIRST, COMMUNICATION_PROTOCOL and uploaded master prompt were read.
- **Executed:** live GitHub branch/PR/issue reads, exact PR-head CI queries, job/step/log inspection, exact source/test blob reads, static string comparison, full Library metadata pagination.
- **Not executed:** local shell test suite, local firmware compile, fresh COE recursive-tree scan, physical COM/GPIO, power-cut tests or device soak. The failing parity script was executed by GitHub Actions; MASTER did not claim a local run.

No merge, rebase, retarget, release, flash, secret provisioning, payment operation, financial migration or physical test occurred.

## Next exact actions

QA updates the stale test assertion with deny-only behavior checks; CORE supplies authenticated register/poll contract and golden vectors; HARDWARE reruns exact-head Full after owner-reviewed changes; COE owner resolves route/test/license gaps; registry custodian supplies v11; MASTER continues cleanup #266.

**PRODUCTION NO-GO.**
