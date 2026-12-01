import pytest

from trujaman.detect import detect


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("yo quiero hablar con la gente", ("es", "en")),
        ("The quick brown fox", ("en", "es")),
        ("¿Dónde está la biblioteca?", ("es", "en")),
        ("tengo ablar con la jente", ("es", "en")),
        ("yo quiero ablar", ("es", "en")),
        ("pull request merged", ("en", "es")),
        ("No problem", ("en", "es")),
        ("This is a test of the daemon with some words", ("en", "es")),
        ("She said that the meeting was cancelled", ("en", "es")),
        ("configuration file", ("en", "es")),
    ],
)
def test_auto_detection(text: str, expected: tuple[str, str]) -> None:
    assert detect(text) == expected


def test_forced_language_wins() -> None:
    assert detect("The quick brown fox", "es") == ("es", "en")
    assert detect("yo quiero hablar", "en") == ("en", "es")
