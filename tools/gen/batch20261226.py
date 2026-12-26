"""Batch daily/2026-12-26 (goes live 2026-12-26 at 07:30 IST): 2 calculators.
Engineering (capacitance level probe: coaxial rod in a stilling well, level from capacitance and the
level error when the dielectric constant drifts) and math (ratio to percentage, two or three parts).
Every table, figure and worked example is computed here from the calculator defaults.
Shapes: data led with named headings, table first, ending on a commissioning checklist (capacitance probe);
Q and A with question headings, formula second, ending on common mistakes (ratio to percentage).

Sources opened in this run:
- ABB Measurement & Analytics, Supplementary Information, List of Dielectric Constants (SI/Level_Dielectric_Constants-EN
  Rev. A 01.2022): hexane 1.9, diesel fuel 2.1, heating oil 2.1, transformer oil 2.1, heavy fuel oil 2.2, benzene 2.3,
  toluene 2.4, glycerol 13.2, ethanol 16.2, acetone 21.5, methanol 33.0, water 80.3; the value depends on frequency,
  temperature, humidity and moisture among other factors; the chart is for reference only.
- Wikipedia, Vacuum permittivity: epsilon_0 = 8.8541878188(14) x 10^-12 F/m (CODATA 2022); in vacuum epsilon_r = 1.
"""
import sys, math, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from page import page
from ib import intro as _intro
from svgchart import line_chart
D = '2026-12-26'
DASH = re.compile('[' + chr(0x2013) + chr(0x2014) + ']')
DONE = []
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')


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
    rel = re.search(r'^related: \[(.*)\]$', fm, re.M).group(1).split(', ')
    for r in rel:
        assert os.path.exists(os.path.join(ROOT, 'src/content/calculators', r + '.mdx')), r
    body = re.sub(r'(?<=[\s(*|;])-(?=\d)', '−', body)
    body = re.sub(r'\]\(ib:([a-z0-9-]+)\)', lambda m: f'](https://www.instrumentationblog.in/{m.group(1)}/)', body)
    n = len(body.split())
    print(slug, 'body words', n)
    assert 500 <= n <= 1150, (slug, n)
    page(cat, slug, fm, body)
    DONE.append(f'{cat}/{slug}')


# ---------------------------------------------------------------- capacitance level probe
E0 = 8.8541878188e-12


def cap(d_mm, D_mm, L, h, er, eg=1.0):
    k = 2 * math.pi * E0 / math.log(D_mm / d_mm)
    C = k * (er * h + eg * (L - h))
    ce, cf = k * eg * L, k * er * L
    return dict(k=k, C=C, ce=ce, cf=cf, span=cf - ce, s=k * (er - eg), frac=(C - ce) / (cf - ce))


DR, DW, LL, HH, ER, EG = 20.0, 100.0, 2.0, 1.2, 2.1, 1.0
c = cap(DR, DW, LL, HH, ER, EG)
print('cap', {k: v * 1e12 if k not in ('frac',) else v for k, v in c.items()})
lnr = math.log(DW / DR)
assert abs(c['frac'] - HH / LL) < 1e-12

LIQ = [('Hexane', 1.9), ('Diesel fuel', 2.1), ('Toluene', 2.4), ('Glycerol', 13.2), ('Ethanol', 16.2), ('Acetone', 21.5), ('Methanol', 33.0)]
rows_liq = ''.join(f"| {n} | {e:g} | {cap(DR, DW, LL, 1, e)['s'] * 1e12:.1f} | {cap(DR, DW, LL, LL, e)['span'] * 1e12:.0f} | {cap(DR, DW, LL, LL, e)['cf'] / cap(DR, DW, LL, LL, e)['ce']:.1f} |\n" for n, e in LIQ)
assert abs(cap(DR, DW, LL, 1, 2.1)['s'] - c['s']) < 1e-20

