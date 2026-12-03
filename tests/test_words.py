from pathlib import Path

import pytest

from trujaman.daemon import handle
from trujaman.engine import Translator
from trujaman.words import WordBook, normalize


class EchoTranslator(Translator):
    def translate(self, text: str, source: str, target: str) -> str:
        return text.upper()


@pytest.mark.parametrize(
    ("text", "word"),
    [
        ("  Struggle. ", "struggle"),
        ("«look up»", "look up"),
        ("don't", "don't"),
        ("a quick brown fox", None),
        ("route 66", None),
        ("", None),
    ],
)
def test_normalize(text: str, word: str | None) -> None:
    assert normalize(text) == word


def test_record_counts_and_persists(tmp_path: Path) -> None:
    path = tmp_path / "words.json"
    book = WordBook(path)
    assert book.record("Struggle", "lucha", "en") == 1
    assert book.record("struggle.", "lucha", "en") == 2
    assert book.record("a long sentence goes here", "x", "en") is None
    assert WordBook(path).top() == [{"word": "struggle", "out": "lucha", "count": 2}]


def test_top_orders_by_count(tmp_path: Path) -> None:
    book = WordBook(tmp_path / "words.json")
    for text in ["rare", "often", "often"]:
        book.record(text, text, "en")
    assert [entry["word"] for entry in book.top()] == ["often", "rare"]


def test_forget_one_or_all(tmp_path: Path) -> None:
    book = WordBook(tmp_path / "words.json")
    book.record("one", "uno", "en")
    book.record("two", "dos", "en")
    book.forget("one")
    assert [entry["word"] for entry in book.top()] == ["two"]
    book.forget()
    assert book.top() == []


def test_broken_file_starts_empty(tmp_path: Path) -> None:
    path = tmp_path / "words.json"
    path.write_text("{not json", encoding="utf-8")
    assert WordBook(path).top() == []


def test_daemon_tracks_only_when_asked(tmp_path: Path) -> None:
    book = WordBook(tmp_path / "words.json")
    message = {"id": 1, "text": "struggle", "source": "en"}
    assert "seen" not in handle(message, EchoTranslator(), book)
    assert handle({**message, "track": True}, EchoTranslator(), book)["seen"] == 1
    reply = handle({"id": 2, "mode": "forget", "word": "struggle"}, EchoTranslator(), book)
    assert reply == {"id": 2, "mode": "words", "words": []}
