"""
Stage 5: Base Station Dashboard (Streamlit / CLI Demo)
Run with: streamlit run dashboard/app.py
Or run directly for a CLI status demo: python dashboard/app.py
"""

import time
from src.lora_protocol import LoRaPacket, AlertAckManager
from src.sensor_fusion import CrossingState


def render_cli_demo():
    ack_mgr = AlertAckManager()
    sample_packets = [
        LoRaPacket("NODE_01", 1, CrossingState.CLEAR.value, 3.85, 850.0, "HEARTBEAT_OK", time.time()),
        LoRaPacket("NODE_01", 2, CrossingState.TRAIN_APPROACHING_ALERT.value, 3.84, 820.0, "OBSTACLE_IN_ZONE", time.time()),
        LoRaPacket("NODE_01", 3, CrossingState.UNSAFE_UNKNOWN.value, 3.25, 0.0, "LOW_BATTERY", time.time()),
    ]
    print("=== Stage 5 Base Station Dashboard (CLI Demo) ===")
    for pkt in sample_packets:
        encoded = pkt.encode()
        decoded = LoRaPacket.decode(encoded)
        ack_msg = ack_mgr.acknowledge(decoded.seq) if decoded.state == CrossingState.TRAIN_APPROACHING_ALERT.value else "-"
        print(
            f"[{decoded.node_id} #{decoded.seq}] STATE={decoded.state:<24} "
            f"BATT={decoded.battery_v:.2f}V SOLAR={decoded.solar_mw:.1f}mW "
            f"REASON={decoded.reason} ACK={ack_msg}"
        )


if __name__ == "__main__":
    render_cli_demo()
