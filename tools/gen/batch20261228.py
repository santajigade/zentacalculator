"""Batch daily/2026-12-28 (goes live 2026-12-28 at 07:30 IST): 2 calculators.
Restriction orifice gas flow (choked and subcritical, engineering) and the hazardous area temperature class check
(gas T class plus the dust surface temperature limit, electrical).
Every table, figure and worked example is computed here from the calculator defaults.
Shapes: data led, opening on a computed table of critical pressure ratios, then the worked case, the equations,
a figure with a bore table, ending on common mistakes (restriction orifice); Q and A with question headings,
the class table first, a dust section, ending on a decision table (temperature class).

Sources opened in this run:
- Wikipedia, Choked flow: table of heat capacity ratios and minimum Pu/Pd for choked flow (dry air 1.400, 1.893;
  nitrogen 1.404, 1.895; helium 1.660, 2.049; hydrogen 1.410, 1.899; methane 1.307, 1.837; propane 1.131, 1.729;
  butane 1.096, 1.708; ammonia 1.310, 1.838; carbon dioxide 1.30, 1.83); choked mass flow "independent of the
  downstream pressure"; "can still be increased if the upstream pressure is increased"; Cunningham (1951): choked flow
  does not occur across a standard thin square-edged orifice, flow keeps rising as downstream pressure falls.
- Eng-Tips FAQ 1201 (M. Beychok): choked gas flow variables, C "about 0.72", Z = 1 for an ideal gas, critical ratio
  [(k + 1)/2]^(k/(k - 1)) "ranges from about 1.7 to about 1.9" for k 1.09 to 1.41.
- Phoenix Contact, explosion protection: T1 450, T2 300, T3 200, T4 135, T5 100, T6 85 degC, with examples (T1 carbon
  monoxide, methane, hydrogen; T2 acetylene, butane, ethylene; T3 gasoline, hydrogen sulfide, cyclohexane; T4
  acetaldehyde, diethyl ether; T6 carbon disulfide); "lower than the ignition temperature"; T6 usable for all gases;
  dusts have no T class, Group III equipment is marked with a maximum surface temperature.
- Beckhoff, explosion protection catalogue: same T1 to T6 values.
- Cortem Group (2026-02-23), dust equipment selection: Tmax = min(2/3 TCL; TL - 75 K), TL for a layer not exceeding
  5 mm, the lower value is used, equipment maximum surface temperature lower than Tmax; thicker layers need the
  standard's more stringent method.
- HSA Ireland, ATEX guidance on powders and dusts: MIT definition (hot surface igniting a dust cloud), layer test
  usually 5 mm.
"""
import sys, math, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from page import page
from ib import intro as _intro
from svgchart import line_chart
D = '2026-12-28'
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


# ---------------------------------------------------------------- restriction orifice
RU = 8.314462618


def rcrit(k):
    return (2 / (k + 1)) ** (k / (k - 1))


def ro(d_mm, p1_bar, p2_bar, T_C, M, k, Z, C):
    d, p1, p2, T = d_mm / 1000, p1_bar * 1e5, p2_bar * 1e5, T_C + 273.15
    A = math.pi / 4 * d * d
    rho = p1 * M / 1000 / (Z * RU * T)
    rc = rcrit(k)
    r = p2 / p1
    re_ = max(r, rc)
    m = C * A * math.sqrt(2 * rho * p1 * k / (k - 1) * (re_ ** (2 / k) - re_ ** ((k + 1) / k)))
    mc = C * A * math.sqrt(k * rho * p1 * (2 / (k + 1)) ** ((k + 1) / (k - 1)))
    return dict(A=A, rho=rho, rc=rc, r=r, m=m, mc=mc, chk=1 if r < rc else 0, p2c=rc * p1_bar)


RD, RP1, RP2, RT, RM, RK, RZ, RC = 5.0, 10.0, 1.5, 20.0, 28.013, 1.404, 1.0, 0.72
o = ro(RD, RP1, RP2, RT, RM, RK, RZ, RC)
print('ro', o, o['m'] * 3600)
assert o['chk'] == 1 and abs(o['m'] - o['mc']) < 1e-12

