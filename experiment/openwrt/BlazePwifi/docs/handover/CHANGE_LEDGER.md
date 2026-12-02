# PHX-HARDWARE change ledger — 2026-11-20 UTC05

- PR #254 branch `phoenix/hardware-core252-deny-consumer-20261030`.
- Test-first RED: `26fae74219c505e5c9119ca4ca33de0eac039183`; focused run [44682886902](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/44682886902), job 136110238848, ASan/UBSan stack-buffer-overflow at hex64 parser-span read.
- Implementation: `45f5c27db23e423acaf94d2522634536d734b4d2`; length-aware digest/signature/canonical spans; no strlen on parser-owned input; admission helpers remain false.
- Focused exact-head run [44683172568](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/44683172568) was IN_PROGRESS when this entry was written. Full runs 44683172700 and 44683165768 were PENDING.
- Lab/CI only. No application integration, hardware acceptance, signing, financial or production authority.

## UTC05 exact-head follow-up

- Narrow handover successor: `b541db182c2bba9d7b8cec17147e4d9cf0050577`.
- Focused [44683293103](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/44683293103), job 136111544480: PASS at source/docs anchor 9657280; ASan/UBSan; 5/5 synthetic checks; Phase A deny guard.
- Full [44683292995](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/44683292995), validation job 136112096462: FAILED mandatory handover freshness because canonical handovers predated the narrow handover. ESP8266 passed; other jobs were running at last read. No Full PASS.
- Canonical handovers updated after narrow handover; new exact-head Full run must confirm freshness.
- LAB ONLY / HARDWARE NOT TESTED / PRODUCTION NO-GO.


## 2026-12-01 UTC22 — PHX-HW-20261201T22Z-ESP32-SHA256-PSA4-COMPAT

- **scope / priority:** ESP32 sketch SHA-256 provider compatibility; P2 build compatibility.
- **status:** validated source change; PR placement blocked pending explicit Master stack selection.
- **branch / base:** `phoenix/hardware-core252-deny-consumer-20261030` / #239@`d83b715b116185107737fef721c2eece8feebf39`.
- **commits:** preflight `f555ad16347846bdb81d7fd081a7ebd423968497`; source/test `20d28b5b039ff9ad6486e0bb6c120831c23f3d72`.
- **paths:** ESP32 `BlazePwifiVendo32.ino`, new `Sha256Compat.h`, native Mbed TLS vector test, PSA4 failure-injection test and fixtures, focused GitHub Actions workflow.
- **RED:** prior Full #44683629491 at 84c442a failed ESP32 compile because core 4.0.0 lacks `mbedtls/sha256.h`; handover gate also failed due no dated ledger heading.
- **GREEN / focused:** #46524452596 job 142221618411 PASS (Mbed TLS 2/3 vectors, PSA4 init/hash/length failure injection, deny checks); Native #46524452533 job 142221618761 PASS; ControllerAuth focused #46524452298 job 142221618260 PASS.
- **Full exact source:** #46524437815 at 20d28b terminal FAIL at validation job 142221675824 because CHANGE_LEDGER lacked `## 2026-`; all 14/14 target/platform jobs PASS including ESP32 142221676123 and Android 142221676339. Duplicate PR run #46524452668 had transient ESP32/ESP8266 core-install failures plus the same handover failure.
- **behavior / rollback:** SHA-256 digest bytes and lowercase hex remain unchanged on success; errors return false/empty digest. ControllerAuthV1Lab remains Mbed TLS 2/3 only; no PSA HMAC adapter. Revert the isolated header, sketch include/call and focused tests/workflow if rejected. No protocol, coin, relay, GPIO, financial, witness or migration changes.
- **blockers:** Master role matrix does not select #254; prior #254 comment says stack selection pending. CORE producer contract and QA parity remain separate cross-role work.
- **NEXT ACTION:** Master explicitly selects #254 child placement or directs moving this compatibility fix to #239; then run Full at the synchronized docs head and obtain QA review. Production remains NO-GO.



## 2026-12-01 UTC22 — PHX-HW-20261201T22Z-ESP32-SHA256-PSA4-COMPAT — DOCS-HEAD FULL PROGRESS

- **docs head:** `f7ca7214911842af0222726168a0c8e5eb214698`; source/test SHA `20d28b5b039ff9ad6486e0bb6c120831c23f3d72`.
- **Focused:** SHA256 #46525325513 job 142224681344 PASS; ControllerAuth #46525325734 job 142224679969 PASS; Native #46525325702 job 142224680358 PASS.
- **Full:** #46525316031 still IN PROGRESS. CI-0701, handover freshness, fail-closed regression, and Full validation job 142224787623 PASS; Android job 142224787381 PASS; update bundle 142226485337 PASS; 13/14 target/platform jobs PASS. ESP32 job 142224787491 failed before compile at ESP32 core dependency download (HTTP 618). v0.4 x86 simulation and Android emulator still running; v0.4 ESP simulation and release/signing/publication skipped.
- **Retry blocked:** single-job rerun request for 142224787491 received HTTP 403 because workflow run 46525316031 is still running. Retry only after run is terminal.
- **Earlier source exactness:** Full #46524437815 at source SHA 20d28b5 had 14/14 target/platform jobs PASS, including ESP32 compile.
- **Disposition:** source/test is CI VERIFIED; current docs-head Full is nonterminal; PR #254 remains OPEN/DRAFT/UNMERGED and pending Master stack selection. Physical acceptance NOT TESTED; production NO-GO.



