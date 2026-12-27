"""Batch daily/2026-12-27 (goes live 2026-12-27 at 07:30 IST): 2 calculators, both engineering.
Orifice expansibility factor (ISO 5167-2 epsilon for gas flow through an orifice plate) and the intrinsic
safety entity parameter check (barrier against field device plus cable).
Every table, figure and worked example is computed here from the calculator defaults.
Shapes: explainer that opens on the physics, formula early, worked example, data grid late, ending on a
decision table (expansibility); practical story built around one loop, the cable length question in the
middle, ending on what to record in the loop file (entity check).

Sources opened in this run:
- fluids library documentation, fluids.flow_meter source (fluids.readthedocs.io): orifice_expansibility
  epsilon = 1 - (0.351 + 0.256 beta^4 + 0.93 beta^8)[1 - (P2/P1)^(1/kappa)], cites ISO 5167-2:2003, "determined
  for the range of P2/P1 >= 0.80, and for fluids of air, steam, and natural gas", not for liquids;
  orifice_expansibility_1989: 1 - (0.41 + 0.35 beta^4) dP / kappa / P1 (ASME MFC-3M-1989), range P2/P1 >= 0.75;
  mass flow m = (pi (D beta)^2 / 4) C sqrt(2 dP rho1) / sqrt(1 - beta^4) * epsilon (ISO 5167-2:2003, ASME MFC-3M-2004).
- Equinor NeqSim wiki, flow meter models: same epsilon and mass flow equations.
- Pepperl+Fuchs blog, intrinsic safety (2024-09-04): Ui >= Uo, Ii >= Io, Pi >= Po, Co > (Ci + Ccable),
  Lo > (Li + Lcable); control drawing may reduce Co and Lo where both Ci and Li are greater than 1% of Co and Lo,
  "often referred to as the 50% rule".
- Phoenix Contact, intrinsically safe circuits in measurement and control technology: five conditions; worst case
  cable values 200 nF/km and 1 mH/km "in accordance with IEC/EN 60079-14", manufacturer values usually lower;
  example loop Uo 25.2 V, Io 93 mA, Po 587 mW, Co 107 nF, Lo 3 mH against Ui 30 V, Ii 100 mA, Pi 750 mW.
- IAEI Magazine (2002), installation of intrinsically safe systems: 60 pF/ft cable capacitance from ANSI/UL 913;
  Ci and Li of several field devices on one loop are added.
"""
import sys, math, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from page import page
from ib import intro as _intro
from svgchart import line_chart
D = '2026-12-27'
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


# ---------------------------------------------------------------- orifice expansibility factor
def eps(beta, r, k):
    """ISO 5167-2:2003 orifice expansibility, r = p2/p1."""
    return 1 - (0.351 + 0.256 * beta ** 4 + 0.93 * beta ** 8) * (1 - r ** (1 / k))


def eps89(beta, r, k):
    """ASME MFC-3M-1989 form, dP/p1 = 1 - r."""
    return 1 - (0.41 + 0.35 * beta ** 4) * (1 - r) / k


def orif(d_mm, D_mm, p1_bar, dp_mbar, k, rho, C):
    d, Dp = d_mm / 1000, D_mm / 1000
    p1, dp = p1_bar * 1e5, dp_mbar * 100
    b = d / Dp
    r = (p1 - dp) / p1
    e = eps(b, r, k)
    ql = C / math.sqrt(1 - b ** 4) * math.pi / 4 * d * d * math.sqrt(2 * dp * rho)
    return dict(b=b, r=r, e=e, e89=eps89(b, r, k), q=ql * e, ql=ql, over=(1 / e - 1))


OD, OB, OP1, ODP, OK, ORHO, OC = 60.0, 100.0, 5.0, 500.0, 1.4, 6.0, 0.6
o = orif(OD, OB, OP1, ODP, OK, ORHO, OC)
print('orifice', o, o['q'] * 3600, o['ql'] * 3600)
assert abs(o['b'] - 0.6) < 1e-12 and abs(o['r'] - 0.9) < 1e-12
coef = 0.351 + 0.256 * 0.6 ** 4 + 0.93 * 0.6 ** 8
brack = 1 - 0.9 ** (1 / OK)

