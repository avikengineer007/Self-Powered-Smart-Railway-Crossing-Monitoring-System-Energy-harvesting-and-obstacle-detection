"""
Stage 3: Sensor Fusion & Fail-Safe State Machine (Python Reference)
Implements rule-based fusion of mmWave radar + ToF/Ultrasonic with
fail-safe UNSAFE_UNKNOWN behaviour on any fault, timeout, or low battery.
"""

from enum import Enum
from dataclasses import dataclass
from typing import Optional


class CrossingState(str, Enum):
    CLEAR = "CLEAR"
    OCCUPIED_WARNING = "OCCUPIED_WARNING"
    TRAIN_APPROACHING_ALERT = "TRAIN_APPROACHING_ALERT"
    UNSAFE_UNKNOWN = "UNSAFE_UNKNOWN"


@dataclass
class SensorSample:
    valid: bool
    distance_m: Optional[float]
    motion_detected: bool = False


class CrossingMonitor:
    def __init__(
        self,
        zone_min_m: float = 0.10,
        zone_max_m: float = 0.80,
        required_streak: int = 2,
        low_batt_v: float = 3.30,
    ):
        self.zone_min_m = zone_min_m
        self.zone_max_m = zone_max_m
        self.required_streak = required_streak
        self.low_batt_v = low_batt_v
        self.occupied_streak = 0

    def _in_zone(self, dist: Optional[float]) -> bool:
        if dist is None:
            return False
        return self.zone_min_m <= dist <= self.zone_max_m

    def evaluate(
        self,
        mmwave: SensorSample,
        tof: SensorSample,
        train_approaching: bool,
        battery_v: float,
        heartbeat_age_s: float = 0.0,
        max_heartbeat_age_s: float = 600.0,
    ) -> CrossingState:
        # Fail-safe checks first: NEVER return CLEAR on fault/low-batt/stale heartbeat
        if battery_v < self.low_batt_v:
            self.occupied_streak = 0
            return CrossingState.UNSAFE_UNKNOWN

        if heartbeat_age_s > max_heartbeat_age_s:
            self.occupied_streak = 0
            return CrossingState.UNSAFE_UNKNOWN

        if not mmwave.valid or not tof.valid:
            self.occupied_streak = 0
            return CrossingState.UNSAFE_UNKNOWN

        mm_hit = self._in_zone(mmwave.distance_m) or mmwave.motion_detected
        tof_hit = self._in_zone(tof.distance_m)

        # Dual-sensor fusion: both must agree to suppress rain/noise false alarms
        if mm_hit and tof_hit:
            self.occupied_streak += 1
        else:
            self.occupied_streak = 0

        if self.occupied_streak >= self.required_streak:
            if train_approaching:
                return CrossingState.TRAIN_APPROACHING_ALERT
            return CrossingState.OCCUPIED_WARNING

        return CrossingState.CLEAR
