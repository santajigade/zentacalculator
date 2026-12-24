"""Batch daily/2026-12-24 (goes live 2026-12-24 at 07:30 IST): 2 calculators.
Engineering (liquid relief valve sizing to API 520 Part I with API 526 orifice letter selection) and statistics
(moving average of a pasted list: simple, weighted and exponential).
Every table, figure and worked example is computed here from the calculator defaults.
Shapes: question and answer with question headings, ending on a checklist of sizing slips (relief valve);
data led walk through one series, ending on a decision table (moving average).

Sources opened in this run:
- python fluids library, fluids/safety_valve.py (pip package, source read in this run): API520_A_l docstring,
  A = 11.78 Q / (Kd Kw Kc Kv) (G1 / (P1 - P2))^0.5 in L/min, kPa, mm2; P1 "the set pressure plus the allowable
  overpressure"; Kd "0.65 normally or 0.62 when used with a rupture disc"; Kc "1.0 when a rupture disk is not
  installed, and 0.9 if a rupture disk is present and the combination has not been certified"; the 11.78 constant
  is 11.779282 with water at 999.01 kg/m3; API 520 example 5 (10th ed.): 6814 L/min, G 0.9, design 1724 kPa g,
  10% overpressure, built-up backpressure 20% of design, Kw 0.97, A = 3066 mm2 before the viscosity correction,
  3122 mm2 in the standard after it. API520_Kv: 10th edition Kv = (1 + 170 / Re)^-0.5 for Re > 80, earlier
  editions (0.9935 + 2.878 / Re^0.5 + 342.75 / Re^1.5)^-1; 10th edition recommends Kv = 1 below 0.1 Pa s.
  API526_letters and API526_A_sq_inch: D 0.110 to T 26.00 in2.
- Neutrium, Relief valve orifice area to API RP 526: same 14 letters and areas in in2 and mm2; they "set the
  minimum effective orifice area" and "must be used with the sizing equations in API RP 520 Part I".
- LMNO Engineering, pressure relief valve for liquids: Kd 0.65 with a relief valve, 0.62 for a rupture disk only;
  Kc 0.9 with a rupture disk and relief valve; Kw 1.0 for spring and pilot operated valves; balanced bellows
  Kw = 1.165 - 0.01 Pg for 16.5% to 50% backpressure; P1 = Ps (1 + 0.01 Po) in gauge pressure.
- Oracle EPM help, Exponential Moving Averages: X = K (C - P) + P, K = 2 / (1 + n); the first EMA "is arbitrary
  and can be the corresponding original data value or, often, a Simple Moving Average value".
- Wealthsimple, Moving averages: SMA = (P1 + ... + Pn) / n; s = 2 / (period + 1); EMA seeded with an initial SMA;
  WMA "uses a fixed linear weighting"; EMA reacts more quickly, SMA lags; 50 and 200 day periods popular.
- TradingView, Exponential Moving Average: 12 and 26 day EMAs used for MACD; "all moving averages tend to suffer
  from recurring lag".
"""
import sys, math, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from page import page
from ib import intro as _intro
from svgchart import line_chart
D = '2026-12-24'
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


# ---------------------------------------------------------------- relief valve sizing (API 520 liquid)
LET = ['D', 'E', 'F', 'G', 'H', 'J', 'K', 'L', 'M', 'N', 'P', 'Q', 'R', 'T']
AIN = [0.110, 0.196, 0.307, 0.503, 0.785, 1.287, 1.838, 2.853, 3.60, 4.34, 6.38, 11.05, 16.00, 26.00]
AM2 = [a * 0.00064516 for a in AIN]


def area(q_m3h, rho, ps_bar, op, pb_bar, kd=0.65, kw=1.0, kc=1.0, kv=1.0):
    """required effective area in m2 (SI form of API 520 Part I liquid equation)"""
    p1 = ps_bar * 1e5 * (1 + op)
    dp = p1 - pb_bar * 1e5
    return q_m3h / 3600 / (kd * kw * kc * kv) * math.sqrt(rho / (2 * dp))


