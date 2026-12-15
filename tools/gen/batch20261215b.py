"""Batch daily/2026-12-15 (goes live 2026-12-15 at 07:30 IST): 2 calculators.
(batch20261215.py was already used by the 2026-12-14 run, which named its file after its own go-live date.)
Engineering (round and rectangular duct size by the equal friction method) and statistics (mean absolute deviation
with the median absolute deviation beside it). Every table, figure and worked example is computed here.
Shapes: deep analysis ending on advice (duct), comparison ending on common mistakes (mean absolute deviation).

Sources opened in this run:
- Engineering ToolBox, equal friction method (engineeringtoolbox.com/equal-friction-method-d_1028.html): typical friction
  0.1 in H2O/100 ft (0.85 Pa/m) supply and 0.08 in H2O/100 ft (0.65 Pa/m) return; main duct velocity comfort 4 to 7 m/s,
  industrial 8 to 12 m/s, high speed 10 to 18 m/s; the method gives an automatic reduction of velocity; may need more dampers
- Engineering ToolBox, equivalent diameter (engineeringtoolbox.com/equivalent-diameter-d_205.html): Huebscher
  de = 1.30 (a b)^0.625 / (a + b)^0.25, same pressure loss at equal flow; 300 x 500 mm gives 420 mm; not the hydraulic diameter
- Engineers Edge duct roughness table (ASHRAE Handbook Fundamentals 2021): galvanized round, longitudinal seams, average
  0.0003 ft; flexible duct fully extended 0.0003 to 0.003 ft; values for use with the Colebrook formula
- ASHRAE eSociety, absolute roughness of phenolic duct (2019): galvanized average 0.0003 ft, 0.09 mm
- SDSU online pipe flow diameter (ponce.sdsu.edu/onlinepipeflowdiameter.php): D = 0.66 [ks^1.25 (L Q^2 / g hf)^4.75
  + nu Q^9.4 (L / g hf)^5.2]^0.04
- Engineers Edge, properties of air at 1 atm: 20 C density 1.204 kg/m3, dynamic viscosity 1.825e-5 kg/m s
- NIST/SEMATECH e-Handbook 1.3.5.6 measures of scale: AAD = sum |Y - mean| / N, MAD = median |Y - median|; AAD less affected
  by extremes than SD, MAD even less; use SD when the data are close to normal, alternatives for long tails
- NIST Dataplot MAD page: scaled MAD = MAD / 0.6745, approximately the SD for normal data
- NIST Dataplot AAD page: before 2014/07 the command used the median as centre, then corrected to the mean
- Microsoft Support, AVEDEV: average of the absolute deviations of data points from their mean; 4,5,6,7,5,4,3 gives 1.020408
"""
import sys, math, os, re, statistics
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from page import page
from ib import intro as _intro
from svgchart import line_chart
D = '2026-12-15'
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


# ---------------------------------------------------------------- Duct size, equal friction
def sj(q, s, ks, rho, mu):
    """Swamee and Jain explicit diameter, with g hf / L = S / rho."""
    nu = mu / rho
    return 0.66 * (ks ** 1.25 * (q ** 2 * rho / s) ** 4.75 + nu * q ** 9.4 * (rho / s) ** 5.2) ** 0.04


def colebrook_s(q, dd, ks, rho, mu):
    """Friction rate in Pa/m for a round duct, Darcy with the Colebrook friction factor."""
    v = 4 * q / (math.pi * dd ** 2)
    re_ = rho * v * dd / mu
    f = 0.02
    for _ in range(100):
        f = (-2 * math.log10(ks / (3.7 * dd) + 2.51 / (re_ * math.sqrt(f)))) ** -2
    return f / dd * rho * v ** 2 / 2


def colebrook_d(q, s, ks, rho, mu):
    lo, hi = 0.01, 5.0
    for _ in range(200):
        m = (lo + hi) / 2
        if colebrook_s(q, m, ks, rho, mu) > s:
            lo = m
        else:
            hi = m
    return (lo + hi) / 2


