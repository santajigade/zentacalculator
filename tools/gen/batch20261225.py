"""Batch daily/2026-12-25 (goes live 2026-12-25 at 07:30 IST): 2 calculators.
Engineering (gas line sizing by velocity, with the API RP 14E erosional velocity check) and math
(LCM and GCF of a whole list of numbers, new data_gcd, data_lcm and data_prod list statistics).
Every table, figure and worked example is computed here from the calculator defaults.
Shapes: deep analysis with statement headings, formula first, ending on common slips (gas line);
practical story that ends on what to do with the answer (LCM).

Sources opened in this run:
- Umbrex, Offshore piping erosional velocity screening (API RP 14E): ve = C / sqrt(rho_m), ve in ft/s,
  rho_m in lb/ft3 at flowing conditions; C = 100 for continuous and 125 for intermittent service as conservative
  values for solids free fluids; 150 to 200 continuous and up to 250 intermittent discussed for solids free,
  corrosion controlled service as conditional choices; the screen gives no erosion rate or remaining life;
  density in kg/m3 without conversion gives a wrong answer.
- OEIS A003418, LCM of 1..n: terms 1, 1, 2, 6, 12, 60, 60, 420, 840, 2520, ...; formula section: the prime number
  theorem implies log(lcm(1..n)) / n -> 1; a(n) = exp(psi(n)) with psi the second Chebyshev function;
  2^n <= a(n) <= 4^n for n >= 9 (Nair 1982).
"""
import sys, math, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from page import page
from ib import intro as _intro
from svgchart import line_chart
D = '2026-12-25'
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


# ---------------------------------------------------------------- gas line sizing
RU = 8.314462618
P0, T0 = 101325.0, 273.15
KVE = 0.3048 / math.sqrt(1 / 16.01846337)  # ve (m/s) = C * KVE / sqrt(rho kg/m3)


def gas(qn_m3h, M, pg_bar, t_c, Z=1.0, vmax=20.0, C=100.0, D_mm=100.0):
    pa = pg_bar * 1e5 + P0
    T = t_c + 273.15
    rho = pa * M / 1000 / (Z * RU * T)
    qa = qn_m3h / 3600 * (P0 / pa) * (T / T0) * Z
    ve = C * KVE / math.sqrt(rho)
    dv = math.sqrt(4 * qa / (math.pi * vmax))
    de = math.sqrt(4 * qa / (math.pi * ve))
    v = 4 * qa / (math.pi * (D_mm / 1000) ** 2)
    return dict(pa=pa, T=T, rho=rho, qa=qa, ve=ve, dv=dv, de=de, d=max(dv, de), v=v, ue=v / ve)


QN, MW, PG, TC, ZZ, VM, CC, DI = 5000.0, 16.043, 10.0, 30.0, 1.0, 20.0, 100.0, 100.0
g = gas(QN, MW, PG, TC, ZZ, VM, CC, DI)
print('gas', g)
# cross check ve in US units
rho_lb = g['rho'] / 16.01846337
assert abs(CC / math.sqrt(rho_lb) * 0.3048 - g['ve']) < 1e-9
gov = 'velocity limit' if g['dv'] >= g['de'] else 'erosional limit'
# crossover pressure: ve = vmax
rho_x = (CC * KVE / VM) ** 2
pa_x = rho_x * RU * (TC + 273.15) / (MW / 1000)
pg_x = (pa_x - P0) / 1e5
rho_x125 = (125 * KVE / VM) ** 2
pg_x125 = (rho_x125 * RU * (TC + 273.15) / (MW / 1000) - P0) / 1e5
print('cross', pg_x, pg_x125)

FL = [1000, 2000, 5000, 10000, 20000]
PR = [2, 5, 10, 20, 40, 70]
def cell(q, p):
    r = gas(q, MW, p, TC)
    return f"{r['d'] * 1000:.0f}{'*' if r['de'] > r['dv'] else ''}"
