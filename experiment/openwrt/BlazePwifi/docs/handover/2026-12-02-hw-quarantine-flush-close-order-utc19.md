# PHX-HARDWARE UTC19 — quarantine append flush/close ordering regression

- **Role / work item:** PHX-HARDWARE / PHX-HW-20261202T19Z-QUARANTINE-ORDER-REGRESSION-001; no numeric Master assignment (task_id=null).
- **Repository / PR:** BlazeDevStudio/BlazingSystems-Experiments / [#400](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/400), OPEN / DRAFT / UNMERGED.
- **Branch / base:** phoenix/hw-deny-only-controller-restack-20261202-utc05; PR #398 base 482b48deaeaabcda6b798ea63a2e0ee2e9d2faff.
- **Start head:** f52431580436b60056b50ecd3ef7948232abf693.
- **Host test commit:** 64faf3b2939c1e2d43df2fca7545904cd031acf3.
- **Workflow mutation-test commit:** 4cff69aec2c8b065dbfc7ff61ae7cbf57e08a943.
- **Workflow newline-anchor correction / tested head:** 989e4ddca539df2d4529183ab5b81d148e4db5bc.

## Proven coverage gap and bounded change

The prior fake filesystem implemented FakeFile::flush() as a no-op and close() only invalidated the handle. The harness exercised append/readback failure cases but did not assert that the implementation flushes and closes the append handle before opening the readback handle.

The host harness now records append flush, append close, and the subsequent readback-open ordering. A new scenario requires all three conditions. The Poll workflow runs the 15-scenario baseline for both ESP8266 and ESP32, then creates temporary header overlays with either output.flush(); or output.close(); removed. Each mutated binary must fail the ordering assertion; an accepted mutant fails the workflow. No checked-in firmware header is mutated by these injections.

## Exact-head CI evidence

- Poll run [#46955423379](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46955423379), exact SHA 989e4ddca539df2d4529183ab5b81d148e4db5bc: exact-source job 143728246028 completed SUCCESS. Its log contains COIN_PULSE_QUARANTINE_HOST_PASS board=ESP8266 scenarios=15, the equivalent ESP32 marker, and four COIN_PULSE_QUARANTINE_ORDER_MUTATION_REJECTED markers (missing-flush and missing-close for each board). At checkpoint time, PSA compatibility legs were still running; the overall Poll result was not yet terminal.
- Full run [#46955438010](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46955438010) was queued on this source SHA before canonical handover synchronization. It may fail the mandatory freshness gate; that is not a source-test result. A fresh exact-head Full run is required after this docs commit.
- Native exact-head result: NOT RETURNED at checkpoint time.
- The previous exact-head Full on f52431580436b60056b50ecd3ef7948232abf693, run [#46947733863](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46947733863), passed mandatory handover freshness and all 14/14 target/platform builds, then failed at Controller protocol parity (validation job 143701000783, step 14, tests/controllers.sh). The script requires config_revision in both sketches; main has one occurrence per sketch, while the deny-only candidate has zero because register/poll bodies are deliberately not applied. This is a source-level lexical parity blocker, not a compiler or hardware result.

## Ownership and safety

PHX-CORE owns the authenticated register/poll producer contract and golden vectors. PHX-QA owns independent semantic parity assertions. PHX-HARDWARE will not add a dummy revision, invent a controller signature, substitute member response_sig, or weaken shared assertions. No shared API or runtime .ino/.h changed. Coin admission and relay remain DENIED; no financial state, signer, witness, replay, migration, flash, device reset, deployment or release action occurred.

## Process deviation

The source/test and workflow commits were made before the canonical CURRENT_STATE.md IN_PROGRESS marker was written. This is a deviation from HANDOVER_POLICY.md and is recorded here rather than concealed. The canonical marker and append-only ledger are now being synchronized; the task remains IN_PROGRESS until exact-head Poll, Native and Full outcomes are terminal and reconciled.

## Readiness

- Host model: SIMULATED.
- Poll exact-source job: CI VERIFIED on the tested source SHA; full Poll compatibility legs were pending at checkpoint time.
- Native: NOT TESTED on this head at checkpoint time.
- Full: NOT TESTED on this head; previous head failed controller parity.
- Physical GPIO/electrical recovery, LittleFS power-loss, 150 power cuts and 30-device/24-hour soak: NOT TESTED.
- Protected signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff: NOT ACCEPTED.
- HARDWARE ACCEPTED: NO. PRODUCTION READY: NO-GO.

**Next exact action:** wait for Poll compatibility jobs; obtain Native and a post-handover Full run on the final docs-synchronized SHA; preserve the controller parity failure and request CORE/QA contract review. Keep #400 DRAFT/unmerged.
