# PHX-HARDWARE UTC19 — quarantine append flush/close ordering regression (POLL + NATIVE CI VERIFIED / FULL PARITY FAILED / PRODUCTION NO-GO)

- **Role / work item:** PHX-HARDWARE / PHX-HW-20261202T19Z-QUARANTINE-ORDER-REGRESSION-001; no numeric Master assignment (task_id=null).
- **Repository / PR:** BlazeDevStudio/BlazingSystems-Experiments / [#400](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/400), OPEN / DRAFT / UNMERGED.
- **Branch / base:** phoenix/hw-deny-only-controller-restack-20261202-utc05; PR #398 base 482b48deaeaabcda6b798ea63a2e0ee2e9d2faff.
- **Exact tested PR HEAD:** 16432af872f27cc0fa9870c9f4b4e53fb7cd14ec.
- **Source/test commit:** 64faf3b2939c1e2d43df2fca7545904cd031acf3.
- **Workflow mutation-test commit:** 4cff69aec2c8b065dbfc7ff61ae7cbf57e08a943.
- **Workflow newline-anchor correction:** 989e4ddca539df2d4529183ab5b81d148e4db5bc.
- **Canonical handover synchronization before exact Full:** 16432af872f27cc0fa9870c9f4b4e53fb7cd14ec.

## Engineering change

The fake filesystem previously treated FakeFile::flush() as a no-op and did not assert that the append handle was closed before readback. The host harness now records flush, close, and subsequent readback-open ordering. A new scenario requires all three. The Poll workflow compiles and runs the 15-scenario baseline for ESP8266 and ESP32, then injects temporary header mutations that remove either output.flush() or output.close(). Both mutations must be rejected for each board. Mutation files are temporary CI overlays; checked-in firmware headers are never modified by the test.

## Exact-head CI

- **Poll:** [run #46956316212](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46956316212), exact SHA 16432af872f27cc0fa9870c9f4b4e53fb7cd14ec, SUCCESS. Exact-source job 143731507774 PASS; ESP32 PSA compatibility jobs 143731508355 (3.3.13) and 143731508534 (4.0.0) PASS. Logs show 15 host scenarios per board, four ordering mutations rejected, capture mutation rejection 122, and capture host scenarios ESP8266=20 / ESP32=18.
- **Native:** [run #46956316186](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46956316186), exact SHA 16432af872f27cc0fa9870c9f4b4e53fb7cd14ec, SUCCESS. Job 143731508124 is synthetic/native lab evidence only; it does not establish physical storage or production acceptance.
- **Full:** [run #46956316368](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46956316368), exact SHA 16432af872f27cc0fa9870c9f4b4e53fb7cd14ec, terminal FAILURE. Validation job 143731650506 failed step 14, Controller protocol parity, at tests/controllers.sh. Mandatory handover freshness, HND-0700, CI-0701, static validation, foundation, admin security, config API and template gallery checks passed. All 14/14 target/platform build jobs passed. Downstream update bundle, V04 simulations, signing, candidate gate and release publication were skipped.
- **Pre-sync Full:** run #46955438010 on 989e4dd failed the mandatory handover freshness gate before parity; superseded by the post-sync exact-head Full above.

## Proven parity blocker — do not work around

Main tests/controllers.sh blob 53a7af25fdee9a650e10e870c4204e0fb43239c6 checks line 21 for the lexical token config_revision in both sketches. Main ESP8266/ESP32 blobs bfb94920eb0a189ca01d52e5443954fa133f5423 and 117c6e937e8f12f3890ace2ae23b3a23ff1c3df0 each contain one occurrence; the deny-only candidate blobs bb3198137dc85156c5b6cf9a2292b54419fee900 and ce3e72908105fd97cb7bd9ec41d57ab2bbecec07 contain zero. Current main CGI blob 2e3a1430d08cc6606429a042df3b5848f53c7267 does not emit response_sig in register/ping or poll replies; member endpoint signatures are separate. The candidate intentionally ignores unauthenticated register/poll response bodies. This is a source-level lexical parity failure, not a compile or hardware failure.

PHX-CORE owns the authenticated producer contract and golden vectors. PHX-QA owns independent semantic parity. PHX-HARDWARE will not add a dummy config_revision, invent a response signature, reuse member response_sig, or weaken the shared check. Request Master routing for an approved contract and independent review.

## Other live coordination

- #239 OPEN / DRAFT head d83b715b116185107737fef721c2eece8feebf39; #254 OPEN / DRAFT head aeade756a10894e1d653be2584190bbf9a4388f2; #283 OPEN / DRAFT head 4dd0b01bf04cf80aec6d4dd6fc93b2fdc633da30; #398 OPEN / DRAFT head 482b48deaeaabcda6b798ea63a2e0ee2e9d2faff. No other role's source was changed.
- #283 audit revalidation: quarantinePending() remains definition-only (no active callsite); failed append returns before clearPending; successful append checks write/readback. The original unconditional-clear pattern is absent. Physical lifecycle remains unaccepted. Main register/poll still lacks response_sig.
- #266 remains OPEN with 0/7 cleanup tracks checked.
- Master PR #288 is OPEN / DRAFT at 405765f6fd8cf9f4f9b4d7cde50348654e36d90e; no numeric Hardware assignment was found.
- COE main remains a6513ab4412b4c014eee2863e45cbe32d06cb243; PR #26 remains OPEN / DRAFT at b382d233ff06c8791b1028bed3c617cc7b670d12. No COE source changed.
- The private BLAZE_PROJECT_REGISTRY_v11_20261027.json was not present in the complete Library listing/search; no Google Drive read connector is exposed in this run. Registry provenance remains unverified.
- GitHub branch metadata reports Experiments main protected=false; Master/admin review is needed for branch-protection policy.

## Process deviation

The source/test and workflow commits were made before the canonical CURRENT_STATE.md IN_PROGRESS marker was written. This deviated from HANDOVER_POLICY.md. The deviation was explicitly recorded and the canonical state/ledger synchronized before the exact Full run; no claim of pre-change marker compliance is made.

## Safety and readiness

- Host filesystem tests: SIMULATED.
- Poll: CI VERIFIED on exact SHA 16432af.
- Native: CI VERIFIED / LAB ONLY.
- Full: FAILED at controller parity; target matrix CI VERIFIED 14/14.
- Physical GPIO/electrical recovery, LittleFS power-loss, 150 power cuts and 30-device/24-hour soak: NOT TESTED.
- Protected signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff: NOT ACCEPTED.
- Coin admission DENIED; relay DENIED. HARDWARE ACCEPTED: NO. PRODUCTION READY: NO-GO.

**Next exact action:** Master routes PHX-CORE to publish the authenticated register/poll response/configuration contract and golden vectors, and PHX-QA to independently reconcile the parity assertion. HARDWARE then adapts only the consumer against the approved contract and reruns Poll, Native and Full. Keep PR #400 DRAFT/unmerged.
