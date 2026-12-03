# PHX-MASTER UTC18 — ownership-route exact-role validation, live role CI and COE #26 exact-tree audit

**Audit timestamp:** 2026-12-02T18:38:46Z  
**Role:** PHX-MASTER — coordination, architecture contracts, migration provenance  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**Branch at audit start:** `phoenix/master-coordination@1b353eb762368eb7e5f886c14fef731d63e523fa`  
**PR:** [#288](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/288) OPEN / DRAFT / UNMERGED  
**Scope:** `coordination/phoenix/` only

## 1. Instructions and ownership

Re-read the uploaded `00_MASTER_PROJECT_PHOENIX(1).txt`, `README_FIRST`, `COMMUNICATION_PROTOCOL` / BLAZE-COMMS/1, Experiments root `AGENTS.md`, the Cloud Artifact Policy and Storage Recovery Handover, live issues #172 and #266, current branch refs, PR #288, role routing/manifest, relevant role PRs and CI, COE main and PR #26.

The active `Blaze Hourly Production Development` automation is PHX-HARDWARE-owned. The exact title `Blaze Production Continuation` was not present in the visible active automation inventory. CORE remains owner-reserved and untouched. No subsystem source branch was edited.

## 2. Exact refs and Master PR

| Ref | SHA |
|---|---|
| Experiments main | `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5` |
| Legacy development | `aad3aade72c1156eecba1fed30907c6d0283b2c5` |
| Active v0.6 comparison | `2fbd2475e9f54878c316fa7cea2f228386b0e859` |
| Master start HEAD | `1b353eb762368eb7e5f886c14fef731d63e523fa` |
| PR #288 base | `f4e8a891aed8af86d5fd315d28750a0ac3a7372b` |
| COE main | `a6513ab4412b4c014eee2863e45cbe32d06cb243` |
| COE #26 candidate | `b382d233ff06c8791b1028bed3c617cc7b670d12` |

PR #288 base compare to live main is one commit ahead, zero behind; the only file is unrelated `promp CallerID` (+943 lines). No rebase/retarget/merge.

## 3. Master-owned improvement

The existing `verify_ownership_route_coverage.py` counted a route as coverage based on its target prefix without validating its `role`. A typo or generic `ALL` could therefore make an invalid owner route appear to cover paths.

Changed only the Master-owned coordination verifier and its offline test:

- Added the exact seven registered role IDs.
- Invalid, missing, compound, or generic role labels now produce an error and are excluded from coverage.
- Added negative tests for `PHX-UNKNOWN` and `ALL`.
- Existing route manifest remains unchanged; no role reassignment or destination write.
- `migration_authorized` remains false.

Original source blob identities were verified before patching: verifier `b0fad4349fc0208716518be92965829405678c2e`; test `904b6c11733c90117fa25694488b587d5c4b3428`.

**Local Python execution:** source-exact module copy and updated test file: 17 tests, 17 PASS, 0 failures, 0 errors. This is a local offline test, not GitHub Actions. Master exact-start-SHA Actions and combined status were empty.

## 4. Role PRs and CI

| Role | PR / exact head | Evidence |
|---|---|---|
| CORE | #252 / `c82705f2` | Build PASS [#42698139210](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/42698139210). CORE owns authenticated producer and golden vectors. |
| RENTAL | #289 / `68928774` | Build + native-auth PASS [#43653329229](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43653329229), [#43653329235](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43653329235). |
| RENTAL | #328 / `10fc200b` | Build FAIL [#45622918468](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918468); focused API/auth/APK identity checks PASS [#45622918364](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918364), [#45622918551](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918551), [#45622918340](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918340). |
| PISONET | #255 / `d01fd164` | Windows Release PASS [#42462978704](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/42462978704); physical COM NOT TESTED. |
| HARDWARE | #254 / `aeade756` | Build, Mbed TLS, native synthetic journal and controller header focused checks PASS [#46876319967](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46876319967), [#46876319693](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46876319693), [#46876319729](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46876319729), [#46876320015](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46876320015); Native LAB ONLY. |
| HARDWARE | #283 / `4dd0b01b` | Build FAIL [#45057637196](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45057637196); quarantine readback PASS [#45057637178](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45057637178). Helper has no active callsite. |
| HARDWARE | #400 / `dbb0994f` | No exact-head workflow run or combined status. Historical Full [#46927913400](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46927913400) on `595daf75` failed handover freshness; 14/14 target builds passed, Controller parity skipped. Not current-head evidence. |
| QA | #290 / `5c29d159` | Synthetic Release PASS [#43633486963](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43633486963); native COM not invoked. |
| QA | #292 / `75a3f66d` | No exact-head run; base `b1ca02e2` stale vs current Master. |
| RELEASE | #291 / `bf339a76` | No exact-head run returned. |

## 5. COE #26 exact-source migration audit — FROZEN

Source commit `6d4c9b487af4d768c4d7627654d119417fcc6e00`, source tree `9b0ec594cb5d2bfe62d09d4a7fb9a254b9ffad3f`. Destination candidate `b382d233ff06c8791b1028bed3c617cc7b670d12`, destination tree `8a7d4cf81d7227118b876c1138dd2da12345fefa`. Both recursive tree responses were non-truncated.

- Project subtree: 1,445 source blobs / 95 destination blobs; 49 exact path/blob/mode matches, 18 changed same-path blobs/modes, 1,378 source-only and 28 destination-only.
- Runtime intake: all 61 rows match actual source and destination blobs and Git modes. Actual row classification is 46 byte-identical / 15 derived; manifest summary incorrectly says 47/14.
- Tests: 149 source / 19 destination; 2 exact identities, 2 different same-path tests (`config.sh`, `integration.sh`), 145 source-only and 15 destination-only.
- Legal artifacts: 9 source / 4 destination; 4 exact matches and 5 missing source paths: `android/BlazeRentalLauncher/LICENSE`, `android/BlazeRentalLauncher/assets/license.html`, `tests/vendor/jsqr-1.4.0/LICENSE`, `ui/vendor/qrcode/LICENSE`, `ui/vendor/tabler/LICENSE`.
- Routes: 205 changed paths; 9 eligible routes; 102 covered, 96 unmatched, 7 manual-only, 12 broad-manual overlaps with specific routes, zero eligible ambiguities. The 7 manual-only paths are not copy-permitted.
- Five candidate workflows are CANCELLED: [#43096752563](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43096752563), [#43096752800](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43096752800), [#43096752557](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43096752557), [#43096752609](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43096752609), [#43096752632](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43096752632). Combined status is empty.

No route repin, source rewrite, copy, move, overwrite, cherry-pick, staging or COE destination write.

## 6. Private registry, cleanup and protection

The private Drive `BLAZE_PROJECT_REGISTRY_v11_20261027.json` and newer corrections are NOT_RECOVERED. A complete Library listing covered 1,422 items; it contained v3-v7 but no v11. No Google Drive read connector is exposed. No older snapshot was substituted, and no private registry contents or IDs were published.

Cleanup #266 remains OPEN / 0-of-7. Branch-protection API returns 403; effective rules require administrator verification. The current visible branch metadata reports `protected=false` for legacy development and active v0.6; main protection cannot be confirmed from the protected endpoint.

Local git clone was attempted but blocked by DNS resolution for github.com. No physical GPIO/COM, power-cut or soak test was run.

## 7. Next exact actions

1. HARDWARE owner: run Poll/Native/Full against #400 current HEAD `dbb0994f...`; do not reuse historical runs.
2. CORE owner: publish authenticated controller register/poll semantics and golden vectors.
3. QA owner: refresh #292 against current Master and independently review controller parity.
4. COE owner: correct the 47/14 summary, resolve routes, import completeness, tests and missing legal artifacts; no staging until exact-head candidate CI completes.
5. Registry custodian: provide authorized v11 and newer corrections.
6. Repository administrator: verify effective branch protection.
7. MASTER: continue cleanup #266 canonical/duplicate/dead-code inventory.

**Disposition:** PR #288 remains OPEN / DRAFT / UNMERGED. COE #26 FROZEN / NO STAGING. Coin/relay remain DENIED. PRODUCTION NO-GO. No merge, release, flash, secrets, real payment or physical test.