WELLS = [30, 40, 50, 80, 100, 150, 200]
rows_geo = ''.join(f"| {w} | {w / DR:g} | {cap(DR, w, LL, 0, ER)['k'] * 1e12:.1f} | {cap(DR, w, LL, 0, ER)['s'] * 1e12:.1f} | {cap(DR, w, LL, 0, ER)['span'] * 1e12:.0f} |\n" for w in WELLS)
s50, s200 = cap(DR, 50, LL, 0, ER)['s'], cap(DR, 200, LL, 0, ER)['s']


def indicated(h, e_cal, e_act, eg=1.0):
    return h * (e_act - eg) / (e_cal - eg)


ACT = [1.9, 2.0, 2.2, 2.4]
rows_err = ''.join(f"| {e:g} | {cap(DR, DW, LL, HH, e)['C'] * 1e12:.1f} | {indicated(HH, ER, e):.3f} | {(indicated(HH, ER, e) - HH) * 1000:+.0f} |\n" for e in ACT)
e22 = (indicated(HH, ER, 2.2) - HH) * 1000
e24 = (indicated(HH, ER, 2.4) - HH) * 1000
e_glyc = (indicated(HH, 13.2, 13.2 * 1.1) - HH) * 1000  # 10% drift on a high dielectric liquid
e_dies = (indicated(HH, 2.1, 2.1 * 1.1) - HH) * 1000

# figure 1: capacitance against level for three well sizes, diesel
hh = [i * 0.05 for i in range(0, 41)]
ser = [(f'{w:g} mm well (D/d = {w / DR:g})', [(h, cap(DR, w, LL, h, ER)['C'] * 1e12) for h in hh]) for w in (40, 100, 200)]
assert abs(dict(ser[1][1])[hh[24]] - c['C'] * 1e12) < 1e-9
line_chart('capacitance-level-probe-capacitance-vs-level',
           'Capacitance of a 20 mm rod in diesel rises in a straight line with level',
           'Liquid level above the probe tip (m), 2 m active length', 'Probe capacitance (pF)',
           ser,
           xticks=[0, 0.5, 1, 1.5, 2], yticks=[0, 100, 200, 300, 400, 500], xlim=(0, 2), ylim=(0, 500),
           notes=[('point', HH, c['C'] * 1e12, ''), ('text', 1.95, 30, f"Marked: {HH:g} m in a {DW:g} mm well, {c['C'] * 1e12:.0f} pF")],
           legend_xy=(90, 62))

# figure 2: indicated level error against the real dielectric constant, probe calibrated on 2.1
ee = [1.8 + i * 0.01 for i in range(0, 81)]
ser2 = [(f'True level {h:g} m', [(e, (indicated(h, ER, e) - h) * 1000) for e in ee]) for h in (0.5, 1.2, 2.0)]
assert abs(dict(ser2[1][1])[ee[40]] - e22) < 1e-6
line_chart('capacitance-level-error-vs-dielectric-constant',
           'A probe set up for 2.1 misreads level when the liquid changes',
           'Real dielectric constant of the liquid (calibrated for 2.1)', 'Indicated minus true level (mm)',
           ser2,
           xticks=[1.8, 2.0, 2.2, 2.4, 2.6], yticks=[-800, -400, 0, 400, 800, 1200], xlim=(1.8, 2.6), ylim=(-800, 1200),
           ylabels={-800: '−800', -400: '−400'},
           notes=[('hline', 0, 'No error at 2.1'), ('point', 2.2, e22, '')],
           legend_xy=(90, 62))

