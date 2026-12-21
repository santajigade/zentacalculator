"""Batch daily/2026-12-21 (goes live 2026-12-21 at 07:30 IST): 2 calculators.
Engineering (gas control valve sizing, IEC 60534-2-1 compressible flow: Kv, Cv, choke point) and
statistics (Pearson and Spearman correlation coefficient from pasted x, y pairs, with t, p-value and fitted line).
Every table, figure and worked example is computed here from the calculator defaults.
Shapes: deep analysis built around the choke point, ending on a checklist (gas valve);
Q and A ending on a decision table (correlation).

Sources opened in this run:
- IS/IEC 60534-2-1:1998 (law.resource.org copy): Y from 1.0 down to 0.667 at x = Fg xT; x used in the equation never above
  Fg xT; xT based on air with k = 1.40; N9 for Kv, kPa: 24.6 (0 C) and 26.0 (15 C), standard cubic metre at 1013.25 mbar and
  273 K or 288 K; Table 2 typical xT (contoured globe 0.72 open, 0.55 close; swing-through butterfly 70 deg 0.35;
  eccentric spherical plug 0.60 open; segmented ball 0.30); equations valid for xT up to 0.84; Example 3 (CO2):
  C = 62.7 before fittings, 72.2 with reducers.
- Fisher Catalog 12 Section 2 (Emerson): Y = 1 - x/(3 Fk xT), Fk = k/1.4, Kv = 0.865 Cv, typical natural gas M = 17.38,
  k = 1.31 in the V250 sample problem whose choked Cv is 1515 (reproduced below).
- ISA (J. F. Monsen, 2022), gas compressibility factor: Z = 1.0 usually but not always sufficient; CO2 example with
  Z = 0.70 where Z = 1 gives a Cv about 20% too high.
- OpenStax Introductory Statistics 12.4: t = r sqrt(n-2)/sqrt(1-r^2), df = n - 2, assumptions, r = 0.6631 with n = 11 gives
  p = 0.026, critical value 0.602 for df = 9.
- Wolfram MathWorld, Anscombe's Quartet: mean x 9, variance 11, mean y 7.50, r from 0.81624 to 0.81652, line y = 3 + 0.5x.
  Data pairs from the R datasets copy (pydataset package) and checked against those figures.
- Akoglu 2018, Turk J Emerg Med 18(3):91-93 (PMC6107969): three naming schemes for the strength of r; ranks for
  data with extreme values; correlation does not imply causation.
"""
import sys, math, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from page import page
from ib import intro as _intro
from svgchart import line_chart, scatter_panels
D = '2026-12-21'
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


# ---------------------------------------------------------------- gas control valve sizing
def gv(Q, p1, p2, T, M, k, Z, xT, N9=26.0):
    """Q in m3/h at reference, p in bar absolute, T in K."""
    xc = k / 1.4 * xT
    x = (p1 - p2) / p1
    xe = min(x, xc)
    Y = 1 - xe / (3 * xc)
    Kv = Q / (N9 * p1 * 100 * Y) * math.sqrt(M * T * Z / xe)
    return dict(xc=xc, x=x, xe=xe, Y=Y, Kv=Kv, Cv=1.156 * Kv, pc=p1 * (1 - xc), choked=x >= xc, Fg=k / 1.4)


# published examples
ex3 = gv(3800, 6.8, 3.1, 433, 44.01, 1.30, 0.988, 0.60, 24.6)
assert abs(ex3['Kv'] - 62.7) < 0.1, ex3
fis = gv(6e6 * 0.028316846592, 214.7 * 0.06894757, 64.7 * 0.06894757, 520 / 1.8, 17.38, 1.31, 1, 0.137)
assert fis['choked'] and abs(fis['Cv'] - 1515) < 5, fis
gQ, gp1, gp2, gT, gM, gk, gZ, gxT, gR = 5000.0, 11.0, 8.0, 298.15, 17.38, 1.31, 1.0, 0.72, 45.0
A = dict(p1=gp1, T=gT, M=gM, k=gk, Z=gZ)
G = gv(gQ, p2=gp2, xT=gxT, **A)
share = G['Cv'] / gR
G3 = gv(gQ, p2=3, xT=gxT, **A)
Gb3 = gv(gQ, p2=3, xT=0.35, **A)
Gb8 = gv(gQ, p2=gp2, xT=0.35, **A)
assert not G['choked'] and G3['choked'] and Gb3['choked']
print('gas', G)
flow = lambda p2, xT: gQ * G['Kv'] / gv(gQ, p2=p2, xT=xT, **A)['Kv']      # flow through the same Kv
assert abs(flow(gp2, gxT) - gQ) < 1e-9
kgh = gQ * gM / 23.645

