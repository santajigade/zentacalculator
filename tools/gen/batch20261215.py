"""Batch 2026-12-15 (built 2026-12-14 IST, goes live with the next auto-publish after daily/2026-12-13): 2 calculators.
Engineering (long radius flow nozzle with the Reynolds dependent ISO discharge coefficient) and electronics (fuse I2t
for repetitive pulses). Every table, figure and worked example is computed here from the calculator defaults.
Shapes: data led comparison ending on a decision table (flow nozzle), question and answer ending on a checklist (fuse).

Sources opened in this run:
- LMNO Engineering, nozzles page (lmnoeng.com/nozzles.php), citing ISO 5167-1:1991: long radius nozzle
  C = 0.9965 - 0.00653 (1e6 beta / Re_D)^0.5 for 0.2 <= beta <= 0.8, 1e4 <= Re_D <= 1e7, 5 to 63 cm pipes, k/D <= 1e-3;
  ISA 1932 C = 0.9900 - 0.2262 beta^4.1 - (0.00175 beta^2 - 0.0033 beta^4.15)(1e6/Re_D)^1.15 for 5 to 50 cm pipes,
  0.3 <= beta <= 0.44 with 7e4 <= Re_D <= 1e7, 0.44 <= beta <= 0.8 with 2e4 <= Re_D <= 1e7, k/D <= 3.8e-4;
  liquid calculations, gases need an expansibility factor; pressure loss measured from about D upstream to 6D downstream
- ISO 5167-3:2022 preview (ANSI webstore): third edition, covers nozzles and Venturi nozzles
- Littelfuse Fuseology Design Guide (2022): nominal melting I2t, pulse I2t waveform formulas (rectangular 1, half sine 1/2,
  ramp to zero 1/3, parabolic 1/5, exponential 1/2 with the time constant, ramp ip to ib (1/3)(ip^2 + ip ib + ib^2) t),
  pulse cycle withstand 100 / 1,000 / 10,000 / 100,000 pulses at 48 / 38 / 29 / 22% of nominal melting I2t with 10 s
  between pulses, 20% design rule, 75% current derating at 25 C, 80% at 75 C for curve A, fuseholders at 60%,
  clearing I2t = melting I2t + arcing I2t, worked example PICO 251001 (0.0512 A2s, 0.2327 A2s, 0.256 A2s part)
- DigiKey forum (2018): melting I2t must be higher than the pulse I2t; pulse withstand assumes cool down time
"""
import sys, math, os, re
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


# ---------------------------------------------------------------- Flow nozzle (long radius, liquid)
def c_lr(b, re_):
    return 0.9965 - 0.00653 * math.sqrt(1e6 * b / re_)


def c_isa(b, re_):
    return 0.99 - 0.2262 * b ** 4.1 - (0.00175 * b ** 2 - 0.0033 * b ** 4.15) * (1e6 / re_) ** 1.15


def nozzle(Dp, d, dp, rho, mu, cfun=c_lr):
    b = d / Dp
    C = 0.99
    for _ in range(100):
        q = C / math.sqrt(1 - b ** 4) * math.pi * d ** 2 / 4 * math.sqrt(2 * dp / rho)
        re_ = 4 * rho * q / (math.pi * Dp * mu)
        C = cfun(b, re_)
    q = C / math.sqrt(1 - b ** 4) * math.pi * d ** 2 / 4 * math.sqrt(2 * dp / rho)
    re_ = 4 * rho * q / (math.pi * Dp * mu)
    ok = not (b < 0.2 or b > 0.8 or re_ < 1e4 or re_ > 1e7 or Dp < 0.05 or Dp > 0.63)
    return dict(b=b, C=C, re=re_, q=q, qh=q * 3600, v=q / (math.pi * Dp ** 2 / 4), ok=ok,
                e=1 / math.sqrt(1 - b ** 4))


