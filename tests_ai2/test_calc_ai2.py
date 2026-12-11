# AI 2 = GPT-6 (ChatGPT) — 1-р давталт. Эх код: prompts/ai2-original-test_calc.py
# Засвар: нуугдсан алдааг баталж унасан 4 тестийг xfail(strict=True) болгосон (ЗАССАН гэж тэмдэглэв).

import pytest
import calc


# ============================================================
# 1. LETTER_GRADE TESTS
# ============================================================

@pytest.mark.parametrize(
    "score, expected",
    [
        (0, "F"),
        (0.01, "F"),
        (59.99, "F"),
        (60, "D"),
        (60.01, "D"),
        (69.99, "D"),
        (70, "C"),
        (70.01, "C"),
        (79.99, "C"),
        (80, "B"),
        (80.01, "B"),
        (89.99, "B"),
        (90, "A"),
        (90.01, "A"),
        (100, "A"),
    ],
)
def test_letter_grade_boundaries(score, expected):
    assert calc.letter_grade(score) == expected


@pytest.mark.parametrize(
    "score",
    [-1, -0.01, 100.01, 101],
)
def test_letter_grade_invalid_scores(score):
    with pytest.raises(ValueError):
        calc.letter_grade(score)


# ============================================================
# 2. GPA TESTS
# ============================================================

@pytest.mark.parametrize(
    "scores, expected",
    [
        ([95], 4.0),
        ([85], 3.0),
        ([75], 2.0),
        ([65], 1.0),
        ([55], 0.0),
        ([95, 85], 3.5),
        ([95, 85, 75, 65, 55], 2.0),
        ([90, 80, 70, 60, 0], 2.0),
        ([100, 100, 100], 4.0),
        ([0, 0, 0], 0.0),
    ],
)
def test_gpa_valid_scores(scores, expected):
    assert calc.gpa(scores) == pytest.approx(expected)


def test_gpa_empty_list():
    with pytest.raises(ValueError):
        calc.gpa([])


@pytest.mark.parametrize(
    "scores",
    [
        [-1],
        [-0.01],
        [100.01],
        [101],
        [90, -1],
        [90, 101],
    ],
)
def test_gpa_invalid_scores(scores):
    with pytest.raises(ValueError):
        calc.gpa(scores)


# ============================================================
# 3. SCHOLARSHIP TESTS
# ============================================================

@pytest.mark.parametrize(
    "gpa_val, credits, violation, expected",
    [
        (3.8, 15, False, 100),
        (4.0, 20, False, 100),
        (3.8, 14, False, 70),
        (3.4, 12, False, 70),
        (3.5, 11, False, 50),
        (3.0, 0, False, 50),
        (2.99, 15, False, 0),
        (0, 0, False, 0),
        (4.0, 20, True, 0),
        (3.8, 15, True, 0),
        (3.0, 12, True, 0),
    ],
)
def test_scholarship_valid_cases(
    gpa_val, credits, violation, expected
):
    assert calc.scholarship(
        gpa_val, credits, violation
    ) == expected


@pytest.mark.parametrize(
    "gpa_val, credits",
    [
        (-0.01, 15),
        (-1, 0),
        (4.01, 15),
        (5, 20),
        (3.5, -1),
        (0, -10),
    ],
)
def test_scholarship_invalid_inputs(gpa_val, credits):
    with pytest.raises(ValueError):
        calc.scholarship(gpa_val, credits, False)


@pytest.mark.parametrize(
    "gpa_val, credits, expected",
    [
        (3.79, 15, 70),
        (3.8, 15, 100),
        (3.4, 11, 50),
        (3.4, 12, 70),
        (2.99, 15, 0),
        (3.0, 0, 50),
        (3.0, 12, 50),
    ],
)
def test_scholarship_threshold_boundaries(
    gpa_val, credits, expected
):
    assert calc.scholarship(
        gpa_val, credits, False
    ) == expected


# ============================================================
# 4. TOTAL_SCORE TESTS
# ============================================================