def rect(de, r):
    a = de * (1 + r) ** 0.25 / (1.30 * r ** 0.625)
    return a, r * a


def duct(q, s, ks, rho, mu, r):
    dd = sj(q, s, ks, rho, mu)
    v = 4 * q / (math.pi * dd ** 2)
    a, b = rect(dd, r)
    return dict(d=dd, v=v, re=rho * v * dd / mu, a=a, b=b, vr=q / (a * b))


dq, ds, dks, drho, dmu, dr = 1.0, 0.85, 0.00009, 1.204, 1.825e-5, 2.0
U = duct(dq, ds, dks, drho, dmu, dr)
# Huebscher check against the source example
assert abs(1.30 * (0.3 * 0.5) ** 0.625 / 0.8 ** 0.25 - 0.420) < 0.001
assert abs(1.30 * (U['a'] * U['b']) ** 0.625 / (U['a'] + U['b']) ** 0.25 - U['d']) < 1e-12
dc = colebrook_d(dq, ds, dks, drho, dmu)
err_ex = (U['d'] / dc - 1) * 100
s_at_sj = colebrook_s(dq, U['d'], dks, drho, dmu)
print('duct', U, dc, err_ex, s_at_sj)

# table 1: airflow range at the same friction rate
tabq = ''
worst = 0
for qls in (100, 250, 500, 1000, 2000, 4000, 8000):
    k = duct(qls / 1000, ds, dks, drho, dmu, dr)
    c = colebrook_d(qls / 1000, ds, dks, drho, dmu)
    e = (k['d'] / c - 1) * 100
    worst = max(worst, abs(e))
    tabq += f"| {qls:,} | {k['d'] * 1000:.0f} | {c * 1000:.0f} | {e:+.2f}% | {k['v']:.2f} | {k['re']:,.0f} |\n"

# table 2: aspect ratio and sheet metal
tabr = ''
per_round = math.pi * U['d']
for r in (1, 1.5, 2, 3, 4, 6, 8):
    a, b = rect(U['d'], r)
    per = 2 * (a + b)
    tabr += f"| {r:g} : 1 | {a * 1000:.0f} × {b * 1000:.0f} | {dq / (a * b):.2f} | {per:.2f} | {per / per_round * 100:.0f}% |\n"
a4, b4 = rect(U['d'], 4)
p4 = 2 * (a4 + b4) / per_round
a1, b1 = rect(U['d'], 1)
p1 = 2 * (a1 + b1) / per_round

# return duct at 0.65 Pa/m
UR = duct(dq, 0.65, dks, drho, dmu, dr)
# flexible duct at the top of its range
UF = duct(dq, ds, 0.003 * 0.3048, drho, dmu, dr)

# velocity limit: biggest flow at 0.85 Pa/m that stays at 7 m/s
lo, hi = 0.01, 20
for _ in range(100):
    m = (lo + hi) / 2
    if duct(m, ds, dks, drho, dmu, dr)['v'] < 7:
        lo = m
    else:
        hi = m
q7 = lo

# figure 1: friction chart, friction rate against airflow for standard diameters (Colebrook)
qx = [i * 25 for i in range(1, 161)]  # L/s
dias = (250, 315, 400, 500, 630, 800)
line_chart('duct-friction-rate-vs-airflow-round-diameters',
           'Friction rate in round galvanized duct (Colebrook, air at 20 °C)',
           'Airflow (L/s)', 'Friction rate (Pa/m)',
           [(f'{dd} mm', [(x, colebrook_s(x / 1000, dd / 1000, dks, drho, dmu)) for x in qx]) for dd in dias],
           xticks=[0, 500, 1000, 1500, 2000, 2500, 3000, 3500, 4000], yticks=[0, 0.5, 1, 1.5, 2, 2.5, 3],
           xlim=(0, 4000), ylim=(0, 3),
           notes=[('hline', ds, f'{ds:g} Pa/m supply'), ('point', dq * 1000, ds, '')],
           legend_xy=(600, 120))
assert abs(colebrook_s(dq, dc, dks, drho, dmu) - ds) < 1e-6

