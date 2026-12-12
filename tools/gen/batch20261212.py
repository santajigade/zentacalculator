"""Batch 2026-12-12 (goes live 2026-12-12 at 07:30 IST): 2 calculators. Engineering (pressure gauge accuracy from
EN 837-1 class or ASME B40.100 grade) and math (decimal to fraction, exact and nearest ruler fraction). Every table and
worked example is computed here from the calculator defaults. Shapes: data led analysis ending on a selection checklist
(gauge), comparison ending on a decision table (decimal to fraction)."""
import sys, math, os, re
from fractions import Fraction
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from page import page
from ib import intro as _intro
from svgchart import line_chart, ruler
D = '2026-12-12'
DASH = re.compile('[' + chr(0x2013) + chr(0x2014) + ']')
DONE = []


def intro(p1, p2, phrase):
    assert phrase.lower() in p1.lower(), phrase
    t = p1 + '\n\n' + p2
    plain = re.sub(r'\]\(ib:[a-z0-9-]+\)', ']', t)
    n = len(plain.split())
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
    assert 500 <= n <= 1150, (slug, n)
    page(cat, slug, fm, body)
    DONE.append(f'{cat}/{slug}')


# ---------------------------------------------------------------- Pressure gauge accuracy (EN 837-1 / ASME B40.100)
# Select value encodes middle-half accuracy (%) + 100 x extra error in the first and last quarters (% points).
# Sources: WIKA (class = % of full scale value; typical classes by case type), Ashcroft (ASME grades 4A to B and
# typical uses), Boshart (grades C and D), Instrumart (reference conditions, quartile example).
OPTS = [
    ('EN 837-1 class 0.1 (±0.1%)', 0.1, 0),
    ('EN 837-1 class 0.25 (±0.25%)', 0.25, 0),
    ('EN 837-1 class 0.6 (±0.6%)', 0.6, 0),
    ('EN 837-1 class 1.0 (±1%)', 1.0, 0),
    ('EN 837-1 class 1.6 (±1.6%)', 1.6, 0),
    ('EN 837-1 class 2.5 (±2.5%)', 2.5, 0),
    ('EN 837-1 class 4.0 (±4%)', 4.0, 0),
    ('ASME grade 4A (±0.1%)', 0.1, 0),
    ('ASME grade 3A (±0.25%)', 0.25, 0),
    ('ASME grade 2A (±0.5%)', 0.5, 0),
    ('ASME grade 1A (±1%)', 1.0, 0),
    ('ASME grade A (±1% middle half, ±2% ends)', 1.0, 1),
    ('ASME grade B (±2% middle half, ±3% ends)', 2.0, 1),
    ('ASME grade C (±3% middle half, ±4% ends)', 3.0, 1),
    ('ASME grade D (±5%)', 5.0, 0),
]
vals, seen = [], set()
for lab, m, x in OPTS:
    v = round(m + 100 * x, 6)
    while v in seen:
        v = round(v + 0.000001, 6)
    seen.add(v)
    vals.append((lab, v))


def decode(v):
    x = math.floor(v / 100 + 1e-9)
    return v - 100 * x, x


def step(z):
    return 1 if z > 1e-9 else 0


def gauge(lo, hi, rd, v):
    m, x = decode(v)
    f = (rd - lo) / (hi - lo)
    z = step(0.250001 - f) + step(f - 0.75)
    a = (m + x * z) / 100
    err = a * (hi - lo)
    return dict(f=f, a=a, err=err, pr=err / abs(rd), lo2=rd - err, hi2=rd + err, z=z)


