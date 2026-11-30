import io
import json
from typing import Any

from trujaman.daemon import handle, serve
from trujaman.engine import Translator


class FakeTranslator(Translator):
    def translate(self, text: str, source: str, target: str) -> str:
        return f"{source}>{target}:{text}"


class BrokenTranslator(Translator):
    def translate(self, text: str, source: str, target: str) -> str:
        raise RuntimeError("model missing")


def test_reply_carries_the_id_and_direction() -> None:
    reply = handle({"id": 7, "text": "The quick brown fox"}, FakeTranslator())
    assert reply == {"id": 7, "from": "en", "to": "es", "out": "en>es:The quick brown fox"}


def test_spanish_text_gets_spelling_only_when_asked() -> None:
    message: dict[str, Any] = {"id": 1, "text": "yo quiero ablar con la gente", "spell": True}
    assert handle(message, FakeTranslator())["spell"]
    message["spell"] = False
    assert "spell" not in handle(message, FakeTranslator())


def test_translation_errors_are_reported_not_raised() -> None:
    reply = handle({"id": 2, "text": "hello world"}, BrokenTranslator())
    assert reply["error"] == "model missing"
    assert "out" not in reply


def test_serve_speaks_json_lines() -> None:
    stdin = io.StringIO(json.dumps({"id": 1, "text": "hello world"}) + "\n\n")
    stdout = io.StringIO()
    serve(stdin, stdout)
    lines = stdout.getvalue().splitlines()
    assert len(lines) == 1
    assert json.loads(lines[0])["id"] == 1


def test_spell_mode_returns_the_corrected_text_without_translating() -> None:
    reply = handle({"id": 3, "mode": "spell", "text": "yo quiero ablar"}, BrokenTranslator())
    assert reply["fixed"] == "yo quiero hablar"
    assert reply["mode"] == "spell"
    assert reply["complete"] is True
    assert "error" not in reply
