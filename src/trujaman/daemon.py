import json
import sys
from typing import Any, TextIO

from trujaman.detect import detect
from trujaman.dictionary import define
from trujaman.engine import Translator
from trujaman.spelling import BUDGET_SECONDS, MAX_LINES, correct
from trujaman.syntax import SyntaxUnavailableError, analyze, as_dict
from trujaman.words import WordBook


def check(message: dict[str, Any]) -> dict[str, Any]:
    result = correct(message["text"])
    return {
        "id": message["id"],
        "mode": "spell",
        "spell": result.lines,
        "fixed": result.fixed,
        "complete": result.complete,
    }


def parse(message: dict[str, Any]) -> dict[str, Any]:
    reply: dict[str, Any] = {"id": message["id"], "mode": "syntax"}
    source, _ = detect(message["text"], message.get("source", "auto"))
    if source != "en":
        reply["error"] = "La sintaxis solo analiza inglés por ahora"
        return reply
    try:
        reply["sentences"] = [as_dict(sentence) for sentence in analyze(message["text"])]
    except SyntaxUnavailableError as error:
        reply["error"] = str(error)
    return reply


def words(message: dict[str, Any], book: WordBook) -> dict[str, Any]:
    if message.get("mode") == "forget":
        book.forget(message.get("word"))
    return {"id": message["id"], "mode": "words", "words": book.top()}


def handle(
    message: dict[str, Any], translator: Translator, book: WordBook | None = None
) -> dict[str, Any]:
    if message.get("mode") == "spell":
        return check(message)
    if message.get("mode") == "syntax":
        return parse(message)
    if message.get("mode") in {"words", "forget"}:
        return words(message, book or WordBook())
    text = message["text"]
    source, target = detect(text, message.get("source", "auto"))
    reply: dict[str, Any] = {"id": message["id"], "from": source, "to": target}
    if source == "es" and message.get("spell"):
        result = correct(text, BUDGET_SECONDS)
        reply["spell"] = result.lines[:MAX_LINES]
        text = result.fixed
    try:
        reply["out"] = translator.translate(text, source, target)
    except (RuntimeError, ValueError, OSError) as error:
        reply["error"] = str(error)
    if message.get("define") and "out" in reply:
        senses = define(message["text"], source)
        if senses:
            reply["senses"] = senses
    if book is not None and message.get("track") and "out" in reply:
        seen = book.record(message["text"], reply["out"], source)
        if seen is not None:
            reply["seen"] = seen
    return reply


def serve(stdin: TextIO = sys.stdin, stdout: TextIO = sys.stdout) -> None:
    translator = Translator()
    book = WordBook()
    for line in stdin:
        if not line.strip():
            continue
        reply = handle(json.loads(line), translator, book)
        stdout.write(json.dumps(reply, ensure_ascii=False) + "\n")
        stdout.flush()
