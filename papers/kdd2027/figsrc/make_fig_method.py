"""Method overview figure for HPP (schematic; no data). Writes fig_method.html; build the PDF with figure-maker/scripts/html2pdf.sh."""
import re
COL = dict(g=("#DCEFD3", "#5B9A47"), b=("#D6E6F7", "#4A7FB5"), o=("#FBE2C5", "#C9822B"), y=("#FFF2BF", "#B39A2A"), p=("#E3D9F1", "#7B5EA7"), k=("#EDEDED", "#6E6E6E"))
def tx(s, x, y, size=7, anchor="middle", italic=False, bold=False, fill="#000"):
    """s: 'q_t' style, '_' starts a subscript of one token (up to space), '*' toggles italics."""
    out = []; i = 0; it = italic
    parts = re.split(r"(\*|_[A-Za-z0-9\\{}+\-]+)", s)
    for p in parts:
        if p == "*": it = not it; continue
        if p.startswith("_") and len(p) > 1:
            out.append(f'<tspan baseline-shift="sub" font-size="{size*0.72:.1f}" font-style="{"italic" if it else "normal"}">{p[1:]}</tspan>'); continue
        if p: out.append(f'<tspan font-style="{"italic" if it else "normal"}">{p}</tspan>')
    return f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{fill}"{" font-weight=\"bold\"" if bold else ""}>{"".join(out)}</text>'
def box(x, y, w, h, c, lines, r=4, size=6.6, dash=False):
    f, s = COL[c]; o = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}" stroke="{s}" stroke-width="1"{" stroke-dasharray=\"3 2\"" if dash else ""}/>']
    n = len(lines); y0 = y + h / 2 - (n - 1) * (size * 0.62) + size * 0.34
    for k, l in enumerate(lines): o.append(tx(l, x + w / 2, y0 + k * size * 1.24, size))
    return "".join(o)
def arrow(x1, y1, x2, y2, dash=False, w=0.9):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#000" stroke-width="{w}"{" stroke-dasharray=\"2.5 2\"" if dash else ""} marker-end="url(#ah)"/>'
def path(d, dash=False):
    return f'<path d="{d}" fill="none" stroke="#000" stroke-width="0.9"{" stroke-dasharray=\"2.5 2\"" if dash else ""} marker-end="url(#ah)"/>'
S = []
S.append('<defs><marker id="ah" viewBox="0 0 6 6" refX="5.5" refY="3" markerWidth="5" markerHeight="5" orient="auto"><path d="M0,0 L6,3 L0,6 z" fill="#000"/></marker></defs>')
# panel letters
for l, x, y in (("a", 3, 9), ("b", 3, 98), ("c", 171, 98), ("d", 339, 98)): S.append(tx(l, x, y, 8.5, "start", bold=True))
# ---- panel a pipeline
bw, bh, y0, gap = 68, 40, 26, 14; xs = [10 + k * (bw + gap) for k in range(6)]
S.append(box(xs[0], y0, bw, bh, "k", ["Event *t*", "disagree *A_t*", "tariff *P_t*"]))
S.append(box(xs[1], y0, bw, bh, "g", ["Horizon pacing", "*q_t* = clip(*R_t* / ((*n*−*t*) *m_t*),", "0.02, 1)"], size=6.2))
S.append(box(xs[2], y0, bw, bh, "o", ["Evidence pausing", "on if *S_t* ≥ 0", "off if *S_t* < 0"]))
S.append(box(xs[3], y0, bw, bh, "b", ["Buy label if *A_t*=1,", "*U_t* < *q_t*, *R_t* ≥ π_max;", "*R* ← *R* − *P_t*"], size=6.0))
S.append(box(xs[4], y0, bw, bh, "y", ["Pending queue", "revealed *d_t* events", "after purchase"]))
S.append(box(xs[5], y0, bw, bh, "p", ["SR e-process", "alarm when", "*E_t* ≥ 1/α"]))
for k in range(5): S.append(arrow(xs[k] + bw, y0 + bh / 2, xs[k + 1], y0 + bh / 2))
# feedback: budget R_t from buy back to pacing (below), increments r_t from reveal back to pause statistic (above)
yb = y0 + bh + 11
S.append(path(f"M{xs[3]+bw/2},{y0+bh} V{yb} H{xs[1]+bw/2} V{y0+bh+1}", dash=True))
S.append(tx("remaining budget *R_t* (booked at purchase, so independent of delay)", (xs[1] + xs[3] + bw) / 2, yb + 8.5, 6.2))
ya = y0 - 9
S.append(path(f"M{xs[4]+bw/2},{y0} V{ya} H{xs[2]+bw/2} V{y0-1}", dash=True))
S.append(tx("revealed increments *r_t* update *S_t*", (xs[2] + xs[4] + bw) / 2 - 2, ya - 2.5, 6.2))
S.append(tx("hard cap: spend ≤ *B* on every path", 494, y0 + bh + 19, 6.2, "end"))
# ---- panel b: pacing
def axes(x, y, w, h, xl, yl):
    return (f'<line x1="{x}" y1="{y+h}" x2="{x+w}" y2="{y+h}" stroke="#000" stroke-width="0.7"/><line x1="{x}" y1="{y}" x2="{x}" y2="{y+h}" stroke="#000" stroke-width="0.7"/>'
            + tx(xl, x + w, y + h + 8, 6, "end") + tx(yl, x - 3, y + 3, 6, "end"))