nD, nd, ndp, nrho, nmu = 0.1, 0.06, 25000.0, 998.0, 0.001
N = nozzle(nD, nd, ndp, nrho, nmu)
assert abs(N['C'] - c_lr(N['b'], N['re'])) < 1e-12 and N['ok']
R1 = nrho * nd ** 2 * math.sqrt(2 * ndp / nrho) / (math.sqrt(1 - 0.6 ** 4) * nD * nmu)
C_cf = (2 * math.sqrt(0.9965 / 3) * math.cos(math.acos(-1.5 * 0.00653 * math.sqrt(1e6 * 0.6 / R1) / 0.9965 * math.sqrt(3 / 0.9965)) / 3)) ** 2
assert abs(C_cf - N['C']) < 1e-12 and abs(C_cf * R1 - N['re']) < 1e-6
assert abs(N['re'] - 4 * nrho * N['q'] / (math.pi * nD * nmu)) < 1e-6
# fixed C 0.99 first pass, for the text
q0 = 0.99 / math.sqrt(1 - 0.6 ** 4) * math.pi * nd ** 2 / 4 * math.sqrt(2 * ndp / nrho)
re0 = 4 * nrho * q0 / (math.pi * nD * nmu)
c1 = c_lr(0.6, re0)


def isa_ok(b, re_):
    if b < 0.3 or b > 0.8 or re_ > 1e7:
        return False
    return re_ >= (7e4 if b < 0.44 else 2e4)


# table: C for both nozzles over beta and Re
tabc = ''
for b in (0.3, 0.4, 0.5, 0.6, 0.7, 0.8):
    row = f'| {b:g} |'
    for re_ in (2e4, 1e5, 1e6):
        a = c_lr(b, re_)
        i = c_isa(b, re_)
        row += f" {a:.4f} | {i:.4f}{'' if isa_ok(b, re_) else ' (outside)'} |"
    tabc += row + '\n'

# table: same nozzle, differential pressure from 10 to 1000 mbar
tabd = ''
for mbar in (10, 25, 50, 100, 250, 500, 1000):
    k = nozzle(nD, nd, mbar * 100, nrho, nmu)
    tabd += f"| {mbar} | {k['qh']:.2f} | {k['re']:,.0f} | {k['C']:.4f} | {k['v']:.2f} |\n"
k_10 = nozzle(nD, nd, 1000, nrho, nmu)
k_1000 = nozzle(nD, nd, 100000, nrho, nmu)
ratio = k_1000['qh'] / k_10['qh']
gap = (c_lr(0.8, 1e6) / c_isa(0.8, 1e6) - 1) * 100
assert gap > 9
# turndown on the ISO Re limit: flow at Re = 1e4
q_lo = 1e4 * math.pi * nD * nmu / (4 * nrho)
k_lo_c = c_lr(0.6, 1e4)
dp_lo = (q_lo / (k_lo_c / math.sqrt(1 - 0.6 ** 4) * math.pi * nd ** 2 / 4)) ** 2 * nrho / 2

# figure: C against Re (log scale)
lx = [4 + i * 0.01 for i in range(301)]
line_chart('flow-nozzle-discharge-coefficient-vs-reynolds',
           'Nozzle discharge coefficient C against pipe Reynolds number',
           'Pipe Reynolds number Re_D (log scale)', 'Discharge coefficient C',
           [(f'Long radius β {b:g}', [(x, c_lr(b, 10 ** x)) for x in lx]) for b in (0.4, 0.6, 0.8)] +
           [('ISA 1932 β 0.6', [(x, c_isa(0.6, 10 ** x)) for x in lx if 10 ** x >= 2e4])],
           xticks=[4, 5, 6, 7], yticks=[0.94, 0.95, 0.96, 0.97, 0.98, 0.99, 1.0], xlim=(4, 7), ylim=(0.94, 1.0),
           xlabels={4: '10,000', 5: '100,000', 6: '1 million', 7: '10 million'},
           notes=[('point', math.log10(N['re']), N['C'], '')],
           legend_xy=(560, 288))
assert 0.94 < c_lr(0.6, N['re']) < 1.0

