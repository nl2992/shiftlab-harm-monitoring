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
for l, x, y in (("a", 3, 9), ("b", 3, 106), ("c", 171, 106), ("d", 339, 106)): S.append(tx(l, x, y, 8.5, "start", bold=True))
# ---- panel a pipeline (with icons)
bw, bh, y0, gap = 68, 48, 26, 14; xs = [10 + k * (bw + gap) for k in range(6)]
def ico(k, cx, cy):
    D = "#000"; o = []
    if k == 0:  # stream of events: filled = disagreement, size = tariff
        for i, (dx, r, on) in enumerate(((-26, 2.2, 0), (-17, 2.2, 1), (-8, 2.2, 0), (1, 3.2, 1), (10, 2.2, 0), (19, 2.9, 1), (28, 2.2, 0))):
            o.append(f'<circle cx="{cx+dx}" cy="{cy}" r="{r}" fill="{"#4D4D4D" if on else "#FFFFFF"}" stroke="#4D4D4D" stroke-width="0.8"/>')
        o.append(f'<line x1="{cx-32}" y1="{cy+6}" x2="{cx+32}" y2="{cy+6}" stroke="#4D4D4D" stroke-width="0.7" marker-end="url(#ah)"/>')
    if k == 1:  # budget gauge with horizon ticks
        o.append(f'<rect x="{cx-26}" y="{cy-4}" width="52" height="8" rx="2" fill="#fff" stroke="{COL["g"][1]}" stroke-width="0.9"/><rect x="{cx-26}" y="{cy-4}" width="33" height="8" rx="2" fill="{COL["g"][1]}"/>')
        for i in range(1, 5): o.append(f'<line x1="{cx-26+i*10.4}" y1="{cy+4}" x2="{cx-26+i*10.4}" y2="{cy+7.5}" stroke="{COL["g"][1]}" stroke-width="0.7"/>')
        o.append(tx("*R_t*", cx - 10, cy - 6.5, 5.6, fill="#2F6B1F")); o.append(tx("*n*−*t* left", cx + 17, cy + 13, 5.4, fill="#2F6B1F"))
    if k == 2:  # toggle
        o.append(f'<rect x="{cx-26}" y="{cy-5}" width="22" height="10" rx="5" fill="{COL["o"][1]}"/><circle cx="{cx-10}" cy="{cy}" r="3.6" fill="#fff"/>')
        o.append(tx("on", cx - 15, cy + 13, 5.6, fill="#8A5410"))
        o.append(f'<rect x="{cx+6}" y="{cy-5}" width="22" height="10" rx="5" fill="#fff" stroke="{COL["o"][1]}" stroke-width="0.9"/><circle cx="{cx+10}" cy="{cy}" r="3.6" fill="{COL["o"][1]}"/>')
        o.append(tx("off", cx + 17, cy + 13, 5.6, fill="#8A5410"))
    if k == 3:  # coin and label
        o.append(f'<circle cx="{cx-14}" cy="{cy}" r="6" fill="{COL["b"][0]}" stroke="{COL["b"][1]}" stroke-width="1"/>' + tx("*P*", cx - 14, cy + 2.3, 6.4))
        o.append(f'<line x1="{cx-5}" y1="{cy}" x2="{cx+5}" y2="{cy}" stroke="#000" stroke-width="0.8" marker-end="url(#ah)"/>')
        o.append(f'<path d="M{cx+8},{cy-5} h14 l5,5 l-5,5 h-14 z" fill="{COL["b"][0]}" stroke="{COL["b"][1]}" stroke-width="1"/><circle cx="{cx+24}" cy="{cy}" r="1" fill="{COL["b"][1]}"/>' + tx("label", cx + 14, cy + 2.2, 5.4))
    if k == 4:  # queue with clock
        for i in range(4): o.append(f'<rect x="{cx-26+i*10}" y="{cy-4}" width="8" height="8" rx="1.5" fill="{COL["y"][0] if i<3 else "#fff"}" stroke="{COL["y"][1]}" stroke-width="0.9"/>')
        o.append(f'<circle cx="{cx+24}" cy="{cy}" r="6" fill="#fff" stroke="{COL["y"][1]}" stroke-width="1"/><path d="M{cx+24},{cy-3.5} V{cy} L{cx+27},{cy+1.8}" fill="none" stroke="#000" stroke-width="0.8"/>')
    if k == 5:  # e-process wealth path crossing 1/alpha
        o.append(f'<line x1="{cx-28}" y1="{cy-5}" x2="{cx+28}" y2="{cy-5}" stroke="{COL["p"][1]}" stroke-width="0.8" stroke-dasharray="2 1.5"/>' + tx("1/α", cx + 28, cy - 7, 5.4, "end", fill="#4B2F80"))
        o.append(f'<polyline points="{cx-28},{cy+6} {cx-18},{cy+3} {cx-9},{cy+4.5} {cx+1},{cy} {cx+9},{cy-2} {cx+17},{cy-6.5}" fill="none" stroke="{COL["p"][1]}" stroke-width="1.3"/><circle cx="{cx+17}" cy="{cy-6.5}" r="2.6" fill="#C0392B"/>')
    return "".join(o)
