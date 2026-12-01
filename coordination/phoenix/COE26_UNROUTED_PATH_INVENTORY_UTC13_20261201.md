# COE PR #26 — uncovered path inventory (UTC13)

PR #26 @ b382d233ff06c8791b1028bed3c617cc7b670d12. Manifest blob e4db324315a1b3543fec17a148fbf960170fcb29, 11 routes, DRAFT_REVIEW_ONLY. Changed paths: 205; explicit non-broad route matches: 102; uncovered: 103.

Coverage means exact-file or directory-prefix match against a route that is not manual-file-mapping-required and does not set copy_permitted=false. Null targets are not destination routes. Broad Rental/ is excluded. This is a routing-gap inventory, not migration authorization.

## Group counts
- .github: 4
- <root>: 1
- Hardware: 2
- Pisowifi: 55
- Rental: 7
- Shared: 19
- docs: 9
- tools: 6

## Uncovered paths
### .github (4)
- .github/workflows/case-collision-guard.yml
- .github/workflows/hardware-ci.yml
- .github/workflows/pisonet-softtimer-windows.yml
- .github/workflows/rental-ci.yml

### <root> (1)
- .gitignore

### Hardware (2)
- Hardware/README.md
- Hardware/tests/test_firmware_hardening.sh

### Pisowifi (55)
- Pisowifi/AUDIT_PASS_01.md
- Pisowifi/AUDIT_PASS_02.md
- Pisowifi/AUDIT_PASS_03.md
- Pisowifi/AUDIT_PASS_04.md
- Pisowifi/AUDIT_PASS_05.md
- Pisowifi/AUDIT_PASS_06.md
- Pisowifi/AUDIT_PASS_07.md
- Pisowifi/AUDIT_PASS_08.md
- Pisowifi/LICENSE
- Pisowifi/MIGRATION_MAP.md
- Pisowifi/README.md
- Pisowifi/RECOVERY_STATUS.md
- Pisowifi/SOURCE_INTAKE.json
- Pisowifi/docs/ISSUE_31_LEDGER_GATE.md
- Pisowifi/openwrt/rootfs/etc/blazepwifi/portal/portal.json
- Pisowifi/openwrt/rootfs/etc/config/blazepwifi
- Pisowifi/openwrt/rootfs/etc/init.d/blazepwifi
- Pisowifi/openwrt/rootfs/etc/init.d/blazepwifi-remote-admin
- Pisowifi/openwrt/rootfs/etc/init.d/blazepwifi-remote-guard
- Pisowifi/openwrt/rootfs/etc/init.d/blazepwifi-update-guard
- Pisowifi/openwrt/rootfs/etc/uci-defaults/99-blazepwifi
- Pisowifi/openwrt/rootfs/lib/upgrade/keep.d/blazepwifi
- Pisowifi/openwrt/rootfs/usr/sbin/blaze-appliance-diag
- Pisowifi/openwrt/rootfs/usr/sbin/blazepwifi-core
- Pisowifi/openwrt/rootfs/usr/sbin/blazepwifi-remote-admin-run
- Pisowifi/openwrt/rootfs/usr/sbin/blazepwifi-remote-guard
- Pisowifi/openwrt/rootfs/usr/sbin/blazepwifi-update
- Pisowifi/openwrt/rootfs/usr/share/blazepwifi/VERSION
- Pisowifi/openwrt/rootfs/www/blazepwifi/admin.html
- Pisowifi/openwrt/rootfs/www/blazepwifi/admin/console-v05.js
- Pisowifi/openwrt/rootfs/www/blazepwifi/admin/controllers.js
- Pisowifi/openwrt/rootfs/www/blazepwifi/admin/core.js
- Pisowifi/openwrt/rootfs/www/blazepwifi/admin/members.js
- Pisowifi/openwrt/rootfs/www/blazepwifi/admin/rental.js
- Pisowifi/openwrt/rootfs/www/blazepwifi/cgi-bin/admin
- Pisowifi/openwrt/rootfs/www/blazepwifi/cgi-bin/admin-login
- Pisowifi/openwrt/rootfs/www/blazepwifi/cgi-bin/admin-logout
- Pisowifi/openwrt/rootfs/www/blazepwifi/cgi-bin/admin-session
- Pisowifi/openwrt/rootfs/www/blazepwifi/cgi-bin/api
- Pisowifi/openwrt/rootfs/www/blazepwifi/cgi-bin/rental
- Pisowifi/openwrt/rootfs/www/blazepwifi/connecttest.txt
- Pisowifi/openwrt/rootfs/www/blazepwifi/games.html
- Pisowifi/openwrt/rootfs/www/blazepwifi/generate_204
- Pisowifi/openwrt/rootfs/www/blazepwifi/hotspot-detect.html
- Pisowifi/openwrt/rootfs/www/blazepwifi/index.html
- Pisowifi/openwrt/rootfs/www/blazepwifi/media.html
- Pisowifi/openwrt/rootfs/www/blazepwifi/ncsi.txt
- Pisowifi/openwrt/rootfs/www/blazepwifi/portal-editor.html
- Pisowifi/openwrt/rootfs/www/blazepwifi/vendor/blazefusion/blaze-fusion.css
- Pisowifi/openwrt/rootfs/www/blazepwifi/vendor/blazefusion/blaze-fusion.js
- Pisowifi/openwrt/rootfs/www/blazepwifi/vendor/qrcode/LICENSE
- Pisowifi/openwrt/rootfs/www/blazepwifi/vendor/qrcode/qrcode.js
- Pisowifi/openwrt/rootfs/www/blazepwifi/vendor/tailadmin/LICENSE
- Pisowifi/openwrt/rootfs/www/blazepwifi/vendor/tailadmin/NOTICE.md
- Pisowifi/openwrt/rootfs/www/blazepwifi/vendor/tailadmin/blaze-tailadmin.css

