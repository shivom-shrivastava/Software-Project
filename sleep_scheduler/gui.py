import tkinter as tk
from tkinter import Toplevel, filedialog, messagebox, StringVar, LEFT, RIGHT, BOTH, X, Y, TOP, BOTTOM, END, SINGLE
import time
from .graph_module import GraphPanel

class GUI:
    def __init__(self, state, config_manager, on_exit_callback=None):
        self.state = state
        self.cfg = config_manager
        self.on_exit_callback = on_exit_callback
        self.root = tk.Tk()
        self.root.title("Custom Sleep Scheduler")
        self.root.minsize(1000, 640)

        self._build()
        # store last notify text
        self.status_var = StringVar()
        self.status_var.set("Status: Running")
        self.status_label = tk.Label(self.root, textvariable=self.status_var, relief="sunken", anchor="w")
        self.status_label.pack(side=BOTTOM, fill=X)

    def _build(self):
        # top status bar
        top = tk.Frame(self.root, pady=6)
        top.pack(side=TOP, fill=X)
        self.lbl_idle = tk.Label(top, text="Idle seconds: --", font=("Segoe UI", 10))
        self.lbl_idle.pack(side=LEFT, padx=(8, 12))
        self.lbl_cpu = tk.Label(top, text="CPU: -- %", font=("Segoe UI", 10))
        self.lbl_cpu.pack(side=LEFT, padx=(8, 12))
        self.lbl_ram = tk.Label(top, text="RAM: -- %", font=("Segoe UI", 10))
        self.lbl_ram.pack(side=LEFT, padx=(8, 12))
        self.lbl_next = tk.Label(top, text="Time to sleep: --", font=("Segoe UI", 10, "bold"))
        self.lbl_next.pack(side=LEFT, padx=(8, 12))

        # main frame
        main = tk.Frame(self.root)
        main.pack(side=TOP, fill=BOTH, expand=True, padx=8, pady=6)
        # graphs
        graph_frame = tk.Frame(main)
        graph_frame.pack(side=LEFT, fill=BOTH, expand=True)
        self.graph_panel = GraphPanel(graph_frame, self.state)

        # right controls
        right = tk.Frame(main, width=300, padx=6)
        right.pack(side=RIGHT, fill=Y)
        tk.Label(right, text="Whitelist (process names)", anchor="w", font=("Segoe UI", 10, "bold")).pack(fill=X, pady=(4,2))
        lb_frame = tk.Frame(right)
        lb_frame.pack(fill=BOTH, expand=True)
        self.listbox = tk.Listbox(lb_frame, selectmode=SINGLE, width=40, height=18)
        self.listbox.pack(side=LEFT, fill=BOTH, expand=True, padx=(0,4))
        sb = tk.Scrollbar(lb_frame, orient="vertical", command=self.listbox.yview)
        sb.pack(side=RIGHT, fill=Y)
        self.listbox.config(yscrollcommand=sb.set)

        btn_frame = tk.Frame(right)
        btn_frame.pack(fill=X, pady=6)
        tk.Button(btn_frame, text="Add Exec...", width=22, command=self.add_exec).pack(pady=4)
        tk.Button(btn_frame, text="Remove Selected", width=22, command=self.remove_selected).pack(pady=4)
        tk.Button(btn_frame, text="Open Settings", width=22, command=self.open_settings).pack(pady=4)
        tk.Button(btn_frame, text="Export Graphs", width=22, command=self.export_graphs).pack(pady=4)
        tk.Button(btn_frame, text="Save Config", width=22, command=self.save_config).pack(pady=4)
        tk.Button(btn_frame, text="Exit", width=22, command=self.exit_app).pack(pady=10)

        # initial fill
        self.refresh_whitelist()

    # GUI actions
    def add_exec(self):
        path = filedialog.askopenfilename(title="Select executable to whitelist")
        if not path:
            return
        base = path.split("/")[-1].lower()
        if base not in self.state.config.get("whitelist", []):
            self.state.config["whitelist"].append(base)
            self.cfg.save()
            self.refresh_whitelist()
        else:
            messagebox.showinfo("Info", f"{base} already in whitelist")

    def remove_selected(self):
        sel = self.listbox.curselection()
        if not sel:
            messagebox.showinfo("Info", "Please select an item to remove.")
            return

        selected = self.listbox.get(sel[0]).strip()
        if not selected:
            messagebox.showinfo("Info", "Selected item is empty.")
            return

        # get current whitelist (ensure it's a list)
        wl = self.state.config.get("whitelist", [])
        # find a matching entry (case-insensitive, strip whitespace, compare basenames)
        match = None
        for entry in wl:
            if entry is None:
                continue
            e = str(entry).strip()
            # compare case-insensitively
            if e.lower() == selected.lower():
                match = entry
                break
            # also try comparing basename (in case full paths were stored)
            try:
                import os
                if os.path.basename(e).lower() == selected.lower():
                    match = entry
                    break
            except Exception:
                pass

        if match is None:
            messagebox.showwarning("Not found", "Selected item not found in whitelist (case-insensitive).")
            return

        # remove the matched original entry from the whitelist
        try:
            wl.remove(match)
        except ValueError:
            messagebox.showerror("Error", "Failed to remove the selected entry from the whitelist.")
            return

        # persist and refresh UI
        self.state.config["whitelist"] = wl
        self.cfg.save()
        self.refresh_whitelist()
        messagebox.showinfo("Removed", f"Removed '{selected}' from whitelist.")


    def open_settings(self):
        win = Toplevel(self.root)
        win.title("Settings")
        win.resizable(False, False)
        tk.Label(win, text="Idle seconds (seconds):").grid(row=0, column=0, sticky="w", padx=8, pady=6)
        idle_var = StringVar(value=str(self.state.config.get("idle_seconds", 300)))
        idle_entry = tk.Entry(win, textvariable=idle_var, width=12)
        idle_entry.grid(row=0, column=1, padx=8, pady=6)
        tk.Label(win, text="CPU threshold (%):").grid(row=1, column=0, sticky="w", padx=8, pady=6)
        cpu_var = StringVar(value=str(self.state.config.get("cpu_threshold", 50)))
        cpu_entry = tk.Entry(win, textvariable=cpu_var, width=12)
        cpu_entry.grid(row=1, column=1, padx=8, pady=6)
        tk.Label(win, text="RAM threshold (%):").grid(row=2, column=0, sticky="w", padx=8, pady=6)
        ram_var = StringVar(value=str(self.state.config.get("ram_threshold", 70)))
        ram_entry = tk.Entry(win, textvariable=ram_var, width=12)
        ram_entry.grid(row=2, column=1, padx=8, pady=6)

        def save_and_close():
            try:
                cfg_idle = int(idle_var.get())
                cfg_cpu = int(cpu_var.get())
                cfg_ram = int(ram_var.get())
                if cfg_idle < 1:
                    raise ValueError("idle must be >= 1")
                self.state.config["idle_seconds"] = cfg_idle
                self.state.config["cpu_threshold"] = cfg_cpu
                self.state.config["ram_threshold"] = cfg_ram
                self.cfg.save()
                win.destroy()
            except Exception as e:
                messagebox.showerror("Error", f"Invalid values: {e}")

        tk.Button(win, text="Save", command=save_and_close, width=20).grid(row=3, column=0, columnspan=2, pady=10)

    def save_config(self):
        self.cfg.save()
        messagebox.showinfo("Saved", "Configuration saved to file.")

    def refresh_whitelist(self):
        """
        Refresh listbox without losing a user's current selection.
        Preserves selection by value (case-insensitive).
        """
        # remember selected value (if any)
        sel = self.listbox.curselection()
        selected_value = None
        if sel:
            try:
                selected_value = self.listbox.get(sel[0]).strip()
            except Exception:
                selected_value = None

        # clear and re-add items
        self.listbox.delete(0, END)
        whitelist = self.state.config.get("whitelist", []) or []
        for item in whitelist:
            # show basename for clarity if full path stored
            try:
                import os
                display = os.path.basename(item) if os.path.basename(item) else str(item)
            except Exception:
                display = str(item)
            self.listbox.insert(END, display)

        # try to restore selection by matching value (case-insensitive)
        if selected_value:
            for idx in range(self.listbox.size()):
                try:
                    val = self.listbox.get(idx).strip()
                except Exception:
                    continue
                if val.lower() == selected_value.lower():
                    self.listbox.selection_set(idx)
                    self.listbox.activate(idx)
                    # ensure the selection is visible
                    self.listbox.see(idx)
                    break


    def export_graphs(self):
        # ask for filename or use a default
        path = filedialog.asksaveasfilename(defaultextension=".png",
                                            filetypes=[("PNG Image","*.png")],
                                            title="Export graphs as PNG",
                                            initialfile="sleep_snapshot.png")
        if not path:
            return
        try:
            self.graph_panel.export(path)
            messagebox.showinfo("Export", f"Saved graphs to: {path}")
        except Exception as e:
            messagebox.showerror("Export failed", str(e))

    def exit_app(self):
        if messagebox.askyesno("Exit", "Are you sure you want to exit?"):
            self.state.running = False
            if self.on_exit_callback:
                self.on_exit_callback()
            self.root.quit()

    def update(self):
        """Call this periodically from main loop to refresh UI info and graphs."""
        snap = self.state.snapshot()
        last_active = snap["last_active"]
        cpu = snap["cpu_samples"][-1] if snap["cpu_samples"] else 0.0
        ram = snap["ram_samples"][-1] if snap["ram_samples"] else 0.0
        cfg = snap["config"]
        idle_seconds = cfg.get("idle_seconds", 300)
        cpu_thr = cfg.get("cpu_threshold", 50)
        ram_thr = cfg.get("ram_threshold", 70)

        self.lbl_idle.config(text=f"Idle seconds: {idle_seconds}")
        self.lbl_cpu.config(text=f"CPU: {cpu:.1f} % (thr {cpu_thr}%)")
        self.lbl_ram.config(text=f"RAM: {ram:.1f} % (thr {ram_thr}%)")
        time_to_sleep = max(0, int(idle_seconds - (time.time() - last_active)))
        self.lbl_next.config(text=f"Time to sleep: {time_to_sleep} s")
        self.refresh_whitelist()
        self.graph_panel.draw()

    def notify(self, text):
        self.status_var.set(text)
