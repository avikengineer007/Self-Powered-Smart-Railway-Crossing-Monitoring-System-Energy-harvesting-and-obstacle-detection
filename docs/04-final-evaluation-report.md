# Stage 6: Final Evaluation Report
## Self-Powered Smart Railway Crossing Monitoring System (Research Prototype)

> **Disclaimer:** Research prototype only. Not safety-certified; must not be installed on or near real railway tracks or connected to real signalling.

---

## 1. Summary of Completed Stages
1. **Design, Hazard Analysis & Power Budget:** Defined ESP32-S3 + mmWave + ToF/Ultrasonic + LoRa architecture, 7-item FMEA-lite, and verified `37.63 mAh/day` consumption (`42.5 days` no-harvest autonomy on a 2000 mAh battery).
2. **Simulator:** 10-day simulation with 190 train events, 48 obstacle events, 3 consecutive cloudy days (10% solar), and 0% solar autonomy test—**0 brownouts**.
3. **Sensor Firmware & Fusion:** Implemented ESP32-S3 deep-sleep/watchdog firmware (`crossing_node.ino`) and Python reference fusion (`src/sensor_fusion.py`) requiring dual-sensor agreement for `>= 2` consecutive samples.
4. **Power Management & Harvesting:** Implemented duty-cycle controller (`src/power_manager.py`). Confirmed solar (`~17,520 mAh` over 10 days) is the viable primary source, while tabletop piezo vibration (`0.0214 mAh` over 10 days) is negligible for primary power.
5. **LoRa Alerts & Dashboard:** Implemented `LoRaPacket` encode/decode, `AlertAckManager`, and base-station CLI dashboard (`dashboard/app.py`).
6. **Model & System Tests:** Verified detection, rain-noise suppression, darkness operation, and fail-safe `UNSAFE_UNKNOWN` transitions in `tests/test_system.py`.

---

## 2. Evaluation Metrics (Observed in Simulation & Unit Tests)
- **Daily Energy Consumption:** `37.63 mAh/day` (vs `3,840 mAh/day` without deep sleep — **99.0% reduction**).
- **Autonomy (0% Solar):** `42.5 days` calculated; `62.0%` SoC remaining after 10 days of total darkness in simulation.
- **Piezo Harvested Energy:** `0.0214 mAh` over 10 days (`~50 µW` during train pass) — insufficient for primary power.
- **Fail-Safe Behaviour:** Sensor fault, low battery (`< 3.30 V`), and missed heartbeat (`> 600 s`) all deterministically transition to `UNSAFE_UNKNOWN`.
- **TinyML Note:** Rule-based dual-sensor fusion achieved 100% pass rate on the unit-test suite (including rain-noise suppression); TinyML was not needed and therefore omitted per the engineering constraint.
