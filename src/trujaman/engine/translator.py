import json
from dataclasses import dataclass
from pathlib import Path

import ctranslate2

from trujaman.engine.models import ModelMissingError, pair_dir
from trujaman.engine.sentences import split_sentences
from trujaman.engine.tokenizers import Tokenizer, load_tokenizer

BEAM_SIZE = 4
LENGTH_PENALTY = 0.2
BATCH_TOKENS = 1024


@dataclass
class Pair:
    translator: ctranslate2.Translator
    tokenizer: Tokenizer
    target_prefix: str


def load_pair(source: str, target: str) -> Pair:
    folder = pair_dir(source, target)
    if not (folder / "model" / "model.bin").is_file():
        raise ModelMissingError(f"model {source} -> {target} is not installed")
    metadata = json.loads((folder / "metadata.json").read_text(encoding="utf-8"))
    return Pair(
        ctranslate2.Translator(str(folder / "model"), device="cpu", compute_type="auto"),
        load_tokenizer(folder, source, target),
        str(metadata.get("target_prefix", "")),
    )


class Translator:
    def __init__(self) -> None:
        self._pairs: dict[tuple[str, str], Pair] = {}

    def translate(self, text: str, source: str, target: str) -> str:
        pair = self._pairs.get((source, target))
        if pair is None:
            pair = self._pairs[(source, target)] = load_pair(source, target)
        return "\n".join(self._line(line, pair) for line in text.split("\n"))

    def _line(self, line: str, pair: Pair) -> str:
        sentences = split_sentences(line)
        if not sentences:
            return ""
        tokenized = [pair.tokenizer.encode(sentence) for sentence in sentences]
        prefix = [[pair.target_prefix]] * len(tokenized) if pair.target_prefix else None
        results = pair.translator.translate_batch(
            tokenized,
            target_prefix=prefix,
            replace_unknowns=True,
            max_batch_size=BATCH_TOKENS,
            batch_type="tokens",
            beam_size=BEAM_SIZE,
            length_penalty=LENGTH_PENALTY,
        )
        return " ".join(self._clean(pair, result.hypotheses[0]) for result in results)

    @staticmethod
    def _clean(pair: Pair, tokens: list[str]) -> str:
        text = pair.tokenizer.decode(tokens)
        if pair.target_prefix and text.startswith(pair.target_prefix):
            text = text[len(pair.target_prefix) :]
        return text.strip()


def models_present(root: Path) -> bool:
    return root.is_dir() and any(root.iterdir())