P('engineering', 'flow-nozzle-calculator', f'''
title: Flow Nozzle Calculator (Long Radius Nozzle, ISO 5167)
description: Calculate liquid flow through a long radius flow nozzle from differential pressure, with the Reynolds dependent ISO discharge coefficient and limits.
category: engineering
{intro("A flow nozzle sits between an orifice plate and a Venturi: a smooth curved inlet, a short throat and a differential pressure that rises with the square of flow. This flow nozzle calculator works out liquid flow through a long radius nozzle, iterating the ISO discharge coefficient against the Reynolds number it produces.",
       "Instrument engineers use it to check a [flow nozzle](ib:flow-nozzle-working-principle) range, set a DP transmitter span and confirm a duty stays inside the equation's limits.", 'flow nozzle calculator')}
keywords: [flow nozzle calculator, long radius nozzle flow, flow nozzle discharge coefficient, iso 5167 nozzle, nozzle flow meter calculation, flow nozzle beta ratio, dp flow nozzle]
published: {D}
updated: {D}
variables:
  - {{ id: D, label: Pipe inner diameter, family: length, unit: mm, imperialUnit: in, default: {nD * 1000:g}, min: 0 }}
  - {{ id: d, label: Nozzle throat diameter, family: length, unit: mm, imperialUnit: in, default: {nd * 1000:g}, min: 0 }}
  - {{ id: dP, label: Differential pressure, family: pressure, unit: mbar, imperialUnit: inH2O, default: {ndp / 100:g}, min: 0 }}
  - {{ id: rho, label: Liquid density, family: density, unit: kgm3, imperialUnit: lbft3, default: {nrho:g}, min: 0 }}
  - {{ id: mu, label: Dynamic viscosity, family: viscosity, unit: mPas, default: {nmu * 1000:g}, min: 0 }}
  - {{ id: b, label: Beta ratio (d ÷ D), decimals: 4 }}
  - {{ id: R1, label: Reynolds number if C were 1 (used to solve for C), decimals: 0 }}
  - {{ id: C, label: Discharge coefficient C (long radius), decimals: 4 }}
  - {{ id: Q, label: Flow rate, family: flow, unit: m3h, imperialUnit: gpm, decimals: 3 }}
  - {{ id: Re, label: Pipe Reynolds number, decimals: 0 }}
  - id: st
    label: Inside the limits of the equation?
    decimals: 0
    bands:
      - {{ max: 1.5, label: 'Yes: β 0.2 to 0.8, Re 10,000 to 10 million, pipe 50 to 630 mm', color: '#16a34a' }}
      - {{ max: 1e9, label: 'No: β, Reynolds number or pipe size is outside the long radius limits', color: '#f97316' }}
equations:
  - b = d / D
  - R1 = rho * d^2 * sqrt(2 * dP / rho) / (sqrt(1 - b^4) * D * mu)
  - C = (2 * sqrt(0.9965 / 3) * cos(acos(-1.5 * 0.00653 * sqrt(1e6 * b / R1) / 0.9965 * sqrt(3 / 0.9965)) / 3))^2
  - Q = C / sqrt(1 - b^4) * (pi * d^2 / 4) * sqrt(2 * dP / rho)
  - Re = 4 * rho * Q / (pi * D * mu)
  - st = 1 + step(0.2 - b) + step(b - 0.8) + step(1e4 - Re) + step(Re - 1e7) + step(0.05 - D) + step(D - 0.63)
chart: {{ x: dP, y: Q, from: 10, to: 1000 }}
faq:
  - q: Can I use it for steam or gas?
    a: "Not directly. The equation here is for liquids. Gas and steam flow need an expansibility factor that depends on the pressure ratio and the isentropic exponent, which this calculator does not apply."
  - q: Which tapping positions does the coefficient assume?
    a: "The ISO coefficient belongs to the nozzle geometry and tappings defined in ISO 5167-3. A nozzle built or tapped differently needs its own calibration, and a calibration certificate always beats the equation."
related: [engineering/orifice-flow, engineering/venturi-flow, engineering/reynolds-number, engineering/dp-flow-square-root, engineering/pipe-flow-velocity, engineering/kinematic-viscosity]
''', f'''
## Long radius nozzle flow from 250 mbar

A {nd * 1000:g} mm long radius nozzle in a {nD * 1000:g} mm pipe reads {ndp / 100:g} mbar on a liquid of {nrho:g} kg/m³ and {nmu * 1000:g} mPa·s. The catch is that C depends on the Reynolds number, which depends on the flow you are trying to find, so the calculator iterates:

1. β = {nd * 1000:g} ÷ {nD * 1000:g} = **{N['b']:.2f}**, and the velocity of approach factor 1 ÷ √(1 − β⁴) = {N['e']:.4f}.
2. Start with C = 0.99: Q = 0.99 × {N['e']:.4f} × (π × {nd:g}² ÷ 4) × √(2 × {ndp:,.0f} ÷ {nrho:g}) = {q0 * 3600:.2f} m³/h, so Re = 4ρQ ÷ (πDμ) = {re0:,.0f}.
3. New C = 0.9965 − 0.00653 × √(10⁶ × {N['b']:.2f} ÷ {re0:,.0f}) = {c1:.4f}.
4. Repeat until nothing changes, which the calculator does in one step by solving the equation exactly as a cubic in √C: **C = {N['C']:.4f}**, **Re = {N['re']:,.0f}** and **Q = {N['qh']:.2f} m³/h**, a pipe velocity of {N['v']:.2f} m/s.

One pass is almost enough: C barely moves because the Reynolds number sits under a square root. The duty is inside every limit of the equation, which the status line confirms.

## Where the coefficient comes from

<p class="formula">Q = C ÷ √(1 − β⁴) × (π d² ÷ 4) × √(2ΔP ÷ ρ)</p>
<p class="formula">C = 0.9965 − 0.00653 × (10⁶ β ÷ Re<sub>D</sub>)<sup>0.5</sup></p>

The flow equation is the same Bernoulli form used for an orifice plate; only C changes with the element. The long radius coefficient is the ISO 5167 equation as quoted by LMNO Engineering, which also gives the ISA 1932 nozzle equation:

<p class="formula">C = 0.9900 − 0.2262 β<sup>4.1</sup> − (0.00175 β² − 0.0033 β<sup>4.15</sup>) × (10⁶ ÷ Re<sub>D</sub>)<sup>1.15</sup></p>

Each equation only holds inside its tested range:

| Limit | Long radius nozzle | ISA 1932 nozzle |
|---|---|---|
| Pipe diameter D | 50 to 630 mm | 50 to 500 mm |
| β | 0.2 to 0.8 | 0.3 to 0.8 |
| Re<sub>D</sub> | 10,000 to 10,000,000 | 70,000 (β below 0.44) or 20,000 (β 0.44 and up) to 10,000,000 |
| Relative roughness k ÷ D | up to 0.001 | up to 0.00038 |

## Long radius against ISA 1932 at the same bore

Both equations computed side by side; "outside" marks ISA 1932 values beyond its Reynolds or β limits:

| β | LR at Re 20,000 | ISA at Re 20,000 | LR at Re 100,000 | ISA at Re 100,000 | LR at Re 1,000,000 | ISA at Re 1,000,000 |
|---|---|---|---|---|---|---|
{tabc}
Two patterns stand out. The long radius coefficient depends only weakly on β and climbs toward 0.9965 as the Reynolds number grows. The ISA 1932 coefficient falls steadily with β, to about {c_isa(0.8, 1e6):.3f} at β 0.8, so the two nozzles can differ by {gap:.0f}% at the same throat size. Using the wrong equation is not a rounding error.

![Line chart of discharge coefficient against pipe Reynolds number on a log scale from 10,000 to 10 million, for long radius nozzles at beta 0.4, 0.6 and 0.8 and an ISA 1932 nozzle at beta 0.6, with the worked example marked](/charts/flow-nozzle-discharge-coefficient-vs-reynolds.svg)

The black dot is the worked example, at Re {N['re']:,.0f} and C {N['C']:.4f}. The chart shows where the Reynolds number matters. Below about 100,000 the long radius curves bend down sharply, while above a million they are nearly flat; the ISA 1932 curve sits lower and flatter across its whole range.

## How the reading moves across the transmitter range

Same {nd * 1000:g} mm nozzle, differential pressure from 10 to 1000 mbar:

| ΔP (mbar) | Q (m³/h) | Re<sub>D</sub> | C | Pipe velocity (m/s) |
|---|---|---|---|---|
{tabd}
Flow follows the square root of ΔP, so 100 times the differential pressure gives only about {ratio:.1f} times the flow, while C changes in the third decimal. For this liquid the Reynolds limit of 10,000 is reached at about {q_lo * 3600:.2f} m³/h, near {dp_lo / 100:.2f} mbar, far below anything a DP transmitter resolves well; with a viscous oil the limit arrives much sooner, so check Re whenever the viscosity is high.

## Choosing between the two nozzles

LMNO notes that the equations are for liquids and that gas flow adds an expansibility factor. It also defines the pressure loss as measured from about D upstream to about 6D downstream, which is not the same as the differential pressure. For the trade off between a nozzle, an orifice and a Venturi, see this [comparison of flow nozzle, orifice plate and Venturi](ib:flow-nozzle-vs-orifice-plate-vs-venturi).

| Situation | Better fit | Why |
|---|---|---|
| β from 0.2 to 0.3 | Long radius | ISA 1932 starts at β 0.3 |
| Pipe from 500 to 630 mm | Long radius | ISA 1932 stops at 500 mm |
| Re from 10,000 to 20,000 | Long radius | Below the ISA 1932 limit at any β |
| An existing ISA 1932 nozzle | ISA 1932 equation | C must match the installed geometry |
| A rougher pipe | Long radius | Accepts k ÷ D up to 0.001 against 0.00038 |
''')


