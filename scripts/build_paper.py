"""Write the LaTeX tables from data/cucu.json and compile both PDFs (needs pdflatex)."""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "paper"
data = json.loads((ROOT / "data" / "cucu.json").read_text())


def number(x, comma):
    text = f"{100 * x:.1f}"
    return "$" + (text.replace(".", "{,}") if comma else text) + "$"


def write(name, rows):
    (PAPER / "generated" / name).write_text("\n".join(r + r"\\" for r in rows) + "\n")


def main():
    (PAPER / "generated").mkdir(exist_ok=True)
    thresholds, colored = [], []
    for s in range(2, 9):
        th = data["equilibrium"][str(s)]["thresholds"]
        pad = [""] * (8 - s)
        thresholds.append(" & ".join([f"${s}$"] + [f"${t}$" for t in th] + pad))
        colored.append(" & ".join([str(s)] + [str(t) for t in th[:-1]] + [rf"\cellcolor{{last}}{th[-1]}"] + pad))
    write("thresholds.tex", thresholds)
    write("thresholds_color.tex", colored)
    for lang, comma in (("it", True), ("en", False)):
        n = data["static"]["neighbour"]
        write(f"neighbour_{lang}.tex", [f"${c}$ & " + " & ".join(number(x, comma) for x in n[str(c)][:5]) for c in range(1, 5)])
        d = data["static"]["deck"]
        write(f"deck_{lang}.tex", [f"${c}$ & " + " & ".join(number(x, comma) for x in d[str(c)]) for c in range(1, 9)])
        e = data["equilibrium"]
        write(f"loss_{lang}.tex", [f"${s}$ & " + " & ".join([number(x, comma) for x in e[str(s)]["loss"]] + [""] * (8 - s)) for s in range(2, 9)])
        for _ in range(3):
            run = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", f"cucu_{lang}.tex"],
                                 cwd=PAPER, capture_output=True, text=True, errors="replace")
            if run.returncode:
                raise SystemExit(run.stdout[-2000:])
        for ext in ("aux", "log", "out"):
            (PAPER / f"cucu_{lang}.{ext}").unlink(missing_ok=True)


if __name__ == "__main__":
    main()
