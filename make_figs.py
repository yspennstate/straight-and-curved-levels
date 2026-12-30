"""Draws the figures of the paper as TikZ files in figs/. Standard library only."""
import math, os
os.makedirs("figs", exist_ok=True)
S, C, PI = math.sin, math.cos, math.pi


def save(name, body, opts="scale=1"):
    with open(f"figs/{name}.tex", "w", newline="\n") as fh:
        fh.write("\\begin{tikzpicture}[%s,line cap=round,line join=round]\n%s\n\\end{tikzpicture}%%\n" % (opts, "\n".join(body)))


def path(pts, style=""):
    return "\\draw[%s] %s;" % (style, " -- ".join("(%.4f,%.4f)" % p for p in pts))


def clip_line(a, th, x0=0, y0=0, w=1.0):
    """chord of the square [x0,x0+w]x[y0,y0+w] on the line u_th.z = a"""
    n = (C(th), S(th)); d = (-n[1], n[0]); p = (a * n[0], a * n[1])
    lo, hi = -1e9, 1e9
    for k, (m, M) in enumerate(((x0, x0 + w), (y0, y0 + w))):
        if abs(d[k]) < 1e-12:
            if not m <= p[k] <= M:
                return None
            continue
        t1, t2 = sorted(((m - p[k]) / d[k], (M - p[k]) / d[k]))
        lo, hi = max(lo, t1), min(hi, t2)
    if hi - lo < 1e-3:
        return None
    return (p[0] + lo * d[0], p[1] + lo * d[1]), (p[0] + hi * d[0], p[1] + hi * d[1])


# 1 levels -------------------------------------------------------------
body = []
W, gap = 2.9, 0.9


def panel(ix, iy, polys, cap):
    ox, oy = ix * (W + gap), -iy * (W + 0.85)
    body.append("\\begin{scope}[shift={(%.3f,%.3f)}]" % (ox, oy))
    body.append("\\begin{scope}\\clip (0,0) rectangle (%.2f,%.2f);" % (W, W))
    for p in polys:
        body.append(path([(W * x, W * y) for x, y in p], "gray!70!black,thin"))
    body.append("\\end{scope}")
    body.append("\\draw[thick] (0,0) rectangle (%.2f,%.2f);" % (W, W))
    body.append("\\node[below,font=\\footnotesize] at (%.2f,0) {%s};" % (W / 2, cap))
    body.append("\\end{scope}")


th = 1.1
panel(0, 0, [list(c) for k in range(-10, 20) if (c := clip_line(k * 0.1 + .03, th))], "$ax+by$")
cx, cy = -0.35, 0.3
panel(1, 0, [[(cx, cy), (cx + 3 * C(t), cy + 3 * S(t))] for t in [-0.8 + 0.1 * k for k in range(20)]], "angle about a point")
sheet = []
for k in range(0, 40):
    y0 = -1.2 + 0.09 * k          # height at x = 0, slope a function of height
    m = 0.9 * (y0 + 0.2) / 1.4 + 0.15 * y0 * y0 * 0.6
    sheet.append([(0, y0), (1, y0 + m)])
panel(2, 0, sheet, "tangents of a curve")
circ = [[(cx + r * C(t), cy + r * S(t)) for t in [-1.6 + 0.05 * i for i in range(65)]] for r in [0.4 + 0.1 * k for k in range(13)]]
panel(0, 1, circ, "distance to a point")
hyp = [[(x, c / x) for x in [0.012 + 0.02 * i for i in range(52)]] for c in [0.02 + 0.09 * k for k in range(11)]]
panel(1, 1, hyp, "$xy$")
par = [[(x, c + 0.5 * x * x) for x in [0.05 * i for i in range(21)]] for c in [-0.5 + 0.1 * k for k in range(16)]]
panel(2, 1, par, "$y-x^2/2$")
save("levels", body)

# 2 retained interval ----------------------------------------------------
b = []
Q = 2.6
p = (-1.9, 0.9)
b.append("\\begin{scope}\\clip (0,0) rectangle (%g,%g);" % (Q, Q))
rmin, rmax, e = 1.9, math.hypot(Q + 1.9, Q - 0.9), 0.4
pts1 = [(p[0] + (rmin + e) * C(t), p[1] + (rmin + e) * S(t)) for t in [-1.2 + .02 * i for i in range(121)]]
pts2 = [(p[0] + (rmax - e) * C(t), p[1] + (rmax - e) * S(t)) for t in [1.2 - .02 * i for i in range(121)]]
b.append("\\fill[gray!25] " + " -- ".join("(%.3f,%.3f)" % q for q in pts1 + pts2) + " -- cycle;")
b.append(path(pts1, "dashed")); b.append(path(pts2, "dashed")); b.append("\\end{scope}")
b.append("\\draw[thick] (0,0) rectangle (%g,%g);" % (Q, Q))
b.append("\\fill (%.2f,%.2f) circle (1.5pt) node[below] {$p$};" % p)
for r, lab, sh in ((rmin, "\\min_QF_p", -0.02), (rmax, "\\max_QF_p", 0)):
    pass
