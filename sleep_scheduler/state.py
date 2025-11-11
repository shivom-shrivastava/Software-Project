from dataclasses import dataclass, field
from collections import deque
import threading
import time

@dataclass
class AppState:
    """Holds runtime shared state, protected by state_lock where necessary."""
    # config will be provided by ConfigManager.load()
    config: dict = field(default_factory=dict)
    # last time of user activity (epoch)
    last_active: float = field(default_factory=time.time)
    # running flag (threads should check this)
    running: bool = True
    # sample buffers for plotting
    cpu_samples: deque = field(default_factory=lambda: deque(maxlen=120))
    ram_samples: deque = field(default_factory=lambda: deque(maxlen=120))
    time_samples: deque = field(default_factory=lambda: deque(maxlen=120))
    # mutex for accessing the state
    lock: threading.Lock = field(default_factory=threading.Lock)

    def update_last_active(self):
        with self.lock:
            self.last_active = time.time()

    def push_sample(self, cpu, ram):
        with self.lock:
            self.cpu_samples.append(cpu)
            self.ram_samples.append(ram)
            self.time_samples.append(time.time())

    def snapshot(self):
        """Return a snapshot copy of relevant values (thread-safe)."""
        with self.lock:
            return {
                "last_active": self.last_active,
                "cpu_samples": list(self.cpu_samples),
                "ram_samples": list(self.ram_samples),
                "time_samples": list(self.time_samples),
                "running": self.running,
                "config": dict(self.config),
            }