heads = [("Event stream", "*A_t*, tariff *P_t*", "k"), ("Horizon pacing", "*q_t* = clip(*R_t*/((*n*−*t*)*m_t*))", "g"), ("Evidence pausing", "on if *S_t* ≥ 0", "o"), ("Buy label", "if *A_t*=1, *U_t* < *q_t*", "b"), ("Pending queue", "revealed after *d_t* events", "y"), ("SR e-process", "alarm at *E_t* ≥ 1/α", "p")]
for k, (h1, h2, c) in enumerate(heads):
    S.append(box(xs[k], y0, bw, bh, c, []))
    S.append(ico(k, xs[k] + bw / 2, y0 + 15))
    S.append(tx(h1, xs[k] + bw / 2, y0 + 34, 6.8, bold=True)); S.append(tx(h2, xs[k] + bw / 2, y0 + 42, 5.5 if k == 1 else 5.9))
for k in range(5): S.append(arrow(xs[k] + bw, y0 + bh / 2, xs[k + 1], y0 + bh / 2))
yb = y0 + bh + 10
S.append(path(f"M{xs[3]+bw/2},{y0+bh} V{yb} H{xs[1]+bw/2} V{y0+bh+1}", dash=True))
S.append(tx("remaining budget *R_t* (booked at purchase, so independent of delay)", (xs[1] + xs[3] + bw) / 2, yb + 8.5, 6.2))
ya = y0 - 9
S.append(path(f"M{xs[4]+bw/2},{y0} V{ya} H{xs[2]+bw/2} V{y0-1}", dash=True))
S.append(tx("revealed increments *r_t* update *S_t*", (xs[2] + xs[4] + bw) / 2 - 2, ya - 2.5, 6.2))
S.append(f'<rect x="{xs[4]-6}" y="{yb-1}" width="{xs[5]+bw-xs[4]+6}" height="15" rx="4" fill="#FBE4E4" stroke="#C97B7B" stroke-width="0.8"/>')
S.append(tx("Hard cap: buy only if *R_t* ≥ π_max, so spend ≤ *B* on every path", (xs[4] - 6 + xs[5] + bw) / 2, yb + 9, 5.6, italic=False))
# ---- panel b: pacing
def axes(x, y, w, h, xl, yl):
    return (f'<line x1="{x}" y1="{y+h}" x2="{x+w}" y2="{y+h}" stroke="#000" stroke-width="0.7"/><line x1="{x}" y1="{y}" x2="{x}" y2="{y+h}" stroke="#000" stroke-width="0.7"/>'
            + tx(xl, x + w, y + h + 8, 6, "end") + tx(yl, x - 3, y + 3, 6, "end"))