bx, by, bw2, bh2 = 14, 112, 140, 28
S.append(f'<rect x="{bx+52}" y="{by-4}" width="26" height="{bh2+4}" fill="{COL["o"][0]}" opacity="0.8"/>')
S.append(axes(bx, by, bw2, bh2, "event *t*", ""))
S.append(f'<polyline points="{bx},{by+bh2-6} {bx+50},{by+bh2-6} {bx+54},{by+3} {bx+76},{by+3} {bx+80},{by+bh2-6} {bx+bw2},{by+bh2-6}" fill="none" stroke="{COL["o"][1]}" stroke-width="1.3"/>')
S.append(f'<polyline points="{bx},{by+4} {bx+50},{by+4} {bx+55},{by+bh2-3} {bx+76},{by+bh2-3} {bx+88},{by+9} {bx+bw2},{by+6}" fill="none" stroke="{COL["g"][1]}" stroke-width="1.3" stroke-dasharray="4 2"/>')
S.append(tx("*m_t*", bx + 66, by - 6, 6.6, fill=COL["o"][1]).replace(f'fill="{COL["o"][1]}"', f'fill="#8A5410"'))
S.append(tx("*q_t*", bx + bw2 - 12, by + 16, 6.6, fill="#3E7A2C"))
S.append(tx("A benign burst raises *m_t*, so the", bx + bw2 / 2, by + bh2 + 19, 6.2)); S.append(tx("rate per disagreement falls and the budget lasts.", bx + bw2 / 2, by + bh2 + 26.5, 6.2))
# ---- panel c: pausing
cx, cy = 182, 112
S.append(axes(cx, cy, bw2, bh2, "event *t*", ""))
S.append(f'<line x1="{cx}" y1="{cy+10}" x2="{cx+bw2}" y2="{cy+10}" stroke="#000" stroke-width="0.6" stroke-dasharray="2 2"/>' + tx("0", cx - 3, cy + 12.5, 6, "end"))
S.append(f'<rect x="{cx+48}" y="{cy+10}" width="40" height="{bh2-10}" fill="{COL["k"][0]}"/>')
S.append(tx("off", cx + 68, cy + 25, 6.2))
S.append(f'<polyline points="{cx},{cy+8} {cx+20},{cy+5} {cx+32},{cy+8} {cx+48},{cy+10} {cx+48},{cy+bh2-2} {cx+88},{cy+10} {cx+100},{cy+6} {cx+118},{cy+2} {cx+bw2},{cy+1}" fill="none" stroke="{COL["o"][1]}" stroke-width="1.3"/>')
S.append(tx("*S_t*", cx + 12, cy - 1.5, 6.6, fill="#8A5410"))
S.append(tx("−*h*", cx - 3, cy + bh2 - 1, 6, "end"))
S.append(tx("Benign evidence drives *S_t* below 0; acquisition", cx + bw2 / 2, cy + bh2 + 19, 6.2)); S.append(tx("stops (about *h*/*b* = 15 events) unless harm evidence returns.", cx + bw2 / 2, cy + bh2 + 26.5, 6.2))
# ---- panel d: delay timeline
dx, dy = 352, 124
S.append(f'<line x1="{dx}" y1="{dy+8}" x2="{dx+142}" y2="{dy+8}" stroke="#000" stroke-width="0.7"/>' + tx("event clock", dx + 142, dy + 3, 6, "end"))
for k, t in enumerate((10, 34, 58, 94)): S.append(f'<line x1="{dx+t}" y1="{dy+5}" x2="{dx+t}" y2="{dy+11}" stroke="#000" stroke-width="0.7"/>')
S.append(tx("purchase", dx + 34, dy + 19, 6.4)); S.append(f'<rect x="{dx+29}" y="{dy-2}" width="10" height="7" rx="2" fill="{COL["b"][0]}" stroke="{COL["b"][1]}" stroke-width="0.9"/>')
S.append(f'<rect x="{dx+53}" y="{dy-2}" width="10" height="7" rx="2" fill="{COL["b"][0]}" stroke="{COL["b"][1]}" stroke-width="0.9"/>')
S.append(f'<rect x="{dx+89}" y="{dy-2}" width="10" height="7" rx="2" fill="{COL["y"][0]}" stroke="{COL["y"][1]}" stroke-width="0.9"/>')
S.append(tx("reveal", dx + 94, dy + 19, 6.4))
S.append(path(f"M{dx+34},{dy-3} Q{dx+64},{dy-18} {dx+94},{dy-3}"))
S.append(tx("*d_t*", dx + 64, dy - 14, 6.4))
S.append(tx("The budget is spent at purchase; the e-process", dx + 71, dy + 33, 6.2)); S.append(tx("sees labels at reveal, in event order.", dx + 71, dy + 40.5, 6.2))
# note box
S.append(f'<rect x="10" y="150" width="0" height="0"/>')
svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 504 172" width="504pt" height="172pt" font-family="Arial, Helvetica, sans-serif">{"".join(S)}</svg>'
open("fig_method.html", "w").write(f'<!doctype html><html><head><meta charset="utf-8"><style>@page{{size:504pt 172pt;margin:0}}html,body{{margin:0;padding:0;background:#fff}}svg{{display:block}}</style></head><body>{svg}</body></html>')
