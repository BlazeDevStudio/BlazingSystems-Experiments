# PHX-MASTER UTC02 — denied-pulse fail-closed contract, exact-head CI and COE #26 route revalidation

**Updated:** 2026-12-02T02:18:09Z  
**Role:** PHX-MASTER — coordination, architecture/interface contracts, migration provenance and integration matrices only.  
**Execution policy:** STRICT NO CODEX.

## Executive disposition

A bounded Master-only audit and documentation/test improvement is ready on the existing draft PR #288. The new source-grounded finding is that HARDWARE #397's current Full run is terminal **FAIL at QA-owned Controller protocol parity**, while the exact job readback shows **14/14 target/platform builds PASS**. The current HARDWARE PR body still reports 10/14 with four targets running; HARDWARE must refresh its own PR body and append-only handover. MASTER does not edit Hardware files.

COE #26 remains **FROZEN / NO STAGING**. Its current 205-path route coverage was recomputed from the live PR file list: 102 covered, 103 uncovered, zero ambiguous. The route manifest is still draft-only, its source pin is stale, and the intake's aggregate exact/derived count contradicts its detailed runtime rows.

**PRODUCTION NO-GO.** No source-owner branch, COE destination, payment system, secret, signer, hardware, release or production state was changed.

## 1. Instructions and live source-of-truth reads

Read this activation:
- Uploaded `00_MASTER_PROJECT_PHOENIX(1).txt`.
- `README_FIRST`.
- `COMMUNICATION_PROTOCOL` (BLAZE-COMMS/1).
- Current Experiments `AGENTS.md` and default-branch README.
- Live control-plane issue #172, cleanup issue #266, PR #288, the current Master coordination documents and ownership manifest.
- Current role PR metadata and exact-head CI for CORE, RENTAL, PISONET, HARDWARE, QA and RELEASE.
- COE main, PR #26, candidate intake/map/provenance documents and exact-head workflows.
- Public `BLAZE_CLOUD_ARTIFACT_POLICY.md` and `BLAZE_CLOUD_STORAGE_HANDOVER.md` from `BlazeDevStudio/BlazingSystems` main.

The private Drive `BLAZE_PROJECT_REGISTRY_v11_20261027.json` and newer corrections were **NOT RECOVERED**: no Google Drive read connector is exposed, and exact-title Library search did not return v11. Older registry snapshots were not substituted. No private IDs or registry contents were copied to public GitHub.

## 2. Exact refs at the start of this Master change

| Ref | Exact SHA |
|---|---|
| Experiments default `main` | `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5` |
| Legacy development `blazepwifi-v0.5.3-development` | `aad3aade72c1156eecba1fed30907c6d0283b2c5` |
| Active v0.6 `blazepwifi-v0.6.0-audit-foundation` | `2fbd2475e9f54878c316fa7cea2f228386b0e859` |
| Master branch parent | `1dc2261fecf988a75855d45b58f8fa85e223cdca` |
| COE default `main` | `a6513ab4412b4c014eee2863e45cbe32d06cb243` |
| COE PR #26 candidate | `b382d233ff06c8791b1028bed3c617cc7b670d12` |

PR #288 was OPEN / DRAFT / UNMERGED at its starting head `1dc2261fecf988a75855d45b58f8fa85e223cdca`, based on `main@f4e8a891aed8af86d5fd315d28750a0ac3a7372b`. The base is one unrelated commit behind live main. It had 349 changed paths, all under `coordination/phoenix/`; no rebase, retarget or merge was performed.

Branch metadata reports `protected=false` for Experiments main, legacy development, active v0.6 and Master. Repository rulesets list is empty. An administrator must establish and independently verify branch protection and required checks.

## 3. HARDWARE #397 — source contract and exact-head CI

### Lineage and source identities

- Current docs head: `e662b4b3669b13325f57808d1f27710059f6a89f`.
- Source/test head: `a1fe2414f2b7520521738408b10b1b273a2b6f35`.
- Exact base: HARDWARE #396 at `460cb25bab8f39df06cbc823be48a92c19dc3710`.
- The two-commit compare from predecessor `c87a0a58564a35fdcfd4dcdaa62f440a7604df0c` to source/test head `a1fe2414...` changed only the two Python source-contract/mutation files. The subsequent docs-only successor `e662b4b3...` updated four canonical handover paths.
- ESP8266 sketch blob: `979f5620dc360c3f705a8892b125ff4c8a00c01f`.
- ESP32 sketch blob: `35f98c19d7661e2e8684b8036a5d36acf6e250c6`.
- Source-contract test blob: `5e21732bccccfbea033ed71fe95cd9a3d38767a9`.
- Mutation test blob: `e4be754d9713096ba5e5fa732b2abd2b8bf234bf`.

