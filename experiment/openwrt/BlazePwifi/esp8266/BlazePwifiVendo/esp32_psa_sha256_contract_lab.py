#!/usr/bin/env python3
"""Contract and failure-injection checks for ESP32 PSA SHA-256 request signing.

The C++ harness extracts the actual firmware hexDigest() body but supplies a
fixed-vector PSA provider. It checks output formatting and fail-closed control
flow; the real PSA implementation is compiled separately by the ESP32 core
compatibility matrix. This is not a hardware or cryptographic certification.
"""
from pathlib import Path
import hashlib
import subprocess
import tempfile

from firmware_source_extract import extract_function, mask_non_code

BLAZEPWIFI = Path(__file__).resolve().parents[2]
ESP32_SKETCH = BLAZEPWIFI / "esp32/BlazePwifiVendo32/BlazePwifiVendo32.ino"
ABC_HEX = hashlib.sha256(b"abc").hexdigest()
EMPTY_HEX = hashlib.sha256(b"").hexdigest()


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def assert_source_contract(source):
    require("#include <psa/crypto.h>" in source, "PSA Crypto public header missing")
    require("mbedtls/sha256.h" not in source, "legacy SHA header remains")
    require("mbedtls_sha256" not in source, "legacy Mbed TLS SHA calls remain")

    hex_fn = extract_function(source, "String hexDigest(")
    signed_fn = extract_function(source, "String signedBody(")
    post_fn = extract_function(source, "String post(")
    code = mask_non_code(hex_fn)

    for token in (
        "psa_crypto_init",
        "PSA_SUCCESS",
        "psa_hash_compute",
        "PSA_ALG_SHA_256",
        "!=PSA_SUCCESS ||",
        "digestLength",
        "sizeof(out)",
        "sprintf",
    ):
        require(token in code, f"hexDigest missing {token}")
    require('if(psa_crypto_init()!=PSA_SUCCESS) return "";' in hex_fn,
            "PSA initialization failure must return an empty digest")
    require("digestLength!=sizeof(out)) return \"\";" in hex_fn,
            "short/invalid digest output must fail closed")
    require('if(digest.isEmpty()) return "";' in signed_fn,
            "signedBody must not emit a request with an empty digest")
    require('if(body.isEmpty()) return "";' in post_fn,
            "post must not transmit a request with an empty signed body")
    require("h.POST(body)" in post_fn, "post must transmit the checked body")
    require(post_fn.index('if(body.isEmpty()) return "";') < post_fn.index("h.begin"),
            "digest failure guard must precede HTTP client setup")
    return hex_fn


def expect_rejected(source, label):
    try:
        assert_source_contract(source)
    except AssertionError:
        return
    raise AssertionError(f"failure injection was not rejected: {label}")