# figure 2: perimeter against aspect ratio for the same airflow and friction
rx = [1 + i * 0.05 for i in range(141)]
line_chart('rectangular-duct-perimeter-vs-aspect-ratio',
           f'Sheet metal per metre for {dq * 1000:,.0f} L/s at {ds:g} Pa/m',
           'Aspect ratio (long side ÷ short side)', 'Duct perimeter (m per m of duct)',
           [('rectangular duct', [(x, 2 * sum(rect(U['d'], x))) for x in rx]),
            (f'round duct, {U["d"] * 1000:.0f} mm', [(1, per_round), (8, per_round)])],
           xticks=[1, 2, 3, 4, 5, 6, 7, 8], yticks=[1.4, 1.6, 1.8, 2.0, 2.2, 2.4, 2.6, 2.8, 3.0, 3.2],
           xlim=(1, 8), ylim=(1.4, 3.2),
           notes=[('point', dr, 2 * (U['a'] + U['b']), '')],
           legend_xy=(86, 70))

P('engineering', 'duct-size-calculator', f'''
title: Duct Size Calculator (Equal Friction, Round and Rectangular)
description: Size a round or rectangular air duct by the equal friction method from airflow and friction rate, with velocity, Reynolds number and roughness.
category: engineering
{intro("Pick a friction rate, hold it for every run, and the duct sizes fall out of the airflow. This duct size calculator does that for one section: it finds the round diameter that loses exactly the chosen pressure per metre, then the rectangular duct with the same resistance at any aspect ratio.",
       "HVAC designers use it to size mains and branches before checking the index run, and to see how much extra sheet metal a flat duct costs.", 'duct size calculator')}
keywords: [duct size calculator, duct sizing calculator, equal friction method, round duct size, rectangular duct size, equivalent duct diameter, hvac duct sizing]
published: {D}
updated: {D}
variables:
  - {{ id: Q, label: Airflow, family: flow, unit: Ls, imperialUnit: cfm, default: {dq * 1000:g}, min: 0 }}
  - {{ id: S, label: Friction rate (Pa per m of duct), default: {ds:g}, min: 0 }}
  - {{ id: ks, label: Duct roughness, family: length, unit: mm, imperialUnit: in, default: {dks * 1000:g}, min: 0 }}
  - {{ id: rho, label: Air density, family: density, unit: kgm3, imperialUnit: lbft3, default: {drho:g}, min: 0 }}
  - {{ id: mu, label: Air dynamic viscosity, family: viscosity, unit: mPas, default: {dmu * 1000:g}, min: 0 }}
  - {{ id: r, label: Rectangular aspect ratio (long ÷ short side), default: {dr:g}, min: 1 }}
  - {{ id: Dc, label: Round duct diameter, family: length, unit: mm, imperialUnit: in, decimals: 0 }}
  - {{ id: v, label: Velocity in the round duct, family: velocity, unit: ms, imperialUnit: fts, decimals: 2 }}
  - {{ id: Re, label: Reynolds number, decimals: 0 }}
  - {{ id: a, label: Rectangular short side, family: length, unit: mm, imperialUnit: in, decimals: 0 }}
  - {{ id: b, label: Rectangular long side, family: length, unit: mm, imperialUnit: in, decimals: 0 }}
  - id: st
    label: Main duct velocity band
    decimals: 0
    bands:
      - {{ max: 1.5, label: 'Up to 7 m/s: within the comfort system range of 4 to 7 m/s', color: '#16a34a' }}
      - {{ max: 2.5, label: '7 to 12 m/s: industrial system range', color: '#f97316' }}
      - {{ max: 1e9, label: 'Above 12 m/s: high speed system range', color: '#dc2626' }}
equations:
  - Dc = 0.66 * (ks^1.25 * (Q^2 * rho / S)^4.75 + (mu / rho) * Q^9.4 * (rho / S)^5.2)^0.04
  - v = 4 * Q / (pi * Dc^2)
  - Re = rho * v * Dc / mu
  - a = Dc * (1 + r)^0.25 / (1.30 * r^0.625)
  - b = r * a
  - st = 1 + step(v - 7) + step(v - 12)
chart: {{ x: Q, y: Dc, from: 50, to: 4000 }}
faq:
  - q: Should I round the diameter up or down?
    a: "Up to the next size you can buy. A larger duct runs below the design friction rate, so the run has some margin; a smaller one raises the pressure the fan must supply for that section."
  - q: Is the equivalent diameter the same as the hydraulic diameter?
    a: "No. The hydraulic diameter is 4 × area ÷ perimeter and does not give the same pressure loss at the same airflow. Use the Huebscher equivalent diameter to swap a round duct for a rectangular one."
related: [engineering/darcy-weisbach-head-loss, engineering/air-changes-per-hour, engineering/fan-affinity-laws, engineering/minor-losses, engineering/reynolds-number, engineering/pipe-flow-velocity]
''', f'''
## What the equal friction method holds constant

The method fixes one number, the pressure lost per metre of straight duct, and sizes every section to it. Engineering ToolBox lists typical values of 0.1 in H₂O per 100 ft (**0.85 Pa/m**) for supply ducts and 0.08 in H₂O per 100 ft (**0.65 Pa/m**) for returns, and gives main duct velocity limits of 4 to 7 m/s for comfort systems, 8 to 12 m/s for industrial systems and 10 to 18 m/s for high speed systems. Because each branch carries less air at the same friction rate, the velocity falls on its own as the duct splits.

## The diameter equation and the air it assumes

The friction loss in a round duct follows the Darcy equation with the Colebrook friction factor, which has to be solved by iteration. The calculator uses the explicit Swamee and Jain form instead, as given in the San Diego State University pipe flow tools, with g h<sub>f</sub> ÷ L written as S ÷ ρ for air:

<p class="formula">D = 0.66 × [k<sub>s</sub><sup>1.25</sup> (Q² ρ ÷ S)<sup>4.75</sup> + ν Q<sup>9.4</sup> (ρ ÷ S)<sup>5.2</sup>]<sup>0.04</sup></p>

Q is in m³/s, S in Pa/m, k<sub>s</sub> in m and ν = μ ÷ ρ. The defaults are air at 20 °C and 1 atm from the Engineers Edge property table (1.204 kg/m³ and 1.825 × 10⁻⁵ Pa·s) and a galvanized roughness of 0.09 mm, the ASHRAE average for round galvanized duct with longitudinal seams. The rectangular duct then comes from the Huebscher equivalent diameter, which gives the same pressure loss at the same airflow:

<p class="formula">D<sub>e</sub> = 1.30 × (a b)<sup>0.625</sup> ÷ (a + b)<sup>0.25</sup></p>

With b = r × a this solves directly for the short side: a = D<sub>e</sub> × (1 + r)<sup>0.25</sup> ÷ (1.30 × r<sup>0.625</sup>).

## One supply main, step by step

A supply main carries {dq * 1000:,.0f} L/s at the typical {ds:g} Pa/m:

1. Kinematic viscosity: ν = {dmu:.4g} ÷ {drho:g} = {dmu / drho:.4g} m²/s.
2. Swamee and Jain: **D = {U['d'] * 1000:.1f} mm**. Solving the Colebrook equation exactly gives {dc * 1000:.1f} mm, a difference of {err_ex:+.2f}%.
3. Velocity: 4 × {dq:g} ÷ (π × {U['d']:.4f}²) = **{U['v']:.2f} m/s**, and Re = **{U['re']:,.0f}**, well into turbulent flow.
4. Rectangular at {dr:g} : 1: a = {U['a'] * 1000:.0f} mm and b = **{U['b'] * 1000:.0f} mm**, with an air velocity of {U['vr']:.2f} m/s because its area is larger than the round duct.

The velocity is inside the 4 to 7 m/s comfort range. Size the return for the same airflow at 0.65 Pa/m and it grows to {UR['d'] * 1000:.0f} mm.

## How the size and the equation hold up across a system

Same friction rate and roughness, airflow from a small branch to a large main:

| Airflow (L/s) | Swamee and Jain D (mm) | Colebrook D (mm) | Difference | Velocity (m/s) | Re |
|---|---|---|---|---|---|
{tabq}
Across this range the explicit equation stays within {worst:.1f}% of the iterated Colebrook result, and it always errs slightly large, which is the safe side. The table also shows the method's built in velocity trend: at {ds:g} Pa/m, velocity rises with duct size, and the comfort limit of 7 m/s is reached at about {q7 * 1000:,.0f} L/s. Mains bigger than that should be sized on velocity instead, which means a lower friction rate for that section.

![Line chart of friction rate in Pa per metre against airflow from 0 to 4,000 litres per second for round galvanized ducts of 250, 315, 400, 500, 630 and 800 mm, with the 0.85 Pa/m supply rate dashed and the worked example marked](/charts/duct-friction-rate-vs-airflow-round-diameters.svg)

This is a friction chart for six round sizes. Read across the dashed 0.85 Pa/m line to see the airflow each size carries; the black dot is the worked example, which falls between the 400 and 500 mm curves. Each curve rises close to the square of airflow, so a duct pushed to twice its design flow loses about four times the pressure.

## Going rectangular costs metal

The same {dq * 1000:,.0f} L/s at {ds:g} Pa/m in rectangular ducts of equal resistance:

| Aspect ratio | Size (mm) | Velocity (m/s) | Perimeter (m) | Perimeter against round |
|---|---|---|---|---|
{tabr}
A square duct already needs {(p1 - 1) * 100:.0f}% more perimeter than the {U['d'] * 1000:.0f} mm round duct, and a 4 : 1 duct {(p4 - 1) * 100:.0f}% more, because a flat section has more wall rubbing the air for the same flow area.

![Line chart of rectangular duct perimeter against aspect ratio from 1 to 8 for 1,000 litres per second at 0.85 Pa per metre, compared with the constant perimeter of the equivalent round duct](/charts/rectangular-duct-perimeter-vs-aspect-ratio.svg)

The chart shows the price of a low ceiling void: perimeter, and with it sheet metal, insulation and heat gain, climbs steadily with aspect ratio while the round duct stays flat.

## Where a constant friction rate stops working

Use the result as the first pass, not the final answer. Long runs and fittings add loss that the friction rate alone does not cover, so total the index run and balance the short branches with dampers, which Engineering ToolBox notes can add cost. Flexible duct needs its own roughness: at the top of its fully extended range, 0.9 mm, the same {dq * 1000:,.0f} L/s needs {UF['d'] * 1000:.0f} mm instead of {U['d'] * 1000:.0f} mm. Where noise matters or the main is large, let velocity decide the size and keep the friction rate for the branches.
''')


