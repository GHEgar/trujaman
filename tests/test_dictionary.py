import pytest

from trujaman import dictionary
from trujaman.daemon import handle
from trujaman.engine import Translator

needs_wordnet = pytest.mark.skipif(not dictionary.available(), reason="needs the WordNet data")


class EchoTranslator(Translator):
    def translate(self, text: str, source: str, target: str) -> str:
        return text


def entry(pos: str, definition: str) -> dict[str, object]:
    return {"pos": pos, "definition": definition, "example": "", "words": []}


def test_pick_limits_per_part_of_speech_and_drops_repeats() -> None:
    senses = [
        entry("noun", "a"),
        entry("noun", "a"),
        entry("noun", "b"),
        entry("noun", "c"),
        entry("verb", "d"),
        entry("verb", ""),
        entry("adverb", "e"),
        entry("adverb", "f"),
    ]
    picked = [s["definition"] for s in dictionary.pick(senses)]
    assert picked == ["a", "b", "d", "e"]


def test_sentences_are_not_looked_up() -> None:
    assert dictionary.define("this is a whole sentence", "en") == []


@needs_wordnet
def test_english_word_gets_spanish_words() -> None:
    senses = dictionary.define("Struggled.", "en")
    assert senses[0]["pos"] == "verb"
    assert "luchar" in senses[0]["words"]


@needs_wordnet
def test_spanish_word_gets_an_english_bridge() -> None:
    senses = dictionary.define("lucha", "es")
    assert any("struggle" in s["words"] for s in senses)


@needs_wordnet
def test_daemon_adds_senses_only_when_asked() -> None:
    message = {"id": 1, "text": "look up", "source": "en"}
    assert "senses" not in handle(message, EchoTranslator())
    reply = handle({**message, "define": True}, EchoTranslator())
    assert reply["senses"][0]["words"] == ["consultar"]
