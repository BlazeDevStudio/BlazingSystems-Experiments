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

// Fixed-capacity ISR-to-loop handoff. The ISR never allocates, logs, persists,
// performs crypto, or performs network I/O. Overflow is surfaced to loop()
// and must disable this boot session rather than silently truncate pulses.
class CoinPulseCapture {
 public:
  enum { kMaxPulses = 20 };

  CoinPulseCapture()
      : _count(0),
        _overflow(false),
        _lastEdgeMs(0),
        _hasLastEdge(false),
        _pin(-1),
        _attached(false) {}

  void begin(int pin, int edgeMode, void (*handler)()) {
    if (_attached) detachInterrupt(digitalPinToInterrupt(_pin));
    _count = 0;
    _overflow = false;
    _lastEdgeMs = 0;
    _hasLastEdge = false;
    _pin = pin;
    attachInterrupt(digitalPinToInterrupt(pin), handler, edgeMode);
    _attached = true;
  }

  void BLAZE_COIN_CAPTURE_ISR_ATTR recordFromIsr(uint32_t nowMs, uint16_t debounceMs) {
#if defined(ESP32)
    portENTER_CRITICAL_ISR(&_mux);
#endif
    if (!_hasLastEdge || (uint32_t)(nowMs - _lastEdgeMs) > debounceMs) {
      _lastEdgeMs = nowMs;
      _hasLastEdge = true;
      if (_count >= kMaxPulses) {
        _overflow = true;
      } else {
        ++_count;
      }
    }
#if defined(ESP32)
    portEXIT_CRITICAL_ISR(&_mux);
#endif
  }

  void drain(uint8_t *count, bool *overflow) {
#if defined(ESP32)
    portENTER_CRITICAL(&_mux);
#else
    noInterrupts();
#endif
    *count = _count;
    *overflow = _overflow;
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
  volatile uint32_t _lastEdgeMs;
  volatile bool _hasLastEdge;
  int _pin;
  bool _attached;
#if defined(ESP32)
  portMUX_TYPE _mux = portMUX_INITIALIZER_UNLOCKED;
#endif
};
