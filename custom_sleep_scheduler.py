"""
custom_sleep_scheduler.py
Enhanced: colored dashed threshold lines + legends, and Export Graphs feature.
"""

import os
import json
import time
import platform
import threading
import subprocess
from collections import deque
from pathlib import Path
from datetime import datetime
from tkinter import (
    Tk, Frame, Label, Button, Listbox, END, SINGLE, Scrollbar, Entry, StringVar,
    filedialog, Toplevel, messagebox, LEFT, RIGHT, BOTH, Y, X, TOP, BOTTOM
)

import psutil
from pynput import keyboard, mouse
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# --- Config defaults ---
CONFIG_FILE = Path("sleep_config.json")
DEFAULT_CONFIG = {
    "idle_seconds": 300,
    "cpu_threshold": 50,
    "ram_threshold": 70,
    "whitelist": [],
    "sample_history": 120
}

# --- Global state ---
state_lock = threading.Lock()
last_active = time.time()
running = True
cpu_samples = deque(maxlen=DEFAULT_CONFIG["sample_history"])
ram_samples = deque(maxlen=DEFAULT_CONFIG["sample_history"])
time_samples = deque(maxlen=DEFAULT_CONFIG["sample_history"])
config = {}

# --- Config helpers ---
def load_config():
    global config, cpu_samples, ram_samples, time_samples
    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                cfg = json.load(f)
        except Exception:
            cfg = DEFAULT_CONFIG.copy()
    else:
        cfg = DEFAULT_CONFIG.copy()
        save_config(cfg)
    config = {**DEFAULT_CONFIG, **cfg}
    cpu_samples = deque(maxlen=config["sample_history"])
    ram_samples = deque(maxlen=config["sample_history"])
    time_samples = deque(maxlen=config["sample_history"])
    return config

def save_config(cfg=None):
    global config
    if cfg is None:
        cfg = config
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2)
        return True
    except Exception as e:
        print("Error saving config:", e)
        return False

# --- System sleep ---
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
            print("Unsupported platform for sleep:", plat)
    except Exception as e:
        print("Failed to put system to sleep:", e)

# --- Whitelist check ---
def is_whitelisted_running():
    wl = set(name.lower() for name in config.get("whitelist", []))
    if not wl:
        return False
    for proc in psutil.process_iter(attrs=["name", "exe", "cmdline"]):
        try:
            name = (proc.info.get("name") or "")
            exe = (proc.info.get("exe") or "")
            exe_basename = os.path.basename(exe).lower() if exe else ""
            if name.lower() in wl or exe_basename in wl:
                return True
            cmdline = proc.info.get("cmdline") or []
            for part in cmdline:
                if os.path.basename(part).lower() in wl or part.lower() in wl:
                    return True
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return False

# --- Input listeners ---
def on_input_activity():
    global last_active
    with state_lock:
        last_active = time.time()

def start_input_listeners():
    def on_key(_):
        on_input_activity()
    def on_move(x, y):
        on_input_activity()
    def on_click(x, y, button, pressed):
        on_input_activity()

    k_listener = keyboard.Listener(on_press=lambda e: on_key(e))
    m_listener = mouse.Listener(on_move=on_move, on_click=on_click)
    k_listener.daemon = True
    m_listener.daemon = True
    k_listener.start()
    m_listener.start()
    return k_listener, m_listener

# --- Monitoring thread ---
def monitor_thread():
    global running
    sample_interval = 1.0
    while running:
        cpu = psutil.cpu_percent(interval=None)
        ram = psutil.virtual_memory().percent
        t = time.time()
        with state_lock:
            cpu_samples.append(cpu)
            ram_samples.append(ram)
            time_samples.append(t)
        time.sleep(sample_interval)

# --- Sleep logic thread (fixed global usage) ---
def sleep_logic_thread(ui_notification_callback=None):
    global running, last_active
    while running:
        with state_lock:
            idle_seconds = config.get("idle_seconds", 300)
            cpu_threshold = config.get("cpu_threshold", 50)
            ram_threshold = config.get("ram_threshold", 70)
            la = last_active
        since = time.time() - la
        current_cpu = cpu_samples[-1] if cpu_samples else psutil.cpu_percent(interval=0.1)
        current_ram = ram_samples[-1] if ram_samples else psutil.virtual_memory().percent

        should_sleep = (
            since >= idle_seconds and
            current_cpu < cpu_threshold and
            current_ram < ram_threshold and
            not is_whitelisted_running()
        )

        if should_sleep:
            if ui_notification_callback:
                ui_notification_callback("Sleeping now (conditions met).")
            time.sleep(0.5)
            put_system_to_sleep()
            with state_lock:
                last_active = time.time()
        time.sleep(1.0)

