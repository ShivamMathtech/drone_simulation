from dataclasses import dataclass


@dataclass
class Settings:
    tick_rate_hz: float = 30.0
    link_latency_ms: int = 120
    link_packet_loss: float = 0.02
    max_speed_mps: float = 18.0
    max_climb_mps: float = 5.0
    battery_capacity: float = 100.0
    battery_drain_per_s: float = 0.12
    ui_refresh_ms: int = 100
    drone_id: str = "DRN-01"
