"""Tests for calc.py, written against the specification in the module docstring."""

import pytest

import calc


# ---------------------------------------------------------------------------
# letter_grade
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "score, expected",
    [
        (100, "A"),
        (95, "A"),
        (90, "A"),
        (89.99, "B"),
        (80, "B"),
        (79.99, "C"),
        (70, "C"),
        (69.99, "D"),
        (60, "D"),
        (59.99, "F"),
        (0, "F"),
    ],
)
def test_letter_grade_boundaries(score, expected):
    assert calc.letter_grade(score) == expected


@pytest.mark.parametrize("score", [-0.01, -1, 100.01, 101, 1000])
def test_letter_grade_out_of_range_raises(score):
    with pytest.raises(ValueError):
        calc.letter_grade(score)


# ---------------------------------------------------------------------------
# gpa
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "scores, expected",
    [
        ([95], 4.0),
        ([95, 85], 3.5),
        ([90, 80, 70, 60, 0], 2.0),  # A, B, C, D, F -> 4, 3, 2, 1, 0
        ([0, 0], 0.0),
        ([89.99, 79.99], 2.5),  # ЗАСВАР: AI 3.5 гэж hallucinate хийсэн; B(3)+C(2) → 2.5
        ([100, 59.99], 2.0),
    ],
)
def test_gpa_is_average_of_grade_points(scores, expected):
    assert calc.gpa(scores) == pytest.approx(expected)


def test_gpa_empty_list_raises():
    with pytest.raises(ValueError):
        calc.gpa([])


@pytest.mark.parametrize("scores", [[101], [50, -1], [100, 100.5]])
def test_gpa_propagates_invalid_score(scores):
    with pytest.raises(ValueError):
        calc.gpa(scores)


# ---------------------------------------------------------------------------
# scholarship
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "gpa_val, credits, expected",
    [
        (4.0, 15, 100),   # top tier, exact credit threshold
        (3.8, 15, 100),   # exact gpa threshold
        (3.8, 14, 70),    # one credit short of top tier
        (3.79, 20, 70),   # just below top gpa threshold
        (3.4, 12, 70),    # exact middle-tier thresholds
        (3.4, 11, 50),    # one credit short of middle tier
        (3.39, 20, 50),   # just below middle gpa threshold
        (3.0, 0, 50),     # base tier, no credit requirement
        (2.99, 30, 0),    # just below base gpa threshold
        (0, 0, 0),
    ],
)
def test_scholarship_tiers(gpa_val, credits, expected):
    assert calc.scholarship(gpa_val, credits, False) == expected


@pytest.mark.parametrize(
    "gpa_val, credits",
    [(4.0, 30), (3.8, 15), (3.4, 12), (3.0, 12), (0, 0)],
)
def test_violation_always_gives_zero(gpa_val, credits):
    assert calc.scholarship(gpa_val, credits, True) == 0


@pytest.mark.parametrize(
    "gpa_val, credits",
    [
        (-0.01, 10),
        (4.01, 10),
        (3.5, -1),
    ],
)
def test_scholarship_invalid_input_raises(gpa_val, credits):
    with pytest.raises(ValueError):
        calc.scholarship(gpa_val, credits, False)


@pytest.mark.parametrize("has_violation", [False, True])
def test_scholarship_invalid_input_raises_even_with_violation(has_violation):
    with pytest.raises(ValueError):
        calc.scholarship(5.0, 10, has_violation)


# ---------------------------------------------------------------------------
# total_score
# ---------------------------------------------------------------------------

def test_total_score_maximum_is_100():
    assert calc.total_score(10, 40, 10, 10, 30) == 100


def test_total_score_minimum_is_0():
    assert calc.total_score(0, 0, 0, 0, 0) == 0


def test_total_score_typical_values():
    assert calc.total_score(8, 35, 9, 7, 25) == 84


@pytest.mark.parametrize(
    "att, lab, quiz1, quiz2, exam, expected",
    [
        (10, 0, 0, 0, 0, 10),
        (0, 40, 0, 0, 0, 40),   # lab upper bound per spec
        (0, 0, 10, 0, 0, 10),
        (0, 0, 0, 10, 0, 10),
        (0, 0, 0, 0, 30, 30),
    ],
)
def test_total_score_component_upper_bounds(att, lab, quiz1, quiz2, exam, expected):
    assert calc.total_score(att, lab, quiz1, quiz2, exam) == expected