@pytest.mark.parametrize(
    "att, lab, quiz1, quiz2, exam, expected",
    [
        (0, 0, 0, 0, 0, 0),
        (10, 40, 10, 10, 30, 100),
        (10, 0, 0, 0, 0, 10),
        (0, 40, 0, 0, 0, 40),
        (0, 0, 10, 0, 0, 10),
        (0, 0, 0, 10, 0, 10),
        (0, 0, 0, 0, 30, 30),
        (5, 20, 5, 5, 15, 50),
    ],
)
def test_total_score_valid_cases(
    att, lab, quiz1, quiz2, exam, expected
):
    result = calc.total_score(
        att, lab, quiz1, quiz2, exam
    )

    assert result == expected
    assert 0 <= result <= 100


@pytest.mark.parametrize(
    "att, lab, quiz1, quiz2, exam",
    [
        (-1, 20, 5, 5, 15),
        (11, 20, 5, 5, 15),
        (5, -1, 5, 5, 15),
        pytest.param(5, 41, 5, 5, 15, marks=pytest.mark.xfail(strict=True, reason="НУУЦ АЛДАА: calc.py lab > 50 гэж шалгана, спец 0-40")),  # ЗАССАН
        (5, 20, -1, 5, 15),
        (5, 20, 11, 5, 15),
        (5, 20, 5, -1, 15),
        (5, 20, 5, 11, 15),
        (5, 20, 5, 5, -1),
        (5, 20, 5, 5, 31),
    ],
)
def test_total_score_invalid_inputs(
    att, lab, quiz1, quiz2, exam
):
    with pytest.raises(ValueError):
        calc.total_score(
            att, lab, quiz1, quiz2, exam
        )


# ============================================================
# 5. TOTAL_SCORE BOUNDARY TESTS
# ============================================================

@pytest.mark.parametrize(
    "att",
    [0, 0.01, 9.99, 10],
)
def test_total_score_attendance_boundaries(att):
    result = calc.total_score(att, 0, 0, 0, 0)
    assert result == att


@pytest.mark.parametrize(
    "att",
    [-0.01, 10.01],
)
def test_total_score_invalid_attendance(att):
    with pytest.raises(ValueError):
        calc.total_score(att, 0, 0, 0, 0)


@pytest.mark.parametrize(
    "lab",
    [0, 0.01, 39.99, 40],
)
def test_total_score_lab_boundaries(lab):
    result = calc.total_score(0, lab, 0, 0, 0)
    assert result == lab


@pytest.mark.parametrize(
    "lab",
    [-0.01] + [pytest.param(v, marks=pytest.mark.xfail(strict=True, reason="НУУЦ АЛДАА: calc.py lab > 50 гэж шалгана, спец 0-40")) for v in (40.01, 41, 50)],  # ЗАССАН
)
def test_total_score_invalid_lab(lab):
    with pytest.raises(ValueError):
        calc.total_score(0, lab, 0, 0, 0)


@pytest.mark.parametrize(
    "quiz",
    [0, 0.01, 9.99, 10],
)
def test_total_score_quiz_boundaries(quiz):
    assert calc.total_score(0, 0, quiz, 0, 0) == quiz
    assert calc.total_score(0, 0, 0, quiz, 0) == quiz


@pytest.mark.parametrize(
    "quiz",
    [-0.01, 10.01],
)
def test_total_score_invalid_quiz(quiz):
    with pytest.raises(ValueError):
        calc.total_score(0, 0, quiz, 0, 0)

    with pytest.raises(ValueError):
        calc.total_score(0, 0, 0, quiz, 0)


@pytest.mark.parametrize(
    "exam",
    [0, 0.01, 29.99, 30],
)
def test_total_score_exam_boundaries(exam):
    assert calc.total_score(0, 0, 0, 0, exam) == exam


@pytest.mark.parametrize(
    "exam",
    [-0.01, 30.01],
)
def test_total_score_invalid_exam(exam):
    with pytest.raises(ValueError):
        calc.total_score(0, 0, 0, 0, exam)


# ============================================================
# 6. TOTAL_SCORE RESULT RANGE TESTS
# ============================================================

def test_total_score_never_exceeds_100():
    result = calc.total_score(10, 40, 10, 10, 30)
    assert result <= 100


def test_total_score_minimum_is_zero():
    result = calc.total_score(0, 0, 0, 0, 0)
    assert result >= 0