GASES = [('Dry air', 1.400, 1.893), ('Nitrogen', 1.404, 1.895), ('Hydrogen', 1.410, 1.899), ('Carbon monoxide', 1.404, 1.895),
         ('Methane', 1.307, 1.837), ('Ammonia', 1.310, 1.838), ('Carbon dioxide', 1.30, 1.83), ('Helium', 1.660, 2.049),
         ('Propane', 1.131, 1.729), ('Butane', 1.096, 1.708)]
rows_gas = ''
for g, k, wp in GASES:
    rc = rcrit(k)
    assert abs(1 / rc - wp) < 0.003, (g, 1 / rc, wp)
    rows_gas += f'| {g} | {k:.3f} | {rc:.3f} | {1 / rc:.3f} | {RP1 * rc:.2f} bar a |\n'
rc_lo, rc_hi = rcrit(1.660), rcrit(1.096)

# example steps
A_mm2 = o['A'] * 1e6
coef = (2 / (RK + 1)) ** ((RK + 1) / (RK - 1))

# bore table at the example conditions, choked
BORES = [1, 2, 3, 5, 8, 10, 15]
rho_n = 101325 * RM / 1000 / (RU * 273.15)
rows_bore = ''.join(f"| {b:g} mm | {math.pi / 4 * b * b:.2f} mm² | {ro(b, RP1, RP2, RT, RM, RK, RZ, RC)['m'] * 3600:.1f} kg/h | {ro(b, RP1, RP2, RT, RM, RK, RZ, RC)['m'] * 3600 / rho_n:.1f} Nm³/h |\n" for b in BORES)
ratio_10_5 = (10 / 5) ** 2

# what if upstream pressure is lower, flow scales
o20 = ro(RD, 20.0, RP2, RT, RM, RK, RZ, RC)
o_sub = ro(RD, RP1, 7.0, RT, RM, RK, RZ, RC)
print('sub', o_sub)
o_hot = ro(RD, RP1, RP2, 120.0, RM, RK, RZ, RC)
o_ch4 = ro(RD, RP1, RP2, RT, 16.043, 1.307, RZ, RC)

# figure: mass flow against downstream pressure for three upstream pressures
xs = [i * 0.1 for i in range(0, 201)]
ser = []
for p1 in (5.0, 10.0, 15.0):
    ser.append((f'p1 = {p1:g} bar a', [(x, ro(RD, p1, x, RT, RM, RK, RZ, RC)['m'] * 3600) for x in xs if x <= p1]))
assert abs(dict(ser[1][1])[xs[15]] - o['m'] * 3600) < 1e-9
line_chart('restriction-orifice-flow-vs-downstream-pressure',
           'Gas flow through a 5 mm orifice stops rising once the flow chokes',
           'Downstream pressure p2 (bar absolute)', 'Nitrogen mass flow (kg/h)',
           ser,
           xticks=[0, 2, 4, 6, 8, 10, 12, 14, 15], yticks=[0, 40, 80, 120, 160, 200], xlim=(0, 15), ylim=(0, 200),
           notes=[('point', RP2, o['m'] * 3600, f"Example {o['m'] * 3600:.1f} kg/h"), ('vline', o['p2c'], f"Choking starts at {o['p2c']:.2f} bar a (p1 = 10)")],
           legend_xy=(90, 296))

