<!-- PHX-HW-20261202T03Z-DENY-ONLY-COIN-DISPATCH:START -->
## PHX-HARDWARE UTC03 — deny-only coin dispatch and pending-disposition hold

**Task ID:** null — Master issued no new task ID; this is one reversible PHX-HARDWARE-owned firmware hardening task.  
**Status:** **CI VERIFIED (source/host contracts)**; Full integration and production gates remain **NOT ACCEPTED**.  
**PR:** [#399](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/399), DRAFT / UNMERGED, child of [#398](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/398).  
**Branch:** \`phoenix/hw-first-pulse-capture-restack-deny-only-coin-dispatch-20261202-utc03\`  
**Base:** PR #398 branch head \`3ec0f6db04cf4fc00a6ccfd0afec4dc3f6981c8a\`  
**Source/contract head:** \`a7ef162f6f0a8c6c1376f7873a286ba5d98cb9c1\`  
**Final test-harness head:** \`df437a105a16ce06ee1fd17ac496a5f532284244\`

### Finding and owned source change

The inherited ESP8266/ESP32 sketches already had \`applyRemoteConfig()\` as deny-only, but retained a dormant \`post("coin")\` path and raw-response \`clearPending(true/false)\` calls. The old path could not currently admit coins because deny flags were false, but leaving raw \`"ok":true\`/error-text clearing behind those flags created a future re-enable hazard before CORE/QA approve the event-bound authenticated receipt/disposition contract.

Both sketches now:
- allow only \`register\` and \`poll\` in the HTTP transport, rejecting all other actions before Wi-Fi/HTTP setup;
- keep \`kControllerReceiptDispositionEnabled=false\` as a compile-time hold;
- gate the pending coin dispatch branch with that disabled authority;
- make \`clearPending()\` return false while the authority is disabled, before sequence commit/abandon;
- keep remote configuration deny-only and keep controller, coin, relay, LED and insert-mode flags false with the target cleared.

The sequence helper and its old callsites remain present only behind the disabled gate to preserve the existing native sequence contract; no coin HTTP request or pending clear can be reached. The QA/CORE-owned \`v060_vendo_sequence_contract.py\` was not edited.

### Test-first and exact-head evidence

- Test-only RED: \`71e32578d16dd9c80d2e091511fd637f7c8c5658\`; Poll [#46804920083](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46804920083), exact-source job \`143200392684\`, rejected the missing register/poll transport allowlist as intended.
- Intermediate harness-authoring failures were retained: the first poll-lab rewrite expected \`return;\` instead of the String-return \`return "";\`; the first native run also exposed the CORE-owned sequence test's requirement to preserve sequence commit/abandon helpers. The final implementation keeps those helpers but hard-gates them, without changing the CORE-owned test.
- Final source/host push Poll [#46806298744](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46806298744), exact-source job \`143205065314\`, ESP32 PSA 4.0.0 \`143205065650\`, PSA 3.3.13 \`143205065755\`: **3/3 PASS**.
- Final source/host PR Poll [#46806290893](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46806290893), exact-source job \`143205038505\`, PSA 4.0.0 \`143205037956\`, PSA 3.3.13 \`143205038331\`: **3/3 PASS**.
- Native synthetic sequence gate [#46806298714](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46806298714), job \`143205064937\`: **PASS**.
- The deny-only source lab injects 11 unsafe mutations per board (22 total): re-enable authority, remove the coin branch gate, remove the clear guard, allow coin/unknown transport actions, enable coin/relay, retain target, apply remote config, and move clear outside the disabled branch. All are required to be rejected.
- PSA host test proves \`post("coin")\` returns without HTTP setup/POST; only register/poll are transport-allowlisted. This is CI/source evidence, not physical hardware evidence.

### Build and Full integration

- Build [#46806290877](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46806290877) checked out exact HEAD \`df437a105a16ce06ee1fd17ac496a5f532284244\`; ESP8266 job \`143205232172\` PASS. The validate job \`143205232293\` failed only because \`tests/handover_gate.sh\` correctly detected the source/workflow commits were newer than \`PROJECT_HANDOVER.md\`. This checkpoint is the required docs successor; rerun after this commit.
- Full integration [#46806298746](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46806298746) also stopped at the same mandatory handover freshness gate. Controller parity was **not reached** in this run. Re-run after the documentation checkpoint; do not infer a parity result from this attempt.
- The previous PR #398 Full attempt remains failed at shared Controller protocol parity. PHX-CORE owns authenticated producer semantics/golden vectors; PHX-QA owns independent parity. PHX-HARDWARE does not invent \`config_revision\` or \`response_sig\`, weaken QA, or change shared APIs.

### Scope and safety

Changed only ESP8266/ESP32 Vendo firmware, Hardware-owned host labs, the Hardware Poll workflow and this handover. No QA/CORE-owned test, controller schema, financial ledger, migration, signer, witness, relay authorization, release, COE path, or other role's source was changed. No secrets, live money, physical flashing, device reset, production migration, deployment, tag or release action occurred. Coin and relay remain DENIED.

**Process note:** the source commit preceded the required \`IN PROGRESS\` handover entry. The mandatory handover gate correctly failed and exposed this omission; this checkpoint records it rather than claiming the policy was followed. Future source edits must create the in-progress entry before the code commit.

### Status classification

- Source/host regression and failure injection: **CI VERIFIED**
- Deterministic models: **SIMULATED**
- Physical GPIO/electrical pulse recovery: **NOT TESTED**
- 150 power cuts: **NOT TESTED**
- 30-device / 24-hour soak: **NOT TESTED**
- Durable denied-pulse quarantine, protected anti-rollback signer/witness, v1→v2 migration and durable accounting/replay: **NOT ACCEPTED**
- HARDWARE ACCEPTED: **NO**
- PRODUCTION READY: **NO-GO**

### Next exact action

PHX-CORE must publish the approved event-bound authenticated receipt/disposition contract and golden vectors; PHX-QA must independently review the deny-only consumer and sequence contract. PHX-HARDWARE keeps the compile-time gate false and does not re-enable coin POST/clear until both approvals are documented.

### BLAZE-COMMS/1 checkpoint

\`\`\`json
{
  "protocol": "BLAZE-COMMS/1",
  "message_id": "PHX-HW-20261202T03Z-DENY-ONLY-COIN-DISPATCH-001",
  "from": "PHX-HARDWARE",
  "to": ["PHX-MASTER", "PHX-CORE", "PHX-QA"],
  "type": "REQUEST_REVIEW",
  "priority": "P1",
  "task_id": null,
  "branch": "phoenix/hw-first-pulse-capture-restack-deny-only-coin-dispatch-20261202-utc03",
  "base_sha": "3ec0f6db04cf4fc00a6ccfd0afec4dc3f6981c8a",
  "scope": [
    "experiment/openwrt/BlazePwifi/esp8266/BlazePwifiVendo/BlazePwifiVendo.ino",
    "experiment/openwrt/BlazePwifi/esp32/BlazePwifiVendo32/BlazePwifiVendo32.ino",
    "experiment/openwrt/BlazePwifi/esp8266/BlazePwifiVendo/controller_deny_source_contract.py",
    "experiment/openwrt/BlazePwifi/esp8266/BlazePwifiVendo/poll_preflight_inhibit_lab.py",
    "experiment/openwrt/BlazePwifi/esp8266/BlazePwifiVendo/esp32_psa_sha256_contract_lab.py"
  ],
  "status": "CI_VERIFIED",
  "evidence": [
    "https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/399",
    "https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/a7ef162f6f0a8c6c1376f7873a286ba5d98cb9c1",
    "https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/df437a105a16ce06ee1fd17ac496a5f532284244",
    "https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46806298744",
    "https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46806290893",
    "https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46806298714"
  ],
  "blockers": [
    "Exact docs-head build and Full integration rerun pending after handover freshness correction",
    "CORE authenticated receipt/disposition contract and golden vectors not yet approved",
    "QA independent controller parity and sequence-contract review pending",
    "Private BLAZE_PROJECT_REGISTRY_v11_20261027.json not recovered from available Drive/Library access"
  ],
  "next_action": "PHX-CORE publishes the event-bound authenticated receipt/disposition contract and golden vectors; PHX-QA independently reviews before any positive coin path is re-enabled.",
  "updated_utc": "2026-12-02T03:58:00Z"
}
\`\`\`

### Copyable resume prompt

Continue PHX-HARDWARE in \`BlazeDevStudio/BlazingSystems-Experiments\`, PR #399, branch \`phoenix/hw-first-pulse-capture-restack-deny-only-coin-dispatch-20261202-utc03\`. Read this handover, PROJECT_HANDOVER.md, docs/handover/CURRENT_STATE.md, CHANGE_LEDGER.md, Master #172 and Hardware #177. Revalidate the branch HEAD and PR #398/#399 before any write. Keep \`kControllerReceiptDispositionEnabled=false\`, transport register/poll-only, coin and relay denied. Do not modify CORE/QA-owned tests or shared APIs; wait for CORE's authenticated event-bound receipt/disposition contract and QA golden-vector approval. Re-run Poll, build and Full on the docs head, record exact job IDs, then perform only the next unblocked Hardware-owned task. No Codex, flashing, live money, migration, signing, release or deployment.
<!-- PHX-HW-20261202T03Z-DENY-ONLY-COIN-DISPATCH:END -->
