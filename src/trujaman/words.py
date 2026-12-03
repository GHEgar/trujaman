import json
import os
import re
import tempfile
from datetime import date
from pathlib import Path
from typing import Any

from trujaman.paths import APP, data_home

MAX_WORDS = 3
MAX_CHARS = 40
WORD = re.compile(rf"^[\w'’-]+(?: [\w'’-]+){{0,{MAX_WORDS - 1}}}$")
EDGES = ' \t\n.,;:!?¡¿"“”()[]{}«»'


def words_path() -> Path:
    return data_home() / APP / "words.json"


def normalize(text: str) -> str | None:
    clean = " ".join(text.split()).strip(EDGES).lower()
    if not clean or len(clean) > MAX_CHARS or any(ch.isdigit() for ch in clean):
        return None
    return clean if WORD.match(clean) else None


class WordBook:
    def __init__(self, path: Path | None = None) -> None:
        self.path = path or words_path()
        self.entries: dict[str, dict[str, Any]] = self._load()

    def _load(self) -> dict[str, dict[str, Any]]:
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}
        return data if isinstance(data, dict) else {}

    def _save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        handle, name = tempfile.mkstemp(dir=self.path.parent, prefix=".words-")
        with os.fdopen(handle, "w", encoding="utf-8") as file:
            json.dump(self.entries, file, ensure_ascii=False, indent=1, sort_keys=True)
        os.replace(name, self.path)

    def record(self, text: str, out: str, source: str) -> int | None:
        word = normalize(text)
        if word is None:
            return None
        today = date.today().isoformat()
        entry = self.entries.get(word) or {"count": 0, "first": today}
        entry.update(
            count=int(entry["count"]) + 1, out=out.strip(EDGES).lower(), source=source, last=today
        )
        self.entries[word] = entry
        self._save()
        return int(entry["count"])

    def top(self, limit: int = 15) -> list[dict[str, Any]]:
        ranked = sorted(
            self.entries.items(),
            key=lambda item: (item[1]["count"], item[1]["last"]),
            reverse=True,
        )
        return [
            {"word": word, "out": entry["out"], "count": entry["count"]}
            for word, entry in ranked[:limit]
        ]

    def forget(self, word: str | None = None) -> None:
        if word is None:
            self.entries.clear()
        else:
            self.entries.pop(word, None)
        self._save()
