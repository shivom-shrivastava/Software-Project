import tkinter as tk
from unittest import mock
from sleep_scheduler.gui import GUI

def test_add_exec_and_remove(tmp_path, monkeypatch, state, config_manager):
    # create a GUI but do not call mainloop
    root = tk.Tk()
    root.withdraw()  # hide window
    gui = GUI(state, config_manager)

    # fake filedialog to return a path
    monkeypatch.setattr('tkinter.filedialog.askopenfilename', lambda title=None: str(tmp_path / "fake.exe"))
    # simulate adding
    gui.add_exec()
    # confirm in config
    wl = state.config.get("whitelist", [])
    assert any("fake.exe" in str(x).lower() for x in wl)

    # select first item in listbox and remove
    gui.refresh_whitelist()
    gui.listbox.selection_set(0)
    gui.remove_selected()
    assert all("fake.exe" not in str(x).lower() for x in state.config.get("whitelist", []))

    root.destroy()
