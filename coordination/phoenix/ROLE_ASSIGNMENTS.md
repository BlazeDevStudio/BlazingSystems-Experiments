<!-- PHX-MASTER-20261203T00Z-CONTROLLER-PARITY-TEST-FIDELITY-001:ROLES:START -->
## UTC00 — owner actions and exact-head CI

**Controller parity dependency**
- **PHX-QA:** review `tests/controllers.sh:21`; replace stale consumer-side `config_revision` grep with independent deny-only register/poll behavior assertions. Keep producer schema checks.
- **PHX-CORE:** publish authenticated register/poll schema, canonical signed bytes, key identity, nonce/device/action binding, revision rules and golden vectors.
- **PHX-HARDWARE:** keep register/poll consumers deny-only until CORE contract review and QA verification; rerun exact-head Full afterward.
- **PHX-MASTER:** coordinate evidence only; no subsystem source changes.

Exact heads/CI: CORE #252 `c82705f2` build PASS; RENTAL #289 `68928774` build/native-auth PASS; RENTAL #328 `10fc200b` build FAIL / focused checks PASS; PISONET #255 `d01fd164` Windows Release PASS (physical COM untested); HARDWARE #254 `aeade756` focused checks PASS; #283 `4dd0b01b` build FAIL/quarantine PASS; #383 `47dd4c91` build FAIL/Native+Poll PASS; #395 `e9d6497c` build FAIL/Poll PASS; #400 `169f4981` PR Poll+Native PASS / Build parity FAIL; QA #290 `5c29d159` synthetic Release PASS; QA #292 `75a3f66d` no exact-head run; RELEASE #291 `bf339a76` no exact-head run.

<!-- PHX-MASTER-20261203T00Z-CONTROLLER-PARITY-TEST-FIDELITY-001:ROLES:END -->

<!-- PHX-MASTER-20261202T23Z-ROUTE-SOURCE-PIN-REFRESH-001:ROLE:START -->
## UTC23 — current role heads and HARDWARE #400 parity correction

PR heads and exact-head CI were refreshed; full evidence is in [UTC23 audit](PHX_MASTER_UTC23_20261202_ROUTE_SOURCE_PIN_REFRESH_EXACT_TREE_AND_ROLE_CI_AUDIT.md). CORE #252 build PASS; RENTAL #289 build/native-auth PASS; #328 main build FAIL with focused API21/23/native-auth/APK identity PASS; PISONET #255 Windows Release PASS; HARDWARE #254 focused checks PASS; #283/#383/#395 retain build failures with listed focused passes; QA #290 Windows Release PASS (not physical COM); QA #292 and RELEASE #291 have no exact-head runs.

HARDWARE #400 current docs/PR HEAD `169f4981b9435ccaca5be25c1e68254103ead1fd`, source/test SHA `ccb9a2665d55836c151c043ddba38c512fe0720d`. Exact-source Poll [#46990145548](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46990145548) and PR Poll [#46990152310](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46990152310) PASS; Native [#46990152443](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46990152443) PASS / synthetic LAB only; Build [#46990152379](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46990152379) fails Controller protocol parity while 14/14 target builds pass. CORE contract and independent QA parity remain blockers. #400 PR body still names older docs head `1e997a12`; HARDWARE owns its correction.

<!-- PHX-MASTER-20261202T23Z-ROUTE-SOURCE-PIN-REFRESH-001:ROLE:END -->

<!-- PHX-MASTER-20261202T22Z-HW400-FULL-PARITY-POSTCHECK-003:ROLE:START -->
## UTC22 final exact-head correction — HARDWARE #400

Latest docs head `84326b445b64bf2ee281e10fd57504dad038cffb`; source/test `ccb9a2665d55836c151c043ddba38c512fe0720d`. Source Poll [#46988877464](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46988877464) PASS 3/3; Native [#46988927354](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46988927354) PASS / LAB only; Full [#46988927355](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46988927355) terminal FAIL at `tests/controllers.sh` / Controller protocol parity step 14 (job 143850448648), after handover freshness and CI-0701 pass; ESP8266/ESP32 targets pass; downstream stages skipped. Latest docs-head Poll #46989431062 and Native #46989431147 IN_PROGRESS; Build #46989431233 QUEUED. CORE/QA parity remains blocker; no physical acceptance.

<!-- PHX-MASTER-20261202T22Z-HW400-FULL-PARITY-POSTCHECK-003:ROLE:END -->

