import pytest
import tempfile
import os
from sleep_scheduler.config_manager import ConfigManager
from sleep_scheduler.state import AppState

@pytest.fixture
def tmp_config_file(tmp_path):
    p = tmp_path / "test_sleep_config.json"
    return str(p)

@pytest.fixture
def config_manager(tmp_config_file):
    cm = ConfigManager(path=tmp_config_file)
    cm.load()
    return cm

@pytest.fixture
def state(config_manager):
    st = AppState()
    st.config = config_manager.config
    return st
