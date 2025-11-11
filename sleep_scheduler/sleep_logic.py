import threading
import time
import platform
import subprocess
from .whitelist_checker import is_whitelisted_running

def put_system_to_sleep():
    plat = platform.system()
    try:
        if plat == "Windows":
            subprocess.run(["rundll32.exe", "powrprof.dll,SetSuspendState", "0,1,0"], check=False)
        elif plat == "Linux":
            try:
                subprocess.run(["systemctl", "suspend"], check=False)
            except FileNotFoundError:
                subprocess.run(["pm-suspend"], check=False)
        elif plat == "Darwin":
            subprocess.run(["pmset", "sleepnow"], check=False)
        else:
            print("Unsupported platform:", plat)
    except Exception as e:
        print("Sleep failed:", e)

class SleepLogic:
    def __init__(self, state, config_manager, ui_notify=None, interval: float = 1.0):
        """
        ui_notify: optional callback (str) -> None to show status in GUI
        """
        self.state = state
        self.cfg = config_manager
        self.ui_notify = ui_notify
        self.interval = interval
        self.thread = None

    def _should_sleep(self):
        snap = self.state.snapshot()
        last_active = snap["last_active"]
        cpu_samples = snap["cpu_samples"]
        ram_samples = snap["ram_samples"]
        cfg = snap["config"]

        idle_seconds = cfg.get("idle_seconds", 300)
        cpu_threshold = cfg.get("cpu_threshold", 50)
        ram_threshold = cfg.get("ram_threshold", 70)

        since = time.time() - last_active
        current_cpu = cpu_samples[-1] if cpu_samples else 0.0
        current_ram = ram_samples[-1] if ram_samples else 0.0

        if since < idle_seconds:
            return False, f"Not idle yet ({int(since)}s/{idle_seconds}s)"
        if current_cpu >= cpu_threshold:
            return False, f"CPU too high ({current_cpu:.1f}% >= {cpu_threshold}%)"
        if current_ram >= ram_threshold:
            return False, f"RAM too high ({current_ram:.1f}% >= {ram_threshold}%)"
        if is_whitelisted_running(self.state):
            return False, "Whitelisted app running"
        return True, "Conditions met"

    def _run(self):
        while self.state.running:
            should, reason = self._should_sleep()
            if self.ui_notify:
                self.ui_notify(f"Sleep check: {reason}")
            if should:
                if self.ui_notify:
                    self.ui_notify("Sleeping now (conditions met).")
                # little delay to let UI update
                time.sleep(0.3)
                put_system_to_sleep()
                # reset last_active to avoid immediate repeat
                self.state.update_last_active()
            time.sleep(self.interval)

    def start(self):
        self.thread = threading.Thread(target=self._run, daemon=True, name="SleepLogic")
        self.thread.start()

    def stop(self):
        # stopping controlled by state.running
        pass
