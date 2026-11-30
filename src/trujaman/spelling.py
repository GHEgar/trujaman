from dataclasses import dataclass
from functools import cache
from itertools import islice
from time import monotonic
from typing import NamedTuple

from spylls.hunspell import Dictionary

from trujaman.detect import WORD, speller
from trujaman.paths import package_data

MAX_LINES = 5
MAX_OPTIONS = 3
MIN_LENGTH = 3
MAX_LENGTH = 20
BUDGET_SECONDS = 1.0
LONG_BUDGET_SECONDS = 10.0


@dataclass(frozen=True)
class Fix:
    start: int
    end: int
    token: str
    options: tuple[str, ...]


class Correction(NamedTuple):
    lines: list[str]
    fixed: str
    complete: bool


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


def find_fixes(text: str, budget: float, limit: int | None = None) -> tuple[list[Fix], bool]:
    deadline = monotonic() + budget
    options_of: dict[str, tuple[str, ...]] = {}
    fixes: list[Fix] = []
    for index, match in enumerate(WORD.finditer(text)):
        token = match.group()
        word = token.lower()
        if not MIN_LENGTH <= len(token) <= MAX_LENGTH:
            continue
        if token[0].isupper() and index > 0 and not token.isupper():
            continue
        if word not in options_of:
            if hunspell().lookup(token):
                options_of[word] = ()
            elif monotonic() > deadline:
                return fixes, False
            else:
                options_of[word] = tuple(suggestions(word))
        if options_of[word]:
            fixes.append(Fix(match.start(), match.end(), token, options_of[word]))
        if limit and len({fix.token.lower() for fix in fixes}) >= limit:
            break
    return fixes, True


def unique(fixes: list[Fix]) -> list[Fix]:
    first: dict[str, Fix] = {}
    for fix in fixes:
        first.setdefault(fix.token.lower(), fix)
    return list(first.values())


def describe(fix: Fix) -> str:
    extra = f" ({', '.join(fix.options[1:])})" if len(fix.options) > 1 else ""
    return f"{fix.token} → {fix.options[0]}{extra}"


def replacement(token: str, option: str) -> str:
    if len(token) > 1 and token.isupper():
        return option.upper()
    return option[:1].upper() + option[1:] if token[0].isupper() else option


def apply_fixes(text: str, fixes: list[Fix]) -> str:
    parts: list[str] = []
    position = 0
    for fix in fixes:
        parts.append(text[position : fix.start])
        parts.append(replacement(fix.token, fix.options[0]))
        position = fix.end
    parts.append(text[position:])
    return "".join(parts)


def spelling(text: str) -> list[str]:
    fixes, _ = find_fixes(text, BUDGET_SECONDS, MAX_LINES)
    return [describe(fix) for fix in unique(fixes)][:MAX_LINES]


def correct(text: str) -> Correction:
    fixes, complete = find_fixes(text, LONG_BUDGET_SECONDS)
    return Correction([describe(fix) for fix in unique(fixes)], apply_fixes(text, fixes), complete)
