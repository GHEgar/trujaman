import re

from trujaman.lexicon import WORD, hunspell, speller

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
ACCENTS = re.compile(r"[áéíóúñ¿¡]")


def words_of(text: str) -> list[str]:
    return [word.lower() for word in WORD.findall(text)]


def known_ratio(words: list[str], language: str) -> float:
    if not words:
        return 0.0
    if language == "es":
        return float(sum(bool(hunspell().lookup(word)) for word in words)) / len(words)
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