types = [('Globe, contoured plug, flow to open', 0.72), ('Eccentric spherical plug, flow to open', 0.60),
         ('Globe, contoured plug, flow to close', 0.55), ('Butterfly, swing-through, 70° open', 0.35),
         ('Segmented ball', 0.30)]
tabx = ''
for nm, xt in types:
    a, b = gv(gQ, p2=8, xT=xt, **A), gv(gQ, p2=2, xT=xt, **A)
    assert b['choked']
    tabx += f"| {nm} | {xt:.2f} | {a['pc']:.2f} bar | {a['Kv']:.1f} / {a['Cv']:.1f} | {b['Kv']:.1f} / {b['Cv']:.1f} |\n"

ps = [i * 0.05 for i in range(0, 220)]
line_chart('gas-control-valve-flow-vs-outlet-pressure',
           f"Flow through a Kv {G['Kv']:.1f} valve stops rising once the gas chokes",
           'Outlet pressure p2 (bar absolute), inlet held at 11 bar', 'Natural gas flow (m³/h at 15 °C)',
           [(f'{lab}, xT = {xt:g}', [(p, flow(p, xt)) for p in ps] + [(11, 0)]) for lab, xt in
            (('Globe, flow to open', 0.72), ('Globe, flow to close', 0.55), ('Butterfly at 70°', 0.35))],
           xticks=list(range(0, 12)), yticks=[0, 1000, 2000, 3000, 4000, 5000, 6000, 7000], xlim=(0, 11), ylim=(0, 7000),
           notes=[('point', gp2, gQ, f'{gQ:,.0f} m³/h at 8 bar')], legend_xy=(90, 270))
fmax = {xt: flow(0, xt) for xt in (0.72, 0.55, 0.35)}
assert max(fmax.values()) < 7000

# slips
gauge = gv(gQ, p1=gp1 - 1.01325, p2=gp2 - 1.01325, T=gT, M=gM, k=gk, Z=gZ, xT=gxT)
noY = G['Kv'] * G['Y']
ref0 = gv(gQ, p2=gp2, xT=gxT, N9=24.6, **A)
Mair = gv(gQ, p1=gp1, p2=gp2, T=gT, M=28.96, k=gk, Z=gZ, xT=gxT)
nocap_x = 1 - 3 / gp1
nocap = gQ / (26 * gp1 * 100 * (1 - nocap_x / (3 * Gb3['xc']))) * math.sqrt(gM * gT / nocap_x)
pct = lambda a, b: f'{(a / b - 1) * 100:+.1f}%'
slips = [('Gauge pressures typed as absolute', f'{gauge["Kv"]:.1f}', pct(gauge['Kv'], G['Kv'])),
         ('Expansion factor Y left out', f'{noY:.1f}', pct(noY, G['Kv'])),
         ('Flow is really Nm³/h (0 °C) but entered as 15 °C', f"{G['Kv']:.1f} instead of {ref0['Kv']:.1f}", pct(G['Kv'], ref0['Kv'])),
         ('Molar mass of air used for natural gas', f'{Mair["Kv"]:.1f}', pct(Mair['Kv'], G['Kv']))]
tabs = ''.join(f'| {a} | {b} | {c} |\n' for a, b, c in slips)

