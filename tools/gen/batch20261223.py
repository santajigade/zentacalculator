"""Batch daily/2026-12-23 (goes live 2026-12-23 at 07:30 IST): 2 calculators.
Engineering (magnetic flow meter sizing: velocity in the meter bore against a velocity window, and the bore range that
keeps a flow inside it) and statistics (percentile and percentile rank of a pasted list, Hyndman and Fan methods 6 and 7).
Every table, figure and worked example is computed here from the calculator defaults.
Shapes: practical story ending on a decision table (magmeter); comparison of two methods ending on advice about
which percentile to report (percentile).

Sources opened in this run:
- Emerson Rosemount 8700M product data sheet (Rev AK, Feb 2024), Table 3 sizing guidelines: full range 0 to 12 m/s
  (0 to 39 ft/s); preferred service 0.6 to 6.1 m/s (2 to 20 ft/s); abrasive slurries 0.9 to 3.1 m/s (3 to 10 ft/s);
  non-abrasive slurries 1.5 to 4.6 m/s (5 to 15 ft/s); "Operation outside these guidelines may also give acceptable
  performance"; "It may be necessary to select a flow sensor that is larger or smaller than the adjacent piping to
  ensure the fluid velocity is in the recommended flow range". Standard reference accuracy 0.25% of rate. Table 5:
  low flow cutoff 0.012 m/s, minimum range setting 0.3 m/s, maximum range setting 12 m/s.
- ABB FXL5000 (Miniflow) data sheet D184S069U02: conductivity min. 50 uS/cm; "The diameter difference at the transition
  from the pipeline to the flowmeter should be kept to a minimum."
- NIST/SEMATECH e-Handbook 7.2.6.2 Percentiles: p(N+1) = k + d, Y[k] + d (Y[k+1] - Y[k]); clamped to min and max
  outside 1/(N+1) and N/(N+1); 12 wafer resistivities, 90th percentile 95.1981 (R6); R7 (1 + p(N-1)) is "the method
  used by Excel and is the default method for R", 95.1957; R8 95.1972; Hyndman and Fan (1996) nine methods R1 to R9;
  R6, R7 and R8 give fairly similar but not identical results, particularly for small samples.
- NIST Dataplot reference, PERCENTILE: R6 is the Dataplot default (ORDER); same three results for the example.
"""
import sys, math, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from page import page
from ib import intro as _intro
from svgchart import line_chart
D = '2026-12-23'
DASH = re.compile('[' + chr(0x2013) + chr(0x2014) + ']')
DONE = []


def intro(p1, p2, phrase):
    assert phrase.lower() in p1.lower(), phrase
    t = p1 + '\n\n' + p2
    plain = re.sub(r'\]\(ib:[a-z0-9-]+\)', ']', t)
    n = len(plain.split())
    print(phrase, 'intro words', n)
    assert 60 <= n <= 90, (phrase, n)
    return _intro(t)


def P(cat, slug, fm, body):
    d = re.search(r'^description: (.*)$', fm, re.M).group(1).strip()
    assert 120 <= len(d) <= 160, (slug, len(d))
    assert 'featured' not in fm
    assert not DASH.search(fm) and not DASH.search(body), slug
    body = re.sub(r'(?<=[\s(*|;])-(?=\d)', '−', body)
    body = re.sub(r'\]\(ib:([a-z0-9-]+)\)', lambda m: f'](https://www.instrumentationblog.in/{m.group(1)}/)', body)
    n = len(body.split())
    print(slug, 'body words', n)
    assert 500 <= n <= 1150, (slug, n)
    page(cat, slug, fm, body)
    DONE.append(f'{cat}/{slug}')


# ---------------------------------------------------------------- magnetic flow meter sizing
def vel(q_m3h, d_mm):
    return q_m3h / 3600 / (math.pi * (d_mm / 1000) ** 2 / 4)


def bore(q_m3h, v):
    return math.sqrt(4 * q_m3h / 3600 / (math.pi * v)) * 1000