P('engineering', 'restriction-orifice-calculator', f'''
title: Restriction Orifice Calculator for Gas Flow (Choked and Subcritical)
description: Find gas mass flow through a restriction orifice from bore, upstream and downstream pressure, temperature and gas data, and see whether the flow is choked.
category: engineering
{intro("A restriction orifice is a plate with a small hole that limits how much gas can pass, on a purge line, a vent or a bypass. This restriction orifice calculator works out the mass flow through the bore, checks whether the flow is choked and gives the downstream pressure at which choking starts.",
       "Process and instrument engineers use it to set a nitrogen purge rate, check what a depressuring line can pass, or see how much a change in line pressure moves the flow.", 'restriction orifice calculator')}
keywords: [restriction orifice calculator, restriction orifice sizing, choked flow orifice calculator, gas flow through orifice calculator, critical flow orifice, orifice gas flow rate, purge orifice flow calculator]
published: {D}
updated: {D}
variables:
  - {{ id: d, label: Orifice bore diameter, family: length, unit: mm, imperialUnit: in, default: {RD:g}, min: 0 }}
  - {{ id: p1, label: Upstream pressure (absolute), family: pressure, unit: bar, imperialUnit: psi, default: {RP1:g}, min: 0, help: 'Absolute pressure. Add atmospheric pressure to a gauge reading.' }}
  - {{ id: p2, label: Downstream pressure (absolute), family: pressure, unit: bar, imperialUnit: psi, default: {RP2:g}, min: 0 }}
  - {{ id: T, label: Upstream gas temperature, family: temperature, unit: C, imperialUnit: F, default: {RT:g} }}
  - {{ id: M, label: Molar mass of the gas (g/mol), default: {RM:g}, min: 0, help: 'Nitrogen 28.013, air 28.96, methane 16.04, hydrogen 2.016.' }}
  - {{ id: k, label: Heat capacity ratio κ = cp ÷ cv, default: {RK:g}, min: 1.001 }}
  - {{ id: Z, label: Compressibility factor Z, default: {RZ:g}, min: 0, help: 'Use 1 for an ideal gas at low pressure.' }}
  - {{ id: C, label: Discharge coefficient, default: {RC:g}, min: 0 }}
  - {{ id: rc, label: Critical pressure ratio p2 ÷ p1, decimals: 4 }}
  - {{ id: p2c, label: Downstream pressure at which choking starts, family: pressure, unit: bar, imperialUnit: psi, decimals: 3 }}
  - {{ id: chk, label: Flow choked? (1 = yes, 0 = no), decimals: 0 }}
  - {{ id: rho, label: Upstream gas density, family: density, unit: kgm3, decimals: 3 }}
  - {{ id: m, label: Mass flow rate, family: massflow, unit: kgh, imperialUnit: lbh, decimals: 2 }}
  - {{ id: mc, label: Choked (maximum) mass flow at this upstream state, family: massflow, unit: kgh, imperialUnit: lbh, decimals: 2 }}
equations:
  - rc = (2 / (k + 1))^(k / (k - 1))
  - p2c = rc * p1
  - chk = step(rc - p2 / p1)
  - rho = p1 * M / 1000 / (Z * 8.314462618 * T)
  - m = C * pi / 4 * d^2 * sqrt(2 * rho * p1 * k / (k - 1) * (max(p2 / p1, rc)^(2 / k) - max(p2 / p1, rc)^((k + 1) / k)))
  - mc = C * pi / 4 * d^2 * sqrt(k * rho * p1 * (2 / (k + 1))^((k + 1) / (k - 1)))
chart: {{ x: p2, y: m, from: 0, to: 10 }}
faq:
  - q: Can I size the bore for a flow I want?
    a: "Yes. Enter a trial bore, read the mass flow and scale: in choked flow the mass flow is proportional to the bore area, so the new bore is the old bore times the square root of wanted flow over calculated flow. Check the result again because a different bore does not change the choking test."
  - q: Does the gauge on the downstream side matter in choked flow?
    a: "For an ideal nozzle no, the flow is fixed by upstream conditions. A thin plate keeps passing a little more gas as the downstream pressure falls, so treat the choked value as an estimate and keep margin."
related: [engineering/orifice-flow, engineering/orifice-expansibility-factor-calculator, engineering/gas-control-valve-sizing-calculator, engineering/relief-valve-sizing-calculator, chemistry/gas-density, physics/ideal-gas-law]
''', f'''
## Critical pressure ratio for common gases

Everything about a gas restriction orifice turns on one number: the ratio of downstream to upstream absolute pressure at which the gas reaches sonic speed in the bore. Below that ratio the flow is choked and lowering the downstream pressure further does not push more gas through an ideal nozzle. The ratio depends only on the heat capacity ratio κ. The κ values below are those listed in the Wikipedia article on choked flow, and the last two columns are computed here; the Pu ÷ Pd figures match the article's table:

| Gas | κ | Critical p2 ÷ p1 | Minimum p1 ÷ p2 to choke | Choking limit for p1 = {RP1:g} bar a |
|---|---|---|---|---|
{rows_gas}
Across these gases the critical ratio runs from {rc_lo:.3f} (helium) to {rc_hi:.3f} (butane). The quick rule follows from it: if the upstream absolute pressure is roughly twice the downstream pressure or more, the flow is choked. An Eng-Tips FAQ by Milton Beychok puts the needed pressure ratio at about 1.7 to 1.9 for κ from about 1.09 to 1.41.

## A nitrogen purge at {RP1:g} bar a into a {RP2:g} bar a header

A {RD:g} mm orifice feeds nitrogen at {RP1:g} bar absolute and {RT:g} °C into a header held at {RP2:g} bar absolute. Take M = {RM:g} g/mol, κ = {RK:g}, Z = {RZ:g} and C = {RC:g}, the "about 0.72" that the Eng-Tips FAQ gives for its choked flow equation.

1. Critical ratio: (2 ÷ {RK + 1:.3f})<sup>{RK:g}/{RK - 1:.3f}</sup> = **{o['rc']:.4f}**, so choking starts below p2 = {o['rc']:.4f} × {RP1:g} = **{o['p2c']:.3f} bar a**
2. Actual ratio {RP2:g} ÷ {RP1:g} = {o['r']:.2f}, which is below the critical ratio, so the flow is **choked**
3. Upstream density: ρ = p M ÷ (Z R T) = {RP1 * 1e5:.0f} × {RM / 1000:.6f} ÷ (8.3145 × {RT + 273.15:.2f}) = **{o['rho']:.3f} kg/m³**
4. Bore area: π ÷ 4 × {RD / 1000:g}² = {A_mm2:.3f} mm²
5. Mass flow: {RC:g} × {o['A']:.4e} × √({RK:g} × {o['rho']:.3f} × {RP1 * 1e5:.0f} × {coef:.5f}) = {o['m']:.5f} kg/s = **{o['m'] * 3600:.1f} kg/h**

Doubling the upstream pressure to 20 bar a doubles the density as well, so the choked flow becomes {o20['m'] * 3600:.1f} kg/h, exactly twice. Heating the nitrogen to 120 °C lowers it to {o_hot['m'] * 3600:.1f} kg/h, and the same plate on methane at the same pressures passes {o_ch4['m'] * 3600:.1f} kg/h.

## Two equations and the switch between them

For a perfect gas through a nozzle the critical ratio and the choked mass flow are:

<p class="formula">r<sub>c</sub> = (2 ÷ (κ + 1))<sup>κ/(κ − 1)</sup> &nbsp;&nbsp; ṁ<sub>choked</sub> = C A √(κ ρ<sub>1</sub> p<sub>1</sub> (2 ÷ (κ + 1))<sup>(κ + 1)/(κ − 1)</sup>)</p>

Above the critical ratio the calculator uses the subcritical isentropic form:

<p class="formula">ṁ = C A √(2 ρ<sub>1</sub> p<sub>1</sub> κ ÷ (κ − 1) × [r<sup>2/κ</sup> − r<sup>(κ + 1)/κ</sup>]), &nbsp; r = p<sub>2</sub> ÷ p<sub>1</sub></p>

with ρ<sub>1</sub> = p<sub>1</sub> M ÷ (Z R T<sub>1</sub>). At r = r<sub>c</sub> both expressions give the same flow, so the calculator simply evaluates the second one with r never allowed to fall below r<sub>c</sub>. Wikipedia sums up the choked case: the mass flow "depends only on the temperature and pressure and hence the density of the gas on the upstream side", and it can still be raised by raising the upstream pressure.

## How the flow responds to the downstream pressure

![Line chart of nitrogen mass flow through a 5 mm orifice against downstream pressure from 0 to 15 bar absolute, for upstream pressures of 5, 10 and 15 bar absolute; each curve is flat at low downstream pressure and falls to zero as the downstream pressure reaches the upstream pressure, with the 10 bar curve flat below {o['p2c']:.2f} bar a and the example marked at {o['m'] * 3600:.1f} kg/h](/charts/restriction-orifice-flow-vs-downstream-pressure.svg)

Each curve is flat on the left: in that region the header pressure can swing and the purge rate holds. Only when the downstream pressure climbs past about half the upstream pressure does the flow start to fall, for example to {o_sub['m'] * 3600:.1f} kg/h at 7 bar a for the 10 bar a case. That flat region is why restriction orifices are popular for purges and bleeds. In the choked region flow scales with bore area, so at {RP1:g} bar a and {RT:g} °C a single plate covers a wide range:

| Bore | Area | Nitrogen flow | Normal flow (0 °C, 1.01325 bar) |
|---|---|---|---|
{rows_bore}
Going from 5 mm to 10 mm multiplies the area, and the flow, by {ratio_10_5:g}.

## Mistakes that make a restriction orifice pass the wrong flow

- **Gauge pressures in the ratio.** The choking test needs absolute pressures. 1 bar g into atmosphere is 2.01 ÷ 1.01, just past the nitrogen threshold, while the gauge numbers would suggest an infinite ratio.
- **Treating a thin plate as an ideal nozzle.** Wikipedia notes that Cunningham (1951) found choked flow does not truly occur across a standard thin square-edged orifice; the flow keeps creeping up as the downstream pressure falls. Use a measured or supplier discharge coefficient when the number matters.
- **Forgetting Z at high pressure.** At high pressure many gases depart from Z = 1, and the density, hence the flow, moves with it.
- **Ignoring what sits downstream.** A plate that chokes creates noise and a cold jet, and the piping around it deserves the same thought as the bore; see the notes on [restriction orifice and blowdown valve spacing](ib:restriction-orifice-blowdown-valve-spacing).
''')

