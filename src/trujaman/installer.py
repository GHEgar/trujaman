import json
import shutil
import subprocess
import sys
from pathlib import Path

from trujaman.paths import EXTENSION_UUID, extension_dir, fonts_dir, package_data


class InstallError(RuntimeError):
    pass


def run(command: list[str]) -> subprocess.CompletedProcess[str]:
    try:
        return subprocess.run(command, capture_output=True, text=True, check=False)
    except FileNotFoundError as error:
        raise InstallError(f"{command[0]} not found") from error


def compile_schemas(folder: Path) -> None:
    result = run(["glib-compile-schemas", str(folder)])
    if result.returncode != 0:
        raise InstallError(f"glib-compile-schemas failed: {result.stderr.strip()}")


def install_extension() -> Path:
    destination = extension_dir()
    staged = destination.with_name(destination.name + ".new")
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.rmtree(staged, ignore_errors=True)
    try:
        shutil.copytree(package_data() / "extension", staged)
        (staged / "daemon.json").write_text(
            json.dumps({"python": sys.executable}) + "\n", encoding="utf-8"
        )
        compile_schemas(staged / "schemas")
    except BaseException:
        shutil.rmtree(staged, ignore_errors=True)
        raise
    shutil.rmtree(destination, ignore_errors=True)
    staged.rename(destination)
    return destination


def install_fonts() -> Path:
    destination = fonts_dir()
    destination.mkdir(parents=True, exist_ok=True)
    for font in (package_data() / "fonts").glob("*.ttf"):
        shutil.copy2(font, destination / font.name)
    try:
        run(["fc-cache", "-f"])
    except InstallError:
        pass
    return destination


def enable_extension() -> bool:
    try:
        return run(["gnome-extensions", "enable", EXTENSION_UUID]).returncode == 0
    except InstallError:
        return False


def uninstall() -> list[Path]:
    removed = []
    for folder in (extension_dir(), fonts_dir()):
        if folder.exists():
            shutil.rmtree(folder)
            removed.append(folder)
    return removed
