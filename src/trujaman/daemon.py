import json
import sys
from typing import Any, TextIO

from trujaman.detect import detect
from trujaman.engine import Translator
from trujaman.spelling import BUDGET_SECONDS, MAX_LINES, correct
from trujaman.syntax import SyntaxUnavailableError, analyze, as_dict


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


def handle(message: dict[str, Any], translator: Translator) -> dict[str, Any]:
    if message.get("mode") == "spell":
        return check(message)
    if message.get("mode") == "syntax":
        return parse(message)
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
    return reply


def serve(stdin: TextIO = sys.stdin, stdout: TextIO = sys.stdout) -> None:
    translator = Translator()
    for line in stdin:
        if not line.strip():
            continue
        reply = handle(json.loads(line), translator)
        stdout.write(json.dumps(reply, ensure_ascii=False) + "\n")
        stdout.flush()
