#  This file was automatically generated using Pynguin.

import pytest
import sys
import calc

calc_ = sys.modules["calc"]


def test_0():
    var_4 = calc_.letter_grade(score=15)
    assert var_4 == "F"


def test_1():
    with pytest.raises(ValueError):
        calc_.gpa(scores={-1099.96})


def test_2():
    with pytest.raises(ValueError):
        calc_.gpa(scores=0)


def test_3():
    var_15 = calc_.gpa(scores={3, False})
    assert var_15 == pytest.approx(0.0, abs=0.01, rel=0.01)
    var_26 = calc_.scholarship(gpa_val=var_15, credits=var_15, has_violation=var_15)
    assert var_26 == 0


def test_4():
    with pytest.raises(ValueError):
        calc_.letter_grade(score=1122.57)


@pytest.mark.xfail(strict=True)
def test_5():
    calc_.total_score(
        att=True, lab=1, quiz1=None, quiz2=True, exam=complex(3291.495375, -449.8908314)
    )


def test_6():
    var_15 = calc_.gpa(scores={3, False})
    assert var_15 == pytest.approx(0.0, abs=0.01, rel=0.01)
    var_24 = calc_.scholarship(
        gpa_val=var_15, credits=var_15, has_violation=b"\xd37\xaeF@\x0e\x04\xe0G\xfd?"
    )
    assert var_24 == 0


def test_7():
    var_4 = calc_.letter_grade(score=True)
    assert var_4 == "F"
    with pytest.raises(ValueError):
        calc_.total_score(
            att=251.14, lab=(1,), quiz1="oX\x0bnu", quiz2=None, exam=2265.11
        )


def test_8():
    var_21 = int
    with pytest.raises(ValueError):
        calc_.scholarship(gpa_val=1275.94, credits=[-503.87, 100], has_violation=var_21)


def test_9():
    var_10 = object
    with pytest.raises(ValueError):
        calc_.total_score(att=False, lab=1996, quiz1=[], quiz2=var_10, exam=repr)


def test_10():
    with pytest.raises(ValueError):
        calc_.scholarship(
            gpa_val=-2447.38,
            credits=complex(-510.0, 320.0972),
            has_violation=lambda *args, **kwargs: [True],
        )


def test_11():
    with pytest.raises(ValueError):
        calc_.total_score(
            att=-470, lab=(), quiz1=repr, quiz2=list, exam="P;(/oH5V*Y6]r{\r./Q"
        )


@pytest.mark.xfail(strict=True)
def test_12():
    calc_.gpa(scores=[100, "Дүнгүй голч бодох боломжгүйAБуруу оролт", -328.03])


def test_13():
    with pytest.raises(ValueError):
        calc_.gpa(scores=b"U\x04j\xabya\xccB\xbc\xb9\x92Pf\xba\xf7Q\x90=")


def test_14():
    with pytest.raises(ValueError):
        calc_.total_score(att=False, lab=True, quiz1=15, quiz2=tuple, exam=-1498)


def test_15():
    var_15 = calc_.gpa(scores={3, False})
    assert var_15 == pytest.approx(0.0, abs=0.01, rel=0.01)
    var_24 = calc_.scholarship(
        gpa_val=var_15, credits=var_15, has_violation=b"\xd37\xaeF@\x0e\x04\xe0G\xfd?"
    )
    assert var_24 == 0
    with pytest.raises(ValueError):
        calc_.scholarship(gpa_val=var_24, credits=-2994.26, has_violation=var_24)


def test_16():
    with pytest.raises(ValueError):
        calc_.gpa(scores=[62, 2222])


def test_17():
    with pytest.raises(ValueError):
        calc_.gpa(scores=b"H\xa4\x1bZy\xb8N-\xf7\x81\xa19\xb1\x1b\n\x844f")


def test_18():
    with pytest.raises(ValueError):
        calc_.total_score(att=False, lab=False, quiz1=-2037.38, quiz2=set(), exam=-1)


def test_19():
    with pytest.raises(ValueError):
        calc_.total_score(
            att=False,
            lab=-1974.41,
            quiz1=(False,),
            quiz2=None,
            exam=complex(3256.609, 2581.0),
        )


@pytest.mark.xfail(strict=True)
def test_20():
    var_15 = calc_.gpa(scores={3, False})
    assert var_15 == pytest.approx(0.0, abs=0.01, rel=0.01)
    calc_.total_score(
        att=False, lab=var_15, quiz1=var_15, quiz2={"B": -2811}, exam={"aw", -2691}
    )
