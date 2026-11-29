

## 2026-11-29 UTC22 — PHX-HARDWARE GPIO guard line-ending regressions

- PR #384 remains OPEN / DRAFT / UNMERGED on \`phoenix/hw-active-v06-output-guard-offsets-20261129-utc21\`; source/test SHA \`cf24f4052c1a7a743033eb58b399b0f5992d23c8\`.
- Expanded the Hardware-owned GPIO guard source-offset regression from one LF continued include to LF, CRLF and mixed multiple continued includes on both boards.
- Each of three writer guards is tested under each of three fixture variants for ESP8266 and ESP32: 18 missing-guard rejection injections. The test also confirms the legacy normalized match masks the diagnostic and its offsets cannot safely slice the original source.
- Exact-source Poll #46316652789, job 141514969101: PASS. Logs confirm all six board/fixture combinations and the existing 4/4 output sequence checks. Mbed 3.3.13 job 141514969271 and core 4.0.0 job 141514968846 were in progress at this entry; no result claimed.
- Pre-sync Full #46316652791 validation stopped at handover freshness before this docs sync; it is superseded.
- Host-lab-only; no production sketch, controller API, coin/relay admission, pending journal, finance, signer, witness, migration, QA source or COE destination changed. Physical acceptance NOT TESTED; PRODUCTION NO-GO.
