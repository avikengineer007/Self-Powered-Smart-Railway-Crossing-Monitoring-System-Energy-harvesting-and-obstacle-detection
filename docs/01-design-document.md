# Stage 1: System Design Document
## Self-Powered Smart Railway Crossing Monitoring System (Research Prototype)

> **Scope & Safety Disclaimer:** This is a **tabletop research prototype** only. It is **not** safety-certified (e.g., EN 50126/50128/50129, SIL-4) and **must not** be installed on or near real railway tracks or connected to real signalling equipment.

---

## 1. System Architecture

The system consists of two main nodes:
1. **Trackside Crossing Node (Self-Powered):**
   - **MCU:** ESP32-S3 (dual-core, ULP coprocessor, deep sleep ~10–15 µA, hardware watchdog).
   - **Obstacle Sensors (Fused):**
     - **24 GHz mmWave Radar** (e.g., HLK-LD2410B / DFRobot SEN0395): detects presence, micro-motion (breathing/stationary human), and range; immune to darkness and light rain.
     - **Time-of-Flight (ToF) / Ultrasonic** (e.g., VL53L1X ToF or JSN-SR04T waterproof ultrasonic): provides precise distance/zone confirmation inside the tabletop crossing box.
   - **Train Approach Trigger:**
     - **External Wake-up Sensor:** Hall-effect / IR break-beam or piezo vibration wake-up placed upstream on the tabletop track to wake the ESP32 from deep sleep via `EXT0`/`EXT1` GPIO interrupt.
   - **Telemetry & Alert Radio:** SX1278 / SX1262 LoRa transceiver (433/868/915 MHz) for long-range, low-power alert & heartbeat transmission.
   - **Power & Energy Harvesting:**
     - **Primary:** 5 V / 2 W monocrystalline solar panel + MPPT/charger (CN3791 or BQ25570) -> 3.7 V 2000 mAh LiFePO4 / Li-Ion battery (or supercapacitor bank for fast-cycle testing).
     - **Secondary (Experimental):** Piezoelectric cantilever/disc harvester (e.g., PZT-5H) + full-wave Schottky bridge rectifier + storage capacitor, measured via INA219/ADC to report actual harvested energy.
     - **Monitoring:** INA219 (or voltage divider + ADC) for battery voltage, solar current, and piezo test characterisation.

2. **Base Station / Dashboard Node:**
   - **Receiver:** LoRa-to-USB gateway (or second ESP32 + LoRa) connected to a PC.
   - **Dashboard:** Python (Streamlit / FastAPI + WebSocket) displaying:
     - Crossing state: `CLEAR`, `OCCUPIED_WARNING`, `TRAIN_APPROACHING_ALERT`, or `UNSAFE_UNKNOWN` (fail-safe default).
     - Sensor health, battery SoC, harvested power, and heartbeat age.
     - Operator **Acknowledge Alert** button (sends LoRa ACK back to trackside node).

---

## 2. Operating States & State Machine

```
[DEEP_SLEEP] --(Train Trigger / Heartbeat Timer)--> [SELF_TEST]
     ^                                                   |
     | (No train, battery OK,                            | (Sensor/Battery Fault)
     |  heartbeat sent)                                  v
     +--- [IDLE_CLEAR] <---(Zone clear)--- [ACTIVE_MONITORING] ---> [FAIL_SAFE: UNSAFE/UNKNOWN]
                                                 |
                                    (Obstacle + Train Approaching)
                                                 v
                                        [ALERT_TRANSMITTING] <---(Retry until LoRa ACK)
```

### Fail-Safe Rules
- **Default / Unknown State:** Any boot failure, sensor timeout, I2C/UART NACK, out-of-range reading, low battery (`< 3.3 V`), or missed heartbeat (`> 2 × heartbeat_interval`) forces the dashboard and local indicator to **`UNSAFE/UNKNOWN`**, never `CLEAR`.
- **Watchdog:** ESP32 hardware Task Watchdog Timer (TWDT, e.g., 8 s) resets the MCU if firmware hangs; boot reason is logged and reported.
- **Acknowledged Alerts:** Critical obstacle alerts are retransmitted with exponential backoff until an explicit LoRa `ACK` is received from the base station.

---

## 3. Sensor Fusion Strategy (Stage 3 Preview)
- **Rule-Based Baseline (First):**
  - Crossing zone defined as `0.10 m <= distance <= 0.80 m` (tabletop scale).
  - `OCCUPIED` if **both** mmWave radar detects target in zone **AND** ToF/Ultrasonic confirms distance in zone for `>= 2` consecutive samples (reduces single-sensor false alarms from rain/noise).
  - If one sensor reports a fault/timeout, fall back to **`UNSAFE/UNKNOWN`** (fail-safe), not single-sensor `CLEAR`.
- **TinyML (Optional, Only if Measurably Helpful):**
  - Lightweight decision tree / 1D-CNN on mmWave Doppler + ToF time-series to distinguish static clutter (e.g., rain drops, leaves) from a person/vehicle, evaluated strictly against the rule-based baseline.