bx, by, bw2, bh2 = 14, 119, 140, 22
S.append(f'<rect x="{bx+52}" y="{by-4}" width="26" height="{bh2+4}" fill="{COL["o"][0]}" opacity="0.8"/>')
S.append(axes(bx, by, bw2, bh2, "event *t*", ""))
S.append(f'<polyline points="{bx},{by+bh2-6} {bx+50},{by+bh2-6} {bx+54},{by+3} {bx+76},{by+3} {bx+80},{by+bh2-6} {bx+bw2},{by+bh2-6}" fill="none" stroke="{COL["o"][1]}" stroke-width="1.3"/>')
S.append(f'<polyline points="{bx},{by+4} {bx+50},{by+4} {bx+55},{by+bh2-3} {bx+76},{by+bh2-3} {bx+88},{by+9} {bx+bw2},{by+6}" fill="none" stroke="{COL["g"][1]}" stroke-width="1.3" stroke-dasharray="4 2"/>')
S.append(tx("*m_t*", bx + 66, by - 6, 6.6, fill=COL["o"][1]).replace(f'fill="{COL["o"][1]}"', f'fill="#8A5410"'))
S.append(tx("*q_t*", bx + bw2 - 12, by + 16, 6.6, fill="#3E7A2C"))
S.append(tx("Burst raises *m_t*, lowers *q_t*", bx + bw2 / 2, by + bh2 + 19, 6.4))
# ---- panel c: pausing
cx, cy = 182, 119
S.append(axes(cx, cy, bw2, bh2, "event *t*", ""))
S.append(f'<line x1="{cx}" y1="{cy+10}" x2="{cx+bw2}" y2="{cy+10}" stroke="#000" stroke-width="0.6" stroke-dasharray="2 2"/>' + tx("0", cx - 3, cy + 12.5, 6, "end"))
S.append(f'<rect x="{cx+48}" y="{cy+10}" width="40" height="{bh2-10}" fill="{COL["k"][0]}"/>')
S.append(tx("off", cx + 60, cy + 15, 6.0))
S.append(f'<polyline points="{cx},{cy+8} {cx+20},{cy+5} {cx+32},{cy+8} {cx+48},{cy+10} {cx+48},{cy+bh2-3} {cx+88},{cy+10} {cx+100},{cy+6} {cx+118},{cy+2} {cx+bw2},{cy+1}" fill="none" stroke="{COL["o"][1]}" stroke-width="1.3"/>')
S.append(tx("*S_t*", cx + 12, cy - 1.5, 6.6, fill="#8A5410"))
S.append(tx("−*h*", cx - 3, cy + bh2 - 1, 6, "end"))
S.append(tx("Benign evidence pauses acquisition", cx + bw2 / 2, cy + bh2 + 19, 6.4))
# ---- panel d: delay timeline
dx, dy = 352, 128
S.append(f'<line x1="{dx}" y1="{dy+8}" x2="{dx+142}" y2="{dy+8}" stroke="#000" stroke-width="0.7"/>' + tx("event clock", dx + 142, dy + 3, 6, "end"))
for k, t in enumerate((10, 34, 58, 94)): S.append(f'<line x1="{dx+t}" y1="{dy+5}" x2="{dx+t}" y2="{dy+11}" stroke="#000" stroke-width="0.7"/>')
S.append(tx("purchase", dx + 34, dy + 19, 6.4)); S.append(f'<rect x="{dx+29}" y="{dy-2}" width="10" height="7" rx="2" fill="{COL["b"][0]}" stroke="{COL["b"][1]}" stroke-width="0.9"/>')
S.append(f'<rect x="{dx+53}" y="{dy-2}" width="10" height="7" rx="2" fill="{COL["b"][0]}" stroke="{COL["b"][1]}" stroke-width="0.9"/>')
S.append(f'<rect x="{dx+89}" y="{dy-2}" width="10" height="7" rx="2" fill="{COL["y"][0]}" stroke="{COL["y"][1]}" stroke-width="0.9"/>')
S.append(tx("reveal", dx + 94, dy + 19, 6.4))
S.append(path(f"M{dx+34},{dy-3} Q{dx+64},{dy-18} {dx+94},{dy-3}"))
S.append(tx("*d_t*", dx + 64, dy - 14, 6.4))
S.append(tx("Spend at purchase, evidence at reveal", dx + 71, dy + 33, 6.4))
# ---- panel e: running example
ey, ex0, ew = 198, 30, 440
S.append(tx("e", 3, 170, 8.5, "start", bold=True)); S.append(tx("Illustration of the Fig. 1 setting: budget left along a stream with a benign burst, then a regression", 14, 170, 6.6, "start"))
seg = [(0, 0.28, "k", ""), (0.28, 0.52, "o", "benign burst"), (0.52, 0.72, "k", ""), (0.72, 1.0, "p", "regression")]
for a0, a1, c, lab in seg:
    S.append(f'<rect x="{ex0+a0*ew}" y="{ey}" width="{(a1-a0)*ew}" height="9" fill="{COL[c][0]}" stroke="{COL[c][1]}" stroke-width="0.8"/>')
    if lab: S.append(tx(lab, ex0 + (a0 + a1) / 2 * ew, ey + 6.8, 6.0))
