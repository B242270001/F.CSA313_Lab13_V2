#  This file was automatically generated using Pynguin.

import pytest
import sys
import calc

calc_ = sys.modules["calc"]


def test_0():
    var_0 = calc_.gpa(scores=[2, False])
    assert var_0 == pytest.approx(0.0, abs=0.01, rel=0.01)
    var_1 = calc_.scholarship(gpa_val=var_0, credits=var_0, has_violation=var_0)
    assert var_1 == 0
    with pytest.raises(ValueError):
        calc_.gpa(scores=set())


def test_1():
    var_6 = calc_.gpa(scores=[60])
    assert var_6 == pytest.approx(1.0, abs=0.01, rel=0.01)


def test_2():
    with pytest.raises(ValueError):
        calc_.total_score(att=3.4, lab=60, quiz1=None, quiz2=None, exam=3)


def test_3():
    var_23 = calc_.letter_grade(score=70)
    assert var_23 == "C"


def test_4():
    with pytest.raises(ValueError):
        calc_.letter_grade(score=1387)


def test_5():
    var_0 = calc_.gpa(scores=[2, False])
    assert var_0 == pytest.approx(0.0, abs=0.01, rel=0.01)
    var_1 = calc_.scholarship(gpa_val=var_0, credits=True, has_violation=var_0)
    assert var_1 == 0
    with pytest.raises(ValueError):
        calc_.letter_grade(score=-290)


def test_6():
    var_5 = calc_.letter_grade(score=23)
    assert var_5 == "F"


def test_7():
    var_1 = object
    with pytest.raises(ValueError):
        calc_.total_score(att=-1252, lab=1927.65, quiz1=var_1, quiz2={}, exam=var_1)


def test_8():
    var_78 = calc_.scholarship(gpa_val=3.4, credits=254.2, has_violation=())
    assert var_78 == 70


def test_9():
    var_0 = calc_.scholarship
    with pytest.raises(ValueError):
        calc_.scholarship(gpa_val=60, credits=var_0, has_violation=var_0)


def test_10():
    with pytest.raises(ValueError):
        calc_.scholarship(gpa_val=-1918, credits=3.0, has_violation=-3376.69)


def test_11():
    var_78 = calc_.scholarship(gpa_val=3.4, credits=254.2, has_violation=())
    assert var_78 == 70
    with pytest.raises(ValueError):
        calc_.total_score(
            att=var_78,
            lab=hash,
            quiz1=var_78,
            quiz2=lambda *args, **kwargs: False,
            exam=var_78,
        )


def test_12():
    var_23 = calc_.letter_grade(score=80)
    assert var_23 == "B"


def test_13():
    var_0 = calc_.gpa(scores=[2, False])
    assert var_0 == pytest.approx(0.0, abs=0.01, rel=0.01)
    var_1 = calc_.scholarship(gpa_val=var_0, credits=var_0, has_violation=var_0)
    assert var_1 == 0


@pytest.mark.xfail(strict=True)
def test_14():
    var_78 = calc_.scholarship(
        gpa_val=3.0,
        credits=False,
        has_violation={"A": False, "Оноо 0-100 хооронд байх ёстой: ": -4729},
    )
    assert var_78 == 0
    calc_.total_score(
        att=True, lab=var_78, quiz1=var_78, quiz2=var_78, exam=(False, 1, 409.62)
    )


def test_15():
    var_0 = calc_.gpa(scores=b"_")
    assert var_0 == pytest.approx(4.0, abs=0.01, rel=0.01)


def test_16():
    var_0 = calc_.gpa(scores={False, True, True})
    assert var_0 == pytest.approx(0.0, abs=0.01, rel=0.01)
    with pytest.raises(ValueError):
        calc_.scholarship(gpa_val=var_0, credits=-48, has_violation=calc_.total_score)


def test_17():
    var_0 = calc_.gpa(scores=[2, False])
    assert var_0 == pytest.approx(0.0, abs=0.01, rel=0.01)
    var_1 = calc_.scholarship(gpa_val=var_0, credits=var_0, has_violation=var_0)
    assert var_1 == 0
    var_74 = tuple
    with pytest.raises(ValueError):
        calc_.total_score(att=var_0, lab=-1345, quiz1=var_74, quiz2=var_74, exam=set())


def test_18():
    var_0 = calc_.gpa(scores=[2, False])
    assert var_0 == pytest.approx(0.0, abs=0.01, rel=0.01)
    var_78 = calc_.total_score(
        att=var_0, lab=var_0, quiz1=var_0, quiz2=var_0, exam=var_0
    )
    assert var_78 == pytest.approx(0.0, abs=0.01, rel=0.01)


def test_19():
    var_0 = calc_.gpa(scores=[2, False])
    assert var_0 == pytest.approx(0.0, abs=0.01, rel=0.01)
    with pytest.raises(ValueError):
        calc_.total_score(att=var_0, lab=False, quiz1=var_0, quiz2=968, exam=var_0)


@pytest.mark.xfail(strict=True)
def test_20():
    var_0 = calc_.gpa(scores=[2, False])
    assert var_0 == pytest.approx(0.0, abs=0.01, rel=0.01)
    var_79 = calc_.scholarship(gpa_val=3.4, credits=var_0, has_violation=set())
    assert var_79 == 50
    var_81 = lambda *args, **kwargs: ""
    calc_.total_score(att=var_0, lab=var_81, quiz1=var_81, quiz2=var_81, exam=2)


def test_21():
    var_0 = calc_.gpa(scores=[2, False])
    assert var_0 == pytest.approx(0.0, abs=0.01, rel=0.01)
    with pytest.raises(ValueError):
        calc_.total_score(att=var_0, lab=var_0, quiz1=var_0, quiz2=var_0, exam=50)


def test_22():
    var_0 = calc_.gpa(scores=[2, False])
    assert var_0 == pytest.approx(0.0, abs=0.01, rel=0.01)
    with pytest.raises(ValueError):
        calc_.total_score(att=var_0, lab=var_0, quiz1=var_0, quiz2=var_0, exam=-1610)


def test_23():
    var_0 = False
    with pytest.raises(ValueError):
        calc_.total_score(att=var_0, lab=var_0, quiz1=3179.74, quiz2={}, exam=var_0)


def test_24():
    var_78 = calc_.scholarship(gpa_val=1, credits=76.58, has_violation={})
    assert var_78 == 0
    with pytest.raises(ValueError):
        calc_.total_score(att=var_78, lab=True, quiz1=-985, quiz2=var_78, exam=var_78)
