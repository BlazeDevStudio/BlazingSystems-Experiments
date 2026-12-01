# BlazePwifiVendo

Arduino/ESP8266 source for the BlazePwifi external vendo controller.

**Firmware:** [BlazePwifiVendo.ino](BlazePwifiVendo.ino)

Use the project protocol/security documentation before deployment. Real coin acceptor timing and board-specific GPIO behavior remain hardware-validation items.

[← ESP8266 component](../README.md)

## Host-lab execution platform

The shared firmware host-lab runner requires POSIX sessions and process groups to enforce process-tree timeouts and descendant cleanup. The Hardware Poll workflow runs on Ubuntu 24.04. Non-POSIX hosts (including Windows) are intentionally rejected before spawning a child until a reviewed Windows Job Object backend exists. Do not bypass this guard or fall back to direct-child termination: that cannot prove descendants have exited.
