# PHX-HARDWARE UTC07 — GPIO writer lab module split

- Task: `PHX-HW-381-GPIO-WRITER-LAB-MODULARIZATION-20261129T07Z`
- Repository: `BlazeDevStudio/BlazingSystems-Experiments`
- Branch: `phoenix/hw-active-v06-poll-lab-modularize-20261128-utc22`
- PR: https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/381 (OPEN / DRAFT / UNMERGED)
- Parent: #354@`fc842342596786e072630179acfbbc4feeb2ba02`
- Source/test SHA: `648a21cb43eac14926acd85561bd4a5b4fe6330f`

## Change
Split the GPIO writer lab into a source contract, board cases/orchestration, and thin CLI entry point. Added an AST module-boundary check and wired it into the exact-source Poll workflow. No production firmware or shared API changed.

## Evidence
- Poll #46239172264 / job 141271856945: PASS; module boundary and 66/66 GPIO mutation checks passed.
- Initial Poll #46239135821 / job 141271739754: FAIL at entrypoint-docstring handling; corrected in source commit 648a21c.
- Native #46239172273 / job 141271857105: FAIL at QA-owned PAY-0745.
- Mbed #46239172280: pending at checkpoint.
- Full #46239172263 / validate job 141271958740: pre-sync handover freshness failure; docs were synchronized in the following checkpoint.

## Boundaries
- Test/lab-only; no production .ino change.
- Coin/relay admission remains denied.
- Physical GPIO, relay voltage, coin pulse, electrical recovery, power cuts and soak: NOT TESTED.
- HARDWARE ACCEPTED=NO; PRODUCTION READY=NO-GO.

## Next exact action
Revalidate exact docs-head Poll/Mbed/Full. Keep PAY-0745 and controller parity with QA/CORE; do not add dummy clear calls or unsigned config fields.