def api_mm2(q_lmin, g, dp_kpa, k=0.65):
    return 11.78 * q_lmin / k * math.sqrt(g / dp_kpa)


def pick(a):
    for l, s in zip(LET, AM2):
        if s >= a - 1e-15:
            return l, s
    return None, None


Q, RHO, PS, OP, PB = 25.0, 1000.0, 10.0, 0.10, 0.0
p1 = PS * (1 + OP)
dp = p1 - PB
A = area(Q, RHO, PS, OP, PB)
Amm = A * 1e6
Ain = A / 0.00064516
let, asel = pick(A)
use = A / asel
A_api = api_mm2(Q * 1000 / 60, RHO / 999.0107539518483, dp * 100)
print('psv', p1, dp, Amm, Ain, let, asel * 1e6, use, A_api)
assert abs(A_api - Amm) / Amm < 1e-3
# with a rupture disc in front (Kc 0.9)
A_rd = area(Q, RHO, PS, OP, PB, kc=0.9)
let_rd, asel_rd = pick(A_rd)

# API 520 example 5 check (as reproduced in the fluids library)
qx, gx = 6814.0, 0.9
p1x = 1.1 * 1724.0
p2x = 0.2 * 1724.0
ex5 = 11.78 * qx / (0.65 * 0.97) * math.sqrt(gx / (p1x - p2x))
ex5_si = (qx / 60000) / (0.65 * 0.97) * math.sqrt(gx * 999.0 / (2 * (p1x - p2x) * 1000)) * 1e6
print('ex5', ex5, ex5_si)
assert abs(ex5 - 3066) < 2
let5, a5 = pick(ex5 / 1e6)

# sizing grid: letter for flow x set pressure (water, 10% overpressure, no backpressure)
QS = [5, 10, 25, 50, 100]
PSS = [3, 5, 10, 20, 40]
grid = ''.join(f'| {q:g} m³/h | ' + ' | '.join(f'{area(q, RHO, p, OP, 0) * 1e6:.0f} ({pick(area(q, RHO, p, OP, 0))[0] or "> T"})' for p in PSS) + ' |\n' for q in QS)
assert pick(area(25, RHO, 10, OP, 0))[0] == let

rows_let = ''.join(f'| {l} | {ai:.3f} | {ai * 645.16:.0f} |\n' for l, ai in zip(LET, AIN))


def kv10(re_):
    return (1 + 170 / re_) ** -0.5


def kv7(re_):
    return 1 / (0.9935 + 2.878 / re_ ** 0.5 + 342.75 / re_ ** 1.5)


RES = [100, 300, 1000, 3000, 10000, 100000]
rows_kv = ''.join(f'| {r:,} | {kv10(r):.3f} | {kv7(r):.3f} | {1 / kv10(r) - 1:+.1%} |\n' for r in RES)
re95 = 170 / (1 / 0.95 ** 2 - 1)
re99 = 170 / (1 / 0.99 ** 2 - 1)
print('kv', re95, re99)

# figure 1: required area against flow for three set pressures, letters as dashed lines
qq = [i / 2 for i in range(0, 121)]
ser = [(f'Set {p:g} bar g', [(q, area(q, RHO, p, OP, 0) * 1e6) for q in qq]) for p in (5, 10, 20)]
assert abs(dict(ser[1][1])[25.0] - Amm) < 1e-9
line_chart('relief-valve-area-vs-flow-api-526-letters',
           'Required liquid relief area rises in a straight line with flow',
           'Relieving flow of water (m³/h)', 'Required effective area (mm²)',
           ser,
           xticks=[0, 10, 20, 30, 40, 50, 60], yticks=[0, 100, 200, 300, 400, 500, 600, 700, 800, 900], xlim=(0, 60), ylim=(0, 900),
           notes=[n for i in range(1, 6) for n in (('hline', AIN[i] * 645.16, ''), ('text', 7.5, AIN[i] * 645.16 + 14, f'{LET[i]} {AIN[i] * 645.16:.0f} mm²'))]
                 + [('point', Q, Amm, ''), ('text', 58, 60, f'Point: {Q:g} m³/h at {PS:g} bar g needs {Amm:.0f} mm²')],
           legend_xy=(100, 95))

