"""Лаб 13, Хэсэг B — Hypothesis шинж чанарт суурилсан тестүүд.

Шинж чанарын төрлүүд (Лекц 13-ын каталог):
  [ГО]  гаралтын олонлог       — test_letter_grade_in_valid_set, test_scholarship_output_set
  [МИ]  муж / инвариант        — test_gpa_in_range_and_is_mean, test_total_score_range_and_sum
  [МОН] монотон                — test_letter_grade_monotone, test_scholarship_monotone_in_gpa
  [МЕТ] метаморф               — test_gpa_permutation_and_duplication, test_total_score_metamorphic_increase
  [АГ]  алдааны гэрээ          — test_letter_grade_error_contract, test_scholarship_error_contract,
                                  test_total_score_error_contract_per_field
"""
from hypothesis import example, given, strategies as st
import pytest

import calc

GRADES = {"A", "B", "C", "D", "F"}
RANK = {"F": 0, "D": 1, "C": 2, "B": 3, "A": 4}
POINTS = {"A": 4, "B": 3, "C": 2, "D": 1, "F": 0}

# Спецификацийн мужууд (calc.py-гийн толгойн тайлбар = oracle)
SPEC = {"att": (0, 10), "lab": (0, 40), "quiz1": (0, 10), "quiz2": (0, 10), "exam": (0, 30)}
FIELDS = list(SPEC)


def num(lo, hi):
    """lo..hi мужид бүхэл эсвэл бутархай тоо."""
    return st.one_of(st.integers(lo, hi), st.floats(lo, hi, allow_nan=False))


scores = num(0, 100)
valid_fields = st.fixed_dictionaries({f: num(*SPEC[f]) for f in FIELDS})
# Мужаас гадуурх хазайлт: жижиг (заагийн ойр) болон том утгууд хоёуланг нь хамарна
offsets = st.one_of(st.integers(1, 1000), st.floats(1e-6, 1000, allow_nan=False))


# --- letter_grade -------------------------------------------------------------

@given(score=st.floats(min_value=0, max_value=100, allow_nan=False))
def test_letter_grade_in_valid_set(score):  # [ГО]
    assert calc.letter_grade(score) in GRADES


@given(a=scores, b=scores)
def test_letter_grade_monotone(a, b):  # [МОН]
    lo, hi = sorted((a, b))
    assert RANK[calc.letter_grade(lo)] <= RANK[calc.letter_grade(hi)]


@given(side=st.sampled_from(["low", "high"]), off=offsets)
def test_letter_grade_error_contract(side, off):  # [АГ]
    score = -off if side == "low" else 100 + off
    with pytest.raises(ValueError):
        calc.letter_grade(score)


# --- gpa ----------------------------------------------------------------------

@given(st.lists(scores, min_size=1, max_size=30))
def test_gpa_in_range_and_is_mean(xs):  # [МИ]
    g = calc.gpa(xs)
    assert 0 <= g <= 4
    assert g == pytest.approx(sum(POINTS[calc.letter_grade(x)] for x in xs) / len(xs))


@given(xs=st.lists(scores, min_size=1, max_size=30), data=st.data())
def test_gpa_permutation_and_duplication(xs, data):  # [МЕТ]
    shuffled = data.draw(st.permutations(xs))
    assert calc.gpa(shuffled) == pytest.approx(calc.gpa(xs))
    assert calc.gpa(xs + xs) == pytest.approx(calc.gpa(xs))


def test_gpa_empty_raises():  # [АГ]
    with pytest.raises(ValueError):
        calc.gpa([])


# --- scholarship --------------------------------------------------------------

gpas = st.floats(0, 4, allow_nan=False)
credits = st.integers(0, 40)


@given(g=gpas, c=credits, v=st.booleans())
def test_scholarship_output_set(g, c, v):  # [ГО]
    r = calc.scholarship(g, c, v)
    assert r in {0, 50, 70, 100}
    if v:
        assert r == 0


@given(g1=gpas, g2=gpas, c=credits)
def test_scholarship_monotone_in_gpa(g1, g2, c):  # [МОН]
    lo, hi = sorted((g1, g2))
    assert calc.scholarship(lo, c, False) <= calc.scholarship(hi, c, False)


@given(
    case=st.one_of(
        st.tuples(st.floats(-1000, 0, exclude_max=True), credits),        # gpa < 0
        st.tuples(st.floats(4, 1000, exclude_min=True), credits),         # gpa > 4
        st.tuples(gpas, st.integers(-1000, -1)),                          # credits < 0
    ),
    v=st.booleans(),
)
def test_scholarship_error_contract(case, v):  # [АГ]
    g, c = case
    with pytest.raises(ValueError):
        calc.scholarship(g, c, v)


# --- total_score --------------------------------------------------------------

@given(vals=valid_fields)
def test_total_score_range_and_sum(vals):  # [МИ]
    t = calc.total_score(**vals)
    assert 0 <= t <= 100
    assert t == pytest.approx(sum(vals.values()))


@given(vals=valid_fields, field=st.sampled_from(FIELDS), data=st.data())
def test_total_score_metamorphic_increase(vals, field, data):  # [МЕТ]
    lo, hi = SPEC[field]
    bigger = data.draw(num(lo, hi).filter(lambda x: x >= vals[field]))
    t1 = calc.total_score(**vals)
    t2 = calc.total_score(**{**vals, field: bigger})
    assert t2 - t1 == pytest.approx(bigger - vals[field])


@pytest.mark.parametrize("field", [
    pytest.param(f, marks=pytest.mark.xfail(
        strict=True,
        reason="calc.py:62 lab > 50 гэж шалгадаг; спек 0-40 → lab=41 ValueError өгөхгүй, нийт 100-аас давна",
    )) if f == "lab" else f
    for f in FIELDS
])
@given(vals=valid_fields, side=st.sampled_from(["low", "high"]), off=offsets)
# Hypothesis-ийн хумисан сөрөг жишээг тогтоов (.hypothesis/ нь gitignore-д тул clone дээр дахин олдохгүй байж болно)
@example(vals={"att": 0, "lab": 0, "quiz1": 0, "quiz2": 0, "exam": 0}, side="high", off=1)
def test_total_score_error_contract_per_field(field, vals, side, off):  # [АГ]
    """НЭГ талбарыг спекийн мужаас гадуур (доод ЭСВЭЛ дээд), бусдыг мужид нь."""
    lo, hi = SPEC[field]
    bad = lo - off if side == "low" else hi + off
    with pytest.raises(ValueError):
        calc.total_score(**{**vals, field: bad})