P('engineering', 'capacitance-level-probe-calculator', f'''
title: Capacitance Level Probe Calculator (Rod in a Stilling Well)
description: Work out the capacitance of a rod level probe from rod and well diameter, length, level and dielectric constant, or find the level from a reading.
category: engineering
{intro("A rod probe and the metal well or tank wall around it form a coaxial capacitor whose value grows as liquid with a higher dielectric constant replaces the vapour. This capacitance level probe calculator gives the empty, full and present capacitance, the pF per metre and the level from a measured value, following the principle of [capacitance level measurement](ib:capacitance-level-measurement).",
       "Instrument engineers use it to check that a liquid gives enough span before buying a probe and to sanity check readings during commissioning.", 'capacitance level probe calculator')}
keywords: [capacitance level probe calculator, capacitance level sensor calculation, capacitive level transmitter calculation, coaxial capacitance level, capacitance per metre level probe, dielectric constant level measurement, rf capacitance level]
published: {D}
updated: {D}
variables:
  - {{ id: d, label: Probe rod outside diameter, family: length, unit: mm, imperialUnit: in, default: {DR:g}, min: 0 }}
  - {{ id: Dw, label: Inside diameter of the stilling well or coaxial tube, family: length, unit: mm, imperialUnit: in, default: {DW:g}, min: 0, help: 'Must be larger than the rod. For a rod in the middle of a round metal tank, use the tank inside diameter.' }}
  - {{ id: L, label: Active probe length, family: length, unit: m, imperialUnit: ft, default: {LL:g}, min: 0 }}
  - {{ id: h, label: Liquid level above the probe tip, family: length, unit: m, imperialUnit: ft, default: {HH:g}, min: 0 }}
  - {{ id: er, label: Dielectric constant of the liquid, default: {ER:g}, min: 1, help: 'From ABB list of dielectric constants: hexane 1.9, diesel fuel 2.1, toluene 2.4, glycerol 13.2, ethanol 16.2, acetone 21.5, methanol 33.0.' }}
  - {{ id: eg, label: Dielectric constant of the vapour space, default: {EG:g}, min: 1, help: '1 for air or vapour at low pressure.' }}
  - {{ id: k, label: Capacitance per metre with vacuum between the electrodes, family: capacitance, unit: pF, decimals: 2 }}
  - {{ id: C, label: Probe capacitance at this level, family: capacitance, unit: pF, decimals: 1 }}
  - {{ id: Ce, label: Capacitance with the tank empty, family: capacitance, unit: pF, decimals: 1 }}
  - {{ id: Cf, label: Capacitance with the probe fully covered, family: capacitance, unit: pF, decimals: 1 }}
  - {{ id: dC, label: Span from empty to full, family: capacitance, unit: pF, decimals: 1 }}
  - {{ id: s, label: Capacitance change per metre of level, family: capacitance, unit: pF, decimals: 2 }}
  - {{ id: f, label: Level as a share of the active length, family: percent, unit: '%', decimals: 1 }}
equations:
  - k = 2 * pi * 8.8541878188e-12 / ln(Dw / d)
  - C = k * (er * h + eg * (L - h))
  - Ce = k * eg * L
  - Cf = k * er * L
  - dC = Cf - Ce
  - s = k * (er - eg)
  - f = h / L
chart: {{ x: h, y: C, from: 0, to: {LL:g} }}
faq:
  - q: Does this work for water and other conductive liquids?
    a: "Not directly. The model assumes a bare rod in a liquid that does not conduct. With a conductive liquid the rod must be insulated, and the coating, not the liquid, then sets most of the capacitance, so use the probe maker's data."
related: [engineering/ultrasonic-level, engineering/dp-level-range, engineering/interface-level, engineering/4-20ma-scaling, physics/parallel-plate-capacitor, electronics/capacitors-series-parallel]
''', f'''
## Span per metre for seven liquids

The first question for any capacitance probe is whether the liquid gives enough signal. For a {DR:g} mm rod centred in a {DW:g} mm metal stilling well, {LL:g} m active length, with dielectric constants from ABB's list of dielectric constants:

| Liquid | Dielectric constant | Change per metre (pF/m) | Span over {LL:g} m (pF) | Full ÷ empty |
|---|---|---|---|---|
{rows_liq}
Hydrocarbons such as hexane, diesel and toluene give only {cap(DR, DW, LL, 1, 1.9)['s'] * 1e12:.0f} to {cap(DR, DW, LL, 1, 2.4)['s'] * 1e12:.0f} pF per metre, about one probe capacitance doubling from empty to full. Alcohols and acetone give ten times more. ABB adds that a dielectric constant depends on frequency, temperature and moisture, so treat any listed value as a starting point, as the article on [dielectric constant in level measurement](ib:dielectric-constant-level-measurement) also explains.

## The coaxial capacitor behind the probe

A rod of diameter d inside a tube of inside diameter D is a cylindrical capacitor. Per metre of length, with vacuum between the electrodes, it holds k = 2π ε<sub>0</sub> ÷ ln(D ÷ d), where ε<sub>0</sub> = 8.8541878188 × 10<sup>−12</sup> F/m (CODATA 2022). The wetted part and the vapour part act as two capacitors in parallel, so they simply add:

<p class="formula">C = k × [ε<sub>r</sub> h + ε<sub>g</sub> (L − h)] &nbsp;&nbsp; k = 2π ε<sub>0</sub> ÷ ln(D ÷ d)</p>

Because C is a straight line in h, the level follows from a reading as h = (C − C<sub>empty</sub>) ÷ [k (ε<sub>r</sub> − ε<sub>g</sub>)]. Leave the level blank and enter a capacitance to use the calculator that way.

## Diesel at {HH:g} m, worked through

Rod {DR:g} mm, well {DW:g} mm, active length {LL:g} m, diesel with ε<sub>r</sub> = {ER:g}, vapour ε<sub>g</sub> = {EG:g}, level {HH:g} m:

- ln({DW:g} ÷ {DR:g}) = {lnr:.4f}, so k = 2π × 8.8541878188 × 10<sup>−12</sup> ÷ {lnr:.4f} = **{c['k'] * 1e12:.2f} pF/m**
- Empty: {c['k'] * 1e12:.2f} × {EG:g} × {LL:g} = **{c['ce'] * 1e12:.1f} pF**; full: {c['k'] * 1e12:.2f} × {ER:g} × {LL:g} = **{c['cf'] * 1e12:.1f} pF**
- At {HH:g} m: {c['k'] * 1e12:.2f} × ({ER:g} × {HH:g} + {EG:g} × {LL - HH:g}) = **{c['C'] * 1e12:.1f} pF**
- Span {c['span'] * 1e12:.1f} pF, or **{c['s'] * 1e12:.2f} pF per metre**; the level is {c['frac']:.0%} of the active length

![Line chart of probe capacitance against liquid level from 0 to 2 m for a 20 mm rod in diesel inside 40, 100 and 200 mm wells, three straight rising lines with the 40 mm well steepest, and the {HH:g} m point in the 100 mm well marked at {c['C'] * 1e12:.0f} pF](/charts/capacitance-level-probe-capacitance-vs-level.svg)

The lines are straight, which is why a two point calibration (empty and full) is enough. Their slope, not their height, is the useful signal: the tighter the well, the steeper the line.

## Rod and well diameter

Since k depends on ln(D ÷ d), the geometry matters but only logarithmically. For the same {DR:g} mm rod in diesel over {LL:g} m:

| Well inside diameter (mm) | D ÷ d | k (pF/m) | Change per metre (pF/m) | Span (pF) |
|---|---|---|---|---|
{rows_geo}
Going from a 200 mm to a 50 mm well raises the sensitivity from {s200 * 1e12:.1f} to {s50 * 1e12:.1f} pF/m. A rod hanging in a large tank sees a much weaker field, which is why low dielectric liquids are usually measured with a coaxial probe or a stilling well.

## When the dielectric constant drifts

The transmitter only sees capacitance, so it reads level correctly only if the liquid keeps the dielectric constant it was calibrated on. With empty and full set on diesel at {ER:g}, the indicated level is h × (ε<sub>actual</sub> − ε<sub>g</sub>) ÷ (ε<sub>cal</sub> − ε<sub>g</sub>). At a true {HH:g} m:

| Real dielectric constant | Capacitance (pF) | Indicated level (m) | Error (mm) |
|---|---|---|---|
{rows_err}
![Line chart of indicated minus true level against the real dielectric constant from 1.8 to 2.6 for a probe calibrated on 2.1, three straight lines for true levels of 0.5, 1.2 and 2.0 m crossing zero at 2.1, the 2.0 m line steepest](/charts/capacitance-level-error-vs-dielectric-constant.svg)

A change from {ER:g} to 2.2, which is the difference between diesel and heavy fuel oil in ABB's list, already reads {e22:+.0f} mm high at {HH:g} m, and the error grows with level. The low dielectric case is the sensitive one: a 10% rise in ε<sub>r</sub> gives {e_dies:+.0f} mm on diesel but only {e_glyc:+.0f} mm on glycerol at 13.2, because the error scales with the change divided by (ε<sub>r</sub> − 1).

## Commissioning checklist

- Check the span: with the numbers above, confirm the transmitter can resolve the pF per metre you need for your required level accuracy.
- Calibrate on the real product, empty and full, rather than on water or a listed value; the [calibration of a capacitance level transmitter](ib:capacitance-type-level-transmitter-calibration) follows the same two point idea.
- Expect a product or temperature change to shift the reading in proportion to level, as the error table shows.
- Keep the rod centred and the well clean; build up on the rod adds capacitance the transmitter reads as level.
- For conductive liquids, switch to an insulated probe and the maker's sizing data.
''')


