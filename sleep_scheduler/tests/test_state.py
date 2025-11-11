import time
from sleep_scheduler.state import AppState

def test_update_last_active_and_push_sample():
    s = AppState()
    t0 = s.last_active
    time.sleep(0.01)
    s.update_last_active()
    assert s.last_active > t0

    s.push_sample(10.0, 20.0)
    snapshot = s.snapshot()
    assert snapshot["cpu_samples"][-1] == 10.0
    assert snapshot["ram_samples"][-1] == 20.0
    assert len(snapshot["time_samples"]) == 1
