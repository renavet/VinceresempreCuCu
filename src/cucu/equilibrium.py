"""Nash equilibria of the game where everybody may swap.

Everything is exact: payoffs are sums of integers over *all* deals, so a
reported deviation gain of 0 means exactly 0, not "small".

Model
-----
``s`` players hold face-down cards worth 1..8 (four of each). Kings and knights
are turned face up at once, cannot lose and are skipped. Players act in order;
each may swap with the next face-down player, and the last one may swap with
the deck. If the deck gives a king or a knight the swap fails. ``figures`` is
the number of kings and knights still in the deck.

What a player knows when acting:
  * the card held now,
  * the card given away, if the previous player forced a swap (0 = no swap),
  * who has swapped so far (one bit per earlier player).

Each player minimises the probability of losing a life in this round. Ties for
the lowest card all lose.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numba import njit

RANKS = 8
COPIES = 4
MAX_PLAYERS = 8
UNREACHED = -1


@njit(cache=True)
def _action(pol, i, bits, gave, card):
    a = pol[i, bits, gave, card]
    if a != UNREACHED:
        return a
    # Situations that never occur if earlier players follow the strategy.
    if gave == 0:
        return 1 if card <= 3 else 0
    return 1 if card <= gave else 0


@njit(cache=True)
def _loss(h, s, i, last_swaps, counts, figures):
    """Loss of player i times (cards in the deck), given the final hands."""
    normal = 32 - s
    deck = normal + figures
    low = 99
    for j in range(s - 1):
        if h[j] < low:
            low = h[j]
    if i < s - 1:
        if low < h[i]:
            return 0
        if not last_swaps:
            return deck if h[s - 1] >= h[i] else 0
        total = figures if h[s - 1] >= h[i] else 0
        for v in range(h[i], RANKS + 1):
            total += counts[v]
        return total
    if not last_swaps:
        return deck if low >= h[i] else 0
    total = figures if low >= h[i] else 0
    for v in range(1, min(low, RANKS) + 1):
        total += counts[v]
    return total


@njit(cache=True)
def _accumulate(s, figures, pol, i, cost, reach):
    """Add up, over all deals, the cost of keeping/swapping for player i."""
    deal = np.ones(s, np.int64)
    h = np.empty(s, np.int64)
    g = np.empty(s, np.int64)
    counts = np.empty(RANKS + 1, np.int64)
    while True:
        counts[:] = COPIES
        w = 1
        for j in range(s):
            w *= counts[deal[j]]
            counts[deal[j]] -= 1
        if w > 0:
            h[:] = deal
            bits = 0
            gave = 0
            for j in range(i):
                a = _action(pol, j, bits, gave, h[j])
                gave = 0
                if a:
                    gave = h[j + 1]
                    h[j + 1] = h[j]
                    h[j] = gave
                    bits |= 1 << j
            card = h[i]
            reach[bits, gave, card] += w
            for first in range(2):
                g[:] = h
                b = bits
                gv = gave
                a = first
                for j in range(i, s):
                    if j > i:
                        a = _action(pol, j, b, gv, g[j])
                    gv = 0
                    if a and j < s - 1:
                        gv = g[j + 1]
                        g[j + 1] = g[j]
                        g[j] = gv
                        b |= 1 << j
                cost[bits, gave, card, first] += w * _loss(g, s, i, a, counts, figures)
        k = s - 1
        while k >= 0 and deal[k] == RANKS:
            deal[k] = 1
            k -= 1
        if k < 0:
            return
        deal[k] += 1


def tables(s, figures, pol, i):
    """Exact (cost, reach) tables for player ``i`` (0-based)."""
    cost = np.zeros((1 << i, RANKS + 1, RANKS + 1, 2), np.int64)
    reach = np.zeros((1 << i, RANKS + 1, RANKS + 1), np.int64)
    _accumulate(s, figures, pol, i, cost, reach)
    return cost, reach


@dataclass
class Solution:
    s: int
    figures: int
    policy: np.ndarray
    cost: list
    reach: list
    rounds: int

    @property
    def scale(self) -> int:
        """Denominator: (ordered deals) x (cards in the deck)."""
        deals = 1
        for j in range(self.s):
            deals *= 32 - j
        return deals * (32 - self.s + self.figures)

    def chosen(self, i):
        pol = self.policy[i, : 1 << i]
        return np.where(pol == 1, self.cost[i][..., 1], self.cost[i][..., 0])

    def loss(self, i) -> float:
        return int(self.chosen(i).sum()) / self.scale

    def deviation_gain(self, i) -> int:
        """Integer numerator of the most player i can gain by deviating."""
        return int((self.chosen(i) - self.cost[i].min(axis=-1)).sum())

    @property
    def is_exact(self) -> bool:
        return all(self.deviation_gain(i) == 0 for i in range(self.s))


def threshold_policy(t):
    pol = np.full((MAX_PLAYERS, 1 << (MAX_PLAYERS - 1), RANKS + 1, RANKS + 1), UNREACHED, np.int8)
    for card in range(1, RANKS + 1):
        pol[:, :, 0, card] = card <= t
        for gave in range(1, RANKS + 1):
            pol[:, :, gave, card] = card <= gave
    return pol


def solve(s, figures=8, start=4, max_rounds=30) -> Solution:
    """Best-response iteration. Stops when nobody can improve, even slightly."""
    if not 2 <= s <= MAX_PLAYERS:
        raise ValueError("s must be between 2 and 8")
    pol = threshold_policy(start)
    for rounds in range(1, max_rounds + 1):
        changed = False
        for i in reversed(range(s)):
            cost, reach = tables(s, figures, pol, i)
            better = np.where(cost[..., 1] < cost[..., 0], 1, 0)
            old = pol[i, : 1 << i]
            tie = cost[..., 1] == cost[..., 0]
            new = np.where(tie & (old >= 0), old, better)
            new = np.where(reach == 0, old, new).astype(np.int8)
            if (new != old).any():
                changed = True
                pol[i, : 1 << i] = new
        if not changed:
            break
    cost, reach = zip(*(tables(s, figures, pol, i) for i in range(s)))
    return Solution(s, figures, pol, list(cost), list(reach), rounds)


@dataclass
class MixedDuel:
    """The two-card game has no pure equilibrium: each side mixes on one card."""

    figures: int
    first_mix: tuple   # (card, probability of swapping)
    second_mix: tuple
    first: np.ndarray   # Fraction losses [gave, card, action], conditional
    second: np.ndarray  # Fraction losses [bits, gave, card, action], conditional
    losses: tuple
    gains: tuple


def solve_duel(figures=8) -> MixedDuel:
    """Exact mixed equilibrium with two face-down cards.

    The first player is indifferent with a 5, the second with a 6 (when the
    first kept). Costs are linear in each mixing probability, so two exact
    evaluations per player are enough. Every other decision is then checked.
    """
    from fractions import Fraction as Fr

    c1, c2 = 5, 6
    base = threshold_policy(0)
    for card in range(1, RANKS + 1):
        base[0, 0, 0, card] = card < c1
        base[1, 0, 0, card] = card < c2

    def variant(player, card, a):
        pol = base.copy()
        pol[player, 0, 0, card] = a
        return pol

    first = [tables(2, figures, variant(1, c2, a), 0) for a in (0, 1)]
    second = [tables(2, figures, variant(0, c1, a), 1) for a in (0, 1)]

    def gain(cost, idx):
        return int(cost[idx + (0,)]) - int(cost[idx + (1,)])

    g0, g1 = (gain(c, (0, 0, c1)) for c, _ in first)
    q = Fr(-g0, g1 - g0)
    g0, g1 = (gain(c, (0, 0, c2)) for c, _ in second)
    p = Fr(-g0, g1 - g0)
    if not (0 < p < 1 and 0 < q < 1):
        raise ArithmeticError("no mixed equilibrium on these cards")

    def mix(pair, t):
        cost = (1 - t) * pair[0][0].astype(object) + t * pair[1][0].astype(object)
        reach = (1 - t) * pair[0][1].astype(object) + t * pair[1][1].astype(object)
        return cost, reach

    scale = 30 + figures
    deals = 32 * 31
    out, losses, gains = [], [], []
    for i, (cost, reach) in enumerate((mix(first, q), mix(second, p))):
        total = best = Fr(0)
        cond = np.full(cost.shape, None, object)
        for idx in np.ndindex(reach.shape):
            if reach[idx] == 0:
                continue
            keep, swap = cost[idx + (0,)], cost[idx + (1,)]
            cond[idx + (0,)] = Fr(keep) / (reach[idx] * scale)
            cond[idx + (1,)] = Fr(swap) / (reach[idx] * scale)
            bits, gave, card = idx
            if gave == 0 and card == (c1, c2)[i]:
                t = (p, q)[i]
            elif gave == 0:
                t = int(card < (c1, c2)[i])
            else:
                t = int(card <= gave)
            total += (1 - t) * keep + t * swap
            best += min(keep, swap)
        losses.append(Fr(total) / (deals * scale))
        gains.append(Fr(total - best) / (deals * scale))
        out.append(cond)
    return MixedDuel(figures, (c1, p), (c2, q), out[0], out[1], tuple(losses), tuple(gains))