def qat(v, d_mm):
    return v * math.pi * (d_mm / 1000) ** 2 / 4 * 3600


Q, DL, VLO, VHI = 30.0, 150.0, 0.6, 6.1
v_line = vel(Q, DL)
dmin, dmax = bore(Q, VHI), bore(Q, VLO)
pick = 100.0
v_pick = vel(Q, pick)
qlo_line, qhi_line = qat(VLO, DL), qat(VHI, DL)
qlo_pick, qhi_pick = qat(VLO, pick), qat(VHI, pick)
assert v_line < VLO < v_pick < VHI
print('mag', v_line, dmin, dmax, v_pick, qlo_line, qhi_line, qlo_pick, qhi_pick)

SERV = [('Preferred service (clean liquids)', 0.6, 6.1), ('Abrasive slurries', 0.9, 3.1),
        ('Non-abrasive slurries', 1.5, 4.6)]
SIZES = [25, 40, 50, 65, 80, 100, 125, 150, 200]


def fits(v, lo, hi):
    return 'inside' if lo <= v <= hi else ('too slow' if v < lo else 'too fast')


rows_mag = ''.join(f'| DN {d} | {vel(Q, d):.2f} | ' + ' | '.join(fits(vel(Q, d), lo, hi) for _, lo, hi in SERV) + ' |\n'
                   for d in SIZES)
rows_serv = ''.join(f'| {name} | {lo:g} to {hi:g} | {bore(Q, hi):.0f} to {bore(Q, lo):.0f} mm | '
                    + (', '.join(f'DN {d}' for d in SIZES if lo <= vel(Q, d) <= hi) or 'none') + ' |\n'
                    for name, lo, hi in SERV)
ok_slurry = [d for d in SIZES if 0.9 <= vel(Q, d) <= 3.1]
print('abrasive sizes', ok_slurry)

bs = [b / 2 for b in range(70, 421)]
curve = [(b, vel(Q, b)) for b in bs]
assert abs(vel(Q, 100) - v_pick) < 1e-12 and any(abs(b - 100) < 1e-9 for b, _ in curve)
line_chart('magmeter-velocity-vs-bore-30-m3h',
           f'Velocity of {Q:g} m³/h in a magmeter falls with the square of the bore',
           'Meter bore (mm)', 'Average velocity in the meter (m/s)',
           [(f'{Q:g} m³/h', curve)],
           xticks=[40, 60, 80, 100, 120, 140, 160, 180, 200], yticks=[0, 1, 2, 3, 4, 5, 6, 7], xlim=(35, 210), ylim=(0, 7.5),
           notes=[('hline', 6.1, 'Preferred service max 6.1 m/s'), ('hline', 3.1, 'Abrasive slurry max 3.1 m/s'),
                  ('hline', 0.9, ''), ('hline', 0.6, ''),
                  ('text', 205, 1.7, 'Lower dashed lines: slurry min 0.9 m/s, preferred min 0.6 m/s'),
                  ('point', 100, v_pick, f'DN 100: {v_pick:.2f} m/s'),
                  ('point', 150, v_line, ''), ('text', 146, 0.12, f'DN 150: {v_line:.2f} m/s')],
           legend_xy=(560, 70))

