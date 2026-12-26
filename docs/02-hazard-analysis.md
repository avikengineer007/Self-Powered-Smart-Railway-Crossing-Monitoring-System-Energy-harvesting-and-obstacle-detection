# Stage 1: Hazard Analysis (FMEA-Lite)
## Self-Powered Smart Railway Crossing Monitoring System

| ID | Hazard / Failure Mode | Cause | Effect on System | Severity | Mitigation / Fail-Safe Behaviour |
|---|---|---|---|---|---|
| **H1** | **Missed obstacle detection** | Sensor blocked, dirty lens, or single-sensor blind spot | Train approaches occupied crossing without alert | **Critical** | Dual-sensor fusion (mmWave + ToF/Ultrasonic); periodic self-test; if either sensor fails self-test, report `UNSAFE/UNKNOWN`. |
| **H2** | **False "CLEAR" on sensor fault** | I2C/UART bus hang, disconnected wire, or NaN reading | Dashboard shows `CLEAR` when crossing is unmonitored | **Critical** | Explicit fail-safe state machine: any sensor fault, timeout, or invalid reading transitions immediately to `UNSAFE/UNKNOWN`. |
| **H3** | **Battery depletion / brownout** | Prolonged cloudy days, solar panel shaded | Node dies silently; dashboard shows stale `CLEAR` | **Critical** | Low-battery threshold (`< 3.3 V`) triggers `LOW_BATT` alert + `UNSAFE/UNKNOWN`; base station flags `UNSAFE/UNKNOWN` if heartbeat is missed (`> 2 × interval`). |
| **H4** | **Lost LoRa alert packet** | RF interference, collision, or obstacle attenuation | Base station misses `TRAIN_APPROACHING_ALERT` | **High** | Alert retransmission with LoRa `ACK` handshake; unacknowledged alerts trigger local buzzer/LED and retry. |
| **H5** | **MCU firmware hang** | Infinite loop, memory leak, or brownout glitch | System stops sampling and transmitting | **High** | Hardware Task Watchdog Timer (TWDT, 8 s) forces reset; reset reason sent in next packet; base station marks `UNSAFE/UNKNOWN` on missed heartbeat. |
| **H6** | **False alarm from rain / darkness** | Raindrops triggering ultrasonic or low light affecting IR | Operator alert fatigue; unnecessary stops | **Medium** | mmWave radar is unaffected by darkness/light rain; require multi-sensor agreement + temporal persistence (`>= 2` samples) before raising obstacle alert. |
| **H7** | **Piezo over-voltage spike** | Mechanical shock on piezo element | Damages ESP32 ADC pin | **Medium** | Clamp piezo output with Schottky bridge + 3.3 V Zener diode before ADC/storage capacitor. |
