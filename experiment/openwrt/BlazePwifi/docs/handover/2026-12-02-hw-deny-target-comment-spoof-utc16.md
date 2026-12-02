<!-- PHX-HW-20261202T16Z-DENY-TARGET-COMMENT-SPOOF-001:COMPLETE:START -->
# PHX-HARDWARE UTC16 — executable target-clear assertion spoof regression (SOURCE FIX COMMITTED / CI NOT RUN / PRODUCTION NO-GO)

- **Role / work item:** PHX-HARDWARE / PHX-HW-20261202T16Z-DENY-TARGET-COMMENT-SPOOF-001; no Master numeric assignment (`task_id=null`).
- **Repository / PR:** BlazeDevStudio/BlazingSystems-Experiments / [#400](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/400), OPEN / DRAFT / UNMERGED.
- **Branch / base:** `phoenix/hw-deny-only-controller-restack-20261202-utc05`; PR #398 base `cbe8e2f91178982865333366b93dbff1088003fb`.
- **Current branch HEAD:** `d0cbd0b8e18e78d4da1ad817c1a12e700d6b61cb` (workflow self-path note is the latest docs/CI commit).
- **Test-first mutation commit:** `80820dada19a64426b18c6d3a55d9166ae580033`.
- **Source-contract fix commit:** `595daf75cb5d7f34627e068752586886c1f2bfab`.
- **IN_PROGRESS marker commit:** `43b8cef9ec0526a27966b1f936f5babc8fb7cb9a`.
- **Workflow trigger note commit:** `d0cbd0b8e18e78d4da1ad817c1a12e700d6b61cb`.

## Proven false-negative and correction

The existing `denyRemoteControl()` implementations on ESP8266 and ESP32 both contain the executable `activeTarget="";` assignment. The source contract checked that condition against raw function text, so replacing the executable statement with a line comment `// activeTarget="";` could satisfy the old regex even though no executable target clear remained.

The test-first mutation `deny-target-comment-spoof` was added to `controller_deny_source_contract.py` on both board sketches. A focused local reproduction confirmed the old raw regex returns true for both the baseline and comment-spoofed mutant. The fix imports the existing offset-preserving `has_empty_string_assignment()` helper from `firmware_source_extract.py` and requires an actual code assignment. The mutation count is now 14 per board (28 total expected).

Focused local helper checks: baseline executable assignment PASS; comment-spoof rejection PASS; offset preservation PASS. These are local predicate checks, not a full repository test run.

## CI status and limitation

- No GitHub Actions run was returned for test-first commit `80820dada19a64426b18c6d3a55d9166ae580033` or final head `d0cbd0b8e18e78d4da1ad817c1a12e700d6b61cb` for either `pull_request` or `push` events. Poll, Native and Full exact-head CI are **NOT RUN** for this change.
- The current #400 base (#398 at `cbe8e2f91178982865333366b93dbff1088003fb`) workflow path filter does not include `controller_deny_source_contract.py`; it does include the workflow file itself. The branch already includes the test path and now documents the self-path trigger, but no new run appeared. The connected GitHub toolset exposes no workflow-dispatch action.
- Earlier parent evidence remains historical only: Poll [#46917320922](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46917320922) PASS 3/3 and Native [#46917320952](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46917320952) PASS / LAB ONLY at tested parent `a3d9c4c0cadbda2985585383f3c06bd08cc27dc8`; Full [#46917320731](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46917320731) FAILED controller parity step 14 after 14/14 target jobs passed. Those runs do not include this UTC16 change.

## Safety / readiness

No runtime `.ino`/`.h`, transport, controller API, coin admission, relay, finance, persistence, replay, signer, witness, migration or release behavior changed. Coin admission and relay remain DENIED. Physical GPIO/electrical recovery, LittleFS power-loss, 150 power cuts and 30-device/24-hour soak remain NOT TESTED. Protected signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff remain NOT ACCEPTED. HARDWARE ACCEPTED: NO. PRODUCTION READY: NO-GO.

**NEXT EXACT ACTION:** run the Poll workflow on exact head `d0cbd0b8e18e78d4da1ad817c1a12e700d6b61cb` through an authorized Actions UI or workflow-dispatch-capable runner; record the exact source job and failure-injection output, then run Native and Full. Keep PR #400 DRAFT/unmerged.

<!-- PHX-HW-20261202T16Z-DENY-TARGET-COMMENT-SPOOF-001:COMPLETE:END -->




## UTC17 superseding live-head correction

The UTC16 line identifying d0cbd0b8e18e78d4da1ad817c1a12e700d6b61cb as the current branch HEAD was stale. Live PR #400 metadata at the start of UTC17 reported branch HEAD abcde86f0768f128151d7185916489db8278d541; d0cbd0b8 is an earlier workflow-note commit, not the current head. The current source/test correction remains 595daf75cb5d7f34627e068752586886c1f2bfab.

UTC17 source fix 358de16815dd5c2830b1b734469b68ea134757c8 adds the missing phoenix/hw-deny-only-controller-restack-* push branch pattern to the Poll workflow. Immediate post-push Actions and combined-status reads returned no run/status for that SHA; exact-head Poll/Native/Full remain NOT TESTED until actual run evidence is returned. No runtime firmware or financial/relay behavior changed; coin and relay remain DENIED; production remains NO-GO.
