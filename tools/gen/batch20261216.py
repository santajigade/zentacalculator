"""Batch daily/2026-12-16 (goes live 2026-12-16 at 07:30 IST): 2 calculators.
Engineering (Parshall flume free flow discharge with the USBR coefficients and submergence limits) and electrical
(breaker size from continuous and noncontinuous load with the NEC 125% rule and the standard ampere ratings).
Every table, figure and worked example is computed here from the calculator defaults.
Shapes: practical story ending on what to do (Parshall flume), explainer ending on advice (breaker size).

Sources opened in this run:
- USBR Water Measurement Manual, chapter 8 Flumes (usbr.gov/tsc/techreferences/mands/wmm/chap08_10.html):
  Q = C ha^n, Q in ft3/s, ha in ft, table 8-6 C and n per throat width (1 in 0.338/1.55 ... 50 ft 186.88/1.60);
  submergence limits 50% for 1, 2, 3 in; 60% for 6 and 9 in; 70% for 1 to 8 ft; 80% for 8 to 50 ft;
  sizes from 1 in at 0.03 ft3/s and 0.2 ft head to 50 ft with 3,000 ft3/s at 5.7 ft; minimum head 0.2 ft for
  flumes up to 1 ft (head imprecision and surface tension); free flow accuracy 3 to 5 percent plus head detection
  error, if standard dimensions, setting and maintenance; submerged use adds 4 to 20 percent from head imprecision.
- IAEI Magazine, "100% vs 80%: choosing the right OCPD solution" (2016): continuous load is a load where the maximum
  current is expected to continue for 3 hours or more; 210.20(A) OCPD rating not less than noncontinuous load plus
  125 percent of continuous load; similar language in 210.19, 215.2, 215.3, 230.42; exception for an assembly with
  its OCPD listed for operation at 100 percent of its rating (sum of loads); 100 A continuous -> 125 A breaker.
- open-exam-prep.com NEC article 240 study guide: Table 240.6(A) standard ratings 10, 15, 20 ... 6000 A,
  10 A added for breakers in the 2023 edition; ECM (Mike Holt Q&A, 2019): standard ratings in Table 240.6(A).
"""
import sys, math, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from page import page
from ib import intro as _intro
from svgchart import line_chart
D = '2026-12-16'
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


# ---------------------------------------------------------------- Parshall flume (USBR table 8-6)
FT = 0.3048
CFS = 0.028316846592
FL = [('1 in', 1 / 12, 0.338, 1.55), ('2 in', 2 / 12, 0.676, 1.55), ('3 in', 0.25, 0.992, 1.55),
      ('6 in', 0.5, 2.06, 1.58), ('9 in', 0.75, 3.07, 1.53), ('1 ft', 1, 3.95, 1.55), ('2 ft', 2, 8.00, 1.55),
      ('3 ft', 3, 12.00, 1.57), ('4 ft', 4, 16.00, 1.58), ('5 ft', 5, 20.00, 1.59), ('6 ft', 6, 24.00, 1.59),
      ('7 ft', 7, 28.00, 1.60), ('8 ft', 8, 32.00, 1.61), ('10 ft', 10, 39.38, 1.60), ('12 ft', 12, 46.75, 1.60),
      ('15 ft', 15, 57.81, 1.60), ('20 ft', 20, 76.25, 1.60), ('25 ft', 25, 94.69, 1.60), ('30 ft', 30, 113.13, 1.60),
      ('40 ft', 40, 150.00, 1.60), ('50 ft', 50, 186.88, 1.60)]
BYN = {f[0]: f for f in FL}


def slim(w):
    return 0.5 + 0.1 * (w > 0.3) + 0.1 * (w > 0.8) + 0.1 * (w > 8.5)


def flume(name, ha, hb):
    _, w, c, n = BYN[name]
    q = c * (ha / FT) ** n * CFS
    s = hb / ha
    return dict(q=q, ls=q * 1000, cfs=q / CFS, day=q * 86400, s=s, lim=slim(w), free=s <= slim(w), c=c, n=n, w=w)


