"""Closed formulas proved in the paper: nobody else swaps.

All functions return exact fractions. The *gain* is
P(lose if I keep) - P(lose if I swap): positive means "swap".
"""
from fractions import Fraction
from itertools import permutations
from math import comb


def gain_neighbour(card: int, face_down: int) -> Fraction:
    """Swap with the next player; kings and knights are face up (Theorem 2.1)."""
    m = face_down - 2
    bracket = (8 - card) * comb(34 - 4 * card, m) - sum(
        comb(34 - 4 * y, m) for y in range(1, card)
    )
    return Fraction(4 * bracket, 31 * comb(30, m))


def gain_deck(card: int, opponents: int) -> Fraction:
    """Swap with the deck, given that the drawn card is not a figure (Theorem 3.2)."""
    k = opponents
    up = sum(comb(34 - 4 * card, k) - comb(35 - 4 * y, k) for y in range(card + 1, 9))
    down = sum(comb(34 - 4 * y, k) - comb(35 - 4 * card, k) for y in range(1, card))
    return Fraction(4 * (up - down), 31 * comb(30, k))


def gain_hidden_figures(card: int, players: int) -> Fraction:
    """Variant with figures face down; the king blocks the swap (Theorem 4.1)."""
    m = players - 2
    bracket = (9 - card) * comb(42 - 4 * card, m) - sum(
        comb(42 - 4 * y, m) for y in range(1, card)
    )
    return Fraction(4 * bracket, 39 * comb(38, m))


def brute_force_neighbour(card: int, face_down: int) -> Fraction:
    """Same number as ``gain_neighbour``, by listing every deal. Slow: use <= 4."""
    deck = [r for r in range(1, 9) for _ in range(4)]
    deck.remove(card)
    keep = swap = total = 0
    for others in permutations(deck, face_down - 1):
        total += 1
        keep += min(others) >= card
        swap += min((card,) + others[1:]) >= others[0]
    return Fraction(keep - swap, total)


def brute_force_deck(card: int, opponents: int) -> Fraction:
    """Same number as ``gain_deck``, by listing every deal. Slow: use <= 2."""
    deck = [r for r in range(1, 9) for _ in range(4)]
    deck.remove(card)
    keep = swap = total = 0
    for drawn, *others in permutations(deck, opponents + 1):
        total += 1
        keep += min(others) >= card
        swap += min(others) >= drawn
    return Fraction(keep - swap, total)
