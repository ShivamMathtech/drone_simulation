from dataclasses import dataclass
from typing import List, Tuple


@dataclass
class DroneState:
    position: Tuple[float, float, float]
    velocity: Tuple[float, float, float]
    orientation: Tuple[float, float, float]
    battery: float
    mode: str
    signal: float
    gps_fix: int
    timestamp: float


@dataclass
class Telemetry:
    state: DroneState
    altitude: float
    speed: float
    pitch: float
    roll: float
    yaw: float
    voltage: float
    wind_speed: float


@dataclass
class SensorFrame:
    gps: Tuple[float, float, float]
    imu: Tuple[float, float, float]
    camera: object


@dataclass
class Alert:
    kind: str
    confidence: float
    timestamp: float
    details: str


@dataclass
class SimulationSnapshot:
    telemetry: Telemetry
    sensor_frame: SensorFrame
    alerts: List[Alert]