fw, fha, fhb = '2 ft', 0.35, 0.21
F = flume(fw, fha, fhb)
assert abs(F['cfs'] - 8 * (0.35 / 0.3048) ** 1.55) < 1e-12 and F['free']
ha_ft = fha / FT
# what the same flow would read if 2 mm off, and head error sensitivity
F2 = flume(fw, fha + 0.002, fhb)
err2 = (F2['q'] / F['q'] - 1) * 100
# submerged example: tailwater rises
hb_sub = 0.28
Fs = flume(fw, fha, hb_sub)
assert not Fs['free']

# table 1: C, n, submergence limit and flow at 0.2 ft and 2 ft heads (selected sizes)
tab1 = ''
for name in ('1 in', '3 in', '6 in', '9 in', '1 ft', '2 ft', '3 ft', '4 ft', '8 ft', '10 ft', '20 ft', '50 ft'):
    _, w, c, n = BYN[name]
    q02 = c * 0.2 ** n * CFS * 1000
    q2 = c * 2 ** n * CFS * 1000
    tab1 += f"| {name} | {c:g} | {n:g} | {slim(w) * 100:.0f}% | {q02:,.1f} | {q2:,.0f} |\n"

# table 2: head error in mm against head for the 2 ft flume
tab2 = ''
for mm in (61, 100, 150, 250, 350, 500):
    h = mm / 1000
    q = flume(fw, h, 0)['ls']
    e1 = ((1 + 0.001 / h) ** F['n'] - 1) * 100
    e5 = ((1 + 0.005 / h) ** F['n'] - 1) * 100
    tab2 += f"| {mm} | {q:,.1f} | {e1:.2f}% | {e5:.1f}% |\n"
e1_61 = ((1 + 0.001 / 0.061) ** 1.55 - 1) * 100
e1_350 = ((1 + 0.001 / 0.35) ** 1.55 - 1) * 100

# figure 1: flow against head for four throat widths, with the example marked
hs = [i * 0.005 for i in range(0, 121)]
line_chart('parshall-flume-flow-vs-head',
           'Parshall flume free flow against upstream head',
           'Upstream head ha (m)', 'Flow (L/s)',
           [(f'{nm} throat', [(h, flume(nm, h, 0)['ls'] if h > 0 else 0) for h in hs]) for nm in ('1 ft', '2 ft', '3 ft', '4 ft')],
           xticks=[0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6], yticks=[0, 200, 400, 600, 800, 1000, 1200, 1400],
           xlim=(0, 0.6), ylim=(0, 1400), notes=[('point', fha, F['ls'], '')], legend_xy=(86, 70))
assert abs(flume('2 ft', fha, 0)['ls'] - F['ls']) < 1e-9

# figure 2: flow error from a 1 mm and a 5 mm level error, against head
hs2 = [0.03 + i * 0.0025 for i in range(0, 229)]
line_chart('parshall-flume-head-error-vs-head',
           'Flow error caused by a level error, 2 ft Parshall flume',
           'Upstream head ha (m)', 'Flow error (%)',
           [('5 mm level error', [(h, ((1 + 0.005 / h) ** 1.55 - 1) * 100) for h in hs2]),
            ('1 mm level error', [(h, ((1 + 0.001 / h) ** 1.55 - 1) * 100) for h in hs2])],
           xticks=[0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6], yticks=[0, 5, 10, 15, 20, 25],
           xlim=(0, 0.6), ylim=(0, 25), notes=[('vline', 0.2 * FT, '0.2 ft minimum head')], legend_xy=(420, 80))
assert abs(((1 + 0.002 / fha) ** 1.55 - 1) * 100 - err2) < 1e-9

wopts = ''.join(f"      - {{ label: '{nm}', value: {round(w, 6)} }}\n" for nm, w, c, n in FL)
c_expr = ' + '.join(f"{c:g} * (1 - step(abs(w - {round(w, 6)}) - 0.001))" for nm, w, c, n in FL)
n_expr = ' + '.join(f"{n:g} * (1 - step(abs(w - {round(w, 6)}) - 0.001))" for nm, w, c, n in FL)

