#ifndef BLAZE_COIN_PULSE_CAPTURE_H
#define BLAZE_COIN_PULSE_CAPTURE_H

#include <stdint.h>

/*
 * Single-producer/single-consumer pulse queue:
 * - GPIO ISR is the only producer.
 * - The main loop is the only consumer.
 * - Fixed storage; no allocation, logging, filesystem or network calls.
 * - Overflow is sticky and must keep the caller in its deny state.
 */
class BlazeCoinPulseCapture {
 public:
  enum : uint8_t { kQueueSize = 32, kQueueMask = kQueueSize - 1 };

  BlazeCoinPulseCapture()
      : head_(0), tail_(0), overflow_(false), hasLastPulse_(false),
        lastPulseUs_(0) {}

  bool pushFromISR(uint32_t timestampUs, uint32_t debounceUs) {
    if (hasLastPulse_ &&
        (uint32_t)(timestampUs - lastPulseUs_) < debounceUs) {
      return false;
    }

    const uint8_t head = head_;
    const uint8_t next = (uint8_t)((head + 1U) & kQueueMask);
    if (next == tail_) {
      overflow_ = true;
      return false;
    }

    timestamps_[head] = timestampUs;
    __sync_synchronize();
    head_ = next;
    lastPulseUs_ = timestampUs;
    hasLastPulse_ = true;
    return true;
  }

  bool pop(uint32_t *timestampUs) {
    if (timestampUs == 0) return false;

    const uint8_t tail = tail_;
    if (tail == head_) return false;

    *timestampUs = timestamps_[tail];
    __sync_synchronize();
    tail_ = (uint8_t)((tail + 1U) & kQueueMask);
    return true;
  }

  bool overflowed() const { return overflow_; }

 private:
  volatile uint32_t timestamps_[kQueueSize];
  volatile uint8_t head_;
  volatile uint8_t tail_;
  volatile bool overflow_;
  volatile bool hasLastPulse_;
  volatile uint32_t lastPulseUs_;
};

#endif