P('engineering', 'magnetic-flow-meter-sizing-calculator', f'''
title: Magnetic Flow Meter Sizing Calculator (Magmeter Velocity)
description: Size a magmeter from flow rate and bore. Get the velocity in the meter, the bore range for your velocity window and the flow span of the chosen size.
category: engineering
{intro("A magnetic flow meter measures the voltage induced in a conductive liquid as it moves through a magnetic field, so what it really sees is velocity. This magnetic flow meter sizing calculator turns your flow rate and meter bore into the velocity in the meter, and shows the bore range that keeps the flow inside a chosen velocity window.",
       "Instrument engineers use it when a line size meter would run too slowly, as explained in [magmeter sizing and installation](ib:magnetic-flow-meter-sizing-installation).", 'magnetic flow meter sizing calculator')}
keywords: [magnetic flow meter sizing calculator, magmeter sizing, mag meter sizing, electromagnetic flow meter sizing, magmeter velocity, flow meter velocity range, magmeter size selection, slurry magmeter velocity]
published: {D}
updated: {D}
variables:
  - {{ id: Q, label: Flow rate, family: flow, unit: m3h, imperialUnit: gpm, default: {Q:g}, min: 0 }}
  - {{ id: D, label: Meter bore (inner diameter), family: length, unit: mm, imperialUnit: in, default: {DL:g}, min: 0 }}
  - {{ id: vlo, label: Lowest velocity you accept, family: velocity, unit: ms, imperialUnit: fts, default: {VLO:g}, min: 0 }}
  - {{ id: vhi, label: Highest velocity you accept, family: velocity, unit: ms, imperialUnit: fts, default: {VHI:g}, min: 0 }}
  - {{ id: v, label: Velocity in the meter, family: velocity, unit: ms, imperialUnit: fts }}
  - id: fl
    label: Velocity check (−1 too slow, 0 inside, 1 too fast)
    decimals: 0
    bands:
      - {{ max: -0.5, label: 'Below the window: consider a smaller meter', color: '#ea580c' }}
      - {{ max: 0.5, label: 'Inside the velocity window', color: '#16a34a' }}
      - {{ max: 1e12, label: 'Above the window: consider a larger meter', color: '#dc2626' }}
  - {{ id: dmin, label: Smallest bore for this flow (at the highest velocity), family: length, unit: mm, imperialUnit: in }}
  - {{ id: dmax, label: Largest bore for this flow (at the lowest velocity), family: length, unit: mm, imperialUnit: in }}
  - {{ id: qlo, label: Flow at the lowest velocity in this bore, family: flow, unit: m3h, imperialUnit: gpm }}
  - {{ id: qhi, label: Flow at the highest velocity in this bore, family: flow, unit: m3h, imperialUnit: gpm }}
equations:
  - v = 4 * Q / (pi * D^2)
  - fl = step(v - vhi) - step(vlo - v)
  - dmin = sqrt(4 * Q / (pi * vhi))
  - dmax = sqrt(4 * Q / (pi * vlo))
  - qlo = vlo * pi * D^2 / 4
  - qhi = vhi * pi * D^2 / 4
chart: {{ x: D, y: v, from: 40, to: 300 }}
faq:
  - q: Does the meter bore equal the nominal pipe size?
    a: "Close, but not exactly. The liner and the meter design set the real bore, so take it from the data sheet for a final check. Nominal size is fine for a first pass."
  - q: Does a magmeter work on any liquid?
    a: "Only on conductive ones. Each design has a minimum conductivity in its data sheet; ABB's small FXL5000, for example, needs at least 50 µS/cm."
related: [engineering/pipe-flow-velocity, engineering/turndown-ratio, engineering/low-flow-cutoff, engineering/flow-meter-k-factor, engineering/4-20ma-scaling, conversion/flow-rate-converter]
''', f'''
## A {DL:.0f} mm line that runs too slow for its meter

A water treatment plant doses {Q:g} m³/h through a {DL:.0f} mm line, and the first idea is a line size magmeter. Before ordering, work out how fast the liquid will move through the meter, because the electrode signal grows with velocity, not with flow.

- Bore area: π × 0.{DL:.0f}² ÷ 4 = {math.pi * (DL / 1000) ** 2 / 4:.5f} m²
- Flow: {Q:g} m³/h ÷ 3600 = {Q / 3600:.5f} m³/s
- Velocity in a DN {DL:.0f} meter: {Q / 3600:.5f} ÷ {math.pi * (DL / 1000) ** 2 / 4:.5f} = **{v_line:.3f} m/s**

Emerson's Rosemount 8700M data sheet gives {VLO:g} to {VHI:g} m/s as the preferred velocity range for ordinary liquid service, and at {v_line:.2f} m/s this flow sits below it. The meter would still read, but in the slow end of its range, where any fixed zero offset is a bigger share of the reading.

The calculator then turns the window around and asks which bores keep {Q:g} m³/h inside it:

- Smallest bore (at {VHI:g} m/s): √(4 × {Q / 3600:.5f} ÷ (π × {VHI:g})) = **{dmin:.1f} mm**
- Largest bore (at {VLO:g} m/s): √(4 × {Q / 3600:.5f} ÷ (π × {VLO:g})) = **{dmax:.1f} mm**

A DN 100 meter with reducers puts the same flow at **{v_pick:.2f} m/s**, comfortably inside. In that bore the window covers {qlo_pick:.1f} to {qhi_pick:.0f} m³/h, against {qlo_line:.0f} to {qhi_line:.0f} m³/h for the line size meter, so the smaller meter also leaves room for the flow to fall later. Emerson's sizing note says it may be necessary to select a sensor larger or smaller than the adjacent piping for exactly this reason.

## The one equation behind magmeter sizing

<p class="formula">v = 4 Q ÷ (π D²) &nbsp;&nbsp; D = √(4 Q ÷ (π v))</p>

Q is the volumetric flow in m³/s, D the meter bore in m and v the average velocity in m/s. Halving the bore makes the velocity four times higher, which is why one size step changes the picture so much. The working principle in [how an electromagnetic flow meter works](ib:electromagnetic-flow-meter-working-principle) explains why the signal follows velocity: the induced voltage is proportional to the field strength, the electrode spacing and the average velocity.

![Line chart of the average velocity of 30 m³/h in a magmeter against bore from 35 to 210 mm, falling steeply from about 8.7 m/s at 35 mm to 0.27 m/s at 200 mm, with dashed lines at 6.1, 3.1, 0.9 and 0.6 m/s and points marking DN 100 at 1.06 m/s and DN 150 at 0.47 m/s](/charts/magmeter-velocity-vs-bore-30-m3h.svg)

The curve shows how narrow the useful band of sizes is for one flow. Read across from a velocity limit to the curve and down to the bore axis: everything between {dmin:.0f} and {dmax:.0f} mm suits clean water, while the abrasive slurry band between the two middle lines covers a much shorter stretch of the curve.

## Velocity of {Q:g} m³/h across common sizes

The table checks each nominal size against the three liquid service windows in Emerson's sizing table, using the nominal size as the bore.

| Meter size | Velocity (m/s) | Clean liquid, 0.6 to 6.1 m/s | Abrasive slurry, 0.9 to 3.1 m/s | Non-abrasive slurry, 1.5 to 4.6 m/s |
|---|---|---|---|---|
{rows_mag}
## Slurries narrow the window

The same data sheet sets tighter windows for slurries, with an abrasive slurry ceiling of only 3.1 m/s. For {Q:g} m³/h that leaves:

| Service | Velocity window (m/s) | Bore range for {Q:g} m³/h | Standard sizes that fit |
|---|---|---|---|
{rows_serv}
So a lime or sand slurry at this flow points to a DN {ok_slurry[0]} to DN {ok_slurry[-1]} meter, and a {DL:.0f} mm meter would run at less than a third of the slurry minimum. Emerson adds that operation outside these guidelines may also give acceptable performance, so treat the windows as sizing targets rather than hard limits; the full measuring range of the 8700M runs from 0 to 12 m/s.

## Choosing the size

| What the calculator shows | What to do |
|---|---|
| Velocity below the window at the normal flow | Try one or two sizes smaller with concentric reducers, and check the extra pressure drop the pump can afford |
| Velocity inside the window at normal flow, but the minimum flow falls below it | Size for the minimum flow you must measure well; the maximum usually still fits |
| Velocity above the window | Go one size larger, especially on abrasive slurry where wear grows with speed |
| Line size meter already inside the window | Keep line size and avoid reducers |

When you do reduce, keep the change in diameter modest; ABB's FXL5000 data sheet asks for the diameter difference at the transition to be kept to a minimum. On plastic or lined pipe, check the earthing too: [grounding rings for magnetic flow meters](ib:magnetic-flow-meter-grounding-rings) covers when they are needed.
''')

