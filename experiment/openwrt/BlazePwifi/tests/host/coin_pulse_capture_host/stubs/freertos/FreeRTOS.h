#pragma once
#include <stdint.h>

struct portMUX_TYPE { uint32_t depth; };
#define portMUX_INITIALIZER_UNLOCKED {0}

extern void (*blaze_test_handler)();
extern bool blaze_test_interrupt_pending;

inline void portENTER_CRITICAL(portMUX_TYPE *mux) { ++mux->depth; }
inline void portEXIT_CRITICAL(portMUX_TYPE *mux) {
  if (mux->depth > 0) --mux->depth;
  if (mux->depth == 0 && blaze_test_interrupt_pending && blaze_test_handler != nullptr) {
    blaze_test_interrupt_pending = false;
    blaze_test_handler();
  }
}
inline void portENTER_CRITICAL_ISR(portMUX_TYPE *mux) { ++mux->depth; }
inline void portEXIT_CRITICAL_ISR(portMUX_TYPE *mux) {
  if (mux->depth > 0) --mux->depth;
}