# figure 2: Kv against Reynolds number (log axis)
lx = [2 + i / 50 for i in range(0, 151)]
kvs = [('10th edition: (1 + 170/Re)^−0.5', [(x, kv10(10 ** x)) for x in lx]),
       ('Earlier editions', [(x, kv7(10 ** x)) for x in lx])]
line_chart('api-520-viscosity-correction-kv-vs-reynolds',
           'The viscosity correction only bites below a Reynolds number of a few thousand',
           'Reynolds number through the valve (log scale)', 'Viscosity correction Kv',
           kvs,
           xticks=[2, 3, 4, 5], yticks=[0.5, 0.6, 0.7, 0.8, 0.9, 1.0], xlim=(1.9, 5.1), ylim=(0.5, 1.02),
           xlabels={2: '100', 3: '1,000', 4: '10,000', 5: '100,000'},
           notes=[('hline', 0.95, 'Kv 0.95'), ('vline', math.log10(re95), f'Re {re95:,.0f}')],
           legend_xy=(330, 250))

kd_line = f'{Q:g} ÷ 3600 = {Q / 3600:.6f} m³/s'
P('engineering', 'relief-valve-sizing-calculator', f'''
title: Relief Valve Sizing Calculator (API 520 Liquid, API 526 Orifice)
description: Size a liquid relief valve to API 520 Part I. Get the required orifice area, relieving pressure and the API 526 letter from D to T that covers it.
category: engineering
{intro("A liquid relief valve must pass the full relieving flow while the pressure rises no further than the allowed overpressure. This relief valve sizing calculator applies the API 520 Part I liquid equation to find the effective orifice area, then picks the smallest API 526 orifice letter that covers it.",
       "Process and instrument engineers use it for a first sizing pass on pump discharge, thermal and blocked outlet cases, before the vendor confirms with certified coefficients.", 'relief valve sizing calculator')}
keywords: [relief valve sizing calculator, psv sizing calculator, api 520 liquid relief valve sizing, prv sizing, safety relief valve sizing, api 526 orifice letter, relief valve orifice area, liquid relief valve calculation]
published: {D}
updated: {D}
variables:
  - {{ id: Q, label: Required relieving flow, family: flow, unit: m3h, imperialUnit: gpm, default: {Q:g}, min: 0 }}
  - {{ id: rho, label: Liquid density at relieving conditions, family: density, unit: kgm3, imperialUnit: lbft3, default: {RHO:g}, min: 0 }}
  - {{ id: Ps, label: Set pressure (gauge), family: pressure, unit: bar, imperialUnit: psi, default: {PS:g}, min: 0 }}
  - {{ id: op, label: Allowable overpressure, family: percent, unit: '%', default: {OP * 100:g}, min: 0 }}
  - {{ id: Pb, label: Total backpressure at the outlet (gauge), family: pressure, unit: bar, imperialUnit: psi, default: {PB:g}, min: 0 }}
  - {{ id: Kd, label: Discharge coefficient Kd, default: 0.65, min: 0, help: '0.65 for preliminary sizing of a relief valve, 0.62 for a rupture disk alone, or the certified value from the vendor.' }}
  - {{ id: Kw, label: Backpressure correction Kw, default: 1, min: 0, help: '1.0 for conventional and pilot operated valves; balanced bellows valves take a value below 1 at higher backpressure.' }}
  - {{ id: Kc, label: Rupture disk combination factor Kc, default: 1, min: 0, help: '1.0 with no rupture disk, 0.9 with an uncertified rupture disk upstream of the valve.' }}
  - {{ id: Kv, label: Viscosity correction Kv, default: 1, min: 0, help: '1.0 for water-like liquids; see the table below for viscous ones.' }}
  - {{ id: P1, label: Relieving pressure (gauge), family: pressure, unit: bar, imperialUnit: psi }}
  - {{ id: dP, label: Pressure drop across the valve, family: pressure, unit: bar, imperialUnit: psi }}
  - {{ id: A, label: Required effective orifice area, family: area, unit: mm2, imperialUnit: in2 }}
  - id: L
    label: Smallest API 526 orifice letter that covers it
    decimals: 0
    bands:
''' + ''.join(f"      - {{ max: {i + 1.5}, label: '{l} orifice ({ai:.3f} in², {ai * 645.16:.0f} mm²)', color: '#16a34a' }}\n" for i, (l, ai) in enumerate(zip(LET, AIN)))
  + f'''      - {{ max: 1e12, label: 'Larger than a T orifice: split the flow between valves', color: '#dc2626' }}
  - {{ id: As, label: Effective area of that letter, family: area, unit: mm2, imperialUnit: in2 }}
  - {{ id: u, label: Share of the letter area needed, family: percent, unit: '%', decimals: 1 }}
equations:
  - P1 = Ps * (1 + op)
  - dP = P1 - Pb
  - A = Q / (Kd * Kw * Kc * Kv) * sqrt(rho / (2 * dP))
  - L = 1 + ''' + ' + '.join(f'step(A - {a:.10g})' for a in AM2) + '''
  - As = ''' + f'{AM2[0]:.10g} + ' + ' + '.join(f'step(A - {AM2[i]:.10g}) * {AM2[i + 1] - AM2[i]:.10g}' for i in range(len(AM2) - 1)) + f'''
  - u = A / As
chart: {{ x: Q, y: A, from: 0, to: 100 }}
faq:
  - q: Can I use this for steam or gas?
    a: "No. Vapours and gases use the separate critical and subcritical flow equations of API 520 Part I, with compressibility and the ratio of specific heats. This page covers liquids only."
  - q: Is the API 526 letter area the real bore of the valve?
    a: "No. The letters give the effective area to use with the API 520 equations and an effective Kd of 0.65. A vendor's actual area and certified coefficient are different numbers that must be used together."
related: [engineering/control-valve-kv-cv, engineering/hydrostatic-test-pressure, engineering/pressure-vessel-thickness, engineering/orifice-flow, engineering/water-hammer, engineering/pump-power]
''', f'''
## What area does a {Q:g} m³/h water relief need at {PS:g} bar g?

Take a positive displacement pump on water whose discharge can be blocked. The relief valve must pass the full {Q:g} m³/h, set at {PS:g} bar g, with {OP:.0%} allowable overpressure and discharge to an open drain, so there is no backpressure. The calculator works in SI base units:

- Relieving pressure: P1 = {PS:g} × (1 + {OP:g}) = **{p1:.1f} bar g**
- Pressure drop across the valve: {p1:.1f} − {PB:g} = {dp:.1f} bar = {dp * 1e5:,.0f} Pa
- Flow: {kd_line}
- Area: {Q / 3600:.6f} ÷ 0.65 × √({RHO:g} ÷ (2 × {dp * 1e5:,.0f})) = **{Amm:.1f} mm²** ({Ain:.4f} in²)

The smallest API 526 letter that covers {Amm:.0f} mm² is **{let}**, with {asel * 1e6:.0f} mm², so the valve uses {use:.0%} of its effective area. Put an uncertified rupture disk in front (Kc 0.9) and the need grows to {A_rd * 1e6:.1f} mm², which {'still fits the ' + let_rd + ' letter' if let_rd == let else 'moves it up to the ' + let_rd + ' letter'}.

## Which equation does API 520 use for liquids?

API 520 Part I sizes a liquid relief valve in metric units as

<p class="formula">A = 11.78 Q ÷ (K<sub>d</sub> K<sub>w</sub> K<sub>c</sub> K<sub>v</sub>) × √(G ÷ (P<sub>1</sub> − P<sub>2</sub>))</p>

with A in mm², Q in L/min, G the specific gravity and the pressures in kPa. Strip the unit conversions out and it is the plain orifice equation the calculator uses:

<p class="formula">A = Q ÷ (K<sub>d</sub> K<sub>w</sub> K<sub>c</sub> K<sub>v</sub>) × √(ρ ÷ (2 ΔP))</p>

with Q in m³/s, ρ in kg/m³ and ΔP in Pa. The open source fluids library traces the 11.78 constant to water at 999.01 kg/m³, and the two forms agree here: the metric API form gives {A_api:.1f} mm² for the same case. P1 is the set pressure plus the allowable overpressure, and P2 the backpressure, both gauge. The [guide to PSV sizing](ib:safety-relief-valve-psv-sizing) covers how the governing case sets the relieving flow.

![Line chart of required effective area against water flow from 0 to 60 m³/h for set pressures of 5, 10 and 20 bar g, three straight lines from the origin, with dashed lines at the API 526 E, F, G, H and J areas and a point at 25 m³/h and 10 bar g at {Amm:.0f} mm²](/charts/relief-valve-area-vs-flow-api-526-letters.svg)

Area grows in direct proportion to flow but only with the inverse square root of pressure, so doubling the set pressure from 5 to 10 bar g trims the area by about 29%, not half. Read where each line crosses a dashed letter to see the flow at which the next size is needed.

## How do the letters compare across flows and pressures?

Required area in mm², with the API 526 letter in brackets, for water at {OP:.0%} overpressure and no backpressure:

| Flow | 3 bar g | 5 bar g | 10 bar g | 20 bar g | 40 bar g |
|---|---|---|---|---|---|
{grid}
The 14 letters themselves, from the API 526 table as listed by Neutrium:

| Letter | Effective area (in²) | Effective area (mm²) |
|---|---|---|
{rows_let}
Neutrium notes these are the minimum effective areas a valve must have to meet API 526 and that they must be used with the API 520 Part I equations.

## When does viscosity change the answer?

For viscous liquids the standard applies Kv from the Reynolds number through the valve. The 10th edition uses Kv = (1 + 170 ÷ Re)<sup>−0.5</sup> for Re above 80, and recommends Kv = 1 when the viscosity is below 0.1 Pa·s. Earlier editions used a longer curve fit:

| Reynolds number | Kv, 10th edition | Kv, earlier editions | Extra area needed (10th edition) |
|---|---|---|---|
{rows_kv}
![Line chart of the viscosity correction Kv against Reynolds number from 100 to 100,000 on a log scale for the 10th edition and the earlier formula, both rising from about 0.6 to 1.0, with a dashed line at Kv 0.95 reached near Re {re95:,.0f}](/charts/api-520-viscosity-correction-kv-vs-reynolds.svg)

The chart shows the correction stays within 5% above a Reynolds number of about {re95:,.0f}, and is under 1% above {re99:,.0f}. Since Re depends on the area, size first with Kv = 1, compute Re, then resize. The library's run of API 520 example 5 (6,814 L/min of a 0.9 specific gravity liquid at 1,724 kPa g design pressure, 10% overpressure, 20% built-up backpressure and Kw 0.97) gives {ex5:,.0f} mm² before the viscosity step, matching the standard, whose final answer after the Kv step is 3,122 mm², a {let5} letter.

## Before you hand the sizing on

- **Use gauge pressures on both sides.** P1 and the backpressure must be on the same basis; the atmosphere cancels out of the drop.
- **Check Kw for bellows valves.** Conventional and pilot operated valves take 1.0, but a balanced bellows valve at 16.5% to 50% backpressure takes Kw = 1.165 − 0.01 × backpressure in percent, per LMNO's summary of the standard.
- **Do not mix effective and actual areas.** Use the vendor's actual area only with the vendor's certified Kd.
- **Account for a rupture disk.** Kc 0.9 applies when the combination is not certified; see [how a rupture disc works](ib:rupture-disc-explained) for where it sits.
- **Use the density at relieving temperature** for hot or light liquids.
''')


