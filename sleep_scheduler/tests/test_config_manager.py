import json
import os
from sleep_scheduler.config_manager import ConfigManager, DEFAULT_CONFIG

def test_load_creates_file(tmp_path):
    path = tmp_path / "cfg.json"
    cm = ConfigManager(path=str(path))
    cfg = cm.load()
    assert isinstance(cfg, dict)
    assert path.exists()
    data = json.loads(path.read_text(encoding="utf-8"))
    # default keys present
    for k in DEFAULT_CONFIG:
        assert k in data

def test_update_and_save(tmp_path):
    path = tmp_path / "cfg.json"
    cm = ConfigManager(path=str(path))
    cm.load()
    cm.update(idle_seconds=42)
    cm.save()
    loaded = json.loads(path.read_text(encoding="utf-8"))
    assert loaded["idle_seconds"] == 42
