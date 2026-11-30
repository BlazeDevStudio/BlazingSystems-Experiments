"""C++ fixture for the fixed-capacity ISR pulse-capture queue."""

CPP = r'''
#include <stdint.h>
#include <iostream>
#include "BlazeCoinPulseCapture.h"

static int fail(const char *message) {
  std::cerr << "COIN_PULSE_CAPTURE_FAIL " << message << "\n";
  return 1;
}

int main() {
  // Model a 3.5-second synchronous HTTP poll: ISR writes while the main
  // loop is blocked, then the consumer drains after the request returns.
  BlazeCoinPulseCapture duringPoll;
  const uint32_t pollStartUs = 1000000UL;
  for (uint32_t i = 0; i < 20; ++i) {
    if (!duringPoll.pushFromISR(pollStartUs + i * 50000UL, 40000UL))
      return fail("valid pulse rejected during blocked poll");
  }
  uint32_t timestampUs = 0;
  uint32_t drained = 0;
  while (duringPoll.pop(&timestampUs)) {
    if (timestampUs != pollStartUs + drained * 50000UL)
      return fail("pulse timestamp order changed");
    ++drained;
  }
  if (drained != 20 || duringPoll.overflowed())
    return fail("blocked-poll pulses were lost or overflowed");
  std::cout << "COIN_PULSE_CAPTURE_BLOCKED_POLL_20_OF_20_PRESERVED\n";

  BlazeCoinPulseCapture debounce;
  if (!debounce.pushFromISR(1000000UL, 40000UL))
    return fail("first debounce pulse rejected");
  if (debounce.pushFromISR(1039999UL, 40000UL))
    return fail("sub-threshold bounce accepted");
  if (!debounce.pushFromISR(1040000UL, 40000UL))
    return fail("exact debounce boundary rejected");
  if (!debounce.pop(&timestampUs) || timestampUs != 1000000UL)
    return fail("first debounce timestamp missing");
  if (!debounce.pop(&timestampUs) || timestampUs != 1040000UL)
    return fail("boundary timestamp missing");
  if (debounce.pop(&timestampUs))
    return fail("unexpected debounce queue item");
  std::cout << "COIN_PULSE_CAPTURE_DEBOUNCE_BOUNDARY_PASS\n";

  BlazeCoinPulseCapture wrap;
  const uint32_t beforeWrap = 0xFFFFFF00UL;
  const uint32_t afterWrap = beforeWrap + 40000UL;
  if (!wrap.pushFromISR(beforeWrap, 40000UL) ||
      !wrap.pushFromISR(afterWrap, 40000UL))
    return fail("micros wraparound rejected valid pulse");
  if (!wrap.pop(&timestampUs) || timestampUs != beforeWrap ||
      !wrap.pop(&timestampUs) || timestampUs != afterWrap)
    return fail("micros wraparound ordering failed");
  std::cout << "COIN_PULSE_CAPTURE_MICROS_WRAP_PASS\n";

  BlazeCoinPulseCapture overflow;
  uint32_t accepted = 0;
  for (uint32_t i = 0; i < 40; ++i) {
    if (overflow.pushFromISR(2000000UL + i * 50000UL, 40000UL))
      ++accepted;
  }
  if (accepted != 31 || !overflow.overflowed())
    return fail("queue saturation did not latch fail-closed overflow");
  drained = 0;
  while (overflow.pop(&timestampUs)) ++drained;
  if (drained != 31 || !overflow.overflowed())
    return fail("overflow latch cleared or queued evidence changed");
  std::cout << "COIN_PULSE_CAPTURE_OVERFLOW_FAIL_CLOSED\n";
  return 0;
}
'''
