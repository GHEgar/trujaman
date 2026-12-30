import importlib
import subprocess
import sys
from dataclasses import asdict, dataclass, field
from functools import cache
from itertools import pairwise
from typing import Any

MODEL = "en_core_web_sm"
MAX_SENTENCES = 3

SUBJECT = {"nsubj", "nsubjpass", "csubj", "csubjpass", "expl"}
OBJECT = {"dobj", "pobj", "ccomp", "xcomp"}
COMPLEMENT = {"attr", "acomp", "oprd"}
ADVERBIAL = {"advmod", "npadvmod", "prep", "advcl", "agent", "pcomp"}
VERB_GROUP = {"aux", "auxpass", "neg", "prt"}
SKIP = {"punct", "cc", "mark"}

TIME = {
    "yesterday",
    "today",
    "tomorrow",
    "now",
    "then",
    "soon",
    "later",
    "ago",
    "tonight",
    "since",
    "until",
    "before",
    "after",
    "during",
    "already",
    "yet",
    "still",
    "recently",
    "early",
    "late",
    "every",
    "morning",
    "afternoon",
    "evening",
    "night",
    "noon",
    "midnight",
    "week",
    "month",
    "year",
    "monday",
    "tuesday",
    "wednesday",
    "thursday",
    "friday",
    "saturday",
    "sunday",
    "january",
    "february",
    "march",
    "april",
    "may",
    "june",
    "july",
    "august",
    "september",
    "october",
    "november",
    "december",
}
FREQUENCY = {
    "always",
    "usually",
    "often",
    "sometimes",
    "rarely",
    "never",
    "seldom",
    "frequently",
    "occasionally",
    "normally",
    "ever",
}
PLACE = {
    "here",
    "there",
    "everywhere",
    "home",
    "abroad",
    "outside",
    "inside",
    "upstairs",
    "downstairs",
    "at",
    "in",
    "on",
    "to",
    "from",
    "into",
    "near",
    "under",
    "behind",
    "across",
    "over",
    "onto",
}
MANNER = {"with", "by", "like", "well", "fast", "hard"}
FUTURE = {"will", "'ll", "shall"}


class SyntaxUnavailableError(RuntimeError):
    pass


@dataclass
class Part:
    text: str
    role: str
    start: int
    note: str = ""


@dataclass
class Sentence:
    text: str
    tense: str
    kind: str
    parts: list[Part] = field(default_factory=list)


@cache
def load() -> Any:
    try:
        spacy = importlib.import_module("spacy")
        return spacy.load(MODEL, disable=["ner", "lemmatizer"])
    except (ImportError, OSError) as error:
        raise SyntaxUnavailableError(
            "Falta el análisis: ejecuta «trujaman install --syntax»"
        ) from error


def available() -> bool:
    try:
        importlib.import_module(MODEL)
    except ImportError:
        return False
    return True


def install() -> None:
    if available():
        return
    try:
        importlib.import_module("spacy")
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "spacy>=3.8,<4"], check=True)
    subprocess.run([sys.executable, "-m", "spacy", "download", MODEL], check=True)


def span_text(token: Any) -> tuple[str, int]:
    doc = token.doc
    span = doc[token.left_edge.i : token.right_edge.i + 1]
    return span.text.strip(" .,;:!?"), token.left_edge.i


def adverbial(token: Any) -> str:
    words = {t.lower_ for t in token.subtree}
    head = token.lower_
    if head in FREQUENCY:
        return "Frequency"
    if head in TIME or words & TIME or any(t.like_num and t.dep_ == "pobj" for t in token.subtree):
        return "Time"
    if head in PLACE:
        return "Place"
    if head in MANNER or (token.pos_ == "ADV" and head.endswith("ly")):
        return "Manner"
    return "Complement"


def role(token: Any) -> str:
    if token.dep_ in SUBJECT:
        return "Subject"
    if token.dep_ in OBJECT:
        return "Object"
    if token.dep_ == "dative":
        return "Indirect object"
    if token.dep_ in COMPLEMENT:
        return "Complement"
    if token.dep_ in ADVERBIAL:
        return adverbial(token)
    return "Other"


def tense(root: Any, auxes: list[Any]) -> str:
    passive = any(a.dep_ == "auxpass" for a in auxes) or any(
        c.dep_ == "nsubjpass" for c in root.children
    )
    perfect = any(a.lower_ in {"have", "has", "had", "'ve", "'d"} and a.tag_ != "MD" for a in auxes)
    continuous = (root.tag_ == "VBG" and not passive) or any(a.lower_ == "being" for a in auxes)
    aspect = (
        "perfect continuous"
        if perfect and continuous
        else "perfect"
        if perfect
        else "continuous"
        if continuous
        else "simple"
    )
    voice = " passive" if passive else ""
    modal = next((a for a in auxes if a.tag_ == "MD"), None)
    if modal is not None:
        if modal.lower_ in FUTURE:
            return f"future {aspect}{voice}"
        if modal.lower_ == "would":
            return f"conditional {aspect}{voice}"
        return f"modal «{modal.lower_}» + verb{voice}"
    if root.tag_ == "VB" and not any(c.dep_ in SUBJECT for c in root.children):
        return "imperative"
    finite = auxes[0] if auxes else root
    time = "past" if finite.tag_ == "VBD" or "Past" in finite.morph.get("Tense") else "present"
    return f"{time} {aspect}{voice}"


def kind(root: Any, auxes: list[Any], text: str) -> str:
    subject = next((c for c in root.children if c.dep_ in SUBJECT), None)
    if text.rstrip().endswith("?") or (auxes and subject is not None and auxes[0].i < subject.i):
        return "question"
    if any(c.dep_ == "neg" for c in root.children):
        return "negative"
    return "statement"


def analyze_sentence(sent: Any) -> Sentence:
    root = sent.root
    auxes = sorted((c for c in root.children if c.dep_ in {"aux", "auxpass"}), key=lambda t: t.i)
    verbs = sorted([root, *(c for c in root.children if c.dep_ in VERB_GROUP)], key=lambda t: t.i)
    words = verbs[0].text
    for previous, current in pairwise(verbs):
        gap = previous.whitespace_ if current.i == previous.i + 1 else " … "
        words += gap + current.text
    name = tense(root, auxes)
    parts = [Part(words, "Verb", verbs[0].i, name)]
    for child in root.children:
        if child.dep_ in VERB_GROUP or child.dep_ in SKIP:
            continue
        text, start = span_text(child)
        if text:
            parts.append(Part(text, role(child), start))
    parts.sort(key=lambda part: part.start)
    return Sentence(sent.text.strip(), name, kind(root, auxes, sent.text), parts)


def analyze(text: str) -> list[Sentence]:
    doc = load()(text)
    return [analyze_sentence(sent) for sent in list(doc.sents)[:MAX_SENTENCES]]


def as_dict(sentence: Sentence) -> dict[str, Any]:
    data = asdict(sentence)
    for part in data["parts"]:
        part.pop("start")
    return data
