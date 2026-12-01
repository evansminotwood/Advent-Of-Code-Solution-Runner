import math

import pytest

from aoc_runner import complexity

LINES = 8000
DATA = "\n".join(str(i) for i in range(LINES))


def fake_timer(f):
    """Replace real timing with an exact cost model: time = 1e-6 * f(n), n = line count."""
    return lambda func, arg: 1e-6 * f(len(arg.splitlines()))


@pytest.mark.parametrize(
    ("label", "cost"),
    [
        ("O(1)", lambda n: 1),
        ("O(log n)", lambda n: math.log(n + 1)),
        ("O(n)", lambda n: n),
        ("O(n log n)", lambda n: n * math.log(n + 1)),
        ("O(n²)", lambda n: n**2),
        ("O(n³)", lambda n: n**3),
    ],
)
def test_identifies_each_model(monkeypatch, label, cost):
    monkeypatch.setattr(complexity, "time_call", fake_timer(cost))
    _, got = complexity.estimate_empirical_complexity(None, DATA, full_time=0.0)
    assert got == label


def test_tells_n_from_n_log_n_with_noise(monkeypatch):
    # ±3% deterministic jitter should not flip O(n log n) to O(n).
    jitter = iter([1.03, 0.97, 1.02, 0.98])
    monkeypatch.setattr(
        complexity, "time_call", lambda func, arg: 1e-7 * (n := len(arg.splitlines())) * math.log(n + 1) * next(jitter)
    )
    _, got = complexity.estimate_empirical_complexity(None, DATA, full_time=0.0)
    assert got == "O(n log n)"


def test_exponent_matches_power_law(monkeypatch):
    monkeypatch.setattr(complexity, "time_call", fake_timer(lambda n: n**2))
    exponent, _ = complexity.estimate_empirical_complexity(None, DATA, full_time=0.0)
    assert exponent == pytest.approx(2.0)


def test_super_cubic_reports_exponent(monkeypatch):
    monkeypatch.setattr(complexity, "time_call", fake_timer(lambda n: n**5))
    exponent, label = complexity.estimate_empirical_complexity(None, DATA, full_time=0.0)
    assert exponent == pytest.approx(5.0)
    assert label == "O(n^5.0) or worse"


def test_slow_solution_reuses_full_run(monkeypatch):
    sizes = []
    monkeypatch.setattr(complexity, "time_call", lambda func, arg: sizes.append(len(arg.splitlines())) or 1e-3)
    complexity.estimate_empirical_complexity(None, DATA, full_time=complexity.TIME_BUDGET)
    assert LINES not in sizes  # the full input is not re-run
    assert len(sizes) == len(complexity.SCALES) - 1


def test_skips_sizes_where_solution_fails(monkeypatch):
    def timer(func, arg):
        n = len(arg.splitlines())
        if n < LINES * 0.2:
            raise ValueError("solution needs more input")
        return 1e-6 * n

    monkeypatch.setattr(complexity, "time_call", timer)
    _, label = complexity.estimate_empirical_complexity(None, DATA, full_time=0.0)
    assert label == "O(n)"  # three sizes remain, enough to fit


def test_too_few_sizes_is_na(monkeypatch):
    monkeypatch.setattr(complexity, "time_call", fake_timer(lambda n: n))
    assert complexity.estimate_empirical_complexity(None, "a\nb", full_time=0.0) == (None, "N/A")


def test_solution_that_always_fails_is_na():
    def broken(data):
        raise ValueError

    assert complexity.estimate_empirical_complexity(broken, DATA, full_time=0.0) == (None, "N/A")


def test_real_timings_separate_linear_from_quadratic():
    """End to end with real timings; wide margins keep it stable on CI runners."""
    data = "\n".join(str(i) for i in range(2000))

    def linear(d):
        return sum(int(x) for x in d.splitlines())

    def quadratic(d):
        xs = d.splitlines()
        return sum(1 for a in xs for b in xs if a < b)

    lin_exp, _ = complexity.estimate_empirical_complexity(linear, data, full_time=0.0)
    quad_exp, quad_label = complexity.estimate_empirical_complexity(quadratic, data, full_time=0.0)
    assert lin_exp < 1.5
    assert quad_exp > 1.6
    assert quad_label == "O(n²)"


def test_time_call_returns_best_run():
    calls = []
    best = complexity.time_call(lambda arg: calls.append(arg), "x")
    assert best >= 0
    assert len(calls) > 1  # fast functions are repeated
