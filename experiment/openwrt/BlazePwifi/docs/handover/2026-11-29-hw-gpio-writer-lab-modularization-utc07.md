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

---

## Terminal exact-docs-head CI update (2026-11-29 UTC07)

Tested docs head: `88ca30f3036598c7ba8659413fa6a5c3ff27dbeb`.

- Poll #46239335152 job 141272363535: PASS; module boundary and 66/66 GPIO mutations passed.
- Mbed #46239335165: 3/3 PASS (source contract, ESP32 core 3.3.13 and 4.0.0).
- Native #46239335159 job 141272363822: FAIL at QA-owned PAY-0745; no unsafe disposition calls added.
- Full #46239335209: TERMINAL FAIL at Controller protocol parity; HND-0700 and freshness passed; 14/14 target/platform builds plus Android passed; update/simulation/signing/publication skipped.
- Current candidate sketches have zero config_revision; main has one per board. The candidate also has no clearPending(true/false) callsites. Do not add decoy fields or calls.
- The original #283 unconditional-clear audit lead is not present at live head 4dd0b01: failed quarantine append returns before clearPending, but the helper has no active callsite and current main still has no approved response_sig.
- Private registry v11 remains inaccessible; only v7/older Library snapshots surfaced. No Drive connector is exposed.
- HARDWARE ACCEPTED=NO; PRODUCTION READY=NO-GO.

Next exact action: Master refreshes #381 pins; CORE/QA reconcile the controller and pending-disposition contracts; Hardware continues deny-only work.