b.append("\\draw[->] (%.2f,%.2f) -- node[above,font=\\footnotesize] {$\\min_QF_p+\\varepsilon$} (%.3f,%.3f);" % (p[0], p[1], p[0] + rmin + e, p[1]))
a = -0.17
b.append("\\draw[->] (%.2f,%.2f) -- node[below,sloped,pos=0.32,font=\\footnotesize] {$\\max_QF_p-\\varepsilon$} (%.3f,%.3f);" % (p[0], p[1], p[0] + (rmax - e) * C(a), p[1] + (rmax - e) * S(a)))
b.append("\\node at (%.2f,%.2f) {$Q$};" % (Q - 0.25, Q - 0.25))
save("retained", b, "scale=1.35")

# 3 chart: one level, witnesses with prescribed normal -------------------
b = []
lev = lambda x: 0.35 * x * x
b.append(path([(x, lev(x)) for x in [-2.4 + .1 * i for i in range(49)]], "thick"))
for x in (-1.7, -0.6, 0.5, 1.6):
    n = (-0.7 * x, 1.0); L = math.hypot(*n); n = (n[0] / L, n[1] / L); t = (n[1], -n[0])
    b.append(path([(x - 0.55 * t[0], lev(x) - 0.55 * t[1]), (x + 0.55 * t[0], lev(x) + 0.55 * t[1])], "dashed"))
    b.append("\\draw[->] (%.3f,%.3f) -- (%.3f,%.3f);" % (x, lev(x), x + 0.75 * n[0], lev(x) + 0.75 * n[1]))
    b.append("\\fill (%.3f,%.3f) circle (1.3pt);" % (x, lev(x)))
b.append("\\node[right] at (2.4,%.3f) {$g=s$};" % lev(2.4))
b.append("\\node[above] at (0.35,0.85) {$u_\\varphi$};")
b.append("\\node[below] at (0.5,0) {$g=s$};")
save("chart", b, "scale=1.15")

# 4 line space -------------------------------------------------------------
b = []
sx, sy, M = 2.6, 0.62, 9
X = lambda t: sx * t
b.append("\\fill[gray!20] (0,%.3f) rectangle (%.3f,%.3f);" % (-math.sqrt(2) * sy, X(PI), math.sqrt(2) * sy))
b.append("\\draw[->] (0,0) -- (%.3f,0) node[right] {$\\varphi$};" % (X(PI) + 0.3))
b.append("\\draw[->] (0,-1.6) -- (0,1.7) node[above] {$u_\\varphi\\cdot w$};")
b.append("\\node[left,font=\\footnotesize] at (0,%.3f) {$2$};\\node[left,font=\\footnotesize] at (0,%.3f) {$-2$};" % (2 * sy, -2 * sy))
b.append(path([(X(PI * i / 400), sy * 2 * S(M * PI * i / 400)) for i in range(401)], "thick"))
b.append(path([(X(2.05), -1.5), (X(2.05), 1.5)], "dashed,semithick"))
c0 = (0.9, 0.35)
b.append(path([(X(PI * i / 100), sy * (c0[0] * C(PI * i / 100) + c0[1] * S(PI * i / 100))) for i in range(101)], "dotted,very thick"))
b.append("\\node[below,font=\\footnotesize] at (%.3f,-1.5) {parallel lines};" % X(2.05))
b.append("\\node[font=\\footnotesize,right] at (%.3f,%.3f) {lines through a point};" % (X(PI) + 0.05, -sy * 0.9 - 0.12))
save("linespace", b, "scale=1.2")

