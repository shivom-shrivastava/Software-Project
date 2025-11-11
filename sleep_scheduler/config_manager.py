import json
from pathlib import Path

DEFAULT_CONFIG = {
    "idle_seconds": 300,
    "cpu_threshold": 50,
    "ram_threshold": 70,
    "whitelist": [],
    "sample_history": 120
}

class ConfigManager:
    def __init__(self, path: str = "sleep_config.json"):
        self.path = Path(path)
        self.config = DEFAULT_CONFIG.copy()

    def load(self):
        if self.path.exists():
            try:
                with self.path.open("r", encoding="utf-8") as f:
                    data = json.load(f)
                # merge with defaults
                cfg = DEFAULT_CONFIG.copy()
                cfg.update(data)
                self.config = cfg
            except Exception:
                # fallback to defaults on error
                self.config = DEFAULT_CONFIG.copy()
        else:
            self.config = DEFAULT_CONFIG.copy()
            self.save()
        return self.config

    def save(self):
        try:
            with self.path.open("w", encoding="utf-8") as f:
                json.dump(self.config, f, indent=2)
            return True
        except Exception as e:
            print("Config save error:", e)
            return False

    def get(self, key, default=None):
        return self.config.get(key, default)

    def update(self, **kwargs):
        self.config.update(kwargs)
        return self.save()