P('engineering', 'gas-control-valve-sizing-calculator', f'''
title: Gas Control Valve Sizing Calculator (Cv and Kv)
description: Size a control valve for gas with the IEC 60534 equation. Get the required Cv and Kv, the expansion factor, the choked outlet pressure and valve loading.
category: engineering
{intro("A gas expands as it crosses a control valve, so the liquid Kv formula gives the wrong answer. This gas control valve sizing calculator uses the IEC 60534 compressible flow equation to find the required Kv and Cv, the expansion factor, and the outlet pressure at which the valve chokes.",
       "Instrument and process engineers use it to pick a trim for fuel gas, air, nitrogen or CO₂ service, and to see whether a valve already sits in [choked flow](ib:choked-flow-in-control-valves).", 'gas control valve sizing calculator')}
keywords: [gas control valve sizing calculator, gas cv calculator, control valve sizing for gas, kv calculation for gas, choked flow control valve, expansion factor y, xt pressure drop ratio, iec 60534 gas sizing]
published: {D}
updated: {D}
variables:
  - {{ id: Q, label: Gas flow at reference conditions, family: flow, unit: m3h, default: {gQ:g}, min: 0, help: 'Standard or normal volume flow, not the actual volume in the pipe. Choose the matching reference temperature below.' }}
  - id: N9
    label: Reference temperature of that flow (at 1.013 bar)
    default: 26
    options:
      - {{ label: '15 °C or 60 °F (Sm³/h, scfm)', value: 26 }}
      - {{ label: '0 °C (Nm³/h)', value: 24.6 }}
  - {{ id: p1, label: Inlet pressure (absolute), family: pressure, unit: bar, imperialUnit: psi, default: {gp1:g}, min: 0, help: 'Gauge pressure plus atmospheric pressure, about 1.013 bar or 14.7 psi at sea level.' }}
  - {{ id: p2, label: Outlet pressure (absolute), family: pressure, unit: bar, imperialUnit: psi, default: {gp2:g}, min: 0 }}
  - {{ id: T, label: Inlet gas temperature, family: temperature, unit: C, imperialUnit: F, default: 25, min: 0 }}
  - {{ id: M, label: Molar mass of the gas, suffix: g/mol, default: {gM:g}, min: 0.1, help: 'Air 28.96, nitrogen 28.01, CO₂ 44.01. For natural gas multiply the specific gravity by 28.96.' }}
  - {{ id: k, label: Specific heat ratio k (Cp/Cv), default: {gk:g}, min: 1, help: '1.40 for air and nitrogen, about 1.3 for natural gas and CO₂.' }}
  - {{ id: Z, label: Compressibility factor Z at inlet, default: {gZ:g}, min: 0.1 }}
  - {{ id: xT, label: Pressure drop ratio factor xT of the valve, default: {gxT:g}, min: 0.01, max: 1, help: 'From the valve data sheet. Typical: globe 0.72, eccentric plug 0.60, butterfly 0.35, segmented ball 0.30.' }}
  - {{ id: CvR, label: Rated Cv of the valve you are considering, default: {gR:g}, min: 0.0001 }}
  - {{ id: x, label: Pressure drop ratio x, decimals: 4 }}
  - {{ id: xc, label: Choking ratio (k ÷ 1.4) × xT, decimals: 4 }}
  - {{ id: Y, label: Expansion factor Y, decimals: 4 }}
  - {{ id: Kv, label: Required Kv, suffix: m³/h, decimals: 2 }}
  - {{ id: Cv, label: Required Cv, suffix: US gpm, decimals: 2 }}
  - {{ id: pc, label: Outlet pressure where flow chokes (absolute), family: pressure, unit: bar, imperialUnit: psi, decimals: 2 }}
  - id: ld
    label: Share of the rated Cv in use
    suffix: '%'
    decimals: 1
    bands:
      - {{ max: 85, label: 'The valve has capacity in reserve', color: '#16a34a' }}
      - {{ max: 100, label: 'Close to fully open at this flow, little margin', color: '#ca8a04' }}
      - {{ max: 1e12, label: 'Too small: the valve cannot pass this flow', color: '#dc2626' }}
  - id: st
    label: Choked (1) or not (0)
    decimals: 0
    bands:
      - {{ max: 0.5, label: 'Not choked: outlet pressure still affects flow', color: '#16a34a' }}
      - {{ max: 1, label: 'Choked: lowering the outlet pressure adds no flow', color: '#ea580c' }}
equations:
  - x = (p1 - p2) / p1
  - xc = k / 1.4 * xT
  - Y = 1 - min(x, xc) / (3 * xc)
  - Kv = Q * 3600 / (N9 * p1 / 1000 * Y) * sqrt(M * T * Z / min(x, xc))
  - Cv = 1.156 * Kv
  - pc = p1 * (1 - xc)
  - ld = Cv / CvR * 100
  - st = 1 - step(xc - x)
chart: {{ x: p2, y: Cv, from: 1, to: 10.5 }}
faq:
  - q: Can I use this calculator for steam?
    a: "Only as an approximation. The equation treats the gas as ideal apart from Z, and steam near saturation is better sized by mass flow with the real inlet density from steam tables. Use the valve maker's steam sizing for a purchase decision."
  - q: Where do I find xT for my valve?
    a: "In the manufacturer's flow coefficient table, listed against valve size, trim and opening. It changes with travel, so read it at the opening where you expect to run, then recalculate once."
related: [engineering/control-valve-kv-cv, engineering/valve-authority, engineering/gas-flow-correction, engineering/mmscfd-converter, chemistry/gas-density, engineering/cavitation-index-calculator]
''', f'''
## Past the choke point, a lower outlet pressure buys no flow

![Line chart of natural gas flow through one Kv {G['Kv']:.1f} valve against outlet pressure with the inlet at 11 bar absolute, for xT of 0.72, 0.55 and 0.35, each curve turning flat once the gas chokes](/charts/gas-control-valve-flow-vs-outlet-pressure.svg)

Read the chart from right to left. The inlet stays at 11 bar absolute while the outlet pressure falls. Flow climbs steeply at first, then each curve bends and goes flat. That flat part is choked flow: the gas has reached its limiting velocity inside the trim, and nothing downstream can pull more through.

All three curves have the same Kv. What separates them is x<sub>T</sub>, the pressure drop ratio at which the valve chokes on air. The globe valve with flow to open tops out at {fmax[0.72]:,.0f} m³/h, the butterfly at only {fmax[0.35]:,.0f} m³/h. Two valves with equal Kv are not equal on gas.

## Sizing a natural gas letdown from 11 to 8 bar

The defaults describe a gas train that needs {gQ:,.0f} m³/h (measured at 15 °C and 1.013 bar) of natural gas at 25 °C, with M = {gM:g} g/mol and k = {gk:g}, the composition Fisher uses in its sizing example. The candidate is a globe valve with a contoured plug, x<sub>T</sub> = {gxT:g} and a rated Cv of {gR:g}.

1. Pressure drop ratio: x = (11 − 8) ÷ 11 = **{G['x']:.4f}**.
2. Choking ratio: ({gk:g} ÷ 1.4) × {gxT:g} = **{G['xc']:.4f}**. Since x is smaller, the valve is not choked.
3. Expansion factor: Y = 1 − {G['x']:.4f} ÷ (3 × {G['xc']:.4f}) = **{G['Y']:.4f}**.
4. Kv = {gQ:,.0f} ÷ (26.0 × 1100 kPa × {G['Y']:.4f}) × √({gM:g} × 298.15 × 1 ÷ {G['x']:.4f}) = **{G['Kv']:.2f}**.
5. Cv = 1.156 × {G['Kv']:.2f} = **{G['Cv']:.2f}**, or **{share * 100:.1f}%** of the rated {gR:g}.

The choke point sits at 11 × (1 − {G['xc']:.4f}) = **{G['pc']:.2f} bar absolute**, far below the 8 bar outlet. Mass flow is about {kgh:,.0f} kg/h.

## The equation and its two limits

<p class="formula">K<sub>v</sub> = Q ÷ (N<sub>9</sub> p<sub>1</sub> Y) × √(M T<sub>1</sub> Z ÷ x) &nbsp;&nbsp; Y = 1 − x ÷ (3 F<sub>γ</sub> x<sub>T</sub>) &nbsp;&nbsp; F<sub>γ</sub> = k ÷ 1.40</p>

With p<sub>1</sub> in kPa and T<sub>1</sub> in kelvin, IEC 60534-2-1 gives N<sub>9</sub> = 26.0 for a flow stated at 15 °C and 24.6 for one stated at 0 °C. Y corrects for the density the gas loses as it expands. The standard sets two limits: x in the equation never goes above F<sub>γ</sub> x<sub>T</sub>, and Y therefore never falls below 0.667. The factor F<sub>γ</sub> is there because x<sub>T</sub> is measured with air, whose k is 1.40.

We checked the calculator against two published examples. The IEC's CO₂ case (3,800 m³/h, 680 to 310 kPa) gives a Kv of {ex3['Kv']:.1f} before fittings, the same as the standard. Fisher's choked natural gas case (6 million scfh from 214.7 psia) gives a Cv of {fis['Cv']:,.0f} against Fisher's 1,515; the small gap is rounding in N<sub>9</sub>.

## Same duty, five valve styles

Typical x<sub>T</sub> values from IEC 60534-2-1 Table 2, with the Kv and Cv each style needs for the {gQ:,.0f} m³/h duty:

| Valve style | x<sub>T</sub> | Chokes below | Kv / Cv, outlet 8 bar | Kv / Cv, outlet 2 bar |
|---|---|---|---|---|
{tabx}
At a modest drop to 8 bar the styles differ by only {(gv(gQ, p2=8, xT=0.30, **A)['Kv'] / G['Kv'] - 1) * 100:.0f}% from best to worst. At 2 bar all of them are choked, and the segmented ball needs {gv(gQ, p2=2, xT=0.30, **A)['Kv'] / gv(gQ, p2=2, xT=0.72, **A)['Kv']:.2f} times the Kv of the globe valve. A rotary valve has a large Kv for its size, so it can still win, but only after the comparison is made with its own x<sub>T</sub>.

## What input slips do to the answer

| Slip, with everything else at the defaults | Kv | Error |
|---|---|---|
{tabs}
The gauge pressure slip oversizes the valve and grows worse at low pressure. The two negative rows are the dangerous ones, because they leave the valve too small.

## Before you order the valve

- Size at the maximum flow with the lowest inlet pressure, then repeat for minimum flow. The [basic requirements for control valve sizing](ib:control-valve-sizing-basic-requirements) cover the cases to collect.
- Read x<sub>T</sub> from the maker's table at the expected opening, not from the typical list above. The IEC equation covers x<sub>T</sub> up to 0.84.
- Add the piping factor if the valve is smaller than the line. In the IEC's CO₂ example, reducers raise the result from 62.7 to 72.2, which is 15% more. This calculator assumes a line size valve.
- Check Z for heavy or high pressure gas. ISA notes that Z = 1.0 is usually enough, yet its CO₂ example with Z = 0.70 comes out about 20% too large when Z is ignored.
- If the result is choked, ask the maker for a noise prediction before fixing the trim.
''')

