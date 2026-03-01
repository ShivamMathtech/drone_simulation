import time
from typing import List, Tuple


class EventLogger:
    def __init__(self, max_events: int = 200) -> None:
        self.max_events = max_events
        self.events: List[Tuple[float, str]] = []

    def log(self, message: str) -> None:
        timestamp = time.time()
        self.events.append((timestamp, message))
        if len(self.events) > self.max_events:
            self.events = self.events[-self.max_events :]