gl, gh, gr = 0.0, 10.0, 2.0
gv = dict(vals)['EN 837-1 class 1.6 (±1.6%)']
G = gauge(gl, gh, gr, gv)
assert abs(G['err'] - 0.16) < 1e-12 and abs(G['pr'] - 0.08) < 1e-12
# same reading on a 0 to 4 bar gauge of the same class
G4 = gauge(0, 4, 2, gv)
# ASME grade A on 0 to 100 psi at 20 psi and at 50 psi
vA = dict(vals)['ASME grade A (±1% middle half, ±2% ends)']
A20 = gauge(0, 100, 20, vA)
A50 = gauge(0, 100, 50, vA)
A25 = gauge(0, 100, 25, vA)
assert abs(A25['err'] - 2) < 1e-9 and abs(gauge(0, 100, 75, vA)['err'] - 1) < 1e-9
assert abs(A20['err'] - 2) < 1e-9 and abs(A50['err'] - 1) < 1e-9

# table: error as % of reading at points across the dial for several classes
pts = [0.1, 0.2, 0.25, 0.5, 0.75, 0.9, 1.0]
cls = ['EN 837-1 class 0.6 (±0.6%)', 'EN 837-1 class 1.0 (±1%)', 'EN 837-1 class 1.6 (±1.6%)',
       'EN 837-1 class 2.5 (±2.5%)', 'ASME grade A (±1% middle half, ±2% ends)']
short = ['Class 0.6', 'Class 1.0', 'Class 1.6', 'Class 2.5', 'ASME A']
tab1 = ''
for p in pts:
    cells = [f"{gauge(0, 10, 10 * p, dict(vals)[c])['pr'] * 100:.2f}%" for c in cls]
    tab1 += f"| {p * 100:g}% ({10 * p:g} bar) | " + ' | '.join(cells) + ' |\n'

# table: which ranges keep a 6 bar reading inside ±1% of reading for class 1.0 and 1.6
ranges = [6, 8, 10, 16, 25, 40]
tab2 = ''
for r in ranges:
    e10 = gauge(0, r, 6, dict(vals)['EN 837-1 class 1.0 (±1%)'])
    e16 = gauge(0, r, 6, dict(vals)['EN 837-1 class 1.6 (±1.6%)'])
    tab2 += f"| 0 to {r} bar | {6 / r * 100:.0f}% | ±{e10['err']:.3f} bar ({e10['pr'] * 100:.2f}%) | ±{e16['err']:.3f} bar ({e16['pr'] * 100:.2f}%) |\n"

# ASME grade table computed from the encoded options, for a 0 to 100 psi gauge
tab3 = ''
for lab, m, x in OPTS[7:]:
    g = lab.split('(')[0].replace('ASME grade', '').strip()
    tab3 += f"| {g} | ±{m + x:g}% | ±{m:g}% | ±{m + x:g}% | ±{(m + x):g} psi / ±{m:g} psi |\n"

# figure: error as % of reading against pointer position (0 to 10 bar gauge)
gx = [i / 1000 for i in range(50, 1001, 5)]
line_chart('pressure-gauge-error-vs-reading',
           'Permissible error as % of reading across a 0 to 10 bar gauge',
           'Pointer position (% of span)', 'Error (% of reading)',
           [(lab, [(p * 100, gauge(0, 10, 10 * p, dict(vals)[c])['pr'] * 100) for p in gx])
            for c, lab in zip(cls, ['Class 0.6', 'Class 1.0', 'Class 1.6', 'Class 2.5', 'ASME grade A'])],
           xticks=[0, 25, 50, 75, 100], yticks=[0, 4, 8, 12, 16, 20], xlim=(0, 100), ylim=(0, 20),
           notes=[('vline', 25, 'first quarter ends'), ('vline', 75, 'last quarter starts'),
                  ('point', 20, 8, '')], legend_xy=(470, 110))
assert abs(gauge(0, 10, 2, gv)['pr'] - 0.08) < 1e-12

opts_yaml = ''.join(f"      - {{ label: '{lab}', value: {v} }}\n" for lab, v in vals)

