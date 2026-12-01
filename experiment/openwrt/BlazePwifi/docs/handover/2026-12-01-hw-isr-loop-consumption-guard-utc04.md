# PHX-HARDWARE UTC04 — ISR loop-consumption guard regression

**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**PR:** [#389](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/389) — OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-poll-window-deferral-20261201-utc16`  
**Parent:** #388 at `490c71e67c75a9c33b430759459d87689c7c244e`

## Defect and correction

The Hardware-owned host guard `_has_coin_interrupt_capture()` previously accepted any read of a top-level volatile scalar anywhere in `loop()`. A coin ISR that incremented `coinPulseCount` plus a loop that only printed the value could therefore suppress the first-pulse gap finding without consuming the event.

The guard now requires:
1. A direct write to a simple top-level volatile scalar in the coin-pin callback.
2. A loop control-flow condition that observes the same scalar.
3. A clear/consume assignment for that scalar in the same conditional block.

This is intentionally conservative. Indirect helper or atomic consumers remain unrecognized until separately modeled. The change is limited to the host source guard; it does not add an ISR or alter either production sketch.

## Test-first and fix commits

| Commit | Purpose | Evidence |
|---|---|---|
| `aec3a9b65014cbb558ee9dff9ca86721126697a3` | Add diagnostic-only and condition-without-disposition decoys | [Poll #46577985256](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46577985256), exact-source job `142405187571` FAILED as intended: `non-consuming coin ISR read was misclassified as capture: diagnostic-only-read` |
| `3e87f041164f34da3d2749169f4291ef525e5eaf` | Require loop condition plus same-branch clear | Source correction |
| `c9433a2fff9344bb5106960f2b9e6c6b117387c1` | Correct fixture string newlines | Final source/test HEAD |

The first RED fixture used escaped newline text; that fixture formatting was corrected in `c9433a2` before the green exact-head run. The RED result still identified the diagnostic-only read false-positive; the green run uses the corrected fixture with actual newline characters.

## Exact-head CI

At source/test HEAD `c9433a2fff9344bb5106960f2b9e6c6b117387c1`:

- [PR Poll #46578225790](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46578225790): **PASS 3/3**
  - Exact-source job `142405974589`: PASS
  - ESP32 PSA 3.3.13 job `142405974898`: PASS
  - ESP32 PSA 4.0.0 job `142405974154`: PASS
- [Native #46578225780](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46578225780), job `142406012316`: **PASS**
- Pre-handover-sync Full [#46578225872](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46578225872): not used as final exact-docs-head evidence. A synchronized docs-head Full run is expected after this handover commit.

## Failure-injection results

- Inert coin ISR decoys: 10/10 per board, 20/20 total.
- Valid coin interrupt marker mutations: 6/6.
- Non-coin interrupt decoys: 6/6.
- Deny-only preflight mutations: 8/8.
- Poll-window mutations: 14/14.
- Six-case idle-pulse boundary model: PASS, `MODEL_ONLY=1`.

The current sketches still contain no proven coin-pin interrupt capture. The 3.5-second synchronous idle poll still precedes the first raw coin sample. The first-pulse gap is therefore **reproduced in the source model**, not fixed.

## Ownership and blockers

- CORE owns authenticated `config_revision` producer semantics and golden vectors.
- HARDWARE owns firmware consumers/scheduling and this Hardware source guard.
- QA owns independent protocol parity assertions.
- MASTER owns first-pulse architecture and canonical #239/#254 stack selection.

Candidate ESP8266/ESP32 controller parity remains blocked: both candidate sketches still lack the QA-required `config_revision`. No placeholder field or weakened assertion was added.

## Safety and acceptance

- Coin admission: **DENIED**
- Relay admission: **DENIED**
- Physical GPIO / relay / electrical acceptance: **NOT TESTED**
- 150 power cuts: **NOT TESTED**
- 30-device / 24-hour soak: **NOT TESTED**
- Protected signer / witness: **NOT ACCEPTED**
- v1-to-v2 migration and durable accounting/replay: **NOT ACCEPTED**
- Independent QA / release signoff: **NOT ACCEPTED**
- HARDWARE ACCEPTED: **NO**
- PRODUCTION READY: **NO**

No production sketch, live money, physical flash, device reset, migration, signing, release tag, deployment or cutover was performed.


## Synchronized docs-head Full result

- [Full #46578914360](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46578914360), docs HEAD `3e440cb56786cf7ad035b7a8d59bbdcfa0d27509`: terminal FAILURE at validation job `142408436970`, step `handover_gate.sh`.
- Exact gate output: source/workflow changes newer than `experiment/openwrt/BlazePwifi/docs/handover/CHANGE_LEDGER.md`; last checkpoint commit `068399dd31e3cb58df49a93337818dad8e4c0761`.
- CI-0701 passed; all 14/14 target/platform jobs, including ESP32, ESP8266 and Android, passed. Downstream update bundle, V04 simulations, signing, release and publication were skipped.
- This run did **not** reach controller parity. The separate prior Full #46574260084 on source/test head `068399dd` failed at Controller protocol parity step 14.
- The canonical ledger blob `43799956735baca6d5fd631de2394ae87e1634f5` was not modified: connected file reads returned empty content for full and line-range reads, and ordinary git access failed DNS. The append-only ledger was preserved; the freshness gate was not bypassed.
- The synchronized docs-head PR Poll #46578914333 passed 3/3 and Native #46578914336 passed. Push Poll #46578907918 had a transient HTTP 618 in PSA 4.0.0; its targeted retry was still running at this observation.
- **Next exact action:** obtain an authorized readable checkout or approved append-only ledger update, preserve the existing prefix, rerun Full; then resolve CORE/QA controller parity independently.