# table: epsilon grid
BET = [0.2, 0.4, 0.5, 0.6, 0.7, 0.75]
RAT = [0.98, 0.95, 0.90, 0.85, 0.80]
rows_grid = ''.join('| ' + f'{b:g}' + ' | ' + ' | '.join(f'{eps(b, r, OK):.4f}' for r in RAT) + ' |\n' for b in BET)
assert f'{eps(0.6, 0.9, 1.4):.4f}' == f"{o['e']:.4f}"

# table: kappa effect at beta 0.6, r 0.9
KAP = [1.67, 1.4, 1.3, 1.2, 1.1]
rows_k = ''.join(f"| {k:g} | {eps(0.6, 0.9, k):.4f} | {(1 / eps(0.6, 0.9, k) - 1) * 100:.2f}% |\n" for k in KAP)
diat = 7 / 5

# decision: flow error if epsilon ignored, at beta 0.6, kappa 1.4
DPS = [0.005, 0.01, 0.02, 0.05, 0.10, 0.20]
rows_dec = ''.join(f"| {x * 100:g}% | {eps(0.6, 1 - x, OK):.4f} | {(1 / eps(0.6, 1 - x, OK) - 1) * 100:.2f}% | {'Ignore it' if (1 / eps(0.6, 1 - x, OK) - 1) < 0.002 else 'Apply it'} |\n" for x in DPS)
small = (1 / eps(0.6, 0.995, OK) - 1) * 100

# figure 1: epsilon against dP/p1 for three betas
xx = [i * 0.0025 for i in range(0, 81)]
ser = [(f'β = {b:g}', [(x * 100, eps(b, 1 - x, OK)) for x in xx]) for b in (0.3, 0.6, 0.75)]
assert abs(dict(ser[1][1])[xx[40] * 100] - o['e']) < 1e-12
line_chart('orifice-expansibility-vs-pressure-ratio',
           'Expansibility of a gas through an orifice falls as Δp grows',
           'Differential pressure as a share of upstream pressure, Δp ÷ p1 (%)', 'Expansibility factor ε',
           ser,
           xticks=[0, 5, 10, 15, 20], yticks=[0.92, 0.94, 0.96, 0.98, 1.0], xlim=(0, 20), ylim=(0.92, 1.0),
           notes=[('point', 10, o['e'], ''), ('text', 19.5, 0.9935, f"Marked: β 0.6, Δp/p1 10%, ε = {o['e']:.4f}")],
           legend_xy=(90, 150))

# figure 2: 2003 against 1989 equation across beta at r = 0.9
bb = [0.1 + i * 0.01 for i in range(0, 66)]
ser2 = [('ISO 5167-2:2003', [(b, eps(b, 0.9, OK)) for b in bb]), ('ASME MFC-3M-1989', [(b, eps89(b, 0.9, OK)) for b in bb])]
assert abs(dict(ser2[0][1])[bb[50]] - o['e']) < 1e-12
d89 = (o['e'] - o['e89']) * 100
line_chart('orifice-expansibility-2003-vs-1989',
           'The 2003 and 1989 equations for ε differ by a few tenths of a percent',
           'Diameter ratio β = d ÷ D (Δp ÷ p1 = 10%, κ = 1.4)', 'Expansibility factor ε',
           ser2,
           xticks=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.75], yticks=[0.96, 0.965, 0.97, 0.975], xlim=(0.1, 0.75), ylim=(0.96, 0.976),
           notes=[('point', 0.6, o['e'], ''), ('point', 0.6, o['e89'], '')],
           legend_xy=(90, 330))
cross = min(bb, key=lambda b: abs(eps(b, 0.9, OK) - eps89(b, 0.9, OK)) if b > 0.5 else 9)
print('cross', cross)