P('engineering', 'parshall-flume-calculator', f'''
title: Parshall Flume Calculator (Flow from Head, USBR Table)
description: Calculate Parshall flume free flow from the upstream head for throat widths from 1 inch to 50 feet, and check submergence against the USBR limits.
category: engineering
{intro("A Parshall flume turns a single water level into a flow rate, which is why it sits at the inlet of so many treatment plants and irrigation canals. This Parshall flume calculator applies the USBR free flow equation for throat widths from 1 inch to 50 feet.",
       "Plant operators and engineers use it to check a level transmitter's flow reading, to build a head to flow table and to confirm that the downstream level is not drowning the flume.", 'Parshall flume calculator')}
keywords: [parshall flume calculator, parshall flume flow calculation, parshall flume formula, parshall flume discharge table, parshall flume equation, flume flow rate, parshall flume submergence]
published: {D}
updated: {D}
variables:
  - id: w
    label: Throat width
    default: {BYN[fw][1]:g}
    options:
{wopts.rstrip()}
  - {{ id: ha, label: Upstream head ha, family: length, unit: cm, imperialUnit: ft, default: {fha * 100:g}, min: 0 }}
  - {{ id: hb, label: Downstream head hb (0 if not measured), family: length, unit: cm, imperialUnit: ft, default: {fhb * 100:g}, min: 0 }}
  - {{ id: C, label: Coefficient C (USBR table 8-6), decimals: 3 }}
  - {{ id: n, label: Exponent n (USBR table 8-6), decimals: 2 }}
  - {{ id: Q, label: Free flow rate, family: flow, unit: Ls, imperialUnit: gpm, decimals: 2 }}
  - {{ id: Qcfs, label: Free flow rate in ft³/s, decimals: 3 }}
  - {{ id: Qd, label: Daily volume (m³/day), decimals: 0 }}
  - {{ id: S, label: Submergence hb ÷ ha, family: percent, unit: '%', decimals: 1 }}
  - {{ id: Sl, label: Free flow submergence limit for this size, family: percent, unit: '%', decimals: 0 }}
  - id: st
    label: Flow condition
    decimals: 0
    bands:
      - {{ max: 1.5, label: 'Free flow: the equation applies', color: '#16a34a' }}
      - {{ max: 2.5, label: 'Submerged: hb ÷ ha is above the limit, the free flow result reads high', color: '#f97316' }}
      - {{ max: 3.5, label: 'Head below 0.2 ft (61 mm): too low to measure reliably', color: '#f97316' }}
      - {{ max: 1e9, label: 'Submerged and head below 0.2 ft', color: '#dc2626' }}
equations:
  - C = {c_expr}
  - n = {n_expr}
  - Q = C * (ha / 0.3048)^n * 0.028316846592
  - Qcfs = Q / 0.028316846592
  - Qd = Q * 86400
  - S = hb / ha
  - Sl = 0.5 + 0.1 * step(w - 0.3) + 0.1 * step(w - 0.8) + 0.1 * step(w - 8.5)
  - st = 1 + step(S - Sl) + 2 * step(0.06096 - ha)
chart: {{ x: ha, y: Q, from: 6, to: 60 }}
faq:
  - q: Can I scale the table for a flume with odd dimensions?
    a: "No. The coefficients belong to the standard Parshall geometry for each throat width. A flume built with different dimensions, or one that has settled out of level, needs its own calibration."
  - q: Why does the result say submerged when the flume looks fine?
    a: "Submergence is judged from the two heads, not from how the water looks. Once hb ÷ ha passes the limit for the size, the backwater raises ha and the free flow equation overstates the flow, so the reading needs a submergence correction."
related: [engineering/weir-flow, engineering/manning-equation, engineering/ultrasonic-level, engineering/flow-meter-k-factor, engineering/pipe-flow-velocity, engineering/residence-time]
''', f'''
## A 2 ft flume at a plant inlet reads 350 mm

An operator compares the flow on the SCADA screen with a hand reading at the flume. The flume has a {fw} throat, the staff gauge at the upstream head point shows **{fha * 1000:.0f} mm**, and a second gauge downstream shows **{fhb * 1000:.0f} mm**. Here is the check the calculator does:

1. Convert the head to feet, because the USBR coefficients are in feet and ft³/s: {fha:g} ÷ 0.3048 = {ha_ft:.4f} ft.
2. Look up the {fw} row in the USBR table: C = {F['c']:g}, n = {F['n']:g}.
3. Q = {F['c']:g} × {ha_ft:.4f}<sup>{F['n']:g}</sup> = **{F['cfs']:.3f} ft³/s**, which is {F['ls']:.1f} L/s or about {F['day']:,.0f} m³ per day.
4. Submergence: {fhb * 1000:.0f} ÷ {fha * 1000:.0f} = {F['s'] * 100:.0f}%, below the {F['lim'] * 100:.0f}% limit for a {fw} flume, so the flow is free and the result stands.

If the SCADA figure is more than a few percent away, the level transmitter is the first suspect. A {fha * 1000:.0f} mm head read just 2 mm high already adds {err2:.2f}% to the flow.

## The rating equation behind each throat size

<p class="formula">Q = C × h<sub>a</sub><sup>n</sup> (Q in ft³/s, h<sub>a</sub> in ft)</p>

The USBR Water Measurement Manual gives C and n for each standard throat width in its table 8-6. The calculator works in SI by converting the head to feet and the flow from ft³/s at 0.028316846592 m³ per ft³. A selection of sizes, with the flows computed from the same equation:

| Throat | C | n | Free flow limit hb ÷ ha | Q at ha = 0.2 ft (L/s) | Q at ha = 2 ft (L/s) |
|---|---|---|---|---|---|
{tab1}
The 0.2 ft column matters because USBR sets 0.2 ft as the minimum head for flumes up to 1 ft: below it, head imprecision and surface tension spoil the measurement. The manual describes the range of standard flumes as running from the 1 in size, with 0.03 ft³/s at 0.2 ft of head, to the 50 ft size with 3,000 ft³/s at 5.7 ft.

![Line chart of Parshall flume free flow in litres per second against upstream head from 0 to 0.6 m for 1, 2, 3 and 4 ft throats, with the 350 mm worked example marked on the 2 ft curve](/charts/parshall-flume-flow-vs-head.svg)

The curves bend upward because n is above 1.5: the flow roughly triples when the head doubles. The marked point is the worked example, {F['ls']:.0f} L/s at {fha * 1000:.0f} mm. Doubling the throat width roughly doubles the flow at the same head, which is why the C values in the table climb almost in step with the width.

## When the water downstream backs up

A Parshall flume only follows its rating while the water drops freely through the throat. USBR gives the submergence hb ÷ ha at which the flow starts to be reduced: 50% for the 1, 2 and 3 in flumes, 60% for 6 and 9 in, 70% for 1 to 8 ft and 80% for 8 to 50 ft. The table lists the 8 ft size in both of the last two ranges, so the calculator uses the stricter 70% for it.

Back at the plant inlet, suppose a blocked screen downstream lifts hb to {hb_sub * 1000:.0f} mm while ha stays at {fha * 1000:.0f} mm. Submergence becomes {Fs['s'] * 100:.0f}%, past the {Fs['lim'] * 100:.0f}% limit, and the status line turns orange. The free flow figure of {Fs['ls']:.1f} L/s is now too high, by an amount this calculator does not estimate. USBR warns that when a flume is used submerged, imprecision in reading the heads raises the discharge error by 4 to 20 percent.

## How much a millimetre of level costs

Because flow goes with h<sub>a</sub><sup>n</sup>, a small level error becomes a larger flow error, and the effect grows as the head falls. For the {fw} flume (n = {F['n']:g}):

| Head (mm) | Flow (L/s) | Flow error from 1 mm | Flow error from 5 mm |
|---|---|---|---|
{tab2}
![Line chart of percentage flow error against upstream head for a 1 mm and a 5 mm level error on a 2 ft Parshall flume, with the 0.2 ft minimum head marked](/charts/parshall-flume-head-error-vs-head.svg)

The chart shows why low flows are hard to measure. At the 0.2 ft (61 mm) minimum head, 1 mm of level error costs {e1_61:.1f}% of flow; at {fha * 1000:.0f} mm the same millimetre costs only {e1_350:.2f}%. A 5 mm error near the minimum head pushes the flow error past 10%. USBR states that a correctly built, set and maintained flume measures free flow within 3 to 5 percent, plus the head detection error, so the level sensor's error comes on top of the flume's own.

## What to do before trusting the reading

- **Confirm the size and the geometry.** Coefficients are only valid for standard dimensions; measure the throat rather than trusting the drawing.
- **Zero the level sensor on the flume floor datum,** not on the channel bed, and check it against the staff gauge at more than one flow.
- **Watch the tailwater.** Record hb now and then, or fit a second sensor, and keep downstream screens and channels clear.
- **Size for the head, not the pipe.** Pick a throat that keeps the normal head well above 0.2 ft, where the chart shows level errors fade.
- **Read more** on the [Parshall flume and how it measures open channel flow](ib:parshall-flume-open-channel-flow) and on the wider choice of [open channel flow measurement](ib:open-channel-flow-measurement) methods.
''')