# ---------------------------------------------------------------- correlation coefficient
X123 = [10, 8, 13, 9, 11, 14, 6, 4, 12, 7, 5]
Y1 = [8.04, 6.95, 7.58, 8.81, 8.33, 9.96, 7.24, 4.26, 10.84, 4.82, 5.68]
Y2 = [9.14, 8.14, 8.74, 8.77, 9.26, 8.10, 6.13, 3.10, 9.13, 7.26, 4.74]
Y3 = [7.46, 6.77, 12.74, 7.11, 7.81, 8.84, 6.08, 5.39, 8.15, 6.42, 5.73]
X4 = [8, 8, 8, 8, 8, 8, 8, 19, 8, 8, 8]
Y4 = [6.58, 5.76, 7.71, 8.84, 8.47, 7.04, 5.25, 12.50, 5.56, 7.91, 6.89]


def tcdf(t, v, N=4000):
    """P(T <= t) by Simpson on theta where t = sqrt(v) tan(theta)."""
    c = math.exp(math.lgamma((v + 1) / 2) - math.lgamma(v / 2)) / math.sqrt(math.pi)
    b = math.atan(abs(t) / math.sqrt(v))
    h = b / N
    f = lambda a: math.cos(a) ** (v - 1)
    s = f(0) + f(b) + sum((4 if i % 2 else 2) * f(i * h) for i in range(1, N))
    a = c * s * h / 3
    return 0.5 + a if t >= 0 else 0.5 - a


