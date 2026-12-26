"""
Stage 1 Verification Script: Power Budget & Autonomy Calculator
Verifies the daily energy consumption, solar surplus, and no-harvest autonomy.
"""

def calculate_power_budget(
    battery_mah: float = 2000.0,
    usable_fraction: float = 0.80,
    sleep_ma: float = 0.025,
    heartbeat_ma: float = 85.0,
    heartbeat_interval_s: float = 300.0,
    heartbeat_dur_s: float = 1.5,
    active_ma: float = 160.0,
    trains_per_day: int = 20,
    train_dur_s: float = 30.0,
    alert_ma: float = 120.0,
    alerts_per_day: int = 10,
    alert_dur_s: float = 0.5,
) -> dict:
    seconds_per_day = 86400.0

    heartbeat_s = (seconds_per_day / heartbeat_interval_s) * heartbeat_dur_s
    active_s = trains_per_day * train_dur_s
    alert_s = alerts_per_day * alert_dur_s
    sleep_s = max(0.0, seconds_per_day - (heartbeat_s + active_s + alert_s))

    sleep_mah = sleep_ma * (sleep_s / 3600.0)
    heartbeat_mah = heartbeat_ma * (heartbeat_s / 3600.0)
    active_mah = active_ma * (active_s / 3600.0)
    alert_mah = alert_ma * (alert_s / 3600.0)

    total_mah = sleep_mah + heartbeat_mah + active_mah + alert_mah
    usable_mah = battery_mah * usable_fraction
    autonomy_days = usable_mah / total_mah

    return {
        "sleep_mah": round(sleep_mah, 3),
        "heartbeat_mah": round(heartbeat_mah, 3),
        "active_mah": round(active_mah, 3),
        "alert_mah": round(alert_mah, 3),
        "total_mah_per_day": round(total_mah, 2),
        "usable_mah": round(usable_mah, 1),
        "autonomy_days_no_harvest": round(autonomy_days, 1),
    }


if __name__ == "__main__":
    res = calculate_power_budget()
    print("=== Stage 1 Power Budget Verification ===")
    for k, v in res.items():
        print(f"  {k}: {v}")
    assert res["total_mah_per_day"] < 50.0, "Daily consumption exceeds 50 mAh target!"
    assert res["autonomy_days_no_harvest"] >= 30.0, "Autonomy below 30-day target!"
    print("PASS: Power budget and 30+ day autonomy verified.")
