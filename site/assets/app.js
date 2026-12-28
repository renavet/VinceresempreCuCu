(() => {
"use strict";
const T = window.T, D = window.CUCU, $ = id => document.getElementById(id);
const nf = (x, d = 1) => x.toLocaleString(T.lang, {minimumFractionDigits: d, maximumFractionDigits: d});
const pct = x => nf(100 * x) + "%";
const sgn = x => (x > 0.05 ? "+" : "") + nf(Math.abs(x) < 0.05 ? 0 : x).replace("-", "−");
const el = (tag, attrs = {}, ...kids) => {
  const n = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) k === "onclick" ? n.onclick = v : n.setAttribute(k, v);
  n.append(...kids); return n;
};
const fill = (s, v) => s.replace(/\{(\w+)\}/g, (_, k) => v[k]);
const st = {s: 4, seat: 2, swapped: new Set(), any: false, gave: 4, card: 4};
let chartS = 4;
const range = (a, b) => Array.from({length: b - a + 1}, (_, i) => a + i);

function pick(node, values, on, go, text = String, label) {
  const at = [...node.children].indexOf(document.activeElement);
  node.replaceChildren(...values.map(v => {
    const b = el("button", {type: "button", "aria-pressed": on(v), onclick: () => go(v)}, text(v));
    if (label) b.setAttribute("aria-label", fill(label, {n: v}));
    return b;
  }));
  if (at >= 0) node.children[Math.min(at, values.length - 1)].focus();
}

function lookup() {
  const i = st.seat - 1;
  let bits = 0;
  for (const j of st.swapped) bits |= 1 << (j - 1);
  const forced = st.swapped.has(i);
  const row = D.equilibrium[st.s].seats[i][`${bits}.${forced ? st.gave : 0}`];
  return {forced, cell: row && row[st.card - 1]};
}

function advise() {
  const {forced, cell} = lookup(), last = st.seat === st.s, swapWord = last ? T.draw : T.swap;
  let verdict, note = "";
  if (forced) {
    verdict = st.card > st.gave ? T.keep : swapWord;
    note = st.card > st.gave ? T.why_safe : cell ? "" : T.why_rare;
  } else if (cell) {
    const g = cell[0] - cell[1];
    verdict = Math.abs(g) < 3e-5 ? T.either : g > 0 ? swapWord : T.keep;
  } else { verdict = st.card === 1 ? swapWord : T.keep; note = T.why_unusual; }
  const out = [el("p", {class: "verdict"}, verdict)];
  if (cell && !(forced && st.card > st.gave)) out.push(el("p", {class: "soft"}, fill(last ? T.odds_draw : T.odds_swap, {keep: pct(cell[0]), swap: pct(cell[1])})));
  if (note) out.push(el("p", {class: "soft"}, note));
  $("answer").replaceChildren(...out);
}

function setSeat(v) { st.seat = v; st.any = false; st.swapped.clear(); draw(); }
function setCount(v) { st.s = v; setSeat(Math.min(st.seat, v)); }

function draw() {
  $("count").textContent = fill(T.a_cards, {n: st.s});
  $("less").disabled = st.s === 2; $("more").disabled = st.s === 8;
  pick($("in-seat"), range(1, st.s), v => v === st.seat, setSeat, v => v === st.seat ? T.you : T.ord[v - 1], T.a_seat);
  pick($("in-card"), range(1, 8), v => v === st.card, v => { st.card = v; draw(); });
  $("f-any").hidden = st.seat === 1;
  $("any").checked = st.any;
  $("f-swapped").hidden = !st.any;
  pick($("in-swapped"), range(1, st.seat - 1), v => st.swapped.has(v), v => { st.swapped.has(v) ? st.swapped.delete(v) : st.swapped.add(v); draw(); }, v => T.ord[v - 1]);
  $("f-gave").hidden = !st.swapped.has(st.seat - 1);
  pick($("in-gave"), range(1, 8), v => v === st.gave, v => { st.gave = v; draw(); });
  $("l-card").textContent = st.swapped.has(st.seat - 1) ? T.q_card_now : T.q_card;
  advise();
}
$("less").onclick = () => setCount(st.s - 1);
$("more").onclick = () => setCount(st.s + 1);
$("any").onchange = e => { st.any = e.target.checked; st.swapped.clear(); if (st.any) st.swapped.add(st.seat - 1); draw(); };

function charts() {
  pick($("in-chart-s"), range(2, 8), v => v === chartS, v => { chartS = v; charts(); }, String, T.a_cards);
  const e = D.equilibrium[chartS];
  const head = el("tr", {}, el("th", {scope: "col"}, T.card), ...range(1, chartS).map(i => el("th", {scope: "col"}, T.ord[i - 1])));
  const body = range(1, 8).map(c => el("tr", {}, el("th", {scope: "row"}, String(c)), ...e.seats.map(t => {
    const x = t["0.0"][c - 1], td = el("td");
    if (!x) { td.textContent = "–"; return td; }
    const g = 100 * (x[0] - x[1]);
    td.textContent = sgn(g);
    td.title = `${T.if_keep}: ${pct(x[0])}. ${T.if_swap}: ${pct(x[1])}.`;
    td.style.background = `color-mix(in oklab, var(${g > 0 ? "--swap" : "--keep"}) ${Math.min(60, Math.abs(g) * 0.75)}%, var(--mid))`;
    return td;
  })));
  $("heat").replaceChildren(
    el("div", {class: "key"}, key("--swap", T.heat_swap), key("--keep", T.heat_keep)),
    el("table", {}, el("thead", {}, head), el("tbody", {}, ...body)));
  bars(e.loss); lines();
}
const key = (v, text) => { const d = el("span", {class: "dot"}); d.style.background = `var(${v})`; return el("span", {}, d, text); };
const NS = "http://www.w3.org/2000/svg";
const s = (tag, a, text) => { const n = document.createElementNS(NS, tag); for (const k in a) n.setAttribute(k, a[k]); if (text !== undefined) n.textContent = text; return n; };
const svg = (w, h, label) => s("svg", {viewBox: `0 0 ${w} ${h}`, width: w, height: h, role: "img", "aria-label": label, style: "display:block;max-width:100%;height:auto"});

function bars(loss) {
  const w = Math.min(560, $("bars").clientWidth || 560), rowH = 34, x0 = 48, right = 60;
  const g = svg(w, loss.length * rowH + 4, T.seat_h);
  const max = 0.7;
  loss.forEach((p, i) => {
    const y = i * rowH + 6, len = (w - x0 - right) * p / max;
    g.append(s("text", {x: 0, y: y + 16}, T.ord[i]),
      s("path", {d: `M${x0} ${y}h${len - 4}q4 0 4 4v14q0 4 -4 4h${4 - len}z`, fill: "var(--s1)"}),
      s("text", {x: x0 + len + 8, y: y + 16, class: "val"}, pct(p)));
  });
  $("bars").replaceChildren(g);
}

function lines() {
  const box = $("lines"), w = Math.min(760, box.clientWidth || 760), h = 300, L = 36, R = 62, Tp = 14, B = 44;
  const xs = range(2, 12), cards = [1, 2, 3, 4], lo = -20, hi = 100;
  const X = v => L + (w - L - R) * (v - 2) / 10, Y = v => Tp + (h - Tp - B) * (hi - v) / (hi - lo);
  const g = svg(w, h, T.line_h);
  for (const v of [-20, 0, 20, 40, 60, 80, 100]) g.append(
    s("line", {x1: L, x2: w - R, y1: Y(v), y2: Y(v), stroke: v ? "var(--line)" : "var(--ink2)", "stroke-width": 1}),
    s("text", {x: L - 8, y: Y(v) + 4, "text-anchor": "end"}, String(v).replace("-", "−")));
  xs.forEach(v => g.append(s("text", {x: X(v), y: h - B + 20, "text-anchor": "middle"}, v)));
  g.append(s("text", {x: (L + w - R) / 2, y: h - 4, "text-anchor": "middle"}, T.q_cards));
  const val = (c, i) => 100 * D.static.neighbour[c][i];
  cards.forEach((c, k) => {
    g.append(s("polyline", {points: xs.map((v, i) => `${X(v)},${Y(val(c, i))}`).join(" "), fill: "none", stroke: `var(--s${k + 1})`, "stroke-width": 2, "stroke-linejoin": "round"}));
  });
  const ends = cards.map((c, k) => ({c, k, y: Y(val(c, 10))})).sort((a, b) => a.y - b.y);
  ends.forEach((e, i) => { if (i && e.y - ends[i - 1].y < 16) e.y = ends[i - 1].y + 16; });
  ends.forEach(e => g.append(s("text", {x: w - R + 8, y: e.y + 4, class: "val"}, fill(T.card_n, {n: e.c}))));
  const cross = s("line", {y1: Tp, y2: h - B, stroke: "var(--ink2)", "stroke-width": 1, visibility: "hidden"});
  g.append(cross);
  const tip = el("div", {class: "tip", hidden: ""}), plot = el("div", {class: "plot"}, g, tip);
  g.addEventListener("pointermove", ev => {
    const r = g.getBoundingClientRect(), i = Math.max(0, Math.min(10, Math.round(((ev.clientX - r.left) * w / r.width - L) / (w - L - R) * 10)));
    cross.setAttribute("x1", X(xs[i])); cross.setAttribute("x2", X(xs[i])); cross.setAttribute("visibility", "visible");
    tip.replaceChildren(el("b", {}, fill(T.a_cards, {n: xs[i]})), ...cards.map((c, k) => el("div", {}, key(`--s${k + 1}`, `${fill(T.card_n, {n: c})}: ${sgn(val(c, i))}`))));
    tip.hidden = false;
    const px = X(xs[i]) * r.width / w;
    tip.style.top = "8px"; tip.style.left = Math.max(0, px > r.width / 2 ? px - tip.offsetWidth - 10 : px + 10) + "px";
  });
  g.addEventListener("pointerleave", () => { tip.hidden = true; cross.setAttribute("visibility", "hidden"); });
  box.replaceChildren(el("div", {class: "key"}, ...cards.map((c, k) => key(`--s${k + 1}`, fill(T.card_n, {n: c})))), plot);
  $("lines-table").replaceChildren(el("table", {}, el("thead", {}, el("tr", {}, el("th", {scope: "col"}, T.card), ...xs.map(v => el("th", {scope: "col"}, String(v))))),
    el("tbody", {}, ...cards.map(c => el("tr", {}, el("th", {scope: "row"}, String(c)), ...xs.map((v, i) => el("td", {}, sgn(val(c, i)))))))));
}

$("calc").hidden = false;
draw();
$("d-charts").addEventListener("toggle", () => { if ($("d-charts").open) charts(); });
let t; addEventListener("resize", () => { clearTimeout(t); t = setTimeout(() => $("d-charts").open && charts(), 120); });
const m = location.hostname.match(/^(.+)\.github\.io$/);
if (m) { const a = $("repo"), p = location.pathname.split("/")[1]; a.href = `https://github.com/${m[1]}/${p}`; a.hidden = false; }
})();