P('engineering', 'orifice-expansibility-factor-calculator', f'''
title: Orifice Expansibility Factor Calculator (ISO 5167-2 Gas)
description: Find the expansibility factor ε for gas flow through an orifice plate from β, pressure, differential pressure and isentropic exponent, plus the mass flow.
category: engineering
{intro("A gas speeds up and expands as it passes the bore of an orifice plate, so its density at the vena contracta is lower than upstream. This orifice expansibility factor calculator gives the ISO 5167-2 correction ε and applies it to the [orifice plate flow equation](ib:orifice-plate-flow-measurement).",
       "Instrument and process engineers use it when sizing a gas or steam orifice, checking a DP flow computer configuration, or judging whether ε can be left at 1 for a low differential.", 'orifice expansibility factor calculator')}
keywords: [orifice expansibility factor calculator, expansibility factor orifice, iso 5167 expansibility factor, expansion factor orifice plate gas, epsilon orifice calculation, gas orifice flow calculator, orifice plate gas flow expansibility]
published: {D}
updated: {D}
variables:
  - {{ id: d, label: Orifice bore diameter, family: length, unit: mm, imperialUnit: in, default: {OD:g}, min: 0 }}
  - {{ id: Dp, label: Pipe inside diameter, family: length, unit: mm, imperialUnit: in, default: {OB:g}, min: 0 }}
  - {{ id: p1, label: Upstream pressure (absolute), family: pressure, unit: bar, imperialUnit: psi, default: {OP1:g}, min: 0, help: 'Absolute pressure at the upstream tapping. Add atmospheric pressure to a gauge reading.' }}
  - {{ id: dp, label: Differential pressure, family: pressure, unit: mbar, imperialUnit: inH2O, default: {ODP:g}, min: 0 }}
  - {{ id: k, label: Isentropic exponent of the gas (κ), default: {OK:g}, min: 1, help: 'From gas property data at flowing conditions. An ideal diatomic gas has 7/5 = 1.4.' }}
  - {{ id: rho, label: Gas density at upstream conditions, family: density, unit: kgm3, default: {ORHO:g}, min: 0 }}
  - {{ id: C, label: Discharge coefficient, default: {OC:g}, min: 0, help: 'From the Reader-Harris/Gallagher equation in ISO 5167-2 or the plate sizing sheet.' }}
  - {{ id: beta, label: Diameter ratio β, decimals: 4 }}
  - {{ id: r, label: Pressure ratio p2 ÷ p1, decimals: 4 }}
  - {{ id: eps, label: Expansibility factor ε (ISO 5167-2:2003), decimals: 4 }}
  - {{ id: eps89, label: ε by the older 1989 equation (for comparison), decimals: 4 }}
  - {{ id: qm, label: Mass flow rate with ε applied, family: massflow, unit: kgh, imperialUnit: lbh, decimals: 1 }}
  - {{ id: qml, label: Mass flow rate if ε were taken as 1, family: massflow, unit: kgh, imperialUnit: lbh, decimals: 1 }}
  - {{ id: over, label: Overstatement if ε is ignored, family: percent, unit: '%', decimals: 2 }}
equations:
  - beta = d / Dp
  - r = (p1 - dp) / p1
  - eps = 1 - (0.351 + 0.256 * beta^4 + 0.93 * beta^8) * (1 - r^(1 / k))
  - eps89 = 1 - (0.41 + 0.35 * beta^4) * (dp / p1) / k
  - qml = C / sqrt(1 - beta^4) * pi / 4 * d^2 * sqrt(2 * dp * rho)
  - qm = qml * eps
  - over = 1 / eps - 1
chart: {{ x: dp, y: eps, from: 0, to: 1000 }}
faq:
  - q: Should ε be used for water or other liquids?
    a: "No. A liquid barely changes density across the plate, so ε is 1. The fluids library documentation also notes the equation should not be used for liquids."
  - q: Which pressure goes into the density?
    a: "The upstream one. ISO 5167 takes ρ1 at the upstream tapping, and ε then corrects for the expansion to the throat, so do not use an average of upstream and downstream density as well."
related: [engineering/orifice-flow, engineering/dp-flow-square-root, engineering/flow-nozzle-calculator, engineering/venturi-flow, chemistry/gas-density, engineering/reynolds-number]
''', f'''
## Why a gas needs a correction that a liquid does not

The basic orifice equation is derived for an incompressible fluid: density stays at its upstream value all the way through the bore. A gas does not behave like that. As it accelerates into the vena contracta its pressure falls by roughly the differential you measure, and it expands. The flow through the plate is therefore a little lower than the incompressible equation predicts, and ε, always slightly below 1, is the factor that brings it down. The bigger the differential compared with the line pressure, the more the gas expands and the further ε falls.

## The ISO 5167-2 equation for orifice plates

ISO 5167-2:2003 gives ε as an empirical function of the diameter ratio, the pressure ratio and the isentropic exponent:

<p class="formula">ε = 1 − (0.351 + 0.256 β<sup>4</sup> + 0.93 β<sup>8</sup>) × [1 − (p<sub>2</sub> ÷ p<sub>1</sub>)<sup>1/κ</sup>]</p>

It then enters the mass flow equation as a plain multiplier:

<p class="formula">q<sub>m</sub> = C ÷ √(1 − β<sup>4</sup>) × ε × (π ÷ 4) d<sup>2</sup> × √(2 Δp ρ<sub>1</sub>)</p>

The fluids library documentation, which implements the 2003 standard, says the equation was determined for p<sub>2</sub> ÷ p<sub>1</sub> ≥ 0.80 with air, steam and natural gas. The older ASME MFC-3M-1989 form, ε = 1 − (0.41 + 0.35 β<sup>4</sup>) Δp ÷ (κ p<sub>1</sub>), is still found in older flow computers and sizing sheets, so the calculator shows both.

## A 60 mm bore at 5 bar

Gas at {OP1:g} bar absolute in a {OB:g} mm pipe, {OD:g} mm bore, {ODP:g} mbar differential, κ = {OK:g}, ρ<sub>1</sub> = {ORHO:g} kg/m³, C = {OC:g}:

1. β = {OD:g} ÷ {OB:g} = **{o['b']:.2f}**, and p<sub>2</sub> ÷ p<sub>1</sub> = ({OP1:g} − {ODP / 1000:g}) ÷ {OP1:g} = **{o['r']:.2f}**
2. Coefficient: 0.351 + 0.256 × {o['b']:.1f}<sup>4</sup> + 0.93 × {o['b']:.1f}<sup>8</sup> = {coef:.5f}
3. Bracket: 1 − {o['r']:.2f}<sup>1/{OK:g}</sup> = {brack:.5f}
4. ε = 1 − {coef:.5f} × {brack:.5f} = **{o['e']:.4f}**
5. Without ε the equation gives {o['ql'] * 3600:.1f} kg/h; with it, **{o['q'] * 3600:.1f} kg/h**, so ignoring ε would read **{o['over'] * 100:.2f}%** high

The 1989 equation gives {o['e89']:.4f} for the same case, {d89:.2f} percentage points lower.

![Line chart of the expansibility factor against Δp ÷ p1 from 0 to 20% for β 0.3, 0.6 and 0.75, three lines falling from 1 almost in a straight line, the 0.75 line steepest, with the worked example marked at 10% and ε {o['e']:.4f}](/charts/orifice-expansibility-vs-pressure-ratio.svg)

The curves are nearly straight, so ε falls in proportion to Δp ÷ p<sub>1</sub>. The 20% edge of the chart is the 0.80 pressure ratio limit; a larger β makes the drop a little steeper because of the β<sup>4</sup> and β<sup>8</sup> terms.

## ε across β and pressure ratio

For κ = {OK:g}:

| β | p2/p1 = 0.98 | 0.95 | 0.90 | 0.85 | 0.80 |
|---|---|---|---|---|---|
{rows_grid}
Pressure ratio matters far more than β. Going from β 0.2 to 0.75 at a ratio of 0.90 moves ε by {(eps(0.2, 0.9, OK) - eps(0.75, 0.9, OK)) * 100:.2f} percentage points; going from 0.98 to 0.80 at β 0.6 moves it by {(eps(0.6, 0.98, OK) - eps(0.6, 0.8, OK)) * 100:.2f}.

The isentropic exponent has a smaller but real effect. At β 0.6 and a ratio of 0.90:

| κ | ε | Flow overstated if ε is ignored |
|---|---|---|
{rows_k}
A gas with a lower κ expands more for the same pressure drop, so its ε is lower. Taking κ = 1.4 for a gas whose real value is 1.3 shifts ε here by {(eps(0.6, 0.9, 1.4) - eps(0.6, 0.9, 1.3)) * 100:.2f} percentage points.

![Line chart of ε against β from 0.1 to 0.75 at Δp ÷ p1 of 10% and κ 1.4, comparing the ISO 5167-2:2003 equation with the ASME MFC-3M-1989 equation, the 2003 line sitting above the 1989 line until the two cross near β {cross:.2f}, both falling at large β](/charts/orifice-expansibility-2003-vs-1989.svg)

The two equations stay within about {max(abs(eps(b, 0.9, OK) - eps89(b, 0.9, OK)) for b in bb) * 100:.1f} percentage points of each other over the usual β range, with the 2003 value higher until they cross near β {cross:.2f}. That is small, but it is a bias, not scatter, so a flow computer and a sizing sheet that use different editions will not agree exactly.

## When to apply ε and when it is safe to leave at 1

At β 0.6 and κ 1.4, ignoring ε overstates the flow by:

| Δp ÷ p1 | ε | Overstatement | Decision for 0.2% accuracy |
|---|---|---|---|
{rows_dec}
- **Low differential on a high pressure line** (Δp ÷ p<sub>1</sub> under 0.5%): the error is about {small:.2f}%, small enough to ignore for most plant indication.
- **Δp above about 1% of p<sub>1</sub>**, which is easy to reach on a low pressure gas line with a large differential range: apply ε, and recalculate it live if p<sub>1</sub> or Δp swing.
- **Ratios below 0.80**: the equation is outside the range it was fitted for; choose a smaller differential range or a larger bore.
- **Liquids**: ε is 1 by definition.
''')