# ---------------------------------------------------------------- percentile
def q6(s, p):
    n = len(s)
    h = min(n, max(1, (n + 1) * p))
    k = int(math.floor(h)); d = h - k
    return s[-1] if k >= n else s[k - 1] + d * (s[k] - s[k - 1])


def q7(s, p):
    n = len(s)
    h = min(n, max(1, (n - 1) * p + 1))
    k = int(math.floor(h)); d = h - k
    return s[-1] if k >= n else s[k - 1] + d * (s[k] - s[k - 1])


def rank_of(s, x, m):
    n = len(s)
    if x <= s[0]:
        h = 1
    elif x >= s[-1]:
        h = n
    else:
        lo = 0
        while s[lo + 1] <= x:
            lo += 1
        if s[lo] == x:
            a = lo
            while a > 0 and s[a - 1] == x:
                a -= 1
            h = (a + lo) / 2 + 1
        else:
            h = lo + 1 + (x - s[lo]) / (s[lo + 1] - s[lo])
    return h / (n + 1) if m == 6 else (h - 1) / (n - 1)


DATA = [52, 58, 61, 64, 67, 70, 71, 73, 75, 78, 80, 83, 86, 90, 97]
S = sorted(DATA)
N = len(S)
PP, XX = 0.90, 75
v7, v6 = q7(S, PP), q6(S, PP)
h7, h6 = (N - 1) * PP + 1, (N + 1) * PP
pr7, pr6 = rank_of(S, XX, 7), rank_of(S, XX, 6)
bel = sum(1 for v in S if v < XX) / N
for p in (0.1, 0.25, 0.5, 0.75, 0.9):
    assert abs(rank_of(S, q7(S, p), 7) - p) < 1e-9 and abs(rank_of(S, q6(S, p), 6) - p) < 1e-9
