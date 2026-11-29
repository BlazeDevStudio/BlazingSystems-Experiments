# PHX-HARDWARE — bounded poll-lab subprocess deadlines

**Date:** 2026-11-29 UTC11  
**Task:** `PHX-HW-381-POLL-RUNNER-TIMEOUT-20261129T11Z`  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**Branch:** `phoenix/hw-active-v06-poll-lab-modularize-20261128-utc22`  
**PR:** [#381](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/381), OPEN / DRAFT / UNMERGED  
**Parent:** #354@`fc842342596786e072630179acfbbc4feeb2ba02`

## Implementation

- Added 30-second compile and 5-second harness deadlines.
- Centralized subprocess invocation in `_run_with_timeout()`.
- Convert TimeoutExpired into a labeled AssertionError with partial stdout/stderr.
- Both runner entry points use the bounded helper; AST checks enforce constants, helper use and timeout argument.
- Added three failure-injection tests: compile timeout, harness timeout, and rejection of a nonpositive timeout before subprocess launch.
- Poll workflow runs on the owned child branch and includes the timeout tests.

## Evidence before this atomic source+handover checkpoint

- RED [Poll #46258394444](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46258394444), job 141332210696: expected failure; both injected TimeoutExpired exceptions escaped uncaught.
- GREEN [Poll #46258536596](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46258536596), job 141332656476: PASS; two timeout tests 2/2 and all existing poll/deny/relay/pending/GPIO checks PASS.
- GREEN [PR Poll #46258543636](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46258543636), job 141332677409: PASS.
- Mbed [#46258543630](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46258543630): 3/3 PASS — source contract 141332926762, core 3.3.13 141332926561, core 4.0.0 141332926711.
- Native [#46258543637](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46258543637), job 141332677658: FAIL at QA-owned PAY-0745; deny-only candidate has no clearPending(true/false) callsites.
- Full [#46258543634](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46258543634), validate job 141332806276: FAIL at HND-0700 because source SHA 6ee3bfd had not yet been recorded; 14/14 target/platform jobs PASS. This atomic source+handover checkpoint requires a new exact-head Full run.

## Safety

No production .ino, controller API, financial state, pending journal, signer, witness, migration, QA-owned source or COE destination changed. Coin/relay admission remains denied. No flash, reset, live money, production migration, signing, deployment, merge or release tag.

**Classification:** runner and host-lab checks CI VERIFIED; pulse model SIMULATED; physical acceptance NOT TESTED; HARDWARE ACCEPTED=NO; PRODUCTION READY=NO-GO.

