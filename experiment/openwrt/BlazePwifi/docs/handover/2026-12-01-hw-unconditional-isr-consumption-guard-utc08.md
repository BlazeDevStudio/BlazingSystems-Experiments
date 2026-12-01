# PHX-HARDWARE UTC08 — unconditional ISR-state consumption guard

**Task:** PHX-HW-ISR-CONSUMPTION-20261201T08Z-001  
**Role:** PHX-HARDWARE  
**Repository:** BlazeDevStudio/BlazingSystems-Experiments  
**Branch:** phoenix/hw-poll-window-deferral-20261201-utc16  
**PR:** https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/389 (OPEN / DRAFT / UNMERGED)  
**Parent:** #388@490c71e67c75a9c33b430759459d87689c7c244e  
**Final source/test SHA:** 7efad64e8399ec9fe258e8cfb4c6379af8c9426a

## Finding

The first-pulse source guard used to accept any clear of a volatile counter anywhere inside the pulse if-block. A nested conditional clear such as:

~~~cpp
if (coinPulseCount > 0) {
    if (storageReady) {
        coinPulseCount = 0;
    }
}
~~~

does not guarantee consumption when storageReady is false. The same false-positive existed for an unbraced nested if.

## Test-first and correction

1. Test-only RED commit ff627a04afede12b8f32fc4ca5fb59144d1db2ce added braced and unbraced nested-clear fixtures.
2. Push Poll #46609569141, exact-source job 142511002489, failed at the new nested-braced fixture as intended.
3. Source fix commit b946b38d7a1534815a295430edaa58b7fc911ede introduced a top-level statement walker and direct-clear check. Its raw-regex escaping was too strict; the follow-up 7efad64e8399ec9fe258e8cfb4c6379af8c9426a corrected the regex before green evidence.
4. The final guard only accepts a direct scalar clear statement at the top level of the same braced pulse branch. Nested braced/unbraced conditional clears are ignored. Existing positive direct-clear fixtures remain recognized.

## Exact CI

- Push Poll #46609781602: exact-source job 142511724037 PASS; ESP32 PSA 3.3.13 142511724268 PASS; PSA 4.0.0 142511723694 PASS.
- PR Poll #46609793696: exact-source 142511764997 PASS; PSA 3.3.13 142511765652 PASS; PSA 4.0.0 142511765541 PASS.
- Native #46609793633: job 142511794093 PASS.
- RED #46609569141: exact-source 142511002489 failed as intended on nested-braced-conditional-clear.
- Full push #46609781620 and PR #46609793743 at source SHA 7efad64e failed handover freshness because this source change had not yet been recorded. Push ESP32 core 4.0.0 installation also failed with upstream HTTP 618 downloading openocd-esp32. Other target jobs were incomplete when this report was prepared. New docs-head Full required after synchronization.

## Failure-injection summary

- Inert ISR decoys: 13 per board, 26 total ignored.
- Valid coin interrupt markers: 6/6 rejected as evidence that the current source still has the gap.
- Non-coin interrupt decoys: 6/6 ignored.
- Deny-only mutations: 8/8 rejected.
- Poll-window mutations: 14/14 rejected.
- First-pulse boundary model: 6 cases PASS; nonblocking reference 20/20 samples; MODEL_ONLY=1.

## Scope and safety

No production sketch, GPIO, controller API, NVS/journal, financial logic, signer, witness, migration, or COE destination was changed. This is a host source-audit correction only. It does not fix or physically validate first-pulse capture. Coin and relay remain denied.

Physical GPIO/pulse/electrical acceptance, 150 power cuts, 30-device/24-hour soak: NOT TESTED. Protected signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff: NOT ACCEPTED.

## Cross-role dependencies

- CORE: authenticated/versioned config_revision producer contract and golden vectors.
- QA: independent controller parity assertions.
- MASTER: first-pulse architecture and canonical #239/#254 stack selection.
- HARDWARE: implement only after the above decisions are recorded.

PR #239 remains Phase-A deny; #254 remains a lab-only stack; #283 remains parallel/unmerged. #266 remains OPEN 0/7. #31/#32/#34/#43 remain open. COE #26 remains FROZEN / NO STAGING. The private Drive registry v11 was not recovered through available file/connector access.

**Next exact action:** append this record, run exact-docs-head Full, and continue only on the approved Hardware-owned design.

<!-- PHX-HW-20261201T08Z-FULL-RECONCILIATION:START -->
## PHX-HARDWARE UTC08 — exact docs-head Full terminal reconciliation

- Task PHX-HW-ISR-CONSUMPTION-20261201T08Z-001; current docs HEAD 391582ca5cf44a0c8e1a30a68406c5eb2cdc0143; source/test SHA 7efad64e8399ec9fe258e8cfb4c6379af8c9426a.
- Full [#46610391830](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46610391830) attempt 2 is TERMINAL FAILURE at validation job 142513943538, step 14 Controller protocol parity. CI-0701 and mandatory handover freshness passed.
- All 14/14 target/platform jobs PASS after targeted retry. ESP32 initial job 142513943444 failed upstream HTTP 618 during openocd-esp32 installation; targeted retry job 142516091856 PASS, compiled ESP32 and uploaded artifact 15468466481. Other 13 targets passed on the same Full attempt.
- Exact parity evidence: candidate ESP8266 blob b21e903e701f31f73b65caa132117273694cd992 and ESP32 blob 4b80f2b9695f7170d3eebb8707fa2109f30d2f31 each contain zero config_revision occurrences; current main blobs bfb94920eb0a189ca01d52e5443954fa133f5423 and 117c6e937e8f12f3890ace2ae23b3a23ff1c3df0 each contain one. QA fixture 53a7af25fdee9a650e10e870c4204e0fb43239c6 requires config_revision at tests/controllers.sh line 21. Do not add a dummy field or weaken QA.
- Push Poll #46610384586 PASS 3/3; PR Poll #46610391913 attempt 2 PASS 3/3 after targeted PSA 3.3.13 retry; Native #46610391791 PASS.
- Update bundle, V04 simulations, signing handoff, prerelease/release/publication and candidate gates were SKIPPED after the parity failure. No production signing or release evidence.
- No firmware .ino or runtime source changed in this task. The guard correction is host source-audit only; first-pulse remains SIMULATED, physical GPIO/pulse/electrical acceptance NOT TESTED, coin/relay DENIED, HARDWARE ACCEPTED NO, PRODUCTION READY NO.
- Next: CORE publishes authenticated config_revision semantics/golden vectors; QA independently validates parity; MASTER resolves #391 restack/architecture; HARDWARE implements only the approved first-pulse design and adds two-burst boundary failure injection.
**Updated UTC:** 2026-12-01T08:56:27.551Z
<!-- PHX-HW-20261201T08Z-FULL-RECONCILIATION:END -->

---

