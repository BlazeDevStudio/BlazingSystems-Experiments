# PHX-MASTER UTC00 — live role CI, controller parity and COE #26 exact-tree revalidation

**Updated:** 2026-12-02T00:39:18Z  
**Role:** PHX-MASTER — coordination, architecture/interface contracts and cross-repository provenance only  
**Starting branch:** `phoenix/master-coordination@cd0cf87a546120a4f95fbca745209440903ce3be`  
**Disposition:** coordination update verified; COE #26 remains FROZEN / NO STAGING; PRODUCTION NO-GO  
**Execution boundary:** STRICT NO CODEX. No subsystem source branch, payment system, signer, secret, hardware, or release operation was touched.

## 1. Exact refs re-read

| Repository / branch or PR | Exact ref |
|---|---|
| Experiments default `main` | `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5` |
| Legacy development `blazepwifi-v0.5.3-development` | `aad3aade72c1156eecba1fed30907c6d0283b2c5` |
| Active v0.6 `blazepwifi-v0.6.0-audit-foundation` | `2fbd2475e9f54878c316fa7cea2f228386b0e859` |
| Master `phoenix/master-coordination` | `cd0cf87a546120a4f95fbca745209440903ce3be` (starting head) |
| COE default `main` | `a6513ab4412b4c014eee2863e45cbe32d06cb243` |
| COE PR #26 | `b382d233ff06c8791b1028bed3c617cc7b670d12` |
| Master PR #288 base | `main@f4e8a891aed8af86d5fd315d28750a0ac3a7372b` |

PR #288 was OPEN / DRAFT / UNMERGED at the starting head, with 347 changed paths, all under `coordination/phoenix/`. Its base is one commit behind live Experiments main. The exact compare is one unrelated addition, `promp CallerID` (943 lines); no rebase or retarget was performed.

### Branch governance

- Experiments `main`, legacy development and active v0.6 each return `protected=false` and `protection.enabled=false`.
- Repository rulesets endpoint returns an empty array.
- Main branch-protection detail endpoint returns HTTP 403 (resource not accessible by integration).
- Master branch protection itself was not checked.
- Required human action: repository administrator must configure and independently verify protected default/product branches, required checks and Master branch policy. No merge is authorized by this audit.

## 2. Exact role PR and CI reconciliation

| Role / PR | Exact head | Exact-head evidence | Current disposition |
|---|---|---|---|
| CORE #252 | `c82705f2de865c89ab733b10efa84f26f56a5cc4` | Build #42698139210 SUCCESS | CI build pass only |
| CORE #248 | `a1f80f305614531a7b3ec8e9815d6e7027076bca` | Build #40882042148 FAILURE | Blocked; CORE owner only |
| RENTAL #289 | `68928774d0d7cf65adb26bc6b54199a3159d066c` | Build #43653329229 + native-auth #43653329235 SUCCESS | Focused CI pass |
| RENTAL #328 | `10fc200b6dbf470a95e679d3acc58aff4ab2a67f` | Build #45622918468 FAILURE; API21/23 #45622918364, native-auth #45622918551 and APK identity #45622918340 SUCCESS | Full build blocked; focused checks pass |
| PISONET #255 | `d01fd1642c105b3b0f6cd3343d1c9b67291f6e09` | Windows Release #42462978704 SUCCESS | Synthetic Windows CI only; physical COM NOT TESTED |
| QA #290 | `5c29d15994cee1279058f1eca12f2a3180704292` | Windows Release #43633486963 SUCCESS | Synthetic; native COM NOT INVOKED |
| QA #292 | `75a3f66d9563e38a0a48b9cf487b0b057a91ea96` | No exact-head workflow run returned | No CI evidence |
| RELEASE #291 | `bf339a76964a1abe2412fac45392fe06a8e66418` | No exact-head workflow run returned | No CI evidence; mergeable=false |
| HARDWARE #389 | `32547c0ca8d5d64894df95423edcbd19878528f6` | Poll #46611649964 + Native #46611649801 SUCCESS; Full #46611650243 FAILURE | Controller/Full gate remains red |
| HARDWARE #392 | `c108f2c536eeeb2d14f08f92dfc0b2697e06dc8e` | Poll #46649965241 + Native #46649965291 SUCCESS; Full #46649965459 FAILURE | Controller/Full gate remains red |
| HARDWARE #393 | `da107d04c9606e420624e1b5e9bce22b8ad7389d` | Poll #46698887372 + Native #46698887817 SUCCESS; Full #46698887322 FAILURE | Parent source remains owner-controlled |
| HARDWARE #394 | `dec0b7a4f8ba3d7ec4a00065fd0996f451357eba` | No exact-head workflow run returned | mergeable=false; base pin `4ea9fe92` is stale versus #393 head `da107d04`; no restack |
| HARDWARE #395 | `e9d6497cda49f7d7c49cda391a3d4dfc8737acd2` | Poll #46773226289 SUCCESS 3/3; Full #46773226282 FAILURE at Controller parity | All 14/14 target/platform jobs passed after Android retry; no release |

