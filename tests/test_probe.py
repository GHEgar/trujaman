from typing import Any, cast

import pytest

from trujaman.engine import translator as translator_module
from trujaman.engine.translator import Pair, is_sane, load_pair


class FakeResult:
    def __init__(self, tokens: list[str]) -> None:
        self.hypotheses = [tokens]


class FakeTranslator:
    def __init__(self, tokens: list[str]) -> None:
        self._tokens = tokens

    def translate_batch(self, batch: list[list[str]], **options: Any) -> list[FakeResult]:
        return [FakeResult(self._tokens)]


class FakeTokenizer:
    def encode(self, sentence: str) -> list[str]:
        return sentence.split()


def fake_pair(tokens: list[str]) -> Pair:
    return Pair(cast(Any, FakeTranslator(tokens)), cast(Any, FakeTokenizer()), "")


def test_a_repeating_output_is_not_sane() -> None:
    assert is_sane(fake_pair(["Where", "is", "the", "library", "?"]), "es")
    assert not is_sane(fake_pair(["mainstre@@"] * 32), "es")
    assert not is_sane(fake_pair(["a", "b"] * 3 + ["a"] * 10), "es")
    assert not is_sane(fake_pair([]), "es")


def test_unknown_languages_skip_the_probe() -> None:
    assert is_sane(fake_pair(["x"] * 40), "fr")


def test_a_broken_int8_load_falls_back_to_float32(monkeypatch: pytest.MonkeyPatch) -> None:
    kinds: list[str] = []

    def build(source: str, target: str, compute_type: str) -> Pair:
        kinds.append(compute_type)
        return fake_pair(["x"] * 32 if compute_type == "int8" else ["ok"])

    monkeypatch.setattr(translator_module, "build_pair", build)
    load_pair("es", "en")
    assert kinds == ["int8", "float32"]
