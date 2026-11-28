


## 2026-11-28T21:50Z — PHX-HARDWARE GPIO contract module split

Task `PHX-HW-177-GPIO-CONTRACT-MODULE-SPLIT-20261128T21Z`; PR #380; branch `phoenix/hw-gpio-writer-reconcile-20261128-utc17`; source/test commit `6ba00822fe91b93861a886443cbd993090260c06`.

Extracted GPIO writer-authority checks into `gpio_write_authority_lab_contract.py` and retained the original public import as a compatibility re-export. The mixed poll/register/storage contract shrank from 459 to 349 lines; the new GPIO module is 126 lines. Added the module to both Poll workflow path filters and added `handover_gate.sh` to the Poll workflow. No firmware sketch/API/financial behavior changed.

Poll run #46193394622 job 141129075823 PASS: 54/54 GPIO API/register mutations rejected across both board fixtures; simulated-only. Full run #46193394619 validation job 141129177161 failed at handover freshness before product assertions; target jobs were pending at this checkpoint. Mbed run #46193394635 pending. Physical acceptance NOT TESTED; production NO-GO.
