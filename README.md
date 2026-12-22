# Desktop Pet

A free, open-source desktop pet for Windows — an animated critter that
wanders around your screen, sits on your taskbar, can be picked up and
dragged, and lives in your system tray. Built with plain Python
(Tkinter + Pillow + pystray) — no paid tools, no external art assets
(every sprite is drawn procedurally in code, so there are zero
licensing concerns).

## Features

- **Floats over your desktop** with a transparent, borderless,
  always-on-top window (no visible box around the pet)
- **Click-through background** — only the pet's body catches your
  mouse clicks, everything else passes straight through to whatever's
  underneath
- **Autonomous behavior**: idles (with blinking), wanders left/right,
  sits, and occasionally falls asleep (with a "Zzz")
- **Drag & drop physics**: pick the pet up with your mouse; if you
  drop it in mid-air it falls with gravity until it lands
- **Stands on the taskbar**, not behind it (uses Windows' work-area
  API so it respects your actual desktop "ground")
- **3 selectable skins**: cat, dog, slime — switch anytime via
  right-click
- **Spawn multiple pets** at once, each independent
- **System tray icon** to spawn a new pet or quit everything, even if
  you've closed all the on-screen pets
- **Settings persist** between runs (last skin, speed) in a small JSON
  file in your home folder

## Setup (Windows)

1. Install Python 3.10+ from [python.org](https://python.org) if you
   don't already have it (check "Add python.exe to PATH" during
   install).
2. Open a terminal in this folder and install dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Run it:
   ```
   python run.py
   ```
   To avoid a console window lingering behind your pet, use
   `pythonw run.py` instead once you've confirmed it works.

## Controls

| Action | Effect |
|---|---|
| Left-click + drag | Pick up and move the pet |
| Release while airborne | Pet falls until it lands |
| Right-click | Context menu: change pet, spawn another, remove this one, quit all |
| Tray icon (bottom-right of taskbar) | Spawn a new pet / quit all pets |

## Run at Windows startup (optional)

1. Press `Win+R`, type `shell:startup`, hit Enter.
2. Create a shortcut in that folder pointing to:
   `pythonw.exe C:\path\to\desktop-pet\run.py`

## Project structure

```
desktop-pet/
├── run.py                  # entry point
├── requirements.txt
├── pet/
│   ├── app.py               # PetManager — owns the hidden Tk root + all pet windows
│   ├── pet_window.py        # per-pet Toplevel: transparency, drag, context menu
│   ├── behavior.py          # PetBrain — pure state-machine logic (no GUI dependency)
│   ├── sprites.py           # procedural sprite generation (Pillow) for each skin
│   ├── config.py            # load/save settings JSON
│   └── tray_icon.py         # system tray icon (pystray)
└── tests/
    └── test_behavior.py     # unit tests for PetBrain (no display needed)
```

`behavior.py` is deliberately GUI-free so the pet's "brain" can be
tested in isolation — run `pytest tests/` any time.

## Troubleshooting

- **Windows Defender/SmartScreen flags the script**: this is normal
  for any unsigned Python script downloaded from the internet — it's
  not compiled/signed. You can review the source yourself (it's all
  plain, readable Python) and choose to run it anyway.
- **Pet appears with a magenta box around it**: `-transparentcolor`
  is a Windows-only Tk feature. If you see this, you're not on
  Windows, or your Python/Tk build doesn't support it.
- **Pet sinks behind the taskbar**: means `SystemParametersInfo`
  couldn't read your work area — try running as your normal user
  (not admin), and check you're on a single-monitor primary display
  for the first run.
- **Multiple monitors**: v1 uses your primary monitor's work area for
  the ground level; pets can still be dragged onto other monitors but
  will fall back toward the primary monitor's ground level.

## Not included in v1 (ideas for later)

- Climbing onto other application windows (Shimeji-style) — needs
  enumerating window rects via `win32gui` and is a solid follow-up
  project
- Sound effects
- "Chaos mode" pranks (cursor nudging, etc.)
- More skins / a sprite editor

## Tests

```
pip install pytest
pytest tests/ -v
```

## Git Workflow

This project follows Git feature branch workflow.

Branching helps developers work independently and safely.