# 5 sweep of directions ---------------------------------------------------
b = []
th, al, R = math.radians(70), math.radians(18), 1.9
lo, hi = th - PI / 2 + al, th + PI / 2 - al
arc = lambda a1, a2, r: [(r * C(a1 + (a2 - a1) * i / 40), r * S(a1 + (a2 - a1) * i / 40)) for i in range(41)]
b.append("\\fill[gray!25] (0,0) -- " + " -- ".join("(%.3f,%.3f)" % q for q in arc(lo, hi, R)) + " -- cycle;")
b.append("\\draw[->,thick] (0,0) -- (%.3f,%.3f) node[above] {$\\nabla g(z)$};" % (2.4 * C(th), 2.4 * S(th)))
b.append(path([(2.3 * C(th + PI / 2), 2.3 * S(th + PI / 2)), (-2.3 * C(th + PI / 2), -2.3 * S(th + PI / 2))], "dashed"))
b.append("\\node[right,font=\\footnotesize] at (%.3f,%.3f) {level direction};" % (-2.3 * C(th + PI / 2), -2.3 * S(th + PI / 2)))
for bb in (lo, hi):
    b.append(path([(0, 0), (R * C(bb), R * S(bb))], ""))
b.append(path(arc(lo, hi, 1.1), "->"))
b.append("\\node[font=\\footnotesize] at (%.3f,%.3f) {$\\beta$};" % (1.35 * C(lo + .5), 1.35 * S(lo + .5)))
b.append(path(arc(th - PI / 2, lo, 1.6), ""))
mid = th - PI / 2 + al / 2
b.append("\\node[font=\\footnotesize] at (%.3f,%.3f) {$\\alpha/2$};" % (2.15 * C(mid + .02), 2.15 * S(mid + .02)))
b.append("\\fill (0,0) circle (1.4pt) node[below left] {$z$};")
save("sweep", b, "scale=1.25")

# 6 one step ---------------------------------------------------------------
b = []
beta, de, H = 0.0, 0.42, 0.55
b.append(path([(0, 0), (6, 0)], "thick"))
for k in range(4):
    m = 0.75 + 1.5 * k; l = 0.75 * (1 + H * de)
    b.append(path([(m - l * C(de), -l * S(de)), (m + l * C(de), l * S(de))], "semithick,dashed"))
    b.append("\\fill (%.3f,0) circle (1.3pt);" % m)
for x in (0, 1.5, 3, 4.5, 6):
    b.append("\\draw (%.2f,-0.09) -- (%.2f,0.09);" % (x, x))
for y in (-0.55, 0.55):
    pass
b.append("\\draw[->,semithick] (7.1,-0.45) -- (7.55,0.55) node[right] {$\\nabla g$};")
b.append("\\draw[<->] (0,-0.62) -- node[below,font=\\footnotesize] {$2\\ell$} (1.5,-0.62);")
save("step", b, "scale=1.1")


# 7 stages ------------------------------------------------------------------
def evolve(seg, angles, H, parts):
    cur = [seg]; out = [cur]
    for a0, a1, n in zip(angles, angles[1:], parts):
        d = a1 - a0; nxt = []
        for (mx, my, l) in cur:
            for k in range(n):
                s = -l + (2 * k + 1) * l / n
                nxt.append((mx + s * C(a0), my + s * S(a0), l / n * (1 + H * d)))
        cur = nxt; out.append(cur)
    return out


angs = [math.radians(a) for a in (-55, -20, 20, 55)]
st = evolve((0, 0, 1.0), angs, 0.45, (5, 5, 5))
b = []
for i, (cur, a) in enumerate(zip(st, angs)):
    b.append("\\begin{scope}[shift={(%.2f,0)}]" % (i * 3.1))
    for (mx, my, l) in cur:
        b.append(path([(mx - l * C(a), my - l * S(a)), (mx + l * C(a), my + l * S(a))], "semithick" if i < 2 else "thin"))
    b.append("\\node[font=\\footnotesize] at (0,-1.75) {stage %d};" % i)
    b.append("\\end{scope}")
save("stages", b, "scale=1.2")

# 8 matching direction --------------------------------------------------------
b = []
cur, a = st[1], angs[1]


def shadow(cur, a, k, off):
    """project along direction k onto a line at distance off below"""
    n = (-S(k), C(k)); iv = []
    for (mx, my, l) in cur:
        v = [n[0] * (mx + s * l * C(a)) + n[1] * (my + s * l * S(a)) for s in (-1, 1)]
        iv.append((min(v), max(v)))
    return n, iv


