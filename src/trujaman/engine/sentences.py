import re

BOUNDARY = re.compile(r"(?<=[.!?…])\s+(?=[A-ZÁÉÍÓÚÑÜ¿¡\"“«(\d])")


def split_sentences(line: str) -> list[str]:
    return [part for part in BOUNDARY.split(line.strip()) if part]