# --- GUI class with improved layout + export ---
class SleepSchedulerGUI:
    def __init__(self, root):
        self.root = root
        root.title("Custom Sleep Scheduler")
        root.minsize(1000, 640)
        self.build_ui()
        self.update_gui_loop()

    def build_ui(self):
        top_frame = Frame(self.root, pady=6)
        top_frame.pack(side=TOP, fill=X)

        self.lbl_idle = Label(top_frame, text="Idle seconds: --", font=("Segoe UI", 10))
        self.lbl_idle.pack(side=LEFT, padx=(8, 12))
        self.lbl_cpu = Label(top_frame, text="CPU: -- %", font=("Segoe UI", 10))
        self.lbl_cpu.pack(side=LEFT, padx=(8, 12))
        self.lbl_ram = Label(top_frame, text="RAM: -- %", font=("Segoe UI", 10))
        self.lbl_ram.pack(side=LEFT, padx=(8, 12))
        self.lbl_next = Label(top_frame, text="Time to sleep: --", font=("Segoe UI", 10, "bold"))
        self.lbl_next.pack(side=LEFT, padx=(8, 12))

        main_frame = Frame(self.root)
        main_frame.pack(side=TOP, fill=BOTH, expand=True, padx=8, pady=6)

        # Matplotlib figure stored on self.fig for export
        self.fig = Figure(figsize=(10, 5), dpi=110)
        self.ax_cpu = self.fig.add_subplot(121)
        self.ax_ram = self.fig.add_subplot(122)
        self.ax_cpu.set_ylim(0, 100)
        self.ax_ram.set_ylim(0, 100)
        self.ax_cpu.set_title("CPU (%)", fontsize=12)
        self.ax_ram.set_title("RAM (%)", fontsize=12)

        graph_frame = Frame(main_frame)
        graph_frame.pack(side=LEFT, fill=BOTH, expand=True)
        self.canvas = FigureCanvasTkAgg(self.fig, master=graph_frame)
        self.canvas.get_tk_widget().pack(fill=BOTH, expand=True)

        right_frame = Frame(main_frame, width=300, padx=6)
        right_frame.pack(side=RIGHT, fill=Y)

        Label(right_frame, text="Whitelist (process names)", anchor="w", font=("Segoe UI", 10, "bold")).pack(fill=X, pady=(4,2))
        listbox_frame = Frame(right_frame)
        listbox_frame.pack(fill=BOTH, expand=True)
        self.listbox = Listbox(listbox_frame, selectmode=SINGLE, width=40, height=18)
        self.listbox.pack(side=LEFT, fill=BOTH, expand=True, padx=(0,4))
        sb = Scrollbar(listbox_frame, orient="vertical", command=self.listbox.yview)
        sb.pack(side=RIGHT, fill=Y)
        self.listbox.config(yscrollcommand=sb.set)

        btn_frame = Frame(right_frame)
        btn_frame.pack(fill=X, pady=6)
        Button(btn_frame, text="Add Exec...", width=22, command=self.add_exec).pack(pady=4)
        Button(btn_frame, text="Remove Selected", width=22, command=self.remove_selected).pack(pady=4)
        Button(btn_frame, text="Open Settings", width=22, command=self.open_settings).pack(pady=4)
        Button(btn_frame, text="Export Graphs", width=22, command=self.export_graphs).pack(pady=4)
        Button(btn_frame, text="Save Config", width=22, command=lambda: save_config()).pack(pady=4)
        Button(btn_frame, text="Exit", width=22, command=self.exit_app).pack(pady=10)

        self.status_var = StringVar()
        self.status_var.set("Status: Running")
        self.status_label = Label(self.root, textvariable=self.status_var, anchor="w", relief="sunken")
        self.status_label.pack(side=BOTTOM, fill=X)

        self.refresh_whitelist()

    def add_exec(self):
        path = filedialog.askopenfilename(title="Select executable to whitelist")
        if not path:
            return
        base = os.path.basename(path).lower()
        if base not in config["whitelist"]:
            config["whitelist"].append(base)
            save_config()
            self.refresh_whitelist()
        else:
            messagebox.showinfo("Info", f"{base} already in whitelist")

    def remove_selected(self):
        sel = self.listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        value = self.listbox.get(idx)
        if value in config["whitelist"]:
            config["whitelist"].remove(value)
            save_config()
            self.refresh_whitelist()

    def open_settings(self):
        win = Toplevel(self.root)
        win.title("Settings")
        win.resizable(False, False)
        Label(win, text="Idle seconds (seconds):").grid(row=0, column=0, sticky="w", padx=8, pady=6)
        idle_var = StringVar(value=str(config.get("idle_seconds", 300)))
        idle_entry = Entry(win, textvariable=idle_var, width=12)
        idle_entry.grid(row=0, column=1, padx=8, pady=6)

        Label(win, text="CPU threshold (%):").grid(row=1, column=0, sticky="w", padx=8, pady=6)
        cpu_var = StringVar(value=str(config.get("cpu_threshold", 50)))
        cpu_entry = Entry(win, textvariable=cpu_var, width=12)
        cpu_entry.grid(row=1, column=1, padx=8, pady=6)

        Label(win, text="RAM threshold (%):").grid(row=2, column=0, sticky="w", padx=8, pady=6)
        ram_var = StringVar(value=str(config.get("ram_threshold", 70)))
        ram_entry = Entry(win, textvariable=ram_var, width=12)
        ram_entry.grid(row=2, column=1, padx=8, pady=6)

        def save_and_close():
            try:
                cfg_idle = int(idle_var.get())
                cfg_cpu = int(cpu_var.get())
                cfg_ram = int(ram_var.get())
                if cfg_idle < 1:
                    raise ValueError("idle must be >= 1")
                config["idle_seconds"] = cfg_idle
                config["cpu_threshold"] = cfg_cpu
                config["ram_threshold"] = cfg_ram
                save_config()
                win.destroy()
            except Exception as e:
                messagebox.showerror("Error", f"Invalid values: {e}")

        Button(win, text="Save", command=save_and_close, width=20).grid(row=3, column=0, columnspan=2, pady=10)

    def refresh_whitelist(self):
        self.listbox.delete(0, END)
        for item in config.get("whitelist", []):
            self.listbox.insert(END, item)

    def update_gui_loop(self):
        with state_lock:
            idle_seconds = config.get("idle_seconds", 300)
            cpu_thresh = config.get("cpu_threshold", 50)
            ram_thresh = config.get("ram_threshold", 70)
            la = last_active
            cpu_snap = cpu_samples[-1] if cpu_samples else 0.0
            ram_snap = ram_samples[-1] if ram_samples else 0.0
        self.lbl_idle.config(text=f"Idle seconds: {idle_seconds}")
        self.lbl_cpu.config(text=f"CPU: {cpu_snap:.1f} % (thr {cpu_thresh}%)")
        self.lbl_ram.config(text=f"RAM: {ram_snap:.1f} % (thr {ram_thresh}%)")
        time_to_sleep = max(0, idle_seconds - (time.time() - la))
        self.lbl_next.config(text=f"Time to sleep: {int(time_to_sleep)} s")

        self.refresh_whitelist()
        self.draw_graphs()
        self.root.after(1000, self.update_gui_loop)

    def draw_graphs(self):
        if not cpu_samples:
            return
        x = list(range(-len(cpu_samples) + 1, 1))
        # CPU plot with color and legend
        self.ax_cpu.clear()
        self.ax_cpu.set_title("CPU (%)", fontsize=12)
        self.ax_cpu.set_ylim(0, 100)
        self.ax_cpu.plot(x, list(cpu_samples), label="CPU", linewidth=1.8)
        thr_cpu = config.get("cpu_threshold", 50)
        self.ax_cpu.axhline(y=thr_cpu, linestyle="--", linewidth=1.2, color="tab:orange", label=f"Threshold ({thr_cpu}%)")
        self.ax_cpu.legend(loc="upper right", fontsize=9)
        # RAM plot with color and legend
        self.ax_ram.clear()
        self.ax_ram.set_title("RAM (%)", fontsize=12)
        self.ax_ram.set_ylim(0, 100)
        self.ax_ram.plot(x, list(ram_samples), label="RAM", linewidth=1.8)
        thr_ram = config.get("ram_threshold", 70)
        self.ax_ram.axhline(y=thr_ram, linestyle="--", linewidth=1.2, color="tab:blue", label=f"Threshold ({thr_ram}%)")
        self.ax_ram.legend(loc="upper right", fontsize=9)

        # draw canvas
        self.canvas.draw()

    def export_graphs(self):
        # save self.fig to a timestamped PNG in working dir
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"sleep_snapshot_{ts}.png"
        try:
            # Save with higher DPI for report quality
            self.fig.savefig(filename, dpi=200, bbox_inches="tight")
            messagebox.showinfo("Exported", f"Graphs exported to:\n{os.path.abspath(filename)}")
        except Exception as e:
            messagebox.showerror("Export Failed", f"Could not save image: {e}")

    def exit_app(self):
        global running
        if messagebox.askyesno("Exit", "Are you sure you want to exit?"):
            running = False
            self.root.quit()

    def notify(self, text):
        self.status_var.set("Status: " + text)

# --- main ---
def main():
    global running
    load_config()
    start_input_listeners()
    mon_t = threading.Thread(target=monitor_thread, daemon=True)
    mon_t.start()
    root = Tk()
    gui = SleepSchedulerGUI(root)
    logic_t = threading.Thread(target=sleep_logic_thread, args=(gui.notify,), daemon=True)
    logic_t.start()
    try:
        root.mainloop()
    except KeyboardInterrupt:
        pass
    finally:
        running = False
        time.sleep(0.2)

if __name__ == "__main__":
    main()
