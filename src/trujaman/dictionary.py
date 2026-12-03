import importlib
import shutil
import subprocess
import sys
import warnings
from functools import cache
from pathlib import Path
from typing import Any

from trujaman.paths import APP, data_home
from trujaman.words import normalize

ENGLISH = "oewn:2024"
SPANISH = "omw-es:1.4"
MAX_SENSES = 4
PER_POS = 2
MAX_WORDS = 3
POS = {"n": "noun", "v": "verb", "a": "adjective", "s": "adjective", "r": "adverb"}


def wordnet_dir() -> Path:
    return data_home() / APP / "wordnet"


@cache
def module() -> Any:
    wn = importlib.import_module("wn")
    wn.config.data_directory = wordnet_dir()
    return wn


def available() -> bool:
    if not (wordnet_dir() / "wn.db").is_file():
        return False
    try:
        wn = module()
    except ImportError:
        return False
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", wn.WnWarning)
        specifiers = {lexicon.specifier() for lexicon in wn.lexicons()}
    return specifiers >= {ENGLISH, SPANISH}


def install() -> None:
    try:
        importlib.import_module("wn")
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "wn>=1.1,<2"], check=True)
    wn = module()
    for specifier in (ENGLISH, SPANISH):
        wn.download(specifier)
    shutil.rmtree(wn.config.downloads_directory, ignore_errors=True)


@cache
def wordnets() -> tuple[Any, Any]:
    wn = module()
    morphy = importlib.import_module("wn.morphy")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", wn.WnWarning)
        english = wn.Wordnet(ENGLISH, lemmatizer=morphy.Morphy())
        return english, wn.Wordnet(SPANISH)


def sense(synset: Any, words: list[str]) -> dict[str, Any]:
    examples = synset.examples()
    return {
        "pos": POS.get(synset.pos, synset.pos),
        "definition": synset.definition() or "",
        "example": examples[0] if examples else "",
        "words": words[:MAX_WORDS],
    }


def lemmas(synsets: list[Any]) -> list[str]:
    seen: list[str] = []
    for synset in synsets:
        for lemma in synset.lemmas():
            if lemma not in seen:
                seen.append(lemma)
    return seen


def senses_of(word: str, source: str) -> list[dict[str, Any]]:
    english, spanish = wordnets()
    if source == "en":
        return [
            sense(synset, lemmas(synset.translate(lexicon=SPANISH)))
            for synset in english.synsets(word)
        ]
    found = []
    for synset in spanish.synsets(word):
        bridge = synset.translate(lexicon=ENGLISH)
        if bridge:
            found.append(sense(bridge[0], lemmas(bridge)))
    return found


def pick(senses: list[dict[str, Any]]) -> list[dict[str, Any]]:
    chosen: list[dict[str, Any]] = []
    per_pos: dict[str, int] = {}
    definitions: set[str] = set()
    for entry in senses:
        if not entry["definition"] or entry["definition"] in definitions:
            continue
        if per_pos.get(entry["pos"], 0) >= PER_POS:
            continue
        per_pos[entry["pos"]] = per_pos.get(entry["pos"], 0) + 1
        definitions.add(entry["definition"])
        chosen.append(entry)
        if len(chosen) == MAX_SENSES:
            break
    return chosen


def define(text: str, source: str) -> list[dict[str, Any]]:
    word = normalize(text)
    if word is None or source not in {"en", "es"} or not available():
        return []
    return pick(senses_of(word, source))
