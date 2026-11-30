# PHX-MASTER UTC10 — timing-form executable-read guard, role CI and COE #26 recursive provenance revalidation

**Role:** PHX-MASTER — Master Auditor / Integration Coordinator  
**Task ID:** `null` — no owner-assigned task issue ID was present; no task ID invented  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**Branch:** `phoenix/master-coordination`  
**Starting HEAD:** `b028b16f33ef32d233410ddf45a8457029dfb7eb`  
**Master PR:** #288 OPEN / DRAFT / UNMERGED; base `main@f4e8a891aed8af86d5fd315d28750a0ac3a7372b`  
**Execution boundary:** Strict NO CODEX. Coordination/architecture/provenance only; no subsystem source, COE destination or private Drive data modified.

## 1. Live control-plane and repository pins

| Reference | Exact ref |
|---|---|
| Experiments `main` | `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5` |
| Experiments `blazepwifi-v0.5.3-development` | `aad3aade72c1156eecba1fed30907c6d0283b2c5` |
| Active v0.6 audit foundation | `2fbd2475e9f54878c316fa7cea2f228386b0e859` |
| Master starting branch | `b028b16f33ef32d233410ddf45a8457029dfb7eb` |
| COE `main` | `a6513ab4412b4c014eee2863e45cbe32d06cb243` |
| COE PR #26 | `b382d233ff06c8791b1028bed3c617cc7b670d12` |
| Ownership manifest blob | `e4db324315a1b3543fec17a148fbf960170fcb29` |
| Experiments root `AGENTS.md` blob | `d8777e3b58efc41caa5aa3c969c932aee9103d5f` |
| Cloud artifact policy blob | `5e503925750c4e511314e4b7624579d82f60aae2` |
| Cloud storage handover blob | `a15f14cb3baf46424b820e1a921462794422f06b` |

CONTROL PLANE #172 and cleanup #266 were reread. #266 remains OPEN with 0/7 accepted tracks. `OWNERSHIP_ROUTES.json` remains 11 routes / `DRAFT_REVIEW_ONLY`; PHX-MASTER source is `coordination/phoenix/` and its destination remains `null`. No owner, route or destination changed.

The README_FIRST and full Master prompt were reread. AGENTS.md requires GitHub as source authority, private Drive registry/manifest/ledger preservation, exact readback for any artifact transfer, and explicit BLOCKED/NOT_RECOVERED status when Drive access is missing. The canonical Cloud Artifact Policy and Recovery Handover were read from `BlazeDevStudio/BlazingSystems`.

## 2. Master-owned changes

This commit updates only these seven paths, all under `coordination/phoenix/`:

- `INDEX.md`
- `ROLE_ASSIGNMENTS.md`
- `INTEGRATION_MATRIX.md`
- `ARCHITECTURE_CONTRACTS.md`
- `AUDIT_SUMMARY.md`
- `REPOSITORY_ROUTING.md`
- This UTC10 report

No source branch for CORE, RENTAL, PISONET, HARDWARE, QA or RELEASE was changed. No COE destination file was changed. No branch was rebased, force-pushed, merged or retargeted.

## 3. HARDWARE #386 — current exact-head source and CI

Current owner PR #386 is OPEN / DRAFT / UNMERGED:

- Branch: `phoenix/hw-active-v06-output-guard-offsets-20261130-utc05-timing-bounds-canonical`
- Current docs/PR head: `a778e12f82371e8fe064f7fb3bb6fc419e7e1517`
- Source/test commit: `e0136ff9248dfeb550bf2a35d0370a40c15619ae`
- Parent: #384@`b0a4be5b68e4ed2c612e4435a550c70b2b088536`
- ESP32 firmware blob: `297186200427ca41e58affd295ef32d7e1f37e96`
- ESP8266 firmware blob: `a5751ab8c870027101af2626bfce539f5c5d99b2`