# ---------------------------------------------------------------- Breaker size (NEC 125% rule, table 240.6(A))
STD = [15, 20, 25, 30, 35, 40, 45, 50, 60, 70, 80, 90, 100, 110, 125, 150, 175, 200, 225, 250, 300, 350, 400, 450,
       500, 600, 700, 800, 1000, 1200, 1600, 2000, 2500, 3000, 4000, 5000, 6000]


def next_std(r):
    for s in STD:
        if s >= r - 1e-9:
            return s
    return float('nan')


def breaker(ic, inc, f):
    r = f * ic + inc
    b = next_std(r)
    return dict(r=r, b=b, load=(ic + inc) / b, tot=ic + inc)


bic, binc, bf = 36.0, 8.0, 1.25
B = breaker(bic, binc, bf)
assert B['r'] == 53 and B['b'] == 60
B100 = breaker(bic, binc, 1.0)
assert B100['b'] == 45
IA = breaker(100, 0, 1.25)
assert IA['b'] == 125  # IAEI article example
std_expr = '15 + ' + ' + '.join(f"{STD[i + 1] - STD[i]} * step(R - {STD[i]})" for i in range(len(STD) - 1))
# check the step expression against next_std
for r in (0, 14.9, 15, 15.01, 53, 60, 60.5, 799, 800, 801, 5999):
    v = 15 + sum((STD[i + 1] - STD[i]) * (1 if r - STD[i] > 1e-9 else 0) for i in range(len(STD) - 1))
    assert v == next_std(r), (r, v)

