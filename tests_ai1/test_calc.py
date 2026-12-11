"""Pytest tests for calc.py, written from the docstring specification."""
import pytest

import calc


# ---------- letter_grade ----------

@pytest.mark.parametrize(
    "score, expected",
    [
        (100, "A"), (90, "A"), (95.5, "A"),
        (89.99, "B"), (80, "B"),
        (79.99, "C"), (70, "C"),
        (69.99, "D"), (60, "D"),
        (59.99, "F"), (0, "F"), (30, "F"),
    ],
)
def test_letter_grade_boundaries(score, expected):
    assert calc.letter_grade(score) == expected


@pytest.mark.parametrize("score", [-0.01, -1, 100.01, 101, 1000])
def test_letter_grade_out_of_range(score):
    with pytest.raises(ValueError):
        calc.letter_grade(score)


# ---------- gpa ----------

@pytest.mark.parametrize(
    "scores, expected",
    [
        ([95], 4.0),
        ([85], 3.0),
        ([75], 2.0),
        ([65], 1.0),
        ([10], 0.0),
        ([90, 80, 70, 60, 50], 2.0),
        ([100, 0], 2.0),
        ([90, 90, 80], pytest.approx(11 / 3)),
    ],
)
def test_gpa_values(scores, expected):
    assert calc.gpa(scores) == expected


@pytest.mark.parametrize("empty", [[], ()])
def test_gpa_empty_raises(empty):
    with pytest.raises(ValueError):
        calc.gpa(empty)


@pytest.mark.parametrize("bad", [[-1], [101], [90, 120]])
def test_gpa_invalid_score_raises(bad):
    with pytest.raises(ValueError):
        calc.gpa(bad)


# ---------- scholarship ----------

@pytest.mark.parametrize(
    "g, c, expected",
    [
        (3.8, 15, 100), (4.0, 20, 100),
        (3.8, 14, 70),            # credits just below 100% tier
        (3.79, 15, 70),           # gpa just below 100% tier
        (3.4, 12, 70), (3.7, 12, 70),
        (3.4, 11, 50),            # credits below 70% tier
        (3.39, 12, 50),
        (3.0, 0, 50), (3.0, 30, 50),
        (2.99, 20, 0), (0, 0, 0),
    ],
)
def test_scholarship_tiers(g, c, expected):
    assert calc.scholarship(g, c, False) == expected


@pytest.mark.parametrize("g, c", [(4.0, 20), (3.5, 12), (3.0, 5), (1.0, 1)])
def test_scholarship_violation_is_zero(g, c):
    assert calc.scholarship(g, c, True) == 0


@pytest.mark.parametrize(
    "g, c",
    [(-0.01, 10), (4.01, 10), (5, 10), (3.5, -1)],
)
@pytest.mark.parametrize("violation", [False, True])
def test_scholarship_invalid_input(g, c, violation):
    with pytest.raises(ValueError):
        calc.scholarship(g, c, violation)


# ---------- total_score ----------

def test_total_score_sum():
    assert calc.total_score(8, 30, 7, 9, 25) == 79


def test_total_score_min_and_max():
    assert calc.total_score(0, 0, 0, 0, 0) == 0
    assert calc.total_score(10, 40, 10, 10, 30) == 100


@pytest.mark.parametrize(
    "args",
    [
        (-1, 20, 5, 5, 15),     # att below
        (11, 20, 5, 5, 15),     # att above
        (5, -1, 5, 5, 15),      # lab below
        # Код спекийг зөрчсөн (calc.py:62 lab > 50, спек 0-40) → AI алдаа олсон, тестийг үлдээв
        pytest.param((5, 41, 5, 5, 15), marks=pytest.mark.xfail(
            strict=True, reason="calc.py:62 lab > 50; спек 0-40")),   # lab above (spec max 40)
        pytest.param((5, 50, 5, 5, 15), marks=pytest.mark.xfail(
            strict=True, reason="calc.py:62 lab > 50; спек 0-40")),   # lab well above spec
        (5, 20, -1, 5, 15),     # quiz1 below
        (5, 20, 11, 5, 15),     # quiz1 above
        (5, 20, 5, -1, 15),     # quiz2 below
        (5, 20, 5, 11, 15),     # quiz2 above
        (5, 20, 5, 5, -1),      # exam below
        (5, 20, 5, 5, 31),      # exam above
    ],
)
def test_total_score_out_of_range(args):
    with pytest.raises(ValueError):
        calc.total_score(*args)


@pytest.mark.parametrize(
    "args",
    [(10, 40, 10, 10, 30), (0, 0, 0, 0, 0), (10, 0, 0, 0, 0), (0, 40, 0, 0, 0),
     (0, 0, 10, 10, 0), (0, 0, 0, 0, 30)],
)
def test_total_score_always_within_0_100(args):
    assert 0 <= calc.total_score(*args) <= 100


# ---------- Iteration 2: float boundaries, mixed types, per-component edges ----------

import itertools


