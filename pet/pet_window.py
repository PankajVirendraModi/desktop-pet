"""PetWindow: a single borderless, always-on-top, click-through sprite
window, driven each tick by a PetBrain.

Windows-specific tricks used here:
  * `overrideredirect(True)`      -> no title bar / borders
  * `-topmost`                    -> stays above other windows
  * `-transparentcolor`           -> the chroma-key color becomes both
                                     invisible AND click-through, so
                                     only the pet's body intercepts
                                     mouse clicks (a native Tk-on-Windows
                                     layered-window feature)
  * SystemParametersInfo(SPI_GETWORKAREA) -> the screen area excluding
                                     the taskbar, so pets stand on the
                                     desktop "ground" and not behind
                                     the taskbar.

On non-Windows platforms these calls are skipped/caught so the code
can still be imported and its logic exercised (see tests/), but true
desktop-overlay behavior is a Windows feature by design.
"""

import random
import sys
import tkinter as tk

from PIL import ImageTk

from . import sprites
from .behavior import PetBrain, DRAG

TRANSPARENT_COLOR = "magenta"  # must visually match sprites.KEY_COLOR
TICK_MS = 40                    # ~25 logic ticks/second
SIZE = sprites.CANVAS


def get_work_area():
    """(width, height, ground_y) of the usable desktop, excluding the taskbar."""
    if sys.platform == "win32":
        import ctypes
        import ctypes.wintypes as wintypes
        rect = wintypes.RECT()
        SPI_GETWORKAREA = 0x0030
        ctypes.windll.user32.SystemParametersInfoW(SPI_GETWORKAREA, 0, ctypes.byref(rect), 0)
        return rect.right, rect.bottom, rect.bottom
    # Fallback for non-Windows dev/testing environments.
    return 1280, 800, 780


class PetWindow:
    def __init__(self, root, manager, skin="cat", x=None, speed_multiplier=1.0):
        self.root = root
        self.manager = manager
        self.skin = skin

        screen_w, screen_h, ground_y = get_work_area()
        self.ground_y = ground_y - SIZE
        start_x = x if x is not None else random.randint(20, max(20, screen_w - SIZE - 20))

        self.brain = PetBrain(
            ground_y=self.ground_y,
            screen_width=screen_w - SIZE,
            x=start_x,
            speed_multiplier=speed_multiplier,
        )

        self.win = tk.Toplevel(root)
        self.win.overrideredirect(True)
        self.win.wm_attributes("-topmost", True)
        try:
            self.win.wm_attributes("-transparentcolor", TRANSPARENT_COLOR)
        except tk.TclError:
            pass  # only supported on Windows; window shows a magenta box elsewhere

        self.label = tk.Label(self.win, bd=0, highlightthickness=0, bg=TRANSPARENT_COLOR)
        self.label.pack()

        self._tk_frame_cache = {}
        self._alive = True

        self.label.bind("<ButtonPress-1>", self._on_press)
        self.label.bind("<B1-Motion>", self._on_drag)
        self.label.bind("<ButtonRelease-1>", self._on_release)
        self.label.bind("<Button-3>", self._on_context_menu)

        self._drag_offset = (0, 0)
        self._render()
        self._schedule_tick()

    # -- frame cache: (skin, state, facing, frame_index) -> PhotoImage --

    def _frames_for(self, state, facing_right):
        key = (self.skin, state, facing_right)
        if key not in self._tk_frame_cache:
            pil_frames = sprites.frames_for(self.skin, state, facing_right)
            self._tk_frame_cache[key] = [ImageTk.PhotoImage(f) for f in pil_frames]
        return self._tk_frame_cache[key]

    def _render(self):
        frames = self._frames_for(self.brain.state, self.brain.facing_right)
        idx = self.brain.frame_index % len(frames)
        self.label.configure(image=frames[idx])
        self.win.geometry(f"+{int(self.brain.x)}+{int(self.brain.y)}")

    def _schedule_tick(self):
        if not self._alive:
            return
        # Global pointer position -- works even when this window doesn't
        # have focus, so the pet can track the cursor anywhere on screen.
        self.brain.set_cursor(self.win.winfo_pointerx(), self.win.winfo_pointery())
        self.brain.update(TICK_MS / 1000.0)
        self._render()
        self.win.after(TICK_MS, self._schedule_tick)

    # -- mouse handlers --

    def _on_press(self, event):
        self.brain.pick_up()
        self._drag_offset = (event.x, event.y)
        self._render()

    def _on_drag(self, event):
        new_x = self.win.winfo_pointerx() - self._drag_offset[0]
        new_y = self.win.winfo_pointery() - self._drag_offset[1]
        self.brain.drag_to(new_x, new_y)
        self._render()

    def _on_release(self, event):
        self.brain.release()

    def _on_context_menu(self, event):
        menu = tk.Menu(self.win, tearoff=0)

        skins_menu = tk.Menu(menu, tearoff=0)
        for name in sorted(sprites.SKINS.keys()):
            skins_menu.add_command(label=name.title(), command=lambda n=name: self._change_skin(n))
        menu.add_cascade(label="Change pet", menu=skins_menu)

        menu.add_command(label="Spawn another", command=self.manager.spawn)
        menu.add_separator()
        menu.add_command(label="Remove this pet", command=self.close)
        menu.add_command(label="Quit all pets", command=self.manager.quit_all)
        menu.tk_popup(event.x_root, event.y_root)

    def _change_skin(self, name):
        self.skin = name
        self.manager.cfg["skin"] = name
        self._render()

    def close(self):
        self._alive = False
        self.win.destroy()
        self.manager.remove(self)
