# PHX-HARDWARE UTC13 PENDING DISPATCH DENY

**Role:** PHX-HARDWARE  
**Task:** `PHX-HW-177-PENDING-COIN-DISPATCH-DENY-20261129T13Z`  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**Issue:** [#177](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/issues/177)  
**Draft PR:** [#382](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/382)  
**Branch:** `phoenix/hw-active-v06-poll-intake-inhibit-20261129-utc12`  
**Base:** `blazepwifi-v0.6.0-audit-foundation@2fbd2475e9f54878c316fa7cea2f228386b0e859`  
**Source/test SHA:** `0f0b39e14e8d4c7e3dea91aa7e4d0d85a9df9b9d`

## Proven gap

The deny-only firmware disabled controller/coin/relay outputs and preserved pending records, but the pending dispatch branch still posted a stored event when Wi-Fi was connected. That bypassed the deny-only controller state and could cause a financial ACK/credit.

## Change

Both ESP8266 and ESP32 now require `controllerEnabled && coinEnabled && insertMode` before the pending `post("coin")`. Pending journal fields and files remain untouched. Denied state prevents POST/ACK/clear; it does not discard evidence.

## Tests

The source-extracted lab now inspects the actual enclosing pending-POST condition, injects six missing-guard mutations per board, and compiles that exact condition with the real `applyOutputs()` and `denyRemoteControl()` bodies. Host fixtures exercise each authorization flag, pending readiness, Wi-Fi state, the allowed fixture path, and preservation of pending evidence after deny.

- Focused Poll [46270314031](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46270314031), job `141369550010`: expected intermediate failure at handover freshness because this source commit preceded docs sync; source assertions were not reached.
- Native Synthetic Journal [46270314025](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46270314025), job `141369549908`: PASS (host/native).
- Full [46270314042](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46270314042): CI-0701 PASS; validate failed at controller parity because the deny-only candidate omits unapproved `config_revision`; ESP8266 PASS; remaining matrix was still running at this checkpoint.

## Safety and limitations

This is SIMULATED/CI work only. It does not prove real pulse conditioning, relay polarity under load, durable flash behavior, power-cut recovery, or end-to-end receipt semantics. No live money, physical flashing, device reset, migration, signing, deployment, merge or release tagging occurred. Hardware accepted=NO; production ready=NO-GO.

**Next exact action:** rerun Poll and Full on the docs-synchronized PR head, then obtain MASTER, CORE and QA review before integration.