# table: common continuous loads
tabb = ''
for ic in (12, 16, 24, 32, 40, 48, 64, 80, 100, 160, 200, 320):
    a = breaker(ic, 0, 1.25)
    c = breaker(ic, 0, 1.0)
    tabb += f"| {ic} | {a['r']:g} | {a['b']} | {a['load'] * 100:.0f}% | {c['b']} | {c['load'] * 100:.0f}% |\n"

# standard sizes up to 800 A, with the step to the next one
gaps = ''
for i in range(len(STD) - 1):
    if STD[i] > 800:
        break
gap_text = ', '.join(str(s) for s in STD if s <= 800)

# figure 1: staircase of the breaker against continuous load
xs = [i * 0.1 for i in range(1, 1001)]
line_chart('breaker-size-vs-continuous-load',
           'Breaker rating against continuous load, NEC standard sizes',
           'Continuous load current (A)', 'Current (A)',
           [('standard breaker, 125% rule', [(x, breaker(x, 0, 1.25)['b']) for x in xs]),
            ('minimum rating, 1.25 × load', [(x, 1.25 * x) for x in xs]),
            ('100% rated assembly', [(x, breaker(x, 0, 1.0)['b']) for x in xs])],
           xticks=[0, 20, 40, 60, 80, 100], yticks=[0, 25, 50, 75, 100, 125, 150],
           xlim=(0, 100), ylim=(0, 150), notes=[('point', 48, 60, '')], legend_xy=(86, 70))