grid = ''.join(f'| {q:,} | ' + ' | '.join(cell(q, p) for p in PR) + ' |\n' for q in FL)
assert cell(5000, 10) == f"{g['d'] * 1000:.0f}"
rows_p = ''.join(f"| {p:g} | {gas(QN, MW, p, TC)['rho']:.2f} | {gas(QN, MW, p, TC)['qa'] * 3600:,.0f} | {gas(QN, MW, p, TC)['ve']:.1f} | {gas(QN, MW, p, TC)['d'] * 1000:.0f} |\n" for p in (0.5, 2, 5, 10, 20, 40, 70))
r70 = gas(QN, MW, 70, TC)

# figure 1: minimum ID against standard flow for three pressures
qq = [i * 250 for i in range(0, 81)]
ser = [(f'{p:g} bar g', [(q, gas(q, MW, p, TC)['d'] * 1000) for q in qq]) for p in (2, 10, 40)]
assert abs(dict(ser[1][1])[5000] - g['d'] * 1000) < 1e-9
line_chart('gas-line-minimum-diameter-vs-flow',
           'Minimum gas line bore for 20 m/s: pressure shrinks the pipe',
           'Gas flow at normal conditions (Nm³/h, methane, 30 °C)', 'Minimum inside diameter (mm)',
           ser,
           xticks=[0, 4000, 8000, 12000, 16000, 20000], yticks=[0, 50, 100, 150, 200, 250, 300, 350, 400], xlim=(0, 20000), ylim=(0, 400),
           xlabels={0: '0', 4000: '4,000', 8000: '8,000', 12000: '12,000', 16000: '16,000', 20000: '20,000'},
           notes=[('point', QN, g['d'] * 1000, ''), ('text', 19800, 40, f"Marked: {QN:,.0f} Nm³/h at {PG:g} bar g, {g['d'] * 1000:.0f} mm")],
           legend_xy=(100, 70))

# figure 2: erosional velocity against pressure for C 100 and 125, 20 m/s limit as a line
pp = [0.5 + i * 0.5 for i in range(0, 199)]
ves = [(f'C = {c}', [(p, gas(QN, MW, p, TC, C=c)['ve']) for p in pp]) for c in (100, 125)]
assert abs(dict(ves[0][1])[10.0] - g['ve']) < 1e-9
line_chart('gas-erosional-velocity-vs-pressure-api-rp-14e',
           'API RP 14E erosional velocity of methane falls as pressure rises',
           'Line pressure (bar g, methane at 30 °C, Z = 1)', 'Erosional velocity (m/s)',
           ves,
           xticks=[0, 20, 40, 60, 80, 100], yticks=[0, 20, 40, 60, 80, 100, 120], xlim=(0, 100), ylim=(0, 120),
           notes=[('hline', VM, 'Velocity limit 20 m/s'), ('vline', pg_x, f'{pg_x:.0f} bar g')],
           legend_xy=(300, 70))

