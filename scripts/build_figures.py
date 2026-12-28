"""PNG charts for the READMEs, from data/cucu.json (needs matplotlib)."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm

ROOT = Path(__file__).resolve().parents[1]
data = json.loads((ROOT / "data" / "cucu.json").read_text())
INK, INK2, GRID = "#17212c", "#566371", "#dbe2ea"
COLORS = ["#257de0", "#f47230", "#00b894", "#f2a600"]
TEXT = {
    "it": dict(card="Carta", x="Carte coperte", y="Guadagno scambiando (punti percentuali)", seat="Quando parli",
               t1="Se solo tu scambi, il 3 conviene fino a 5 carte coperte",
               t2="Se scambiano tutti: guadagno con 4 carte coperte (nessuno ha ancora scambiato)", dec=","),
    "en": dict(card="Card", x="Cards face down", y="Gain from swapping (percentage points)", seat="Turn to act",
               t1="If only you swap, a 3 is worth swapping up to 5 face-down cards",
               t2="If everyone may swap: gain with 4 cards face down (nobody has swapped yet)", dec="."),
}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "text.color": INK, "axes.labelcolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK2, "axes.edgecolor": GRID})


def lines(t, out):
    fig, ax = plt.subplots(figsize=(8, 4.4), dpi=160)
    xs = list(range(2, 13))
    ends = []
    for c, color in zip(range(1, 5), COLORS):
        ys = [100 * v for v in data["static"]["neighbour"][str(c)]]
        ax.plot(xs, ys, color=color, lw=2, solid_capstyle="round")
        ends.append([ys[-1], c])
    ends.sort()
    for a, b in zip(ends, ends[1:]):
        b[0] = max(b[0], a[0] + 6)
    for y, c in ends:
        ax.text(12.2, y, f"{t['card']} {c}", va="center", fontweight="bold")
    ax.plot([2, 12], [0, 0], color=INK2, lw=1, zorder=1)
    ax.set(xticks=xs, xlabel=t["x"], ylabel=t["y"], xlim=(2, 13.4), ylim=(-22, 100))
    ax.set_title(t["t1"], loc="left", fontweight="bold", color=INK, fontsize=12)
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(length=0)
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)


def heat(t, out):
    seats = data["equilibrium"]["4"]["seats"]
    grid = [[100 * (s["0.0"][c][0] - s["0.0"][c][1]) for s in seats] for c in range(8)]
    fig, ax = plt.subplots(figsize=(8, 4.4), dpi=160)
    cmap = LinearSegmentedColormap.from_list("d", ["#f29a9b", "#efefef", "#84b9f3"])
    ax.pcolormesh(grid, cmap=cmap, norm=TwoSlopeNorm(0, -75, 75), edgecolors="white", lw=2)
    for y, row in enumerate(grid):
        for x, v in enumerate(row):
            ax.text(x + .5, y + .5, f"{v:+.1f}".replace(".", t["dec"]).replace("-", "−"), ha="center", va="center")
    ax.set(xticks=[i + .5 for i in range(4)], xticklabels=range(1, 5), yticks=[i + .5 for i in range(8)],
           yticklabels=range(1, 9), xlabel=t["seat"], ylabel=t["card"])
    ax.invert_yaxis()
    ax.set_title(t["t2"], loc="left", fontweight="bold", color=INK, fontsize=10.5)
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0)
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)


for lang, text in TEXT.items():
    lines(text, ROOT / "docs" / f"only-you_{lang}.png")
    heat(text, ROOT / "docs" / f"everyone_{lang}.png")
