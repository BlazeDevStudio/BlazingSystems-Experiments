# PHX-HARDWARE UTC03 — process-runner regression module separation

**Disposition:** scoped cleanup **CI VERIFIED**; PR #384 remains OPEN / DRAFT / UNMERGED. Full Project Phoenix integration remains blocked. This is host-lab tooling, not physical firmware acceptance.

## Ownership and exact refs

- Role: PHX-HARDWARE
- Task ID: null — Master has not assigned a task ID
- Repository: `BlazeDevStudio/BlazingSystems-Experiments`
- Branch: `phoenix/hw-active-v06-output-guard-offsets-20261129-utc21`
- PR: [#384](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/384)
- Source/test HEAD: `db5038ba4b752b2e29103c5f7be67b55952eedfd`
- Parent PR stack: #383@`47dd4c91a68a5184b9ba0daccb391a34965cd4dd` → #382@`89660598ea4d375a4c4b249c87e9e0cae2814c4d`
- Current main remains `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5`; this branch is intentionally stacked and unmerged.

## Cleanup performed

The 500-line `firmware_lab_process.py` mixed the bounded subprocess implementation with its large failure-injection suite. The test-only dependencies (`io`, `sys`, and `unittest.mock.patch`) also lived in the shared runner module.

The source refactor:

1. Moved `verify_subprocess_timeout_regressions()` unchanged into adjacent `firmware_lab_process_regressions.py`.
2. Removed the test-only imports and regression function from `firmware_lab_process.py`; the runtime helper now exposes only the bounded runner and compile/run API.
3. Updated `poll_preflight_inhibit_lab.py` to import the runner and regression suite from separate modules.
4. Added the new regression module to the Poll workflow path filter.
5. Updated the structural module contract to require the runner/regression separation and reject test-only imports in the runner.

The existing timeout, output-tail, descendant-held-pipe, closed-pipe descendant, process-group permission, non-POSIX, and invalid-timeout failure injections remain executable from the Poll lab. No runtime behavior was intentionally changed.

## Test-first correction and exact CI

- Baseline before refactor: Poll [#46333993849](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46333993849) passed 3/3 at the previous head.
- Initial split commit [#23c9353](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/23c93530e5b2f20969f2f67e9303e3a8518a1ca1) exposed a stale structural assertion: Poll [#46349968961](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46349968961), exact-source job `141620998231`, failed because the contract still expected the regression function inside the runner.
- Corrected structural contract: [#db5038b](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/db5038ba4b752b2e29103c5f7be67b55952eedfd).

**Exact source/push Poll at `db5038ba4b752b2e29103c5f7be67b55952eedfd`:** [#46350135397](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46350135397) — **3/3 PASS**.

| Job | Exact job ID | Result |
|---|---:|---|
| Exact source and failure-injection suite | `141621516915` | PASS |
| ESP32 PSA compatibility 3.3.13 | `141621517146` | PASS |
| ESP32 PSA compatibility 4.0.0 | `141621517149` | PASS |

**Exact PR Poll at the same SHA:** [#46350142253](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46350142253) — **3/3 PASS**.

| Job | Exact job ID | Result |
|---|---:|---|
| Exact source and failure-injection suite | `141621538896` | PASS |
| ESP32 PSA compatibility 3.3.13 | `141621539152` | PASS |
| ESP32 PSA compatibility 4.0.0 | `141621539183` | PASS |

Exact-source logs confirm the timeout/descendant/process-group/non-POSIX injections, `OUTPUT_PROCESS_BOUNDARY_PASS`, both-board deny/source checks, output-enable sequence 4/4, PSA SHA-256 failure injections, and explicit simulated-only / physical-not-tested markers.

**Full integration:** the new-head Docs-head Full [#46350646983](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46350646983) completed FAILURE: CI-0701 job `141623144440` PASS; validate job `141623226177` FAIL at QA-owned `tests/controllers.sh:21` (`grep -q 'config_revision'`). All 14/14 target/platform jobs PASS (ESP8266 `141623226244`, Android `141623226245`, Orange Pi PC `141623226317`, optional PC Plus `141623226356`, Orange Pi Zero 3 `141623226359`, ESP32 `141623226364`, Orange Pi One `141623226365`, x86_64 `141623226366`, optional PC2 `141623226370`, Ruijie `141623226404`, optional Zero2 `141623226458`, optional Zero `141623226476`, optional Zero2W `141623226484`, optional One Plus `141623226492`). Update bundle, all V04 simulations, candidate gate, signing handoff and release/publication jobs were SKIPPED. This refactor does not change either sketch or resolve the controller contract mismatch.

## Scope and safety

- No production ESP8266/ESP32 sketch changed.
- No controller producer/consumer API, `config_revision`, `response_sig`, pending journal, coin/relay admission, finance, signer, witness, migration, QA-owned source, or COE destination changed.
- No physical flashing, device reset, live payment, production migration, signing, release tagging, merge, or deployment.
- Coin and relay admission remain DENIED.

## Remaining blockers

- P0 #177 poll-before-first-sample / physical pulse capture remains unresolved.
- CORE owns the authenticated/versioned register-poll-receipt-disposition producer contract and golden vectors; QA owns independent semantic assertions. No decoy field or weakened assertion.
- Physical coin/GPIO/relay/electrical acceptance, 150 power cuts, 30-device/24-hour soak, protected signer/witness, v1-to-v2 migration, durable accounting/replay and independent release signoff remain NOT TESTED / NOT ACCEPTED.
- Private Google Drive `BLAZE_PROJECT_REGISTRY_v11_20261027.json` is not available through the exposed connector surface; no older snapshot substituted.
- Master owns ROLE_ASSIGNMENTS/INTEGRATION_MATRIX refresh; the live Master head was revalidated separately and remains OPEN/DRAFT.

## Next exact action

Master refreshes #384 pins and resolves the #381/#382/#384 overlap map. CORE publishes the authenticated producer contract; QA reviews its golden vectors. PHX-HARDWARE keeps coin/relay deny-only and takes the next source task only after the shared contract and ownership are explicit.
