# PHX-MASTER UTC08 — HARDWARE #391 first-pulse capture review

**Observed:** 2026-12-01T08:36Z  
**Role:** PHX-MASTER — coordination, architecture/interface contracts, migration provenance and integration matrices only.  
**Disposition:** ACTIVE / PR #288 DRAFT / COE #26 FROZEN / PRODUCTION NO-GO. Strict NO CODEX.

## 1. Live refs re-read

| Ref | Exact SHA / state |
|---|---|
| Experiments `main` | `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5` |
| Experiments legacy development `blazepwifi-v0.5.3-development` | `aad3aade72c1156eecba1fed30907c6d0283b2c5` |
| Master PR #288 branch `phoenix/master-coordination` | `cfda34c9e570e7a8a0612f1a286d1d46074b6a6c` |
| Master PR #288 base | `main@f4e8a891aed8af86d5fd315d28750a0ac3a7372b` |
| COE `main` | `a6513ab4412b4c014eee2863e45cbe32d06cb243` |
| COE PR #26 | `b382d233ff06c8791b1028bed3c617cc7b670d12` |
| Routing manifest | `OWNERSHIP_ROUTES.json` blob `e4db324315a1b3543fec17a148fbf960170fcb29` |
| Root `AGENTS.md` | blob `d8777e3b58efc41caa5aa3c969c932aee9103d5f` |

PR #288 remains OPEN / DRAFT / UNMERGED with 327 changed paths, all under `coordination/phoenix/`. Its base remains one unrelated commit behind live main; no rebase or retarget was performed.

The routing manifest remains 11 routes, `DRAFT_REVIEW_ONLY`, with PHX-MASTER destination null. No route or ownership was changed.

## 2. HARDWARE first-pulse child PR #391

