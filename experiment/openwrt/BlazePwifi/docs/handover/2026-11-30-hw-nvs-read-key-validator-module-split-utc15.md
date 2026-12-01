# PHX-HARDWARE UTC15 — NVS read-key validator hardening and module separation

**Observed:** 2026-11-30T15:36Z  
**Role:** PHX-HARDWARE  
**PR:** [#388](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/388), OPEN / DRAFT / UNMERGED  
**Branch:** \`phoenix/hw-esp32-nvs-partial-commit-model-20261130-utc12\`  
**Parent:** #386@ \`a778e12f82371e8fe064f7fb3bb6fc419e7e1517\`  
**Source/test SHA:** \`4ca7ed0c5a0f7dcbdb464019814f39d21b5f43fa\`  
**Master task ID:** null; self-directed, Hardware-owned test tooling.

## Defect and test-first evidence

The NVS lab's read-key parser searched from the Preferences getter to the end of \`loadConfig()\` for the first quoted string. A dynamic key such as \`prefs.getString(configKey,"ssid")\` could be accepted because the default value \`"ssid"\` was mistaken for the key.

- First mutation-authoring attempt \`847b5b4dd016ef43d4ea3daccd61cfe6c6db6f75\` failed because the test anchor was over-escaped. This was a test-authoring error.
- Corrected RED commit \`197c397ecabe0a7a483d29d91aa12a349c660252\`: Poll [#46451143529](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46451143529), exact-source job \`141961710130\`, failed as expected with \`NONLITERAL_READ_KEY mutation was accepted\`.
- Initial fix/module commit \`061fe45148ed04600160c9b5fa1abe529d8f58a7\` exposed a second test-authoring issue: \`\\s*\` consumed the masked literal's blanked whitespace. The parser was corrected in \`4ca7ed0c5a0f7dcbdb464019814f39d21b5f43fa\` by capturing the first argument without that whitespace eater.

## Actual changes

1. Added \`esp32_nvs_partial_commit_contract.py\` for literal key validation, source contract parsing, and the deterministic reboot model.
2. Reduced \`esp32_nvs_partial_commit_lab.py\` to source discovery, scenario execution, mutation injection and reporting.
3. Added \`.github/scripts/phx-hw-nvs-module-contract.py\` with AST checks and three structural failure injections.
4. Wired the module-boundary guard into \`.github/workflows/phx-hw-poll-preflight-inhibit.yml\`.

The source contract now rejects nonliteral Preferences read keys; the old parser accepted the default-string decoy.

## Exact CI evidence

- Final source/test Poll [#46451753353](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46451753353):
  - exact-source job \`141963858091\`: PASS
  - ESP32 PSA 3.3.13 job \`141963857401\`: PASS
  - ESP32 PSA 4.0.0 job \`141963857960\`: PASS
- Exact-source output includes:
  - \`ESP32_NVS_NONLITERAL_READ_KEY_MUTATION_REJECTED\`
  - \`ESP32_NVS_PARTIAL_COMMIT_MODEL_REPRODUCED writes=13 failure_points=13 mixed_reboots=12\`
  - \`ESP32_NVS_MODULE_BOUNDARY_PASS contract_functions=8 runner_imports=5\`
  - \`ESP32_BOOT_FAIL_CLOSED_PARTIAL_NVS_MUTATIONS_REJECTED 3/3\`
- Full source-head [#46451752742](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46451752742): CI-0701 job \`141964054974\` PASS; validation job \`141964248735\` FAIL at handover freshness because PROJECT_HANDOVER still ended at \`17c989ac\`. This is a stale-handover failure, not a controller/firmware compile result. Docs-head Full rerun is required.

## Scope and limitations

Host-lab tooling and workflow only. No production firmware sketch, Preferences schema, migration, controller API, financial journal, coin/relay admission, signer, witness, or COE destination changed.

The reboot model assumes each successful Preferences write is individually durable before the next call. It does not emulate ESP-IDF NVS flash internals or establish actual torn-write behavior. It remains **SIMULATED / CI VERIFIED**, not physical acceptance.

Physical NVS power-loss recovery, coin pulse capture, relay polarity, electrical pulse/recovery, 150 power cuts and 30-device/24-hour soak remain **NOT TESTED**. Coin/relay admission remains DENIED. HARDWARE ACCEPTED = NO; PRODUCTION READY = NO-GO.

## Next exact action

PHX-MASTER / PHX-QA review the 13-key evidence and specify record versioning, legacy-key migration, crash recovery and rollback semantics. PHX-HARDWARE must not integrate a storage-schema change before that decision.

## Canonical ledger reconciliation

The required append-only entry `PHX-HW-20261130T15Z-NVS-READKEY-MODULE-001` is now appended to `docs/handover/CHANGE_LEDGER.md` in the same checkpoint commit as PROJECT_HANDOVER and CURRENT_STATE. The prior docs-head Full run #46452271200 failed job 141967471743 because the canonical ledger was stale. Re-run Full on this new docs head; do not claim acceptance until HND passes.

## Terminal docs-head Full result

Full #46453407619 completed FAILURE: CI-0701 141969741716 PASS; mandatory handover freshness gate PASS; QA validation 141969891604 FAIL at `tests/controllers.sh` because candidate ESP8266/ESP32 sketches contain zero `config_revision`, while QA requires it on both. All 14/14 target/platform jobs passed; update bundle, V04 simulations, Android emulator, signing, prerelease, release, candidate and preview publication skipped. Docs-head Push Poll #46453393536 and PR Poll #46453407313 both PASS 3/3. No dummy field added; CORE owns producer semantics, QA owns parity semantics.
