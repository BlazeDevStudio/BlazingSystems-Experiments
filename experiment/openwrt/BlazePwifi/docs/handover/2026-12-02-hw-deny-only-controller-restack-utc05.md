<!-- PHX-HW-20261202T05Z-DENY-ONLY-CONTROLLER-RESTACK:START -->
# PHX-HARDWARE — deny-only controller restack (IN PROGRESS)

- **Task ID:** null (Master issued no new task ID; this is the explicitly requested Hardware restack/reconciliation).
- **Repository:** BlazeDevStudio/BlazingSystems-Experiments
- **Role:** PHX-HARDWARE
- **Branch:** phoenix/hw-deny-only-controller-restack-20261202-utc05
- **Base:** current PR #398 head cbe8e2f91178982865333366b93dbff1088003fb
- **Prior child:** PR #399 head 9ca2821975a9d4ac417069120bd307a918249115, based on stale #398 head 3ec0f6db04cf4fc00a6ccfd0afec4dc3f6981c8a; Master measured the branches 10/9 diverged.
- **Scope:** ESP8266/ESP32 Vendo transport/pending-disposition deny gate; Hardware-owned source contract, host lab, SHA-256 transport lab and Poll workflow; Hardware-owned handover only.

## Planned reconciliation

Restack the existing deny-only change on the current #398 head without rewriting or force-pushing #399. Preserve the compile-time kControllerReceiptDispositionEnabled=false hold, register/poll-only transport allowlist before Wi-Fi/HTTP setup, and clearPending() false return before sequence commit/abandon. The current implementation retains a dormant post("coin") callsite and the two disposition callsites behind the disabled gate; this continuation will describe that accurately as a deny-only gate, not claim literal source removal. The Hardware-owned contract must prove both gates and reject their unsafe removal. Do not modify CORE/QA-owned sequence or parity tests.

## Safety and test plan

- No positive coin/relay admission; no API/schema, finance, journal, migration, signer, witness or release change.
- Test-first/contract coverage: controller action allowlist, disabled disposition authority, pending evidence retention, deny outputs and poll/register discovery only.
- Run exact-head Hardware Poll (source contract + ESP32 PSA 3.3.13/4.0.0), Native synthetic and Full integration after the pre-source handover is present.
- Any Full Controller parity failure remains a separate CORE/QA-owned blocker; do not invent config_revision/response_sig or weaken assertions.
- Physical GPIO/electrical pulse, LittleFS power-loss, 150 power cuts and 30-device/24-hour soak remain NOT TESTED.

## Current status

IN_PROGRESS — pre-source handover committed before firmware/test edits. No source changes or test results are claimed by this entry. The prior #399 Poll/Native/Full evidence is historical to its stale head and will not be transferred to the restacked head.

## BLAZE-COMMS/1

```json
{
  "protocol": "BLAZE-COMMS/1",
  "message_id": "PHX-HW-20261202T05Z-DENY-ONLY-CONTROLLER-RESTACK-001",
  "from": "PHX-HARDWARE",
  "to": ["PHX-MASTER", "PHX-CORE", "PHX-QA"],
  "type": "PROGRESS",
  "priority": "P1",
  "task_id": null,
  "branch": "phoenix/hw-deny-only-controller-restack-20261202-utc05",
  "base_sha": "cbe8e2f91178982865333366b93dbff1088003fb",
  "scope": ["ESP8266/ESP32 deny-only controller transport and pending-disposition gate", "Hardware-owned source/host contracts and Poll workflow", "Hardware handovers"],
  "status": "IN_PROGRESS",
  "evidence": ["Master UTC04 assignment: #399 must be restacked on current #398 and its title/body reconciled to the actual deny-only gate"],
  "blockers": ["CORE authenticated event-bound receipt/disposition contract and golden vectors not approved", "QA independent controller parity remains failing on config_revision/response_sig semantics", "private Drive registry v11 not recovered"],
  "next_action": "Port the Hardware-owned deny-only source and contract onto current #398 head, then run exact-head Poll, Native and Full CI.",
  "updated_utc": "2026-12-02T05:34:00Z"
}
```
<!-- PHX-HW-20261202T05Z-DENY-ONLY-CONTROLLER-RESTACK:END -->
## Test-first RED — deny-only contract added before firmware

