#pragma once

#include <stddef.h>
#include <stdint.h>
#include <mbedtls/version.h>

#if MBEDTLS_VERSION_MAJOR >= 4
#include <psa/crypto.h>
#else
#include <mbedtls/sha256.h>
#endif

// Small, fail-closed SHA-256 adapter for the ESP32 sketch.
// Mbed TLS 4 removed the legacy mbedtls_sha256_* API; use PSA there.
// This adapter computes only the existing SHA-256 digest bytes. It does
// not implement HMAC, authenticate a controller response, or grant authority.
namespace phx_sha256_compat {

inline bool digest(const uint8_t *input, size_t length, uint8_t output[32]) {
  if (!output || (!input && length != 0)) return false;

  static const uint8_t kEmptyInput = 0;
  const uint8_t *bytes = input ? input : &kEmptyInput;

#if MBEDTLS_VERSION_MAJOR >= 4
  if (psa_crypto_init() != PSA_SUCCESS) return false;

  size_t hash_length = 0;
  const psa_status_t status = psa_hash_compute(
      PSA_ALG_SHA_256, bytes, length, output, 32, &hash_length);
  return status == PSA_SUCCESS && hash_length == 32;
#else
  mbedtls_sha256_context context;
  mbedtls_sha256_init(&context);

  int status = mbedtls_sha256_starts_ret(&context, 0);
  if (status == 0) {
    status = mbedtls_sha256_update_ret(&context, bytes, length);
  }
  if (status == 0) {
    status = mbedtls_sha256_finish_ret(&context, output);
  }

  mbedtls_sha256_free(&context);
  return status == 0;
#endif
}

inline bool hex(const uint8_t *input, size_t length, char output[65]) {
  if (!output) return false;
  output[0] = '\0';

  uint8_t hash[32];
  if (!digest(input, length, hash)) return false;

  static const char kHex[] = "0123456789abcdef";
  for (size_t i = 0; i < sizeof(hash); ++i) {
    output[2 * i] = kHex[hash[i] >> 4];
    output[2 * i + 1] = kHex[hash[i] & 0x0f];
  }
  output[64] = '\0';
  return true;
}

}  // namespace phx_sha256_compat