# ---------------------------------------------------------------- ratio to percentage
def split(a, b, c=0.0):
    t = a + b + c
    return dict(t=t, pa=a / t, pb=b / t, pc=c / t, ab=a / b, ba=b / a)


A0, B0, C0 = 3.0, 2.0, 0.0
r = split(A0, B0, C0)
print('ratio', r)
assert abs(r['pa'] - 0.6) < 1e-12 and abs(r['ab'] - 1.5) < 1e-12

RAT = [(1, 1), (1, 2), (2, 1), (1, 3), (3, 1), (2, 3), (3, 2), (1, 4), (4, 1), (3, 7), (7, 3), (1, 9), (9, 1), (16, 9)]
rows_rat = ''.join(f"| {a}:{b} | {split(a, b)['pa'] * 100:.2f}% | {split(a, b)['pb'] * 100:.2f}% | {split(a, b)['ab'] * 100:.1f}% |\n" for a, b in RAT)
assert f"{split(3, 2)['pa'] * 100:.2f}" == '60.00'
t3 = split(1, 2, 4)
sum3 = sum(round(t3[k] * 100, 1) for k in ('pa', 'pb', 'pc'))
t111 = split(1, 1, 1)
sum111 = 3 * round(t111['pa'] * 100, 2)
print('sums', sum3, sum111)