# ---------------------------------------------------------------- temperature class
LIM = [450, 300, 200, 135, 100, 85]
EX = {1: 'Carbon monoxide, methane, hydrogen', 2: 'Acetylene, butane, ethylene', 3: 'Gasoline, hydrogen sulfide, cyclohexane',
      4: 'Acetaldehyde, diethyl ether', 5: 'None listed', 6: 'Carbon disulfide'}


def step(x):
    return 1 if x > 1e-9 else 0


def tclass(ait):
    """Required T number for a gas autoignition temperature in degC (7 = none)."""
    return 1 + sum(step(L - ait + 1e-6) for L in LIM)


def tlim(n):
    return 450 - 150 * step(n - 1.5) - 100 * step(n - 2.5) - 65 * step(n - 3.5) - 35 * step(n - 4.5) - 15 * step(n - 5.5)


def eqclass(ts):
    return sum(step(L - ts + 1e-6) for L in LIM)


def dust(tcl, tl):
    return min(2 / 3 * tcl, tl - 75)


TA, TS, TCL, TL = 230.0, 160.0, 400.0, 300.0
n = tclass(TA)
lim = tlim(n)
mq = eqclass(TS)
gm = TA - TS
tmax = dust(TCL, TL)
dm = tmax - TS
print('tclass', n, lim, mq, gm, tmax, dm)
assert n == 3 and lim == 200 and mq == 3 and abs(tmax - 225) < 1e-9
for L in LIM:
    assert tlim(tclass(L + 1)) == L and tclass(L) == LIM.index(L) + 2

