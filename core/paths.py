"""
KVGroove data locations.

The data folder is anchored to the working directory the app was launched
from, captured once when this module is first imported. It used to be the
relative path "data/...", which was resolved on every load and save, so any
later change of working directory (Windows file and folder dialogs change it)
silently sent saves to a different "data" folder, and the next launch loaded
the old, unsaved one.
"""

import os
from pathlib import Path

DATA_DIR = Path(os.getcwd()).resolve() / "data"


def data_file(name: str) -> str:
    """Absolute path of a file inside the data folder"""
    return str(DATA_DIR / name)
