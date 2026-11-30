import ctranslate2
import pytest

from trujaman.engine import Translator, installed_pairs
from trujaman.engine.translator import pick_compute_type

pytestmark = pytest.mark.models


@pytest.fixture(scope="module")
def translator() -> Translator:
    if not {("en", "es"), ("es", "en")} <= set(installed_pairs()):
        pytest.skip("run `trujaman models --install` first")
    return Translator()


def test_spanish_to_english(translator: Translator) -> None:
    out = translator.translate("¿Dónde está la biblioteca?", "es", "en").lower()
    assert "library" in out


def test_english_to_spanish_keeps_sentences_and_lines(translator: Translator) -> None:
    out = translator.translate("It was fast. Really!\nSecond line.", "en", "es")
    lines = out.split("\n")
    assert len(lines) == 2
    assert "rápido" in lines[0].lower()


def test_empty_lines_survive(translator: Translator) -> None:
    assert translator.translate("Hello.\n\nBye.", "en", "es").count("\n") == 2


def test_compute_type_is_never_int16(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        ctranslate2, "get_supported_compute_types", lambda device: {"float32", "int16", "int8"}
    )
    assert pick_compute_type() == "int8"
    monkeypatch.setattr(ctranslate2, "get_supported_compute_types", lambda device: {"int16"})
    assert pick_compute_type() == "float32"
