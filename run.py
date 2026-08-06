"""Entry point. On Windows, run this with `pythonw run.py` (instead of
`python run.py`) if you don't want a console window lingering behind
your pet.
"""

from pet.app import PetManager
from pet.tray_icon import start_tray


def main():
    manager = PetManager()
    start_tray(manager)
    manager.run()


if __name__ == "__main__":
    main()
