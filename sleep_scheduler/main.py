"""
Entrypoint for the modular sleep scheduler package.
Run with: python -m sleep_scheduler.main
"""
from .state import AppState
from .config_manager import ConfigManager
from .input_listener import InputListener
from .resource_monitor import ResourceMonitor
from .sleep_logic import SleepLogic
from .gui import GUI
import threading
import time
import sys

def main():
    # config and state init
    cfg_mgr = ConfigManager()
    cfg = cfg_mgr.load()

    state = AppState()
    state.config = cfg
    # ensure buffers length match config
    hist = cfg.get("sample_history", 120)
    state.cpu_samples = state.cpu_samples.__class__(maxlen=hist)
    state.ram_samples = state.ram_samples.__class__(maxlen=hist)
    state.time_samples = state.time_samples.__class__(maxlen=hist)

    # modules
    input_l = InputListener(state)
    res_mon = ResourceMonitor(state, interval=1.0)
    gui = GUI(state, cfg_mgr)
    sleep_logic = SleepLogic(state, cfg_mgr, ui_notify=gui.notify, interval=1.0)

    # start background threads
    input_l.start()
    res_mon.start()
    sleep_logic.start()

    # GUI loop: call gui.update every 1 second using Tk after
    def schedule_update():
        if not state.running:
            return
        gui.update()
        gui.root.after(1000, schedule_update)

    gui.root.after(1000, schedule_update)

    try:
        gui.root.mainloop()
    except KeyboardInterrupt:
        pass
    finally:
        # stop all threads gracefully
        state.running = False
        # give threads a moment
        time.sleep(0.2)
        print("Exiting.")
        sys.exit(0)

if __name__ == "__main__":
    main()
