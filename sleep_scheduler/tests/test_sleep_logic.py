import time
import pytest
from sleep_scheduler.sleep_logic import SleepLogic

class DummyCfg:
    def __init__(self, cfg):
        self._cfg = cfg
    def get(self, k, default=None):
        return self._cfg.get(k, default)

def test_should_sleep_logic(monkeypatch, state, config_manager):
    # craft a SleepLogic instance but we will call internal _should_sleep via snapshot mocking
    from sleep_scheduler.sleep_logic import SleepLogic

    # prepare state snapshot: last_active old enough, low cpu/ram
    state.last_active = time.time() - 1000
    state.push_sample(10.0, 20.0)

    config_manager.config.update({"idle_seconds": 5, "cpu_threshold": 50, "ram_threshold": 70})
    state.config = config_manager.config

    # monkeypatch whitelist checker to return False
    monkeypatch.setattr("sleep_scheduler.sleep_logic.is_whitelisted_running", lambda s: False)

    sl = SleepLogic(state, config_manager, ui_notify=None, interval=0.1)
    should, reason = sl._should_sleep()
    assert should is True
    assert "Conditions met" in reason or reason == "Conditions met"

def test_should_not_sleep_due_to_cpu(monkeypatch, state, config_manager):
    state.last_active = time.time() - 1000
    state.push_sample(90.0, 10.0)

    config_manager.config.update({"idle_seconds": 5, "cpu_threshold": 50, "ram_threshold": 70})
    state.config = config_manager.config

    monkeypatch.setattr("sleep_scheduler.sleep_logic.is_whitelisted_running", lambda s: False)
    from sleep_scheduler.sleep_logic import SleepLogic
    sl = SleepLogic(state, config_manager, ui_notify=None, interval=0.1)
    should, reason = sl._should_sleep()
    assert should is False
    assert "CPU too high" in reason