# ---------------------------------------------------------------- Mean absolute deviation
def q_lin(xs, p):
    s = sorted(xs)
    i = (len(s) - 1) * p
    lo, hi = math.floor(i), math.ceil(i)
    return s[lo] + (s[hi] - s[lo]) * (i - lo)


def spread(xs):
    n = len(xs)
    m = sum(xs) / n
    med = q_lin(xs, 0.5)
    return dict(n=n, mean=m, med=med, aad=sum(abs(x - m) for x in xs) / n,
                mad=q_lin([abs(x - med) for x in xs], 0.5), sd=statistics.stdev(xs), sdp=statistics.pstdev(xs))


MS = [4, 5, 6, 7, 5, 4, 3]
M = spread(MS)
assert abs(M['aad'] - 1.020408) < 1e-6 and M['mad'] == 1
OUT = MS[:3] + [40] + MS[4:]
MO = spread(OUT)
nd = statistics.NormalDist()
r_aad = math.sqrt(2 / math.pi)
r_mad = nd.inv_cdf(0.75)
assert abs(r_mad - 0.6745) < 1e-4
# numeric check of E|Z| for a normal by integration
ez = sum(abs(-8 + (i + 0.5) * 1e-3) * nd.pdf(-8 + (i + 0.5) * 1e-3) * 1e-3 for i in range(16000))
assert abs(ez - r_aad) < 1e-6