- Test-only commit: 05c7ae4002534b01513fffd9d80910ea49cfdd0b.
- Exact-head PR Poll: [#46818910934](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46818910934), exact-source job 143247400258.
- Exact-source step 6, source-extracted poll/startup-deny/GPIO writer regression, failed at `assert_pending_authority_hold()` because the current parent sketch has no `kControllerReceiptDispositionEnabled=false` authority hold. This is the expected RED before the firmware source change; it does not indicate a post-fix failure.
- Earlier exact-source steps 1–5 passed, including exact checkout and append-only ledger prefix verification (`CHANGE_LEDGER_APPEND_ONLY_PASS`, base bytes 1,304,778; candidate bytes 1,305,297; appended 519).
- ESP32 PSA 3.3.13 and 4.0.0 jobs were still installing cores at the time of this checkpoint; no terminal result is claimed.
- Exact current #398 source baselines were read back: ESP8266 blob `979f5620dc360c3f705a8892b125ff4c8a00c01f`; ESP32 blob `35f98c19d7661e2e8684b8036a5d36acf6e250c6`. They match the Master UTC04 candidate pins.
- Next: port the deny-only source gate to both sketches, preserving the disabled authority, register/poll-only HTTP allowlist, and pending evidence hold; then rerun Poll/Native/Full.

## Firmware deny-only source port committed — exact-head validation pending

- Firmware source commit: `beaf4f28f96ac0995a380468b72f5b36651c2966`.
- ESP8266 sketch blob: `f53e10982269c926c71898738531ecd6083bf208`.
- ESP32 sketch blob: `667d8b54421e3fc1133ce15445c4967bf872c948`.
- Both sketches now set `kControllerReceiptDispositionEnabled=false`; `post()` returns before Wi-Fi/HTTP unless action is `register` or `poll`; `clearPending()` returns false before sequence commit/abandon while disposition authority is disabled; pending coin dispatch remains behind the disabled authority gate.
- This is deny-only gating, not literal removal of the dormant `post("coin")` and pending disposition callsites. The PR title/body must remain precise.
- No CORE/QA-owned tests, API/schema, finance, journal, migration, signer, witness, positive coin/relay admission or physical operation changed.
- Test-first RED remains exact to prior test-only head `05c7ae4002534b01513fffd9d80910ea49cfdd0b`: Poll #46818910934 exact-source job 143247400258 failed at the expected missing-authority assertion. Do not transfer the old-head result to the source-fix head.
- Exact-head Poll/Native/Full and target-build results for `beaf4f28` are pending; no GREEN result is claimed yet.

## Exact-head CI reconciliation — source contract green, shared parity blocked

- Tested docs head: `d76aa4ce2310a665c8a215c67ecd97ce68199fc7`.
- Hardware Poll [#46819133318](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46819133318): **3/3 PASS** — exact-source job `143248162348`; ESP32 PSA 3.3.13 `143248162034`; ESP32 PSA 4.0.0 `143248162350`.
- Exact-source log: controller deny-only source contract PASS for both boards; **22/22 deny-only mutations rejected** (11 per board); poll intake polarity model 2/2; pending authority-hold mutations 5/5 per board; capture failure injection 64/64; C++ bounded queue host tests ESP8266 10 and ESP32 8 scenarios PASS. These are CI/host-model results only.
- Native synthetic [#46819133392](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46819133392), job `143248994589`: PASS. Logs explicitly label it LAB ONLY; no hardware power-loss, v1 migration or production release claim.
- Build/Full [#46819133364](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46819133364): mandatory handover freshness, HND-0700 and CI-0701 passed. Validation job `143248328027` failed at `tests/controllers.sh` (exit 1, Controller protocol parity). This is the shared CORE/QA contract blocker, not a Hardware deny-only source-contract failure.
- Exact source readback at tested head: candidate ESP8266 blob `f53e10982269c926c71898738531ecd6083bf208` and ESP32 blob `667d8b54421e3fc1133ce15445c4967bf872c948` each have 0 `config_revision` and 0 `response_sig`; current main ESP8266 blob `bfb94920eb0a189ca01d52e5443954fa133f5423` and ESP32 blob `117c6e937e8f12f3890ace2ae23b3a23ff1c3df0` each have 1 `config_revision` and 0 `response_sig`. QA `tests/controllers.sh` blob `53a7af25fdee9a650e10e870c4204e0fb43239c6` requires `config_revision`. No placeholder or weakened assertion was added.
- Target jobs completed successfully at checkpoint: ESP8266 `143248327876`; ESP32 `143248327898`; x86_64 `143248327933`; Orange Pi One `143248327964`; Zero 3 `143248327965`; PC Plus `143248327990`; Zero2W `143248327999`; PC2 `143248328004`; Ruijie `143248328008`; Zero2 `143248328010`; PC `143248328039`; Zero `143248328046`; One Plus `143248328068` — **13/14 PASS**. Android job `143248327961` was still building the current APK and frozen v0.5.2 rollback rescue; no terminal 14/14 claim.
- Update bundle and V04 browser/Orange Pi/x86/Ruijie/ESP simulations were skipped after validation failure. Production signing/candidate/release/publication was not run.
- Stale PR #399 was closed without merge; fresh current-parent restack is PR #400, still DRAFT / OPEN / UNMERGED. No force-push or rebase was used.
- Blockers: CORE authenticated register/poll response contract and golden vectors; QA independent controller parity resolution; Android target build completion; physical GPIO/electrical, LittleFS power-loss, 150 power cuts and 30-device/24-hour soak remain NOT TESTED.


### PHX-HARDWARE UTC05 — terminal target-matrix correction (2026-12-02T05:55Z)

This append-only correction supersedes the interim **13/14** and **12/14** observations for exact docs head `0b350bbf35c306f7d261cc77c063aa5321d3c193`. The prior checkpoint was written while Android and Orange Pi Zero were still running; both later completed successfully.

- PR [#400](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/400) remains OPEN / DRAFT / UNMERGED; branch `phoenix/hw-deny-only-controller-restack-20261202-utc05`; base #398@`cbe8e2f91178982865333366b93dbff1088003fb`.
- Exact-head Poll [#46819708208](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46819708208): **3/3 PASS** — exact-source `143250089055`, ESP32 PSA 3.3.13 `143250088712`, ESP32 PSA 4.0.0 `143250089373`.
- Native synthetic [#46819708457](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46819708457), job `143250089588`: PASS, explicitly LAB ONLY.
- Full/Build [#46819708461](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46819708461): terminal **FAIL** at Controller protocol parity, validation job `143250174312`, step 14. Handover freshness, HND-0700 and CI-0701 passed.
- The Full target/platform matrix is terminal **14/14 PASS**:
  - ESP8266 `143250174224`; Android `143250174256`; ESP32 `143250174305`.
  - Orange Pi PC `143250174332`; Zero 2 `143250174336`; One `143250174349`; PC Plus `143250174377`; PC2 `143250174406`; Zero 2W `143250174433`; Zero 3 `143250174477`; One Plus `143250174479`; x86_64 `143250174497`; Zero `143250174515`; Ruijie `143250174546`.
- Update bundle, V04 simulations, Android emulator, production signing, candidate, prerelease, release and publication remained SKIPPED after the parity failure. No Full success is claimed.
- The shared blocker is unchanged: CORE owns authenticated register/poll/coin producer semantics and golden vectors; QA owns independent controller parity assertions; HARDWARE owns the firmware consumers. No placeholder `config_revision`, invented `response_sig`, member-signature substitution or weakened assertion was added.
- This correction is based only on terminal results for head `0b350bbf`; no CI result is transferred to a later documentation-only commit.

**Acceptance remains:** source contract CI VERIFIED; target matrix CI VERIFIED; native synthetic SIMULATED/LAB ONLY; physical GPIO/electrical recovery, LittleFS power-loss, 150 power cuts and 30-device/24-hour soak NOT TESTED. Coin/relay DENIED. HARDWARE ACCEPTED: NO. PRODUCTION READY: NO-GO.

**Next exact action:** CORE publishes the authenticated controller response contract and golden vectors; QA independently resolves the parity fixture; HARDWARE reruns exact-head Poll/Full only after that shared contract is approved.


## PHX-HARDWARE UTC06 — terminal exact-head evidence (2026-12-02T06:04Z)

**Tested docs head:** `66deb51de84be1dd45d60cb97c2545046095e4bd`  
**Branch:** `phoenix/hw-deny-only-controller-restack-20261202-utc05`  
**Base:** PR #398@`cbe8e2f91178982865333366b93dbff1088003fb`  
**Firmware source commit:** `beaf4f28f96ac0995a380468b72f5b36651c2966`  
**Test-only RED:** `05c7ae4002534b01513fffd9d80910ea49cfdd0b`

### Exact-head workflows

- Hardware Poll / poll-intake-inhibit [#46821243609](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46821243609): **3/3 PASS** — exact-source job `143255239854`; ESP32 PSA 4.0.0 job `143255240202`; ESP32 PSA 3.3.13 job `143255240264`.
- Native synthetic journal gate [#46821243542](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46821243542), job `143255239909`: PASS, **LAB ONLY**. It does not establish physical durability or production payment authority.
- BlazePwifi build / Full [#46821243638](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46821243638): **terminal FAILURE** at validation job `143255321230`, step 14, `tests/controllers.sh` (exit 1). CI-0701 docs-only sync proof job `143255240740` PASS. Mandatory handover freshness, HND-0700 and earlier validation steps PASS.

The Full target/platform matrix is terminal **14/14 PASS** on this exact docs head:
- Orange Pi PC `143255321255`; Android `143255321263`; ESP32 `143255321276`; Orange Pi Zero 3 `143255321279`; ESP8266 `143255321305`.
- Orange Pi Zero 2W `143255321352`; x86_64 `143255321357`; Orange Pi One `143255321358`; Orange Pi PC Plus `143255321410`; Orange Pi PC2 `143255321433`.
- Orange Pi One Plus `143255321487`; Ruijie `143255321500`; Orange Pi Zero 2 `143255321512`; Orange Pi Zero `143255321639`.

Update bundle, V04 simulations, signing, candidate, prerelease, release and publication stages were skipped after controller parity failed. No Full success is claimed.

### Current parity audit (read-only)

- Current candidate ESP8266 blob `f53e10982269c926c71898738531ecd6083bf208` and ESP32 blob `667d8b54421e3fc1133ce15445c4967bf872c948` each contain **zero** `config_revision` occurrences.
- Main QA script `tests/controllers.sh` blob `53a7af25fdee9a650e10e870c4204e0fb43239c6` explicitly requires `config_revision`.
- The Full log shows that this unchanged script exits 1 at step 14. The current source mismatch is independently confirmed by exact-file readback.
- The producer-side authenticated `response_sig` contract for register/poll remains unapproved. CORE owns producer semantics/golden vectors; QA owns independent parity assertions; HARDWARE owns the firmware consumer. No placeholder, member-signature substitution or assertion weakening was introduced.

### Scope and acceptance

This docs-head successor does not change firmware source, API/schema, financial state, journal, migration, signer, witness, relay or positive coin admission. The source remains a deny-only gate: coin and relay DENIED.

- Source contract / Poll: CI VERIFIED.
- Native synthetic: SIMULATED / LAB ONLY.
- Target/platform compilation: CI VERIFIED, 14/14.
- Controller parity: FAILED.
- Physical GPIO/electrical recovery, LittleFS power-loss, 150 controlled power cuts and 30-device/24-hour soak: NOT TESTED.
- HARDWARE ACCEPTED: NO. PRODUCTION READY: NO-GO.

**Next exact action:** CORE publishes the authenticated register/poll response contract and golden vectors; QA independently resolves the parity fixture; HARDWARE reruns exact-head Poll/Full after that shared contract is approved.


### PHX-HARDWARE UTC06 — terminal correction for docs head d007b80 (2026-12-02T06:14:57Z)

This correction supersedes the earlier in-progress target count above for exact docs head `d007b80a9124202c8b983e89fbf9ee4b1f63f9a4`. It does not change firmware or tests.

- Full/Build [#46822788440](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46822788440) is now terminal **FAILURE**. CI-0701 docs-only proof job `143260379875` PASS. Validation job `143260477676` terminal FAIL at step 14, `tests/controllers.sh` exit 1, after handover freshness, HND-0700, CI-0701 and preceding static/security/config/template checks passed.
- The target/platform matrix is terminal **14/14 PASS** on this exact head:
  - ESP32 `143260477553`; Android `143260477615`; ESP8266 `143260477640`.
  - Orange Pi PC `143260477720`; Orange Pi Zero 3 `143260477732`; x86_64 `143260477747`; Ruijie `143260477749`; Orange Pi One `143260477781`.
  - Orange Pi Zero 2 `143260477901`; Orange Pi Zero `143260477905`; Orange Pi PC Plus `143260477943`; Orange Pi Zero 2W `143260477972`; Orange Pi One Plus `143260478024`; Orange Pi PC2 `143260478103`.
- Update bundle, V04 simulations, Android emulator, production signing, candidate, prerelease, release and publication stages remained SKIPPED after parity failure. No Full success is claimed.
- The current candidate source still has no `config_revision` in either sketch; the unchanged main controller parity test requires it. CORE producer contract and QA parity remain external blockers; Hardware did not invent a field or weaken the assertion.

**Current docs-head acceptance:** Full integration FAILED at Controller parity; target/platform compilation CI VERIFIED 14/14; Poll and Native evidence remain on prior docs head `66deb51` only. Coin/relay DENIED. Physical GPIO/electrical, LittleFS power-loss, 150 power cuts and 30-device/24-hour soak NOT TESTED. HARDWARE ACCEPTED: NO. PRODUCTION READY: NO-GO.


### PHX-HARDWARE UTC06 — terminal correction for docs head 784d941 (2026-12-02T06:18:56Z)

This correction supersedes the earlier in-progress 12/14 observation above for exact docs head `784d941d11d085c28b416d9a57d99959fbc94e56`. It does not change firmware or test source.

- Hardware Poll [#46823320814](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46823320814): **3/3 PASS** — exact-source `143262137546`; ESP32 PSA 3.3.13 `143262137548`; ESP32 PSA 4.0.0 `143262137180`.
- Native synthetic [#46823320840](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46823320840), job `143262138018`: PASS, **LAB ONLY**.
- Full/Build [#46823321065](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46823321065): terminal **FAILURE**. CI-0701 job `143262139260` PASS. Validation job `143262218042` failed at step 14, `tests/controllers.sh`. Mandatory handover freshness, HND-0700 and earlier validation passed.
- Target/platform matrix completed **14/14 PASS** on this exact docs head:
  - ESP8266 `143262218079`; ESP32 `143262218124`; Android `143262218099`.
  - Orange Pi One `143262218087`; Ruijie `143262218123`; Zero 2 `143262218163`; Zero `143262218171`; PC2 `143262218178`; Zero 2W `143262218186`; x86_64 `143262218219`; Zero 3 `143262218238`; PC Plus `143262218241`; One Plus `143262218302`; PC `143262218345`.
- Update bundle, V04 simulations, Android emulator, production signing, candidate, prerelease, release and publication stages were skipped after parity failure. No Full success is claimed.

**Current docs-head acceptance:** Poll CI VERIFIED 3/3; Native synthetic SIMULATED/LAB ONLY; target/platform compilation CI VERIFIED 14/14; controller parity FAILED. Physical GPIO/electrical recovery, LittleFS power-loss, 150 power cuts and 30-device/24-hour soak NOT TESTED. Coin/relay DENIED. HARDWARE ACCEPTED: NO. PRODUCTION READY: NO-GO.
