# 💤 Custom Sleep Scheduler

### A Smart System Utility built with Python and Tkinter

---

## 🧠 Overview

**Custom Sleep Scheduler** is a Python-based desktop utility designed to automatically put your system to sleep after a period of inactivity.  
It continuously monitors **CPU usage**, **RAM consumption**, and **user activity** (keyboard/mouse) to decide the ideal time for sleep, ensuring **energy efficiency** and **system health**.

The application provides a **graphical interface (GUI)** for real-time monitoring, configuration management, and process whitelisting — preventing sleep while important programs are running.

---

## ⚙️ Features

- 🧍‍♂️ **User Activity Tracking** — Detects mouse/keyboard activity using `pynput`
- 🧮 **System Resource Monitoring** — Real-time CPU & RAM tracking using `psutil`
- 📊 **Dynamic Graph Visualization** — Live graphs rendered with `matplotlib`
- 🧰 **Configurable Thresholds** — Customizable idle time and CPU/RAM limits
- 🧾 **Whitelist Management** — Prevents sleep when specific apps are running
- 💾 **Persistent Configuration** — Saves settings in a JSON file (`sleep_config.json`)
- 🪟 **Cross-Platform Support** — Works on Windows, Linux, and macOS
- 💤 **Automatic Sleep Logic** — Initiates system suspend based on set conditions

---

## 🏗️ Project Architecture

sleep_scheduler/
│
├── main.py # Entry point: Initializes all modules and starts GUI
├── config_manager.py # Handles loading/saving of configuration
├── gui.py # Builds Tkinter user interface
├── graph_module.py # Renders live CPU/RAM usage graphs
├── input_listener.py # Tracks keyboard and mouse activity
├── resource_monitor.py # Monitors CPU and RAM usage
├── sleep_logic.py # Decides when to trigger system sleep
├── state.py # Manages shared runtime state (AppState class)
├── whitelist_checker.py # Checks if any whitelisted app is running
└── init.py # Marks package

yaml
Copy code

---

## 🧰 Technologies & Tools Used

| Category | Tool / Library | Purpose |
|-----------|----------------|----------|
| Programming Language | **Python 3.11** | Core development |
| GUI Framework | **Tkinter** | User interface |
| System Monitoring | **psutil** | CPU/RAM usage collection |
| Input Tracking | **pynput** | Detects keyboard and mouse activity |
| Plotting Library | **matplotlib** | Real-time performance graphs |
| Configuration | **json, pathlib** | Persistent settings |
| Thread Management | **threading** | Runs background monitoring tasks |
| Packaging | **PyInstaller** (optional) | Converts Python script to `.exe` |
| Version Control | **Git & GitHub** | Source code management |
| Diagramming | **PlantUML / StarUML** | Architectural modeling |

---

## 🚀 Installation & Setup

### 1️⃣ Clone the Repository
```bash
git clone https://github.com/shivom-shrivastava/Software-Project.git
cd Software-Project
2️⃣ Install Dependencies
bash
Copy code
pip install -r requirements.txt
If you don’t have a requirements.txt, install manually:

bash
Copy code
pip install psutil matplotlib pynput
3️⃣ Run the Application
bash
Copy code
python main.py
🖥️ Usage
Launch the application with python main.py

Observe live CPU and RAM usage graphs

Configure:

Idle time (seconds)

CPU and RAM thresholds

Add or remove whitelisted executables

The scheduler will automatically put your system to sleep once all conditions are met.

🧩 Example Config File (sleep_config.json)
json
Copy code
{
  "idle_seconds": 300,
  "cpu_threshold": 50,
  "ram_threshold": 70,
  "whitelist": ["chrome.exe", "vscode.exe"],
  "sample_history": 120
}
🧪 Version Control Workflow
Initialize Git repository

bash
Copy code
git init
Stage and commit files

bash
Copy code
git add .
git commit -m "Initial commit - added core modules"
Push to GitHub

bash
Copy code
git push -u origin main
For details: Software-Project GitHub Repository

🧱 System Building Process
Build executable (optional):

bash
Copy code
pyinstaller --onefile main.py
All modules are integrated through main.py

Configuration and graphs are generated at runtime

🧩 Demonstrated Principles
SOLID Design Principles

SRP: Each module has a single responsibility

OCP & DIP: Extendable sleep strategies

ISP: Lightweight, focused interfaces

LSP: Subclass-safe refactoring

Modular Architecture — Clean separation of concerns

Multithreaded Design — GUI and monitoring run concurrently

📸 Screenshots (Suggested for Documentation)
GUI Dashboard showing live CPU/RAM graphs

Whitelist Manager window

Git commits in terminal (git log)

Running application (python main.py)

👨‍💻 Author
Name: Shivom Shrivastava
Registration No.: 23BCE1983
Project Title: Custom Sleep Scheduler