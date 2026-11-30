#include "../esp32/BlazePwifiVendo32/Sha256Compat.h"

#include <cassert>
#include <cstdio>
#include <cstring>

static psa_status_t g_init_status = PSA_SUCCESS;
static psa_status_t g_hash_status = PSA_SUCCESS;
static size_t g_reported_length = 32;
static unsigned int g_hash_calls = 0;

extern "C" psa_status_t psa_crypto_init(void) {
  return g_init_status;
}

extern "C" psa_status_t psa_hash_compute(psa_algorithm_t algorithm,
                                         const uint8_t *input,
                                         size_t input_length,
                                         uint8_t *hash,
                                         size_t hash_size,
                                         size_t *hash_length) {
  ++g_hash_calls;
  if (algorithm != PSA_ALG_SHA_256 || !input || !hash ||
      hash_size < 32 || !hash_length) {
    return PSA_ERROR_INVALID_ARGUMENT;
  }
  if (g_hash_status != PSA_SUCCESS) return g_hash_status;
  if (input_length != 3 || std::memcmp(input, "abc", 3) != 0) {
    return PSA_ERROR_INVALID_ARGUMENT;
  }

  static const uint8_t kAbcSha256[32] = {
      0xba,0x78,0x16,0xbf,0x8f,0x01,0xcf,0xea,
      0x41,0x41,0x40,0xde,0x5d,0xae,0x22,0x23,
      0xb0,0x03,0x61,0xa3,0x96,0x17,0x7a,0x9c,
      0xb4,0x10,0xff,0x61,0xf2,0x00,0x15,0xad};
  std::memcpy(hash, kAbcSha256, sizeof(kAbcSha256));
  *hash_length = g_reported_length;
  return PSA_SUCCESS;
}

int main() {
  char output[65];
  const char abc[] = "abc";

  g_init_status = PSA_ERROR_GENERIC_ERROR;
  assert(!phx_sha256_compat::hex(
      reinterpret_cast<const uint8_t *>(abc), 3, output));
  assert(output[0] == '\0');
  assert(g_hash_calls == 0);

  g_init_status = PSA_SUCCESS;
  g_hash_status = PSA_ERROR_GENERIC_ERROR;
  assert(!phx_sha256_compat::hex(
      reinterpret_cast<const uint8_t *>(abc), 3, output));
  assert(output[0] == '\0');
  assert(g_hash_calls == 1);

  g_hash_status = PSA_SUCCESS;
  g_reported_length = 31;
  assert(!phx_sha256_compat::hex(
      reinterpret_cast<const uint8_t *>(abc), 3, output));
  assert(output[0] == '\0');

  g_reported_length = 32;
  assert(phx_sha256_compat::hex(
      reinterpret_cast<const uint8_t *>(abc), 3, output));
  assert(std::strcmp(
      output,
      "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad") == 0);

  assert(!phx_sha256_compat::hex(nullptr, 1, output));
  assert(output[0] == '\0');

  std::puts("PHX-HW PSA4 init/hash/length failure injections and SHA256 vector PASS");
  return 0;
}