# reverse: percentages to a ratio
def to_ratio(pa_pct):
    a, b = round(pa_pct * 100), round((100 - pa_pct) * 100)
    g = math.gcd(a, b)
    return a // g, b // g


assert to_ratio(60) == (3, 2) and to_ratio(37.5) == (3, 5)

# figure 1: share of A and B against a / b
rr = [i * 0.05 for i in range(0, 201)]
ser1 = [('Share of A', [(x, x / (1 + x) * 100) for x in rr]), ('Share of B', [(x, 100 / (1 + x)) for x in rr])]
assert abs(dict(ser1[0][1])[rr[30]] - r['pa'] * 100) < 1e-9
line_chart('ratio-to-percentage-share-vs-ratio',
           'Share of the whole for a ratio A:B levels off as A grows',
           'A ÷ B (for example 3:2 is 1.5)', 'Share of the whole (%)',
           ser1,
           xticks=[0, 2, 4, 6, 8, 10], yticks=[0, 20, 40, 60, 80, 100], xlim=(0, 10), ylim=(0, 100),
           notes=[('hline', 50, '1:1 gives 50% each'), ('point', 1.5, 60, ''), ('point', 1.5, 40, ''), ('text', 6.6, 57, 'Marked: 3:2 gives 60% and 40%')],
           legend_xy=(520, 250))

