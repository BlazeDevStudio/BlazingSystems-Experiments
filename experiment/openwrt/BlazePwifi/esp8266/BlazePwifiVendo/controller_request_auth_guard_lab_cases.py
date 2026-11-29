#!/usr/bin/env python3
"""Board-specific controller request-auth scenarios and suite orchestration."""
from pathlib import Path

from controller_request_auth_guard_lab_contract import (
    CREDENTIAL_GUARD,
    POST_CREDENTIAL_GUARD,
    assert_contract,
    edit_function,
)

ROOT = Path(__file__).resolve().parents[5]
SKETCHES = {
    "ESP8266": ROOT / "experiment/openwrt/BlazePwifi/esp8266/BlazePwifiVendo/BlazePwifiVendo.ino",
    "ESP32": ROOT / "experiment/openwrt/BlazePwifi/esp32/BlazePwifiVendo32/BlazePwifiVendo32.ino",
}


def expect_rejected(board: str, label: str, source: str) -> None:
    try:
        assert_contract(board, source)
    except AssertionError:
        print(f"REQUEST_AUTH_MUTATION_REJECTED {board} {label}")
        return
    raise AssertionError(f"{board}: unsafe request mutation survived: {label}")


def verify_board(board: str, path: Path) -> None:
    source = path.read_text(encoding="utf-8")
    assert_contract(board, source)
    print(f"REQUEST_AUTH_CONTRACT_PASS {board}")

    key_guard = CREDENTIAL_GUARD[board]
    expect_rejected(
        board, "missing-signedBody-credential-guard",
        edit_function(source, "String signedBody(", key_guard, ""),
    )
    expect_rejected(
        board, "missing-post-action-allowlist",
        edit_function(source, "String post(", 'if(action!="register" && action!="poll") return "";', ""),
    )
    expect_rejected(
        board, "missing-post-credential-guard",
        edit_function(source, "String post(", POST_CREDENTIAL_GUARD[board], ""),
    )
    expect_rejected(
        board, "key-only-guard-does-not-reject-empty-ID",
        edit_function(source, "String signedBody(", key_guard,
                      "if(!strlen(cfg.key)) return String();" if board == "ESP8266"
                      else "if(cfg.key.isEmpty()) return String();"),
    )
    expect_rejected(
        board, "ID-only-guard-does-not-reject-empty-key",
        edit_function(source, "String signedBody(", key_guard,
                      "if(!strlen(cfg.id)) return String();" if board == "ESP8266"
                      else "if(cfg.id.isEmpty()) return String();"),
    )
    expect_rejected(
        board, "missing-digest-validation",
        edit_function(source, "String signedBody(",
                      "if(!validSha256Hex(digest)) return String();", ""),
    )
    expect_rejected(
        board, "missing-empty-body-guard",
        edit_function(source, "String post(", 'if(!body.length()) return "";', ""),
    )
    expect_rejected(
        board, "unvalidated-http-payload",
        edit_function(source, "String post(", "h.POST(body)",
                      "h.POST(signedBody(action,pulses,target,forcedNonce))"),
    )
    expect_rejected(
        board, "digest-validator-length-bypass",
        edit_function(source, "bool validSha256Hex(",
                      "if(digest.length()!=64) return false;",
                      "if(digest.length()!=0) return false;"),
    )


def main() -> int:
    failures = []
    for board, path in SKETCHES.items():
        try:
            verify_board(board, path)
        except Exception as exc:
            failures.append(f"{board}: {exc}")
            print(f"REQUEST_AUTH_CONTRACT_FAIL {board}: {exc}")
    if failures:
        raise SystemExit(1)
    print("REQUEST_AUTH_CONTRACT_ALL_BOARDS_PASS")
    return 0
