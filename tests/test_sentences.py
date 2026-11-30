from trujaman.engine.sentences import split_sentences


def test_splits_on_terminal_punctuation_before_a_capital() -> None:
    assert split_sentences("It was fast. Really! Why?") == ["It was fast.", "Really!", "Why?"]


def test_keeps_lowercase_continuations_together() -> None:
    assert split_sentences("See e.g. the docs") == ["See e.g. the docs"]


def test_spanish_inverted_marks_start_a_sentence() -> None:
    assert split_sentences("Hola. ¿Cómo estás?") == ["Hola.", "¿Cómo estás?"]


def test_blank_line_gives_nothing() -> None:
    assert split_sentences("   ") == []


def test_titles_do_not_end_a_sentence() -> None:
    assert split_sentences("Dr. Smith arrived. He sat down.") == [
        "Dr. Smith arrived.",
        "He sat down.",
    ]
    assert split_sentences("La Sra. L\u00f3pez lleg\u00f3. Se sent\u00f3.") == [
        "La Sra. L\u00f3pez lleg\u00f3.",
        "Se sent\u00f3.",
    ]