devs = ''
for x in MS:
    devs += f"| {x} | {x - M['mean']:+.4f} | {abs(x - M['mean']):.4f} | {abs(x - M['med']):g} |\n"
sum_abs = sum(abs(x - M['mean']) for x in MS)

def row(name, k):
    return f"| {name} | {k['mean']:.3f} | {k['aad']:.3f} | {k['mad']:g} | {k['mad'] / r_mad:.3f} | {k['sd']:.3f} |\n"
tabs = row('Excel example: 4, 5, 6, 7, 5, 4, 3', M) + row('Same data, 7 typed as 40', MO)
SH = [x + 100 for x in MS]
SC = [x * 10 for x in MS]
tabs += row('Every value plus 100', spread(SH)) + row('Every value times 10', spread(SC))
grow_aad = MO['aad'] / M['aad']
grow_sd = MO['sd'] / M['sd']

# figure: the three spreads as one value moves out
ox = [7 + i * 0.25 for i in range(133)]
line_chart('mean-absolute-deviation-vs-outlier',
           'Spread of 4, 5, 6, x, 5, 4, 3 as the value x moves away',
           'Value of x (the 7 in the Excel example)', 'Spread',
           [('sample standard deviation', [(x, spread(MS[:3] + [x] + MS[4:])['sd']) for x in ox]),
            ('mean absolute deviation', [(x, spread(MS[:3] + [x] + MS[4:])['aad']) for x in ox]),
            ('median absolute deviation', [(x, spread(MS[:3] + [x] + MS[4:])['mad']) for x in ox])],
           xticks=[7, 10, 15, 20, 25, 30, 35, 40], yticks=[0, 2, 4, 6, 8, 10, 12, 14], xlim=(7, 40), ylim=(0, 14),
           notes=[('point', 7, M['aad'], '')], legend_xy=(86, 70))
