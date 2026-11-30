from functools import cache
from itertools import islice
from time import monotonic

from spylls.hunspell import Dictionary

from trujaman.detect import WORD, speller
from trujaman.paths import package_data

MAX_LINES = 5
MAX_OPTIONS = 3
MIN_LENGTH = 3
MAX_LENGTH = 20
BUDGET_SECONDS = 1.0


@cache
def hunspell() -> Dictionary:
    return Dictionary.from_files(str(package_data() / "dict" / "es"))


def suggestions(word: str) -> list[str]:
    frequent = speller("es")
    dictionary = hunspell()
    found = set(islice(dictionary.suggest(word), 8)) | (frequent.candidates(word) or set())
    valid = [candidate for candidate in found if dictionary.lookup(candidate)]
    frequency = frequent.word_frequency.dictionary
    return sorted(valid, key=lambda candidate: (-frequency.get(candidate, 0), candidate))[
        :MAX_OPTIONS
    ]


def spelling(text: str) -> list[str]:
    lines: list[str] = []
    seen: set[str] = set()
    deadline = monotonic() + BUDGET_SECONDS
    for index, token in enumerate(WORD.findall(text)):
        word = token.lower()
        if not MIN_LENGTH <= len(token) <= MAX_LENGTH or word in seen or hunspell().lookup(token):
            continue
        if token[0].isupper() and index > 0:
            continue
        seen.add(word)
        if monotonic() > deadline:
            break
        options = suggestions(word)
        if options:
            extra = f" ({', '.join(options[1:])})" if len(options) > 1 else ""
            lines.append(f"{token} → {options[0]}{extra}")
        if len(lines) >= MAX_LINES:
            break
    return lines