@pytest.mark.parametrize(
    "score, expected",
    [
        (89.999, "B"), (90.0, "A"), (89.9999999, "B"), (90.0000001, "A"),
        (79.999, "C"), (80.0, "B"), (69.999, "D"), (70.0, "C"),
        (59.999, "F"), (60.0, "D"), (0.0, "F"), (100.0, "A"),
        (True, "F"),  # bool is an int subclass: 1 -> F
    ],
)
def test_letter_grade_float_and_mixed_boundaries(score, expected):
    assert calc.letter_grade(score) == expected


@pytest.mark.parametrize("score", [-1e-9, 100.0000001, float("inf"), float("-inf")])
def test_letter_grade_float_out_of_range(score):
    with pytest.raises(ValueError):
        calc.letter_grade(score)


def test_letter_grade_returns_str_for_int_and_float_equal_values():
    assert calc.letter_grade(90) == calc.letter_grade(90.0) == "A"
    assert calc.letter_grade(60) == calc.letter_grade(60.0) == "D"


@pytest.mark.parametrize(
    "scores, expected",
    [
        ([89.999, 90.0], 3.5),
        ([90, 89.99], 3.5),
        ([59.99, 60], 0.5),
        ([100, 80.0, 70, 60.0, 0], 2.0),
        ((90, 80), 3.5),                      # tuple input
        ([90.0], 4.0),
    ],
)
def test_gpa_mixed_int_float(scores, expected):
    assert calc.gpa(scores) == pytest.approx(expected)


def test_gpa_range_is_0_to_4():
    for combo in itertools.product([0, 59.99, 60, 70, 80, 90, 100], repeat=2):
        assert 0 <= calc.gpa(list(combo)) <= 4


@pytest.mark.parametrize(
    "g, c, expected",
    [
        (3.7999999, 15, 70), (3.8000001, 15, 100),
        (3.3999999, 12, 50), (3.4000001, 12, 70),
        (2.9999999, 15, 0), (3.0000001, 0, 50),
        (3.8, 14.999, 70), (3.8, 15.0, 100),
        (3.4, 11.999, 50), (3.4, 12.0, 70),
        (4, 15, 100), (3, 0, 50),            # ints
        (0.0, 0.0, 0), (4.0, 0, 50),
    ],
)
def test_scholarship_float_and_mixed_boundaries(g, c, expected):
    assert calc.scholarship(g, c, False) == expected


@pytest.mark.parametrize("g, c", [(-1e-9, 0), (4.0000001, 0), (0, -1e-9)])
def test_scholarship_float_invalid(g, c):
    with pytest.raises(ValueError):
        calc.scholarship(g, c, False)


_LIMITS = {"att": 10, "lab": 40, "quiz1": 10, "quiz2": 10, "exam": 30}
_BASE = {"att": 5, "lab": 20, "quiz1": 5, "quiz2": 5, "exam": 15}
_LAB_BUG = pytest.mark.xfail(strict=True, reason="calc.py:62 lab > 50; спек 0-40")


def _args(name, value):
    d = dict(_BASE)
    d[name] = value
    return tuple(d[k] for k in _LIMITS)


def _edge_cases(inside):
    for name, hi in _LIMITS.items():
        values = [0, 0.0, hi, float(hi), hi - 0.001, 0.001] if inside else \
                 [-0.001, -1, hi + 0.001, hi + 1]
        for v in values:
            marks = []
            if not inside and name == "lab" and v > hi:
                marks = [_LAB_BUG]
            yield pytest.param(name, v, marks=marks, id=f"{name}={v}")


@pytest.mark.parametrize("name, value", list(_edge_cases(inside=True)))
def test_total_score_component_inside_edges_accepted(name, value):
    result = calc.total_score(*_args(name, value))
    assert result == pytest.approx(sum(_BASE.values()) - _BASE[name] + value)
    assert 0 <= result <= 100


@pytest.mark.parametrize("name, value", list(_edge_cases(inside=False)))
def test_total_score_component_outside_edges_rejected(name, value):
    with pytest.raises(ValueError):
        calc.total_score(*_args(name, value))


def _invariant_cases():
    grid = {k: [0, hi, hi + 1] for k, hi in _LIMITS.items()}
    for combo in itertools.product(*grid.values()):
        in_range = all(0 <= v <= hi for v, hi in zip(combo, _LIMITS.values()))
        # ЗАСВАР (оюутан): AI xfail-ийг зөвхөн sum > 100 үед тавьсан нь буруу —
        # lab=41, бусад нь мужид бол нийлбэрээс үл хамааран код ValueError өгөхгүй (calc.py:62).
        lab_bug = combo[1] == 41 and \
            all(0 <= v <= hi for v, hi in zip(combo, _LIMITS.values()) if hi != 40)
        yield pytest.param(combo, marks=[_LAB_BUG] if lab_bug else [], id=str(combo))


@pytest.mark.parametrize("combo", list(_invariant_cases()))
def test_total_score_invariant_all_boundary_combinations(combo):
    """Per spec: out-of-range input raises; otherwise result is within 0..100."""
    in_range = all(0 <= v <= hi for v, hi in zip(combo, _LIMITS.values()))
    if in_range:
        assert 0 <= calc.total_score(*combo) <= 100
    else:
        with pytest.raises(ValueError):
            calc.total_score(*combo)
