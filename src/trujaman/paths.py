import os
from pathlib import Path

APP = "trujaman"
EXTENSION_UUID = "trujaman@egar"


def data_home() -> Path:
    return Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share")


def models_dir() -> Path:
    return data_home() / APP / "models"


def extension_dir() -> Path:
    return data_home() / "gnome-shell" / "extensions" / EXTENSION_UUID


def fonts_dir() -> Path:
    return data_home() / "fonts" / APP


def package_data() -> Path:
    return Path(__file__).parent / "data"