# ---------------------------------------------------------------- moving average
def sma_at(x, k, i):
    return sum(x[i - k + 1:i + 1]) / k


def wma_at(x, k, i):
    return sum((j + 1) * x[i - k + 1 + j] for j in range(k)) / (k * (k + 1) / 2)


def ema_series(x, k, seed='sma'):
    a = 2 / (k + 1)
    out = [None] * len(x)
    if seed == 'sma':
        e = sum(x[:k]) / k
        out[k - 1] = e
        start = k
    else:
        e = x[0]
        out[0] = e
        start = 1
    for i in range(start, len(x)):
        e = a * x[i] + (1 - a) * e
        out[i] = e
    return out


X = [48.2, 48.9, 49.5, 49.1, 50.3, 51.0, 50.6, 51.8, 52.4, 52.0, 53.1, 52.7, 51.9, 50.8, 50.2, 49.6, 50.4, 51.3, 52.6, 53.5]
K = 5
NX = len(X)
alpha = 2 / (K + 1)
sma = sma_at(X, K, NX - 1)
wma = wma_at(X, K, NX - 1)
ema_s = ema_series(X, K)
ema = ema_s[-1]
ema_f = ema_series(X, K, 'first')
last5 = X[-K:]
print('ma', sma, wma, ema, alpha)
# Same as the engine: EMA seeded with SMA of the first k values
e0 = sum(X[:K]) / K
seed_steps = [e0]
for v in X[K:]:
    seed_steps.append(alpha * v + (1 - alpha) * seed_steps[-1])
