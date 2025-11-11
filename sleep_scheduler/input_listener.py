from pynput import keyboard, mouse
import threading

class InputListener:
    def __init__(self, state):
        self.state = state
        self.k_listener = None
        self.m_listener = None

    def _on_activity(self, *args, **kwargs):
        # record last active time in state
        self.state.update_last_active()

    def start(self):
        # keyboard listener
        self.k_listener = keyboard.Listener(on_press=lambda e: self._on_activity())
        # mouse listener
        self.m_listener = mouse.Listener(on_move=lambda x, y: self._on_activity(),
                                         on_click=lambda x, y, b, p: self._on_activity())
        # mark as daemon so they don't block exit
        self.k_listener.daemon = True
        self.m_listener.daemon = True
        self.k_listener.start()
        self.m_listener.start()

    def stop(self):
        if self.k_listener:
            self.k_listener.stop()
        if self.m_listener:
            self.m_listener.stop()
