#pragma once

#include <Arduino.h>
#include <stdint.h>

#if defined(ESP32)
#include "esp_attr.h"
#include "freertos/FreeRTOS.h"
#define BLAZE_COIN_CAPTURE_ISR_ATTR IRAM_ATTR
#elif defined(ESP8266)
#define BLAZE_COIN_CAPTURE_ISR_ATTR ICACHE_RAM_ATTR
#else
#error "CoinPulseCapture supports only ESP8266 and ESP32 targets"
#endif

struct CoinPulseEvent {
  uint32_t atMs;
};

// Fixed-capacity ISR-to-loop handoff. Each accepted edge keeps its own
// wrap-safe millisecond timestamp so loop-side grouping cannot collapse bursts.
// ISR work is limited to debounce and bounded memory publication.
class CoinPulseCapture {
 public:
  enum { kMaxPulses = 20 };

  CoinPulseCapture()
      : _count(0),
        _overflow(false),
        _lastAcceptedMs(0),
        _hasLastAccepted(false),
        _pin(-1),
        _attached(false) {}

  void begin(int pin, int edgeMode, void (*handler)()) {
    if (_attached) detachInterrupt(digitalPinToInterrupt(_pin));
    _count = 0;
    _overflow = false;
    _lastAcceptedMs = 0;
    _hasLastAccepted = false;
    _pin = pin;
    attachInterrupt(digitalPinToInterrupt(pin), handler, edgeMode);
    _attached = true;
  }

  void BLAZE_COIN_CAPTURE_ISR_ATTR recordFromIsr(uint32_t nowMs, uint16_t debounceMs) {
#if defined(ESP32)
    portENTER_CRITICAL_ISR(&_mux);
#endif
    if (!_hasLastAccepted || (uint32_t)(nowMs - _lastAcceptedMs) > debounceMs) {
      _lastAcceptedMs = nowMs;
      _hasLastAccepted = true;
      if (_count >= kMaxPulses) {
        _overflow = true;
      } else {
        _edgeTimes[_count++] = nowMs;
      }
    }
#if defined(ESP32)
    portEXIT_CRITICAL_ISR(&_mux);
#endif
  }

  void drain(CoinPulseEvent *events, uint8_t capacity, uint8_t *count, bool *overflow) {
    if (count == nullptr || overflow == nullptr) return;
#if defined(ESP32)
    portENTER_CRITICAL(&_mux);
#else
    noInterrupts();
#endif
    const uint8_t available = _count;
    bool failed = _overflow || available > capacity || (available > 0 && events == nullptr);
    uint8_t copyCount = available > capacity ? capacity : available;
    if (events == nullptr) copyCount = 0;
    for (uint8_t i = 0; i < copyCount; ++i) {
      events[i].atMs = _edgeTimes[i];
    }
    *count = copyCount;
    *overflow = failed;
    _count = 0;
    _overflow = false;
#if defined(ESP32)
    portEXIT_CRITICAL(&_mux);
#else
    interrupts();
#endif
  }

 private:
  volatile uint8_t _count;
  volatile bool _overflow;
  volatile uint32_t _lastAcceptedMs;
  volatile bool _hasLastAccepted;
  uint32_t _edgeTimes[kMaxPulses];
  int _pin;
  bool _attached;
#if defined(ESP32)
  portMUX_TYPE _mux = portMUX_INITIALIZER_UNLOCKED;
#endif
};
