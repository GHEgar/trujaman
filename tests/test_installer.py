import json
import shutil
import sys
from pathlib import Path

import pytest

from trujaman import installer


@pytest.fixture
def home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    return tmp_path


@pytest.mark.skipif(shutil.which("glib-compile-schemas") is None, reason="needs glib")
def test_install_copies_the_extension_and_points_it_at_this_python(home: Path) -> None:
    destination = installer.install_extension()
    assert destination == home / "gnome-shell" / "extensions" / "trujaman@egar"
    assert (destination / "metadata.json").is_file()
    assert (destination / "schemas" / "gschemas.compiled").is_file()
    assert json.loads((destination / "daemon.json").read_text())["python"] == sys.executable


@pytest.mark.skipif(shutil.which("glib-compile-schemas") is None, reason="needs glib")
def test_reinstall_replaces_and_uninstall_removes(home: Path) -> None:
    installer.install_extension()
    stale = home / "gnome-shell" / "extensions" / "trujaman@egar" / "stale.txt"
    stale.write_text("x")
    installer.install_extension()
    assert not stale.exists()
    installer.install_fonts()
    removed = installer.uninstall()
    assert len(removed) == 2
    assert installer.uninstall() == []


def test_fonts_are_copied(home: Path) -> None:
    folder = installer.install_fonts()
    assert sorted(p.name for p in folder.glob("*.ttf")) == [
        "Rotulo-Lectura.ttf",
        "RotuloSans-Medium.ttf",
    ]


def test_failed_install_keeps_the_previous_extension(
    home: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    destination = home / "gnome-shell" / "extensions" / "trujaman@egar"
    destination.mkdir(parents=True)
    (destination / "marker.txt").write_text("old")

    def fail(folder: Path) -> None:
        raise installer.InstallError("no glib")

    monkeypatch.setattr(installer, "compile_schemas", fail)
    with pytest.raises(installer.InstallError):
        installer.install_extension()
    assert (destination / "marker.txt").read_text() == "old"
    assert not destination.with_name("trujaman@egar.new").exists()