for ox, k in ((0, a), (5.2, a + 1.15)):
    b.append("\\begin{scope}[shift={(%.2f,0)}]" % ox)
    for (mx, my, l) in cur:
        b.append(path([(mx - l * C(a), my - l * S(a)), (mx + l * C(a), my + l * S(a))], "thick"))
    n, iv = shadow(cur, a, k, 0)
    d = (C(k), S(k)); o = 1.75
    P = lambda t: (t * n[0] + o * d[0], t * n[1] + o * d[1])
    b.append(path([P(-1.35), P(1.35)], "thin"))
    for (u, v) in iv:
        b.append(path([P(u - 0.012), P(v + 0.012)], "line width=3pt,line cap=butt"))
    for (mx, my, l) in cur[::2]:
        t = n[0] * mx + n[1] * my
        b.append(path([(mx, my), P(t)], "dotted"))
    b.append("\\end{scope}")
save("shadow", b, "scale=1.1")

# 9 nested neighbourhoods -------------------------------------------------------
b = []
a0, a1 = 0.0, 0.5
st2 = evolve((0, 0, 1.6), [a0, a1], 0.4, (8,))
r = 0.24
b.append("\\draw[fill=gray!15,rounded corners=%.2fcm] (%.3f,%.3f) rectangle (%.3f,%.3f);" % (r * 1.6, -1.6 - r, -r, 1.6 + r, r))
b.append(path([(-1.6, 0), (1.6, 0)], "dashed"))
for (mx, my, l) in st2[1]:
    b.append(path([(mx - l * C(a1), my - l * S(a1)), (mx + l * C(a1), my + l * S(a1))], "thick"))
b.append("\\draw[<->] (1.95,0) -- node[right,font=\\footnotesize] {$r$} (1.95,%.3f);" % r)
save("nested", b, "scale=1.7")

# 10 network ----------------------------------------------------------------------
b = []
pts = [(0.35 + 0.65 * i, 0.35 + 0.65 * j) for i in range(4) for j in range(4)]
c = (1.325, 1.325)
b.append("\\draw[thick] (0,0) rectangle (2.65,2.65);")
for q in pts:
    b.append(path([c, q], "")); b.append("\\fill (%.3f,%.3f) circle (1.2pt);" % q)
b.append("\\node[right] at (2.65,2.4) {$q$};")
b.append("\\begin{scope}[shift={(4.6,0.4)}]")
A, B = (0, 0), (2.4, 1.5); L = math.hypot(2.4, 1.5); t = 0.42
b.append(path([A, B], "thick"))
n = int(math.ceil(2 * L / t))
for i in range(n + 1):
    x, y = A[0] + (B[0] - A[0]) * i / n, A[1] + (B[1] - A[1]) * i / n
    h = t / (2 * math.sqrt(2))
    b.append("\\draw[thin] (%.3f,%.3f) rectangle (%.3f,%.3f);" % (x - h, y - h, x + h, y + h))
b.append("\\end{scope}")
save("network", b, "scale=1.15")

# 11 witness after each step ---------------------------------------------------------
b = []
b.append("\\draw[thick] (0,0) rectangle (3.4,2.4);\\node[below right] at (0,2.4) {$S$};")
b.append(path([(x, 0.35 + 0.16 * (x) ** 2) for x in [0.1 + .1 * i for i in range(33)]], "dashed"))
b.append("\\node[font=\\footnotesize] at (3.0,1.35) {$g=s$};")
sq = []
for (x, y, h) in ((0.55, 1.75, .13), (0.95, 0.5, .13), (1.25, 0.62, .13), (1.6, 0.72, .13), (1.95, 0.93, .13), (2.9, 0.4, .13), (2.6, 2.0, .13), (0.4, 0.95, .13), (1.75, 1.7, .13)):
    b.append("\\draw[fill=gray!30] (%.2f,%.2f) rectangle (%.2f,%.2f);" % (x - h, y - h, x + h, y + h))
b.append("\\fill (1.58,%.3f) circle (1.4pt);" % (0.35 + .16 * 1.58 ** 2))
b.append("\\draw[->] (4.0,0.55) node[right,font=\\footnotesize] {witness in $\\operatorname{int}W$} -- (1.68,0.74);")
save("witness", b, "scale=1.15")

# 12 straight pair --------------------------------------------------------------------
b = []
b.append("\\draw (0,0) circle (2);\\draw[dashed] (0,0) circle (1);")
f0 = lambda s: -0.10 * s  # tilt
for s in [-1.6 + 0.4 * k for k in range(9)]:
    m = f0(s); y0 = s
    # chord of the disc radius 2 on y = y0 + m x
    A_, B_, C_ = 1 + m * m, 2 * m * y0, y0 * y0 - 4
    D = math.sqrt(B_ * B_ - 4 * A_ * C_)
    x1, x2 = (-B_ - D) / (2 * A_), (-B_ + D) / (2 * A_)
    b.append(path([(x1, y0 + m * x1), (x2, y0 + m * x2)], "thin"))