rows_cls = ''
for i, L in enumerate(LIM):
    hi = LIM[i - 1] if i else None
    rng = f'above {L}' + (f' up to {hi}' if hi else '')
    rows_cls += f'| T{i + 1} | {L} °C | {rng} °C | {EX[i + 1]} |\n'

# dust grid: Tmax for cloud and layer combinations
CL = [300, 400, 500, 600]
LY = [200, 250, 300, 400]
rows_dust = ''.join('| ' + f'{c} °C' + ' | ' + ' | '.join(f'{dust(c, l):.0f}' + (' (layer)' if l - 75 < 2 / 3 * c else ' (cloud)') for l in LY) + ' |\n' for c in CL)
switch = 1.5 * (TL - 75)

# decision table cases
CASES = [(230, 160, 400, 300), (230, 210, 400, 300), (500, 280, 600, 450), (90, 80, 300, 200)]
rows_dec = ''
for a, s, c, l in CASES:
    nn = tclass(a)
    g_ok = 'pass' if s < a and eqclass(s) >= nn else 'fail'
    tm = dust(c, l)
    rows_dec += f"| {a:g} | {s:g} | T{nn} ({tlim(nn):g} °C) | T{eqclass(s)} | {g_ok} | {tm:.0f} | {'pass' if s < tm else 'fail'} |\n"
