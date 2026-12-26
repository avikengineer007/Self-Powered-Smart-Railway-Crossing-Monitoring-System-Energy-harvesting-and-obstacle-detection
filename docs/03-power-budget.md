# Stage 1: Power Budget & Autonomy Analysis

## 1. Component Current & Power Assumptions
Operating voltage: `3.3 V` regulated (from `3.7 V` nominal Li-Ion / LiFePO4 battery).

| State | Active Components | Typical Current (mA) | Power @ 3.3 V (mW) | Duration / Duty Cycle |
|---|---|---|---|---|
| **Deep Sleep** | ESP32-S3 ULP + RTC + Wake GPIO + LoRa Sleep | `0.025 mA` (25 µA) | `0.0825 mW` | ~98.5% of day (when no train) |
| **Heartbeat / Self-Test** | ESP32 active + Sensors brief check + LoRa TX | `85 mA` | `280.5 mW` | `1.5 s` every `300 s` (5 min) |
| **Active Monitoring (Train)** | ESP32 + mmWave + ToF/Ultrasonic | `160 mA` | `528.0 mW` | `30 s` per train event (e.g., 20 trains/day = 600 s/day) |
| **LoRa Alert TX** | ESP32 + LoRa @ +14 dBm TX | `120 mA` | `396.0 mW` | `0.5 s` per alert (e.g., 10 alerts/day = 5 s/day) |

---

## 2. Daily Energy Consumption (24 Hours)
- **Deep Sleep:** `0.025 mA × 23.83 h = 0.596 mAh/day`
- **Heartbeat (288/day × 1.5 s = 432 s = 0.12 h):** `85 mA × 0.12 h = 10.20 mAh/day`
- **Active Monitoring (20 trains × 30 s = 600 s = 0.167 h):** `160 mA × 0.167 h = 26.67 mAh/day`
- **LoRa Alerts (10 alerts × 0.5 s = 5 s = 0.0014 h):** `120 mA × 0.0014 h = 0.17 mAh/day`

**Total Daily Consumption:**
$$\text{Total} \approx 37.64 \text{ mAh/day} \quad (\approx 0.139 \text{ Wh/day @ 3.7 V})$$

*(Note: Without deep sleep, continuous active monitoring at 160 mA would consume `3,840 mAh/day`, draining a 2000 mAh battery in ~12.5 hours.)*

---

## 3. Energy Harvesting & Autonomy
- **Battery:** `3.7 V, 2000 mAh` Li-Ion (usable 80% = `1600 mAh` / `5.92 Wh`).
- **Autonomy without harvesting (0% sun / total darkness):**
  $$\text{Autonomy} = \frac{1600 \text{ mAh}}{37.64 \text{ mAh/day}} \approx \mathbf{42.5 \text{ days}}$$
- **Solar Harvesting (5 V, 2 W panel):**
  - Clear day (4 peak sun hours, 50% system efficiency): `2 W × 4 h × 0.50 = 4.0 Wh/day` (`~1081 mAh/day` @ 3.7 V) -> **28× surplus**.
  - Cloudy day (10% of clear day): `0.40 Wh/day` (`~108 mAh/day`) -> still **2.8× daily consumption**.
- **Piezoelectric Harvesting (Secondary / Experimental):**
  - Typical tabletop piezo disc/cantilever yields `~10–100 µW` during train vibration (`< 0.01 mAh/day`).
  - **Conclusion:** Piezo is **insufficient** as a primary power source; it is used only for experimental characterisation and optional vibration wake-up.
