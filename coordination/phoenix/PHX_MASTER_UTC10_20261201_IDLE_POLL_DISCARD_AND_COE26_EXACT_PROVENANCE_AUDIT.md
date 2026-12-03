# PHX-MASTER UTC10 — idle-poll capture disposition and COE #26 exact provenance/legal/test audit

**Audit time:** 2026-12-01T10:37Z  
**Role:** PHX-MASTER — coordination, architecture/interface contracts, cross-repo provenance and integration matrices only  
**Starting Master HEAD:** `74c25a8984303acd69f81a4152cbcd45eab3c9b7` on `phoenix/master-coordination`  
**Disposition:** PR #288 remains OPEN / DRAFT / UNMERGED; COE #26 FROZEN / NO STAGING; cleanup #266 OPEN / 0-of-7; PRODUCTION NO-GO. Strict NO CODEX.

## 1. Live references

| Reference | Exact value |
|---|---|
| Experiments default branch | `main@6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5` |
| Legacy development branch | `blazepwifi-v0.5.3-development@aad3aade72c1156eecba1fed30907c6d0283b2c5` |
| Master PR #288 starting head | `phoenix/master-coordination@74c25a8984303acd69f81a4152cbcd45eab3c9b7` |
| PR #288 base | `main@f4e8a891aed8af86d5fd315d28750a0ac3a7372b` |
| Ownership routes | `OWNERSHIP_ROUTES.json@e4db324315a1b3543fec17a148fbf960170fcb29` — 11 routes, `DRAFT_REVIEW_ONLY`, Master target null |
| COE default branch | `main@a6513ab4412b4c014eee2863e45cbe32d06cb243` |
| COE PR #26 | `integration/ecosystem-nonproprietary-candidate-20261111@b382d233ff06c8791b1028bed3c617cc7b670d12` |

PR #288 remains draft/unmerged. Its base is one commit behind current Experiments main; no rebase or retarget was performed.

## 2. HARDWARE #392 — repaired Poll, blocked Full, and no idle-poll admission

