# PHX-HARDWARE UTC08 — remote-config deny-lab modularization

**Role:** PHX-HARDWARE  
**Task:** PHX-HW-381-REMOTE-CONFIG-DENY-LAB-MODULARIZATION-20261129T08Z  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**PR:** [#381](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/381), OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-active-v06-poll-lab-modularize-20261128-utc22`  
**Parent:** #354@`fc842342596786e072630179acfbbc4feeb2ba02`  
**Pre-change HEAD:** `e620e55b25f4a62d10be5da1230b0a8c437da581`

## Scope and implementation

The Hardware-owned `remote_config_deny_lab.py` was a single 173-line module mixing source-policy checks, embedded C++ harness generation, compiler process handling, board-specific mutation cases and CLI startup. This cleanup separates those responsibilities without changing the deny-only contract or production firmware:

- `remote_config_deny_lab_contract.py`: pure source-level deny contract.
- `remote_config_deny_lab_harness.py`: C++ fixture generation and compile/run lifecycle.
- `remote_config_deny_lab_cases.py`: ESP8266/ESP32 fixtures, mutation cases and suite orchestration.
- `remote_config_deny_lab.py`: thin CLI entry point.
- `remote_config_deny_lab_module_contract.py`: AST ownership/import-boundary regression.
- Workflow path filters and exact-source step now include the module-boundary guard.

The existing source contract, 6/6 payload/polarity host cases and missing-deny failure injection were moved verbatim into their owning modules. No .ino behavior, controller API, coin admission, relay admission, pending journal, finance, signer, witness, migration, QA-owned test or COE destination was changed.

## Verification status at commit creation

- Local execution: NOT RUN in this runtime.
- Exact-head GitHub Poll workflow: PENDING; run ID not yet available at commit creation.
- Mbed/Full/Native workflows: NOT RUN at commit creation.
- Physical relay/GPIO/coin acceptance: NOT TESTED.

## Blockers and next exact action

- CORE/QA authenticated register/poll/receipt/disposition contract review remains outstanding. No active-v0.6 intake-inhibit or positive admission change is made without that review.
- Native PAY-0745 and Full controller parity failures from the previous exact #381 head remain unresolved and owner-assigned to CORE/QA; this cleanup does not alter them.
- Private v11 Drive registry remains inaccessible through the connected tools; no older registry was substituted.

**NEXT:** verify the exact new commit's Poll workflow and module-boundary output; then re-read all role-owned refs before selecting any further firmware behavior change. Keep coin/relay admission DENIED.

**Classification:** cleanup source committed; CI pending; host behavior SIMULATED; hardware acceptance NOT TESTED; PRODUCTION NO-GO.


---

## PHX-HARDWARE UTC08 — terminal remote-config deny-lab modularization CI (2026-11-29)

**Role:** PHX-HARDWARE · **Task:** PHX-HW-381-REMOTE-CONFIG-DENY-LAB-MODULARIZATION-20261129T08Z  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments` · **PR:** [#381](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/381) OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-active-v06-poll-lab-modularize-20261128-utc22` · **Parent stack:** #354@`fc842342596786e072630179acfbbc4feeb2ba02`  
**Source/test commit:** [`743097db48017a7dc08e0d4ab182a752e3ab61ff`](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/743097db48017a7dc08e0d4ab182a752e3ab61ff)

### Terminal exact-head GitHub Actions

- Poll [#46244722584](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46244722584), job `141289155977`: **PASS**. Exact checkout, poll-lab module boundary, poll/relay/pending regression, new remote-config module boundary, 6/6 remote-config payload/polarity cases, request-auth guard, output-enable guard, GPIO module boundary and 66/66 GPIO writer mutations all pass.
- Mbed TLS [#46244722570](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46244722570): **3/3 PASS** — source contract job `141289156272`; ESP32 core 4.0.0 job `141289156378`; core 3.3.13 job `141289156454`. Both target builds staged clean source and produced byte-identical A/B application images per core.
- Native Synthetic Journal [#46244722571](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46244722571), job `141289155947`: **FAIL** at QA-owned PAY-0745. Candidate ESP8266/ESP32 sketches have zero `clearPending(true)` and zero `clearPending(false)` callsites; no dummy/unsafe disposition calls were added.
- Full BlazePwifi [#46244722565](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46244722565): **TERMINAL FAIL** at Controller protocol parity, validate job `141289206823`. Mandatory handover freshness, HND-0700 and CI-0701 passed. All **13/13 target/platform build jobs PASS** and Android job `141289206793` PASS. Update bundle, simulations, signing handoff and publication stages were skipped.

### Exact source comparison and remaining blockers

- Candidate ESP8266/ESP32 sketch blobs `4eac4226` / `0c698078`: zero `config_revision`, `response_sig`, `clearPending(true)` and `clearPending(false)` occurrences.
- Active v0.6 ESP8266/ESP32 blobs `12c4bb82` / `29f1125d`: one `config_revision`, one `clearPending(true)` and one `clearPending(false)` per board; `response_sig` remains absent.
- Active v0.6 still performs synchronous `post("poll")` before the first coin-pin sample on both boards. Host simulation is not physical pulse acceptance. Keep admission DENIED.
- CORE/QA authenticated register/poll/receipt/disposition contract review remains outstanding. Master PR #288 remains at `01a482c86689ae7c3e792fbf3baf86a356e2fef5` and its role/matrix still pin #381 to the earlier `f734bee8` / `82e5eadd` heads; refresh requested, no Master-owned files edited.
- Protected DRAFT heads revalidated: #239 `d83b715b`, #254 `84c442a4`, #283 `4dd0b01b`; parent #354 `fc842342`. #283 comment [6883020442](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/283) confirms failed append returns before clearPending, but quarantine helper is definition-only; current register/poll still lacks approved response_sig.
- #266 remains OPEN / 0-of-7 accepted; #177, #34, #31, #32 and #43 remain OPEN. COE main `a6513ab4`; PR #26 `b382d233` remains OPEN/DRAFT/FROZEN / NO STAGING.
- Private `BLAZE_PROJECT_REGISTRY_v11_20261027.json` unavailable through the current connector surface. Library search surfaced v7 and older only; no Google Drive connector is exposed. No older registry substituted.

### Readiness

Remote-config/poll/GPIO source-lab contracts and ESP32 Mbed TLS 3/4 builds: **CI VERIFIED**. Blocking-poll behavior: **SIMULATED**. Native PAY-0745 and Full controller parity: **FAILED**. Physical coin/GPIO/relay/electrical recovery, LittleFS power-loss, 150 power cuts and 30-device/24-hour soak: **NOT TESTED**. Protected signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff: **NOT ACCEPTED**. **HARDWARE ACCEPTED=NO; PRODUCTION READY=NO-GO.**

**NEXT EXACT ACTION:** Master refreshes its #381 pins; CORE publishes the authenticated register/poll/receipt/disposition contract and golden vectors; QA reconciles PAY-0745/controller parity with source-linked semantic tests. Hardware remains deny-only pending that review. No merge, flash, migration, signing, release or deployment.

---



---

## PHX-HARDWARE UTC08 follow-on — Master pin and repository rename recheck (2026-11-29)

**Current Hardware docs head before this note:** `17048476e357c722e091a5f5a3330cf471ded43f`  
**Source/test SHA:** `743097db48017a7dc08e0d4ab182a752e3ab61ff`  
**Master PR #288 current head:** `775930fa4519104d5226b1328ad853656c9c5f48` (OPEN / DRAFT / UNMERGED).

Master's UTC08 ROLE_ASSIGNMENTS/INTEGRATION_MATRIX at #288 head `775930fa` still records Hardware #381 at the earlier docs/source heads `e620e55b` / `648a21cb`. This is a timing race: the Master UTC08 report timestamp is 08:39Z, before the Hardware source/test commit `743097db` and docs head `17048476`. Hardware has requested a Master-owned pin refresh to docs `17048476` / source `743097db`; no Master-owned file was edited.

Repository rename verification: GitHub resolves the canonical repository as `BlazeDevStudio/BlazingSystems-Experiments`; the legacy API path `BlazingSystems/BlazingSystems-Experiments` returns `Moved Permanently`. Root `README.md` still labels the portfolio “BlazingSystems — Experiments” and links the old `github.com/BlazingSystems` profile/projects/labs/archive URLs. This is a Master/Repo-Admin metadata cleanup request; Hardware did not edit the root README.

COE remains unchanged: main `a6513ab4412b4c014eee2863e45cbe32d06cb243`; PR #26 `b382d233ff06c8791b1028bed3c617cc7b670d12`, OPEN/DRAFT/FROZEN / NO STAGING. The private v11 registry itself was not accessible; Library search surfaced v7 and older, plus a checkpoint that references the v11 Drive ID but is not the registry. No Google Drive connector is exposed and no older snapshot was substituted.

**Next:** Master refreshes #381 pins and updates legacy README links if authorized; CORE/QA resolve the shared authenticated controller and pending-disposition contract. Hardware remains deny-only.

---