S.append(f'<line x1="{ex0}" y1="{ey+9}" x2="{ex0+ew+14}" y2="{ey+9}" stroke="#000" stroke-width="0.8" marker-end="url(#ah)"/>' + tx("event *t*", ex0 + ew + 14, ey + 17.5, 6, "end"))
X = lambda f: ex0 + f * ew
top, bot = ey - 22, ey - 3
S.append(f'<line x1="{ex0}" y1="{top-2}" x2="{ex0}" y2="{bot+2}" stroke="#000" stroke-width="0.7"/>' + tx("full", ex0 - 3, top + 2, 5.6, "end") + tx("empty", ex0 - 3, bot + 2, 5.6, "end"))
Y = lambda f: bot - f * (bot - top)
S.append(f'<polyline points="{X(0)},{Y(1.0)} {X(0.28)},{Y(1.0)} {X(0.40)},{Y(0.6)} {X(0.52)},{Y(0.23)} {X(0.72)},{Y(0.23)} {X(1.0)},{Y(0.2)}" fill="none" stroke="#9A9A9A" stroke-width="1.4" stroke-dasharray="3 2"/>')
S.append(f'<polyline points="{X(0)},{Y(1.0)} {X(0.28)},{Y(1.0)} {X(0.52)},{Y(0.78)} {X(0.72)},{Y(0.73)} {X(0.93)},{Y(0.6)}" fill="none" stroke="{COL["g"][1]}" stroke-width="1.5"/>')
S.append(tx("HPP (about 0.73 left at onset)", X(0.60), Y(0.92), 6.2, "start", fill="#3E7A2C")); S.append(tx("DE-CuSum-style pausing (about 0.23)", X(0.56), Y(0.36), 6.2, "start", fill="#6E6E6E"))
S.append(f'<circle cx="{X(0.93)}" cy="{ey+4.5}" r="2.6" fill="#C0392B"/>' + tx("alarm", X(0.93), ey + 17.5, 6.0, fill="#9B2C20"))
# note box
S.append(f'<rect x="10" y="150" width="0" height="0"/>')
svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 504 220" width="504pt" height="220pt" font-family="Arial, Helvetica, sans-serif">{"".join(S)}</svg>'
open("fig_method.html", "w").write(f'<!doctype html><html><head><meta charset="utf-8"><style>@page{{size:504pt 220pt;margin:0}}html,body{{margin:0;padding:0;background:#fff}}svg{{display:block}}</style></head><body>{svg}</body></html>')