[PR #392](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/392) is the Hardware-owned clean restack on #389:

- Branch: `phoenix/hw-first-pulse-capture-restack-20261201-utc09`
- Exact head: `9a203a449d5d42092a92b2bbc80bcf469f72afb6`
- Exact parent: #389 `32547c0ca8d5d64894df95423edcbd19878528f6`
- Shared ESP32/ESP8266 capture header blob: `cee1fc23d429759247ada6e1b517d5e0da4c31c0`
- ESP32 sketch blob: `2e07bfa161f6ad7eef86d9cfe767fdde14ad1de1`
- ESP8266 sketch blob: `dbb146f805aec8a017d329d49ccf95d84015a24e`
- Host contract blob: `de6b761847a5806fa9061cf59048a727b76ae70b`

### Exact-head CI

| Workflow | Run | Result |
|---|---:|---|
| [Active v0.6 Poll Intake Inhibit](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46627588770) | 46627588770 | PASS, 3/3 jobs |
| [Native Synthetic Journal Gate](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46627588758) | 46627588758 | PASS |
| [Full BlazePwifi build](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46627588761) | 46627588761 | FAIL at mandatory handover freshness |

Poll exact-source job `142573283918` passed, including step 8, “Verify timestamp-preserving bounded coin ISR capture and blocked-poll bursts”; ESP32 PSA 4.0.0 job `142573284301` and PSA 3.3.13 job `142573284524` passed. Native synthetic job `142573284080` passed.

Full CI-0701 job `142573439169` passed. Validation job `142573580803` failed at step 3. Its log states source/workflow changes are newer than `PROJECT_HANDOVER.md`, with last checkpoint commit `d51fbb2270ce189f289ee7d12332215e488d8ea8`. All 14/14 firmware/platform target jobs passed, but later validation and downstream update, simulation, signing, release and publication jobs were skipped. **The current #392 Full run did not reach Controller protocol parity.** Both sketches still have no `config_revision`; CORE/QA parity remains unresolved separately.

### Source-level first-pulse disposition

Both sketches implement the same control flow:

1. The synchronous idle poll runs only under `!insertMode && pendingPulses==0 && !pendingReady`.
2. Outputs are denied before and after `post("poll")`.
3. Captured events are processed after the poll returns.
4. The capture processor returns without admission when `!insertMode`, storage is unavailable, target is absent, or a pending record already exists.

Therefore an edge captured during the idle deny-only poll is timestamped but then discarded while admission remains denied. The host model explicitly sets `admission_allowed = False` and requires `credited == 0`; its two-burst test proves grouping/overflow behavior in a model, not a paid first-pulse path. **This candidate does not resolve the original user-visible idle first-pulse admission gap.** It is bounded capture plus deny/discard, not end-to-end first-pulse acceptance.

The queue is fixed at 20 events, preserves per-edge millisecond timestamps, uses wrap-safe elapsed-time comparisons and board-specific critical sections, and fails closed on overflow or multiple groups before journal reconciliation. None of this is physical GPIO/electrical acceptance or proof of crash-atomic financial admission.

The PR description still contains the earlier UTC09 pre-fix narrative and does not yet summarize the repaired head or terminal CI. HARDWARE owns refreshing its own PR description and handover after the source/workflow changes; MASTER did not edit Hardware files or branches.

## 3. COE #26 — exact route, runtime, tests and license revalidation

[COE integration PR #26](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/pull/26) remains OPEN / DRAFT / UNMERGED at `b382d233ff06c8791b1028bed3c617cc7b670d12`, based on COE main `a6513ab4412b4c014eee2863e45cbe32d06cb243`.

### Ownership route coverage

Manifest `OWNERSHIP_ROUTES.json@e4db324315a1b3543fec17a148fbf960170fcb29` has 11 routes and remains `DRAFT_REVIEW_ONLY`. Its source_ref is `f4e8a891aed8af86d5fd315d28750a0ac3a7372b`; the COE intake instead pins `6d4c9b487af4d768c4d7627654d119417fcc6e00`.

The exact 205-path PR changed-file list yields 102 paths under explicit non-broad route targets and 103 outside them:

| Uncovered root | Paths |
|---|---:|
| `Pisowifi/` | 55 |
| `Shared/` | 19 |
| `docs/` | 9 |
| `Rental/` | 7 |
| `tools/` | 6 |
| `.github/` | 4 |
| `Hardware/` | 2 |
| `.gitignore` | 1 |

The broad `Rental/` route has `copy_permitted=false` and requires manual per-file mapping. `Shared/` has no route. The workflow route is reimplementation-review, not copy permission. Uncovered files remain blockers to staging.

### Runtime and test identity

The COE candidate `Pisowifi/SOURCE_INTAKE.json@1b9018ff944f7f673934d0fc2a97e0a0090d3f5f` lists 61 runtime rows. Comparing every row with the actual source tree at intake pin `6d4c9b48...` and destination tree at PR #26 head confirms **61/61 recorded source/destination blob identities and Git modes**. Actual row statuses are 46 byte-identical + 15 derived; the intake summary says 47 + 14.

The source tests tree has 149 file blobs. Only four original tests are explicitly mapped, leaving 145 without per-file disposition. The intake lists 15 derived tests, but `MIGRATION_MAP.md@b54fc15d83bc2269de03db8aadd0e76259fd13d9` has 14 derived rows:

- `voucher_txn_journal.sh` exists at destination blob `4277a56af800b930135745bb942d62b6d580cb99`, but has no source file at the intake pin and no map row.
- `run_focus.sh` map hash `fa1f4f2c6393504499d50659d8bf980caf7ff85b` differs from destination blob `2b7b861ec63cf811d18d0e63b11a65efd1bec0e9`.
- `member_txn_journal.sh` map hash `01dc9c65ae9d74eaafb403d47aebcd20edd14390` differs from destination blob `d04df3c6f3ada60b9fda8c8c04230dd31e37019a`.

The intake destination branch says `feature/pisowifi-cleanup-stabilization`, while the actual PR branch is `integration/ecosystem-nonproprietary-candidate-20261111`.

### License identity (content-based correction)

A path-only audit overstated missing license content. Exact blob comparison shows:

- jsqr test license `8f71f43fee3f78649d238238cbde51e6d7055c82` is absent from the destination tree.
- Tabler UI license `22ee8122400915cbff18e5f69368fa9eea6145eb` is absent from the destination tree.
- QRCode license blob `150770c0fc2994865ccdbef6662735cc083e780d` is present at `Pisowifi/openwrt/rootfs/www/blazepwifi/vendor/qrcode/LICENSE`; it is not present at the source `ui/vendor/qrcode/LICENSE` path, but the exact license content exists under the runtime vendor path.
- TailAdmin license blob `cb92d4176b21b0594e5a6caf94d79340505e3d33` is present at its destination runtime vendor path.

The separate Android Rental license is outside this PisoWiFi route audit and is not classified as a PisoWiFi omission.

### Source-pin and CI blockers

The intake source pin is 1,854 commits ahead / 22 behind the manifest source_ref; compared with current Experiments main it is 23 ahead / 1,854 behind. The intake flags `source_admission_complete`, `release_authorized`, `hardware_tested`, and `full_ci_tested` are all false. Its 47/14 summary and PR-branch label remain inconsistent with the actual rows/branch.

All five exact-head COE workflows remain CANCELLED: Rental, Hardware & Shared Contracts, PisoWiFi overlay/shell suite, case-collision guard, and Pisonet Windows synthetic CI. **COE #26 remains FROZEN / NO STAGING.** No destination file was copied, moved, overwritten, cherry-picked or staged.

## 4. Other exact-head role CI

| Role / PR | Exact head | Current exact-head evidence |
|---|---|---|
| CORE #252 | `c82705f2de865c89ab733b10efa84f26f56a5cc4` | Build #42698139210 PASS; CORE untouched |
| RENTAL #289 | `68928774d0d7cf65adb26bc6b54199a3159d066c` | Build #43653329229 PASS; native-auth #43653329235 PASS |
| RENTAL #328 | `10fc200b6dbf470a95e679d3acc58aff4ab2a67f` | Full #45622918468 FAIL; API21/23 #45622918364, native-auth #45622918551, APK identity #45622918340 PASS |
| PISONET #255 | `d01fd1642c105b3b0f6cd3343d1c9b67291f6e09` | Windows Release #42462978704 PASS; physical COM/adapter acceptance NOT TESTED |
| HARDWARE #389 | `32547c0ca8d5d64894df95423edcbd19878528f6` | Poll #46611649964 PASS; Native #46611649801 PASS; Full #46611650243 FAIL |
| HARDWARE #390 | `ede0ae2bdfc44197f193a14d875d7beac179cfa3` | Native #46587190311 PASS; Poll #46587190341 FAIL; Full #46587190287 FAIL |
| HARDWARE #392 | `9a203a449d5d42092a92b2bbc80bcf469f72afb6` | Poll #46627588770 PASS 3/3; Native #46627588758 PASS; Full #46627588761 FAIL at handover freshness; 14/14 targets PASS |
| HARDWARE #254 | `4bc1011aa6e130eedb643dd55f4dd8cf54b1bd94` | Header #46527107698, SHA256 #46527107779, Native #46527107695, Build #46527107807 PASS; lab-only |
| QA #290 | `5c29d15994cee1279058f1eca12f2a3180704292` | Windows synthetic #43633486963 PASS |
| QA #292 | `75a3f66d9563e38a0a48b9cf487b0b057a91ea96` | No exact-head workflow |
| RELEASE #291 | `bf339a76964a1abe2412fac45392fe06a8e66418` | No exact-head workflow |

CORE remains reserved and untouched. The automation inventory surfaced a separate enabled hourly PHX-HARDWARE task titled “Blaze Hourly Production Development”; the named CORE continuation was not independently identified by that title. No CORE or HARDWARE source branch was modified by PHX-MASTER.

## 5. Registry, cleanup and safety

- The Library scan covered 1,396 entries in seven pages; no `BLAZE_PROJECT_REGISTRY_v11_20261027.json` or newer correction surfaced.
- No Google Drive file-read connector was exposed in this run. Older registry versions were not substituted; private registry content was not disclosed.
- Cleanup issue #266 remains OPEN / 0-of-7.
- Master local Python suite NOT RUN. The exact-head GitHub Poll/Native/Full results above are actual CI, not local test claims.
- No hardware, payment, signer, secret, production or migration operation was performed.

## 6. Owner actions

1. HARDWARE: refresh `PROJECT_HANDOVER.md` after the latest source/workflow commit so the freshness gate recognizes the actual candidate; update PR #392 description and rerun exact-head Full. Keep coin/relay denied.
2. CORE: publish the authenticated `config_revision` producer semantics and golden vectors on its own branch.
3. QA: independently verify controller parity and the first-pulse source contract on the exact candidate.
4. HARDWARE/CORE/QA: define an authenticated first-pulse sequence; do not turn an idle deny-only poll edge into credit.
5. COE integration owner: reconcile 46/15 vs 47/14, map the voucher test, correct stale test hashes and destination branch label, disposition 145 source tests, resolve the two missing license blobs, map/exclude all 103 uncovered paths, and rerun all five workflows at the exact candidate SHA.
6. Registry custodian: provide authorized v11 and newer corrections through an accessible Drive connection.
7. Repository administrator: establish protected branches/required checks and resolve cleanup #266.

**Final disposition:** HARDWARE #392 = SOURCE PRESENT / POLL + NATIVE CI VERIFIED / FULL HANDOVER BLOCKED / IDLE FIRST-PULSE STILL DISCARDED / PHYSICAL ACCEPTANCE NOT TESTED. COE #26 = FROZEN / NO STAGING. PRODUCTION = NO-GO.