### HARDWARE #395 — exact current-head result

- Current docs head: `e9d6497cda49f7d7c49cda391a3d4dfc8737acd2`.
- Source/test fix commit: `4297f82c6bbc520ab5cda00403e2af52f6104bc2`.
- Parent #393 head: `da107d04c9606e420624e1b5e9bce22b8ad7389d`.
- Poll [#46773226289](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46773226289): exact-source + ESP32 PSA 3.3.13 + 4.0.0 all PASS (3/3).
- Full [#46773226282](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46773226282): terminal FAILURE at validation job `143092190258`, step 14, Controller protocol parity. Mandatory handover freshness, HND-0700 and CI-0701 passed. All 14/14 target/platform jobs passed, including Android retry job `143093666561`. Downstream update, simulation, signing, candidate, preview and release jobs were skipped.
- The 13 changed paths comprise a workflow, append-only handover files and Python host-lab modules. No firmware `.ino`/`.h`, paid-state, journal, signer, witness or positive coin/relay admission source changed in this PR.

### Source-grounded cause of the parity failure

The exact `tests/controllers.sh` blob is `53a7af25fdee9a650e10e870c4204e0fb43239c6` at both Experiments `main` and #395 head. Inside its ESP8266/ESP32 loop it requires `grep -q 'config_revision' "$f"`.

At #395 head:
- ESP8266 sketch blob `fb3adec70a518521971545691e9857055da87391`: zero `config_revision` occurrences.
- ESP32 sketch blob `653a3a58ecb7b5c68bb3a0124601230b30a03fb3`: zero `config_revision` occurrences.

This is a lexical parity assertion, not proof of an authenticated versioned protocol. Do not add a placeholder field, weaken the deny-only test, or enable coin/relay admission. PHX-CORE owns the authenticated register/poll/coin response contract and golden vectors; PHX-QA owns independent semantic/deny-only assertion design; PHX-HARDWARE owns consumers and firmware. MASTER owns only the interface record and cross-role coordination.

## 3. COE #26 — live route and import revalidation

COE PR #26 remains OPEN / DRAFT / UNMERGED at `integration/ecosystem-nonproprietary-candidate-20261111@b382d233ff06c8791b1028bed3c617cc7b670d12`, based on COE `main@a6513ab4412b4c014eee2863e45cbe32d06cb243`. It changes 205 paths. Current source and destination recursive trees were complete (2,341 and 286 entries respectively; neither response was truncated).

The current Master route manifest is blob `e4db324315a1b3543fec17a148fbf960170fcb29`, status `DRAFT_REVIEW_ONLY`, 11 routes:
- `source_ref=f4e8a891aed8af86d5fd315d28750a0ac3a7372b` differs from live Experiments main `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5`.
- `destination_candidate_sha=b382d233ff06c8791b1028bed3c617cc7b670d12` matches current PR #26.
- Recomputed coverage using the verifier's eligibility rules: **102/205 covered, 103 uncovered, 0 ambiguous (49.76%)**. The Release reimplementation-review route counts for path coverage, not byte identity. Manual broad Rental mapping remains excluded.
- No route repin was made because the complete new source mapping has not been owner-reviewed. No destination staging, copy, move, overwrite or cherry-pick occurred.

### Live-main source-to-candidate path comparison

Exact Git blob SHA and mode comparison at Experiments main `6be5d19b` versus COE candidate `b382d233`:

| Route | Source / destination files | Exact | Derived | Missing source paths | Destination-only |
|---|---:|---:|---:|---:|---:|
| CORE `usr/lib/blazepwifi/` | 15 / 20 | 6 | 9 | 0 | 5 |
| CORE CGI `vendo` | 1 / 1 | 0 | 1 | 0 | 0 |
| RENTAL Android | 983 / 8 | 0 | 0 | 983 | 8 |
| RENTAL standalone server | 7 / 4 | 0 | 1 | 6 | 3 |
| PISONET SoftTimer | 32 / 47 | 13 | 11 | 8 | 23 |
| HARDWARE ESP32 | 3 / 1 | 0 | 1 | 2 | 0 |
| HARDWARE ESP8266 | 3 / 1 | 0 | 1 | 2 | 0 |
| QA tests | 38 / 19 | 1 | 3 | 34 | 15 |

These are live-main route-prefix counts, not the historical intake snapshot. They must not be mixed with the old 6d4c9b source counts. Derived files require explicit lineage and owner review; path presence alone is not import completeness.

### Intake and plan contradictions

- `Pisowifi/SOURCE_INTAKE.json` blob `1b9018ff944f7f673934d0fc2a97e0a0090d3f5f` pins historical source commit `6d4c9b487af4d768c4d7627654d119417fcc6e00`, and destination branch `feature/pisowifi-cleanup-stabilization`, not current PR #26 head branch `integration/ecosystem-nonproprietary-candidate-20261111`.
- Intake summary says 47 byte-identical / 14 derived, but its 61 runtime rows count 46 byte-identical / 15 derived. This discrepancy remains.
- `source_admission_complete=false`, `full_ci_tested=false`, `hardware_tested=false`, `release_authorized=false`.
- `docs/migration/MIGRATION_PLAN.md` still claims G1/G2 resolved and 95% software readiness. That claim does not override the intake flags, stale pins, missing imports, cancelled workflows or absent physical evidence.
- Five exact-head COE workflows are CANCELLED: [Rental #43096752563](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43096752563), [Hardware #43096752800](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43096752800), [PisoWiFi #43096752557](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43096752557), [case collision #43096752609](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43096752609), [Pisonet #43096752632](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43096752632).

### License/notice reconciliation

Current live Experiments main contains ten files named LICENSE/NOTICE; COE candidate contains four. Four mapped destination files are exact blob+mode matches:
- PisoWiFi root LICENSE `1ee55b94...`
- runtime QRCode LICENSE `150770c0...`
- runtime Tabler LICENSE `cb92d417...`
- runtime Tabler NOTICE `f0425bbb...`

Five Phoenix-relevant source files are not present in the candidate:
- Android `BlazeRentalLauncher/LICENSE`
- Android `BlazeRentalLauncher/assets/license.html`
- UI vendor QRCode `ui/vendor/qrcode/LICENSE`
- UI vendor Tabler `ui/vendor/tabler/LICENSE`
- source-root `NOTICE.md` (also not routed)

The expected jsQR test-vendor LICENSE path is not present in the current source tree, so it is not an importable source file; its pinned package/license provenance must be resolved separately. The unrelated experimental Gen2 license is outside Phoenix routes. Do not invent or copy a substitute license.

**Disposition:** COE #26 remains FROZEN / NO STAGING. No migration proposal is ready.

## 4. Tests and exact execution boundary

- Retrieved verifier blob `b0fad4349fc0208716518be92965829405678c2e` and test blob `904b6c11733c90117fa25694488b587d5c4b3428`; independently recomputed Git blob SHAs matched both.
- Local Python unittest execution: **15/15 PASS**, 0 failures, 0 errors. These are offline verifier tests, not COE, hardware or production acceptance.
- The verifier's live route computation returned 102/205, source pin DIFFERS, destination pin MATCH, migration_authorized=false.
- Master head `cd0cf87a546120a4f95fbca745209440903ce3be`: no workflow runs returned and combined status list empty. Full Master suite was not run.
- No physical COM, native GPIO, power-cut or 30-device soak test was performed.

## 5. Access and coordination blockers

- Repo AGENTS.md and public Cloud Artifact Policy were read. The linked Cloud Storage Handover was recovered by its exact Git blob after the path fetch failed.
- The canonical private Drive `BLAZE_PROJECT_REGISTRY_v11_20261027.json` and newer corrections were not accessible. No Google Drive read connector was exposed in this runtime. A noncanonical Library checkpoint was not substituted. No private Drive IDs or registry contents were published.
- Automation inventory did not surface the specifically named CORE continuation. CORE remains reserved and untouched; the separate surfaced development role was PHX-HARDWARE. No parallel CORE work was started.
- Cleanup issue #266 remains OPEN / 0-of-7; the full duplicate/dead-code inventory is incomplete.

## 6. Next owner actions

1. Repository administrator: configure and independently verify branch protections and required checks.
2. PHX-QA + PHX-CORE: resolve the authenticated controller revision contract and deny-only parity without placeholders or weakened assertions.
3. PHX-HARDWARE: continue only on its owned branch after the shared contract is resolved; refresh its own handover/PR evidence.
4. COE owner: update intake pins/branch identity, reconcile 103 uncovered paths, test identities, license provenance and contradictory readiness statements before any staging.
5. Registry custodian: provide authorized access to v11 and newer corrections.
6. PHX-MASTER: continue the bounded cleanup/dependency inventory in `coordination/phoenix/`; do not take over subsystem source.

## 7. Safety disposition

**PRODUCTION NO-GO.** Independent protected signing/anti-rollback witness, crash-atomic durable financial state, reversible migration tests, independent QA, native acceptance, 150 real power cuts, 30-device/24-hour soak and owner-authorized release gates remain unverified.

No merge, rebase, retarget, release, flash, secret provisioning, real payment operation, physical test, financial migration or customer cutover occurred. Strict NO CODEX maintained.


## Coordination artifact path correction

The first UTC00 tree-write attempt placed these six new/updated blobs at repository-root paths because the Git tree was rooted at the repository root. A follow-up commit removed all six root entries and placed the same coordination artifacts under `coordination/phoenix/`. The initial commit remains in history; the final branch tree and PR changed-file list are rechecked after the corrective commit. No product or subsystem source path was changed.
