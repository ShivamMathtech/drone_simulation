import random
import time
from collections import deque
from typing import Deque, Optional, Tuple


class LinkSimulator:
    def __init__(self, latency_ms: int, packet_loss: float) -> None:
        self.latency_ms = latency_ms
        self.packet_loss = packet_loss
        self.queue: Deque[Tuple[float, object]] = deque()

    def send(self, payload: object) -> None:
        if random.random() < self.packet_loss:
            return
        deliver_at = time.time() + self.latency_ms / 1000.0
        self.queue.append((deliver_at, payload))

    def receive(self) -> Optional[object]:
        if not self.queue:
            return None
        deliver_at, payload = self.queue[0]
        if time.time() >= deliver_at:
            self.queue.popleft()
            return payload
        return None
