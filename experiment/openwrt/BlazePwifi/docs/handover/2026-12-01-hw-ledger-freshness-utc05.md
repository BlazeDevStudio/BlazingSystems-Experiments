# PHX-HARDWARE — UTC05 ledger freshness and exact-head Full terminal

**Status:** source/test guard CI VERIFIED; Full integration BLOCKED by QA-owned controller parity; HARDWARE ACCEPTED NO; PRODUCTION NO-GO.

## Identity
- Repository: `BlazeDevStudio/BlazingSystems-Experiments`
- Branch: `phoenix/hw-poll-window-deferral-20261201-utc16`
- PR: [#389](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/389), OPEN / DRAFT / UNMERGED
- Base: #388@`490c71e67c75a9c33b430759459d87689c7c244e`
- Source/test: `c9433a2fff9344bb5106960f2b9e6c6b117387c1`
- Canonical ledger freshness commit: `1e7bb2b5ac1139bdef8182a7085fb726adeaa862`

## Work completed
The Full handover freshness gate had been failing because the append-only `CHANGE_LEDGER.md` had not recorded the source/test commits `aec3a9b`, `3e87f04`, and `c9433a2`. The exact Git blob was recovered through the repository Git object API. The previous 1,210,870-character prefix was preserved byte-for-byte; only new UTC05 entries were appended. No historical ledger row was rewritten.

The source/test work preceding this activation is a host/source guard correction: diagnostic-only reads of volatile ISR state must not suppress the first-pulse gap. The test-first RED commit `aec3a9b65014cbb558ee9dff9ca86721126697a3` reproduced the false positive; `3e87f041164f34da3d2749169f4291ef525e5eaf` requires loop-side condition use and same-branch clear/consume; `c9433a2fff9344bb5106960f2b9e6c6b117387c1` corrects fixture newlines. This UTC05 activation made documentation/evidence changes only; it did not change firmware runtime or shared APIs.

## Exact-head CI
| Workflow | HEAD | Result | Jobs |
|---|---|---|---|
| [Push Poll #46581113822](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46581113822) | `1e7bb2b` | PASS 3/3 | exact-source 142415620432; PSA 3.3.13 142415619954; PSA 4.0.0 142415620391 |
| [PR Poll #46581121446](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46581121446) | `1e7bb2b` | PASS 3/3 | exact-source 142415646231; PSA 3.3.13 142415646559; PSA 4.0.0 142415646642 |
| [Native #46581121484](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46581121484) | `1e7bb2b` | PASS | job 142415646912 |
| [Full #46581121493](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46581121493) | `1e7bb2b` | FAIL | validation job 142415745251 |

Full terminal details: CI-0701 and mandatory handover freshness PASS; static, v0.3 foundation, admin security, config API and template gallery PASS; Controller protocol parity FAIL when `tests/controllers.sh` exited 1. All 14/14 firmware/platform target jobs passed (ESP8266, ESP32, Android, x86_64, Ruijie and Orange Pi variants). Update bundle, simulations, signer, candidate and release/publication stages were skipped.

## Confirmed blocker and role boundaries
QA fixture `tests/controllers.sh` blob `53a7af25fdee9a650e10e870c4204e0fb43239c6` requires `config_revision` at line 21. Candidate ESP8266 `b21e903e701f31f73b65caa132117273694cd992` and ESP32 `4b80f2b9695f7170d3eebb8707fa2109f30d2f31` each contain zero occurrences; current main ESP8266 `bfb94920eb0a189ca01d52e5443954fa133f5423` and ESP32 `117c6e937e8f12f3890ace2ae23b3a23ff1c3df0` each contain one. CORE owns authenticated producer semantics and golden vectors; QA owns independent parity. HARDWARE must not add a dummy field or weaken the assertion.

## Safety and acceptance
- Existing poll-window deferral remains a deny-only mitigation; the idle first-pulse sampling gap remains SIMULATED, not closed.
- Physical GPIO/coin pulse, relay polarity/contact and electrical recovery: NOT TESTED.
- 150 controlled power cuts; 30-device/24-hour soak: NOT TESTED.
- Protected anti-rollback signer/witness; v1-to-v2 migration; durable accounting/replay; independent QA/release signoff: NOT ACCEPTED.
- Coin and relay admission: DENIED. HARDWARE ACCEPTED: NO. PRODUCTION READY: NO.
- No merge, force-push, flash, reset, live payment, production migration, signing, release tag, deployment or cutover.

## Next exact action
CORE publishes the authenticated versioned `config_revision` producer contract and golden vectors; QA independently reconciles parity; MASTER records the first-pulse architecture and canonical #239/#254 stack; HARDWARE implements only the reviewed design and reruns exact-head failure injection and Full CI.


## Final exact-docs-head Full terminal — 2026-12-01 UTC05

- Tested docs HEAD: `727eafbc35b2bbb5ba727574b29cf835c57a7a9c`; source/test SHA: `c9433a2fff9344bb5106960f2b9e6c6b117387c1`.
- Push Poll [#46581841663](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46581841663) PASS 3/3; PR Poll [#46581852108](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46581852108) PASS 3/3; Native [#46581852025](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46581852025) job `142418098865` PASS.
- Full [#46581852011](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46581852011) terminal FAILURE at validation job `142418182912`. CI-0701 and mandatory handover freshness PASS; Controller protocol parity FAIL; all 14/14 firmware/platform target jobs PASS; 13 conditional/downstream jobs SKIPPED.
- QA fixture requires `config_revision`; candidate ESP8266/ESP32 have zero occurrences while current main has one each. CORE producer semantics and QA parity remain the owners' blockers.
- Coin/relay DENIED; first-pulse SIMULATED; physical acceptance NOT TESTED; HARDWARE ACCEPTED NO; PRODUCTION READY NO.