assert rows_dec.split('\n')[0].count('pass') == 2

# figure 1: staircase of the hottest permitted class limit against ignition temperature
pts = []
xs = [80 + i for i in range(0, 521)]
prev = None
for x in xs:
    nn = tclass(x)
    if nn > 6:
        continue
    y = tlim(nn)
    if prev is not None and y != prev:
        pts.append((x, prev))
    pts.append((x, y))
    prev = y
ser1 = [('Highest class limit allowed', pts), ('Surface = ignition temperature', [(80, 80), (600, 600)])]
assert (TA, lim) in pts
line_chart('temperature-class-limit-vs-ignition-temperature',
           'The T class limit always sits below the gas ignition temperature',
           'Autoignition temperature of the gas (°C)', 'Maximum surface temperature allowed (°C)',
           ser1,
           xticks=[100, 200, 300, 400, 500, 600], yticks=[0, 100, 200, 300, 400, 500, 600], xlim=(80, 600), ylim=(0, 600),
           notes=[('point', TA, lim, f'{TA:g} °C gas needs T{n}, limit {lim:g} °C')],
           legend_xy=(90, 74))

# figure 2: dust Tmax against layer ignition temperature for three cloud ignition temperatures
lx = [150 + i * 2.5 for i in range(0, 201)]
ser2 = [(f'Cloud MIT {c} °C', [(l, dust(c, l)) for l in lx]) for c in (300, 400, 500)]
assert abs(dict(ser2[1][1])[300.0] - tmax) < 1e-9
line_chart('dust-maximum-surface-temperature',
           'For dust, the layer rule or the two-thirds cloud rule sets the limit',
           'Layer ignition temperature, 5 mm layer (°C)', 'Maximum surface temperature allowed (°C)',
           ser2,
           xticks=[150, 200, 250, 300, 350, 400, 450, 500, 550, 600, 650], yticks=[0, 100, 200, 300, 400], xlim=(150, 650), ylim=(0, 400),
           notes=[('point', TL, tmax, ''), ('text', 290, 240, f'Example {tmax:.0f} °C')],
           legend_xy=(460, 260))

