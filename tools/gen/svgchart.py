"""Small static SVG chart writer for calculator pages (same look as public/charts/capacitor-life.svg).
Charts are written to public/charts/<name>.svg and embedded in the body with ![alt](/charts/<name>.svg)."""
import os, math

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'charts')
COLORS = ['#2563eb', '#16a34a', '#ea580c', '#9333ea', '#dc2626', '#0891b2']
W, H, L, R, T, B = 720, 420, 70, 690, 40, 360


def _f(v):
    return f'{v:.1f}'


def _lab(v):
    return f'{v:g}' if abs(v) < 1e4 else f'{v:,.0f}'


def line_chart(name, title, xlabel, ylabel, series, xticks, yticks, xlim=None, ylim=None, notes=(), legend_xy=(86, 70), legend_row=False, xlabels=None, ylabels=None, dots=(), colors=None):
    """dots: optional [(x, y), ...] drawn as small markers (data points under fitted curves).
    xlabels / ylabels: optional {tick: text} to label x or y ticks (for example a log scale).
    series: list of (label, [(x, y), ...]); notes: list of ('hline'|'vline', value, text), ('point', x, y, text) or ('text', x, y, text)."""
    xs = [p[0] for _, pts in series for p in pts]
    ys = [p[1] for _, pts in series for p in pts]
    x0, x1 = xlim or (min(xs), max(xs))
    y0, y1 = ylim or (min(ys), max(ys))
    X = lambda x: L + (x - x0) / (x1 - x0) * (R - L)
    Y = lambda y: B - (y - y0) / (y1 - y0) * (B - T)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="system-ui,Segoe UI,Arial,sans-serif" font-size="13">',
         f'<rect width="{W}" height="{H}" fill="#fff"/>',
         f'<text x="{L}" y="24" font-size="15" font-weight="600" fill="#111">{title}</text>']
    for v in yticks:
        o.append(f'<line x1="{L}" x2="{R}" y1="{_f(Y(v))}" y2="{_f(Y(v))}" stroke="#e5e7eb"/>')
        o.append(f'<text x="{L - 8}" y="{_f(Y(v) + 4)}" text-anchor="end" fill="#555">{(ylabels or {}).get(v, _lab(v))}</text>')
    for v in xticks:
        o.append(f'<line x1="{_f(X(v))}" x2="{_f(X(v))}" y1="{T}" y2="{B}" stroke="#f1f5f9"/>')
        o.append(f'<text x="{_f(X(v))}" y="{B + 18}" text-anchor="middle" fill="#555">{(xlabels or {}).get(v, _lab(v))}</text>')
    o.append(f'<text x="{_f((L + R) / 2)}" y="{H - 14}" text-anchor="middle" fill="#333">{xlabel}</text>')
    o.append(f'<text transform="translate(18,{_f((T + B) / 2)}) rotate(-90)" text-anchor="middle" fill="#333">{ylabel}</text>')
    for kind, *a in notes:
        if kind == 'hline':
            v, txt = a
            o.append(f'<line x1="{L}" x2="{R}" y1="{_f(Y(v))}" y2="{_f(Y(v))}" stroke="#9ca3af" stroke-dasharray="5 4"/>')
            o.append(f'<text x="{R - 4}" y="{_f(Y(v) - 6)}" text-anchor="end" fill="#6b7280" font-size="12">{txt}</text>')
        elif kind == 'vline':
            v, txt = a
            o.append(f'<line x1="{_f(X(v))}" x2="{_f(X(v))}" y1="{T}" y2="{B}" stroke="#9ca3af" stroke-dasharray="5 4"/>')
            o.append(f'<text x="{_f(X(v) + 4)}" y="{T + 14}" fill="#6b7280" font-size="12">{txt}</text>')
        elif kind == 'text':  # free label at data coordinates, right-aligned to x (no marker)
            x, y, txt = a
            o.append(f'<text x="{_f(X(x))}" y="{_f(Y(y))}" text-anchor="end" fill="#111" font-size="12">{txt}</text>')
        elif kind == 'point':
            x, y, txt = a
            o.append(f'<circle cx="{_f(X(x))}" cy="{_f(Y(y))}" r="5" fill="#111"/>')
            if txt:
                o.append(f'<text x="{_f(X(x) + 9)}" y="{_f(Y(y) - 8)}" fill="#111" font-size="12">{txt}</text>')
    for x, y in dots:
        o.append(f'<circle cx="{_f(X(x))}" cy="{_f(Y(y))}" r="4.5" fill="#111" fill-opacity=".75"/>')
    lx, ly = legend_xy
    k = -1
    for i, (lab, pts) in enumerate(series):
        c = colors[i] if colors else COLORS[i % len(COLORS)]
        if colors:  # explicit colours: legend rows only for labelled series, no gaps
            k += 1 if lab else 0
            i = k
        pts = [(x, y) for x, y in pts if y0 - 1e-9 <= y <= y1 + 1e-9]
        o.append(f'<polyline fill="none" stroke="{c}" stroke-width="2.5" stroke-linejoin="round" points="' +
                 ' '.join(f'{_f(X(x))},{_f(Y(y))}' for x, y in pts) + '"/>')
        if lab and legend_row:
            xx = lx + 108 * i
            o.append(f'<line x1="{xx}" x2="{xx + 22}" y1="{ly}" y2="{ly}" stroke="{c}" stroke-width="3"/>'
                     f'<text x="{xx + 28}" y="{ly + 4}" fill="#222">{lab}</text>')
        elif lab:
            yy = ly + 20 * i
            o.append(f'<line x1="{lx}" x2="{lx + 22}" y1="{yy}" y2="{yy}" stroke="{c}" stroke-width="3"/>'
                     f'<text x="{lx + 28}" y="{yy + 4}" fill="#222">{lab}</text>')
    o.append(f'<rect x="{L}" y="{T}" width="{R - L}" height="{B - T}" fill="none" stroke="#cbd5e1"/></svg>')
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, name + '.svg'), 'w').write('\n'.join(o))


