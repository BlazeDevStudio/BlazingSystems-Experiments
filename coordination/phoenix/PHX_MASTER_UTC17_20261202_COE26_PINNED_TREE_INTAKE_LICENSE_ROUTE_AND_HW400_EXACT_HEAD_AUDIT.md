# PHX-MASTER UTC17 — pinned migration provenance, current role CI and automation ownership

**Audit timestamp:** 2026-12-02T17:03:28Z  
**Role:** PHX-MASTER / coordination, architecture contracts, integration provenance  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**Branch at audit start:** `phoenix/master-coordination@ff5629c973ee0d17991d53bc4f35003fee2d9198`  
**PR:** [#288](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/288) OPEN / DRAFT / UNMERGED

## 1. Source instructions and scope

Re-read uploaded `00_MASTER_PROJECT_PHOENIX(1).txt`, `README_FIRST(9).md`, `COMMUNICATION_PROTOCOL(10).md`, Experiments root `AGENTS.md`, Cloud Artifact Policy and Cloud Storage Handover, live #172/#266, current Master branch/PR, role routing, role PRs/CI, COE main and PR #26.

PR #288 had 367 changed paths, all under `coordination/phoenix/`. Its base is `main@f4e8a891aed8af86d5fd315d28750a0ac3a7372b`; live main is `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5`. Exact compare shows one unrelated commit adding `promp CallerID` (+943 lines). No rebase, retarget or merge.

## 2. Exact refs

| Ref | SHA |
|---|---|
| Experiments main | `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5` |
| Legacy development | `aad3aade72c1156eecba1fed30907c6d0283b2c5` |
| Active v0.6 comparison | `2fbd2475e9f54878c316fa7cea2f228386b0e859` |
| Master branch | `ff5629c973ee0d17991d53bc4f35003fee2d9198` |
| COE main | `a6513ab4412b4c014eee2863e45cbe32d06cb243` |
| COE PR #26 candidate | `b382d233ff06c8791b1028bed3c617cc7b670d12` |

Branch metadata reports `protected=false` for Experiments main, legacy development, active v0.6 and COE main. Master branch protection was not separately verified; effective rules require administrator confirmation.

## 3. Role ownership and exact-head CI

| Role | PR / exact head | Evidence |
|---|---|---|
| CORE | #252 / `c82705f2` | Build PASS [#42698139210](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/42698139210). CORE retains authenticated producer/golden-vector ownership. |
| RENTAL | #289 / `68928774` | Build PASS [#43653329229](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43653329229); native-auth PASS [#43653329235](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43653329235). |
| RENTAL | #328 / `10fc200b` | Build FAIL [#45622918468](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918468); focused API/auth/identity checks PASS [#45622918364](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918364), [#45622918551](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918551), [#45622918340](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918340). |
| PISONET | #255 / `d01fd164` | Windows Release PASS [#42462978704](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/42462978704); physical COM NOT TESTED. |
| HARDWARE | #254 / `aeade756` | Build, SHA compatibility, Native synthetic and controller-header checks PASS [#46876319967](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46876319967), [#46876319693](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46876319693), [#46876319729](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46876319729), [#46876320015](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46876320015); Native LAB ONLY. |
| HARDWARE | #283 / `4dd0b01b` | Build FAIL [#45057637196](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45057637196); quarantine append/readback PASS [#45057637178](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45057637178). Helper has no active callsite; not end-to-end acceptance. |
| HARDWARE | #400 / `abcde86f` | Source-contract fix `595daf75`, workflow path commit `d0cbd0b8`, and current head `abcde86f` have NO exact-head Actions runs. Issue #177 [#7352390491](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/issues/177#issuecomment-7352390491) says CI NOT RUN. Prior Full parity failure at `4c62ad2` is historical, not current-head CI. |
| QA | #290 / `5c29d159` | Synthetic Windows Release PASS [#43633486963](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43633486963); native COM NOT INVOKED. |
| QA | #292 / `75a3f66d` | No exact-head run; base `b1ca02e2` is stale vs current Master `ff5629c973ee0d17991d53bc4f35003fee2d9198`. QA owns refresh/retest. |
| RELEASE | #291 / `bf339a76` | No exact-head run returned; mergeable=false. |

**HARDWARE owner action, not performed by MASTER:** current #400 head is `abcde86f0768f128151d7185916489db8278d541`, but its UTC16 handover still records `d0cbd0b8` as current branch HEAD. The #400 PR body references #254 at `4bc1011a`, while live #254 is `aeade756`. HARDWARE must refresh its own records and run exact-head Poll, Native and Full. MASTER did not edit #400, #177 or Hardware source.

## 4. COE #26 exact pinned-source audit — FROZEN / NO STAGING

**Source:** Experiments commit `6d4c9b487af4d768c4d7627654d119417fcc6e00`, project tree 1,445 blobs. Its rootfs tree `f4a923aaacf1374e90c7bab5f335efe6c6ec55cf` and tests tree `7e3b16f2a981c1c8ecab3b1da0d34a82b4e44f17` match the intake's recorded tree pins.

**Destination:** COE candidate `b382d233ff06c8791b1028bed3c617cc7b670d12`, Pisowifi subtree 95 blobs. COE main `a6513ab` contains only three entries: `README.md`, `Pisonet/`, `Pisonet/README.md`.

### Runtime intake

`Pisowifi/SOURCE_INTAKE.json` blob `1b9018ff944f7f673934d0fc2a97e0a0090d3f5f` has 61 runtime rows. All **61/61** source blobs, destination blobs and modes were verified against exact source and candidate Git trees.

- Row-derived: 46 byte-identical / 15 derived.
- Summary claims: 47 identical / 14 derived.
- The summary is stale by one in each category. The owner must regenerate it from rows.

### Test identity

| Comparison | Result |
|---|---:|
| Source / destination tests | 149 / 19 |
| Same relative path | 4 |
| Exact blob + mode | 2 |
| Different same-path | 2 (`config.sh`, `integration.sh`) |
| Source-only / destination-only | 145 / 15 |

### Licensing

Source project tree has 9 LICENSE/NOTICE paths; candidate Pisowifi tree has 4. All 4 mapped destination artifacts are exact blob/mode matches. Five source paths are absent:

- `android/BlazeRentalLauncher/LICENSE`
- `android/BlazeRentalLauncher/assets/license.html`
- `tests/vendor/jsqr-1.4.0/LICENSE`
- `ui/vendor/qrcode/LICENSE`
- `ui/vendor/tabler/LICENSE`

### Route coverage

Manifest `OWNERSHIP_ROUTES.json` blob `e4db324315a1b3543fec17a148fbf960170fcb29` is `DRAFT_REVIEW_ONLY` with 11 routes. Of 205 changed paths: 102 are covered by eligible selective/reimplementation routes; 96 have no eligible/manual match; 7 are manual-only; 12 also match the broad manual prefix but already have a specific eligible route; zero eligible-route ambiguities. Therefore 103 paths are not eligible for copy (96 unmatched + 7 manual-only). The broad Rental prefix is not copy-safe.

The route manifest source_ref `f4e8a891...` is stale against live main `6be5d19b...`; its candidate pin matches #26. SOURCE_INTAKE's destination branch `feature/pisowifi-cleanup-stabilization` is stale against live candidate branch `integration/ecosystem-nonproprietary-candidate-20261111`. Historical source commit `6d4c9b...` remains the explicit intake pin; do not silently repin.

All five candidate workflows are CANCELLED: [#43096752563](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43096752563), [#43096752800](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43096752800), [#43096752557](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43096752557), [#43096752609](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43096752609), [#43096752632](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43096752632).

No staging, copy, move, overwrite, cherry-pick, source-pin rewrite, destination write or shop-install approval. COE #26 remains OPEN / DRAFT / UNMERGED / FROZEN.

## 5. Automation ownership and storage access

Automation inventory identifies active `Blaze Hourly Production Development` as PHX-HARDWARE. Exact title `Blaze Production Continuation` was not returned. CORE remains reserved and untouched under the explicit boundary; no CORE source, PR, issue or automation was changed.

Experiments `AGENTS.md` and linked Cloud Artifact Policy / Cloud Storage Handover were read. Private Drive registry v11/newer corrections were not recovered: no Google Drive read connector is exposed. A full Library inventory (1,422 items, 8 pages) contains registry v3-v7 only; no v11. No older snapshot was substituted and no private registry contents or Drive IDs were published.

COE `AGENTS.md` returns 404 on main and candidate.

## 6. Tests, execution and blockers

**Executed:** non-truncated recursive Git-tree reads; exact source/destination blob+mode checks for all 61 runtime rows; test-tree identity comparison; license inventory; route coverage calculation; exact PR-head CI lookup; branch/base comparison. These are read-only audit assertions, not the Master repository test suite.

**Not run:** Master unit/Python suite; no Master Actions run returned for starting HEAD `ff5629c973ee0d17991d53bc4f35003fee2d9198`; current #400 exact-head Poll/Native/Full; physical GPIO/COM; power-cut tests; 30-device/24-hour soak.

Cleanup #266 remains OPEN; MASTER's canonical/duplicate/dead-code inventory is incomplete and its checkbox remains unchecked. Financial #31/#32, physical acceptance #34 and independent witness #43 remain OPEN.

## 7. Next exact actions

1. HARDWARE: correct its UTC16 handover and #400 PR cross-reference; run exact-head Poll, Native and Full on `abcde86f`; update #177 in place.
2. CORE: publish authenticated register/poll response semantics and golden vectors; CORE remains owner.
3. QA: refresh #292 onto current Master base and independently resolve controller parity.
4. COE owner: regenerate intake summary from 61 verified rows, correct destination branch metadata, reconcile 145 source-only/15 destination-only tests, five missing licenses and 103 paths not eligible for copy.
5. Registry custodian: provide authorized Drive v11 and newer corrections.
6. Repository administrator: verify effective branch protection.
7. MASTER: continue the complete canonical/duplicate/dead-code inventory for #266; do not mass-move or delete source.

**No merge, rebase, release, firmware flash, secret provisioning, real payment operation, physical test, destination staging or financial migration occurred. Strict NO CODEX. PRODUCTION NO-GO.**
