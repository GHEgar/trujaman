from pathlib import Path
from typing import Protocol

import sentencepiece
from sacremoses import MosesDetokenizer, MosesPunctNormalizer, MosesTokenizer
from subword_nmt.apply_bpe import BPE


class Tokenizer(Protocol):
    def encode(self, sentence: str) -> list[str]: ...

    def decode(self, tokens: list[str]) -> str: ...


class SentencePieceTokenizer:
    def __init__(self, model_file: Path) -> None:
        self._processor = sentencepiece.SentencePieceProcessor(model_file=str(model_file))

    def encode(self, sentence: str) -> list[str]:
        return list(self._processor.encode(sentence, out_type=str))

    def decode(self, tokens: list[str]) -> str:
        return str(self._processor.decode_pieces(tokens)).replace("▁", " ")


class BpeTokenizer:
    def __init__(self, model_file: Path, source: str, target: str) -> None:
        self._normalizer = MosesPunctNormalizer(source)
        self._tokenizer = MosesTokenizer(source)
        self._detokenizer = MosesDetokenizer(target)
        with model_file.open(encoding="utf-8") as handle:
            self._bpe = BPE(handle)

    def encode(self, sentence: str) -> list[str]:
        words = self._tokenizer.tokenize(self._normalizer.normalize(sentence))
        return list(self._bpe.segment_tokens(words))

    def decode(self, tokens: list[str]) -> str:
        words = " ".join(tokens).replace("@@ ", "").split(" ")
        return str(self._detokenizer.detokenize(words))


def load_tokenizer(folder: Path, source: str, target: str) -> Tokenizer:
    if (folder / "sentencepiece.model").is_file():
        return SentencePieceTokenizer(folder / "sentencepiece.model")
    if (folder / "bpe.model").is_file():
        return BpeTokenizer(folder / "bpe.model", source, target)
    raise FileNotFoundError(f"no tokenizer model in {folder}")
