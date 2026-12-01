#pragma once
#include <stdint.h>

extern uint32_t blaze_test_now_ms;
extern void (*blaze_test_handler)();
extern bool blaze_test_interrupts_enabled;
extern bool blaze_test_interrupt_pending;
extern int blaze_test_interrupt_override;
extern int blaze_test_last_detached_interrupt;
extern int blaze_test_mapping_calls;
extern int blaze_test_attach_calls;

#ifndef ICACHE_RAM_ATTR
#define ICACHE_RAM_ATTR
#endif
#ifndef IRAM_ATTR
#define IRAM_ATTR
#endif

inline uint32_t millis() { return blaze_test_now_ms; }
inline int digitalPinToInterrupt(int pin) { ++blaze_test_mapping_calls; return blaze_test_interrupt_override == -2 ? pin : blaze_test_interrupt_override; }
inline void attachInterrupt(int, void (*handler)(), int) { ++blaze_test_attach_calls; blaze_test_handler = handler; }
inline void detachInterrupt(int interrupt) { blaze_test_last_detached_interrupt = interrupt; blaze_test_handler = nullptr; }
inline void noInterrupts() { blaze_test_interrupts_enabled = false; }
inline void interrupts() {
  blaze_test_interrupts_enabled = true;
  if (blaze_test_interrupt_pending && blaze_test_handler != nullptr) {
    blaze_test_interrupt_pending = false;
    blaze_test_handler();
  }
}