assert breaker(48, 0, 1.25)['b'] == 60

# figure 2: loading of the chosen breaker
line_chart('breaker-loading-vs-continuous-load',
           'How full the chosen breaker runs, continuous load only',
           'Continuous load current (A)', 'Load as a share of breaker rating (%)',
           [('125% rule', [(x, breaker(x, 0, 1.25)['load'] * 100) for x in xs if x >= 5]),
            ('100% rated assembly', [(x, breaker(x, 0, 1.0)['load'] * 100) for x in xs if x >= 5])],
           xticks=[0, 20, 40, 60, 80, 100], yticks=[0, 20, 40, 60, 80, 100, 120],
           xlim=(0, 100), ylim=(0, 120), notes=[('hline', 80, '80% of rating')], legend_row=True, legend_xy=(90, 60))
assert abs(breaker(bic, 0, 1.25)['load'] - 36 / 45) < 1e-12

P('electrical', 'breaker-size-calculator', f'''
title: Breaker Size Calculator (NEC 125% Rule, Standard Sizes)
description: Find the minimum breaker rating for continuous and noncontinuous load with the NEC 125% rule, then the next standard breaker size and its loading.
category: electrical
{intro("A breaker that trips every afternoon on a perfectly healthy circuit is usually sized for the load and not for how long the load runs. This breaker size calculator applies the NEC rule of 125% of the continuous load plus the noncontinuous load, then picks the next standard ampere rating.",
       "Electricians, designers and students use it to choose a branch or feeder breaker and to see how much headroom that choice leaves.", 'breaker size calculator')}
keywords: [breaker size calculator, circuit breaker size calculator, what size breaker do i need, breaker sizing, 125 percent rule breaker, continuous load breaker size, standard breaker sizes]
published: {D}
updated: {D}
variables:
  - {{ id: Ic, label: Continuous load (3 hours or more), family: current, unit: A, default: {bic:g}, min: 0 }}
  - {{ id: In, label: Noncontinuous load, family: current, unit: A, default: {binc:g}, min: 0 }}
  - id: f
    label: Breaker and assembly rating
    default: {bf}
    options:
      - {{ label: 'Standard (80% application): 125% of continuous load', value: 1.25 }}
      - {{ label: 'Listed for 100% operation: 100% of continuous load', value: 1 }}
  - {{ id: R, label: Minimum breaker rating, family: current, unit: A, decimals: 2 }}
  - {{ id: Bs, label: Next standard breaker size (NEC Table 240.6(A)), family: current, unit: A, decimals: 0 }}
  - {{ id: I, label: Total load current, family: current, unit: A, decimals: 2 }}
  - {{ id: Lf, label: Load as a share of the breaker rating, family: percent, unit: '%', decimals: 1 }}
equations:
  - R = f * Ic + In
  - Bs = {std_expr}
  - I = Ic + In
  - Lf = I / Bs
chart: {{ x: Ic, y: R, from: 0, to: 100 }}
faq:
  - q: Does the breaker size tell me the wire size?
    a: "No. The breaker protects the conductor, so the wire needs its own ampacity check for the insulation, the installation and any derating, and it must suit the breaker you choose. Use the voltage drop calculator as a second check on long runs."
  - q: My load is in watts. What do I enter?
    a: "Convert it to current first with the kW to amps calculator, using the supply voltage, the number of phases and the power factor, then split it into the part that runs 3 hours or more and the rest."
related: [electrical/kw-to-amps, electrical/amps-to-watts, electrical/cable-voltage-drop, electrical/wire-resistance, electrical/motor-starting-current, electronics/fuse-i2t-calculator]
''', f'''
## What sets the minimum breaker rating

The NEC separates loads by how long they run. A **continuous load** is one where the maximum current is expected to continue for 3 hours or more. Section 210.20(A), as quoted by IAEI Magazine, says the rating of the overcurrent device shall not be less than the noncontinuous load plus 125 percent of the continuous load. The same idea appears in other parts of the code for feeders and services.

<p class="formula">Minimum rating = 1.25 × I<sub>continuous</sub> + I<sub>noncontinuous</sub></p>

The 1.25 factor is the same thing as loading a standard breaker to no more than 80% of its rating with continuous current, because 1 ÷ 1.25 = 0.8. The code then lets you round up to a standard ampere rating from Table 240.6(A), never down.

The exception is an assembly in which the breaker is listed for operation at 100 percent of its rating. There the minimum is simply the continuous plus the noncontinuous load. The IAEI article shows both with one 100 A continuous load: the standard approach needs a {IA['b']} A device, the 100% rated approach a 100 A device.

## From 44 A of load to a 60 A breaker

A circuit feeds a {bic:g} A heater that runs all shift and {binc:g} A of equipment that only runs now and then:

1. Continuous part: 1.25 × {bic:g} = {1.25 * bic:g} A.
2. Add the noncontinuous part: {1.25 * bic:g} + {binc:g} = **{B['r']:g} A** minimum.
3. {B['r']:g} A is not a standard size, so go up to the next one: **{B['b']} A**.
4. The real current is {B['tot']:g} A, so the breaker runs at {B['tot']:g} ÷ {B['b']} = **{B['load'] * 100:.1f}%** of its rating.

With an assembly listed for 100% operation, the same load needs only {B100['r']:g} A, which is itself a standard size, so a {B100['b']} A breaker would do.

## The standard sizes and the gaps between them

Table 240.6(A) lists the standard ampere ratings for fuses and inverse time breakers. The calculator steps through these values from 15 A: {gap_text} A, then on to 6,000 A. One study guide notes that the 2023 edition added 10 A as a standard breaker rating; the calculator starts at 15 A.

The steps are 5 A wide up to 50 A, then 10 A, then 25 A and wider. That matters more than the 125% factor at some loads: a minimum of 51 A has to go to 60 A.

![Line chart of breaker rating against continuous load from 0 to 100 A, showing the 1.25 times load line, the standard breaker staircase above it, and the lower staircase for a 100% rated assembly, with a 48 A load on a 60 A breaker marked](/charts/breaker-size-vs-continuous-load.svg)

The blue staircase is the breaker you end up with and the green line is the minimum the rule allows. Where a step sits far above the line, as just past 40 A and 80 A, the breaker is larger than the rule needs. The marked point is a 48 A continuous load, which lands exactly on a 60 A breaker with nothing to spare.

## How full the chosen breaker actually runs

For continuous loads alone, computed with both approaches:

| Continuous load (A) | Minimum at 125% (A) | Standard breaker (A) | Loading | 100% rated breaker (A) | Loading |
|---|---|---|---|---|---|
{tabb}
![Line chart of load as a percentage of breaker rating against continuous load from 5 to 100 A, a sawtooth for the 125% rule that never passes 80% and a second sawtooth for 100% rated assemblies that reaches 100%](/charts/breaker-loading-vs-continuous-load.svg)

With the 125% rule the loading never passes the dashed 80% line, and it often sits far lower just after each step. That spare capacity is real: it is what the rule pays for keeping a standard breaker cool under a long steady load.

## When a 100% rated breaker is worth it

The 100% option is not a setting you choose on any breaker. It needs a breaker and assembly listed for it, which the IAEI article ties to frame size and to a marked enclosure under UL 489, so in practice it shows up on large feeders and services rather than on a 20 A branch circuit. On those, dropping from 125% to 100% can save a full frame size and the larger cable and gear that come with it. For small circuits, use the standard rule, check the wire separately, and if you work to IEC practice see this guide on [how to select the right MCCB rating](ib:how-to-select-right-mccb-rating).
''')

print(len(DONE), 'pages:', ' '.join(DONE))