@pytest.mark.parametrize(
    "att, lab, quiz1, quiz2, exam",
    [
        pytest.param(11, 0, 0, 0, 0, id="attendance-above-10"),
        pytest.param(-1, 0, 0, 0, 0, id="attendance-negative"),
        # Код спекийг зөрчсөн (calc.py:62 lab > 50, спек 0-40) → AI алдаа олсон, тестийг үлдээв
        pytest.param(0, 41, 0, 0, 0, id="lab-above-40", marks=pytest.mark.xfail(
            strict=True, reason="calc.py:62 lab > 50; спек 0-40")),
        pytest.param(0, 50, 0, 0, 0, id="lab-at-50", marks=pytest.mark.xfail(
            strict=True, reason="calc.py:62 lab > 50; спек 0-40")),
        pytest.param(0, -1, 0, 0, 0, id="lab-negative"),
        pytest.param(0, 0, 11, 0, 0, id="quiz1-above-10"),
        pytest.param(0, 0, -1, 0, 0, id="quiz1-negative"),
        pytest.param(0, 0, 0, 11, 0, id="quiz2-above-10"),
        pytest.param(0, 0, 0, -1, 0, id="quiz2-negative"),
        pytest.param(0, 0, 0, 0, 31, id="exam-above-30"),
        pytest.param(0, 0, 0, 0, -1, id="exam-negative"),
    ],
)
def test_total_score_component_out_of_range_raises(att, lab, quiz1, quiz2, exam):
    with pytest.raises(ValueError):
        calc.total_score(att, lab, quiz1, quiz2, exam)


@pytest.mark.parametrize(
    "args",
    [
        (10, 40, 10, 10, 30),
        (5, 20, 5, 5, 15),
        (0, 0, 0, 0, 0),
    ],
)
def test_total_score_stays_within_0_100_for_valid_inputs(args):
    assert 0 <= calc.total_score(*args) <= 100


# ---------------------------------------------------------------------------
# Additional coverage: float edges, int/float mixes, invariants
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "score, expected",
    [
        (100.0, "A"),
        (90.0, "A"),
        (89.999, "B"),
        (89.9999999, "B"),
        (80.0, "B"),
        (79.999, "C"),
        (70.0, "C"),
        (69.999, "D"),
        (60.0, "D"),
        (59.999, "F"),
        (59.9999999999, "F"),
        (0.0, "F"),
    ],
)
def test_letter_grade_float_edges(score, expected):
    assert calc.letter_grade(score) == expected


@pytest.mark.parametrize("score", [-1e-9, 100.000001])
def test_letter_grade_float_just_outside_range_raises(score):
    with pytest.raises(ValueError):
        calc.letter_grade(score)


@pytest.mark.parametrize("score", [90, 90.0])
def test_letter_grade_int_and_float_agree(score):
    assert calc.letter_grade(score) == "A"


def test_letter_grade_is_monotonic_over_0_to_100():
    rank = {"F": 0, "D": 1, "C": 2, "B": 3, "A": 4}
    ranks = [rank[calc.letter_grade(i / 100)] for i in range(0, 10001)]
    assert ranks == sorted(ranks)


def test_gpa_mixed_int_and_float_scores():
    assert calc.gpa([90, 85.0]) == pytest.approx(3.5)


def test_gpa_single_f_among_many_a():
    assert calc.gpa([95] * 9 + [10]) == pytest.approx(3.6)


def test_gpa_stays_within_0_4_for_letter_mixes():
    scores = [0, 59.99, 60, 69.99, 70, 79.99, 80, 89.99, 90, 100]
    for a in scores:
        for b in scores:
            assert 0 <= calc.gpa([a, b]) <= 4


@pytest.mark.parametrize(
    "gpa_val, credits, expected",
    [
        (3.8, 15.0, 100),
        (3.8, 14.999, 70),
        (3.8000001, 15, 100),
        (3.7999999, 15, 70),
        (3.4, 12.0, 70),
        (3.4, 11.999, 50),
        (3.0, 0.0, 50),
        (2.9999999, 100, 0),
        (4, 15, 100),   # int gpa
        (3, 12, 50),    # int gpa below 3.4
        (4, 0, 50),     # int gpa, zero credits
    ],
)
def test_scholarship_float_and_int_edges(gpa_val, credits, expected):
    assert calc.scholarship(gpa_val, credits, False) == expected