## 2026-12-01 UTC22 — PHX-HW-20261201T22Z-ESP32-SHA256-PSA4-COMPAT — FULL TERMINAL

- **current branch docs head before this record:** `4584b248af4ee1ec09f231eb2b15ab9df161fd4b`; **tested Full docs head:** `f7ca7214911842af0222726168a0c8e5eb214698`; **source/test SHA:** `20d28b5b039ff9ad6486e0bb6c120831c23f3d72`.
- **Full:** #46525316031 terminal SUCCESS after single-job ESP32 retry. CI-0701 142224647357 PASS; validation 142224787623 PASS; Android 142228674675 PASS; update bundle 142228596999 PASS; 13 firmware targets + Android 14/14 PASS; all v0.4 simulations and emulator PASS.
- **ESP32:** initial install job 142224787491 failed before compile (HTTP 618); retry 142228592108 PASS, core installed, sketch compiled, artifact 15429892273 uploaded; 76% flash / 15% RAM.
- **Focused:** SHA256 #46525325513 job 142224681344 PASS; ControllerAuth #46525325734 job 142224679969 PASS; Native #46525325702 job 142224680358 PASS.
- **Skipped by policy:** production import signed APK, production signing handoff, candidate gate, release and prerelease publication. No release or production approval.
- **Disposition:** CI VERIFIED for the bounded SHA provider compatibility source and target build. PR #254 remains OPEN/DRAFT/UNMERGED and pending Master stack selection. Hardware NOT TESTED; PRODUCTION NO-GO.
- **Next:** Master selects #254 child placement versus move to #239; QA reviews failure-injection coverage; no retarget/rebase/merge until selection.


## 2026-12-02 UTC11 — PHX-HW-20261202T11Z-CONTROLLERAUTH-VERSION-GUARD-001

- **PR / branch:** #254 / `phoenix/hardware-core252-deny-consumer-20261030`; OPEN / DRAFT / UNMERGED; base #239@`d83b715b116185107737fef721c2eece8feebf39`.
- **Starting head:** `1df6a0e169a98a879e3783297255722fb2f4b8b5`; initial test/workflow commit `1df6a0e169a98a879e3783297255722fb2f4b8b5`.
- **Change:** add `tests/v060_controller_auth_version_guard.sh` and run it in `phx-hw-controller-auth-focused.yml`. The first version rejected unversioned, Mbed TLS 1.x and 4.x. This co-commit adds positive Mbed TLS 2.x/3.x allowlist checks, keeping the PSA4 SHA adapter separate from the legacy HMAC lab.
- **Exact initial focused:** [#46874896091](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46874896091), job 143438393708 PASS; header 5/5 and negative version guard 3/3.
- **Exact SHA compatibility:** [#46874896175](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46874896175), job 143438395101 PASS; Mbed TLS 2/3 vector and PSA4 init/hash/length failure injection PASS.
- **Initial Full:** [#46874896215](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46874896215), validation job 143438508942 FAILED at mandatory handover freshness because the source/workflow commit preceded the canonical handover. The gate behaved as designed; no downstream Full acceptance is inferred.
- **Native synthetic:** [#46874896208](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46874896208) was in progress at this entry; no terminal claim.
- **Safety:** test-only guard coverage; no firmware runtime, protocol, coin, relay, finance, witness, migration, signer, flash, reset or release changes. Coin/relay DENIED; hardware NOT TESTED; production NO-GO.



## 2026-12-02 UTC11 — PHX-HW-20261202T11Z-CONTROLLERAUTH-PUSH-TRIGGER

- Updated .github/workflows/phx-hw-controller-auth-focused.yml to run on push to phoenix/hardware-core252-deny-consumer-* and pull_request for the same four source/workflow paths; explicit permissions: contents: read.
- Reason: GitHub API branch update produced push CI but no PR-synchronize event for the previous exact-head version-guard change. Push trigger provides focused exact-head execution for the five-case allowlist test.
- This is CI plumbing only. No firmware runtime or security/financial authority changed. Full #46875566540 at starting SHA 31dcb4e2ff3cc913ce2614535bbe551514f0ae06 had handover freshness and Controller parity PASS, 13/14 targets complete and Android in progress; terminal status pending.
