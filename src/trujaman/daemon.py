import json
import sys
from typing import Any, TextIO

from trujaman.detect import detect
from trujaman.engine import Translator
from trujaman.spelling import spelling


def handle(message: dict[str, Any], translator: Translator) -> dict[str, Any]:
    source, target = detect(message["text"], message.get("source", "auto"))
    reply: dict[str, Any] = {"id": message["id"], "from": source, "to": target}
    try:
        reply["out"] = translator.translate(message["text"], source, target)
    except (RuntimeError, ValueError, OSError) as error:
        reply["error"] = str(error)
    if source == "es" and message.get("spell"):
        reply["spell"] = spelling(message["text"])
    return reply


def serve(stdin: TextIO = sys.stdin, stdout: TextIO = sys.stdout) -> None:
    translator = Translator()
    for line in stdin:
        if not line.strip():
            continue
        reply = handle(json.loads(line), translator)
        stdout.write(json.dumps(reply, ensure_ascii=False) + "\n")
        stdout.flush()
