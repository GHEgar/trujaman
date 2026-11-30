from pathlib import Path

import pytest

from trujaman import cli
from trujaman.engine.models import ModelInfo


def test_download_skips_when_everything_is_installed(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(cli, "installed_pairs", lambda: list(cli.PAIRS))
    monkeypatch.setattr(cli, "fetch_index", lambda: pytest.fail("fetched the index"))
    cli.download_models()


def test_download_fetches_only_the_missing_pair(monkeypatch: pytest.MonkeyPatch) -> None:
    fetched: list[tuple[str, str]] = []

    def fake_install(source: str, target: str, index: list[ModelInfo] | None) -> Path:
        fetched.append((source, target))
        return Path()

    monkeypatch.setattr(cli, "installed_pairs", lambda: [("en", "es")])
    monkeypatch.setattr(cli, "fetch_index", list)
    monkeypatch.setattr(cli, "install_model", fake_install)
    cli.download_models()
    assert fetched == [("es", "en")]