# ---------------------------------------------------------------- intrinsic safety entity check
def ent(Uo, Io, Po, Co, Lo, Ui, Ii, Pd, Ci, Li, ln, cpm, lpm):
    Cc, Lc = cpm * 1e-12 * ln, lpm * 1e-6 * ln
    lc, ll = (Co - Ci) / (cpm * 1e-12), (Lo - Li) / (lpm * 1e-6)
    return dict(dU=Ui - Uo, dI=Ii - Io, dP=Pd - Po, Cc=Cc, Ct=Ci + Cc, dC=Co - Ci - Cc, Lc=Lc, Lt=Li + Lc, dL=Lo - Li - Lc,
                lc=lc, ll=ll, lmax=min(lc, ll), rc=Ci / Co, rl=Li / Lo)


E = dict(Uo=28.0, Io=0.093, Po=0.65, Co=83e-9, Lo=4e-3, Ui=30.0, Ii=0.1, Pd=0.75, Ci=15e-9, Li=10e-6, ln=300.0, cpm=200.0, lpm=1.0)
x = ent(**E)
print('entity', x)
assert abs(x['dC'] - 8e-9) < 1e-15 and abs(x['lc'] - 340) < 1e-9

# what if the transmitter had Li = 50 uH: both above 1%, control drawing may halve Co and Lo
E2 = dict(E, Li=50e-6)
x2 = ent(**E2)
half = ent(**dict(E2, Co=E['Co'] / 2, Lo=E['Lo'] / 2))
print('half', half['dC'], half['lc'])