assert abs(seed_steps[-1] - ema) < 1e-12
prev_ema = ema_s[-2]

days = list(range(1, NX + 1))
rows_tail = ''.join(f'| {i + 1} | {X[i]:.1f} | {sma_at(X, K, i):.2f} | {wma_at(X, K, i):.2f} | {ema_s[i]:.2f} |\n' for i in range(NX - 8, NX))
diffs = [(i + 1, ema_f[i] - ema_s[i]) for i in range(K - 1, NX)]
rows_seed = ''.join(f'| {d} | {ema_s[d - 1]:.3f} | {ema_f[d - 1]:.3f} | {df:+.4f} |\n' for d, df in diffs if d in (5, 6, 8, 10, 15, 20))

# lag: centre of mass of the weights, in periods back from the newest value
lag_s = (K - 1) / 2
lag_w = sum(j * (K - j) for j in range(K)) / (K * (K + 1) / 2)
lag_e = (1 - alpha) / alpha
print('lag', lag_s, lag_w, lag_e)
PER = [3, 5, 10, 20, 50, 200]
rows_lag = ''.join(f'| {k} | {2 / (k + 1):.4f} | {(k - 1) / 2:g} | {sum(j * (k - j) for j in range(k)) / (k * (k + 1) / 2):.2f} | {(k - 1) / 2:g} |\n' for k in PER)
for k in PER:
    a_ = 2 / (k + 1)
    assert abs((1 - a_) / a_ - (k - 1) / 2) < 1e-9

