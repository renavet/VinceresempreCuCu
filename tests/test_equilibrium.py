import json
from fractions import Fraction
from pathlib import Path

import pytest
from cucu.equilibrium import solve, solve_duel
from cucu.simulate import loss_rates, strategy_from_solution

DATA = json.loads((Path(__file__).parents[1] / "data" / "cucu.json").read_text())


@pytest.mark.parametrize("s", (3, 4, 5, 6))
@pytest.mark.parametrize("figures", (8, 4))
def test_nobody_gains_by_deviating(s, figures):
    solution = solve(s, figures)
    assert [solution.deviation_gain(i) for i in range(s)] == [0] * s
    saved = next(r for r in DATA["robustness"] if (r["s"], r["figures"]) == (s, figures))
    assert [round(solution.loss(i), 5) for i in range(s)] == saved["loss"]


@pytest.mark.parametrize("start", (2, 3, 6))
def test_same_solution_from_other_starting_points(start):
    a, b = solve(5), solve(5, start=start)
    assert [a.loss(i) for i in range(5)] == [b.loss(i) for i in range(5)]


def test_two_cards_need_a_mixed_strategy():
    duel = solve_duel(8)
    assert duel.first_mix == (5, Fraction(9, 19))
    assert duel.second_mix == (6, Fraction(1, 16))
    assert duel.gains == (0, 0)


@pytest.mark.parametrize("s", (3, 4, 5, 6))
def test_simulation_agrees_with_solver(s):
    rounds = 200_000
    solution = solve(s)
    rates = loss_rates(strategy_from_solution(solution), s, rounds, seed=s)
    for i, rate in enumerate(rates):
        p = solution.loss(i)
        assert abs(rate - p) < 4.5 * (p * (1 - p) / rounds) ** 0.5