# figure 2: the two readings of a ratio
rr2 = [i * 0.02 for i in range(0, 151)]
ser2 = [('A as % of B (A ÷ B)', [(x, x * 100) for x in rr2]), ('A as % of the whole (A ÷ (A + B))', [(x, x / (1 + x) * 100) for x in rr2])]
assert abs(dict(ser2[0][1])[rr2[75]] - r['ab'] * 100) < 1e-9
line_chart('ratio-percent-of-part-vs-percent-of-whole',
           'Two percentages from one ratio: they agree only near zero',
           'A ÷ B', 'Percentage (%)',
           ser2,
           xticks=[0, 0.5, 1, 1.5, 2, 2.5, 3], yticks=[0, 50, 100, 150, 200, 250, 300], xlim=(0, 3), ylim=(0, 300),
           notes=[('point', 1.5, 150, '3:2, 150%'), ('point', 1.5, 60, '3:2, 60%')],
           legend_xy=(90, 62))

P('math', 'ratio-to-percentage-calculator', f'''
title: Ratio to Percentage Calculator (Two or Three Parts)
description: Convert a ratio such as 3:2 or 1:2:4 into percentages of the whole, and see each part as a percentage of the other. Works with decimals too.
category: math
{intro("A ratio says how big each part is compared with the others; a percentage says how big each part is compared with the whole. This ratio to percentage calculator turns a ratio of two or three parts into the share of each part, and also gives A as a percentage of B.",
       "Students, cooks, lab staff and anyone splitting costs or mixing products use it to read a ratio as a split that adds up to 100%.", 'ratio to percentage calculator')}
keywords: [ratio to percentage calculator, convert ratio to percentage, ratio as a percentage, 3:2 ratio percentage, ratio to percent, part to whole ratio percentage, three part ratio percentage]
published: {D}
updated: {D}
variables:
  - {{ id: a, label: Part A, default: {A0:g}, min: 0 }}
  - {{ id: b, label: Part B, default: {B0:g}, min: 0 }}
  - {{ id: c, label: Part C (leave 0 for a two part ratio), default: {C0:g}, min: 0 }}
  - {{ id: T, label: Total number of parts, decimals: 4 }}
  - {{ id: pa, label: A as a share of the whole, family: percent, unit: '%', decimals: 2 }}
  - {{ id: pb, label: B as a share of the whole, family: percent, unit: '%', decimals: 2 }}
  - {{ id: pc, label: C as a share of the whole, family: percent, unit: '%', decimals: 2 }}
  - {{ id: ab, label: A as a percentage of B, family: percent, unit: '%', decimals: 2 }}
  - {{ id: ba, label: B as a percentage of A, family: percent, unit: '%', decimals: 2 }}
equations:
  - T = a + b + c
  - pa = a / (a + b + c)
  - pb = b / (a + b + c)
  - pc = c / (a + b + c)
  - ab = a / b
  - ba = b / a
chart: {{ x: a, y: pa, from: 0, to: 20 }}
faq:
  - q: Can the parts be decimals or large numbers?
    a: "Yes. 1.5:1 gives the same percentages as 3:2, and 300:200 does too, because only the proportions between the parts matter."
related: [math/ratio, math/percentage, math/percentage-change, math/fraction-calculator, math/decimal-to-fraction-calculator, statistics/odds-probability]
''', f'''
## What does a ratio of 3:2 mean as a percentage?

A ratio of 3:2 means 3 parts of A for every 2 parts of B, so 5 parts in all. A is 3 of those 5 parts, **{r['pa']:.0%}** of the whole, and B is 2 of 5, **{r['pb']:.0%}**. That is the answer most people want when they ask for a ratio as a percentage: a split that adds up to 100%.

There is a second reading. A is 3 ÷ 2 = **{r['ab']:.0%}** of B, and B is 2 ÷ 3 = **{r['ba']:.2%}** of A. Both are correct; they answer different questions, so the calculator shows them side by side.

## How is the split worked out?

Add the parts to get the total, then divide each part by that total:

<p class="formula">share of A = A ÷ (A + B + C) × 100% &nbsp;&nbsp; A as % of B = A ÷ B × 100%</p>

For the default 3:2 (C = 0): total = {A0:g} + {B0:g} + {C0:g} = {r['t']:g}; A = {A0:g} ÷ {r['t']:g} = {r['pa']:.2f} = **{r['pa'] * 100:.2f}%**; B = {B0:g} ÷ {r['t']:g} = **{r['pb'] * 100:.2f}%**; A ÷ B = {r['ab']:g} = **{r['ab'] * 100:.2f}%**. The order matters: 2:3 swaps the shares to {split(2, 3)['pa']:.0%} and {split(2, 3)['pb']:.0%}.

![Line chart of the share of the whole for A and for B against A ÷ B from 0 to 10, the share of A rising steeply then flattening towards 100% and the share of B falling towards 0, crossing at 50% where the ratio is 1:1, with 3:2 marked at 60% and 40%](/charts/ratio-to-percentage-share-vs-ratio.svg)

The chart shows why large ratios feel less different than they look: 4:1 is already {split(4, 1)['pa']:.0%}, while 9:1 only reaches {split(9, 1)['pa']:.0%}. Each extra part of A adds less to its share.

## Which reading do you need?

Use the **share of the whole** when the ratio describes a mixture or a split: ingredients, a two way cost split, a class of students by group. Use **A as a percentage of B** when you compare one quantity against another as a base, such as this year against last year or one product against a reference.

![Line chart of two percentages against A ÷ B from 0 to 3: A as a percentage of B is a straight line up to 300%, while A as a share of the whole curves and stays below 75%, with 3:2 marked at 150% and 60%](/charts/ratio-percent-of-part-vs-percent-of-whole.svg)

The two lines start together for small ratios and separate fast. At 3:2 they are {r['ab'] * 100:.0f}% and {r['pa'] * 100:.0f}%, which is why mixing them up gives such different answers.

## How do common ratios convert?

| Ratio A:B | A share of whole | B share of whole | A as % of B |
|---|---|---|---|
{rows_rat}
Reading the table backwards turns a percentage split into a ratio: 60% and 40% is 60:40, which divides down by 20 to {to_ratio(60)[0]}:{to_ratio(60)[1]}; 37.5% and 62.5% is {to_ratio(37.5)[0]}:{to_ratio(37.5)[1]}.

## What about three parts?

The method is the same: add every part. For 1:2:4, the total is 7, so the shares are {t3['pa'] * 100:.2f}%, {t3['pb'] * 100:.2f}% and {t3['pc'] * 100:.2f}%. Rounded to one decimal place they add to {sum3:.1f}%, so a rounded split can be off by a tenth, which is not an error in the ratio. With 1:1:1 each part is {t111['pa'] * 100:.2f}% and the rounded figures add to {sum111:.2f}%.

## Where do ratio percentages go wrong?

- **Dividing one part by the other** when you wanted the split: 3:2 is 60% and 40%, not 150%.
- **Swapping the order:** 2:3 and 3:2 give opposite shares; keep A as the first number of the ratio.
- **Forgetting a part:** in 1:2:4, B is 2 of 7 parts, {t3['pb']:.1%}, not 2 of 3.
- **Adding percentages of a part:** "A is 50% more than B" is the ratio 3:2, but that does not make A 50% of the whole.
- **Forcing rounded shares to 100%** by changing one of them without saying so; report the rounding instead.
''')
print(len(DONE), 'pages:', ' '.join(DONE))