P('engineering', 'gas-line-sizing-calculator', f'''
title: Gas Line Sizing Calculator (Velocity and Erosional Limit)
description: Size a gas pipe from normal flow, pressure and temperature. Get actual flow, gas density, the minimum bore for your velocity limit and the API RP 14E check.
category: engineering
{intro("A gas line sized by velocity must carry the actual volume at line pressure and temperature, not the normal cubic metres on the flow sheet. This gas line sizing calculator converts normal flow to actual flow, finds the gas density, and returns the smallest inside diameter that keeps the velocity under your limit and under the API RP 14E erosional velocity.",
       "Process and piping engineers use it for a first pass on headers, fuel gas lines and compressor piping before a full pressure drop check.", 'gas line sizing calculator')}
keywords: [gas line sizing calculator, gas pipe sizing calculator, gas pipeline sizing, gas velocity in pipe, erosional velocity calculator, api rp 14e erosional velocity, process gas line sizing, nm3/h to actual m3/h]
published: {D}
updated: {D}
variables:
  - {{ id: Qn, label: 'Gas flow at normal conditions (0 °C, 1.01325 bar a)', family: flow, unit: m3h, default: {QN:g}, min: 0, help: 'Normal cubic metres per hour (Nm³/h). The page assumes Z = 1 at normal conditions.' }}
  - {{ id: M, label: Molar mass of the gas (g/mol), default: {MW:g}, min: 0, help: 'Methane 16.043, air 28.96. For a mixture use the mole weighted average.' }}
  - {{ id: Pg, label: Line pressure (gauge), family: pressure, unit: bar, imperialUnit: psi, default: {PG:g}, min: 0 }}
  - {{ id: T, label: Gas temperature, family: temperature, unit: C, imperialUnit: F, default: {TC:g} }}
  - {{ id: Z, label: Compressibility factor Z at line conditions, default: {ZZ:g}, min: 0, help: '1 for an ideal gas. Real gases at high pressure are often below 1; take Z from an equation of state or a chart.' }}
  - {{ id: vm, label: Your velocity limit, family: velocity, unit: ms, imperialUnit: fts, default: {VM:g}, min: 0 }}
  - {{ id: C, label: API RP 14E C factor, default: {CC:g}, min: 0, help: '100 for continuous and 125 for intermittent service are the conservative values for solids free fluids.' }}
  - {{ id: Di, label: Inside diameter of the pipe you are checking, family: length, unit: mm, imperialUnit: in, default: {DI:g}, min: 0 }}
  - {{ id: rho, label: Gas density at line conditions, family: density, unit: kgm3, imperialUnit: lbft3 }}
  - {{ id: Qa, label: Actual flow at line conditions, family: flow, unit: m3h, imperialUnit: cfm }}
  - {{ id: ve, label: Erosional velocity (API RP 14E), family: velocity, unit: ms, imperialUnit: fts }}
  - {{ id: dv, label: Minimum inside diameter for your velocity limit, family: length, unit: mm, imperialUnit: in }}
  - {{ id: de, label: Minimum inside diameter for the erosional velocity, family: length, unit: mm, imperialUnit: in }}
  - {{ id: d, label: Minimum inside diameter (larger of the two), family: length, unit: mm, imperialUnit: in }}
  - {{ id: v, label: Velocity in the pipe you are checking, family: velocity, unit: ms, imperialUnit: fts }}
  - {{ id: ue, label: That velocity as a share of the erosional velocity, family: percent, unit: '%', decimals: 1 }}
equations:
  - rho = (Pg + 101325) * M / 1000 / (Z * 8.314462618 * T)
  - Qa = Qn * (101325 / (Pg + 101325)) * (T / 273.15) * Z
  - ve = C * 0.3048 / sqrt(rho / 16.01846337)
  - dv = sqrt(4 * Qa / (pi * vm))
  - de = sqrt(4 * Qa / (pi * ve))
  - d = max(dv, de)
  - v = 4 * Qa / (pi * Di^2)
  - ue = v / ve
chart: {{ x: Qn, y: d, from: 0, to: 20000 }}
faq:
  - q: Does this give the pressure drop too?
    a: "No. It sizes by velocity only. Once you have a candidate bore, check the pressure drop over the real length and fittings, especially for long or low pressure lines where friction, not velocity, usually decides."
  - q: Can I use a higher C factor than 100?
    a: "The Umbrex summary of API RP 14E mentions 150 to 200 for continuous and up to 250 for intermittent service, but only for solids free, corrosion controlled service and as a justified choice, not a default."
related: [engineering/pipe-flow-velocity, engineering/gas-flow-correction, engineering/mmscfd-converter, engineering/gas-control-valve-sizing-calculator, engineering/reynolds-number, chemistry/gas-density]
''', f'''
## Normal cubic metres are not what flows in the pipe

Flow sheets give gas in normal cubic metres per hour (Nm³/h, at 0 °C and 1.01325 bar a), the same idea as the [MMSCFD rates used for natural gas](ib:what-is-mmscfd-natural-gas-flow-rate). Velocity depends on the volume at line conditions, so the first step is the ideal gas law with a compressibility factor:

<p class="formula">Q<sub>a</sub> = Q<sub>n</sub> × (P<sub>n</sub> ÷ P) × (T ÷ T<sub>n</sub>) × Z &nbsp;&nbsp; ρ = P M ÷ (Z R T)</p>

with P and T absolute, R = 8.314462618 J/(mol·K) and M in kg/mol. The minimum bore for a velocity limit v follows from continuity, D = √(4 Q<sub>a</sub> ÷ (π v)). API RP 14E adds a second ceiling, the erosional velocity v<sub>e</sub> = C ÷ √ρ, which Umbrex stresses is written in US units: v<sub>e</sub> in ft/s and ρ in lb/ft³. In SI that becomes v<sub>e</sub> = {KVE:.4f} × C ÷ √ρ, with ρ in kg/m³. The calculator takes the larger of the two diameters.

## Sizing {QN:,.0f} Nm³/h of methane at {PG:g} bar g

Methane (M = {MW:g} g/mol) at {PG:g} bar g and {TC:g} °C, Z = {ZZ:g}, a {VM:g} m/s limit and C = {CC:g}:

- Absolute pressure: {PG:g} bar + 1.01325 bar = **{g['pa'] / 1e5:.5f} bar a**; temperature {g['T']:.2f} K
- Density: {g['pa']:,.0f} × 0.016043 ÷ (8.314462618 × {g['T']:.2f}) = **{g['rho']:.3f} kg/m³**
- Actual flow: {QN:,.0f} × (1.01325 ÷ {g['pa'] / 1e5:.5f}) × ({g['T']:.2f} ÷ 273.15) = **{g['qa'] * 3600:.1f} m³/h** ({g['qa']:.5f} m³/s)
- Erosional velocity: {KVE:.4f} × {CC:g} ÷ √{g['rho']:.3f} = **{g['ve']:.1f} m/s**
- Bore for {VM:g} m/s: √(4 × {g['qa']:.5f} ÷ (π × {VM:g})) = **{g['dv'] * 1000:.1f} mm**; bore for the erosional velocity {g['de'] * 1000:.1f} mm

So the {gov} governs and the line needs at least **{g['d'] * 1000:.1f} mm** inside diameter. A pipe with a {DI:g} mm bore would run at {g['v']:.1f} m/s, which is {g['ue']:.0%} of the erosional velocity and {'inside' if g['v'] <= VM else 'above'} the {VM:g} m/s limit, so {'it is the candidate to take on to the pressure drop check' if g['v'] <= VM else 'the next size up is the one to check for pressure drop'}.

## Pressure shrinks the pipe

The same {QN:,.0f} Nm³/h of methane at {TC:g} °C, with the {VM:g} m/s limit and C = {CC:g}:

| Line pressure (bar g) | Density (kg/m³) | Actual flow (m³/h) | Erosional velocity (m/s) | Minimum bore (mm) |
|---|---|---|---|---|
{rows_p}
Raising the pressure from 2 to 20 bar g cuts the actual volume, and with it the bore, roughly by the square root of the absolute pressure ratio. That is why low pressure fuel gas and vent headers end up so much larger than high pressure lines carrying the same mass.

![Line chart of minimum inside diameter against normal gas flow from 0 to 20,000 Nm³/h for methane at 2, 10 and 40 bar g, three curves rising with the square root of flow, the 2 bar g curve highest, with a marked point at {QN:,.0f} Nm³/h and {PG:g} bar g at {g['d'] * 1000:.0f} mm](/charts/gas-line-minimum-diameter-vs-flow.svg)

Each curve rises with the square root of flow: doubling the flow needs only about 41% more bore. The gap between the curves shows how much the pressure matters at any flow.

Minimum bore in mm for methane at {TC:g} °C and {VM:g} m/s, C = {CC:g} (an asterisk marks sizes set by the erosional limit):

| Flow (Nm³/h) | 2 bar g | 5 bar g | 10 bar g | 20 bar g | 40 bar g | 70 bar g |
|---|---|---|---|---|---|---|
{grid}
## Where the API RP 14E limit takes over

The erosional velocity falls as density rises, while a fixed velocity limit does not. For methane at {TC:g} °C with Z = 1, the C = 100 erosional velocity drops to {VM:g} m/s at about **{pg_x:.0f} bar g**; with C = 125 the crossover moves out to about {pg_x125:.0f} bar g. Below those pressures the {VM:g} m/s limit is the tighter one. At 70 bar g the erosional velocity is {r70['ve']:.1f} m/s, so it sets the size.

![Line chart of API RP 14E erosional velocity of methane against line pressure from 0 to 100 bar g for C = 100 and C = 125, both curves falling steeply at low pressure and flattening, with a dashed 20 m/s line crossing the C = 100 curve near {pg_x:.0f} bar g](/charts/gas-erosional-velocity-vs-pressure-api-rp-14e.svg)

Read the chart from the dashed line: wherever a curve sits above it, your own velocity limit governs. Real methane at these pressures has Z below 1, which raises the density and pulls the crossover to a lower pressure, so enter a realistic Z for high pressure lines. Umbrex also notes the screen gives no erosion rate or remaining wall life; it is a screening limit, not a guarantee.

## Common slips in gas line sizing

- **Sizing on normal flow.** Using {QN:,.0f} m³/h directly instead of the {g['qa'] * 3600:.0f} m³/h actual flow would oversize this line badly.
- **Gauge pressure in the gas law.** Density and actual flow need absolute pressure; at 0.5 bar g the error from forgetting the atmosphere is a factor of three.
- **SI density in the US form of API RP 14E.** C ÷ √ρ only works with lb/ft³; with kg/m³ the answer is about {1 / KVE:.2f} times too high (the factor 1 ÷ {KVE:.4f}).
- **Stopping at velocity.** A line that passes the velocity check can still lose too much pressure over a long run; [calculate the pressure drop in the pipe](ib:calculate-pressure-drop-in-pipes) before choosing the schedule.
- **Using the nominal size as the bore.** Compare the result with the actual inside diameter of the pipe schedule, not the nominal size.
''')


