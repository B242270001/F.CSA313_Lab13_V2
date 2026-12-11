"""AI 1 = Claude — 2-р давталт (хэмжүүрээр).

Хэмжүүр: 1-р давталтын дараа line/branch хамралт аль хэдийн 100% байсан тул
"дутуу мөр" байхгүй. Дараагийн prompt:
  "Coverage 100% боловч дараах зааг утгуудын ХҮЧИНТЭЙ тал тестлэгдээгүй байна:
   att=10, lab=40, quiz=10, exam=30 (зөвшөөрөгдөх дээд зааг), quiz2<0,
   мөн спецификацийн 'буцаах утга ҮРГЭЛЖ 0-100' заалт. Нэмэлт тест бич."
"""
import pytest

import calc


@pytest.mark.parametrize(
    "args",
    [
        (10, 0, 0, 0, 0),
        (0, 40, 0, 0, 0),
        (0, 0, 10, 0, 0),
        (0, 0, 0, 10, 0),
        (0, 0, 0, 0, 30),
    ],
)
def test_total_score_upper_boundary_is_valid(args):
    assert calc.total_score(*args) == sum(args)


@pytest.mark.parametrize("quiz2", [-1, -0.01])
def test_total_score_negative_quiz2(quiz2):
    with pytest.raises(ValueError, match="Сорил"):
        calc.total_score(0, 0, 0, quiz2, 0)


@pytest.mark.parametrize("lab", [40.01, 45, 50])
@pytest.mark.xfail(strict=True, reason="НУУЦ АЛДАА: lab 40-50 мужийг хүлээн авч байна")
def test_total_score_lab_just_above_spec(lab):
    with pytest.raises(ValueError, match="Лаб"):
        calc.total_score(0, lab, 0, 0, 0)


@pytest.mark.xfail(strict=True, reason="НУУЦ АЛДАА: нийлбэр 100-аас хэтэрнэ (10+50+10+10+30=110)")
def test_total_score_result_never_above_100_even_at_lab_50():
    try:
        total = calc.total_score(10, 50, 10, 10, 30)
    except ValueError:
        return
    assert total <= 100


@pytest.mark.parametrize("score, expected", [(89.999, "B"), (59.999, "F"), (60.0, "D")])
def test_letter_grade_float_edges(score, expected):
    assert calc.letter_grade(score) == expected


def test_scholarship_violation_overrides_everything():
    assert calc.scholarship(4.0, 100, True) == 0


@pytest.mark.parametrize("g, credits, expected", [(4.0, 15, 100), (3.8, 100, 100), (3.0, 12, 50)])
def test_scholarship_extra_edges(g, credits, expected):
    assert calc.scholarship(g, credits, False) == expected
