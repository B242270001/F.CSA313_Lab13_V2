# AI 2 = GPT-6 — 2-р давталт. Эх код: prompts/ai2-original-iter2.py
# Засвар: 1-р хэсгийг ЗАССАН (доор тайлбартай).
import pytest
import calc


# ============================================================
# 1. TOTAL_SCORE: RESULT MUST ALWAYS BE 0-100
#    Lab = 40-50 үед бусад оноонууд дээд хязгаарт байх
# ============================================================

@pytest.mark.parametrize(
    "lab",
    [40] + [pytest.param(v, marks=pytest.mark.xfail(
        strict=True, reason="НУУЦ АЛДАА: lab 40-50 хүлээн авч нийлбэр 100-аас хэтэрнэ"))
        for v in (40.01, 41, 45, 50)],  # ЗАССАН
)
def test_total_score_never_exceeds_100_with_maximum_other_scores(lab):
    # ЗАССАН: GPT-6 ValueError-ийг тооцоогүй — засагдсан кодод lab>40 нь ValueError өгөх
    # тул тест ERROR болох байсан. Спец ёсоор ValueError бол инвариант зөрчигдөөгүй.
    try:
        result = calc.total_score(
            att=10, lab=lab, quiz1=10, quiz2=10, exam=30,
        )
    except ValueError:
        return
    assert 0 <= result <= 100


# ============================================================
# 2. SCHOLARSHIP: TRUTHY / FALSY VALUES
#    has_violation accepts different truthy/falsy values
# ============================================================

@pytest.mark.parametrize(
    "violation, expected",
    [
        (True, 0),
        (False, 100),
        (1, 0),
        (0, 100),
        ("yes", 0),
        ("", 100),
        (None, 100),
    ],
)
def test_scholarship_truthy_falsy_violation(violation, expected):
    result = calc.scholarship(
        gpa_val=4.0,
        credits=20,
        has_violation=violation,
    )

    assert result == expected


# ============================================================
# 3. GPA: METAMORPHIC TESTS
#    Order should not affect GPA
# ============================================================

@pytest.mark.parametrize(
    "scores",
    [
        [95, 85, 75, 65, 55],
        [90, 90, 80, 70, 60],
        [100, 50, 80, 90],
        [60, 70, 80, 90, 100],
    ],
)
def test_gpa_independent_of_order(scores):
    original_gpa = calc.gpa(scores)
    reversed_gpa = calc.gpa(list(reversed(scores)))
    sorted_gpa = calc.gpa(sorted(scores))

    assert original_gpa == pytest.approx(reversed_gpa)
    assert original_gpa == pytest.approx(sorted_gpa)


# ============================================================
# 4. GPA: DUPLICATING THE LIST SHOULD NOT CHANGE GPA
# ============================================================

@pytest.mark.parametrize(
    "scores",
    [
        [95, 85, 75, 65, 55],
        [90, 90, 80],
        [100, 50, 80, 90],
        [60, 70, 80, 90, 100],
    ],
)
def test_gpa_unchanged_when_list_is_duplicated(scores):
    original_gpa = calc.gpa(scores)
    duplicated_scores = scores + scores

    duplicated_gpa = calc.gpa(duplicated_scores)

    assert original_gpa == pytest.approx(duplicated_gpa)


# ============================================================
# 5. SCHOLARSHIP: GPA MAXIMUM BOUNDARY AND LARGE CREDITS
# ============================================================

@pytest.mark.parametrize(
    "gpa_val, credits, expected",
    [
        (4.0, 15, 100),
        (4.0, 20, 100),
        (4.0, 100, 100),
        (4.0, 1000, 100),
        (4.0, 1000000, 100),
        (3.99, 1000000, 100),
    ],
)
def test_scholarship_maximum_gpa_and_large_credits(
    gpa_val, credits, expected
):
    assert calc.scholarship(
        gpa_val,
        credits,
        False,
    ) == expected


# ============================================================
# 6. SCHOLARSHIP: MAXIMUM GPA WITH VIOLATION
#    Violation must override scholarship eligibility
# ============================================================

@pytest.mark.parametrize(
    "credits",
    [15, 20, 100, 1000, 1000000],
)
def test_scholarship_maximum_gpa_with_violation(credits):
    assert calc.scholarship(
        gpa_val=4.0,
        credits=credits,
        has_violation=True,
    ) == 0
