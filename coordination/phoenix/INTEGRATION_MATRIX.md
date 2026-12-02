<!-- PHX-MASTER-20261202T23Z-ROUTE-SOURCE-PIN-REFRESH-001:MATRIX:START -->
## UTC23 — COE exact mapped route comparison and role CI

Source main tree `3c32720a899da535849ac9cebb99d47241b712e2` (1,765 blobs) vs COE #26 candidate tree `8a7d4cf81d7227118b876c1138dd2da12345fefa` (207 blobs), both recursive responses non-truncated.

Mapped route exact/different/source-only/destination-only:
- CORE library: 6 / 9 / 0 / 5 (15 source, 20 destination).
- CORE Vendo CGI: 0 / 1 / 0 / 0.
- RENTAL Android: 0 / 0 / 983 / 8.
- RENTAL server: 0 / 1 / 6 / 3.
- PISONET: 13 / 11 / 8 / 23.
- HARDWARE ESP32: 0 / 1 / 2 / 0.
- HARDWARE ESP8266: 0 / 1 / 2 / 0.
- QA tests route: 1 / 3 / 34 / 15.
- RELEASE workflow: 0 / 1 / 0 / 0.

Two Rental Android legal artifacts have no mapped destination counterpart: Launcher `LICENSE` and `assets/license.html`. Source tree has 10 legal-name files; destination has 4. Other source legal files are outside explicit routes and remain unresolved. No semantic equivalence or license satisfaction is inferred.

Current role CI and exact heads are recorded in [UTC23 audit](PHX_MASTER_UTC23_20261202_ROUTE_SOURCE_PIN_REFRESH_EXACT_TREE_AND_ROLE_CI_AUDIT.md). HARDWARE #400 exact-source/PR Poll and Native synthetic pass, but current Build validation fails Controller protocol parity; no physical acceptance. COE #26 FROZEN / NO STAGING.

<!-- PHX-MASTER-20261202T23Z-ROUTE-SOURCE-PIN-REFRESH-001:MATRIX:END -->

<!-- PHX-MASTER-20261202T22Z-HW400-FULL-PARITY-POSTCHECK-003:MATRIX:START -->
## UTC22 final exact-head correction — HARDWARE #400

Docs head `84326b445b64bf2ee281e10fd57504dad038cffb`; source/test `ccb9a2665d55836c151c043ddba38c512fe0720d`. Source Poll [#46988877464](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46988877464) PASS 3/3; Native [#46988927354](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46988927354) PASS / synthetic LAB only; Full [#46988927355](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46988927355) terminal FAIL at Controller parity step 14, job 143850448648, `tests/controllers.sh`. Handover freshness/CI-0701 PASS; ESP8266/ESP32 builds PASS; remaining jobs cancelled after validation failure; downstream bundle/simulation/signing/candidate/release skipped. Latest docs-head Poll #46989431062 and Native #46989431147 IN_PROGRESS; Build #46989431233 QUEUED. No terminal docs-head Full result.

<!-- PHX-MASTER-20261202T22Z-HW400-FULL-PARITY-POSTCHECK-003:MATRIX:END -->

