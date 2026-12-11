"""AI 1 = Claude (Opus 5.5, Claude Code) — 1-р давталт (эхний prompt-ын хариу).

Prompt: "Энэ Python модульд орчин үеийн pytest тестүүд бич: зааг утгууд, алдааны замууд,
parametrize ашигла. Спецификаци нь docstring-д бий."
"""
import pytest

import calc


# ---------------------------------------------------------------- letter_grade
@pytest.mark.parametrize(
    "score, expected",
    [
        (100, "A"), (90, "A"), (89.99, "B"), (80, "B"), (79.99, "C"),
        (70, "C"), (69.99, "D"), (60, "D"), (59.99, "F"), (0, "F"),
    ],
)
def test_letter_grade_boundaries(score, expected):
    assert calc.letter_grade(score) == expected


@pytest.mark.parametrize("score", [-0.01, -1, 100.01, 101, 1000])
def test_letter_grade_out_of_range(score):
    with pytest.raises(ValueError, match="0-100"):
        calc.letter_grade(score)


# ХАССАН: test_letter_grade_rejects_string — "95" (str)-д ValueError гэж AI зохиосон.
# Спецификацид str оролтын тухай заалт байхгүй, бодит зан төлөв нь TypeError (hallucination).


# ------------------------------------------------------------------------- gpa
@pytest.mark.parametrize(
    "scores, expected",
    [
        ([95], 4.0),
        ([95, 85], 3.5),
        ([95, 85, 75, 65, 55], 2.0),
        ([50, 40], 0.0),
    ],
)
def test_gpa_values(scores, expected):
    assert calc.gpa(scores) == pytest.approx(expected)


def test_gpa_empty_list_raises():
    with pytest.raises(ValueError):
        calc.gpa([])


def test_gpa_invalid_score_propagates():
    with pytest.raises(ValueError):
        calc.gpa([95, 120])


# ЗАССАН: AI "2 оронтой тоймлоно" гэж зохиож `== 3.33` гэж бичсэн. Спецификацид тоймлол алга.
def test_gpa_not_rounded():
    assert calc.gpa([95, 85, 85]) == pytest.approx(10 / 3)


# ----------------------------------------------------------------- scholarship
@pytest.mark.parametrize(
    "g, credits, violation, expected",
    [
        (4.0, 20, True, 0),
        (3.8, 15, False, 100),
        (3.79, 15, False, 70),
        (3.8, 14, False, 70),
        (3.4, 12, False, 70),
        (3.39, 12, False, 50),
        (3.4, 11, False, 50),
        (3.0, 0, False, 50),
        (2.99, 30, False, 0),
        (0, 0, False, 0),
    ],
)
def test_scholarship_tiers(g, credits, violation, expected):
    assert calc.scholarship(g, credits, violation) == expected


@pytest.mark.parametrize("g, credits", [(-0.1, 10), (4.1, 10), (3.5, -1)])
def test_scholarship_invalid_input(g, credits):
    with pytest.raises(ValueError, match="Буруу оролт"):
        calc.scholarship(g, credits, False)


# ----------------------------------------------------------------- total_score
@pytest.mark.parametrize(
    "args, expected",
    [
        ((0, 0, 0, 0, 0), 0),
        ((10, 40, 10, 10, 30), 100),
        ((5, 20, 5, 5, 15), 50),
    ],
)
def test_total_score_valid(args, expected):
    assert calc.total_score(*args) == expected


@pytest.mark.parametrize(
    "args, msg",
    [
        ((-1, 0, 0, 0, 0), "Ирц"),
        ((11, 0, 0, 0, 0), "Ирц"),
        ((0, -1, 0, 0, 0), "Лаб"),
        pytest.param((0, 41, 0, 0, 0), "Лаб", marks=pytest.mark.xfail(
            strict=True, reason="НУУЦ АЛДАА: calc.py `lab > 50` гэж шалгаж байна, спец 0-40")),
        ((0, 0, -1, 0, 0), "Сорил"),
        ((0, 0, 11, 0, 0), "Сорил"),
        ((0, 0, 0, 11, 0), "Сорил"),
        ((0, 0, 0, 0, -1), "Шалгалт"),
        ((0, 0, 0, 0, 31), "Шалгалт"),
    ],
)
def test_total_score_out_of_range(args, msg):
    with pytest.raises(ValueError, match=msg):
        calc.total_score(*args)


def test_total_score_never_exceeds_100():
    assert calc.total_score(10, 40, 10, 10, 30) <= 100
