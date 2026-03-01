import random
from typing import Tuple

from app.core.telemetry import DroneState, SensorFrame


class SensorSuite:
    def __init__(self, gps_noise_m: float = 1.5, imu_noise: float = 0.01) -> None:
        self.gps_noise_m = gps_noise_m
        self.imu_noise = imu_noise

    def sample(self, state: DroneState) -> SensorFrame:
        gps = self._noisy_position(state.position)
        imu = self._noisy_orientation(state.orientation)
        camera = None
        return SensorFrame(gps=gps, imu=imu, camera=camera)

    def _noisy_position(self, position: Tuple[float, float, float]) -> Tuple[float, float, float]:
        px, py, pz = position
        return (
            px + random.uniform(-self.gps_noise_m, self.gps_noise_m),
            py + random.uniform(-self.gps_noise_m, self.gps_noise_m),
            pz + random.uniform(-self.gps_noise_m, self.gps_noise_m),
        )

    def _noisy_orientation(self, orientation: Tuple[float, float, float]) -> Tuple[float, float, float]:
        roll, pitch, yaw = orientation
        return (
            roll + random.uniform(-self.imu_noise, self.imu_noise),
            pitch + random.uniform(-self.imu_noise, self.imu_noise),
            yaw + random.uniform(-self.imu_noise, self.imu_noise),
        )