# figure 1: the series and three averages
s_sma = [(i + 1, sma_at(X, K, i)) for i in range(K - 1, NX)]
s_wma = [(i + 1, wma_at(X, K, i)) for i in range(K - 1, NX)]
s_ema = [(i + 1, ema_s[i]) for i in range(K - 1, NX)]
assert abs(s_sma[-1][1] - sma) < 1e-12 and abs(s_ema[-1][1] - ema) < 1e-12
line_chart('moving-average-sma-wma-ema-5-day',
           'Five day averages of the same series: the EMA and WMA turn first',
           'Day', 'Value',
           [('Daily value', [(i + 1, v) for i, v in enumerate(X)]), ('SMA 5', s_sma), ('WMA 5', s_wma), ('EMA 5', s_ema)],
           xticks=[1, 4, 8, 12, 16, 20], yticks=[45, 46, 47, 48, 49, 50, 51, 52, 53, 54], xlim=(1, 20.5), ylim=(45, 54),
           dots=[(i + 1, v) for i, v in enumerate(X)],
           notes=[('point', 20, ema, ''), ('text', 19.6, 53.75, f'Day 20: SMA {sma:.2f}, EMA {ema:.2f}')],
           legend_xy=(300, 285))

# figure 2: weight given to each past value
wl = list(range(0, 16))
w_s = [(j, 1 / K if j < K else 0) for j in wl]
w_w = [(j, (K - j) / (K * (K + 1) / 2) if j < K else 0) for j in wl]
w_e = [(j, alpha * (1 - alpha) ** j) for j in wl]
assert abs(w_e[0][1] - alpha) < 1e-12
line_chart('moving-average-weights-by-age',
           'Weight each 5 period average puts on values of different age',
           'Age of the value (periods before the newest, 0 = newest)', 'Weight in the average',
           [('SMA 5', w_s), ('WMA 5', w_w), ('EMA 5 (α = 1/3)', w_e)],
           xticks=[0, 2, 4, 6, 8, 10, 12, 14], yticks=[0, 0.1, 0.2, 0.3, 0.4], xlim=(0, 15), ylim=(0, 0.4),
           legend_xy=(470, 70))

