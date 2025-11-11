import psutil
import os

def is_whitelisted_running(state):
    """
    Returns True if any running process matches an entry in state's config whitelist.
    whitelist entries are treated as process basenames, e.g. 'chrome.exe' or 'firefox'
    """
    wl = set(name.lower() for name in state.config.get("whitelist", []))
    if not wl:
        return False
    for proc in psutil.process_iter(attrs=["name", "exe", "cmdline"]):
        try:
            name = (proc.info.get("name") or "").lower()
            exe = (proc.info.get("exe") or "")
            exe_basename = os.path.basename(exe).lower() if exe else ""
            if name in wl or exe_basename in wl:
                return True
            # check cmdline parts
            for part in (proc.info.get("cmdline") or []):
                if os.path.basename(part).lower() in wl or part.lower() in wl:
                    return True
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return False
