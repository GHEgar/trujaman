import re
from functools import cache

from spellchecker import SpellChecker

SPANISH_WORDS = {
    "el",
    "la",
    "los",
    "las",
    "de",
    "del",
    "que",
    "y",
    "en",
    "un",
    "una",
    "es",
    "por",
    "con",
    "para",
    "se",
    "no",
    "su",
    "al",
    "lo",
    "como",
    "más",
}
WORD = re.compile(r"[^\W\d_]+")
ACCENTS = re.compile(r"[áéíóúñ¿¡]")


@cache
def speller(language: str) -> SpellChecker:
    return SpellChecker(language=language)


def words_of(text: str) -> list[str]:
    return [word.lower() for word in WORD.findall(text)]


def known_ratio(words: list[str], language: str) -> float:
    if not words:
        return 0.0
    return len(speller(language).known(words)) / len(words)


def detect(text: str, forced: str = "auto") -> tuple[str, str]:
    if forced == "es":
        return "es", "en"
    if forced == "en":
        return "en", "es"
    words = words_of(text)
    accents = 0.5 if ACCENTS.search(text.lower()) else 0.0
    stop = sum(word in SPANISH_WORDS for word in words) / len(words) if words else 0.0
    spanish = known_ratio(words, "es") + accents + stop
    english = known_ratio(words, "en")
    return ("es", "en") if spanish > english else ("en", "es")
