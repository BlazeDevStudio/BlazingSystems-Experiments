#include "../esp32/BlazePwifiVendo32/Sha256Compat.h"

#include <cassert>
#include <cstdio>
#include <cstring>

using phx_sha256_compat::hex;

int main() {
  char output[65];

  const char abc[] = "abc";
  assert(hex(reinterpret_cast<const uint8_t *>(abc), 3, output));
  assert(std::strcmp(
      output,
      "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad") == 0);

  assert(hex(nullptr, 0, output));
  assert(std::strcmp(
      output,
      "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855") == 0);

  assert(!hex(nullptr, 1, output));
  assert(output[0] == '\0');

  std::puts("PHX-HW SHA256 Mbed TLS 2/3 vectors and invalid-span denial PASS");
  return 0;
}
