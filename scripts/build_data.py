"""Solve every case and write the only data file used by site, charts and paper.

    python scripts/build_data.py            # about 5 minutes
"""
import json
from pathlib import Path

from cucu.equilibrium import RANKS, solve, solve_duel
from cucu.exact import gain_deck, gain_hidden_figures, gain_neighbour

OUT = Path(__file__).resolve().parents[1] / "data" / "cucu.json"
r5 = lambda x: round(float(x), 5)


def pair(cost, reach, scale):
    """[P(lose) if keep, if swap], or None when the situation never happens."""
    if reach == 0:
        return None
    return [r5(int(c) / (int(reach) * scale)) for c in cost]


def seat_tables(sol):
    seats = []
    for i in range(sol.s):
        deck = 32 - sol.s + sol.figures
        table = {}
        for bits in range(1 << i):
            for gave in range(RANKS + 1):
                row = [pair(sol.cost[i][bits, gave, c], sol.reach[i][bits, gave, c], deck)
                       for c in range(1, RANKS + 1)]
                if any(row):
                    table[f"{bits}.{gave}"] = row
        seats.append(table)
    return seats


def thresholds(sol):
    out = []
    for i in range(sol.s):
        swap = [c for c in range(1, RANKS + 1) if sol.policy[i, 0, 0, c] == 1]
        assert swap == list(range(1, len(swap) + 1))
        out.append(len(swap))
    return out


def main():
    data = {"figures_in_deck": 8, "equilibrium": {}, "robustness": []}
    duel = solve_duel(8)
    assert duel.gains == (0, 0)
    seats = []
    for table in (duel.first, duel.second):
        seat = {}
        for bits in range(table.shape[0]):
            for gave in range(RANKS + 1):
                row = [None if table[bits, gave, c, 0] is None
                       else [r5(table[bits, gave, c, 0]), r5(table[bits, gave, c, 1])]
                       for c in range(1, RANKS + 1)]
                if any(row):
                    seat[f"{bits}.{gave}"] = row
        seats.append(seat)
    data["equilibrium"]["2"] = {
        "thresholds": [4, 5], "loss": [r5(x) for x in duel.losses], "exact": True,
        "mixed": [{"card": c, "swap": str(p), "value": r5(p)} for c, p in (duel.first_mix, duel.second_mix)],
        "seats": seats,
    }
    for s in range(3, 9):
        for figures in range(8, 3, -1):
            sol = solve(s, figures)
            assert sol.is_exact, (s, figures)
            th = thresholds(sol)
            data["robustness"].append({"s": s, "figures": figures, "thresholds": th,
                                       "loss": [r5(sol.loss(i)) for i in range(s)]})
            print(s, figures, th, flush=True)
            if figures == 8:
                data["equilibrium"][str(s)] = {
                    "thresholds": th, "loss": [r5(sol.loss(i)) for i in range(s)],
                    "exact": True, "seats": seat_tables(sol)}
    data["static"] = {
        "neighbour": {str(c): [r5(gain_neighbour(c, s)) for s in range(2, 13)] for c in range(1, 9)},
        "deck": {str(c): [r5(gain_deck(c, k)) for k in range(1, 10)] for c in range(1, 9)},
        "hidden_figures": {str(c): [r5(gain_hidden_figures(c, n)) for n in range(2, 13)] for c in range(1, 10)},
    }
    OUT.write_text(json.dumps(data, separators=(",", ":")))
    print(OUT, OUT.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