b.append(path([(0, -2), (0, 2)], "thick"))
b.append("\\fill (0,0) circle (1.4pt);\\node[below right] at (0,0) {$c$};")
b.append("\\draw[->,thick] (0,0) -- (0,0.72) node[right,yshift=-3pt] {$\\nu$};")
b.append("\\node at (1.75,1.6) {$U$};\\node at (-0.85,0.98) {$U'$};")
b.append("\\fill (0.62,0.6) circle (1.4pt);\\node[right] at (0.62,0.62) {$w$};")
save("pair", b, "scale=1.25")

# 13 gauges ------------------------------------------------------------------------------
b = []
r = lambda k: -(2.0 ** k)  # log2 of r_k


def lg(k, t, par):  # value log2 h at log2 t between nodes k and k+1
    lt, lt1 = r(k), r(k + 1)
    v = lambda kk: r(kk + 1) if (kk % 2 == 0) == par else r(kk)
    a_, b_ = v(k), v(k + 1)          # log2 values at nodes r_k > r_{k+1}
    # linear interpolation in t
    T, T0, T1 = 2.0 ** t, 2.0 ** lt, 2.0 ** lt1
    lam = (T - T1) / (T0 - T1)
    return math.log2(lam * 2.0 ** a_ + (1 - lam) * 2.0 ** b_)


for par, sty in ((True, "thick"), (False, "thick,dashed")):
    pts = []
    for k in range(1, 5):
        for i in range(61):
            x = k + i / 60.0
            t = -(2.0 ** x)
            pts.append((1.45 * (x - 1), 0.75 * (math.log2(-lg(k, t, par)) - 1)))
    b.append(path(pts, sty))
b.append(path([(0, 0), (1.45 * 4, 0.75 * 4)], "dotted,semithick"))
b.append("\\draw[->] (0,0) -- (6.4,0) node[right,font=\\footnotesize] {$k$};\\draw[->] (0,0) -- (0,4.2) node[left,font=\\footnotesize] {$\\log_2\\log_2(1/h)$};")
for k in range(1, 6):
    b.append("\\draw (%.3f,-0.06) node[below,font=\\footnotesize] {%d} -- (%.3f,0.06);" % (1.45 * (k - 1), k, 1.45 * (k - 1)))
b.append("\\node[font=\\footnotesize] at (3.75,1.55) {$h=t$};")
save("gauges", b)

# 14 circles -----------------------------------------------------------------------------
b = []
b.append("\\draw (0,0) circle (0.5);\\fill (0,0) circle (1.2pt) node[below] {$z_j$};")
b.append("\\draw (3.2,0) circle (0.5);\\fill (3.2,0) circle (1.2pt);")
b.append("\\fill (3.45,0.25) circle (1.4pt) node[above right] {$p$};\\fill (0.25,0.25) circle (1.4pt);")
b.append(path([(3.45, 0.25), (0.25, 0.25)], "dashed"))
b.append(path([(3.45 - 3.2 * C(t), 0.25 + 3.2 * S(t)) for t in [-0.4 + .02 * i for i in range(41)]], "thick"))
b.append("\\node[above,font=\\footnotesize] at (1.8,0.25) {$\\varrho$};")
b.append("\\node[right,font=\\footnotesize] at (3.75,-0.3) {centres $p$};")
save("circles", b, "scale=1.2")
# 15 map of the proof
b = []
box = "\\node[draw,align=center,font=\\footnotesize,inner sep=5pt] (%s) at (%.2f,%.2f) {%s};"
for nm, x, y, t in (("a", 0, 0, "straight levels are chords\\\\Lemma~\\ref{l:straight}"),
                    ("b", 0, -1.7, "few lines near the oscillating\\\\family: Lemma~\\ref{l:lines}"),
                    ("c", 7, 0, "curved levels have normals\\\\in an interval: Lemma~\\ref{l:arc}"),
                    ("d", 3.5, -3.4, "rotation step\\\\Proposition~\\ref{p:finite}"),
                    ("e", 8.6, -3.4, "networks\\\\Lemma~\\ref{l:net}"),
                    ("f", 3.5, -5.1, "nested mosaics $S_j$ and the set $K$\\\\Section~\\ref{s:proof}")):
    b.append(box % (nm, x, y, t))
b.append("\\draw[->] (a) -- (b);\\draw[->] (b) -- (d);\\draw[->] (c) -- (d);\\draw[->] (d) -- (f);\\draw[->] (e) -- (f);")
save("map", b)
print("ok")