# ---------------------------------------------------------------- Fuse I2t for repetitive pulses
WAVES = [('Exponential decay (t = time constant)', 0.5), ('Rectangular (constant current)', 1.0),
         ('Half sine (t = pulse width)', 0.500001), ('Triangle, peak falling to zero', 0.333333),
         ('Parabolic', 0.2)]
PULSES = [('100 pulses (48%)', 0.48), ('1,000 pulses (38%)', 0.38), ('10,000 pulses (29%)', 0.29),
          ('100,000 pulses (22%)', 0.22)]


def fuse(k, ip, t, pf, iop, rr):
    e = k * ip ** 2 * t
    return dict(e=e, m=e / pf, m20=e / 0.2, ir=iop / (0.75 * rr))


fk, fip, ft, fpf, fiop, frr = 0.5, 20.0, 0.002, 0.29, 2.0, 1.0
F = fuse(fk, fip, ft, fpf, fiop, frr)
assert abs(F['e'] - 0.4) < 1e-12 and abs(F['ir'] - 2 / 0.75) < 1e-12
# Littelfuse worked example: parabolic pulse, 8 A peak, 4 ms, 100,000 pulses, 0.75 A load
LF = fuse(0.2, 8, 0.004, 0.22, 0.75, 1.0)
assert abs(LF['e'] - 0.0512) < 1e-12 and abs(LF['m'] - 0.2327) < 1e-4 and abs(LF['ir'] - 1.0) < 1e-12
# exponential I2t check by numeric integration of i^2 over 20 time constants
dt = ft / 2000
num = sum((fip * math.exp(-(i + 0.5) * dt / ft)) ** 2 * dt for i in range(40000))
assert abs(num - F['e']) < 1e-4
share5 = 1 - math.exp(-2 * 5 * ft / ft)