# ---------------------------------------------------------------- LCM of a list
def gcd_list(xs):
    g_ = 0
    for x in xs:
        g_ = math.gcd(g_, x)
    return g_


def lcm_list(xs):
    l_ = 1
    for x in xs:
        l_ = l_ * x // math.gcd(l_, x)
    return l_


def factor(n):
    f, p = {}, 2
    while p * p <= n:
        while n % p == 0:
            f[p] = f.get(p, 0) + 1
            n //= p
        p += 1
    if n > 1:
        f[n] = f.get(n, 0) + 1
    return f


XS = [12, 18, 30]
G = gcd_list(XS)
L = lcm_list(XS)
PROD = math.prod(XS)
print('lcm', G, L, PROD)
assert (G, L, PROD) == (6, 180, 6480)
F = {x: factor(x) for x in XS}
primes = sorted({p for f in F.values() for p in f})
fmt = lambda f: ' × '.join(f'{p}{"<sup>" + str(e) + "</sup>" if e > 1 else ""}' for p, e in sorted(f.items()))
rows_f = ''.join(f'| {x} | {fmt(F[x])} | ' + ' | '.join(str(F[x].get(p, 0)) for p in primes) + ' |\n' for x in XS)
mx = {p: max(F[x].get(p, 0) for x in XS) for p in primes}
mn = {p: min(F[x].get(p, 0) for x in XS) for p in primes}
assert math.prod(p ** e for p, e in mx.items()) == L and math.prod(p ** e for p, e in mn.items()) == G
row_max = '| LCM: highest power | ' + fmt(mx) + ' = ' + str(L) + ' | ' + ' | '.join(str(mx[p]) for p in primes) + ' |\n'
row_min = '| GCF: lowest power | ' + fmt(mn) + ' = ' + str(G) + ' | ' + ' | '.join(str(mn[p]) for p in primes) + ' |\n'
cyc = [L // x for x in XS]
l12_18 = math.lcm(12, 18)
assert l12_18 == 36

# pairwise step and the product rule for two vs three numbers
two = [(a, b) for a, b in ((12, 18), (18, 30), (12, 30))]
rows_two = ''.join(f'| {a} and {b} | {math.gcd(a, b)} | {math.lcm(a, b)} | {math.gcd(a, b) * math.lcm(a, b)} | {a * b} |\n' for a, b in two)
rows_two += f'| 12, 18 and 30 | {G} | {L} | {G * L} | {PROD} |\n'

# LCM of 1..n (OEIS A003418)
A = [lcm_list(list(range(1, n + 1))) for n in range(1, 31)]
assert A[:10] == [1, 2, 6, 12, 60, 60, 420, 840, 2520, 2520]
assert A[29] == 2329089562800
rows_seq = ''.join(f'| {n} | {A[n - 1]:,} | {math.log(A[n - 1]) / n:.3f} |\n' for n in (5, 10, 15, 20, 25, 30))
safe_n = max(n for n in range(1, 60) if lcm_list(list(range(1, n + 1))) <= 2 ** 53 - 1)
print('safe n', safe_n)

# figure 1: LCM(12, b) for b = 1..36 against the product 12 b
bb = list(range(1, 37))
ser1 = [('LCM(12, b)', [(b, math.lcm(12, b)) for b in bb]), ('Product 12 × b', [(b, 12 * b) for b in bb])]
assert dict(ser1[0][1])[18] == l12_18
line_chart('lcm-of-12-and-b-vs-product',
           'LCM of 12 and b falls below the product whenever they share a factor',
           'Second number b', 'Value',
           ser1,
           xticks=[0, 6, 12, 18, 24, 30, 36], yticks=[0, 100, 200, 300, 400], xlim=(0, 36.5), ylim=(0, 450),
           dots=[(b, math.lcm(12, b)) for b in bb],
           notes=[('point', 18, 36, ''), ('text', 13, 250, 'Marked: b = 18, LCM 36, product 216')],
           legend_xy=(100, 70))

# figure 2: ln LCM(1..n) against n with the line y = n
nn = list(range(1, 101))
lnA = [(n, math.log(lcm_list(list(range(1, n + 1))))) for n in nn]
assert abs(dict(lnA)[10] - math.log(2520)) < 1e-12
line_chart('lcm-1-to-n-growth-ln-vs-n',
           'ln of LCM(1, 2, ..., n) climbs in steps that hug the line y = n',
           'n', 'Natural log of the LCM of 1 to n',
           [('ln LCM(1..n)', lnA), ('y = n', [(0, 0), (100, 100)])],
           xticks=[0, 20, 40, 60, 80, 100], yticks=[0, 20, 40, 60, 80, 100], xlim=(0, 100), ylim=(0, 100),
           legend_xy=(100, 70))
r100 = dict(lnA)[100] / 100

data_txt = ', '.join(str(x) for x in XS)
P('math', 'lcm-multiple-numbers-calculator', f'''
title: LCM of Multiple Numbers Calculator (with GCF of a List)
description: Find the least common multiple and greatest common factor of 3, 4 or more numbers at once. Paste a list and get the LCM, GCF and product in one step.
category: math
{intro("The least common multiple of a list is the smallest whole number that every number in the list divides exactly. This LCM of multiple numbers calculator takes 3, 4 or as many whole numbers as you paste and returns their LCM and greatest common factor together.",
       "Students use it to find a common denominator for several fractions; planners and technicians use it to see when repeating cycles, such as maintenance intervals or gear teeth, line up again.", 'lcm of multiple numbers calculator')}
keywords: [lcm of multiple numbers calculator, lcm of 3 numbers calculator, lcm calculator, least common multiple of three numbers, gcf of multiple numbers, hcf and lcm of 3 numbers, lcm of a list, common denominator calculator]
published: {D}
updated: {D}
dataset:
  label: Your whole numbers
  default: '{data_txt}'
  placeholder: 'e.g. 8, 12, 20, 45'
  help: 'Separate the numbers with commas, spaces or new lines. Decimals are rounded to whole numbers and signs are ignored.'
variables:
  - {{ id: n, label: How many numbers, decimals: 0 }}
  - {{ id: l, label: Least common multiple (LCM), decimals: 0 }}
  - {{ id: g, label: Greatest common factor (GCF / HCF), decimals: 0 }}
  - {{ id: pr, label: Product of all the numbers, decimals: 0 }}
  - {{ id: k, label: LCM ÷ smallest number (cycles of the shortest interval), decimals: 0 }}
equations:
  - n = data_n
  - l = data_lcm
  - g = data_gcd
  - pr = data_prod
  - k = l / round(data_min)
faq:
  - q: What if one of the numbers is 0?
    a: "The LCM is then 0, because 0 is the only multiple of 0. The GCF ignores the zero and is the GCF of the other numbers."
  - q: How large can the numbers be?
    a: "The result is exact up to 9,007,199,254,740,991, the largest whole number a browser stores exactly. Past that the LCM shows as not available rather than a rounded value."
related: [math/gcf-lcm, math/fraction-calculator, math/modulo, math/factorial, math/ratio, math/decimal-to-fraction-calculator]
''', f'''
## Three jobs, one shared day

A workshop checks filters every 12 days, lubricates a gearbox every 18 days and calibrates a sensor every 30 days. All three were done today. When do they next fall on the same day?

The answer is the least common multiple of {data_txt}: **{L} days**. In that time the filter check comes round {cyc[0]} times, the gearbox {cyc[1]} times and the calibration {cyc[2]} times. The calculator's last line, LCM ÷ smallest number, is that {cyc[0]}: the number of short cycles before everything lines up.

Their greatest common factor, **{G}**, answers the opposite question: the longest interval that divides all three schedules, so a {G} day inspection round would land on every one of them.

## The prime factor method, step by step

Write each number as a product of primes. The LCM takes the **highest** power of every prime that appears anywhere; the GCF takes the **lowest** power present in all of them:

<p class="formula">LCM = ∏ p<sup>max(e)</sup> &nbsp;&nbsp; GCF = ∏ p<sup>min(e)</sup></p>

| Number | Prime factors | Power of 2 | Power of 3 | Power of 5 |
|---|---|---|---|---|
{rows_f}{row_max}{row_min}
The calculator does it a quicker way that needs no factoring: it runs Euclid's algorithm along the list. LCM(12, 18) = 12 × 18 ÷ GCF(12, 18) = 216 ÷ 6 = {l12_18}, then LCM({l12_18}, 30) = {l12_18} × 30 ÷ GCF({l12_18}, 30) = {l12_18 * 30} ÷ {math.gcd(l12_18, 30)} = {L}. The order of the numbers does not change the result.

![Line chart of LCM(12, b) for b from 1 to 36 shown as dots joined by a line, jumping between the straight product line 12 × b and much lower values, with b = 18 marked at an LCM of 36 against a product of 216](/charts/lcm-of-12-and-b-vs-product.svg)

The chart shows how much a shared factor matters. When b has no factor in common with 12 (b = 5, 7, 11, 13, ...) the dots touch the product line. When b shares a 2, a 3 or both, the LCM drops well below it, and when b divides or is a multiple of 12 it falls furthest.

## The product rule breaks after two numbers

For two numbers, GCF × LCM equals their product. Many people carry that rule over to three numbers, and it fails:

| Numbers | GCF | LCM | GCF × LCM | Product |
|---|---|---|---|---|
{rows_two}
For the full list, {G} × {L} = {G * L}, while the product is {PROD}. So never find a three number LCM by dividing the product by the GCF; that gives {PROD // G}, which is a common multiple but not the least one.

## How quickly an LCM grows

Add numbers with new prime factors and the LCM grows fast. The LCM of every whole number from 1 to n (OEIS sequence A003418) shows it well:

| n | LCM of 1 to n | ln(LCM) ÷ n |
|---|---|---|
{rows_seq}
![Line chart of the natural log of the LCM of 1 to n for n from 1 to 100, climbing in flat steps that stay close to the straight line y = n](/charts/lcm-1-to-n-growth-ln-vs-n.svg)

The steps in the chart appear only when n reaches a prime or a prime power, since only those bring a new factor. OEIS notes that the prime number theorem makes ln(LCM) ÷ n tend to 1; at n = 100 it is {r100:.3f}. In practice this means the LCM of 1 to {safe_n} is the last one a browser can hold exactly, which is why the calculator stops rather than round past that size.

## Using the answer

- **Adding fractions:** the LCM of the denominators is the least common denominator. For 1/12 + 1/18 + 1/30, rewrite each over {L}.
- **Schedules and gears:** the LCM is the repeat period; LCM ÷ each interval tells you how many cycles each one runs before they meet again.
- **Cutting or packing:** the GCF is the largest equal piece or group size that divides every quantity with nothing left over.
- **A result equal to the product** means no two numbers share a factor; if that period is too long, changing one interval to share a factor with the others is the quickest way to shorten it.
''')
print(len(DONE), 'pages:', ' '.join(DONE))
