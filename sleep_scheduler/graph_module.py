# sleep_scheduler/graph_module.py
import time
from datetime import datetime, timedelta
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.dates as mdates
import statistics

class GraphPanel:
    def __init__(self, parent, state, width=10, height=5, dpi=110):
        self.state = state
        self.fig = Figure(figsize=(width, height), dpi=dpi)
        # two subplots side-by-side
        self.ax_cpu = self.fig.add_subplot(121)
        self.ax_ram = self.fig.add_subplot(122)

        # initial limits and titles
        self.ax_cpu.set_ylim(0, 100)
        self.ax_ram.set_ylim(0, 100)
        self.ax_cpu.set_title("CPU (%)")
        self.ax_ram.set_title("RAM (%)")

        # Matplotlib date formatter settings
        self.cpu_date_locator = mdates.AutoDateLocator()
        self.cpu_date_formatter = mdates.DateFormatter("%H:%M:%S")
        self.ram_date_locator = mdates.AutoDateLocator()
        self.ram_date_formatter = mdates.DateFormatter("%H:%M:%S")

        self.canvas = FigureCanvasTkAgg(self.fig, master=parent)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

    def _ensure_min_range(self, x_dates):
        """
        Ensure x_dates has at least a small span for plotting (avoids degenerate axis when
        there's only one sample). Returns x_min, x_max as matplotlib date numbers.
        """
        if not x_dates:
            now = mdates.date2num(datetime.now())
            return now - 1/86400.0, now + 1/86400.0  # +/- 1 second
        if len(x_dates) == 1:
            single = x_dates[0]
            # give +/- 5 seconds padding for a visible range
            delta = timedelta(seconds=5)
            return mdates.date2num(single - delta), mdates.date2num(single + delta)
        # normal case
        return mdates.date2num(x_dates[0]), mdates.date2num(x_dates[-1])

    def draw(self):
        snap = self.state.snapshot()
        cpu = snap["cpu_samples"]
        ram = snap["ram_samples"]
        times = snap["time_samples"]  # epoch seconds list
        cfg = snap["config"]

        # subtitle: show rolling averages (handle empty)
        avg_text = ""
        try:
            avg_cpu = statistics.mean(cpu) if cpu else 0.0
            avg_ram = statistics.mean(ram) if ram else 0.0
            avg_text = f"Avg CPU: {avg_cpu:.1f}%    Avg RAM: {avg_ram:.1f}%"
        except statistics.StatisticsError:
            avg_text = "Avg CPU: --    Avg RAM: --"

        # If no data yet, clear axes and show titles/labels
        if not cpu or not ram or not times:
            # Clear and set labels when empty so the UI looks tidy
            self.ax_cpu.clear()
            self.ax_cpu.set_title("CPU (%)")
            self.ax_cpu.set_ylabel("CPU Usage (%)")
            self.ax_cpu.set_xlabel("Time (HH:MM:SS)")
            self.ax_cpu.set_ylim(0, 100)
            self.ax_cpu.grid(True, linestyle=":", alpha=0.6)

            self.ax_ram.clear()
            self.ax_ram.set_title("RAM (%)")
            self.ax_ram.set_ylabel("RAM Usage (%)")
            self.ax_ram.set_xlabel("Time (HH:MM:SS)")
            self.ax_ram.set_ylim(0, 100)
            self.ax_ram.grid(True, linestyle=":", alpha=0.6)

            # place subtitle on figure (center)
            self.fig.suptitle(avg_text, fontsize=10, y=0.98)
            self.fig.tight_layout(rect=(0, 0.03, 1, 0.95))
            self.canvas.draw()
            return

        # Convert epoch times to datetime objects
        dt_list = [datetime.fromtimestamp(ts) for ts in times]

        # Ensure x-range is visible (handles single-sample)
        x_min_num, x_max_num = self._ensure_min_range(dt_list)

        # CPU plot
        self.ax_cpu.clear()
        self.ax_cpu.set_title("CPU (%)")
        self.ax_cpu.set_ylabel("CPU Usage (%)")
        self.ax_cpu.set_xlabel("Time (HH:MM:SS)")
        self.ax_cpu.set_ylim(0, 100)

        # convert datetimes to matplotlib date numbers for plotting
        x_nums = mdates.date2num(dt_list)
        self.ax_cpu.plot_date(x_nums, cpu, "-", linewidth=1.6, label="CPU")

        thr_cpu = cfg.get("cpu_threshold", 50)
        self.ax_cpu.axhline(y=thr_cpu, linestyle="--", color="tab:orange", linewidth=1.2,
                            label=f"Threshold ({thr_cpu}%)")
        # formatting ticks
        self.ax_cpu.xaxis.set_major_locator(self.cpu_date_locator)
        self.ax_cpu.xaxis.set_major_formatter(self.cpu_date_formatter)
        self.ax_cpu.grid(True, linestyle=":", alpha=0.6)
        self.ax_cpu.legend(fontsize=8, loc="upper right")
        self.ax_cpu.set_xlim([x_min_num, x_max_num])

        # RAM plot
        self.ax_ram.clear()
        self.ax_ram.set_title("RAM (%)")
        self.ax_ram.set_ylabel("RAM Usage (%)")
        self.ax_ram.set_xlabel("Time (HH:MM:SS)")
        self.ax_ram.set_ylim(0, 100)

        self.ax_ram.plot_date(x_nums, ram, "-", linewidth=1.6, label="RAM")
        thr_ram = cfg.get("ram_threshold", 70)
        self.ax_ram.axhline(y=thr_ram, linestyle="--", color="tab:blue", linewidth=1.2,
                            label=f"Threshold ({thr_ram}%)")
        self.ax_ram.xaxis.set_major_locator(self.ram_date_locator)
        self.ax_ram.xaxis.set_major_formatter(self.ram_date_formatter)
        self.ax_ram.grid(True, linestyle=":", alpha=0.6)
        self.ax_ram.legend(fontsize=8, loc="upper right")
        self.ax_ram.set_xlim([x_min_num, x_max_num])

        # Figure-level subtitle showing rolling averages
        self.fig.suptitle(avg_text, fontsize=10, y=0.98)

        # tighten layout but leave space for suptitle
        self.fig.tight_layout(rect=(0, 0.03, 1, 0.95))

        # rotate x labels slightly for readability
        for lbl in self.ax_cpu.get_xticklabels():
            lbl.set_rotation(25)
            lbl.set_ha("right")
        for lbl in self.ax_ram.get_xticklabels():
            lbl.set_rotation(25)
            lbl.set_ha("right")

        self.canvas.draw()

    def export(self, filename, dpi=200):
        # save figure to file
        self.fig.savefig(filename, dpi=dpi, bbox_inches="tight")