def ranks(v):
    return [sum(1 for b in v if b < a) + (sum(1 for b in v if b == a) + 1) / 2 for a in v]


def cor(x, y):
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    r = sxy / math.sqrt(sxx * syy)
    t = r * math.sqrt((n - 2) / max(1 - r * r, 1e-15))
    return dict(n=n, mx=mx, my=my, sxx=sxx, syy=syy, sxy=sxy, r=r, t=t, p=2 * (1 - tcdf(abs(t), n - 2)), m=sxy / sxx,
                c=my - sxy / sxx * mx, cov=sxy / (n - 1))


def full(x, y):
    d = cor(x, y)
    d['rho'] = cor(ranks(x), ranks(y))['r']
    return d


sets = [('Set 1', X123, Y1), ('Set 2', X123, Y2), ('Set 3', X123, Y3), ('Set 4', X4, Y4)]
S = [full(x, y) for _, x, y in sets]
for d in S:
    assert 0.81623 < d['r'] < 0.81653 and abs(d['mx'] - 9) < 1e-9 and abs(d['sxx'] - 110) < 1e-9 and abs(d['m'] - .5) < .001
C = S[0]
print('corr', C)


def pfor(r, n):
    t = r * math.sqrt((n - 2) / (1 - r * r))
    return 2 * (1 - tcdf(abs(t), n - 2))