### Verified deny-first behavior

Both sketches' `processCapturedCoinPulses()` paths use the same guard:

```cpp
if (!insertMode || !fsReady || !activeTarget.length()) {
    failClosedCoinCapture("CRITICAL: unexpected pulse while admission denied; no credit; manual reconciliation required.");
    return;
}
```

The exact source-contract test requires both the fail-closed call and the immediate return. The return prevents a denied pulse from falling through into pending-pulse accumulation or a credit path. The mutation suite now rejects the denied-pulse-fallthrough mutation.

`failClosedCoinCapture()` currently sets in-memory `fsReady=false` and `pendingReady=true`, denies remote control/outputs and emits a Serial diagnostic. It does **not** create a durable quarantine record or replay-resistant financial journal. This is a current-boot-only latch; a reboot cannot reconstruct it from a durable record. Serial output is not durable evidence. No credit is granted and manual reconciliation is required.

### Exact docs-head CI

| Gate | Run | Result |
|---|---:|---|
| Poll | [#46793514450](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46793514450) | PASS 3/3 |
| Native synthetic journal gate | [#46793514353](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46793514353) | PASS — synthetic only |
| Full | [#46793514372](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46793514372) | TERMINAL FAIL — Controller protocol parity, validation job `143161935468`, step 14 |

Full-run handover freshness and CI-0701 passed. Exact job readback confirms **14/14 target/platform builds PASS**. The failing command is `sh experiment/openwrt/BlazePwifi/tests/controllers.sh` (exit 1). Update bundle, simulations, signing handoff and release/publication jobs were skipped after parity failure.

The current #397 PR description still reports 10/14 targets with four running; that statement is superseded by the terminal job list. The Hardware-owned issue #177 body still carries the prior #396 checkpoint. HARDWARE must refresh its own PR description and append-only handover to the exact #397 head and 14/14 result.

The parity blocker remains separate from the denied-pulse guard: `tests/controllers.sh` requires `config_revision`; the current ESP8266 and ESP32 sketch blobs each contain zero occurrences. Do not add a dummy field or weaken the assertion.

**Ownership:** HARDWARE owns firmware implementation and handovers; QA owns independent deny-only parity assertions; CORE owns authenticated controller response semantics and golden vectors; MASTER owns only the cross-role contract and integration sequencing. No Hardware file or issue was edited by MASTER.

Coin/relay remain DENIED. Physical GPIO/electrical acceptance, LittleFS power-loss recovery, 150 real power cuts and 30-device/24-hour soak remain NOT TESTED.

## 4. Other role PR and exact-head CI refresh

| Role | PR / head prefix | Exact-head result |
|---|---|---|
| CORE | #252 `c82705f2` | Build PASS |
| CORE | #248 `a1f80f30` | Build FAIL |
| RENTAL | #289 `68928774` | Build + native-auth PASS |
| RENTAL | #328 `10fc200b` | Build FAIL; API21/23, native-auth and APK identity PASS |
| PISONET | #238 `0496482a` | Windows Release PASS |
| PISONET | #255 `d01fd164` | Windows Release PASS; physical COM NOT TESTED |
| HARDWARE | #239 `d83b715b` | Native + build PASS |
| HARDWARE | #254 `4bc1011a` | Focused, SHA256 compatibility, Native and build PASS |
| HARDWARE | #393 `da107d04` | Poll + Native PASS; Full FAIL |
| HARDWARE | #394 `dec0b7a4` | No exact-head run returned |
| HARDWARE | #395 `e9d6497c` | Poll PASS; Full FAIL |
| HARDWARE | #396 `460cb25b` | Poll PASS; Full FAIL |
| HARDWARE | #397 `e662b4b3` | Poll + Native PASS; Full terminal FAIL after 14/14 target builds PASS |
| QA | #290 `5c29d159` | Synthetic Windows Release PASS; native COM NOT INVOKED |
| QA | #292 `75a3f66d` | No exact-head run returned |
| RELEASE | #291 `bf339a76` | No exact-head run returned |

CORE remained reserved and untouched. The visible automation inventory returned a PHX-HARDWARE continuation; the exact user-designated title `Blaze Production Continuation` was not returned. No CORE issue, branch, automation or source was changed or reassigned.

## 5. COE #26 — route, intake, import, license and CI gate

Current COE refs: main `a6513ab4412b4c014eee2863e45cbe32d06cb243`; PR #26 candidate `b382d233ff06c8791b1028bed3c617cc7b670d12`; 205 changed paths.

The unchanged Master `OWNERSHIP_ROUTES.json` blob `e4db324315a1b3543fec17a148fbf960170fcb29` remains 11 routes / `DRAFT_REVIEW_ONLY`; PHX-MASTER target is null. Source pin f4e8a891 DIFFERS from live main 6be5d19b; destination candidate pin MATCHES PR #26. Recomputed route coverage: **102/205 covered, 103 uncovered, 0 ambiguous (49.76%)**.

The current `Pisowifi/SOURCE_INTAKE.json` blob `1b9018ff944f7f673934d0fc2a97e0a0090d3f5f` still pins historical source commit `6d4c9b487af4d768c4d7627654d119417fcc6e00` and destination branch `feature/pisowifi-cleanup-stabilization`, not the current PR #26 branch `integration/ecosystem-nonproprietary-candidate-20261111`. Its 61 detailed runtime rows count 46 byte-identical / 15 derived, while the aggregate summary says 47 / 14. Source admission, full CI, hardware testing and release authorization are all false.

The last complete live-main tree audit at these unchanged refs counted 2,341 source entries and 286 destination entries. Its detailed source/destination blob, import-completeness, test-identity and license/notice gaps are carried forward from the UTC00 report; the full blob enumeration was not repeated in this tick. Source tests were 149 vs destination 19, with 145 source tests lacking destination identity/disposition. Five license/notice paths remain unresolved. No license clearance is inferred.

All five exact-head COE workflows remain CANCELLED:
- [Rental #43096752563](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43096752563)
- [Hardware #43096752800](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43096752800)
- [PisoWiFi #43096752557](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43096752557)
- [Case-collision #43096752609](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43096752609)
- [Pisonet #43096752632](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43096752632)

**Disposition: FROZEN / NO STAGING.** No route repin, copy, move, cherry-pick, overwrite, migration, license admission or destination write.

## 6. Master tests and execution truth

- Local Python unittest of exact fetched Master route-verifier/test blobs: **15/15 PASS**. Verifier blob `b0fad4349fc0208716518be92965829405678c2e`; test blob `904b6c11733c90117fa25694488b587d5c4b3428`.
- A new focused documentation-contract test is added with §7.70 to ensure the denied-pulse return, non-durable boundary, ownership split, exact CI status and production NO-GO remain explicit. Its local execution result is recorded in the final checkpoint.
- Full Master suite and Master GitHub Actions: NOT RUN.
- No subsystem tests were invoked by MASTER. GitHub Actions cited above belong to their respective owner PRs.
- No physical test, flash, payment operation, signer provisioning or production migration occurred.

## 7. Governance and next owner actions

1. HARDWARE: refresh #397 PR description and append-only handover to exact docs head e662b4b3 and terminal 14/14 target result; preserve the Controller parity failure.
2. QA + CORE: resolve the authenticated `config_revision` contract and independent deny-only parity without a placeholder or weakened assertion.
3. Repository administrator: enable and independently verify required branch protections/checks for default, development and Master branches.
4. COE owner: reconcile source/destination pins, 103 uncovered paths, test identities, import completeness and license/NOTICE provenance before any staging proposal.
5. Registry custodian: provide authorized access to private Drive v11 and newer corrections. Do not substitute an older snapshot.
6. MASTER: continue the cleanup-first canonical/dead-file inventory; cleanup #266 remains OPEN / 0-of-7.

**Final disposition:** PR #288 remains draft and unmerged; COE #26 remains frozen; all subsystem ownership boundaries are preserved. Strict NO CODEX. **PRODUCTION NO-GO** until independent protected signing/anti-rollback witness, crash-atomic durable financial state, reversible migration tests, independent QA, native acceptance, 150 real power cuts, 30-device/24-hour soak and owner-authorized release gates are independently evidenced.