# table: max cable length by cable capacitance per metre
CPM = [(60 / 0.3048, '60 pF/ft (ANSI/UL 913 value)'), (200, '200 pF/m (IEC/EN 60079-14 worst case)'), (150, '150 pF/m'), (120, '120 pF/m'), (100, '100 pF/m'), (80, '80 pF/m')]
rows_len = ''.join(f"| {lab} | {c:.0f} | {ent(**dict(E, cpm=c))['lc']:.0f} | {ent(**dict(E, cpm=c))['lmax']:.0f} |\n" for c, lab in CPM)
assert abs(ent(**dict(E, cpm=200))['lc'] - x['lc']) < 1e-9

# table: the five comparisons
rows_five = (f"| Voltage | Ui ≥ Uo | {E['Ui']:g} V | {E['Uo']:g} V | {x['dU']:+g} V |\n"
             f"| Current | Ii ≥ Io | {E['Ii'] * 1000:g} mA | {E['Io'] * 1000:g} mA | {x['dI'] * 1000:+g} mA |\n"
             f"| Power | Pi ≥ Po | {E['Pd'] * 1000:g} mW | {E['Po'] * 1000:g} mW | {x['dP'] * 1000:+g} mW |\n"
             f"| Capacitance | Ci + Cc ≤ Co | {E['Ci'] * 1e9:g} + {x['Cc'] * 1e9:g} = {x['Ct'] * 1e9:g} nF | {E['Co'] * 1e9:g} nF | {x['dC'] * 1e9:+g} nF |\n"
             f"| Inductance | Li + Lc ≤ Lo | {E['Li'] * 1e3:g} + {x['Lc'] * 1e3:g} = {x['Lt'] * 1e3:g} mH | {E['Lo'] * 1e3:g} mH | {x['dL'] * 1e3:+g} mH |\n")

