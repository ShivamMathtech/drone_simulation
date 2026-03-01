from dataclasses import replace
import math
from typing import Dict

from app.core.telemetry import DroneState


class FlightModel:
    def __init__(self, max_speed_mps: float, max_climb_mps: float, battery_drain_per_s: float) -> None:
        self.max_speed_mps = max_speed_mps
        self.max_climb_mps = max_climb_mps
        self.battery_drain_per_s = battery_drain_per_s

    def step(self, state: DroneState, control: Dict[str, float], dt: float) -> DroneState:
        throttle = max(0.0, min(1.0, control.get("throttle", 0.0)))
        yaw_rate = control.get("yaw_rate", 0.0)
        forward = control.get("forward", 0.0)
        lateral = control.get("lateral", 0.0)

        roll, pitch, yaw = state.orientation
        yaw = yaw + yaw_rate * dt

        speed = self.max_speed_mps * max(-1.0, min(1.0, forward))
        strafe = self.max_speed_mps * max(-1.0, min(1.0, lateral))
        vx = speed * math.cos(yaw) - strafe * math.sin(yaw)
        vy = speed * math.sin(yaw) + strafe * math.cos(yaw)
        vz = self.max_climb_mps * (throttle - 0.5) * 2.0

        px, py, pz = state.position
        px += vx * dt
        py += vy * dt
        pz = max(0.0, pz + vz * dt)

        battery = max(0.0, state.battery - self.battery_drain_per_s * dt)
        pitch = max(-0.5, min(0.5, pitch + (forward * 0.01)))
        roll = max(-0.5, min(0.5, roll + (lateral * 0.01)))

        return replace(
            state,
            position=(px, py, pz),
            velocity=(vx, vy, vz),
            orientation=(roll, pitch, yaw),
            battery=battery,
            timestamp=state.timestamp + dt,
        )