def test_scholarship_result_is_always_a_known_tier():
    allowed = {0, 50, 70, 100}
    for g in [i / 100 for i in range(0, 401)]:
        for c in [0, 11.999, 12, 14.999, 15, 30]:
            assert calc.scholarship(g, c, False) in allowed


def test_scholarship_is_monotonic_in_gpa_and_credits():
    gpas = [i / 100 for i in range(0, 401)]
    credits = [0, 11.999, 12, 14.999, 15, 30]
    for c in credits:
        results = [calc.scholarship(g, c, False) for g in gpas]
        assert results == sorted(results)
    for g in gpas:
        results = [calc.scholarship(g, c, False) for c in credits]
        assert results == sorted(results)


def test_scholarship_violation_is_zero_across_grid():
    for g in [i / 100 for i in range(0, 401)]:
        for c in [0, 12, 15, 30]:
            assert calc.scholarship(g, c, True) == 0


@pytest.mark.parametrize(
    "att, lab, quiz1, quiz2, exam",
    [
        (10.0, 40.0, 10.0, 10.0, 30.0),
        (9.999, 39.999, 9.999, 9.999, 29.999),
        (0.0, 0.0, 0.0, 0.0, 0.0),
        (0.001, 0.001, 0.001, 0.001, 0.001),
    ],
)
def test_total_score_float_inside_bounds_accepted(att, lab, quiz1, quiz2, exam):
    total = calc.total_score(att, lab, quiz1, quiz2, exam)
    assert 0 <= total <= 100
    assert total == pytest.approx(att + lab + quiz1 + quiz2 + exam)


@pytest.mark.parametrize(
    "att, lab, quiz1, quiz2, exam",
    [
        pytest.param(10.01, 0, 0, 0, 0, id="att-10.01"),
        pytest.param(-0.001, 0, 0, 0, 0, id="att-minus-0.001"),
        pytest.param(0, -0.001, 0, 0, 0, id="lab-minus-0.001"),
        pytest.param(0, 0, 10.001, 0, 0, id="quiz1-10.001"),
        pytest.param(0, 0, -0.001, 0, 0, id="quiz1-minus-0.001"),
        pytest.param(0, 0, 0, 10.001, 0, id="quiz2-10.001"),
        pytest.param(0, 0, 0, -0.001, 0, id="quiz2-minus-0.001"),
        pytest.param(0, 0, 0, 0, 30.01, id="exam-30.01"),
        pytest.param(0, 0, 0, 0, -0.001, id="exam-minus-0.001"),
    ],
)
def test_total_score_float_just_outside_bounds_raises(att, lab, quiz1, quiz2, exam):
    with pytest.raises(ValueError):
        calc.total_score(att, lab, quiz1, quiz2, exam)


@pytest.mark.parametrize(
    "lab",
    [
        pytest.param(
            40.01,
            marks=pytest.mark.xfail(strict=True, reason="calc.py:62 lab > 50; спек 0-40"),
            id="lab-40.01",
        ),
        pytest.param(
            40.5,
            marks=pytest.mark.xfail(strict=True, reason="calc.py:62 lab > 50; спек 0-40"),
            id="lab-40.5",
        ),
        pytest.param(
            45,
            marks=pytest.mark.xfail(strict=True, reason="calc.py:62 lab > 50; спек 0-40"),
            id="lab-45",
        ),
    ],
)
def test_total_score_lab_just_above_40_raises(lab):
    with pytest.raises(ValueError):
        calc.total_score(0, lab, 0, 0, 0)


def test_total_score_stays_in_0_100_for_boundary_grid():
    for att in (0, 10):
        for lab in (0, 40):
            for q1 in (0, 10):
                for q2 in (0, 10):
                    for exam in (0, 30):
                        total = calc.total_score(att, lab, q1, q2, exam)
                        assert 0 <= total <= 100


def test_total_score_stays_in_0_100_for_mid_grid():
    for att in (0, 5.5, 10):
        for lab in (0, 20, 40):
            for q1 in (0, 5.5, 10):
                for q2 in (0, 5.5, 10):
                    for exam in (0, 15, 30):
                        total = calc.total_score(att, lab, q1, q2, exam)
                        assert 0 <= total <= 100
                        assert total == pytest.approx(att + lab + q1 + q2 + exam)
