from trujaman.spelling import spelling


def test_valid_spanish_has_no_findings() -> None:
    assert spelling("yo quiero hablar con la gente de mi casa") == []


def test_typos_get_a_best_guess_first() -> None:
    lines = spelling("yo quiero ablar con la jente")
    assert any(line.startswith("ablar → hablar") for line in lines)
    assert any(line.startswith("jente → gente") for line in lines)


def test_capitalized_names_after_the_first_word_are_skipped() -> None:
    assert spelling("hablo con Zxqvbn ahora") == []


def test_each_word_is_reported_once() -> None:
    assert len(spelling("ablar ablar ablar")) == 1
