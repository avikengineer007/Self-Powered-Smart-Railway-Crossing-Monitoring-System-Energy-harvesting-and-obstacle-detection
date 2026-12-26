"""
Stage 4: Energy-Aware Power Manager & Harvesting Controller
Manages duty cycling, low-battery fail-safe, and solar vs. piezo accounting.
"""

from dataclasses import dataclass


@dataclass
class PowerTelemetry:
    battery_v: float
    soc_pct: float
    solar_mw: float
    piezo_uw: float
    mode: str


class PowerManager:
    def __init__(self, low_batt_v: float = 3.30, critical_batt_v: float = 3.15):
        self.low_batt_v = low_batt_v
        self.critical_batt_v = critical_batt_v

    def select_duty_cycle(self, battery_v: float, train_approaching: bool) -> dict:
        if battery_v < self.critical_batt_v:
            return {
                "mode": "FAIL_SAFE_HIBERNATE",
                "heartbeat_interval_s": 900,
                "allow_active_scan": False,
                "status": "UNSAFE_UNKNOWN",
            }
        if battery_v < self.low_batt_v:
            return {
                "mode": "LOW_BATT_CONSERVE",
                "heartbeat_interval_s": 600,
                "allow_active_scan": train_approaching,
                "status": "UNSAFE_UNKNOWN",
            }
        if train_approaching:
            return {
                "mode": "ACTIVE_MONITORING",
                "heartbeat_interval_s": 300,
                "allow_active_scan": True,
                "status": "OK",
            }
        return {
            "mode": "DEEP_SLEEP",
            "heartbeat_interval_s": 300,
            "allow_active_scan": False,
            "status": "OK",
        }