def build_and_run(hex_fn):
    abc_bytes = bytes.fromhex(ABC_HEX)
    empty_bytes = bytes.fromhex(EMPTY_HEX)
    abc_initializer = ", ".join(f"0x{value:02x}" for value in abc_bytes)
    empty_initializer = ", ".join(f"0x{value:02x}" for value in empty_bytes)
    harness = r'''
#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <iostream>
#include <string>

class String {
public:
    explicit String(const char *value) : value_(value ? value : "") {}
    const char *c_str() const { return value_.c_str(); }
    size_t length() const { return value_.size(); }
    bool isEmpty() const { return value_.empty(); }
    const std::string &value() const { return value_; }
private:
    std::string value_;
};

using psa_status_t = int;
using psa_algorithm_t = int;
static constexpr psa_status_t PSA_SUCCESS = 0;
static constexpr psa_algorithm_t PSA_ALG_SHA_256 = 1;
static int init_status = PSA_SUCCESS;
static int hash_status = PSA_SUCCESS;
static size_t reported_length = 32;
static int hash_calls = 0;
static const uint8_t kAbcDigest[32] = { __ABC_BYTES__ };
static const uint8_t kEmptyDigest[32] = { __EMPTY_BYTES__ };

psa_status_t psa_crypto_init() { return init_status; }

psa_status_t psa_hash_compute(psa_algorithm_t algorithm,
                              const uint8_t *input,
                              size_t input_length,
                              uint8_t *hash,
                              size_t hash_size,
                              size_t *hash_length) {
    ++hash_calls;
    if (hash_status != PSA_SUCCESS) return hash_status;
    if (algorithm != PSA_ALG_SHA_256 || hash_size < 32) return -2;
    if (input_length == 3 && std::memcmp(input, "abc", 3) == 0) {
        std::memcpy(hash, kAbcDigest, 32);
    } else if (input_length == 0) {
        std::memcpy(hash, kEmptyDigest, 32);
    } else {
        return -3;
    }
    *hash_length = reported_length;
    return PSA_SUCCESS;
}

__HEX_DIGEST__

int main() {
    if (hexDigest(String("abc")).value() != "__ABC_HEX__") return 10;
    if (hexDigest(String("")).value() != "__EMPTY_HEX__") return 11;

    init_status = 1;
    hash_calls = 0;
    if (!hexDigest(String("abc")).isEmpty() || hash_calls != 0) return 12;

    init_status = PSA_SUCCESS;
    hash_status = 1;
    if (!hexDigest(String("abc")).isEmpty()) return 13;

    hash_status = PSA_SUCCESS;
    reported_length = 31;
    if (!hexDigest(String("abc")).isEmpty()) return 14;

    std::cout << "PSA_SHA256_VECTOR_FORMAT_PASS abc+empty\n";
    std::cout << "PSA_SHA256_FAILURE_INJECTION_PASS init+hash+short-output\n";
    return 0;
}
'''
    harness = (harness
               .replace("__ABC_BYTES__", abc_initializer)
               .replace("__EMPTY_BYTES__", empty_initializer)
               .replace("__HEX_DIGEST__", hex_fn)
               .replace("__ABC_HEX__", ABC_HEX)
               .replace("__EMPTY_HEX__", EMPTY_HEX))
    with tempfile.TemporaryDirectory(prefix="phx-esp32-psa-sha256-") as temp:
        source_path = Path(temp) / "psa_sha256_contract.cpp"
        binary_path = Path(temp) / "psa_sha256_contract"
        source_path.write_text(harness, encoding="utf-8")
        compiled = subprocess.run(
            ["g++", "-std=c++17", "-Wall", "-Wextra", "-Werror",
             str(source_path), "-o", str(binary_path)],
            text=True, capture_output=True,
        )
        require(compiled.returncode == 0,
                f"PSA SHA-256 host harness compile failed:\n{compiled.stdout}\n{compiled.stderr}")
        executed = subprocess.run([str(binary_path)], text=True, capture_output=True)
        require(executed.returncode == 0,
                f"PSA SHA-256 host harness failed ({executed.returncode}):\n"
                f"{executed.stdout}{executed.stderr}")
        print(executed.stdout, end="")


def main():
    source = ESP32_SKETCH.read_text(encoding="utf-8")
    hex_fn = assert_source_contract(source)
    require(ABC_HEX == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
            "Python SHA-256 abc reference vector changed")
    require(EMPTY_HEX == "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
            "Python SHA-256 empty reference vector changed")

    mutations = (
        ("PSA initialization failure guard",
         'if(psa_crypto_init()!=PSA_SUCCESS) return "";', ""),
        ("PSA operation status guard",
         "!=PSA_SUCCESS ||", "==PSA_SUCCESS ||"),
        ("digest output-length guard",
         "digestLength!=sizeof(out)", "digestLength==sizeof(out)"),
        ("signed-body empty-digest guard",
         'if(digest.isEmpty()) return "";', ""),
        ("POST empty-body guard",
         'if(body.isEmpty()) return "";', ""),
    )
    for label, original, replacement in mutations:
        require(original in source, f"cannot create failure injection: {label}")
        expect_rejected(source.replace(original, replacement, 1), label)
        print(f"PSA_SHA256_MUTATION_REJECTED {label}")

    build_and_run(hex_fn)
    print("ESP32_PSA_SHA256_SOURCE_CONTRACT_PASS")


if __name__ == "__main__":
    main()