# figure: total loop capacitance against cable length for three cables, Co as the limit
LN = list(range(0, 1001, 10))
ser3 = [(f'{c:g} pF/m cable', [(l, (E['Ci'] + c * 1e-12 * l) * 1e9) for l in LN]) for c in (200, 120, 80)]
assert abs(dict(ser3[0][1])[300] - x['Ct'] * 1e9) < 1e-9
l120, l80 = ent(**dict(E, cpm=120))['lc'], ent(**dict(E, cpm=80))['lc']
line_chart('is-entity-cable-capacitance-vs-length',
           'Cable length uses up the barrier capacitance budget',
           'Cable length from barrier to transmitter (m)', 'Ci plus cable capacitance (nF)',
           ser3,
           xticks=[0, 200, 400, 600, 800, 1000], yticks=[0, 40, 80, 120, 160, 200], xlim=(0, 1000), ylim=(0, 200),
           notes=[('hline', E['Co'] * 1e9, ''), ('text', 250, 89, f"Barrier Co = {E['Co'] * 1e9:g} nF"), ('point', 300, x['Ct'] * 1e9, ''),
                  ('point', x['lc'], E['Co'] * 1e9, ''), ('point', l120, E['Co'] * 1e9, ''), ('point', l80, E['Co'] * 1e9, '')],
           legend_xy=(90, 62))