### Rental (7)
- Rental/README.md
- Rental/docs/API_v1.md
- Rental/docs/DURABILITY_AND_RECOVERY.md
- Rental/docs/RECOVERY_AND_CLEANUP.md
- Rental/tests/ProtocolV1Harness.java
- Rental/tests/test_durability.py
- Rental/tests/test_openwrt.py

### Shared (19)
- Shared/README.md
- Shared/contracts/controller-signature/golden_vectors.json
- Shared/contracts/controller-signature/schema_v1.json
- Shared/contracts/member-bank-restore/golden_vectors.json
- Shared/contracts/member-bank-restore/schema_v1.json
- Shared/contracts/router-profile/profiles/archer-c6-v3.json
- Shared/contracts/router-profile/profiles/ew1200g-pro.json
- Shared/contracts/router-profile/profiles/gl-mt1300.json
- Shared/contracts/router-profile/profiles/nanopi-r2s.json
- Shared/contracts/router-profile/profiles/orangepi-r1-plus-lts.json
- Shared/contracts/router-profile/profiles/orangepi-zero3.json
- Shared/contracts/router-profile/profiles/r281.json
- Shared/contracts/router-profile/profiles/raspberrypi-4b.json
- Shared/contracts/router-profile/profiles/x86_64.json
- Shared/contracts/router-profile/profiles/xiaomi-4a-gigabit.json
- Shared/contracts/router-profile/schema_v1.json
- Shared/tests/test_router_profiles.py
- Shared/tests/test_shared_contracts.py
- Shared/tests/test_vlan_isolation.py

### docs (9)
- docs/architecture/CURRENT_STATE.md
- docs/architecture/DEPENDENCY_MAP.md
- docs/architecture/REPOSITORY_BOUNDARIES.md
- docs/architecture/TARGET_STATE.md
- docs/audits/CODEBASE_AUDIT.md
- docs/audits/HARDWARE_FIRMWARE_AUDIT.md
- docs/migration/MIGRATION_PLAN.md
- docs/migration/SOURCE_PROVENANCE.md
- docs/migration/STACK_1_16_DISPOSITION.md

### tools (6)
- tools/check_case_collisions.py
- tools/package_appliance_firmware.py
- tools/test_appliance_diag.py
- tools/test_check_case_collisions.py
- tools/test_package_appliance_firmware.py
- tools/validate_all_profiles.py

## Required disposition
Every path needs an explicit owner route or documented exclusion. Included files need exact source commit/blob/mode, destination path/blob/mode, licence/NOTICE, import/build references, test identity and exact-head CI. No recursive broad-prefix copy.
