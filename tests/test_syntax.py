import importlib
import subprocess
import sys

import pytest

from trujaman import syntax
from trujaman.daemon import handle
from trujaman.engine import Translator

needs_parser = pytest.mark.skipif(not syntax.available(), reason="needs en_core_web_sm")


def roles(text: str) -> list[tuple[str, str]]:
    return [(part.role, part.text) for part in syntax.analyze(text)[0].parts]


@needs_parser
def test_parts_follow_the_sentence_order() -> None:
    assert roles("I fixed the bug quickly at the office yesterday.") == [
        ("Subject", "I"),
        ("Verb", "fixed"),
        ("Object", "the bug"),
        ("Manner", "quickly"),
        ("Place", "at the office"),
        ("Time", "yesterday"),
    ]


@needs_parser
@pytest.mark.parametrize(
    ("text", "tense"),
    [
        ("She has been working here since May.", "present perfect continuous"),
        ("The report will be sent tomorrow.", "future simple passive"),
        ("We would have finished it by noon.", "conditional perfect"),
        ("They were merged last week.", "past simple passive"),
        ("Don't touch the production server.", "imperative"),
    ],
)
def test_tense_names(text: str, tense: str) -> None:
    assert syntax.analyze(text)[0].tense == tense


@needs_parser
def test_questions_keep_the_split_verb() -> None:
    sentence = syntax.analyze("Can you show me the config file?")[0]
    assert sentence.kind == "question"
    assert sentence.parts[0].text == "Can … show"
    assert ("Indirect object", "me") in [(p.role, p.text) for p in sentence.parts]


@needs_parser
def test_daemon_replies_with_sentences() -> None:
    reply = handle({"id": 3, "text": "I always run the tests.", "mode": "syntax"}, Translator())
    assert reply["sentences"][0]["parts"][1] == {"text": "always", "role": "Frequency", "note": ""}


def test_spanish_is_refused() -> None:
    message = {"id": 4, "text": "yo quiero hablar con la gente", "mode": "syntax"}
    assert "error" in handle(message, Translator())


def test_install_skips_the_download_when_the_model_is_present(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(syntax, "available", lambda: True)
    monkeypatch.setattr(subprocess, "run", lambda *args, **kwargs: pytest.fail("ran a command"))
    syntax.install()


def test_install_downloads_the_missing_model(monkeypatch: pytest.MonkeyPatch) -> None:
    commands: list[list[str]] = []
    monkeypatch.setattr(syntax, "available", lambda: False)
    monkeypatch.setattr(importlib, "import_module", lambda name: None)
    monkeypatch.setattr(subprocess, "run", lambda command, check: commands.append(command))
    syntax.install()
    assert commands == [[sys.executable, "-m", "spacy", "download", syntax.MODEL]]
