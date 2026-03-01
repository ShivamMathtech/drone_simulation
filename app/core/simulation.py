import threading
import time
from typing import Dict, List, Optional

from app.ai.detector import AiDetector
from app.config import Settings
from app.core.telemetry import Alert, DroneState, SensorFrame, SimulationSnapshot, Telemetry
from app.logs.logger import EventLogger
from app.network.comms import LinkSimulator
from app.physics.flight_model import FlightModel
from app.sensors.simulated_sensors import SensorSuite


class SimulationEngine:
    def __init__(self, settings: Optional[Settings] = None) -> None:
        self.settings = settings or Settings()
        self.flight_model = FlightModel(
            self.settings.max_speed_mps, self.settings.max_climb_mps, self.settings.battery_drain_per_s
        )
        self.sensors = SensorSuite()
        self.detector = AiDetector()
        self.link = LinkSimulator(self.settings.link_latency_ms, self.settings.link_packet_loss)
        self.logger = EventLogger()
        self.control: Dict[str, float] = {"throttle": 0.5, "yaw_rate": 0.0, "forward": 0.2, "lateral": 0.0}
        self.state = DroneState(
            position=(0.0, 0.0, 10.0),
            velocity=(0.0, 0.0, 0.0),
            orientation=(0.0, 0.0, 0.0),
            battery=self.settings.battery_capacity,
            mode="AUTO",
            signal=0.92,
            gps_fix=12,
            timestamp=time.time(),
        )
        self.latest_snapshot = self._build_snapshot([], self.sensors.sample(self.state))
        self._lock = threading.Lock()
        self._running = False
        self._thread: Optional[threading.Thread] = None

    def start(self) -> None:
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(target=self._run_loop, daemon=True)
        self._thread.start()
        self.logger.log("Simulation started")

    def stop(self) -> None:
        self._running = False
        if self._thread:
            self._thread.join(timeout=1.0)
        self.logger.log("Simulation stopped")

    def snapshot(self) -> SimulationSnapshot:
        with self._lock:
            return self.latest_snapshot

    def set_control(self, key: str, value: float) -> None:
        self.control[key] = value

    def set_mode(self, mode: str) -> None:
        self.state = self.state.__class__(**{**self.state.__dict__, "mode": mode})
        self.logger.log(f"Mode set to {mode}")

    def arm(self) -> None:
        self.logger.log("Drone armed")

    def takeoff(self) -> None:
        self.control["throttle"] = 0.7
        self.logger.log("Takeoff initiated")

    def land(self) -> None:
        self.control["throttle"] = 0.3
        self.logger.log("Landing initiated")

    def return_to_base(self) -> None:
        self.logger.log("Return to base initiated")

    def emergency_stop(self) -> None:
        self.control["throttle"] = 0.0
        self.logger.log("Emergency stop")

    def start_recording(self) -> None:
        self.logger.log("Recording started")

    def _run_loop(self) -> None:
        tick = 1.0 / self.settings.tick_rate_hz
        last_time = time.time()
        while self._running:
            now = time.time()
            dt = max(0.0, now - last_time)
            last_time = now
            self.state = self.flight_model.step(self.state, self.control, dt)
            sensor_frame = self.sensors.sample(self.state)
            alerts = self.detector.run(sensor_frame)
            snapshot = self._build_snapshot(alerts, sensor_frame)
            with self._lock:
                self.latest_snapshot = snapshot
            for alert in alerts:
                self.logger.log(f"Alert: {alert.kind} ({alert.confidence:.2f})")
            time.sleep(max(0.0, tick - (time.time() - now)))

    def _build_snapshot(self, alerts: List[Alert], sensor_frame: SensorFrame) -> SimulationSnapshot:
        vx, vy, vz = self.state.velocity
        speed = (vx**2 + vy**2 + vz**2) ** 0.5
        roll, pitch, yaw = self.state.orientation
        telemetry = Telemetry(
            state=self.state,
            altitude=self.state.position[2],
            speed=speed,
            pitch=pitch,
            roll=roll,
            yaw=yaw,
            voltage=11.1 * (self.state.battery / self.settings.battery_capacity),
            wind_speed=2.4,
        )
        return SimulationSnapshot(telemetry=telemetry, sensor_frame=sensor_frame, alerts=alerts)
