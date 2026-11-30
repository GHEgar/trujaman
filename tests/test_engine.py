import pytest

from trujaman.engine import Translator, installed_pairs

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