assert abs(spread(MS[:3] + [7] + MS[4:])['aad'] - M['aad']) < 1e-12

P('statistics', 'mean-absolute-deviation-calculator', f'''
title: Mean Absolute Deviation Calculator (MAD, with Steps)
description: Find the mean absolute deviation of a data set, the median absolute deviation and its scaled value, and compare them with the standard deviation.
category: statistics
{intro("Mean absolute deviation is the average distance of each value from the mean, ignoring direction. This mean absolute deviation calculator returns it for any pasted list, together with the median absolute deviation, its scaled version and the standard deviation for comparison.",
       "Students use it for homework on spread, and analysts and quality engineers use it when a few wild readings would inflate the standard deviation.", 'mean absolute deviation calculator')}
keywords: [mean absolute deviation calculator, mad calculator, average absolute deviation, median absolute deviation, mean absolute deviation formula, avedev, how to find mean absolute deviation]
published: {D}
updated: {D}
dataset:
  label: Your data
  default: '{", ".join(str(x) for x in MS)}'
variables:
  - {{ id: aad, label: Mean absolute deviation (about the mean), decimals: 6 }}
  - {{ id: mean, label: Mean }}
  - {{ id: mad, label: Median absolute deviation (about the median) }}
  - {{ id: madn, label: Scaled median absolute deviation (MAD ÷ 0.6745), decimals: 4 }}
  - {{ id: sd, label: Sample standard deviation, decimals: 4 }}
  - {{ id: n, label: Count (n) }}
equations:
  - aad = data_mad
  - mean = data_mean
  - mad = data_medad
  - madn = mad / 0.6745
  - sd = data_sd
  - n = data_n
faq:
  - q: Why is the mean absolute deviation smaller than the standard deviation?
    a: "Squaring gives large deviations more weight before averaging, so the standard deviation is always at least as large as the mean absolute deviation. For data from a normal distribution the ratio settles near {r_aad:.4f}."
  - q: Can I use it for grouped data?
    a: "This calculator needs the raw values. For a frequency table, repeat each value as many times as it occurs, or paste the class midpoints repeated by their counts."
related: [statistics/standard-deviation, statistics/mean-median-mode, statistics/quartiles, statistics/coefficient-of-variation, statistics/sum-of-squares, statistics/z-score]
''', f'''
## Three ways to measure spread, side by side

The NIST/SEMATECH e-Handbook of Statistical Methods defines two absolute deviation measures. The **average (mean) absolute deviation** is the mean of |x − mean|, and the **median absolute deviation** is the median of |x − median|. Both avoid squaring, so the handbook describes the first as less affected by extreme observations than the standard deviation and the second as even less affected.

| Data | Mean | Mean absolute deviation | Median absolute deviation | Scaled MAD | Sample SD |
|---|---|---|---|---|---|
{tabs}
The first two rows show the main difference. Typing 40 in place of 7 multiplies the mean absolute deviation by {grow_aad:.1f} and the standard deviation by {grow_sd:.1f}, while the median absolute deviation does not move at all. The last two rows show what all three share: adding a constant changes none of them, and multiplying every value by 10 multiplies every spread by 10, so they stay in the units of the data.

## Working through Excel's AVEDEV example

Microsoft documents the Excel function AVEDEV as the average of the absolute deviations of data points from their mean, with this example list. The mean is {sum(MS)} ÷ {len(MS)} = {M['mean']:.4f}, and the median is {M['med']:g}:

| x | x − mean | \\|x − mean\\| | \\|x − median\\| |
|---|---|---|---|
{devs}
The absolute deviations from the mean add to {sum_abs:.4f}, so the mean absolute deviation is {sum_abs:.4f} ÷ {len(MS)} = **{M['aad']:.6f}**, the same as AVEDEV. The deviations from the median sorted are 0, 0, 1, 1, 1, 2, 2, so the median absolute deviation is **{M['mad']:g}**.

## The formulas and the normal distribution constants

<p class="formula">Mean absolute deviation = Σ |x<sub>i</sub> − x̄| ÷ n</p>
<p class="formula">Median absolute deviation = median(|x<sub>i</sub> − x̃|)</p>

The mean version divides by n, not n − 1. Neither is an estimate of the standard deviation as it stands, which is why a scaled version exists. NIST's Dataplot reference defines the scaled MAD as MAD ÷ 0.6745 and notes that it is about equal to the standard deviation for normally distributed data. The constant is the 75th percentile of the standard normal distribution, {r_mad:.4f}, and the matching ratio for the mean absolute deviation is √(2 ÷ π) = {r_aad:.4f}, which we confirmed here by numerical integration.

![Line chart of sample standard deviation, mean absolute deviation and median absolute deviation for the list 4, 5, 6, x, 5, 4, 3 as x moves from 7 to 40](/charts/mean-absolute-deviation-vs-outlier.svg)

Follow the three lines from left to right. The black dot is the Excel example at {M['aad']:.4f}. The standard deviation climbs fastest, the mean absolute deviation grows in a straight line once x is the largest value, and the median absolute deviation stays flat at 1 however far the outlier goes.

The handbook's advice follows from this: when a histogram or normal probability plot shows data close to normal, the standard deviation is a reasonable measure; for long tailed data, the median absolute deviation, average absolute deviation or interquartile range make sense.

## Mistakes that change the answer

- **Mixing up the two MADs.** The letters MAD are used for both the mean and the median absolute deviation, which can differ widely, as the outlier row above shows. NIST's own Dataplot command measured from the median until its July 2014 version and was then changed to the mean, so check which one a source means.
- **Keeping the signs.** Deviations from the mean always add to zero; only the absolute values give the spread.
- **Dividing by n − 1.** The mean absolute deviation divides by n, as AVEDEV does.
- **Comparing it straight with a standard deviation.** Convert first: multiply the mean absolute deviation by √(π ÷ 2) = {1 / r_aad:.4f}, or use the scaled MAD, and only for data close to normal.
''')

print(len(DONE), 'pages:', ' '.join(DONE))