print('pct', v7, v6, pr7, pr6, bel)

# NIST check
W = sorted([95.0610, 95.0925, 95.1065, 95.1195, 95.1442, 95.1567, 95.1591, 95.1682, 95.1772, 95.1937, 95.1959, 95.1990])
assert round(q6(W, 0.9), 4) == 95.1981 and round(q7(W, 0.9), 4) == 95.1957

PS = [0.05, 0.10, 0.25, 0.50, 0.75, 0.90, 0.95, 0.99]
rows_p = ''.join(f'| {p * 100:g}th | {q7(S, p):.2f} | {q6(S, p):.2f} | {q6(S, p) - q7(S, p):+.2f} |\n' for p in PS)
gap = max(abs(q6(S, p) - q7(S, p)) for p in PS)
clamp6 = N / (N + 1)

pts = [i / 1000 for i in range(0, 1001)]
c7 = [(p * 100, q7(S, p)) for p in pts]
c6 = [(p * 100, q6(S, p)) for p in pts]
assert abs(dict(c7)[90.0] - v7) < 1e-9 and abs(dict(c6)[90.0] - v6) < 1e-9
line_chart('percentile-method-r6-vs-r7',
           f'Two percentile methods on the same {N} scores part ways in the tails',
           'Percentile p (%)', 'Percentile value (score)',
           [('Method 7 (Excel, R default)', c7), ('Method 6 (NIST, Dataplot)', c6)],
           xticks=[0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100], yticks=[50, 60, 70, 80, 90, 100], xlim=(0, 100), ylim=(48, 100),
           notes=[('point', 90, v6, ''), ('point', 90, v7, ''),
                  ('text', 87, v6 + 1.5, f'Method 6 P90 = {v6:.1f}'), ('text', 99, v7 - 10, f'Method 7 P90 = {v7:.1f}')],
           legend_xy=(90, 70))

