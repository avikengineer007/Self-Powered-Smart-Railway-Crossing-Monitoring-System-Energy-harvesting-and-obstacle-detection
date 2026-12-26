"""
Stage 5: LoRa Packet Protocol & Acknowledged Alert Handler
"""

from dataclasses import dataclass
import time


@dataclass
class LoRaPacket:
    node_id: str
    seq: int
    state: str
    battery_v: float
    solar_mw: float
    reason: str
    timestamp: float

    def encode(self) -> str:
        return (
            f"ID:{self.node_id}|SEQ:{self.seq}|STATE:{self.state}|"
            f"BATT:{self.battery_v:.2f}|SOLAR:{self.solar_mw:.1f}|REASON:{self.reason}"
        )

    @classmethod
    def decode(cls, raw: str) -> "LoRaPacket":
        parts = dict(item.split(":", 1) for item in raw.strip().split("|"))
        return cls(
            node_id=parts["ID"],
            seq=int(parts["SEQ"]),
            state=parts["STATE"],
            battery_v=float(parts["BATT"]),
            solar_mw=float(parts["SOLAR"]),
            reason=parts["REASON"],
            timestamp=time.time(),
        )


class AlertAckManager:
    def __init__(self):
        self.acked_seqs = set()

    def acknowledge(self, seq: int) -> str:
        self.acked_seqs.add(seq)
        return f"ACK|SEQ:{seq}"

    def is_acknowledged(self, seq: int) -> bool:
        return seq in self.acked_seqs
