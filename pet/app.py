"""PetManager: owns the single hidden Tk root and every PetWindow
(Toplevel) spawned from it, plus a thread-safe command queue that the
system tray icon (running on its own thread) uses to talk to the Tk
main thread -- Tkinter is not thread-safe, so the tray never touches
Tk objects directly.
"""

import queue
import tkinter as tk

from . import config as cfg_store
from .pet_window import PetWindow

QUEUE_POLL_MS = 150


class PetManager:
    def __init__(self):
        self.cfg = cfg_store.load()
        self.root = tk.Tk()
        self.root.withdraw()  # hidden; pets live in their own Toplevels

        self.pets = []
        self.command_queue = queue.Queue()

        self.spawn(skin=self.cfg.get("skin", "cat"))
        self._poll_queue()

    def spawn(self, skin=None):
        pet = PetWindow(
            self.root,
            self,
            skin=skin or self.cfg.get("skin", "cat"),
            speed_multiplier=self.cfg.get("speed_multiplier", 1.0),
        )
        self.pets.append(pet)
        return pet

    def remove(self, pet):
        if pet in self.pets:
            self.pets.remove(pet)

    def quit_all(self):
        cfg_store.save(self.cfg)
        for pet in list(self.pets):
            pet.close()
        self.root.quit()

    def _poll_queue(self):
        try:
            while True:
                cmd = self.command_queue.get_nowait()
                if cmd == "spawn":
                    self.spawn()
                elif cmd == "quit":
                    self.quit_all()
                    return
        except queue.Empty:
            pass
        self.root.after(QUEUE_POLL_MS, self._poll_queue)

    def run(self):
        self.root.mainloop()
