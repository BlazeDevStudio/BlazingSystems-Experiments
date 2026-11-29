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
