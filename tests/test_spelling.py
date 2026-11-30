from collections.abc import Callable

import pytest

from trujaman.spelling import correct, spelling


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


def recorder(calls: list[str]) -> Callable[[str], list[str]]:
    def record(word: str) -> list[str]:
        calls.append(word)
        return []

    return record


def test_work_stops_when_the_time_budget_runs_out(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[str] = []
    ticks = iter(range(1000))
    monkeypatch.setattr("trujaman.spelling.suggestions", recorder(calls))
    monkeypatch.setattr("trujaman.spelling.monotonic", lambda: next(ticks) * 0.4)
    text = " ".join(f"qx{chr(97 + i)}zv{chr(97 + j)}k" for i in range(6) for j in range(6))
    spelling(text)
    assert 1 <= len(calls) <= 3


def test_very_long_words_are_skipped(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[str] = []
    monkeypatch.setattr("trujaman.spelling.suggestions", recorder(calls))
    spelling("q" * 25)
    assert calls == []


def test_correct_applies_every_fix_and_keeps_the_rest() -> None:
    result = correct("Yo quiero ablar con la jente. La jente es buena.\nOtra linea")
    assert result.fixed == "Yo quiero hablar con la gente. La gente es buena.\nOtra linea"
    assert result.complete
    assert len(result.lines) == 2


def test_correct_keeps_the_case_of_the_original() -> None:
    assert correct("Ablar y ABLAR").fixed == "Hablar y HABLAR"


def test_correct_reports_when_the_budget_ran_out(monkeypatch: pytest.MonkeyPatch) -> None:
    ticks = iter(range(1000))
    monkeypatch.setattr("trujaman.spelling.monotonic", lambda: next(ticks) * 6.0)
    result = correct("ablar jente kasa mundoo")
    assert not result.complete


def test_correct_leaves_valid_text_alone() -> None:
    text = "Yo quiero hablar con la gente."
    result = correct(text)
    assert result.fixed == text
    assert result.lines == []