data_txt = ', '.join(f'{v:g}' for v in X)
P('statistics', 'moving-average-calculator', f'''
title: Moving Average Calculator (SMA, WMA and EMA)
description: Paste a series and get the latest simple, weighted and exponential moving average for any period, with the smoothing factor and how the EMA is seeded.
category: statistics
{intro("A moving average smooths a series by averaging a sliding window of its most recent values, so the trend shows through the day to day noise. This moving average calculator takes a pasted list in time order and returns the latest simple, linearly weighted and exponential moving averages for the period you choose.",
       "Traders use it on closing prices, analysts on weekly sales, and engineers on noisy process readings.", 'moving average calculator')}
keywords: [moving average calculator, simple moving average calculator, exponential moving average calculator, ema calculator, sma calculator, weighted moving average calculator, moving average formula, ema smoothing factor]
published: {D}
updated: {D}
dataset:
  label: Your series, oldest first
  default: '{data_txt}'
  placeholder: 'e.g. 12, 15, 9, 22, 18'
  help: 'Paste values in time order, oldest first, separated by commas, spaces or new lines.'
variables:
  - {{ id: k, label: Period (number of values in the window), default: {K}, min: 1, decimals: 0 }}
  - {{ id: n, label: Number of values n, decimals: 0 }}
  - {{ id: xl, label: Latest value }}
  - {{ id: s, label: Simple moving average (SMA) }}
  - {{ id: w, label: Weighted moving average (WMA) }}
  - {{ id: em, label: Exponential moving average (EMA) }}
  - {{ id: a, label: EMA smoothing factor α = 2 ÷ (k + 1), decimals: 4 }}
  - {{ id: gs, label: Latest value above the SMA, family: percent, unit: '%', decimals: 2 }}
equations:
  - n = data_n
  - xl = data_last
  - s = sma(k)
  - w = wma(k)
  - em = ema(k)
  - a = 2 / (k + 1)
  - gs = xl / s - 1
chart: {{ x: k, y: s, from: 1, to: 20 }}
faq:
  - q: Why does my EMA differ from my charting app?
    a: "Usually the seed. This calculator starts the EMA from the SMA of the first k values; some tools start from the first value instead. The table above shows the gap fading but not vanishing on a short series."
  - q: What period should I use?
    a: "Shorter periods follow the data closely but keep more noise; longer ones are smoother but later. Wealthsimple lists 50 and 200 days as popular for prices, and TradingView notes 12 and 26 day EMAs for MACD."
related: [statistics/mean-median-mode, statistics/standard-deviation, statistics/linear-regression-calculator, statistics/control-chart, statistics/percentile-calculator, math/average]
''', f'''
## Twenty days, three averages

The default series is {NX} daily readings, oldest first. With a {K} day window the calculator returns, for day {NX}:

- **SMA:** ({' + '.join(f'{v:g}' for v in last5)}) ÷ {K} = **{sma:.2f}**
- **WMA:** (1 × {last5[0]:g} + 2 × {last5[1]:g} + 3 × {last5[2]:g} + 4 × {last5[3]:g} + 5 × {last5[4]:g}) ÷ 15 = **{wma:.2f}**
- **EMA:** α = 2 ÷ ({K} + 1) = {alpha:.4f}; yesterday's EMA was {prev_ema:.3f}, so {alpha:.4f} × {X[-1]:g} + {1 - alpha:.4f} × {prev_ema:.3f} = **{ema:.2f}**

The latest value, {X[-1]:g}, is {X[-1] / sma - 1:.2%} above the SMA. All three averages sit below it because the series has climbed for four days, and each average still carries older, lower values.

The last eight days side by side:

| Day | Value | SMA 5 | WMA 5 | EMA 5 |
|---|---|---|---|---|
{rows_tail}
![Line chart of {NX} daily values from 48.2 to 53.5 with dots, and the 5 day SMA, WMA and EMA lines from day 5, all following the rise to day 11, the dip to day 16 and the final climb, with the EMA and WMA turning before the SMA; day 20 SMA {sma:.2f}, EMA {ema:.2f}](/charts/moving-average-sma-wma-ema-5-day.svg)

Follow the dip after day 11: the WMA and EMA turn down and back up sooner than the SMA, which waits until the high values have dropped out of its window.

## The three formulas

<p class="formula">SMA = (x<sub>t</sub> + x<sub>t−1</sub> + … + x<sub>t−k+1</sub>) ÷ k &nbsp;&nbsp; WMA = Σ i · x<sub>i</sub> ÷ (k (k + 1) ÷ 2) &nbsp;&nbsp; EMA<sub>t</sub> = α x<sub>t</sub> + (1 − α) EMA<sub>t−1</sub>, α = 2 ÷ (k + 1)</p>

In the WMA the newest value gets weight k, the oldest weight 1. The EMA has no window edge at all: every past value keeps a share that shrinks by (1 − α) each period. This is the same arithmetic as a first order low pass filter, which is why an EMA on sensor data behaves like the [damping setting on a pressure transmitter](ib:pressure-transmitter-damping-response-time) or an [RC low pass filter](ib:rc-low-pass-high-pass-filter).

![Line chart of the weight given to each value by age for 5 period averages: SMA flat at 0.2 for the five newest values then zero, WMA falling in a straight line from 0.33 to 0.07, EMA falling as a curve from 0.33 and never reaching zero](/charts/moving-average-weights-by-age.svg)

The weight chart explains the lag. Average the age of the values, weighted as drawn, and the SMA is centred {lag_s:g} periods back, the WMA {lag_w:.2f} and the EMA {lag_e:g}. The EMA and SMA have the same centre of mass, but the EMA puts a third of its weight on the newest value, so a fresh move shows up at once.

## Lag and smoothing factor by period

| Period k | EMA α | SMA lag (periods) | WMA lag (periods) | EMA lag (periods) |
|---|---|---|---|---|
{rows_lag}
A 200 day SMA describes the price of about {(200 - 1) / 2:g} days ago. TradingView puts it plainly: all moving averages tend to suffer from recurring lag.

## How the EMA starts

The EMA needs a starting value. Oracle's documentation says the first EMA is arbitrary and can be the first data value or, often, a simple moving average; Wealthsimple's worked example seeds with the SMA. This calculator uses the SMA of the first {K} values, {e0:.2f}. Seeding with the first value instead gives:

| Day | EMA, seeded with SMA | EMA, seeded with first value | Difference |
|---|---|---|---|
{rows_seed}
The seed's influence shrinks by (1 − α) = {1 - alpha:.4f} each day, so after {NX - K} updates a {K} day EMA has nearly forgotten it. A 20 day EMA keeps {1 - 2 / 21:.3f} of the old value at each step, so its seed fades far more slowly. Give an EMA at least a few times k values before trusting it.

## Which average to use

| You want | Use | Why |
|---|---|---|
| A plain, easy to check average of the last k values | SMA | Equal weights, no seed, identical in every tool |
| A quicker reaction with a hard window | WMA | Linear weights, old values drop out after k periods |
| The quickest reaction and a running update | EMA | One multiply per new value, no list to keep |
| Comparison with someone else's chart | Same type, period and seed | Different seeds give different early values |
''')
print(len(DONE), 'pages:', ' '.join(DONE))
