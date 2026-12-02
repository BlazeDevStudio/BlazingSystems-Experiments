#!/usr/bin/env bash
set -euo pipefail

ROOT="experiment/openwrt/BlazePwifi"
HEADER_DIR="$ROOT/esp32/BlazePwifiVendo32"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

mkdir -p "$TMP/include/mbedtls"
: > "$TMP/include/mbedtls/md.h"
: > "$TMP/include/mbedtls/sha256.h"
cat > "$TMP/probe.cpp" <<'CPP'
#include "ControllerAuthV1Lab.h"
CPP

write_version() {
  local major_value="$1"
  if [[ "$major_value" == "unset" ]]; then
    printf '#pragma once\n' > "$TMP/include/mbedtls/version.h"
  else
    printf '#pragma once\n#define MBEDTLS_VERSION_MAJOR %s\n' "$major_value" \
      > "$TMP/include/mbedtls/version.h"
  fi
}

expect_rejected() {
  local case_name="$1"
  local major_value="$2"
  local expected_message="$3"
  write_version "$major_value"

  if g++ -std=c++17 -E -I "$TMP/include" -I "$HEADER_DIR" \
      "$TMP/probe.cpp" -o "$TMP/probe.i" 2> "$TMP/errors"; then
    echo "FAIL: $case_name unexpectedly passed the ControllerAuthV1Lab version guard"
    exit 1
  fi

  if ! grep -Fq "$expected_message" "$TMP/errors"; then
    cat "$TMP/errors"
    echo "FAIL: $case_name was rejected for a reason other than the explicit version guard"
    exit 1
  fi

  echo "PASS: $case_name rejected by the explicit ControllerAuthV1Lab compatibility guard"
}

expect_accepted() {
  local case_name="$1"
  local major_value="$2"
  write_version "$major_value"

  if ! g++ -std=c++17 -E -I "$TMP/include" -I "$HEADER_DIR" \
      "$TMP/probe.cpp" -o "$TMP/probe.i" 2> "$TMP/errors"; then
    cat "$TMP/errors"
    echo "FAIL: $case_name was unexpectedly rejected"
    exit 1
  fi

  if ! grep -Fq 'namespace phx_controller_auth_v1' "$TMP/probe.i"; then
    echo "FAIL: $case_name did not preprocess the ControllerAuthV1Lab namespace"
    exit 1
  fi

  echo "PASS: $case_name remains allowed by the explicit compatibility guard"
}

expect_accepted "Mbed TLS 2.x" 2
expect_accepted "Mbed TLS 3.x" 3
expect_rejected "unversioned Mbed TLS" unset "requires an explicit Mbed TLS major version"
expect_rejected "Mbed TLS 1.x" 1 "supports Mbed TLS 2.x/3.x only"
expect_rejected "Mbed TLS 4.x" 4 "supports Mbed TLS 2.x/3.x only"

echo "CONTROLLER_AUTH_VERSION_GUARD_PASS cases=5"
