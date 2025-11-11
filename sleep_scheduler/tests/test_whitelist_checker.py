import types
import psutil
import pytest
from sleep_scheduler.whitelist_checker import is_whitelisted_running

class DummyProc:
    def __init__(self, name=None, exe=None, cmdline=None):
        self.info = {"name": name, "exe": exe, "cmdline": cmdline or []}

def test_whitelist_matches_name(monkeypatch, state):
    # create fake processes
    procs = [DummyProc(name="chrome.exe", exe="C:\\Program Files\\chrome.exe")]
    monkeypatch.setattr(psutil, "process_iter", lambda attrs=None: iter(procs))
    state.config["whitelist"] = ["chrome.exe"]
    assert is_whitelisted_running(state) is True

def test_whitelist_no_match(monkeypatch, state):
    procs = [DummyProc(name="other.exe", exe="C:\\other.exe")]
    monkeypatch.setattr(psutil, "process_iter", lambda attrs=None: iter(procs))
    state.config["whitelist"] = ["chrome.exe"]
    assert is_whitelisted_running(state) is False

def test_whitelist_match_cmdline(monkeypatch, state):
    procs = [DummyProc(name="", exe="", cmdline=["/usr/bin/special"])]
    monkeypatch.setattr(psutil, "process_iter", lambda attrs=None: iter(procs))
    state.config["whitelist"] = ["special"]
    assert is_whitelisted_running(state) is True