P('electrical', 'temperature-class-calculator', f'''
title: Temperature Class Calculator for Hazardous Areas (T1 to T6)
description: Find the T class a gas needs from its ignition temperature, check equipment surface temperature, and get the dust limit from cloud and layer ignition data.
category: electrical
{intro("Equipment in a hazardous area must never get hot enough to ignite the gas or dust around it. This temperature class calculator turns an ignition temperature into the required T class, checks a maximum surface temperature against it, and applies the dust limit, with the background in this guide to [temperature classes in hazardous areas](ib:temperature-classes-in-hazardous-areas).",
       "Electrical, instrument and safety engineers use it when selecting motors, lights and transmitters, reviewing an equipment register, or checking dusty areas.", 'temperature class calculator')}
keywords: [temperature class calculator, t class hazardous area, t1 t2 t3 t4 t5 t6 temperature class, autoignition temperature t class, atex temperature class, dust maximum surface temperature, gas group temperature class check]
published: {D}
updated: {D}
variables:
  - {{ id: Ta, label: Autoignition temperature of the gas, family: temperature, unit: C, imperialUnit: F, default: {TA:g} }}
  - {{ id: Ts, label: Maximum surface temperature of the equipment, family: temperature, unit: C, imperialUnit: F, default: {TS:g}, help: 'From the marking or certificate. For a T marking use its limit, for example 200 °C for T3.' }}
  - {{ id: Tcl, label: Dust cloud minimum ignition temperature, family: temperature, unit: C, imperialUnit: F, default: {TCL:g} }}
  - {{ id: Tl, label: Dust layer ignition temperature (5 mm layer), family: temperature, unit: C, imperialUnit: F, default: {TL:g} }}
  - {{ id: n, label: Required T class for the gas (7 means none is low enough), decimals: 0 }}
  - {{ id: Tlim, label: Surface temperature limit of that class, family: temperature, unit: C, imperialUnit: F, decimals: 0 }}
  - {{ id: me, label: T class the equipment surface temperature fits (0 means none), decimals: 0 }}
  - {{ id: gm, label: Gas margin (ignition minus surface temperature), family: tempdiff, unit: K, imperialUnit: F, decimals: 1 }}
  - {{ id: Tmax, label: Dust limit min(2/3 cloud MIT; layer ignition minus 75 K), family: temperature, unit: C, imperialUnit: F, decimals: 1 }}
  - {{ id: dm, label: Dust margin (dust limit minus surface temperature), family: tempdiff, unit: K, imperialUnit: F, decimals: 1 }}
equations:
  - n = 1 + step(450 - (Ta - 273.15) + 1e-6) + step(300 - (Ta - 273.15) + 1e-6) + step(200 - (Ta - 273.15) + 1e-6) + step(135 - (Ta - 273.15) + 1e-6) + step(100 - (Ta - 273.15) + 1e-6) + step(85 - (Ta - 273.15) + 1e-6)
  - Tlim = 273.15 + 450 - 150 * step(n - 1.5) - 100 * step(n - 2.5) - 65 * step(n - 3.5) - 35 * step(n - 4.5) - 15 * step(n - 5.5)
  - me = step(450 - (Ts - 273.15) + 1e-6) + step(300 - (Ts - 273.15) + 1e-6) + step(200 - (Ts - 273.15) + 1e-6) + step(135 - (Ts - 273.15) + 1e-6) + step(100 - (Ts - 273.15) + 1e-6) + step(85 - (Ts - 273.15) + 1e-6)
  - gm = Ta - Ts
  - Tmax = 273.15 + min(2 / 3 * (Tcl - 273.15), Tl - 273.15 - 75)
  - dm = Tmax - Ts
chart: {{ x: Ta, y: Tlim, from: 90, to: 600 }}
faq:
  - q: Where do I find the ignition temperature of a gas or dust?
    a: "From the safety data sheet or a recognised database. The HSA guidance on dusts points to the GESTIS-STAUB-EX database and NFPA 652 for dust data, and laboratory tests can give values for your own material."
  - q: What if the dust layer is thicker than 5 mm?
    a: "The layer rule in this calculator is only for layers up to 5 mm. Cortem notes that the standard gives a more stringent method for thicker layers, so a thicker layer needs that assessment or a lower limit."
related: [engineering/intrinsic-safety-entity-parameter-calculator, electrical/arc-flash-incident-energy-calculator, electronics/heat-sink, conversion/temperature-converter, electrical/rolling-sphere]
''', f'''
## What does each temperature class allow?

A T class is a promise about the hottest surface of the equipment, inside or out, that can touch the atmosphere. Phoenix Contact and Beckhoff list the same six limits, and Phoenix gives example gases for each:

| Class | Maximum surface temperature | Gas ignition temperature it covers | Examples given by Phoenix Contact |
|---|---|---|---|
{rows_cls}
Phoenix states the rule plainly: a device may only be used if the temperature of its class is lower than the ignition temperature of the gas, which is why T6 equipment can be used with every gas. The class numbers count down in temperature, so a higher number is the safer, more restrictive marking.

## Which class does a gas with a {TA:g} °C ignition temperature need?

The calculator walks down the six limits and stops at the first one strictly below the ignition temperature. For {TA:g} °C: 450 and 300 are too hot, 200 is below, so the gas needs **T{n}**, limit **{lim:g} °C**. In equation form, with t<sub>ign</sub> in °C:

<p class="formula">T number = 1 + count of limits {{450, 300, 200, 135, 100, 85}} that are ≥ t<sub>ign</sub></p>

The equipment side runs the other way. A device with a certified maximum surface temperature of {TS:g} °C stays under the 450, 300 and 200 °C limits, so it fits **T{mq}**. Since T{mq} is at least T{n}, the device passes, with a gas margin of {TA:g} − {TS:g} = **{gm:g} K**.

![Staircase chart of the highest permitted temperature class limit against gas autoignition temperature from 80 to 600 °C, flat at 85, 100, 135, 200, 300 and 450 °C with steps just after each limit, always below a dashed diagonal where surface temperature equals ignition temperature; the 230 °C example is marked at 200 °C](/charts/temperature-class-limit-vs-ignition-temperature.svg)

The staircase shows how much headroom the classes throw away. A gas igniting at 299 °C still lands on the 200 °C step, almost 100 K below its own ignition point, while one at 301 °C jumps to 300 °C. When equipment just misses a class, the actual certified surface temperature compared with the gas is the number worth asking for. Gases igniting at 85 °C or below fall off the bottom of the chart; the calculator shows 7, meaning no class is low enough.

## Why is there no T class for dust?

Phoenix notes that for dusts no distinction is made between T1 to T6; Group III equipment is marked with its maximum surface temperature instead, and deposits must be taken into account. Dust has two ignition temperatures, one for a cloud and one for a layer lying on a hot surface, and the Cortem guide gives the limit as the lower of the two:

<p class="formula">T<sub>max</sub> = min( ⅔ × T<sub>cloud</sub> ; T<sub>layer, 5 mm</sub> − 75 K )</p>

The equipment's maximum surface temperature must be lower than T<sub>max</sub>. For an example dust with a cloud ignition temperature of {TCL:g} °C and a 5 mm layer ignition temperature of {TL:g} °C: two thirds of {TCL:g} is {2 / 3 * TCL:.1f} °C, the layer gives {TL:g} − 75 = {TL - 75:g} °C, so **T<sub>max</sub> = {tmax:g} °C** and the {TS:g} °C device has **{dm:g} K** to spare. The grid below shows which rule governs for other combinations (values in °C):

| Cloud MIT | Layer 200 °C | Layer 250 °C | Layer 300 °C | Layer 400 °C |
|---|---|---|---|---|
{rows_dust}
![Line chart of dust maximum surface temperature against 5 mm layer ignition temperature for cloud ignition temperatures of 300, 400 and 500 °C; each line rises with slope one and then flattens at two thirds of its cloud temperature, with the example marked at 225 °C](/charts/dust-maximum-surface-temperature.svg)

Each line climbs while the layer rule governs and goes flat once the two-thirds cloud rule takes over. For the 400 °C cloud the switch is at a layer temperature of {switch:g} °C; any dust whose layer ignites lower than that is limited by its layer. The layer rule holds only up to 5 mm; thicker deposits need the more stringent method in the standard.

## How should the result be read?

| Gas ignition (°C) | Surface temperature (°C) | Gas needs | Equipment fits | Gas check | Dust limit (°C) | Dust check |
|---|---|---|---|---|---|---|
{rows_dec}
- **Both checks pass:** record the class, the margins and the source of each ignition temperature.
- **Gas check fails:** look for equipment with a lower certified surface temperature or a higher T number; the class is not something to negotiate.
- **Dust check fails:** reduce the surface temperature, keep layers below 5 mm by housekeeping, or get a lower rated device.
- **Area classification first:** the T class sits alongside the zone and gas group; see [hazardous area classification by zone](ib:hazardous-area-classification-zone).
''')

print(len(DONE), 'pages:', ' '.join(DONE))
