import re

BOUNDARY = re.compile(r"(?<=[.!?…])\s+(?=[A-ZÁÉÍÓÚÑÜ¿¡\"“«(\d])")
TITLES = {"dr", "dra", "mr", "mrs", "ms", "sr", "sra", "srta", "lic", "ing", "prof", "st"}


def ends_with_title(sentence: str) -> bool:
    words = sentence.rstrip(".").split()
    return sentence.endswith(".") and bool(words) and words[-1].lower() in TITLES


def split_sentences(line: str) -> list[str]:
    sentences: list[str] = []
    for part in BOUNDARY.split(line.strip()):
        if not part:
            continue
        if sentences and ends_with_title(sentences[-1]):
            sentences[-1] = f"{sentences[-1]} {part}"
        else:
            sentences.append(part)
    return sentences