# table: waveform factor and I2t for the example peak and duration
tabw = ''
for lab, k in WAVES:
    r = fuse(k, fip, ft, fpf, fiop, frr)
    tabw += f"| {lab} | {k:.3g} | {r['e']:.4f} | {r['m']:.3f} |\n"

# table: pulse count for the example pulse
tabp = ''
for lab, pf in PULSES:
    r = fuse(fk, fip, ft, pf, fiop, frr)
    tabp += f"| {lab.split(' (')[0]} | {pf * 100:.0f}% | {r['m']:.3f} |\n"
tabp += f"| 20% design rule | 20% | {F['m20']:.3f} |\n"

# figure 1: waveform shapes with the same 20 A peak and 2 ms
ts = [i * 0.01 for i in range(0, 1001)]  # ms
line_chart('fuse-pulse-waveforms-same-peak',
           'Same 20 A peak, same 2 ms: four pulse shapes and their I²t',
           'Time (ms)', 'Current (A)',
           [(f'rectangle, {fuse(1, fip, ft, 1, 1, 1)["e"]:.2f} A²s', [(x, fip if x <= 2 else 0) for x in ts if x <= 2] + [(2, 0), (10, 0)]),
            (f'half sine, {fuse(0.5, fip, ft, 1, 1, 1)["e"]:.2f} A²s', [(x, fip * math.sin(math.pi * x / 2) if x <= 2 else 0) for x in ts]),
            (f'triangle, {fuse(1 / 3, fip, ft, 1, 1, 1)["e"]:.3f} A²s', [(x, max(0, fip * (1 - x / 2))) for x in ts]),
            (f'exponential τ 2 ms, {F["e"]:.2f} A²s', [(x, fip * math.exp(-x / 2)) for x in ts])],
           xticks=[0, 2, 4, 6, 8, 10], yticks=[0, 5, 10, 15, 20, 25], xlim=(0, 10), ylim=(0, 25),
           legend_xy=(470, 80))

