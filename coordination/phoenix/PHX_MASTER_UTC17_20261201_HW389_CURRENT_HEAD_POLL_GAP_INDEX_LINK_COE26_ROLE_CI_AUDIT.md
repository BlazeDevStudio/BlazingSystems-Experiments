# PHX-MASTER UTC17 — 2026-12-01 #389 first-pulse gap, index-link repair, COE #26 and role CI

**Task:** PHX-MASTER-20261130T17Z-HW389-POLL-GAP-INDEX-LINK-COE26-001  
**Starting Master:** `phoenix/master-coordination@2b346e8f5e53f6eb345b86b8a431cb8339e88d9e`  
**Disposition:** PR #288 OPEN/DRAFT/UNMERGED; COE #26 FROZEN/NO STAGING; PRODUCTION NO-GO. Strict NO CODEX.

## Instructions and live refs
- Re-read uploaded `00_MASTER_PROJECT_PHOENIX(1).txt`, `README_FIRST(20261114-191912).md`, `COMMUNICATION_PROTOCOL(20261114-191925).md`, Experiments `AGENTS.md`, root README, current Master coordination docs, issue #172, cleanup #266, P0 #177, PR #288, role PRs/CI, COE main and PR #26.
- `AGENTS.md` blob `d8777e3b58efc41caa5aa3c969c932aee9103d5f`; root README blob `feb909e3f74ffb7b5b22df50399ccd127ada3b95`.
- Cloud artifact policy `5e503925750c4e511314e4b7624579d82f60aae2` and storage handover `a15f14cb3baf46424b820e1a921462794422f06b` require the private registry/sync ledger before mirror work.
- Private `BLAZE_PROJECT_REGISTRY_v11_20261027.json` and newer corrections NOT RECOVERED. No Drive connector surfaced; Library search did not return the registry. No older snapshot substituted; no private content/IDs published.
- #172 OPEN. Latest Master checkpoint #7285340573; latest Hardware pointer #7286949931 still references #389 docs head 33195eb5. No Master UTC17 checkpoint existed before this run.
- Cleanup #266 OPEN / 0-of-7 accepted. P0 #177 OPEN; latest issue body pins #389@065625d4 but says 13/14 target jobs and Android in progress, while current exact jobs show 14/14.
- Automation inventory: this Master automation enabled; separate `Blaze Hourly Production Development` active. Exact title `Blaze Production Continuation` not surfaced. CORE remains reserved; no CORE source or automation changed.

## Exact branch and manifest state
| Ref | SHA |
|---|---|
| Experiments main | `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5` |
| Experiments development | `aad3aade72c1156eecba1fed30907c6d0283b2c5` |
| Master before update | `2b346e8f5e53f6eb345b86b8a431cb8339e88d9e` |
| PR #288 base | `main@f4e8a891aed8af86d5fd315d28750a0ac3a7372b` |
| COE main | `a6513ab4412b4c014eee2863e45cbe32d06cb243` |
| COE #26 | `b382d233ff06c8791b1028bed3c617cc7b670d12` |

`OWNERSHIP_ROUTES.json` remains blob `e4db324315a1b3543fec17a148fbf960170fcb29`: 11 routes, `DRAFT_REVIEW_ONLY`, PHX-MASTER target null. No route changed. Main is one commit ahead of PR #288's base (`promp CallerID`, 943 lines); no rebase/retarget/merge.

Experiments main/development and COE main report `protected=false`; ruleset lists empty; classic protection reads 403; effective Master protection UNKNOWN. No settings changed.

## HARDWARE #389 — exact current head and P0 boundary
| Ref | SHA |
|---|---|
| Docs/PR head | `065625d431162faae03e96f1615680e338fc0c3e` |
| Source/test | `85f25ceb3e0b946ba0cb7fd0a4bc85fcde2ef33a` |
| Runtime guard | `95ca6c7d737f5b313b0698fa3117cfb675ccb6c0` |
| Parent #388 | `490c71e67c75a9c33b430759459d87689c7c244e` |
| ESP8266 sketch blob | `b21e903e701f31f73b65caa132117273694cd992` |
| ESP32 sketch blob | `4b80f2b9695f7170d3eebb8707fa2109f30d2f31` |
| Host lab blob | `657ed39f058a74ae70fd7b3d83ac6ff350f0f847` |

Latest #389 commit changes only handover/evidence docs. Both sketches defer synchronous `post("poll")` when `insertMode` is already active, `pendingPulses != 0`, or `pendingReady` is true. The unauthenticated poll response remains discarded; deny-before/after remains. No firmware change in the latest docs commit, API, credit/relay, NVS schema, finance, signer, witness or COE destination change.

**P0 remains open:** in idle state both sketches still run synchronous `post("poll")` before first `digitalRead(runCoinPin)`; neither has a coin GPIO ISR/interrupt capture path. The host model: poll due 1502 ms, 3500 ms blocking wait, synthetic 40 ms first pulse at 2000 ms; idle 0 samples/1 poll, nonblocking reference 20/20, already-active window 20/20. SIMULATED only, not physical GPIO evidence.

Exact current-head CI: Push Poll #46478200508 PASS 3/3; PR Poll #46478209113 PASS 3/3; Native #46478209260 PASS; Build #46478209213 completed FAILURE at QA-owned Controller protocol parity. CI-0701 and handover freshness passed; all 14/14 target/platform jobs passed; downstream update/simulation/signing/release/candidate/publication stages skipped.

