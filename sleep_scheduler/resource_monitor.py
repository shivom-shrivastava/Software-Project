import threading
import time
import psutil

class ResourceMonitor:
    def __init__(self, state, interval: float = 1.0):
        self.state = state
        self.interval = interval
        self.thread = None

    def _run(self):
        while self.state.running:
            # cpu_percent(None) returns an instantaneous non-blocking measure after prior calls;
            # use a short blocking call when buffers empty.
            cpu = psutil.cpu_percent(interval=None)
            ram = psutil.virtual_memory().percent
            self.state.push_sample(cpu, ram)
            time.sleep(self.interval)

    def start(self):
        self.thread = threading.Thread(target=self._run, daemon=True, name="ResourceMonitor")
        self.thread.start()

    def stop(self):
        # global running flag controls termination
        pass
