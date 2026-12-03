# Controller register/poll authentication contract — coordination gate

**Status:** BLOCKED pending CORE-owned protocol definition and QA-owned independent tests.  
**Owners:** CORE = producer/wire contract; HARDWARE = firmware consumer; QA = independent tests; MASTER = coordination only.

## Required boundary

The CGI register/ping and poll endpoints currently return controller/configuration fields, including `config_revision`, but the observed response bodies do not carry the authenticated response envelope required for trusted firmware configuration updates. Member endpoint signatures are separate and do not authenticate controller register/poll responses.

Until CORE publishes the approved contract and QA independently verifies it:

- Register/poll is discovery-only.
- Remote configuration application remains disabled.
- Controller, coin, relay and LED admission remain denied.
- No remote field may change GPIO, timing, output polarity, enable state, coin disposition or paid state.
- A revision value is metadata, not proof of authenticity or freshness.
- A signed request does not authenticate an unsigned response.
- No invented `response_sig`, implicit shared-secret assumption, downgrade fallback or fail-open compatibility path is allowed.

## Test-fidelity correction

The active v0.6 `experiment/openwrt/BlazePwifi/tests/controllers.sh` requires literal `config_revision` in each firmware sketch. The current #400 candidate intentionally makes `applyRemoteConfig()` a no-op and calls `denyRemoteControl()`. That static grep encodes legacy consumer behavior, not the current deny-only interface.

QA should replace that consumer-side literal requirement with source-linked negative assertions or a host test proving:

1. Register/poll responses cannot change runtime configuration while no authenticated envelope is approved.
2. `denyRemoteControl()` disables controller/coin/relay/LED admission and leaves outputs off.
3. Pending pulse/journal evidence is preserved; denial must not silently clear paid/pending state.
4. Malformed, missing, stale, replayed or wrongly bound authenticated envelopes remain denied.
5. Producer-side schema checks remain separate from consumer authentication checks.

CORE must specify canonical response bytes, algorithm, key identity/provisioning boundary, nonce/device/action binding, revision monotonicity, error semantics and golden vectors. QA must test the vectors independently before HARDWARE enables a consumer.

## Evidence anchors

- Test blob: `53a7af25fdee9a650e10e870c4204e0fb43239c6`.
- Candidate ESP8266 blob: `bb3198137dc85156c5b6cf9a2292b54419fee900`.
- Candidate ESP32 blob: `6e2b8a95d1c9cffe385ced7fde6a7fa9f1cb4658`.
- Source/test SHA: `ccb9a2665d55836c151c043ddba38c512fe0720d`.
- Current docs HEAD: `169f4981b9435ccaca5be25c1e68254103ead1fd`.
- Failing validation: [run #46990152379, job 143854794569](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46990152379/job/143854794569).

This contract grants no coin, relay, signing, migration, flash, merge or release authority.
