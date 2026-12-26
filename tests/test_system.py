"""
Stage 6: Comprehensive System & Model Tests
Tests:
1. Obstacle detection (person, vehicle, small object) -> TRAIN_APPROACHING_ALERT
2. Rain noise / single-sensor false alarm suppression -> CLEAR
3. Darkness (mmWave + ToF unaffected) -> TRAIN_APPROACHING_ALERT
4. Fail-safe: sensor fault, low battery, missed heartbeat -> UNSAFE_UNKNOWN (never CLEAR)
5. Power budget & simulator autonomy
6. LoRa packet encode/decode & ACK
"""

import unittest
from src.sensor_fusion import CrossingMonitor, CrossingState, SensorSample
from src.power_manager import PowerManager
from src.lora_protocol import LoRaPacket, AlertAckManager
from sim.simulator import simulate_system, SimConfig


class TestRailwayCrossingSystem(unittest.TestCase):
    def test_obstacle_detection_person_and_vehicle(self):
        mon = CrossingMonitor(required_streak=2)
        mm = SensorSample(valid=True, distance_m=0.45, motion_detected=True)
        tof = SensorSample(valid=True, distance_m=0.46)
        # First sample builds streak
        self.assertEqual(mon.evaluate(mm, tof, True, 3.8), CrossingState.CLEAR)
        # Second sample triggers alert
        self.assertEqual(mon.evaluate(mm, tof, True, 3.8), CrossingState.TRAIN_APPROACHING_ALERT)

    def test_rain_noise_single_sensor_false_alarm_suppressed(self):
        mon = CrossingMonitor(required_streak=2)
        # Raindrop triggers ultrasonic/ToF, but mmWave sees nothing
        mm_clear = SensorSample(valid=True, distance_m=2.50, motion_detected=False)
        tof_rain = SensorSample(valid=True, distance_m=0.35)
        for _ in range(5):
            self.assertEqual(mon.evaluate(mm_clear, tof_rain, True, 3.8), CrossingState.CLEAR)

    def test_darkness_detection(self):
        # Neither mmWave nor ToF depends on visible light
        mon = CrossingMonitor(required_streak=2)
        mm = SensorSample(valid=True, distance_m=0.30, motion_detected=False)
        tof = SensorSample(valid=True, distance_m=0.31)
        mon.evaluate(mm, tof, True, 3.7)
        self.assertEqual(mon.evaluate(mm, tof, True, 3.7), CrossingState.TRAIN_APPROACHING_ALERT)

    def test_failsafe_sensor_fault_never_clear(self):
        mon = CrossingMonitor()
        mm_fault = SensorSample(valid=False, distance_m=None)
        tof_ok = SensorSample(valid=True, distance_m=2.0)
        self.assertEqual(mon.evaluate(mm_fault, tof_ok, False, 3.8), CrossingState.UNSAFE_UNKNOWN)

    def test_failsafe_low_battery_and_missed_heartbeat(self):
        mon = CrossingMonitor()
        ok = SensorSample(valid=True, distance_m=2.0)
        self.assertEqual(mon.evaluate(ok, ok, False, 3.25), CrossingState.UNSAFE_UNKNOWN)
        self.assertEqual(mon.evaluate(ok, ok, False, 3.80, heartbeat_age_s=650.0), CrossingState.UNSAFE_UNKNOWN)

    def test_power_manager_states(self):
        pm = PowerManager()
        self.assertEqual(pm.select_duty_cycle(3.10, True)["status"], "UNSAFE_UNKNOWN")
        self.assertEqual(pm.select_duty_cycle(3.80, False)["mode"], "DEEP_SLEEP")
        self.assertEqual(pm.select_duty_cycle(3.80, True)["mode"], "ACTIVE_MONITORING")

    def test_lora_encode_decode_ack(self):
        pkt = LoRaPacket("NODE_01", 7, CrossingState.TRAIN_APPROACHING_ALERT.value, 3.82, 420.0, "OBSTACLE", 0.0)
        decoded = LoRaPacket.decode(pkt.encode())
        self.assertEqual(decoded.node_id, "NODE_01")
        self.assertEqual(decoded.seq, 7)
        self.assertEqual(decoded.state, CrossingState.TRAIN_APPROACHING_ALERT.value)
        ack = AlertAckManager()
        ack.acknowledge(7)
        self.assertTrue(ack.is_acknowledged(7))

    def test_simulator_cloudy_and_no_harvest(self):
        res_cloudy = simulate_system(SimConfig(days=10, cloudy_days=(3, 4, 5)))
        self.assertEqual(res_cloudy["brownout_steps"], 0)
        res_dark = simulate_system(SimConfig(days=10, solar_peak_ma=0.0))
        self.assertEqual(res_dark["brownout_steps"], 0)


if __name__ == "__main__":
    unittest.main()