assert abs(pfor(0.6631, 11) - 0.026) < 0.0005


def rcrit(n, a):
    lo, hi = 0.0, 0.999999
    for _ in range(50):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if pfor(m, n) > a else (lo, m)
    return (lo + hi) / 2


assert abs(rcrit(11, 0.05) - 0.602) < 0.0005
i3 = Y3.index(12.74)
no3 = full(X123[:i3] + X123[i3 + 1:], Y3[:i3] + Y3[i3 + 1:])
assert no3['r'] > 0.9999

scatter_panels('anscombe-quartet-same-correlation', "Four data sets, one correlation: r = 0.816 every time",
               [(nm, list(zip(x, y)), d['m'], d['c']) for (nm, x, y), d in zip(sets, S)],
               'x', 'y', (2, 20), (2, 14), [4, 8, 12, 16, 20], [4, 8, 12])
ns = list(range(4, 61))
line_chart('critical-correlation-coefficient-vs-pairs',
           'Small samples need a large r before it means anything',
           'Number of pairs n', 'Smallest |r| that is significant',
           [('1% level (two sided)', [(n, rcrit(n, .01)) for n in ns]), ('5% level (two sided)', [(n, rcrit(n, .05)) for n in ns])],
           xticks=[4, 10, 20, 30, 40, 50, 60], yticks=[0, .2, .4, .6, .8, 1], xlim=(4, 60), ylim=(0, 1),
           notes=[('point', 11, C['r'], f"Example: r = {C['r']:.3f}, n = 11")], legend_xy=(470, 70))
tabn = ''.join(f"| {n} | {rcrit(n, .05):.3f} | {rcrit(n, .01):.3f} | {rcrit(n, .05) ** 2 * 100:.0f}% |\n" for n in (5, 8, 11, 20, 30, 50, 100))
tab4 = ''.join(f"| {nm} | {d['r']:.4f} | {d['rho']:.4f} | {what} |\n" for (nm, _, _), d, what in zip(sets, S, (
    'Straight line with ordinary scatter', 'Smooth curve, not a line', 'Exact looking line plus one outlier', 'No trend, one far point sets the line')))