The UTC10 source/test change modifies only the host validator `esp32_timing_bounds_lab.py`. It uses `mask_non_code` for the setup POST handler, enumerates executable `web.arg` calls against original source spans, requires exactly one `web.arg("db")` and one `web.arg("pg")` read before their bounded parser calls, rejects immediate permissive `.toInt()`, and checks candidate assignments in executable code. This closes a test-oracle gap where comments could impersonate removed field reads. The latest docs commit `a778e12` only appends the Hardware change ledger.

The Hardware PR body still advertises older UTC05 PR/source pins. P0 #177's body also retains an older #384 snapshot; the latest Hardware UTC10 pointer is [#177 comment 7275888198](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/issues/177#issuecomment-7275888198). HARDWARE owns refreshing its PR description and issue body. MASTER did not edit either.

### Exact-head CI

- Poll [#46402104131](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46402104131): exact-source, ESP32 PSA 3.3.13 and PSA 4.0.0 jobs **3/3 PASS**.
- Native [#46402104117](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46402104117): synthetic-native **PASS**.
- Build [#46402103951](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46402103951): validation **FAIL** at `tests/controllers.sh`, step 14, Controller protocol parity. HND-0700 and CI-0701 passed; all **14/14 target/platform jobs PASS**; update, simulation, signing and release stages were skipped.

Candidate ESP8266/ESP32 sketches each contain zero `config_revision` occurrences. Current main ESP8266 blob `bfb94920eb0a189ca01d52e5443954fa133f5423` and ESP32 blob `117c6e937e8f12f3890ace2ae23b3a23ff1c3df0` each contain one. Do not add a lexical decoy or weaken QA. CORE owns authenticated producer/schema and golden vectors; HARDWARE owns consumers; QA owns independent semantic assertions; MASTER owns cross-role contract coordination only.

Active v0.6 remains P0 #177: synchronous poll precedes the first coin sample — ESP8266 line 354 → 357; ESP32 line 314 → 318. This is source-order inspection, not physical pulse testing. Coin/relay admission remains DENIED.

The ESP32 Preferences candidate still stages a local config and checks 13 sequential writes before activating it in RAM. This does not make multi-key NVS persistence crash-atomic: a failed later write or power cut can leave earlier keys persisted. The 13-point failure-injection evidence is CI/host-lab only; real NVS interruption/recovery remains NOT TESTED.

## 4. COE #26 — fresh recursive migration comparison

COE main remains `a6513ab4412b4c014eee2863e45cbe32d06cb243`. PR #26 remains OPEN / DRAFT at `b382d233ff06c8791b1028bed3c617cc7b670d12`, branch `integration/ecosystem-nonproprietary-candidate-20261111`. The intake still records the wrong destination branch `feature/pisowifi-cleanup-stabilization`.

The complete recursive trees were fetched at the exact pinned commits and were not truncated:

- Source Experiments@`6d4c9b487af4d768c4d7627654d119417fcc6e00`, tree `9b0ec594cb5d2bfe62d09d4a7fb9a254b9ffad3f`, **2,391 entries**.
- Destination COE@`b382d233ff06c8791b1028bed3c617cc7b670d12`, tree `8a7d4cf81d7227118b876c1138dd2da12345fefa`, **286 entries**.

Current intake/map blobs:

- `Pisowifi/SOURCE_INTAKE.json`: `1b9018ff944f7f673934d0fc2a97e0a0090d3f5f`
- `Pisowifi/MIGRATION_MAP.md`: `b54fc15d83bc2269de03db8aadd0e76259fd13d9`

### Runtime, tests and map

- All **61/61** runtime rows match the actual source and destination Git blob and mode identities.
- Actual runtime classification is **46 byte-identical / 15 derived**; SOURCE_INTAKE still incorrectly says 47 / 14.
- Four original test paths are present and their recorded source/destination identities match the recursive trees; two are byte-identical and two are derived.
- All **15/15** derived test files exist at destination. MIGRATION_MAP has 18 test rows (four original plus only 14 derived), so `voucher_txn_journal.sh` is present at blob `4277a56af800b930135745bb942d62b6d580cb99` but is missing from the map.
- `run_focus.sh` actual destination blob `2b7b861ec63cf811d18d0e63b11a65efd1bec0e9`; map records `fa1f4f2c6393504499d50659d8bf980caf7ff85b`.
- `member_txn_journal.sh` actual destination blob `d04df3c6f3ada60b9fda8c8c04230dd31e37019a`; map records `01dc9c65ae9d74eaafb403d47aebcd20edd14390`.

### License/notice comparison

Four scoped artifacts are exact byte/mode matches: PisoWiFi LICENSE, QRCode LICENSE, TailAdmin LICENSE and TailAdmin NOTICE. Source artifacts absent from the destination tree include repository-root NOTICE.md, `android/BlazeRentalLauncher/LICENSE`, and `ui/vendor/tabler/LICENSE`. Legal owner review is required to determine the applicable destination obligations. The 61-row PisoWiFi runtime intake does not cover the separate Hardware subtree.

### Separate Hardware subtree — source-confirmed blockers

- COE #26 ESP32 blob `3cc7ec54b476943dc04a8d1af5e2df5fe054e422`; ESP8266 blob `c8be98f72596681e36a3ad1f8939bf8046c96887`.
- Pinned source ESP32/ESP8266 blobs are `29f1125d52ff474a0d028ad41f7af201be1f0f9d` / `12c4bb82b6fddafe813674a0b5f692c1d3634073`; current #386 ESP32/ESP8266 blobs are `297186200427ca41e58affd295ef32d7e1f37e96` / `a5751ab8c870027101af2626bfce539f5c5d99b2`. The destination firmware is divergent from both source snapshots; separate Hardware provenance is mandatory.
- Both candidate sketches initialize `sigOk=true` and verify `response_sig` only when the local controller key is nonempty. An empty key skips verification. Both apply remote configuration from register/poll success paths.
- ESP32 calls `LittleFS.begin(true)`; ESP8266 calls `LittleFS.format()` after mount failure. Both `quarantinePending()` implementations clear pending state without proving append/open/write/flush success. Both expose POST `/quarantine/clear` without an authentication guard.
- The ESP32 candidate includes legacy `mbedtls/sha256.h` and unchecked API calls. The Hardware owner comment records a separate Mbed TLS 3.x / PSA 4.x correction in Experiments; the destination candidate has not been reconciled to it.

These are source-level hazards, not claims of an observed physical/customer incident. No destination code was edited.

### Exact COE candidate CI

All five current-head PR #26 workflows are CANCELLED:

- [#43096752563](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43096752563)
- [#43096752800](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43096752800)
- [#43096752557](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43096752557)
- [#43096752609](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43096752609)
- [#43096752632](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43096752632)

Other candidate PR heads are separate evidence: #27 Case/Hardware-Shared PASS; #35 Case PASS but Sandbox and Hardware/Shared FAIL; #45 Overlay/Shell and Case PASS; #49 Stage 5.1 and Case PASS but Hardware/Shared FAIL. None establishes #26 acceptance.

**Disposition: FROZEN / NO STAGING.** COE integration owner must correct intake/map counts, destination branch pin, missing voucher row, stale hashes and legal provenance; provide a separate Hardware source/test map; resolve keyless admission, destructive formatting, quarantine-loss/deletion and unauthenticated remote configuration; rerun candidate CI and obtain independent QA.

## 5. Other role PR/CI reconciliation

| Role | Exact head | Result |
|---|---|---|
| CORE #252 | `c82705f2de865c89ab733b10efa84f26f56a5cc4` | Build PASS; owner-reserved. |
| RENTAL #289 | `68928774d0d7cf65adb26bc6b54199a3159d066c` | Build and native-auth PASS. |
| RENTAL #328 | `10fc200b6dbf470a95e679d3acc58aff4ab2a67f` | Build FAIL; API21/23, native-auth and APK identity checks PASS. |
| PISONET #255 | `d01fd1642c105b3b0f6cd3343d1c9b67291f6e09` | Windows Release PASS; no physical COM acceptance. |
| HARDWARE #381 | `8ad96e67463efd8ece37899810e822dafb7d052f` | Poll/Mbed PASS; Native/Build FAIL. |
| HARDWARE #382 | `89660598ea4d375a4c4b249c87e9e0cae2814c4d` | Poll/Native PASS; Build FAIL. |
| HARDWARE #383 | `47dd4c91a68a5184b9ba0daccb391a34965cd4dd` | Poll/Native PASS; Build FAIL. |
| HARDWARE #384 | `b0a4be5b68e4ed2c612e4435a550c70b2b088536` | Poll PASS; Build FAIL. |
| HARDWARE #385 | `30b4684c003b2329539af6731a0bc9a3154f7a0b` | No exact-head workflow returned. |
| HARDWARE #386 | `a778e12f82371e8fe064f7fb3bb6fc419e7e1517` | Poll/Native PASS; Build FAIL at controller parity. |
| QA #290 | `5c29d15994cee1279058f1eca12f2a3180704292` | Windows synthetic PASS; not native COM hardware acceptance. |
| QA #292 | `75a3f66d9563e38a0a48b9cf487b0b057a91ea96` | No exact-head workflow returned. |
| RELEASE #291 | `bf339a76964a1abe2412fac45392fe06a8e66418` | No exact-head workflow returned. |

CORE remained reserved and untouched. No parallel CORE implementation or automation was started.

## 6. Governance, tests and limitations

- Cleanup #266 remains OPEN / 0-of-7.
- The canonical private `BLAZE_PROJECT_REGISTRY_v11_20261027.json` and newer corrections were not accessible through the current tool surface. Library search surfaced older v3–v7 snapshots and an older 2026-11-09 checkpoint, not the canonical v11 file. No older snapshot was substituted and no private contents/IDs were published.
- No Google Drive connector is exposed. Per the Cloud Artifact Policy, any Drive readback/transfer remains BLOCKED; no artifact or folder was created.
- Local Master Python suite, `verify_coordination.py` and `test_architecture_contracts.py` were NOT RUN. No local repository checkout exists; `git ls-remote` failed because `github.com` DNS could not resolve.
- GitHub API recursive tree/blob/mode comparisons and exact-head CI inspections were executed. They are not local Master test executions.
- The Hardware owner reports three local targeted validator cases PASS; MASTER did not independently execute those local cases.
- Effective branch protection remains NOT VERIFIED from the prior protection readback; no new administrator evidence was supplied.
- Physical NVS recovery, pulse capture, GPIO/relay acceptance, 150 real power cuts and 30-device/24-hour soak remain NOT TESTED.

## 7. Next owner actions

1. HARDWARE refreshes its own #386 PR description and #177 issue body to docs head `a778e12` / source-test `e0136ff`; resolve P0 poll ordering without enabling coin/relay admission.
2. CORE + HARDWARE + QA publish and independently verify the authenticated controller producer/consumer contract; no decoy field or weakened test.
3. COE integration owner repairs SOURCE_INTAKE/MIGRATION_MAP, license notices, separate Hardware provenance and the source-confirmed P0s before any staging proposal; reruns all candidate CI.
4. Registry custodian supplies authorized private v11 and newer corrections through an approved Drive surface.
5. Repository administrator supplies effective branch-protection evidence.
6. MASTER obtains a network-enabled ordinary checkout and executes the actual coordination test suite.

**PRODUCTION NO-GO.** Independent protected signing/anti-rollback witness, crash-atomic durable financial state, reversible migration tests, independent QA, native acceptance, 150 real power cuts, 30-device/24-hour soak and owner-authorized release gates remain mandatory. No merge, release, signing, secret provisioning, hardware flash, physical test, real payment operation, financial migration or customer cutover occurred.
