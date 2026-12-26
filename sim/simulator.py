"""
Stage 2: Simulator for Trains, Obstacles, Weather, and Energy Harvesting
Models:
- Train arrivals (Poisson/scheduled) and crossing duration
- Obstacles (person, vehicle, small object) + rain/darkness noise
- Solar harvesting (clear, partly cloudy, overcast/cloudy days) + Piezo vibration pulses
- Battery State-of-Charge (SoC) & autonomy without harvesting
"""

from dataclasses import dataclass
import random
from typing import List, Dict


@dataclass
class SimConfig:
    days: int = 10
    dt_seconds: int = 60  # 1-minute resolution
    battery_capacity_mah: float = 2000.0
    initial_soc: float = 0.80
    solar_peak_ma: float = 400.0  # ~2W panel @ 5V->3.7V
    piezo_pulse_mw: float = 0.05  # 50 uW during train pass (realistic tabletop)
    trains_per_day: float = 20.0
    obstacle_prob_per_train: float = 0.25
    rain_prob: float = 0.15
    cloudy_days: tuple = (3, 4, 5)  # 0-indexed days with heavy cloud (10% solar)


def simulate_system(cfg: SimConfig, seed: int = 42) -> Dict:
    rng = random.Random(seed)
    steps_per_day = int(86400 / cfg.dt_seconds)
    total_steps = cfg.days * steps_per_day

    soc_mah = cfg.battery_capacity_mah * cfg.initial_soc
    min_soc_mah = soc_mah
    total_solar_mah = 0.0
    total_piezo_mah = 0.0
    total_consumed_mah = 0.0

    train_events = 0
    obstacle_events = 0
    rain_steps = 0
    brownout_steps = 0

    history: List[Dict] = []

    for step in range(total_steps):
        day = step // steps_per_day
        sec_of_day = (step % steps_per_day) * cfg.dt_seconds
        hour = sec_of_day / 3600.0

        # Solar irradiance curve (6am to 6pm)
        if 6.0 <= hour <= 18.0:
            sun_factor = max(0.0, 1.0 - abs(hour - 12.0) / 6.0)
            weather_factor = 0.10 if day in cfg.cloudy_days else 1.0
            solar_ma = cfg.solar_peak_ma * sun_factor * weather_factor
        else:
            solar_ma = 0.0

        # Train arrival probability
        train_present = rng.random() < (cfg.trains_per_day / steps_per_day)
        piezo_ma = 0.0
        if train_present:
            train_events += 1
            # Piezo delivers ~50 uW @ 3.7V -> ~0.0135 mA for 30s
            piezo_ma = (cfg.piezo_pulse_mw / 3.7) * (30.0 / cfg.dt_seconds)
            if rng.random() < cfg.obstacle_prob_per_train:
                obstacle_events += 1

        is_raining = rng.random() < cfg.rain_prob
        if is_raining:
            rain_steps += 1

        # Consumption in this step (mA average)
        if train_present:
            # 30s active @ 160mA + 30s sleep @ 0.025mA
            load_ma = 160.0 * (30.0 / cfg.dt_seconds) + 0.025 * (1.0 - 30.0 / cfg.dt_seconds)
        else:
            # Deep sleep + periodic heartbeat (1.5s every 300s @ 85mA)
            load_ma = 0.025 + (85.0 * 1.5 / 300.0)

        dt_h = cfg.dt_seconds / 3600.0
        harvested_mah = (solar_ma + piezo_ma) * dt_h
        consumed_mah = load_ma * dt_h

        total_solar_mah += solar_ma * dt_h
        total_piezo_mah += piezo_ma * dt_h
        total_consumed_mah += consumed_mah

        soc_mah = min(cfg.battery_capacity_mah, max(0.0, soc_mah + harvested_mah - consumed_mah))
        if soc_mah < min_soc_mah:
            min_soc_mah = soc_mah
        if soc_mah <= 0.0:
            brownout_steps += 1

        if step % steps_per_day == 0:
            history.append({
                "day": day + 1,
                "soc_pct": round(100.0 * soc_mah / cfg.battery_capacity_mah, 2),
                "cloudy": day in cfg.cloudy_days,
            })

    return {
        "days": cfg.days,
        "train_events": train_events,
        "obstacle_events": obstacle_events,
        "rain_steps": rain_steps,
        "total_solar_mah": round(total_solar_mah, 2),
        "total_piezo_mah": round(total_piezo_mah, 5),
        "total_consumed_mah": round(total_consumed_mah, 2),
        "final_soc_pct": round(100.0 * soc_mah / cfg.battery_capacity_mah, 2),
        "min_soc_pct": round(100.0 * min_soc_mah / cfg.battery_capacity_mah, 2),
        "brownout_steps": brownout_steps,
        "daily_history": history,
    }


if __name__ == "__main__":
    print("=== Stage 2 Simulator Demo (10 Days, Days 4-6 Cloudy) ===")
    res_solar = simulate_system(SimConfig(days=10, cloudy_days=(3, 4, 5)))
    for k, v in res_solar.items():
        if k != "daily_history":
            print(f"  {k}: {v}")

    print("\n=== Stage 2 No-Harvest Autonomy Test (0% Solar, 10 Days) ===")
    res_dark = simulate_system(SimConfig(days=10, solar_peak_ma=0.0))
    print(f"  final_soc_pct: {res_dark['final_soc_pct']}%")
    print(f"  brownout_steps: {res_dark['brownout_steps']}")
    assert res_solar["brownout_steps"] == 0
    assert res_dark["brownout_steps"] == 0
    print("PASS: Simulator verified with zero brownouts.")