P('engineering', 'intrinsic-safety-entity-parameter-calculator', f'''
title: Intrinsic Safety Entity Parameter Calculator (Uo, Co, Lo)
description: Check an intrinsically safe loop: compare barrier Uo, Io, Po, Co and Lo with the field device and cable, and find the longest cable the loop allows.
category: engineering
{intro("An intrinsically safe loop is acceptable only if the barrier or isolator cannot deliver more voltage, current or power than the field device is rated for, and the device plus cable store no more energy than the barrier allows. This intrinsic safety entity parameter calculator runs the five comparisons and gives the maximum cable length.",
       "Instrument designers and inspectors use it to fill in loop verification sheets and to see how much cable a barrier will take.", 'intrinsic safety entity parameter calculator')}
keywords: [intrinsic safety entity parameter calculator, entity parameters calculation, intrinsically safe loop calculation, uo io po co lo check, is loop verification, barrier cable length calculation, entity concept intrinsic safety]
published: {D}
updated: {D}
variables:
  - {{ id: Uo, label: Barrier maximum output voltage Uo, family: voltage, unit: V, default: {E['Uo']:g}, min: 0 }}
  - {{ id: Io, label: Barrier maximum output current Io, family: current, unit: mA, default: {E['Io'] * 1000:g}, min: 0 }}
  - {{ id: Po, label: Barrier maximum output power Po, family: power, unit: mW, default: {E['Po'] * 1000:g}, min: 0 }}
  - {{ id: Co, label: Barrier maximum external capacitance Co, family: capacitance, unit: nF, default: {E['Co'] * 1e9:g}, min: 0, help: 'For the gas group of the area, from the barrier certificate or control drawing.' }}
  - {{ id: Lo, label: Barrier maximum external inductance Lo, family: inductance, unit: mH, default: {E['Lo'] * 1e3:g}, min: 0 }}
  - {{ id: Ui, label: Field device maximum input voltage Ui, family: voltage, unit: V, default: {E['Ui']:g}, min: 0 }}
  - {{ id: Ii, label: Field device maximum input current Ii, family: current, unit: mA, default: {E['Ii'] * 1000:g}, min: 0 }}
  - {{ id: Pd, label: Field device maximum input power Pi, family: power, unit: mW, default: {E['Pd'] * 1000:g}, min: 0 }}
  - {{ id: Ci, label: Field device internal capacitance Ci, family: capacitance, unit: nF, default: {E['Ci'] * 1e9:g}, min: 0, help: 'With several devices on one loop, add their Ci values.' }}
  - {{ id: Li, label: Field device internal inductance Li, family: inductance, unit: mH, default: {E['Li'] * 1e3:g}, min: 0, help: 'With several devices on one loop, add their Li values.' }}
  - {{ id: len, label: Cable length, family: length, unit: m, imperialUnit: ft, default: {E['ln']:g}, min: 0 }}
  - {{ id: cpm, label: Cable capacitance per metre (pF/m), default: {E['cpm']:g}, min: 0, help: 'From the cable data sheet. 200 pF/m is the worst case value quoted for IEC/EN 60079-14 when no data are available.' }}
  - {{ id: lpm, label: Cable inductance per metre (µH/m), default: {E['lpm']:g}, min: 0, help: '1 µH/m (1 mH/km) is the worst case value quoted for IEC/EN 60079-14.' }}
  - {{ id: dU, label: Voltage margin Ui − Uo (must not be negative), family: voltage, unit: V, decimals: 2 }}
  - {{ id: dI, label: Current margin Ii − Io (must not be negative), family: current, unit: mA, decimals: 1 }}
  - {{ id: dP, label: Power margin Pi − Po (must not be negative), family: power, unit: mW, decimals: 0 }}
  - {{ id: Ct, label: Ci plus cable capacitance, family: capacitance, unit: nF, decimals: 2 }}
  - {{ id: dC, label: Capacitance margin Co − (Ci + Cc), family: capacitance, unit: nF, decimals: 2 }}
  - {{ id: Lt, label: Li plus cable inductance, family: inductance, unit: mH, decimals: 3 }}
  - {{ id: dL, label: Inductance margin Lo − (Li + Lc), family: inductance, unit: mH, decimals: 3 }}
  - {{ id: lmax, label: Longest cable the loop allows, family: length, unit: m, imperialUnit: ft, decimals: 0 }}
  - {{ id: rc, label: Ci as a share of Co, family: percent, unit: '%', decimals: 2 }}
  - {{ id: rl, label: Li as a share of Lo, family: percent, unit: '%', decimals: 2 }}
equations:
  - dU = Ui - Uo
  - dI = Ii - Io
  - dP = Pd - Po
  - Ct = Ci + cpm * 1e-12 * len
  - dC = Co - Ct
  - Lt = Li + lpm * 1e-6 * len
  - dL = Lo - Lt
  - lmax = min((Co - Ci) / (cpm * 1e-12), (Lo - Li) / (lpm * 1e-6))
  - rc = Ci / Co
  - rl = Li / Lo
chart: {{ x: len, y: dC, from: 0, to: 600 }}
faq:
  - q: Is a positive margin on every line enough to sign off the loop?
    a: "It covers the entity comparison only. The certificates, gas group, temperature class, earthing of the barrier and the control drawing of the associated apparatus must also be checked."
related: [engineering/loop-resistance, engineering/4-20ma-scaling, electronics/zener-resistor, electrical/cable-voltage-drop, engineering/pfd-avg]
''', f'''
## One transmitter, {E['ln']:g} m from the barrier

Take a pressure transmitter in a hazardous area, wired back over {E['ln']:g} m of instrument cable to a barrier in the control room. The barrier certificate gives Uo {E['Uo']:g} V, Io {E['Io'] * 1000:g} mA, Po {E['Po'] * 1000:g} mW, Co {E['Co'] * 1e9:g} nF and Lo {E['Lo'] * 1e3:g} mH for the gas group of the area. The transmitter certificate gives Ui {E['Ui']:g} V, Ii {E['Ii'] * 1000:g} mA, Pi {E['Pd'] * 1000:g} mW, Ci {E['Ci'] * 1e9:g} nF and Li {E['Li'] * 1e6:g} µH. The cable has no data sheet to hand, so it gets the worst case values that Phoenix Contact quotes for IEC/EN 60079-14: 200 nF/km and 1 mH/km, that is {E['cpm']:g} pF/m and {E['lpm']:g} µH/m. These figures are an illustration; use the numbers on your own certificates.

The question is simple: is the combination intrinsically safe, and how much longer could the cable be?

## The five comparisons

The entity method compares what the barrier can deliver with what the device can take, and what the device plus cable can store with what the barrier allows:

<p class="formula">Ui ≥ Uo &nbsp; Ii ≥ Io &nbsp; Pi ≥ Po &nbsp; Ci + C<sub>cable</sub> ≤ Co &nbsp; Li + L<sub>cable</sub> ≤ Lo</p>

Phoenix Contact states that if the five conditions are met, the combination of equipment, associated equipment and conductors is intrinsically safe. With several field devices on one loop, IAEI notes that their Ci values are added, and the same for Li. For our loop:

| Check | Condition | Field side | Barrier | Margin |
|---|---|---|---|---|
{rows_five}
Every margin is positive, so the loop passes. Voltage, current and power do not depend on the cable at all; they are a property of the pair of certificates. Capacitance is where the cable bites: {x['Cc'] * 1e9:g} nF of cable on top of {E['Ci'] * 1e9:g} nF in the transmitter leaves only {x['dC'] * 1e9:g} nF to spare, while inductance has {x['dL'] * 1e3:.2f} mH in hand.

## How long can the cable be?

Solving the two energy conditions for length gives the limit set by each:

<p class="formula">length ≤ (Co − Ci) ÷ c<sub>cable</sub> &nbsp;&nbsp; length ≤ (Lo − Li) ÷ l<sub>cable</sub></p>

For this loop that is ({E['Co'] * 1e9:g} − {E['Ci'] * 1e9:g}) nF ÷ {E['cpm']:g} pF/m = **{x['lc']:.0f} m** by capacitance and ({E['Lo'] * 1e3:g} − {E['Li'] * 1e3:g}) mH ÷ {E['lpm']:g} µH/m = **{x['ll']:.0f} m** by inductance, so capacitance sets the limit at **{x['lmax']:.0f} m**. Real cable data usually help; Phoenix notes manufacturer values are usually lower than the worst case:

| Cable capacitance | pF/m | Limit by capacitance (m) | Loop limit (m) |
|---|---|---|---|
{rows_len}
![Line chart of transmitter plus cable capacitance against cable length from 0 to 1000 m for cables of 200, 120 and 80 pF per metre, three rising lines starting at 15 nF and crossing the barrier Co line at 83 nF at about {x['lc']:.0f}, {l120:.0f} and {l80:.0f} m, with the 300 m example marked at {x['Ct'] * 1e9:g} nF](/charts/is-entity-cable-capacitance-vs-length.svg)

Each line starts at the transmitter's own Ci and climbs with the cable. Where it crosses the dashed Co line is the longest cable that type allows, so swapping a 200 pF/m assumption for a measured 80 pF/m more than doubles the reach. The US value of 60 pF/ft that IAEI cites from ANSI/UL 913 works out at {60 / 0.3048:.0f} pF/m, close to the IEC worst case.

## The 1% condition that can halve the budget

Pepperl+Fuchs points out that the control drawing of the associated apparatus may reduce Co and Lo when both Ci and Li are greater than 1% of Co and Lo, which is often called the 50% rule. In our loop Ci is {x['rc'] * 100:.1f}% of Co but Li is only {x['rl'] * 100:.2f}% of Lo, so the condition is not met. A transmitter with Li = 50 µH would push Li to {x2['rl'] * 100:.2f}% of Lo; if its barrier's drawing then halved Co to {E['Co'] / 2 * 1e9:g} nF, the same {E['ln']:g} m cable would leave {half['dC'] * 1e9:+g} nF and the loop would fail, with the reach falling to {half['lc']:.0f} m. The calculator shows both percentages so you can see at once whether the drawing needs checking.

## What to record in the loop file

- The certificate numbers of the barrier and every field device, and the gas group the Co and Lo values belong to.
- The five values on each side and the margins, as in the table above.
- The cable type with its pF/m and µH/m, stating whether they are data sheet or worst case values, and the routed length rather than the drawing length.
- The Ci and Li percentages and, if both exceed 1%, the reduced Co and Lo from the control drawing.
- For background on why the energy limit works, see [explosion proof versus intrinsically safe instruments](ib:explosion-proof-vs-intrinsically-safe-instruments).
''')

print(len(DONE), 'pages:', ' '.join(DONE))
