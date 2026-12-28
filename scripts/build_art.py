"""Le illustrazioni del sito, disegnate con Image Agentic Engine (IAE).

Ogni immagine è un documento a livelli costruito con le operazioni dell'engine ed esportato in SVG
vettoriale (testo convertito in tracciati) o in PNG. I file finiti stanno in site/assets/, quindi per
costruire il sito IAE non serve: serve solo per rifare le illustrazioni.

    IAE_HOME=~/image-agentic-engine python scripts/build_art.py
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IAE = Path(os.environ.get("IAE_HOME", ROOT.parent / "image-agentic-engine")).expanduser()
sys.path.insert(0, str(IAE))

from engine.ops import apply_batch, export  # noqa: E402
from engine.project import Project  # noqa: E402

OUT = ROOT / "site" / "assets"
WORK = ROOT / "build" / "art"
BOLD = str(ROOT / "art" / "BricolageGrotesque-ExtraBold.ttf")
SEMI = str(ROOT / "art" / "BricolageGrotesque-Semibold650.ttf")

# gli stessi colori del foglio di stile (chiaro / scuro)
THEMES = {
    "light": dict(page="#FFFFFF", ink="#1B1E22", soft="#666C74", card="#FFFFFF", accent="#B3282D", on="#FFFFFF"),
    "dark": dict(page="#181A1D", ink="#ECEEF0", soft="#A0A6AE", card="#232629", accent="#D1494D", on="#FFFFFF"),
}
W_CARD, H_CARD, R_CARD = 150, 210, 14
NONE = "#00000000"  # senza riempimento
GAP = 280          # distanza tra le due carte


def coin(cx, cy, r, t, back=False):
    """Un denaro stilizzato: disco, anello, punto centrale."""
    fg, hole = (t["on"], t["accent"]) if back else (t["accent"], t["card"])
    return [
        {"op": "add_shape", "params": {"shape": "ellipse", "x": cx - r, "y": cy - r, "width": 2 * r, "height": 2 * r, "fill": fg}},
        {"op": "add_shape", "params": {"shape": "ellipse", "x": cx - r * .64, "y": cy - r * .64, "width": r * 1.28,
                                       "height": r * 1.28, "fill": NONE, "stroke_width": max(1.2, r * .12), "stroke_color": hole}},
        {"op": "add_shape", "params": {"shape": "ellipse", "x": cx - r * .2, "y": cy - r * .2, "width": r * .4,
                                       "height": r * .4, "fill": hole}},
    ]


def card_back(x, y, t, name):
    steps = [{"op": "add_shape", "params": {"shape": "rect", "x": x, "y": y, "width": W_CARD, "height": H_CARD,
                                            "corner_radius": R_CARD, "fill": t["accent"], "name": name}},
             {"op": "add_shape", "params": {"shape": "rect", "x": x + 10, "y": y + 10, "width": W_CARD - 20,
                                            "height": H_CARD - 20, "corner_radius": R_CARD - 6, "fill": NONE,
                                            "stroke_width": 2, "stroke_color": t["on"]}}]
    return steps + coin(x + W_CARD / 2, y + H_CARD / 2, 26, t, back=True)


def card_face(x, y, value, t, name):
    steps = [{"op": "add_shape", "params": {"shape": "rect", "x": x, "y": y, "width": W_CARD, "height": H_CARD,
                                            "corner_radius": R_CARD, "fill": t["card"], "stroke_width": 2.5,
                                            "stroke_color": t["ink"], "name": name}},
             {"op": "add_text", "params": {"text": str(value), "x": x + 14, "y": y + 2, "size": 40, "font": BOLD,
                                           "color": t["ink"], "align": "left"}}]
    pos = {1: [(.5, .5)], 2: [(.5, .32), (.5, .68)], 3: [(.5, .24), (.5, .5), (.5, .76)]}[value]
    r = 30 if value == 1 else 21
    for fx, fy in pos:
        steps += coin(x + W_CARD * fx + (8 if value > 1 else 0), y + H_CARD * fy, r, t)
    return steps


def _arc(p0, p1, bulge, color, width=3.5, head=12):
    """Arco (curva quadratica) da p0 a p1 con la punta orientata come la curva all'arrivo."""
    import math
    (x0, y0), (x1, y1) = p0, p1
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 + bulge
    dx, dy = x1 - cx, y1 - cy
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    bx, by = x1 - ux * head * 1.1, y1 - uy * head * 1.1  # base della punta
    nx, ny = -uy, ux
    ex, ey = x1 - ux * head * .8, y1 - uy * head * .8   # la linea finisce dentro la punta
    return [
        {"op": "add_path", "params": {"d": f"M {x0:.1f} {y0:.1f} Q {cx:.1f} {cy:.1f} {ex:.1f} {ey:.1f}", "fill": NONE,
                                      "stroke_width": width, "stroke_color": color, "line_cap": "round", "blend": "normal"}},
        {"op": "add_path", "params": {"d": f"M {x1:.1f} {y1:.1f} L {bx + nx * head * .6:.1f} {by + ny * head * .6:.1f} "
                                           f"L {bx - nx * head * .6:.1f} {by - ny * head * .6:.1f} Z",
                                      "fill": color, "blend": "normal"}},
    ]