P('engineering', 'pressure-gauge-accuracy-calculator', f'''
title: Pressure Gauge Accuracy Calculator (EN 837 Class, ASME Grade)
description: Find the permissible error of a pressure gauge from its range, reading and EN 837-1 class or ASME B40.100 grade, in pressure units and % of reading.
category: engineering
{intro("A dial that reads 2.0 bar is only as good as its accuracy class allows. This pressure gauge accuracy calculator turns an EN 837-1 class or an ASME B40.100 grade into the permissible error at your reading, in pressure units and as a percentage of the reading, and gives the band the true pressure lies in.",
       "Instrument technicians and process engineers use it when choosing a gauge range, judging a [calibration](ib:pressure-gauge-calibration-procedure) result or deciding whether a gauge is good enough.", 'pressure gauge accuracy calculator')}
keywords: [pressure gauge accuracy calculator, pressure gauge accuracy class, en 837-1 accuracy class, asme b40.100 accuracy grade, gauge accuracy percent of span, pressure gauge error calculation, class 1.6 pressure gauge accuracy]
published: {D}
updated: {D}
variables:
  - {{ id: lo, label: Range start (lowest scale value), family: pressure, unit: bar, imperialUnit: psi, default: {gl:g} }}
  - {{ id: hi, label: Range end (full scale value), family: pressure, unit: bar, imperialUnit: psi, default: {gh:g} }}
  - {{ id: rd, label: Gauge reading, family: pressure, unit: bar, imperialUnit: psi, default: {gr:g} }}
  - id: c
    label: Accuracy class or grade
    default: {gv}
    options:
{opts_yaml.rstrip()}
  - {{ id: f, label: Reading position on the scale, family: percent, unit: '%', decimals: 1 }}
  - {{ id: a, label: Permissible error at this reading (% of span), family: percent, unit: '%', min: 0, decimals: 2 }}
  - {{ id: err, label: Permissible error (±), family: pressure, unit: bar, imperialUnit: psi, min: 0, decimals: 4 }}
  - {{ id: pr, label: Permissible error as % of reading, family: percent, unit: '%', min: 0, decimals: 2 }}
  - {{ id: lo2, label: True pressure could be as low as, family: pressure, unit: bar, imperialUnit: psi, decimals: 4 }}
  - {{ id: hi2, label: True pressure could be as high as, family: pressure, unit: bar, imperialUnit: psi, decimals: 4 }}
equations:
  - f = (rd - lo) / (hi - lo)
  - a = (c - 100 * floor(c / 100) + floor(c / 100) * (step(0.250001 - f) + step(f - 0.75))) / 100
  - err = a * (hi - lo)
  - pr = err / abs(rd)
  - lo2 = rd - err
  - hi2 = rd + err
chart: {{ x: rd, y: pr, from: 0.5, to: 10 }}
faq:
  - q: Is the accuracy class a percentage of the reading?
    a: "No. Both EN 837-1 classes and ASME grades are a percentage of the scale (full scale value or span), so the error in bar or psi is the same everywhere it applies. Relative to the reading it grows as the pointer drops: a class 1.6 gauge of 0 to 10 bar is ±1.6% of reading at 10 bar but ±8% at 2 bar."
  - q: Does a vacuum or compound gauge use the same rule?
    a: "The calculator works on the span from range start to range end, so enter −1 and 0 bar for a vacuum gauge, or −1 and 3 bar for a compound one, and the error is the class percentage of that span."
related: [engineering/instrument-accuracy, engineering/calibration-error, engineering/five-point-calibration, engineering/absolute-gauge-pressure, engineering/turndown-ratio, conversion/pressure-converter]
''', f'''
## What a class 1.6 gauge reading 2 bar really tells you

WIKA defines the accuracy class as the permissible deviation of the display in percent of the full scale value, and gives the example of a 0 to 100 bar gauge in class 1.0, which may be off by 1 bar anywhere on its scale. Apply that to the calculator's default, a {gl:g} to {gh:g} bar gauge in class 1.6 reading {gr:g} bar:

- Span: {gh:g} − {gl:g} = {gh - gl:g} bar, and the pointer sits at **{G['f'] * 100:g}%** of it.
- Permissible error: 1.6% × {gh - gl:g} bar = **±{G['err']:.2f} bar**.
- As a share of the reading: {G['err']:.2f} ÷ {gr:g} = **±{G['pr'] * 100:g}%**.
- The true pressure lies between **{G['lo2']:.2f} and {G['hi2']:.2f} bar**.

The same {gr:g} bar on a 0 to 4 bar gauge of the same class has an error of ±{G4['err']:.3f} bar, or ±{G4['pr'] * 100:.1f}% of reading, simply because the span is smaller.

## Error as a share of the reading across the dial

For a 0 to 10 bar gauge, the permissible error as a percentage of the reading at points along the scale. Every cell is computed with the formula below; ASME grade A uses its wider end-quarter tolerance up to 25% and above 75% of the span:

| Pointer position | {' | '.join(short)} |
|---|---|---|---|---|---|
{tab1}
![Line chart of pressure gauge permissible error as a percentage of reading against pointer position for classes 0.6, 1.0, 1.6, 2.5 and ASME grade A](/charts/pressure-gauge-error-vs-reading.svg)

Two things stand out. At full scale every EN class delivers exactly its own number, and at one tenth of the scale it delivers ten times that number. And grade A, nominally a 1% gauge, is ±{gauge(0, 10, 2, vA)['pr'] * 100:g}% of reading at 2 bar, worse than class 1.6 at the same point, because the ends of its dial are allowed ±2%.

## The formula behind the band

<p class="formula">Error (±) = Class % × (Range end − Range start)</p>
<p class="formula">Error as % of reading = Error ÷ Reading × 100</p>

For an ASME grade with a different tolerance at the ends, the class % is the middle-half value when the reading lies above 25% and up to 75% of the span, and the end value otherwise. Ashcroft states the A and B grades as lower quarter, middle half and upper quarter values, and Instrumart's example puts it in numbers: a 100 psi grade A gauge is accurate to 2% of span from 0 to 25 psi and from 76 to 100 psi, and to 1% between. The calculator reproduces that: 20 psi gives ±{A20['err']:g} psi, 50 psi gives ±{A50['err']:g} psi.

## EN 837-1 classes and ASME grades side by side

WIKA lists 4% or 2.5% for plastic case gauges, 1.6% or 1.0% for chrome plated or stainless steel gauges and 0.6%, 0.25% or even 0.1% for test gauges. The [accuracy classes](ib:pressure-gauge-accuracy-classes) in that description follow the gauge construction as much as the application.

ASME B40.100 grades, with values from Ashcroft (4A to B) and Boshart (C and D), worked here for a 0 to 100 psi gauge:

| Grade | Lower quarter | Middle half | Upper quarter | Error at ends / middle |
|---|---|---|---|---|
{tab3}
Ashcroft describes 4A as reserved for reference grade test instruments, 3A for secondary reference standards and high accuracy test gauges, 2A for process and industrial applications, 1A for general industrial process measurement, A for standard process monitoring and B for basic indication where precision is not critical. Instrumart notes that the stated accuracy applies at 23 °C (73.4 °F) and 1013 mbar, so the class alone does not cover readings taken at very different temperatures.

## Picking a range that keeps a 6 bar reading tight

Take a line that normally runs at 6 bar. The table compares candidate ranges for class 1.0 and class 1.6 gauges:

| Range | Reading position | Class 1.0 error | Class 1.6 error |
|---|---|---|---|
{tab2}
A 0 to 6 bar gauge looks best on paper but leaves the pointer on the stop, with no room for upsets or pump starts, and puts it in the end quarter where ASME A and B gauges are loosest. A 0 to 10 bar class 1.0 gauge reads 6 bar to ±0.1 bar, tighter than a class 1.6 gauge on the same range manages.

Before ordering, run through this short list:

- Enter the normal reading, not the maximum, and check the % of reading result against what the reading is used for.
- Compare classes at your reading, not at full scale; a better class on a much larger range can lose to a worse class on the right range.
- For ASME A, B and C gauges, keep the normal reading in the middle half of the dial.
- Check the other [selection factors](ib:pressure-gauge-selection-7-factors) too: medium, temperature, pulsation and over range protection all affect what the gauge shows in service.
''')