[PR #391](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/391) is OPEN / DRAFT / UNMERGED at head `5e135426080c7918590098944e488f4466449bb9`, branch `phoenix/hw-first-pulse-capture-20261201-utc06`. Its recorded base is #389 at `65af8f4592ba58477f39088e96421a51c3563ab4`.

The current parent #389 head is `68234f857bdbfa9ed1b65ee36cbb1e964612298a`. GitHub compare reports the #391 branch as **diverged: 18 commits ahead / 8 behind**, merge base `65af8f4592ba58477f39088e96421a51c3563ab4`. The eight missing parent commits include the current #389 handover and poll-lab updates. HARDWARE must restack/reconcile its own child; MASTER did not rebase it.

### Exact-head CI

| Workflow | Run | Result |
|---|---:|---|
| Poll / ISR capture | [#46594695314](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46594695314) | **FAIL** — exact-source job fails at startup guard; capture lab skipped |
| Native synthetic journal | [#46594695316](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46594695316) | **PASS** |
| Full | [#46594695472](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46594695472) | **FAIL** — controller protocol parity, step 14; 14/14 target/platform jobs pass; downstream release/simulation/signing stages skipped |

Poll failure is source-specific: `poll_preflight_inhibit_lab.py:659` requires `configureRuntimePins → denyRemoteControl → setupPortal → connectSta`. Both sketches currently call `coinPulseCapture.begin(...)` between pin configuration and `denyRemoteControl()`. The deny-only outputs are therefore not established before ISR registration. Required owner correction: configure pins, deny outputs, attach ISR, then start portal/network; update the source guard to allow that safe ordering.

Full parity remains unresolved: both current candidate sketches contain no `config_revision`, while QA `tests/controllers.sh` requires it. CORE owns the authenticated producer contract; HARDWARE owns consumers; QA owns independent assertions. No placeholder field or weakened assertion is acceptable.

### Source-level architecture review

Both board copies of `CoinPulseCapture.h` have the same blob `d4a436a90ea88342cb644f82023660c1c2303090`. The queue is bounded at 20 entries and exposes overflow, but it stores only a count and overflow flag; `drain()` returns no per-edge timestamps. `processCapturedCoinPulses()` then sets `lastEdge=millis()` while replaying every drained count. Separate pulse bursts captured during one blocked poll can therefore lose their original group boundaries and be collapsed into one loop-side pulse group.

The synthetic queue model checks one edge during a poll, a 20-edge group, 21-edge overflow, debounce and millis rollover. It does **not** test two distinct pulse groups separated by more than `runPulseGroupMs` during the same blocked wait. Add a bounded per-edge timestamp/sequence representation or another explicit boundary-preserving design, plus a regression proving separate bursts remain separate.

The current poll path is deliberately deny-only: it runs only while `!insertMode && pendingPulses==0 && !pendingReady`, calls `denyRemoteControl()` before and after synchronous `post("poll")`, discards the response, then drains. The consumer discards captured edges whenever `!insertMode` or storage/target/pending state is not admissible. Thus this branch demonstrates bounded ISR capture and fail-closed behavior, but it does **not** yet establish an end-to-end paid first-pulse path or durable admission. Captures during the idle deny-only poll are discarded, not credited or durably queued.

Positive safety property retained: `failClosedCoinCapture()` clears storage readiness, latches pending state, calls `denyRemoteControl()`, and logs the failure from loop context on overflow/capacity/target/journal failures.

### PR description and handover freshness

The PR #391 description still calls the branch test-first with no firmware implementation, while the exact current diff includes the ESP8266/ESP32 capture headers and firmware changes. Its handover now contains an implementation update but still says no exact-head Actions result was returned. The current exact-head Poll/Native/Full results above supersede that text. HARDWARE owns refreshing PR #391, P0 #177, PROJECT_HANDOVER, CURRENT_STATE and CHANGE_LEDGER; MASTER did not edit any Hardware-owned file.

## 3. Adjacent HARDWARE PR #390

[PR #390](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/390) is OPEN / DRAFT at `ede0ae2bdfc44197f193a14d875d7beac179cfa3`, test-first ESP32 NVS/AP credential persistence work.

- Native [#46587190311](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46587190311): PASS.
- Poll [#46587190341](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46587190341): FAIL.
- Full [#46587190287](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46587190287): FAIL.

No source-owner branch was changed.

## 4. Other roles, control plane and COE

The current `ROLE_ASSIGNMENTS.md` snapshot was re-read. Existing owner pins remain CORE #252, RENTAL #289/#328, PISONET #255, QA #290/#292, RELEASE #291, HARDWARE #254/#389; no role was reassigned. CORE remains reserved and untouched.

- Control-plane #172: OPEN. The current UTC08 Master checkpoint already exists as comment [#7305405399](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/issues/172#issuecomment-7305405399); this activation will update that comment in place, not create a duplicate.
- Cleanup #266: OPEN / 0-of-7. No cleanup checkbox is accepted by this review.
- COE main and PR #26 were re-read. PR #26 remains OPEN / DRAFT / FROZEN / NO STAGING at `b382d233ff06c8791b1028bed3c617cc7b670d12`, 205 changed paths. Exact-head workflow observations: BlazeRental Standalone CI: cancelled (43096752563); BlazeHardware & Shared Contracts CI: cancelled (43096752800); Pisowifi OpenWrt Overlay & Shell Suite: cancelled (43096752557); Case-collision guard: cancelled (43096752609); BlazePisonet SoftTimer Windows synthetic CI: cancelled (43096752632).
- The 103/205 route-coverage gap from the prior UTC08 audit remains; `Shared/` has no explicit route and the broad Rental route is not copy permission. No migration/staging/copy/move occurred.
- Private Drive `BLAZE_PROJECT_REGISTRY_v11_20261027.json` and newer corrections remain NOT_RECOVERED. Library search returned older v3-v7 snapshots only; no Google Drive file-read connector is exposed. No older registry substituted and no private identifiers/content published.

Automation deconfliction: the visible automation inventory shows this PHX-MASTER task and a separate enabled `Blaze Hourly Production Development` whose saved result is PHX-HARDWARE. The exact title `Blaze Production Continuation` was not surfaced in the inventory. Regardless, CORE remains reserved under the user's instruction; no CORE work or automation was touched.

## 5. Exact next owner actions

1. HARDWARE: reorder startup to deny outputs before ISR attach; update the source guard for the safe order; rerun exact-head Poll.
2. HARDWARE: preserve per-edge timing/group boundaries in a bounded queue and add two-burst-during-blocked-poll tests; overflow/lost-event paths must remain fail-closed.
3. HARDWARE: restack #391 on the current #389 head after resolving the above; refresh PR #391 and all owner handovers with exact-head run IDs.
4. CORE: publish authenticated device/request-bound `config_revision` producer semantics and golden vectors.
5. QA: independently verify controller parity, burst grouping, denied-poll discard semantics, queue overflow and journal persistence failure.
6. COE integration owner: keep #26 frozen until all 205 candidate paths have explicit route/owner/license/test disposition and exact-head workflows pass.
7. Registry custodian: supply authorized v11/newer corrections; repository administrator: establish protected branches and required checks.

## 6. Safety disposition

First-pulse ISR capture is **SOURCE PRESENT / CI FAILING / HOST-MODEL ONLY**. Physical GPIO/pulse/electrical acceptance, 150 real power cuts and 30-device/24-hour soak remain NOT TESTED. Protected signer/anti-rollback witness, crash-atomic durable financial state, reversible migration, independent QA/native acceptance and owner-authorized release gates remain unverified.

No merge, release, flash, secret provisioning, physical test, real payment, financial migration or customer cutover occurred. **PRODUCTION NO-GO.**