def swap_arrows(x0, x1, ytop, ybot, t):
    """Due archi: la carta va, la carta torna."""
    return _arc((x0, ytop), (x1, ytop), -44, t["ink"]) + _arc((x1, ybot), (x0, ybot), 44, t["soft"])


def scene(p, ox, oy, t):
    """Una carta coperta e un 3 di denari che si scambiano."""
    left, right = (ox, oy), (ox + GAP, oy)
    r = apply_batch(p, card_back(*left, t, "coperta") + card_face(*right, 3, t, "tre"), "iae")
    ids = [x.get("layer_id") for x in r["results"]]
    n_back = 2 + 3
    g1 = apply_batch(p, [{"op": "group_layers", "params": {"layer_ids": ids[:n_back], "name": "carta coperta"}}], "iae")
    g2 = apply_batch(p, [{"op": "group_layers", "params": {"layer_ids": ids[n_back:], "name": "tre di denari"}}], "iae")
    apply_batch(p, [{"op": "rotate_layer", "params": {"layer_id": g1["results"][0]["layer_id"], "angle": -7}},
                    {"op": "rotate_layer", "params": {"layer_id": g2["results"][0]["layer_id"], "angle": 7}}], "iae")
    apply_batch(p, swap_arrows(ox + W_CARD + 14, ox + GAP - 14, oy + 30, oy + H_CARD - 30, t), "iae")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    WORK.mkdir(parents=True, exist_ok=True)
    for name, t in THEMES.items():
        p = Project.create(WORK / f"hero-{name}.iae", width=500, height=300, background=t["page"] + "00", overwrite=True)
        scene(p, 30, 45, t)
        print(export(p, str(OUT / f"hero-{name}.svg"))["bytes"], "byte hero", name)

    t = THEMES["light"]
    p = Project.create(WORK / "icon.iae", width=64, height=64, background="#FFFFFF00", overwrite=True)
    apply_batch(p, [{"op": "add_shape", "params": {"shape": "rect", "x": 11, "y": 2, "width": 42, "height": 60,
                                                   "corner_radius": 7, "fill": t["accent"]}}]
                + coin(32, 32, 12, t, back=True), "iae")
    export(p, str(OUT / "icon.svg"))
    export(p, str(OUT / "icon.png"))

    for lang, title, sub in (("it", "Scambio\no tengo?", "La strategia ottima per il Cucù"),
                             ("en", "Swap\nor keep?", "The optimal strategy for Cucù")):
        p = Project.create(WORK / f"og-{lang}.iae", width=1200, height=630, background=t["page"], overwrite=True)
        apply_batch(p, [
            {"op": "add_text", "params": {"text": title, "x": 90, "y": 120, "size": 120, "font": BOLD,
                                          "color": t["ink"], "align": "left", "line_spacing": .82}},
            {"op": "add_text", "params": {"text": sub, "x": 94, "y": 470, "size": 40, "font": SEMI,
                                          "color": t["soft"], "align": "left"}},
        ], "iae")
        scene(p, 700, 200, t)
        export(p, str(OUT / f"og-{lang}.png"))
    print("fatto ->", OUT)


if __name__ == "__main__":
    main()
