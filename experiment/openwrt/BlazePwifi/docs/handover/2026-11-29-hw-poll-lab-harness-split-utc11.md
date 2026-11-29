# PHX-HARDWARE — poll-lab C++ template/runner split

**Task:** `PHX-HW-381-POLL-HARNESS-TEMPLATE-RUNNER-SPLIT-20261129T11Z`  
**PR:** [#381](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/381)  
**Branch:** `phoenix/hw-active-v06-poll-lab-modularize-20261128-utc22`  
**Parent:** #354@`fc842342596786e072630179acfbbc4feeb2ba02`  
**Source commit:** `7db102109721b9a7a70041719b714a39b98378a9`  
**Observed UTC:** 2026-11-29T11:13:49.280Z

## Change

The poll-intake host harness had two responsibilities in one 330-line module. It is now split into:

- `poll_preflight_inhibit_lab_cpp.py`: C++ source templates only.
- `poll_preflight_inhibit_lab_runner.py`: compiler invocation, temporary-directory lifecycle and expected-exit-code assertions.
- `poll_preflight_inhibit_lab_harness.py`: compatibility façade re-exporting the previous names.

The module-boundary AST check enforces exact function ownership, import direction, façade exports and positive expected exit codes for every negative mutation. The workflow includes both new modules and this handover in its path filters.

## Exact-source CI at source commit

- Poll [#46256033903](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46256033903), job `141324722423`: **PASS**. Module-boundary PASS; blocking poll host model 3,500 ms / 80 injected pulse ticks / zero samples or accepted ticks during wait; ESP8266 and ESP32 source fixtures and existing negative mutations PASS.
- Mbed [#46256033796](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46256033796): source-contract job `141324722416` PASS; core 3.3.13 and 4.0.0 jobs pending at checkpoint.
- Native [#46256033931](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46256033931), job `141324722772`: **FAIL** at QA-owned PAY-0745 `clearPending(true/false)` assertion. No dummy callsites added.
- Full [#46256033895](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46256033895), validate job `141324781281`: **FAIL** at HND-0700 because PROJECT_HANDOVER was older than source/workflow commit. This docs/ledger commit corrects freshness; exact-docs-head rerun required. Other target jobs were still running; no total claimed.

## Boundaries and status

No production `.ino`, shared controller API, pending journal, finance, signer, witness, migration, QA-owned source or CoinOperatedEcosystem destination changed. Candidate coin/relay admission remains deny-only.

- Host pulse behavior: **SIMULATED**.
- Poll lab/module contract: **CI VERIFIED**.
- Mbed target builds: **IN PROGRESS**.
- Native/Full integration: **BLOCKED**.
- Physical GPIO/relay, 150 power cuts, 30-device/24-hour soak and electrical recovery: **NOT TESTED**.
- HARDWARE ACCEPTED: **NO**.
- PRODUCTION READY: **NO-GO**.

No flash, reset, live money, production migration, signer provisioning, merge, release tagging or deployment.


---

## Terminal exact-docs-head CI update (2026-11-29T11:20:25.003Z)

The docs-head reruns are now terminal:

- Poll #46256225030 job 141325329158: PASS; module boundary and both board deny/poll labs pass.
- Mbed #46256225116: 3/3 PASS — source contract 141325464947, core 3.3.13 job 141325464659, core 4.0.0 job 141325464883.
- Native #46256225073 job 141325329181: FAIL at QA-owned PAY-0745 clearPending(true/false) assertion.
- Full #46256225181: HND-0700 and CI-0701 PASS; Controller protocol parity FAIL; 14/14 target/platform jobs PASS, including ESP8266, ESP32 and Android. Update bundle, simulations, signing and publication remain SKIPPED.

This supersedes the interim "in progress" statements above. The remaining integration failures are not caused by the harness split: candidate controller parity still lacks the approved config_revision and pending-disposition semantics. No lexical decoys, unsafe callsites, production firmware changes, or release actions were introduced. Physical acceptance remains NOT TESTED; HARDWARE ACCEPTED = NO; PRODUCTION READY = NO-GO.