Previous docs-head Full #46477143896 at 33195eb5 also failed Controller protocol parity with 14/14 target jobs PASS. Earlier source-head Full #46476370152 failed handover freshness and produced no parity result.

PR #389 body pins current 065625d4 and records 14/14. P0 #177 pins 065625d4 but still says 13/14/Android in progress; Hardware must correct that. Latest #172 Hardware pointer #7286949931 still references 33195eb5.

CORE owns authenticated `config_revision` producer semantics; HARDWARE owns consumers/scheduling; QA owns independent parity assertions; MASTER owns cross-role contract coordination only. No dummy field or weakened QA. Coin/relay remain DENIED.

## Other exact-head role CI
| Role/PR | Head | Evidence |
|---|---|---|
| CORE #252 | `c82705f2` | Build #42698139210 PASS; owner-reserved, untouched. |
| RENTAL #289 | `68928774` | Build #43653329229 + native-auth #43653329235 PASS. |
| RENTAL #328 | `10fc200b` | Build #45622918468 FAIL; API21/23, native-auth, APK identity PASS. |
| PISONET #255 | `d01fd164` | Windows Release #42462978704 PASS; native COM NOT TESTED. |
| HARDWARE #386 | `a778e12f` | Poll #46402104131 + Native #46402104117 PASS; Build #46402103951 FAIL parity. |
| HARDWARE #388 | `490c71e6` | Poll #46454260498 PASS; Build #46454260483 FAIL parity; 14/14 targets PASS. |
| HARDWARE #389 | `065625d4` | Push/PR Poll #46478200508/#46478209113 PASS; Native #46478209260 PASS; Build #46478209213 FAIL parity; 14/14 targets PASS. |
| QA #290 | `5c29d159` | Windows synthetic #43633486963 PASS; not native. |
| QA #292 | `75a3f66d` | No exact-head workflow returned. |
| RELEASE #291 | `bf339a76` | No exact-head workflow returned. |

PR #387 remains OPEN/DRAFT at `e4bee033e4018392f16547a0d0cdc70b027030be`, based on Master@`abb998b13e210b0829bcb1e12c329abc90cc84c5`, seven Master-owned paths, body labels it a “Codex review submission”, no exact-head CI. Unaccepted; no code reused, cherry-picked, rebased or merged.

## COE #26 — frozen
COE main/#26 remain `a6513ab4412b4c014eee2863e45cbe32d06cb243` / `b382d233ff06c8791b1028bed3c617cc7b670d12`. Prior exact recursive tree/blob/mode/test/license audit remains applicable at unchanged pins; not repeated in full this run. Findings: trees 2,391/286; runtime 61/61; actual 46 identical/15 derived vs 47/14; 15 derived tests vs 14 map rows; missing voucher journal row; two stale hashes; wrong destination branch; five source legal paths absent; incomplete separate Hardware firmware/test provenance. Candidate overlap #27 21, #35 4, #45 3, #49 0. All five #26 workflows CANCELLED.

**FROZEN / NO STAGING.** No destination copy, move, overwrite, cherry-pick or staging; no blanket legal clearance.

## Master documentation work
Current `INDEX.md` UTC16 link pointed to nonexistent `PHX_MASTER_UTC16_20261201_HW388_CURRENT_HEAD_PR387_CODEX_BOUNDARY_COE26_REVALIDATION.md`. Actual report exists as `PHX_MASTER_UTC16_20261201_HW388_CURRENT_HEAD_ROLE_CI_COE26_AND_PARALLEL_MASTER_PR_AUDIT.md`; link repaired.
Seven paths changed/added, all under `coordination/phoenix/`: INDEX, ROLE_ASSIGNMENTS, INTEGRATION_MATRIX, ARCHITECTURE_CONTRACTS, AUDIT_SUMMARY, REPOSITORY_ROUTING and this report. Ownership manifest unchanged.

## Tests and blockers
- GitHub recursive Master tree: 2,662 entries, not truncated.
- Source inspection of both #389 sketches and host lab; guard/order/first-pulse gap/config_revision absence checked at exact source/test head.
- Link/route assertions are source-derived checks, not Master test suite.
- Ordinary `git ls-remote` failed DNS resolution for github.com; no checkout. `verify_coordination.py`, architecture tests and full Master suite NOT RUN; no dedicated Master CI.
- Branch protection and private Drive registry remain blocked. No private data published.
- No merge, release, signer, secrets, firmware flash, physical test, real payment operation, financial migration or customer cutover.

## Next actions
1. HARDWARE correct #177's 13/14 count to 14/14 and refresh the stale #172 pointer to #389@065625d4.
2. CORE/HARDWARE/QA decide nonblocking poll versus approved interrupt capture; resolve authenticated config_revision parity without decoys.
3. COE owner correct intake/map/test/legal/Hardware provenance and rerun all five #26 workflows before staging review.
4. Repository administrator establish and independently read back protected branches.
5. Registry custodian provide authorized private v11/newer corrections via Drive-capable connection.
6. Provide network-enabled ordinary checkout for Master tests.

**PRODUCTION NO-GO:** independent protected signing/anti-rollback witness, crash-atomic durable financial state, reversible migration tests, independent QA, native acceptance, 150 real power cuts, 30-device/24-hour soak and owner-authorized release gates remain mandatory.