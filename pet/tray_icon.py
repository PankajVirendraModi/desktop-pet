"""System tray icon. Runs on its own thread (pystray blocks on
icon.run()) and only ever communicates with the Tk main thread through
manager.command_queue -- never touches Tk objects directly.
"""

import threading

import pystray
from PIL import Image, ImageDraw


def _tray_image():
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([8, 8, 56, 56], fill=(60, 60, 65, 255))
    d.ellipse([20, 22, 30, 32], fill=(255, 255, 255, 255))
    d.ellipse([34, 22, 44, 32], fill=(255, 255, 255, 255))
    d.ellipse([23, 25, 27, 29], fill=(20, 20, 20, 255))
    d.ellipse([37, 25, 41, 29], fill=(20, 20, 20, 255))
    return img


def start_tray(manager):
    def spawn(icon, item):
        manager.command_queue.put("spawn")

    def quit_all(icon, item):
        manager.command_queue.put("quit")
        icon.stop()

    menu = pystray.Menu(
        pystray.MenuItem("Spawn new pet", spawn),
        pystray.MenuItem("Quit all pets", quit_all),
    )
    icon = pystray.Icon("desktop_pet", _tray_image(), "Desktop Pet", menu)
    thread = threading.Thread(target=icon.run, daemon=True)
    thread.start()
    return icon
