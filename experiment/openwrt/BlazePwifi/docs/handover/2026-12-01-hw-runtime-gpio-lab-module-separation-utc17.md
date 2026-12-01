# PHX-HARDWARE — runtime GPIO lab module separation

**Updated:** 2026-12-01T17:28:34.238Z  
**Task ID:** `null` (no separate MASTER cleanup assignment; contribution to #266)  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**PR:** [#395 DRAFT](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/395)  
**Parent PR:** [#393](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/393)  
**Branch:** `phoenix/hw-first-pulse-capture-restack-runtime-pin-modules-20261201-utc17`  
**Base SHA:** `da107d04c9606e420624e1b5e9bce22b8ad7389d`  
**Source/test SHA:** `5adab86a090312748b5bf57acf58d79d8200ca5f`

## Change

The 407-line Hardware-owned `runtime_pin_config_lab.py` was separated into:

- `runtime_pin_config_source_contract.py`: source-linked parsing and static policy assertions.
- `runtime_pin_config_host_harness.py`: C++ harness generation, compile and run.
- `runtime_pin_config_mutations.py`: board verification and failure-injection orchestration.
- `runtime_pin_config_lab.py`: board paths and a thin CLI entrypoint.
- `runtime_pin_config_module_contract.py`: AST/import ownership and structural mutation checks.

The focused Poll workflow now runs the module-boundary contract before the runtime GPIO lab and includes all new module paths. The function bodies for the source assertions, host harness, compiler helper and mutation helper were preserved byte-for-byte. The board verifier only takes its header path as an explicit parameter; the CLI passes the same board header. No firmware sketch/header or runtime behavior changed.

## Test-first evidence

1. RED commit `4be8db11a83c5733c5c7da5c7e2220d47b03ffdc`: [Poll #46701278552](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46701278552), exact-source job `142835172282` failed because the destination modules were absent.
2. RED commit `495e92764983b2901e68545ad9c4eaecbbcb06b9`: [Poll #46702022999](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46702022999), exact-source job `142837860214` caught a duplicate CLI main guard.
3. Final source/test SHA `5adab86a090312748b5bf57acf58d79d8200ca5f`: [Poll #46702216160](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46702216160) **PASS 3/3**. Exact-source job `142839858640`; ESP32 PSA 3.3.13 job `142839965270`; ESP32 PSA 4.0.0 job `142839856796`.
4. The exact-source log records seven module-boundary mutations rejected, runtime GPIO policy/failure-injection pass for ESP8266 and ESP32, and source-extracted capture host tests (10 ESP8266 / 8 ESP32 scenarios). This is host/CI evidence only.
5. [Full #46702216156](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46702216156): CI-0701 PASS, target/platform matrix **14/14 PASS**, but validation stopped at mandatory handover freshness because the source/test SHA had not yet been recorded. Full must be rerun on the documentation successor.

## Adjacent audit and blockers

- #239, #254 and #283 remain OPEN / DRAFT / UNMERGED; #394 remains a separate diverged child. No rebase, merge or source edits to those PRs.
- #283 current head `4dd0b01bf04cf80aec6d4dd6fc93b2fdc633da30`: `quarantinePending()` is definition-only in both sketches; append failure returns before `clearPending()`, but there is no active callsite. The old unconditional-clear pattern is absent; durable lifecycle and physical power-loss acceptance remain NOT TESTED.
- Current main `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5`: register/ping, poll and coin responses do not provide the controller `response_sig` contract. Member endpoint signatures are not interchangeable. CORE must define the versioned contract and golden vectors; QA/Master must coordinate. Firmware remains deny-only.
- Google Drive registry `BLAZE_PROJECT_REGISTRY_v11_20261027.json` was not accessible in this runtime; no Drive connector action was exposed and no older registry was substituted.

## Readiness

**CI VERIFIED:** lab module split and focused host tests at `5adab86...`.  
**NOT TESTED:** physical GPIO/electrical behavior, LittleFS power-loss recovery, 150 power cuts, 30-device/24-hour soak.  
**NOT ACCEPTED:** protected signer/witness, anti-rollback, v1-to-v2 migration, durable accounting/replay, independent QA/release signoff.  
**HARDWARE ACCEPTED:** NO. **PRODUCTION READY:** NO-GO. Coin and relay remain DENIED.

**Next action:** rerun Full on this docs successor, confirm freshness and record the controller-parity gate; request QA review and Master stack confirmation. Keep PR #395 DRAFT/unmerged.


### Append-only ledger recovery (2026-12-01T17:30:25.348Z)

- The first documentation successor `67933b8b7a19b0f7bd5c8a6c3ff07cf8783b335f` failed the exact-base append-only check: CI reported a 1,273,263-byte base ledger and a 402-byte candidate. The large-file content fetch had returned an empty body, so the first attempt did not preserve the historical prefix.
- Restored the exact base blob `5d41f3a745c8f336d09981aa7502ce14b8acc59c` (full 1.27 MB text) and appended one PHX-HARDWARE record. No prior ledger entries were intentionally removed. The next Poll/Full run must prove `CHANGE_LEDGER_APPEND_ONLY_PASS` against base `da107d04c9606e420624e1b5e9bce22b8ad7389d` before this documentation correction is considered verified.


## PHX-HARDWARE UTC17 follow-up — bounded runtime GPIO host execution

- **PR #395:** OPEN / DRAFT / UNMERGED, child of #393; branch `phoenix/hw-first-pulse-capture-restack-runtime-pin-modules-20261201-utc17`; parent base #393@da107d04c9606e420624e1b5e9bce22b8ad7389d.
- **Source/test HEAD:** `ab537704ddaed1fe0bb49a10ec9d9dd0e1314cd0`. No firmware sketch/header, controller API, CGI, journal, accounting, signer, witness, migration or production behavior changed.
- **Concrete cleanup:** `runtime_pin_config_host_harness.py` now calls the shared `firmware_lab_process.run_with_timeout` runner for compiler and harness execution, preserving C++11 and enforcing the shared 30-second compile / 5-second harness limits. Direct unbounded `subprocess.run` use was removed.
- **Regression guard:** `runtime_pin_config_module_contract.py` requires the shared bounded-runner import and rejects a bypass mutation; structural failure-injection count is now 8. `firmware_lab_process_regressions.py` is executable directly and the focused Poll workflow runs its timeout/process-tree failure-injection suite.
- **Corrective iteration:** initial source/test commit `26aad2ef634262015130c8fde6c30bc096f52cce` failed the module-contract job because the mutation fixture encoded its import anchor incorrectly; the fixture was corrected in `ab537704ddaed1fe0bb49a10ec9d9dd0e1314cd0`. This was a test-fixture defect, not a firmware behavior change.
- **Exact source/test CI:** push Poll [#46707402318](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46707402318) PASS 3/3 at `ab537704ddaed1fe0bb49a10ec9d9dd0e1314cd0`: exact-source job `142857219099`, ESP32 PSA 4.0.0 `142857219671`, ESP32 PSA 3.3.13 `142857219947`. Exact-source log includes compile/harness timeout injection, output-tail bound, real timeout partial-tail, descendant-pipe timeout/closed-pipe, process-group permission, non-POSIX fail-closed and nonpositive-timeout rejection; module contract reports 8 mutations rejected.
- PR Poll [#46707416780](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46707416780) attempt 2: exact-source PASS; ESP32 3.3.13 package installation hit transient HTTP 618; 4.0.0 retry was still running at this record. The same exact SHA has the successful push Poll 3/3 above.
- Full source-head [#46707416473](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46707416473): CI-0701 PASS and 14/14 target/platform jobs PASS; validation stopped at mandatory handover freshness because this source/test SHA had not yet been recorded. This documentation successor is intended to clear that freshness gate; a new Full result is still required.
- Native synthetic journal workflow: NOT RUN; this test-harness-only change does not touch journal/financial behavior.
- **Status:** host harness timeout/process-tree behavior and module-boundary regression are CI VERIFIED at the source/test SHA. Physical UART/electrical behavior, 150 controlled power cuts, 30-device/24-hour soak, protected witness/signer, reversible v1-to-v2 migration, durable accounting/replay and independent QA/release acceptance remain NOT TESTED / NOT ACCEPTED. Coin and relay remain DENIED; PRODUCTION NO-GO.
- **Next exact action:** rerun Poll/Full on this docs successor, confirm freshness/HND-0700, and record the QA-owned controller-parity outcome. Request independent QA review; keep #395 DRAFT and unmerged.

Updated UTC: 2026-12-01T17:53:52.192Z


## PHX-HARDWARE UTC18 follow-up — terminal docs-head Full evidence

- **Source/test HEAD:** `ab537704ddaed1fe0bb49a10ec9d9dd0e1314cd0`; prior docs head `f19d9167b220a3976f87dc510111465007cd7879`; PR #395 remains OPEN / DRAFT / UNMERGED, child of #393 at `da107d04c9606e420624e1b5e9bce22b8ad7389d`.
- **Focused Poll:** docs-head [#46708528331](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46708528331) PASS 3/3. Exact-source job confirms module boundary PASS, 8 module-bypass mutations rejected, and shared process-runner timeout/process-tree failure injections PASS. Handover sync and append-only ledger checks PASS.
- **Full:** docs-head [#46708528485](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46708528485), terminal attempt 3. Mandatory handover freshness, HND-0700, CI-0701, static and pre-parity validation PASS. QA-owned Controller protocol parity step 14 FAILS. All 14/14 target/platform jobs PASS after targeted retries: ESP32 and ESP8266 core installation initially hit transient HTTP 618, then their retry jobs completed compile/build successfully; Android and all OpenWrt target jobs PASS. Update bundle, simulations, production signing handoff, release and publication stages were skipped.
- **Native synthetic journal:** NOT RUN; no journal or financial behavior changed.
- **Interpretation:** this is CI VERIFIED for host-side runtime GPIO lab structure/process bounds and target build matrix only. The parity failure remains a separate QA/CORE contract blocker; do not weaken deny-default or add an unapproved signature. Physical UART/electrical behavior, 150 controlled power cuts, 30-device/24-hour soak, protected signer/witness, migration, durable accounting/replay and independent release signoff remain NOT TESTED / NOT ACCEPTED. Coin and relay remain DENIED; PRODUCTION NO-GO.
- **Next exact action:** next activation revalidates the latest branch/PR heads and Full evidence; QA/CORE must resolve Controller protocol parity under Master coordination. Keep PR #395 DRAFT and unmerged.

Updated UTC: 2026-12-01T18:02:09.006Z


## UTC18 follow-up — nested subprocess import boundary

- Task `PHX-HW-20261201T18Z-NESTED-SUBPROCESS-IMPORT-GUARD-001`; PR #395 OPEN / DRAFT / UNMERGED; branch `phoenix/hw-first-pulse-capture-restack-runtime-pin-modules-20261201-utc17`; base #393@`da107d04c9606e420624e1b5e9bce22b8ad7389d`.
- Source/test SHA `7ad06d9272b8bc9f520fbf8cad58470a4da458cb`. `runtime_pin_config_module_contract.py` now traverses the full AST for both `Import` and `ImportFrom`, so function-local subprocess imports and aliases cannot bypass the shared bounded runner rule.
- Valid test-first RED: commit `84be13e9431c3b18aec201f889f89d6ec2059a35`, Poll #46712157509 exact-source job 142874275890 failed on `host-harness-function-local-subprocess-import` as intended.
- Exact-head Poll #46712330061 attempt 2 PASS: exact-source job 142876067717, 10/10 module-boundary mutations rejected; ESP32 PSA 3.3.13 job 142875978222 PASS; PSA 4.0.0 retry job 142875975701 PASS after initial HTTP 618.
- Full #46712330199 CI-0701 PASS, but validation job 142875250750 failed the mandatory handover freshness gate because this source commit was not yet recorded. Target matrix was 13/14 PASS with Android in progress at this checkpoint; no parity result claimed.
- No firmware sketch/header or runtime behavior changed. Native journal NOT RUN; physical acceptance NOT TESTED; coin/relay DENIED; production NO-GO.
- Next: record this source/test SHA and exact Poll evidence in the canonical handover/ledger, then rerun docs-head Full and leave controller parity to CORE/QA/Master.

Updated UTC: 2026-12-01T18:17:08Z


## UTC18 follow-up — dynamic-import bypass regression

The prior nested-import guard still accepted dynamic imports without a static import node. A test-first mutation set now covers direct `__import__`, `importlib.import_module`, an aliased importlib function, `builtins.__import__`, indirect `getattr` lookup, and `eval`. RED: #46720285222 exact-source job 142903518076 failed on the first dynamic-import mutation. Fix at source/test HEAD `cba4c34f91a5b6713f8aeaa60dde927465892bca` adds `uses_dynamic_import_api()`; GREEN: #46720567546 PASS 3/3, exact-source job 142904518735 and ESP32 PSA jobs 142904518082 / 142904518448 PASS, 16/16 module-boundary mutations rejected. No firmware sketch/header or runtime behavior changed. Full docs-head parity, independent QA review, physical acceptance and all production release gates remain outstanding; coin/relay denied.

Updated UTC: 2026-12-01T18:58:59.816Z


## UTC19 terminal Full reconciliation

Docs-head Poll #46721113498 PASS 3/3; exact-source 142906498566, PSA 4.0.0 142906498885 and PSA 3.3.13 142906499002 PASS. Ledger prefix check PASS (base 1,273,263 bytes; candidate 1,276,700; appended 3,437) and HANDOVER_SYNC_PASS. Docs-head Full #46721113465 terminal FAIL at QA-owned Controller protocol parity, validation job 142908150991 step 14, after mandatory handover freshness and HND-0700 pass. All 14/14 target/platform jobs PASS, including ESP8266 142908151070, ESP32 142908151088 and Android 142908151097; downstream update/simulation/sign/release jobs skipped. This failure is not caused by the Hardware-owned AST guard. No firmware .ino/.h or runtime behavior changed. Native journal NOT RUN; physical acceptance NOT TESTED; coin/relay DENIED; production NO-GO.

Updated UTC: 2026-12-01T19:05:58.125Z


## UTC19 follow-on — dynamic execution and builtin-alias guard

- Source/test HEAD \`4f989ae6ba52f9d612e6e3d73899ad004f3b97be\`; test-first RED Poll #46724357764 exact-source job 142918086188 failed on direct \`exec\` bypass.
- The final AST guard rejects direct \`exec\`, \`compile\`, \`eval\`, \`getattr\`, \`globals\`, \`locals\`, \`vars\`, \`__import__\`, \`__builtins__\` access, importlib/builtins roots, and alias creation for those APIs. The alias rule is a direct assignment check rather than a bounded chain walk.
- Exact-head Poll #46725633765 PASS 3/3: exact-source 142922689432, PSA 3.3.13 142922689941, PSA 4.0.0 142922690112. Exact-source rejects 24/24 module-boundary mutations; both board GPIO policy/failure-injection suites PASS. Append-only ledger guard and HANDOVER_SYNC_PASS also pass.
- Full #46725633723 CI-0701 PASS, but validation job 142923086501 failed the mandatory handover freshness gate because this update was not yet committed; target matrix was still running. Rerun Full after this documentation commit. This is not a parity result.
- No firmware sketch/header or runtime behavior changed. Coin/relay DENIED; native journal NOT RUN; physical acceptance NOT TESTED; production NO-GO.

Updated UTC: 2026-12-01T19:25:31.918Z


## UTC19 Full reconciliation — exact-byte ledger update

- Full docs-head #46726200725 failed mandatory handover freshness job 142925120838 because CHANGE_LEDGER.md still pointed to checkpoint 963b25abb0ccbbfa9e2cc958b235fe820f970988. CI-0701 passed; all 14/14 target/platform builds passed. Controller parity was skipped, so this is not a parity result.
- Appended one Hardware record to CHANGE_LEDGER.md using the exact pre-existing blob bytes; the no-op re-create preflight returned the original SHA dd46cdc8f079d1ca37a5382fa81e536b696f598d before append. New ledger blob: d0e8a9d45d67116416fbc7828494735b85605b7d.
- Docs-head Poll #46726200655 remains PASS 3/3 with 24/24 module-boundary mutations rejected, both board GPIO policy checks PASS, both failure-injection suites PASS, append-only prefix check PASS and HANDOVER_SYNC_PASS.
- The private Drive registry v11 could not be accessed; no older registry was substituted. No firmware sketch/header or runtime behavior changed. Physical acceptance NOT TESTED; coin/relay DENIED; production NO-GO.
- Next: rerun Full on the new ledger-updated docs head; QA/CORE resolve Controller protocol parity if reached.

Updated UTC: 2026-12-01T19:29:45.758Z


## UTC19 terminal Full reconciliation — 14/14 target builds, parity remains blocked

- Full docs-head #46727009249 is terminal FAIL at Controller protocol parity step 14/job 142927840461. CI-0701 and mandatory handover freshness pass; all 14/14 target/platform builds pass, including Android 142927840295.
- Poll #46727008648 PASS 3/3; exact-source 142927688004 rejects 24/24 module-boundary mutations; PSA 3.3.13 and 4.0.0 both PASS; board policy and failure-injection checks PASS.
- Current main still has no response_sig in either Vendo sketch and no response_sig in CGI register/ping, poll or coin; see current blobs bfb94920, 117c6e93, 2e3a1430 and #283 audit comment 6883020442. #283 quarantinePending remains unwired (definition only).
- Appended the terminal Full result to CHANGE_LEDGER.md using exact existing blob bytes; old blob d0e8a9d45d67116416fbc7828494735b85605b7d was recreated exactly before append. New ledger blob 4f0f3e2b1fc2453bddbd85bb6068d4f9e01acc0e.
- No firmware sketch/header or runtime behavior changed. Native journal NOT RUN; physical acceptance NOT TESTED; coin/relay DENIED; production NO-GO.
- Next: CORE publishes the approved response contract and golden vectors; QA reconciles parity; Master reviews #395/#266; Hardware re-audits only after approval.

Updated UTC: 2026-12-01T19:34:25.783Z

## UTC19 follow-up — unbounded host process API bypasses denied

The module-boundary contract now covers process-launch paths outside the standard subprocess module. The previous AST guard still allowed `os.system`, `os.popen`, `os.spawnv`, `sys.modules` lookup, `multiprocessing.Process`, `pty.spawn`, `asyncio.create_subprocess_exec`, `ctypes.CDLL` and `concurrent.futures.ProcessPoolExecutor`. These could bypass `firmware_lab_process.run_with_timeout`.

- Test-first RED: [Poll #46729042118](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46729042118), exact-source job `142934983574`, failed as expected on `host-harness-os-system-process-launch`.
- Fix/source-test HEAD: `ad92c98cb351932d59a4e8334028a03fdcfdde0d`. The guard now rejects the unbounded process roots and retains dynamic import/evaluation denial.
- GREEN: [Poll #46729231277](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46729231277) PASS 3/3; exact-source job `142935691027` PASS with 33/33 module-boundary mutations rejected; ESP32 PSA 3.3.13 `142935690963` PASS; ESP32 PSA 4.0.0 `142935690371` PASS. Existing bounded-process and ESP8266/ESP32 runtime GPIO host tests also pass.
- Full at source head [#46729231462](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46729231462) failed only the mandatory handover-freshness gate (job `142936021323`) because this SHA had not yet been recorded. Rerun Full on the docs successor.
- No `.ino`/`.h`, controller API, CGI, journal, finance, signer, witness, migration or runtime firmware behavior changed. Native journal NOT RUN; physical acceptance NOT TESTED; coin/relay DENIED; production NO-GO.

Updated UTC: 2026-12-01T19:44:00Z

## UTC19 terminal docs-head Full — parity remains blocked

- Full [#46729952157](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46729952157), docs head `568fc873026179a71084629c31dafb2b91133719`: terminal FAIL at Controller protocol parity, validation job `142938406656`, step 14. Mandatory handover freshness, HND-0700 and CI-0701 PASS. Target/platform matrix 14/14 PASS; downstream update-bundle, simulations, signing, prerelease and release jobs skipped.
- Poll [#46729952130](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46729952130), source/test `ad92c98cb351932d59a4e8334028a03fdcfdde0d`: PASS 3/3; exact-source `142938245839`, ESP32 PSA 3.3.13 `142938246449`, PSA 4.0.0 `142938246455` all PASS. 33/33 module-boundary mutations rejected; ledger append-only and handover-sync guards PASS.
- This supersedes source-head Full #46729231462 freshness failure. The docs-head run passes freshness and reaches the unchanged controller-parity blocker. No response-signature contract was invented.
- Current-main register/poll/coin response parity remains a CORE/QA dependency; see [#283 comment 6883020442](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/283#issuecomment-6883020442). #283 current ESP32 compile fails on missing `mbedtls/sha256.h`; `quarantinePending()` is definition-only in both sketches.
- #239 head `d83b715b116185107737fef721c2eece8feebf39` remains Phase-A deny. #254 head `4bc1011aa6e130eedb643dd55f4dd8cf54b1bd94` remains DRAFT; its latest Full validation/target matrix passed, while production signing/release stayed skipped. #266 remains 0/7 accepted.
- Registry v11 unavailable (no Drive connector; exact-name Library listing searched 1,222 items; no v11 match; older v5 not substituted). No `.ino`/`.h`, finance, journal, signer, witness, migration, relay or coin path changed. Native journal NOT RUN; physical acceptance NOT TESTED; production NO-GO.

Updated UTC: 2026-12-01T19:49:30Z

## UTC20 terminal Full and handover correction — 2026-12-01T20:42:01Z

**This supersedes the UTC19 pending-ESP32-retry statement.**

- PR #395 OPEN / DRAFT / UNMERGED; branch `phoenix/hw-first-pulse-capture-restack-runtime-pin-modules-20261201-utc17`; parent #393@ `da107d04c9606e420624e1b5e9bce22b8ad7389d`.
- Source/test SHA `ad92c98cb351932d59a4e8334028a03fdcfdde0d`; previous documentation head `0776e22c6a5f2191cedfc5d5753640f77f648750`.
- Poll [#46730958341](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46730958341) completed SUCCESS 3/3: exact-source `142941840401`; ESP32 PSA 3.3.13 `142941840835`; ESP32 PSA 4.0.0 `142941840956`.
- Full [#46730958350](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46730958350) completed FAILURE, attempt 2. Validation job `142945241123` failed only at Controller protocol parity. All 14/14 target/platform builds passed, including ESP32 retry `142945237378`, ESP8266 `142945240216`, Android `142945239630`, Ruijie and Orange Pi/x86 targets. CI-0701 docs sync `142945308298` passed. Update bundle, simulations, signing, prerelease, release and publication jobs were skipped.
- The parity failure is not a firmware compile failure. Inherited `tests/controllers.sh` requires `config_revision` in both candidate sketches; candidate blobs `fb3adec7` and `653a3a58` lack it while current main sketches each contain one. QA owns deny-only semantic assertion correction; CORE owns authenticated producer semantics/golden vectors. No placeholder field or ad-hoc signature is authorized.
- The source change in `ad92c98cb351932d59a4e8334028a03fdcfdde0d` remains a host-lab AST/process-boundary contract improvement with 33/33 module-boundary mutations rejected by exact-source Poll. No production .ino/.h or controller/finance/journal/signer/witness/migration source changed.
- #239/#254/#283 exact heads were revalidated and remain OPEN / DRAFT / UNMERGED. #394's metadata base SHA mismatch remains unresolved; no retarget/rebase was performed.
- Cleanup #266 remains OPEN / 0-of-7. Private registry v11 remains unavailable; no Drive read connector, no older registry substitution.
- Native synthetic journal NOT RUN. Physical GPIO/electrical/LittleFS recovery, 150 power cuts and 30-device/24-hour soak NOT TESTED. Protected signer/witness, anti-rollback, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff NOT ACCEPTED. Coin/relay DENIED; HARDWARE ACCEPTED NO; PRODUCTION NO-GO.

**Next exact action:** Re-read #394's live base branch and commit ancestry, then reconcile its stale PR base metadata without losing commits or force-pushing. Shared controller parity remains blocked on CORE/QA.



## PHX-HARDWARE UTC23 — runpy/code dynamic execution boundary (2026-12-01T23:47:00Z)

### Defect and test-first evidence

The runtime GPIO host-lab AST contract already rejected subprocess, os/posix process APIs, dynamic imports, evaluation, and native process launch. It still accepted imports of Python's `runpy` and `code` modules, which expose `run_module`/`run_path` and `InteractiveInterpreter` execution paths without a direct `eval` or `exec` call in the harness source.

- RED test commit: `e133bd193349ccdf7352dc56d3f2f4872bc66ed9`.
- Poll [#46772732131](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46772732131), exact-source job `143090184715`: expected failure at `host-harness-runpy-dynamic-module-execution`. The existing 36 mutation cases were rejected before the new runpy case exposed the gap; the code-interpreter case was not reached in this RED run.
- Fix commit: `4297f82c6bbc520ab5cda00403e2af52f6104bc2` adds `runpy` and `code` to `forbidden_execution_roots`.
- GREEN push Poll [#46772818128](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46772818128), exact-source job `143090480098`: PASS. GREEN PR Poll [#46772827596](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46772827596), exact-source job `143090512693`: PASS.
- Exact-source logs explicitly reject both new fixtures and report `RUNTIME_GPIO_MODULE_FAILURE_INJECTION_REJECTED cases=38`.

### Current exact-head workflow status

- ESP32 PSA 3.3.13 / 4.0.0 jobs remained IN PROGRESS at the last readback (push `143090480243` / `143090480126`; PR `143090512254` / `143090512729`). No compile success is claimed yet.
- Full push [#46772818155](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46772818155) failed at mandatory handover freshness, job `143090731763`, because `PROJECT_HANDOVER.md` was older than source commit `4297f82c6bbc520ab5cda00403e2af52f6104bc2`. This successor refreshes the canonical live handover; exact-head Full must be rechecked.
- The Full attempt's target jobs were still running and no terminal 14/14 count is claimed. Controller parity did not execute in that attempt.

### Scope and safety

Only the Hardware-owned host-lab AST module contract changed. No ESP8266/ESP32 sketch/header, pulse ISR, controller API, journal, coin/relay admission, finance, signer, witness, migration, release, or COE path changed. All new snippets are parsed as AST mutations; no process is launched.

Physical GPIO/electrical pulse recovery, LittleFS power-loss recovery, 150 power cuts, and 30-device/24-hour soak remain NOT TESTED. Protected signer/witness, anti-rollback, v1-to-v2 migration, durable accounting/replay, and independent QA/release signoff remain NOT ACCEPTED. Coin/relay remain DENIED; HARDWARE ACCEPTED = NO; PRODUCTION READY = NO-GO.

**Next exact action:** finish exact-head ESP32 PSA jobs and rerun the Full handover gate on the refreshed docs head; then update PR #395 description and request independent QA review of the AST mutation additions.