# ---------------------------------------------------------------- Decimal to fraction
SC = 10 ** 6


def d2f(x):
    k = round(x * SC)
    g = math.gcd(abs(k), SC)
    N, Dn = k // g, SC // g
    s = -1 if N < 0 else 1
    w = s * (abs(N) // Dn)
    r = abs(N) % Dn
    return N, Dn, w, r


def nearest(x, den):
    k = round(x * den)
    g = math.gcd(abs(k), den)
    return k // g, den // g, k / den - x


dx, dden = 2.36, 16
DN, DD, DW, DR = d2f(dx)
assert Fraction(DN, DD) == Fraction('2.36') and (DN, DD) == (59, 25) and (DW, DR) == (2, 9)
an, ad, ae = nearest(dx, dden)
assert (an, ad) == (19, 8) and abs(ae - 0.015) < 1e-12

# figures: ruler for the default and rounding error sawtooth
ruler('decimal-to-fraction-ruler', '2.36 in on a ruler marked in sixteenths', 2.0, 2.5, 16, dx, an / ad,
      f'nearest mark {DW} {(an - DW * ad)}/{ad} in', f'{dx:g} in')
ex = [i / 2000 for i in range(0, 1001)]
line_chart('decimal-to-fraction-rounding-error',
           'Rounding error to the nearest ruler mark',
           'Decimal value (in)', 'Rounding error (mm)',
           [(f'nearest 1/{dd}', [(x, (round(x * dd) / dd - x) * 25.4) for x in ex]) for dd in (8, 16, 32)],
           xticks=[0, 0.1, 0.2, 0.3, 0.4, 0.5], yticks=[-1.6, -0.8, 0, 0.8, 1.6], xlim=(0, 0.5), ylim=(-1.6, 1.6),
           legend_xy=(376, 24), legend_row=True)

# common decimals table
common = [0.5, 0.25, 0.75, 0.2, 0.125, 0.375, 0.625, 0.875, 0.1, 0.05, 0.0625, 0.3125, 0.6, 0.45]
tabc = ''
for x in common:
    N, Dn, _, _ = d2f(x)
    k = round(x * SC)
    g = math.gcd(k, SC)
    tabc += f"| {x:g} | {k:,}/{SC:,} | {g:,} | {N}/{Dn} | {x * 100:g}% |\n"

# nearest ruler fraction table for several decimals (inch values)
inches = [0.1, 0.33, 0.47, 0.7, 0.86, 1.23]
dens = [8, 16, 32, 64]
tabn = ''
for x in inches:
    cells = []
    for dd in dens:
        a, b, e = nearest(x, dd)
        cells.append(f"{a}/{b} ({e * 25.4:+.2f} mm)")
    tabn += f"| {x:g} in | " + ' | '.join(cells) + ' |\n'

# repeating decimals worked with algebra, checked by Fraction
rep = [('0.333...', '3', Fraction(1, 3)), ('0.1666...', '6 after 1', Fraction(1, 6)),
       ('0.272727...', '27', Fraction(3, 11)), ('0.142857142857...', '142857', Fraction(1, 7))]
assert Fraction(27, 99) == Fraction(3, 11) and Fraction(15, 90) == Fraction(1, 6)
# what typing 0.333333 gives
t3N, t3D, _, _ = d2f(0.333333)
t3e = abs(t3N / t3D - 1 / 3)

P('math', 'decimal-to-fraction-calculator', f'''
title: Decimal to Fraction Calculator (Exact and Nearest 1/16)
description: Convert a decimal to a fraction in lowest terms and as a mixed number, or round it to the nearest 1/2 to 1/64 for rulers, drills and drawings.
category: math
{intro("Some decimals hide a simple fraction: 0.375 is 3/8 and 2.36 is 59/25. This decimal to fraction calculator finds the exact fraction in lowest terms, writes it as a mixed number, and also rounds the value to the nearest half, quarter, eighth, sixteenth, thirty second or sixty fourth.",
       "Students use the exact answer for homework. Carpenters, machinists and anyone reading a tape measure use the rounded one, because a ruler has no 59/25 mark.", 'decimal to fraction calculator')}
keywords: [decimal to fraction calculator, decimal to fraction, convert decimal to fraction, decimal to inch fraction, decimal to fraction converter, 0.375 as a fraction, decimal to nearest 16th]
published: {D}
updated: {D}
variables:
  - {{ id: x, label: Decimal number, default: {dx:g}, decimals: 6 }}
  - id: den
    label: Round to the nearest
    default: {dden}
    options:
      - {{ label: '1/2', value: 2 }}
      - {{ label: '1/4', value: 4 }}
      - {{ label: '1/8', value: 8 }}
      - {{ label: '1/16', value: 16 }}
      - {{ label: '1/32', value: 32 }}
      - {{ label: '1/64', value: 64 }}
      - {{ label: '1/10', value: 10 }}
      - {{ label: '1/100', value: 100 }}
  - {{ id: N, label: Exact fraction numerator, decimals: 0 }}
  - {{ id: Dn, label: Exact fraction denominator, decimals: 0 }}
  - {{ id: w, label: Mixed number whole part, decimals: 0 }}
  - {{ id: r, label: Mixed number fraction numerator (over the same denominator), decimals: 0 }}
  - {{ id: pc, label: As a percentage, family: percent, unit: '%', decimals: 4 }}
  - {{ id: an, label: Nearest fraction numerator (lowest terms), decimals: 0 }}
  - {{ id: ad, label: Nearest fraction denominator (lowest terms), decimals: 0 }}
  - {{ id: ae, label: Rounding error (nearest fraction minus decimal), decimals: 6 }}
equations:
  - N = round(x * {SC}) / gcd(round(x * {SC}), {SC})
  - Dn = {SC} / gcd(round(x * {SC}), {SC})
  - w = sign(N) * floor(abs(N) / Dn)
  - r = mod(abs(N), Dn)
  - pc = x
  - an = round(x * den) / gcd(round(x * den), den)
  - ad = den / gcd(round(x * den), den)
  - ae = round(x * den) / den - x
faq:
  - q: How many decimal places can I enter?
    a: "The exact result uses up to six decimal places, so 0.1234567 is treated as 0.123457. Six places covers inch, millimetre and money values; for longer decimals, round them first or use the nearest fraction output."
  - q: How do I turn a fraction back into a decimal?
    a: "Divide the numerator by the denominator: 59 ÷ 25 = 2.36. The fraction to decimal converter does this and gives the percentage too."
related: [math/fraction-to-decimal, math/mixed-number-to-improper-fraction-calculator, math/fraction-calculator, math/gcf-lcm, math/percentage, conversion/length-converter]
''', f'''
## Exact fraction or nearest ruler fraction?

There are two different questions hidden in "what is this decimal as a fraction", and the calculator answers both.

The **exact** fraction is the one that equals the decimal. Count the decimal places, put the digits over 10, 100, 1,000 and so on, and divide top and bottom by their greatest common divisor (GCD):

<p class="formula">x = (x × 10ⁿ) / 10ⁿ, then divide both by GCD(x × 10ⁿ, 10ⁿ)</p>

The **nearest** fraction is the one you can actually mark or measure. Choose a denominator such as 16, multiply, round to a whole number and reduce:

<p class="formula">Nearest = round(x × d) / d, reduced to lowest terms</p>

The calculator always works with n = 6, which gives the same answer as the shortest power of ten because the extra zeros cancel in the GCD.

## 2.36 both ways

With the default value {dx:g}:

- **Exact.** {dx:g} × 1,000,000 = {round(dx * SC):,}. The GCD of {round(dx * SC):,} and 1,000,000 is {math.gcd(round(dx * SC), SC):,}, so the fraction is **{DN}/{DD}**. As a mixed number: {DN} ÷ {DD} = {DW} remainder {DR}, so **{DW} {DR}/{DD}**. Shorter route: 236/100, GCD 4, same answer.
- **Nearest 1/16.** {dx:g} × 16 = {dx * 16:g}, which rounds to {round(dx * 16)}. {round(dx * 16)}/16 reduces to **{an}/{ad}**, that is 2 3/8 = {an / ad:g}. The rounding error is {an / ad:g} − {dx:g} = **+{ae:g}**, which on an inch measurement is {ae * 25.4:.3f} mm.

![Inch ruler from 2 to 2 1/2 in marked in sixteenths, showing 2.36 in and the nearest mark at 2 3/8 in](/charts/decimal-to-fraction-ruler.svg)

So a drawing dimension of 2.36 in is exactly 2 9/25 in, but on a tape measure you would mark 2 3/8 in and be {ae * 25.4:.2f} mm long.

## Common decimals and their fractions

The working for decimals that come up constantly, each reduced with the GCD shown:

| Decimal | Over 1,000,000 | GCD | Fraction | Percent |
|---|---|---|---|---|
{tabc}
Every terminating decimal reduces to a denominator made only of 2s and 5s, which is why 1/16 = 0.0625 stops but 1/3 never does.

## How close the ruler fractions get

For inch values that do not land on a mark, the nearest fraction and the size of the miss in millimetres for each common ruler division:

| Decimal | Nearest 1/8 | Nearest 1/16 | Nearest 1/32 | Nearest 1/64 |
|---|---|---|---|---|
{tabn}
![Sawtooth chart of the rounding error in millimetres for decimal inch values from 0 to 0.5 in rounded to the nearest 1/8, 1/16 and 1/32](/charts/decimal-to-fraction-rounding-error.svg)

The worst case for each division is half a step: 1/16 in, for example, can be off by up to 1/32 in, or {25.4 / 32:.2f} mm. If a part must be within ±0.1 mm, no ruler fraction is safe: even 1/64 can miss by up to {25.4 / 128:.2f} mm, so work in decimals or millimetres instead.

## Repeating decimals need a different method

A repeating decimal such as 0.333... has no exact power of ten denominator. Typing 0.333333 gives {t3N}/{t3D}, which misses 1/3 by {t3e:.8f}. The algebra method finds the true fraction: if the block of k digits repeats from the decimal point, put that block over k nines and reduce.

| Repeating decimal | Repeating block | Working | Fraction |
|---|---|---|---|
| 0.333... | 3 | 3/9 | {rep[0][2]} |
| 0.1666... | 6, after a 1 | (16 − 1)/90 = 15/90 | {rep[1][2]} |
| 0.272727... | 27 | 27/99 | {rep[2][2]} |
| 0.142857142857... | 142857 | 142857/999999 | {rep[3][2]} |

When the repeat starts later, as in 0.1666..., subtract the part before the repeat from the digits up to the end of the first block, and put the result over as many nines as the block has digits followed by as many zeros as the digits before it.

## Which answer to use

| You need | Use |
|---|---|
| Homework or an exact value | The exact fraction or mixed number |
| A mark on a tape or ruler | Nearest 1/16 (wood) or 1/32 (finer work) |
| A drill or a machined fit | Nearest 1/64, then check the rounding error |
| A recipe quantity | Nearest 1/4 or 1/8 |
| A repeating decimal | The nines method above, not the exact output |
''')

print(len(DONE), 'pages:', ' '.join(DONE))
