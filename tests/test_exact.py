import pytest
from cucu.exact import (brute_force_deck, brute_force_neighbour, gain_deck,
                        gain_hidden_figures, gain_neighbour)


@pytest.mark.parametrize("card", range(1, 9))
@pytest.mark.parametrize("face_down", (2, 3, 4))
def test_neighbour_formula_matches_every_deal(card, face_down):
    assert gain_neighbour(card, face_down) == brute_force_neighbour(card, face_down)


@pytest.mark.parametrize("card", range(1, 9))
@pytest.mark.parametrize("opponents", (1, 2))
def test_deck_formula_matches_every_deal(card, opponents):
    assert gain_deck(card, opponents) == brute_force_deck(card, opponents)


def last_positive(f, card, values):
    good = [n for n in values if f(card, n) > 0]
    assert good == list(range(2, 2 + len(good)))  # a single threshold
    return good[-1] if good else None


def test_thresholds_with_face_up_figures():
    got = [last_positive(gain_neighbour, c, range(2, 33)) for c in range(1, 9)]
    assert got == [32, 12, 5, 2, None, None, None, None]


def test_thresholds_with_hidden_figures():
    got = [last_positive(gain_hidden_figures, c, range(2, 41)) for c in range(1, 10)]
    assert got == [40, 16, 7, 3, None, None, None, None, None]


def test_thresholds_for_the_deck():
    for k in range(1, 10):
        limit = 4 if k == 1 else 3 if k <= 4 else 2
        assert [c for c in range(1, 9) if gain_deck(c, k) > 0] == list(range(1, limit + 1))
