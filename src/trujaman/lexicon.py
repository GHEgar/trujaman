import re
from functools import cache

from spellchecker import SpellChecker
from spylls.hunspell import Dictionary

from trujaman.paths import package_data

WORD = re.compile(r"[^\W\d_]+")


@cache
def speller(language: str) -> SpellChecker:
    return SpellChecker(language=language)


@cache
def hunspell() -> Dictionary:
    return Dictionary.from_files(str(package_data() / "dict" / "es"))
