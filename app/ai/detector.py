import random
import time
from typing import List

from app.core.telemetry import Alert, SensorFrame


class AiDetector:
    def __init__(self, alert_rate: float = 0.05) -> None:
        self.alert_rate = alert_rate

    def run(self, frame: SensorFrame) -> List[Alert]:
        alerts: List[Alert] = []
        if random.random() < self.alert_rate:
            alerts.append(
                Alert(
                    kind=random.choice(["Person", "Vehicle", "Suspicious Activity"]),
                    confidence=random.uniform(0.6, 0.98),
                    timestamp=time.time(),
                    details="Auto-detected anomaly",
                )
            )
        return alerts
