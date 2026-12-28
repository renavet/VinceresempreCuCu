"""Build the static site into dist/ (Italian at /, English at /en/)."""
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "site"))
import strings_en  # noqa: E402
import strings_it  # noqa: E402

DIST = ROOT / "dist"


def threshold_table(data, t):
    head = "".join(f'<th scope="col">{o}</th>' for o in t["ords"])
    rows = []
    for s in range(2, 9):
        th = data["equilibrium"][str(s)]["thresholds"]
        cells = "".join(f'<td class="deck">{v}</td>' if i == s - 1 else f"<td>{v}</td>" for i, v in enumerate(th))
        cells += "<td></td>" * (8 - s)
        rows.append(f'<tr><th scope="row">{s}</th>{cells}</tr>')
    return f'<div class="scroll"><table class="grid"><thead><tr><th scope="col">{t["thr_corner"]}</th>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'


def render(template, data, t, root, other_url):
    js = dict(t["js"], lang=t["lang"], ord=t["ords"], **{k: t[k] for k in ("keep", "swap", "q_card", "q_cards", "seat_h", "line_h")})
    values = {k: v for k, v in t.items() if isinstance(v, str)}
    values.update(root=root, other_url=other_url, threshold_table=threshold_table(data, t),
                  js_strings=json.dumps(js, ensure_ascii=False))
    return re.sub(r"\{\{(\w+)\}\}", lambda m: values[m[1]], template)


def main():
    raw = (ROOT / "data" / "cucu.json").read_text()
    data = json.loads(raw)
    template = (ROOT / "site" / "template.html").read_text()
    assert strings_it.S.keys() == strings_en.S.keys() and strings_it.S["js"].keys() == strings_en.S["js"].keys()
    shutil.rmtree(DIST, ignore_errors=True)
    shutil.copytree(ROOT / "site" / "assets", DIST / "assets")
    (DIST / "en").mkdir()
    (DIST / "data").mkdir()
    (DIST / "data" / "cucu.json").write_text(raw)
    (DIST / "assets" / "data.js").write_text(f"window.CUCU={raw}")
    (DIST / "index.html").write_text(render(template, data, strings_it.S, "", "en/index.html"))
    (DIST / "en" / "index.html").write_text(render(template, data, strings_en.S, "../", "../index.html"))
    (DIST / ".nojekyll").touch()
    for lang in ("it", "en"):
        shutil.copy(ROOT / "paper" / f"cucu_{lang}.pdf", DIST)
    print("Site ready in", DIST)


if __name__ == "__main__":
    main()