default = ', '.join(f'{x:g} {y:g}' for x, y in zip(X123, Y1))

P('statistics', 'correlation-coefficient-calculator', f'''
title: Correlation Coefficient Calculator (Pearson r and p-value)
description: Paste x and y pairs to get the Pearson correlation coefficient, r squared, Spearman rank correlation, t statistic, p-value and best fit line.
category: statistics
{intro("The correlation coefficient measures how closely two sets of numbers follow a straight line, from minus 1 through 0 to plus 1. This correlation coefficient calculator takes x and y pairs pasted straight from a spreadsheet and returns Pearson r, r squared, Spearman rank correlation, the p-value and the best fit line.",
       "Students use it for homework and lab reports, and analysts and engineers use it to check whether two measured variables move together before building a model on them.", 'correlation coefficient calculator')}
keywords: [correlation coefficient calculator, pearson correlation calculator, r value calculator, r squared calculator, spearman correlation, correlation p-value, coefficient of determination, critical value of r]
published: {D}
updated: {D}
dataset:
  label: Your data as x y pairs (x first, then its y)
  default: '{default}'
  placeholder: 'e.g. 1 2.1, 2 3.9, 3 6.2'
  help: 'Copy two columns from a spreadsheet and paste them here, x in the left column and y in the right. At least 3 pairs are needed, and the count of numbers must be even.'
variables:
  - {{ id: r, label: Pearson correlation coefficient r, decimals: 4 }}
  - {{ id: r2, label: Coefficient of determination r², decimals: 4 }}
  - {{ id: rho, label: Spearman rank correlation, decimals: 4 }}
  - {{ id: n, label: Number of pairs n }}
  - {{ id: t, label: t statistic (n − 2 degrees of freedom), decimals: 3 }}
  - id: p
    label: Two sided p-value for r
    decimals: 5
    bands:
      - {{ max: 0.05, label: 'Significant at the 5% level', color: '#16a34a' }}
      - {{ max: 1, label: 'Not significant at the 5% level', color: '#ea580c' }}
  - {{ id: m, label: Slope of the best fit line, decimals: 4 }}
  - {{ id: c, label: Intercept of the best fit line, decimals: 4 }}
  - {{ id: cov, label: Sample covariance, decimals: 4 }}
equations:
  - r = data_r
  - r2 = r^2
  - rho = data_rho
  - n = data_pairs
  - t = r * sqrt((n - 2) / max(1 - r^2, 0.000000000000001))
  - p = 2 * (1 - tcdf(abs(t), n - 2))
  - m = data_slope
  - c = data_icept
  - cov = data_cov
faq:
  - q: Why is my result blank?
    a: "Either the count of numbers is odd, so one x has no y, or there are fewer than 3 pairs, or one column is constant. When every x or every y is the same there is no spread to correlate and r is undefined."
  - q: Does it matter which column is x?
    a: "Not for r, r², Spearman or the p-value, which are the same either way round. The slope and intercept do change, because the line predicts y from x."
related: [statistics/p-value, statistics/standard-deviation, statistics/sum-of-squares, statistics/one-sample-t-test, statistics/two-sample-t-test, math/slope]
''', f'''
## How is r worked out from the pairs?

Compare each point with the averages. If x and y tend to be above their means together, the products of the deviations are positive and r is positive. Dividing by the spread of both columns removes the units.

<p class="formula">r = Σ(x − x̄)(y − ȳ) ÷ √( Σ(x − x̄)² × Σ(y − ȳ)² ) &nbsp;&nbsp; t = r √(n − 2) ÷ √(1 − r²)</p>

The calculator opens with 11 pairs from Anscombe's quartet, a teaching data set we return to below. The means are x̄ = {C['mx']:g} and ȳ = {C['my']:.4f}.

- Σ(x − x̄)² = {C['sxx']:g}, Σ(y − ȳ)² = {C['syy']:.4f} and Σ(x − x̄)(y − ȳ) = {C['sxy']:.2f}
- r = {C['sxy']:.2f} ÷ √({C['sxx']:g} × {C['syy']:.4f}) = **{C['r']:.4f}**, so r² = **{C['r'] ** 2:.4f}**
- t = {C['r']:.4f} × √9 ÷ √(1 − {C['r'] ** 2:.4f}) = **{C['t']:.3f}** with 9 degrees of freedom, and the two sided p-value is **{C['p']:.5f}**
- Slope = {C['sxy']:.2f} ÷ {C['sxx']:g} = **{C['m']:.4f}**, intercept = {C['my']:.4f} − {C['m']:.4f} × {C['mx']:g} = **{C['c']:.4f}**

An r² of {C['r'] ** 2:.2f} means the fitted line accounts for {C['r'] ** 2 * 100:.0f}% of the variation in y within this sample.

## Is 0.8 a strong correlation?

It depends on whose scale you use. A 2018 guide by Haldun Akoglu in the Turkish Journal of Emergency Medicine sets three published scales side by side, and they disagree:

| Size of r | Psychology (Dancey and Reidy) | Politics (Quinnipiac) | Medicine (Chan) |
|---|---|---|---|
| 0.9 | Strong | Very strong | Very strong |
| 0.7 | Strong | Very strong | Moderate |
| 0.5 | Moderate | Strong | Fair |
| 0.3 | Weak | Moderate | Fair |
| 0.1 | Weak | Negligible | Poor |

The same guide says there are no absolute rules. Report the number itself with n, and add a label only if you name the scale.

## How many pairs before r can be trusted?

![Line chart of the smallest correlation coefficient that is significant at the 5% and 1% levels against the number of pairs from 4 to 60, with the example of r = 0.816 at 11 pairs above both curves](/charts/critical-correlation-coefficient-vs-pairs.svg)

Random numbers can line up by luck, and with few pairs they often do. Anything under a curve is within reach of chance at that level. With 5 pairs even r = 0.85 fails the 5% test. The curves then drop quickly, which brings the opposite problem: in a big sample a tiny r passes.

| Pairs n | r needed at 5% | r needed at 1% | Variation explained at the 5% limit |
|---|---|---|---|
{tabn}
At 100 pairs a correlation can be significant while explaining only {rcrit(100, .05) ** 2 * 100:.0f}% of the variation. Significant means unlikely to be zero. It does not mean useful.

The test has conditions, listed in OpenStax Introductory Statistics: a linear relationship, y values spread normally and evenly about the line, independent errors and a random sample.

## What can r not see?

![Four scatter plots with the same fitted line and r of 0.816: ordinary scatter, a curve, a line with one outlier, and a vertical stack with one far point](/charts/anscombe-quartet-same-correlation.svg)

These are Anscombe's four sets. MathWorld lists the same mean of x (9), nearly the same mean of y (7.50) and the same fitted line, y = 3 + 0.5x, for all of them. Only the plots reveal that three of the four break the idea of a line with random scatter.

| Data | Pearson r | Spearman | What the plot shows |
|---|---|---|---|
{tab4}
Spearman replaces values by ranks, so a single wild reading counts less. In set 3 it is {S[2]['rho']:.3f} against a Pearson r of {S[2]['r']:.3f}. Remove that one point and r jumps above 0.9999. A gap between the two measures is a cheap hint to go and look at the plot.

The reverse also holds: a high r does not prove an instrument is linear. [Sensor linearity](ib:what-is-sensor-linearity) is judged by the largest deviation from the line, and r averages that away.

## Which number should you report?

| Your question | Use | Watch for |
|---|---|---|
| Do x and y rise together along a line? | Pearson r with n | Curves and outliers |
| How much of y does the line explain? | r² | It says nothing about cause |
| Do they rise together, line or not? | Spearman | Many tied values |
| Could this be luck? | p-value | Large n makes tiny r significant |
| How much does y change per unit of x? | Slope | Do not extend past your data |

Whatever you report, plot the pairs first. And correlation alone does not show that x causes y.
''')
print(len(DONE), 'pages:', ' '.join(DONE))