# figure 2: required nominal melting I2t against peak current for each pulse count
ips = [i * 0.1 for i in range(0, 401)]
line_chart('fuse-melting-i2t-vs-peak-current',
           'Nominal melting I²t needed for an exponential pulse, τ 2 ms',
           'Peak pulse current (A)', 'Fuse nominal melting I²t (A²s)',
           [(lab, [(x, fuse(fk, x, ft, pf, 1, 1)['m']) for x in ips]) for lab, pf in reversed(PULSES)],
           xticks=[0, 10, 20, 30, 40], yticks=[0, 1, 2, 3, 4, 5, 6], xlim=(0, 40), ylim=(0, 6),
           notes=[('point', fip, F['m'], '')],
           legend_xy=(86, 70))
assert abs(fuse(fk, fip, ft, fpf, 1, 1)['m'] - F['m']) < 1e-12

wopts = ''.join(f"      - {{ label: '{lab}', value: {k} }}\n" for lab, k in WAVES)
popts = ''.join(f"      - {{ label: '{lab}', value: {pf} }}\n" for lab, pf in PULSES)

P('electronics', 'fuse-i2t-calculator', f'''
title: Fuse I²t Calculator (Pulse I²t and Melting I²t)
description: Calculate the I²t of a current pulse, the fuse nominal melting I²t it needs for 100 to 100,000 pulses, and the fuse current rating after derating.
category: electronics
{intro("Inrush and surge pulses can open a fuse that never sees an overload. This fuse I²t calculator finds the I²t of a rectangular, half sine, triangular, parabolic or exponential pulse, then the nominal melting I²t a fuse needs to survive it 100 to 100,000 times.",
       "Circuit designers use it with the [fuse selection guide](ib:fuse-selection-guide) to pick a part that survives inrush, then check the current rating at the operating temperature.", 'fuse I²t calculator')}
keywords: [fuse i2t calculator, fuse i2t, pulse i2t calculation, nominal melting i2t, fuse inrush current, fuse pulse withstand, fuse derating]
published: {D}
updated: {D}
variables:
  - id: k
    label: Pulse waveform
    default: {fk}
    options:
{wopts.rstrip()}
  - {{ id: ip, label: Peak pulse current, family: current, unit: A, default: {fip:g}, min: 0 }}
  - {{ id: t, label: Pulse duration (time constant for exponential), family: seconds, unit: ms, default: {ft * 1000:g}, min: 0 }}
  - id: pf
    label: Number of pulses over the fuse life
    default: {fpf}
    options:
{popts.rstrip()}
  - {{ id: iop, label: Normal operating current, family: current, unit: A, default: {fiop:g}, min: 0 }}
  - {{ id: rr, label: Temperature rerating at your ambient (100% at 25 °C), family: percent, unit: '%', default: {frr * 100:g}, min: 0 }}
  - {{ id: pe, label: Pulse I²t (A²s), decimals: 4 }}
  - {{ id: m, label: Minimum fuse nominal melting I²t (A²s), decimals: 4 }}
  - {{ id: m20, label: Conservative target with pulse at 20% of melting I²t (A²s), decimals: 4 }}
  - {{ id: ir, label: Minimum fuse current rating, family: current, unit: A, decimals: 3 }}
equations:
  - pe = k * ip^2 * t
  - m = pe / pf
  - m20 = pe / 0.2
  - ir = iop / (0.75 * rr)
chart: {{ x: ip, y: m, from: 1, to: 40 }}
faq:
  - q: What if my pulse is not one of these shapes?
    a: "Split it into pieces and add the I²t of each. Littelfuse gives a ramp from a peak ip down to a lower current ib as (1/3) × (ip² + ip × ib + ib²) × t, which covers the tail of many inrush waveforms."
  - q: Does a hot enclosure change the melting I²t?
    a: "Littelfuse describes the nominal melting I²t as independent of temperature and voltage. Ambient temperature acts on the current rating instead, which is why the calculator applies the rerating to the operating current only."
related: [electronics/capacitor-energy, physics/rc-time-constant, electronics/rc-snubber, electronics/shunt-resistor, electronics/mosfet-power-loss, electrical/earth-conductor-size]
''', f'''
## Why can a fuse open on a pulse it is rated for?

A fuse current rating describes steady heating. A short pulse heats the element too fast for that heat to escape, so what matters is the energy, measured as I²t in ampere squared seconds. Littelfuse calls the energy that melts the element the **nominal melting I²t**, found with a test pulse of about 8 ms or less, and separates it from the **clearing I²t**, which is the melting I²t plus the arcing I²t after the element breaks. For surviving pulses, compare against the melting value.

The element also tires. Littelfuse's pulse cycle withstand chart lets a fuse take a pulse of 48% of its melting I²t 100 times, but only 22% for 100,000 times, with about 10 seconds between pulses for the heat to leave.

## How much I²t is in my pulse?

<p class="formula">Pulse I²t = k × I<sub>peak</sub>² × t</p>

The factor k comes from integrating i² over the waveform. For a {fip:g} A peak and {ft * 1000:g} ms, at 10,000 pulses:

| Waveform | k | Pulse I²t (A²s) | Melting I²t needed (A²s) |
|---|---|---|---|
{tabw}
![Line chart of current against time from 0 to 10 ms for a rectangular, half sine, triangular and exponential pulse, all with a 20 A peak and a 2 ms width or time constant, with each pulse I²t in the legend](/charts/fuse-pulse-waveforms-same-peak.svg)

The shapes start at the same peak, yet the rectangle carries three times the energy of the triangle. The exponential tail runs past the other pulses: its I²t of ½ × I² × τ counts the whole tail, and {share5 * 100:.2f}% of it has arrived by 5 time constants (10 ms in the chart).

## How many pulses will it survive?

Divide the pulse I²t by the Littelfuse pulse cycle factor:

<p class="formula">Nominal melting I²t ≥ Pulse I²t ÷ pulse factor</p>

| Pulses over the life | Pulse I²t as a share of melting I²t | Melting I²t needed for {F['e']:.2f} A²s |
|---|---|---|
{tabp}
Littelfuse also states a simpler rule: keep the waveform I²t at no more than 20% of the nominal melting I²t. It sits just beyond the 100,000 pulse line and makes a safe default when the pulse count is unknown.

![Line chart of the nominal melting I squared t a fuse needs against peak pulse current from 0 to 40 A, for 100, 1,000, 10,000 and 100,000 pulses, with the 20 A example marked](/charts/fuse-melting-i2t-vs-peak-current.svg)

The black dot is the worked example below, {F['m']:.2f} A²s at {fip:g} A on the 10,000 pulse curve. The curves are parabolas, because I²t grows with the square of the peak. Doubling the inrush from 20 A to 40 A needs four times the melting I²t, which usually means a larger fuse than the steady load would suggest.

## Worked through: capacitor inrush on a 2 A load

A supply draws {fiop:g} A in normal running and charges its input capacitors with an exponential inrush of {fip:g} A peak and a {ft * 1000:g} ms time constant, once at every switch on. Allow {PULSES[2][0].split(' (')[0]} over the product life:

- Pulse I²t: ½ × {fip:g}² × {ft:g} = **{F['e']:.4f} A²s**.
- Melting I²t needed: {F['e']:.4f} ÷ {fpf:g} = **{F['m']:.4f} A²s**.
- Current rating: {fiop:g} ÷ 0.75 = **{F['ir']:.3f} A**, from the Littelfuse advice to run a fuse at no more than 75% of its rating at 25 °C.

So the part needs a rating of at least {F['ir']:.2f} A and a nominal melting I²t of at least {F['m']:.2f} A²s from its data sheet; if the first fuse that passes on current fails on I²t, step up the rating or choose a time delay type. The same method reproduces Littelfuse's own example: a parabolic pulse of 8 A for 4 ms gives {LF['e']:.4f} A²s, needs {LF['m']:.4f} A²s at 100,000 pulses, and leads to a 1 A part rated 0.256 A²s for a {0.75:g} A load.

## Before you order the fuse

- **Rerate for the enclosure temperature.** Littelfuse's example derates a curve A fuse to 80% at 75 °C, so a 1.5 A load then needs 1.5 ÷ (0.75 × 0.80) = {1.5 / (0.75 * 0.8):.1f} A. Enter the percentage from the maker's rerating curve.
- **Derate the holder too.** Littelfuse recommends running fuseholders at no more than 60% of their nominal rating.
- **Leave time between pulses.** The pulse factors assume about 10 seconds of cooling; bursts closer together count as one longer pulse.
- **Use melting, not clearing, I²t** for survival, and check the clearing I²t against what the downstream parts can take.
- **Measure the real pulse.** A scope capture of the inrush, split into simple shapes, beats a guessed peak.
''')

print(len(DONE), 'pages:', ' '.join(DONE))
