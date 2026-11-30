# BlazeCoinPulseCapture

A small fixed-capacity, single-producer/single-consumer queue for GPIO pulse timestamps.

- The GPIO ISR is the only producer; the main loop is the only consumer.
- Storage is fixed at 32 slots (31 usable); no allocation or logging occurs in the ISR.
- Debounce uses unsigned timestamp subtraction so micros() wraparound is handled.
- Queue overflow is sticky. Callers must fail closed and must not silently drop or credit pulses.
- This library captures raw edges only. It does not authorize a coin window, create a financial receipt, commit accounting, or enable a relay.

The host lab simulates pulses arriving while a 3.5-second synchronous poll blocks the main loop. It is not physical hardware acceptance.