ex = ', '.join(f'{v:g}' for v in DATA)
k7, d7 = int(h7), h7 - int(h7)
k6, d6 = int(h6), h6 - int(h6)
lo_i = S.index(XX)

P('statistics', 'percentile-calculator', f'''
title: Percentile Calculator (Percentile and Percentile Rank)
description: Find any percentile of a data list, or the percentile rank of a value, with the Excel and R method or the NIST method. Paste numbers and get it.
category: statistics
{intro("A percentile is the value below which a given share of the data falls: the 90th percentile of test scores is the score that about nine in ten students did not beat. This percentile calculator finds any percentile of a pasted list and also works backwards, giving the percentile rank of a value.",
       "Teachers and students use it for score reports, and engineers and analysts for response times, sizes and other skewed data where the mean says little.", 'percentile calculator')}
keywords: [percentile calculator, percentile rank calculator, how to calculate percentile, 90th percentile calculator, percentile formula, percentile of a data set, excel percentile inc, nist percentile]
published: {D}
updated: {D}
dataset:
  label: Your data
  default: '{ex}'
  placeholder: 'e.g. 12, 15, 9, 22, 18'
  help: 'Paste numbers separated by commas, spaces or new lines, for example a column copied from a spreadsheet.'
variables:
  - {{ id: p, label: Percentile to find, family: percent, unit: '%', default: {PP * 100:g}, min: 0, max: 100 }}
  - {{ id: x, label: Value to rank, default: {XX} }}
  - id: m
    label: Method
    default: 7
    options:
      - {{ label: 'Method 7: Excel PERCENTILE.INC, R default', value: 7 }}
      - {{ label: 'Method 6: NIST handbook, (n + 1)p', value: 6 }}
  - {{ id: n, label: Number of values n, decimals: 0 }}
  - {{ id: pv, label: Percentile value, decimals: 4 }}
  - {{ id: pr, label: Percentile rank of the value, family: percent, unit: '%', decimals: 2 }}
  - {{ id: bl, label: Share of values strictly below the value, family: percent, unit: '%', decimals: 2 }}
equations:
  - n = data_n
  - pv = pctl(p, m)
  - pr = prank(x, m)
  - bl = below(x)
chart: {{ x: p, y: pv, from: 0, to: 100 }}
faq:
  - q: Is the 50th percentile the median?
    a: "Yes. Both methods give the ordinary median at p = 50%, so the choice of method only matters away from the middle."
  - q: Can a percentile be a number that is not in my data?
    a: "Yes. When the position falls between two sorted values, both methods interpolate between them, so the 90th percentile here is a score nobody actually got."
  - q: Why is the percentile rank of the largest value 100% with method 7 but not with method 6?
    a: "Method 7 maps the smallest value to 0% and the largest to 100%. Method 6 maps them to 1 ÷ (n + 1) and n ÷ (n + 1), because it treats the sample as a draw from a larger population that has values beyond both ends."
related: [statistics/quartiles, statistics/mean-median-mode, statistics/z-score, statistics/normal-distribution, statistics/standard-deviation, statistics/empirical-rule]
''', f'''
## Same {N} scores, two answers for each percentile

The default data are {N} exam scores out of 100. Hyndman and Fan counted nine ways that statistical packages estimate a percentile, and the NIST/SEMATECH e-Handbook singles out two in everyday use: method 7, which the handbook says is used by Excel and is the default in R, and method 6, the handbook's own rule and the default in NIST's Dataplot. Here is what each gives:

| Percentile | Method 7 (Excel, R) | Method 6 (NIST) | Difference |
|---|---|---|---|
{rows_p}
The two agree exactly at the median and differ by up to {gap:.2f} points elsewhere in this table. NIST notes that the methods give fairly similar but not identical results, particularly for small samples, and with {N} values the gap is large enough to change a reported cut-off.

## How each method finds the 90th percentile

Both methods sort the data, turn p into a position h along the sorted list, and interpolate between the two neighbours. They differ only in the position:

<p class="formula">Method 7: h = (n − 1) p + 1 &nbsp;&nbsp; Method 6: h = (n + 1) p &nbsp;&nbsp; value = x<sub>k</sub> + d (x<sub>k+1</sub> − x<sub>k</sub>), with k = ⌊h⌋ and d = h − k</p>

For p = 0.90 and n = {N}, with the sorted scores {', '.join(str(v) for v in S)}:

- **Method 7:** h = {N - 1} × 0.9 + 1 = {h7:.1f}, so k = {k7} and d = {d7:.1f}. The {k7}th and {k7 + 1}th values are {S[k7 - 1]} and {S[k7]}, giving {S[k7 - 1]} + {d7:.1f} × ({S[k7]} − {S[k7 - 1]}) = **{v7:.2f}**.
- **Method 6:** h = {N + 1} × 0.9 = {h6:.1f}, so k = {k6} and d = {d6:.1f}. The {k6}th and {k6 + 1}th values are {S[k6 - 1]} and {S[k6]}, giving {S[k6 - 1]} + {d6:.1f} × ({S[k6]} − {S[k6 - 1]}) = **{v6:.2f}**.

Method 6 lands higher because n + 1 stretches the positions outward. It also runs out of data sooner: any p above n ÷ (n + 1) = {clamp6 * 100:.2f}% is set to the maximum, and any p below 1 ÷ (n + 1) to the minimum, as the handbook states.

![Line chart of the percentile value against p from 0 to 100% for the {N} exam scores, with method 7 and method 6 curves that cross at the median, method 6 lower below it and higher above it, and points marking the 90th percentile at {v7:.1f} and {v6:.1f}](/charts/percentile-method-r6-vs-r7.svg)

The chart shows the pattern: method 6 sits below method 7 in the lower half and above it in the upper half, and it flattens onto the minimum and maximum near both ends while method 7 reaches them only at 0% and 100%.

## Checking against NIST's own example

The handbook works the 90th percentile of 12 silicon wafer resistivity readings. Running those 12 numbers through the same code as this calculator gives {q6(W, 0.9):.4f} ohm·cm by method 6 and {q7(W, 0.9):.4f} by method 7, matching the 95.1981 and 95.1957 that NIST and Dataplot report. Paste the readings into the box above to see the same results.

## Percentile rank works the other way

A percentile rank answers the reverse question: given a score of {XX}, what share of the class is it ahead of? The calculator finds where {XX} sits in the sorted list (position {lo_i + 1}) and maps that position back through the method's rule:

- **Method 7:** ({lo_i + 1} − 1) ÷ ({N} − 1) = **{pr7 * 100:.2f}%**
- **Method 6:** {lo_i + 1} ÷ ({N} + 1) = **{pr6 * 100:.2f}%**
- **Strictly below:** {sum(1 for v in S if v < XX)} of {N} scores are lower than {XX}, so **{bel * 100:.2f}%**

Each rank is the exact inverse of its method, so feeding {pr7 * 100:.2f}% back into method 7 returns {XX}. The plain count is the simplest to explain to a student, while the interpolated ranks are consistent with the percentile values above. For a value between two data points, the rank is interpolated in the same way.

## Which percentile to report

- **Say which method you used.** A cut-off at the 90th percentile of {N} scores is {v7:.1f} or {v6:.1f} depending on the rule; a reader cannot reproduce it without knowing.
- **Match the tool others will check with.** If colleagues will recompute in Excel or R, use method 7.
- **Follow the standard if there is one.** Work that cites the NIST/SEMATECH e-Handbook uses method 6.
- **Distrust extreme percentiles from small samples.** With {N} values, method 6 cannot estimate anything above the {clamp6 * 100:.1f}th percentile, and method 7 only interpolates toward the largest value. A 99th percentile needs far more data than {N} points.
''')
print(len(DONE), 'pages:', ' '.join(DONE))