def ruler(name, title, lo, hi, den, value, mark, mark_label, value_label):
    """Inch ruler from lo to hi with 1/den ticks, the decimal value and the nearest mark highlighted."""
    X = lambda x: 60 + (x - lo) / (hi - lo) * 600
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 260" font-family="system-ui,Segoe UI,Arial,sans-serif" font-size="13">',
         '<rect width="720" height="260" fill="#fff"/>',
         f'<text x="60" y="26" font-size="15" font-weight="600" fill="#111">{title}</text>',
         '<rect x="40" y="70" width="640" height="90" rx="4" fill="#fef3c7" stroke="#d97706"/>']
    n = round((hi - lo) * den)
    for i in range(n + 1):
        x = lo + i / den
        k = round(x * den)
        h = 50 if k % den == 0 else 38 if k % (den // 2) == 0 else 28 if k % (den // 4) == 0 else 20 if k % (den // 8 or 1) == 0 else 13
        o.append(f'<line x1="{_f(X(x))}" x2="{_f(X(x))}" y1="70" y2="{70 + h}" stroke="#78350f" stroke-width="{2 if h >= 38 else 1.2}"/>')
        if k % (den // 4) == 0:
            from fractions import Fraction
            fr = Fraction(k, den)
            w, r = divmod(fr.numerator, fr.denominator)
            txt = f'{w}' if r == 0 else f'{w} {r}/{fr.denominator}'
            o.append(f'<text x="{_f(X(x))}" y="{70 + h + 16}" text-anchor="middle" fill="#78350f" font-size="12">{txt}</text>')
    o.append(f'<line x1="{_f(X(value))}" x2="{_f(X(value))}" y1="56" y2="176" stroke="#dc2626" stroke-width="2.5"/>')
    o.append(f'<text x="{_f(X(value))}" y="50" text-anchor="middle" fill="#dc2626" font-weight="600">{value_label}</text>')
    o.append(f'<line x1="{_f(X(mark))}" x2="{_f(X(mark))}" y1="64" y2="176" stroke="#2563eb" stroke-width="2.5" stroke-dasharray="6 4"/>')
    o.append(f'<text x="{_f(X(mark))}" y="194" text-anchor="middle" fill="#2563eb" font-weight="600">{mark_label}</text>')
    a, b = sorted((X(value), X(mark)))
    o.append(f'<line x1="{_f(a)}" x2="{_f(b)}" y1="210" y2="210" stroke="#111" stroke-width="1.5"/>')
    o.append(f'<text x="{_f((a + b) / 2)}" y="232" text-anchor="middle" fill="#111" font-size="12">rounding error {abs(mark - value) * 25.4:.2f} mm</text>')
    o.append('</svg>')
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, name + '.svg'), 'w').write('\n'.join(o))


def scatter_panels(name, title, panels, xlabel, ylabel, xlim, ylim, xticks, yticks):
    """2 x 2 grid of scatter plots on shared scales, each with its own straight line.
    panels: four of (heading, [(x, y), ...], slope, intercept)."""
    w, h, gx, gy = 285, 165, 60, 52
    x0, x1 = xlim
    y0, y1 = ylim
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 510" font-family="system-ui,Segoe UI,Arial,sans-serif" font-size="13">',
         '<rect width="720" height="510" fill="#fff"/>',
         f'<text x="62" y="24" font-size="15" font-weight="600" fill="#111">{title}</text>']
    for i, (head, pts, m, c) in enumerate(panels):
        ox, oy = 62 + (i % 2) * (w + gx), 62 + (i // 2) * (h + gy)
        X = lambda x: ox + (x - x0) / (x1 - x0) * w
        Y = lambda y: oy + h - (y - y0) / (y1 - y0) * h
        o.append(f'<text x="{ox}" y="{oy - 8}" font-weight="600" fill="#333">{head}</text>')
        for v in yticks:
            o.append(f'<line x1="{ox}" x2="{ox + w}" y1="{_f(Y(v))}" y2="{_f(Y(v))}" stroke="#e5e7eb"/>')
            o.append(f'<text x="{ox - 7}" y="{_f(Y(v) + 4)}" text-anchor="end" fill="#555" font-size="12">{_lab(v)}</text>')
        for v in xticks:
            o.append(f'<text x="{_f(X(v))}" y="{oy + h + 16}" text-anchor="middle" fill="#555" font-size="12">{_lab(v)}</text>')
        o.append(f'<line x1="{_f(X(x0))}" x2="{_f(X(x1))}" y1="{_f(Y(m * x0 + c))}" y2="{_f(Y(m * x1 + c))}" stroke="#ea580c" stroke-width="2"/>')
        for x, y in pts:
            o.append(f'<circle cx="{_f(X(x))}" cy="{_f(Y(y))}" r="4.5" fill="#2563eb" fill-opacity=".8"/>')
        o.append(f'<rect x="{ox}" y="{oy}" width="{w}" height="{h}" fill="none" stroke="#cbd5e1"/>')
    o.append(f'<text x="377" y="496" text-anchor="middle" fill="#333">{xlabel}</text>')
    o.append(f'<text transform="translate(18,252) rotate(-90)" text-anchor="middle" fill="#333">{ylabel}</text></svg>')
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, name + '.svg'), 'w').write('\n'.join(o))
