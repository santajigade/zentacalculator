"""Batch 2026-12-14 (goes live 2026-12-14 at 07:30 IST): 2 calculators. Engineering (control valve cavitation index
sigma with the choked flow pressure drop from FL and FF) and electronics (thermocouple amplifier gain for an ADC).
Every table and worked example is computed here from the calculator defaults. Shapes: practical walk-through that ends
on what to do (cavitation), deep analysis ending on common mistakes (thermocouple amplifier).

Sources opened in this run:
- DeZURIK Alpha-I Cavitation Guide (sigma = (P1 - Pv)/(P1 - P2) per ISA-RP75.23, sigma levels, FF = 0.96 - 0.28 sqrt(Pv/Pc),
  dP choked = FL^2 (P1 - FF Pv), flashing when P2 <= Pv, onset/mild/moderate/severe at 90/85/80/75% of valve sigma,
  worked example with Pc 3206 psia for water)
- Processing magazine, Jon Monsen 2018 (sigma = (P1 - Pv)/dP, sigma_mr and Kc are reciprocals, Kc 0.7 for one maker's
  stem-guided globe valves, FL is a choked flow parameter not a cavitation parameter, VDMA 24422 noise limits)
- Control Engineering, Shahda (choked when dP exceeds the critical dP, FL 0.94 example)
- TI SBAA274 (Seebeck coefficients at 0 C: J 50.37, K 39.48, T 38.74, E 58.70, S 10.19 uV/C; K -6.5 to 55 mV;
  PGA gain 32 with 2.048 V reference gives 1.76 V; 16-bit ADCs common for thermocouples)
- ADI AD8494/5/6/7 data sheet and AN-1087 (tens of microvolts per C, 5 mV/C output, gain 122.4 for K, 96.7 for J,
  +-2 C over -25 to 400 C for AD8495, emf nonlinear)
- NIST ITS-90 reference functions (its90.nist.gov) and Omega z198-201 full precision coefficients (uV)
"""
import sys, math, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from page import page
from ib import intro as _intro
from svgchart import line_chart
D = '2026-12-14'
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
    print(slug, 'body words', n)
    assert 500 <= n <= 1150, (slug, n)
    page(cat, slug, fm, body)
    DONE.append(f'{cat}/{slug}')


# ---------------------------------------------------------------- Cavitation index (sigma) and choked flow
def cav(p1, p2, pv, fl, pc, sv):
    dp = p1 - p2
    sig = (p1 - pv) / dp
    ff = 0.96 - 0.28 * math.sqrt(pv / pc)
    dpc = fl ** 2 * (p1 - ff * pv)
    sch = (p1 - pv) / dpc
    st = 1 + (1 if dp - dpc > 1e-9 else 0) + 2 * (1 if pv - p2 + 0.5e-5 > 1e-9 else 0)
    return dict(dp=dp, sig=sig, ff=ff, dpc=dpc, sch=sch, r=sig / sv, st=st, p2min=p1 - dpc)


def band(r):
    for mx, lab in ((0.75, 'severe'), (0.80, 'moderate'), (0.85, 'mild'), (0.90, 'onset')):
        if r <= mx:
            return lab
    return 'no warning'


c1, c2, cvp, cfl, cpc, csv = 10.0, 2.5, 0.5, 0.9, 221.0, round(1 / 0.7, 2)
C = cav(c1, c2, cvp, cfl, cpc, csv)
assert abs(C['sig'] - 9.5 / 7.5) < 1e-12 and C['st'] == 1 and band(C['r']) == 'onset'
# DeZURIK check: 300 psia in, 50 psia out, Pv 29.84 psia gives sigma 1.08; FF with Pc 3206 psia is 0.93
assert abs((300 - 29.84) / (300 - 50) - 1.08) < 0.005
assert abs((0.96 - 0.28 * math.sqrt(29.84 / 3206)) - 0.93) < 0.005

# table: same valve, outlet pressure falling
tabp = ''
for p2 in (6, 5, 4, 3, 2.5, 2.284, 2, 1, 0.5):
    k = cav(c1, p2, cvp, cfl, cpc, csv)
    state = 'flashing' if k['st'] >= 3 else ('choked' if k['st'] == 2 else 'not choked')
    tabp += f"| {p2:g} | {k['dp']:.3f} | {k['sig']:.3f} | {k['r'] * 100:.0f}% ({band(k['r'])}) | {state} |\n"
p2c = C['p2min']
assert abs(p2c - 2.2834) < 1e-3

# table: FL decides the choked pressure drop
tabf = ''
for fl in (0.95, 0.9, 0.8, 0.7, 0.6, 0.5):
    k = cav(c1, c2, cvp, fl, cpc, csv)
    tabf += f"| {fl:g} | {k['dpc']:.2f} | {k['sch']:.2f} | {k['p2min']:.2f} | {'yes' if k['st'] == 2 else 'no'} |\n"

# figure 1: sigma against outlet pressure with the valve sigma levels
xs = [0.5 + i * 0.01 for i in range(0, 851)]
line_chart('cavitation-index-vs-outlet-pressure',
           'Cavitation index as the outlet pressure falls (P1 10 bar a, Pv 0.5 bar a)',
           'Outlet pressure P2 (bar absolute)', 'Cavitation index σ',
           [('service σ', [(x, cav(c1, x, cvp, cfl, cpc, csv)['sig']) for x in xs])],
           xticks=[0, 2, 4, 6, 8, 10], yticks=[0.5, 1, 1.5, 2, 2.5, 3], xlim=(0, 10), ylim=(0.5, 3),
           notes=[('hline', csv, f'valve σ {csv:g}'), ('hline', 0.9 * csv, f'90% onset {0.9 * csv:.2f}'),
                  ('hline', 0.75 * csv, f'75% severe {0.75 * csv:.2f}'),
                  ('vline', p2c, f'choked below {p2c:.2f}'), ('point', c2, C['sig'], f'{c2:g} bar a: σ {C["sig"]:.2f}')],
           legend_xy=(560, 320))

# figure 2: flow against pressure drop for three recovery factors, same Cv
dps = [i * 0.01 for i in range(0, 1001)]
line_chart('choked-flow-vs-pressure-drop',
           'Flow stops rising at the choked pressure drop (same Cv, P1 10 bar a)',
           'Pressure drop ΔP (bar)', 'Flow relative to 1 bar ΔP',
           [(f'FL {fl:g}', [(d, math.sqrt(min(d, cav(c1, c2, cvp, fl, cpc, csv)['dpc']))) for d in dps])
            for fl in (0.9, 0.7, 0.5)],
           xticks=[0, 2, 4, 6, 8, 10], yticks=[0, 0.5, 1, 1.5, 2, 2.5, 3], xlim=(0, 10), ylim=(0, 3),
           legend_xy=(560, 250))
assert abs(math.sqrt(C['dpc']) - math.sqrt(0.81 * (10 - C['ff'] * 0.5))) < 1e-12

P('engineering', 'cavitation-index-calculator', f'''
title: Cavitation Index Calculator (Control Valve σ and Choked Flow)
description: Calculate the control valve cavitation index σ, the choked flow pressure drop from FL and FF, and check for flashing from inlet, outlet and vapor pressure.
category: engineering
{intro("A control valve on hot water can pass its rated flow and still eat its own trim. This cavitation index calculator works out the service σ from inlet, outlet and vapor pressure, compares it with the valve's own σ, and finds the choked flow pressure drop from the recovery factor FL.",
       "Valve and process engineers use it to spot [cavitation and flashing](ib:control-valve-cavitation-flashing) before a valve is ordered, and to see how much margin a duty has before [choked flow](ib:choked-flow-in-control-valves) sets in.", 'cavitation index calculator')}
keywords: [cavitation index calculator, control valve cavitation index, sigma cavitation index, choked flow pressure drop, fl liquid pressure recovery factor, ff critical pressure ratio factor, valve flashing check]
published: {D}
updated: {D}
variables:
  - {{ id: p1, label: Inlet pressure P1 (absolute), family: pressure, unit: bar, imperialUnit: psi, default: {c1:g}, min: 0 }}
  - {{ id: p2, label: Outlet pressure P2 (absolute), family: pressure, unit: bar, imperialUnit: psi, default: {c2:g}, min: 0 }}
  - {{ id: pv, label: Vapor pressure of the liquid at inlet temperature (absolute), family: pressure, unit: bar, imperialUnit: psi, default: {cvp:g}, min: 0 }}
  - {{ id: fl, label: Liquid pressure recovery factor FL, default: {cfl:g}, min: 0, max: 1 }}
  - {{ id: pc, label: Critical pressure of the liquid (water about 221 bar), family: pressure, unit: bar, imperialUnit: psi, default: {cpc:g}, min: 0 }}
  - {{ id: sv, label: Valve σ from the manufacturer (1 ÷ Kc if only Kc is given), default: {csv:g}, min: 0 }}
  - {{ id: dp, label: Pressure drop ΔP, family: pressure, unit: bar, imperialUnit: psi, decimals: 4 }}
  - {{ id: sig, label: Service cavitation index σ, decimals: 3 }}
  - id: r
    label: Service σ as a share of the valve σ
    family: percent
    unit: '%'
    decimals: 1
    bands:
      - {{ max: 0.75, label: 'At or below 75%: severe cavitation (DeZURIK scale)', color: '#dc2626' }}
      - {{ max: 0.8, label: '75 to 80%: moderate cavitation (DeZURIK scale)', color: '#f97316' }}
      - {{ max: 0.85, label: '80 to 85%: mild cavitation (DeZURIK scale)', color: '#eab308' }}
      - {{ max: 0.9, label: '85 to 90%: onset of cavitation (DeZURIK scale)', color: '#84cc16' }}
      - {{ max: 1e9, label: 'Above 90%: no cavitation warning (DeZURIK scale)', color: '#16a34a' }}
  - {{ id: ff, label: Critical pressure ratio factor FF, decimals: 4 }}
  - {{ id: dpc, label: Choked flow pressure drop, family: pressure, unit: bar, imperialUnit: psi, decimals: 4 }}
  - {{ id: sch, label: σ at which flow chokes, decimals: 3 }}
  - {{ id: p2min, label: Lowest outlet pressure before choking, family: pressure, unit: bar, imperialUnit: psi, decimals: 4 }}
  - id: st
    label: Flow condition
    decimals: 0
    bands:
      - {{ max: 1.5, label: 'Not choked: flow still rises with ΔP', color: '#16a34a' }}
      - {{ max: 2.5, label: 'Choked: ΔP is above the choked pressure drop', color: '#f97316' }}
      - {{ max: 1e9, label: 'Flashing: outlet pressure at or below vapor pressure', color: '#dc2626' }}
equations:
  - dp = p1 - p2
  - sig = (p1 - pv) / (p1 - p2)
  - r = sig / sv
  - ff = 0.96 - 0.28 * sqrt(pv / pc)
  - dpc = fl^2 * (p1 - ff * pv)
  - sch = (p1 - pv) / dpc
  - p2min = p1 - dpc
  - st = 1 + step(dp - dpc) + 2 * step(pv - p2 + 0.5)
chart: {{ x: p2, y: sig, from: 0.6, to: 9 }}
faq:
  - q: Can I enter gauge pressures?
    a: "No. σ and the choked flow equation compare pressures with the vapor pressure, which is always absolute, so add the atmospheric pressure (about 1.013 bar or 14.7 psi at sea level) to gauge readings first."
  - q: Where do I find the valve σ?
    a: "From the valve manufacturer, usually as a curve against valve opening. Some makers publish Kc instead; σ is its reciprocal, so a Kc of 0.7 means a valve σ of about 1.43, the calculator's default."
related: [engineering/control-valve-kv-cv, engineering/valve-authority, engineering/npsh-available, engineering/absolute-gauge-pressure, engineering/pressure-to-head, conversion/pressure-converter]
''', f'''
## Following one valve as the outlet pressure falls

Take a globe valve with FL = {cfl:g} on a liquid with a vapor pressure of {cvp:g} bar absolute, fed at {c1:g} bar absolute. Downstream, the pressure is {c2:g} bar absolute. With the default values:

- Pressure drop: {c1:g} − {c2:g} = **{C['dp']:g} bar**.
- Service σ: ({c1:g} − {cvp:g}) ÷ {C['dp']:g} = **{C['sig']:.3f}**.
- Against a valve σ of {csv:g}: {C['sig']:.3f} ÷ {csv:g} = **{C['r'] * 100:.1f}%**, which is the onset band on the DeZURIK scale.
- FF = 0.96 − 0.28 × √({cvp:g} ÷ {cpc:g}) = **{C['ff']:.4f}**.
- Choked pressure drop: {cfl:g}² × ({c1:g} − {C['ff']:.4f} × {cvp:g}) = **{C['dpc']:.3f} bar**, so the valve is not choked yet, but only {C['dpc'] - C['dp']:.2f} bar away from it. The outlet can fall to {C['p2min']:.2f} bar absolute before the flow stops rising.

Now lower the outlet pressure step by step and watch σ fall with it:

| P2 (bar a) | ΔP (bar) | σ | σ ÷ valve σ | Flow condition |
|---|---|---|---|---|
{tabp}
![Line chart of cavitation index sigma against outlet pressure from 0 to 10 bar absolute, with the valve sigma, the 90% onset and 75% severe levels and the choking point marked](/charts/cavitation-index-vs-outlet-pressure.svg)

The curve is steep on the left: each extra bar of drop costs less σ than the one before, and the line crosses the onset and severe levels within a couple of bar of each other. Below {p2c:.2f} bar absolute the valve is choked, and below {cvp:g} bar absolute the outlet is at the vapor pressure and the vapor no longer collapses back to liquid, which is flashing.

## The two equations and the numbers they need

<p class="formula">σ = (P1 − Pv) ÷ (P1 − P2)</p>
<p class="formula">ΔP choked = FL² × (P1 − FF × Pv), with FF = 0.96 − 0.28 × √(Pv ÷ Pc)</p>

The σ definition is the one in ISA-RP75.23, as set out in the DeZURIK cavitation guide; Jon Monsen writes it as (P1 − Pv) ÷ ΔP. A high σ means a comfortable margin, and σ falls toward 1 as the outlet pressure approaches the vapor pressure. All pressures must be absolute: the DeZURIK worked example runs in psia, 300 in and 50 out with a vapor pressure of 29.84 psia, giving σ = 1.08.

RP75.23 names a ladder of levels for a given valve: incipient cavitation, incipient damage, constant cavitation, choking and maximum vibration. The valve's σ for each comes from flow testing, so the service σ only means something against the manufacturer's figure. DeZURIK grades its own valves by the ratio of the two: onset at 90%, mild at 85%, moderate at 80% and severe at 75%, which is the scale the calculator shows.

FF is the critical pressure ratio factor. DeZURIK uses a critical pressure of 3206 psia for water, about 221 bar, which is the default here; other liquids need their own value.

## Recovery factor decides when flow stops rising

Monsen makes the point that FL is a choked flow parameter, not a cavitation parameter. It says how far the pressure recovers after the vena contracta, and a valve that recovers a lot (low FL) chokes at a much smaller drop. Same duty, {c1:g} bar absolute in and {c2:g} bar absolute out, with different FL:

| FL | Choked ΔP (bar) | σ at choking | Lowest P2 before choking (bar a) | Choked at {c2:g} bar a? |
|---|---|---|---|---|
{tabf}
![Line chart of flow relative to the flow at 1 bar pressure drop against pressure drop, for recovery factors 0.9, 0.7 and 0.5, each flattening at its own choked pressure drop](/charts/choked-flow-vs-pressure-drop.svg)

The chart assumes the same Cv for all three valves and follows the simple ISA model: flow grows with √ΔP until the choked drop, then stays flat. A valve with FL 0.5 tops out at {math.sqrt(cav(c1, c2, cvp, 0.5, cpc, csv)['dpc']):.2f} times its 1 bar flow; one with FL 0.9 reaches {math.sqrt(C['dpc']):.2f}. Monsen notes that real valves round off before the corner, and that noise and damage can begin before the vena contracta reaches FF × Pv, so the corner is a limit, not a safe operating point.

## What to do when σ comes out low

- **Check the inputs first.** Gauge pressures in place of absolute ones, or a vapor pressure at the wrong temperature, move σ more than any valve choice.
- **Compare with the right valve σ.** Use the maker's figure at the expected opening; a single Kc is a rough stand in.
- **Move pressure drop out of the valve.** A downstream orifice or a second valve raises P2 for this valve and raises its σ.
- **Pick a higher FL or a staged anti-cavitation trim** when the drop cannot move; the FL table shows how much the choked drop gains.
- **Listen and measure.** Monsen quotes noise limits from VDMA 24422 for avoiding cavitation damage: 80 dBA up to 3 inch valves, 85 dBA for 4 to 6 inch, 90 dBA for 8 to 14 inch and 95 dBA from 16 inch.
- **Treat flashing separately.** When P2 is at or below Pv, harder trim materials and outlet velocity matter more than σ.
''')


# ---------------------------------------------------------------- Thermocouple amplifier gain
# ITS-90 reference functions, emf in microvolts (Omega z198-201, cross checked with its90.nist.gov)
KC = [-1.7600413686e1, 3.8921204975e1, 1.8558770032e-2, -9.9457592874e-5, 3.1840945719e-7, -5.6072844889e-10,
      5.6075059059e-13, -3.2020720003e-16, 9.7151147152e-20, -1.2104721275e-23]
KA = (1.185976e2, -1.183432e-4, 126.9686)
JC = [0.0, 5.0381187815e1, 3.0475836930e-2, -8.5681065720e-5, 1.3228195295e-7, -1.7052958337e-10,
      2.0948090697e-13, -1.2538395336e-16, 1.5631725697e-20]
TC = [0.0, 3.8748106364e1, 3.3292227880e-2, 2.0618243404e-4, -2.1882256846e-6, 1.0996880928e-8,
      -3.0815758772e-11, 4.5479135290e-14, -2.7512901673e-17]
EC = [0.0, 5.8665508710e1, 4.5032275582e-2, 2.8908407212e-5, -3.3056896652e-7, 6.5024403270e-10,
      -1.9197495504e-13, -1.2536600497e-15, 2.1489217569e-18, -1.4388041782e-21, 3.5960899481e-25]


def poly(c, t):
    return sum(a * t ** i for i, a in enumerate(c))


def emf(typ, t):
    """uV, t in C, positive ranges only"""
    if typ == 'K':
        return poly(KC, t) + KA[0] * math.exp(KA[1] * (t - KA[2]) ** 2)
    return poly({'J': JC, 'T': TC, 'E': EC}[typ], t)


# well known table values (mV): K 100 C 4.096, K 1000 C 41.276, J 100 C 5.269, T 100 C 4.279, E 1000 C 76.373
for typ, t, mv in (('K', 100, 4.096), ('K', 1000, 41.276), ('K', 1372, 54.886), ('J', 100, 5.269), ('J', 760, 42.919),
                   ('T', 100, 4.279), ('T', 400, 20.872), ('E', 1000, 76.373)):
    assert abs(emf(typ, t) / 1000 - mv) < 0.0015, (typ, t, emf(typ, t))

SEE = [('Type J', 50.37), ('Type K', 39.48), ('Type T', 38.74), ('Type E', 58.70), ('Type S', 10.19)]


def tamp(s, t1, t2, vfs, nb, bip, h):
    dv = s * 1e-6 * (t2 - t1)
    g = vfs / (dv * (1 + h))
    gp = 2 ** math.floor(math.log2(g) + 1e-9)
    so = gp * s * 1e-6
    tmx = t1 + vfs / so
    lsb = vfs / 2 ** (nb - bip)
    return dict(dv=dv, g=g, gp=gp, so=so, tmx=tmx, lsb=lsb, res=lsb / so)


ts, t1, t2, vfs, nb, bip, hh = 39.48, 0.0, 1000.0, 2.048, 16, 1, 0.10
A = tamp(ts, t1, t2, vfs, nb, bip, hh)
assert A['gp'] == 32 and abs(A['dv'] - 0.03948) < 1e-12
# TI: gain 32 turns 55 mV into 1.76 V
assert abs(0.055 * 32 - 1.76) < 1e-12
k1000 = emf('K', 1000) / 1e6
# with the exact linear gain (no headroom) the real 1000 C signal overruns the ADC
g0 = vfs / A['dv']
over = k1000 * g0 / vfs - 1
assert over > 0.04
# AD8495: 5 mV/C with gain 122.4 implies an effective 40.85 uV/C
ad = 5e-3 / 122.4 * 1e6


def k_temp(e_uv):
    lo, hi = 0.0, 1372.0
    for _ in range(80):
        m = (lo + hi) / 2
        if emf('K', m) < e_uv:
            lo = m
        else:
            hi = m
    return (lo + hi) / 2


# table: emf per type, linear estimate vs ITS-90
tabk = ''
for t in (100, 200, 400, 600, 800, 1000, 1200):
    e = emf('K', t)
    lin = ts * t
    tabk += f"| {t} | {e / 1000:.3f} | {lin / 1000:.3f} | {(e - lin) / 1000:+.3f} | {e / ts - t:+.1f} |\n"

# table: PGA gain choices for type K with 2.048 V and 16 bit bipolar
tabg = ''
for gg in (1, 2, 4, 8, 16, 32, 64, 128):
    efs = vfs / gg * 1e6
    top = f"{k_temp(efs):.0f}" if efs < emf('K', 1372) else 'beyond 1372 (whole range fits)'
    res = vfs / 2 ** 15 / (gg * ts * 1e-6)
    tabg += f"| {gg} | {efs / 1000:.2f} | {top} | {res:.3f} |\n"

# table: required gain per type for 0 to 400 C into 2.048 V with 10% headroom
tabt = ''
for lab, s in SEE:
    k = tamp(s, 0, 400, vfs, nb, bip, hh)
    tabt += f"| {lab} | {s:.2f} | {k['dv'] * 1000:.2f} | {k['g']:.1f} | {k['gp']} | {k['res']:.3f} |\n"

# figure: linear model error
xt = list(range(10, 1001, 5))
line_chart('thermocouple-linear-gain-error',
           'How far the real emf runs above a straight line from the 0 °C Seebeck coefficient',
           'Hot junction temperature (°C)', 'emf above linear estimate (%)',
           [(f"Type K (+{(k1000 * 1e6 / 39480 - 1) * 100:.1f}% at 1000 °C)", [(t, (emf('K', t) / (39.48 * t) - 1) * 100) for t in xt]),
            ('Type J', [(t, (emf('J', t) / (50.37 * t) - 1) * 100) for t in xt if t <= 760]),
            ('Type T', [(t, (emf('T', t) / (38.74 * t) - 1) * 100) for t in xt if t <= 400]),
            ('Type E', [(t, (emf('E', t) / (58.70 * t) - 1) * 100) for t in xt])],
           xticks=[0, 200, 400, 600, 800, 1000], yticks=[0, 5, 10, 15, 20, 25, 30, 35], xlim=(0, 1000), ylim=(0, 35),
           notes=[('point', 1000, (k1000 * 1e6 / (39.48 * 1000) - 1) * 100, '')],
           legend_xy=(86, 70))
assert abs((emf('K', 1000) / (39.48 * 1000) - 1) - (k1000 / 0.03948 - 1)) < 1e-12

opts = ''.join(f"      - {{ label: '{lab} ({s:.2f} µV/°C at 0 °C)', value: {s} }}\n" for lab, s in SEE)

P('electronics', 'thermocouple-amplifier-gain-calculator', f'''
title: Thermocouple Amplifier Gain Calculator (PGA and ADC)
description: Find the amplifier or PGA gain that fits a thermocouple's range to your ADC input, with output sensitivity, top temperature and °C per code.
category: electronics
{intro("A thermocouple gives tens of microvolts per degree, far too little for an ADC on its own. This thermocouple amplifier gain calculator takes the type, the temperature range and the ADC's full scale input, and returns the gain that fills the range with some headroom, the nearest power of two PGA gain, and the resolution in °C per code.",
       "Hardware designers use it when choosing a PGA setting or an amplifier, before writing [cold junction compensation](ib:cold-junction-compensation-in-thermocouple) and linearization code.", 'thermocouple amplifier gain calculator')}
keywords: [thermocouple amplifier gain calculator, thermocouple amplifier gain, thermocouple pga gain, type k thermocouple amplifier, thermocouple adc resolution, seebeck coefficient table, thermocouple signal conditioning]
published: {D}
updated: {D}
variables:
  - id: s
    label: Thermocouple type (Seebeck coefficient)
    default: {ts}
    options:
{opts.rstrip()}
  - {{ id: t1, label: Lowest temperature to measure, family: temperature, unit: C, imperialUnit: F, default: {t1:g} }}
  - {{ id: t2, label: Highest temperature to measure, family: temperature, unit: C, imperialUnit: F, default: {t2:g} }}
  - {{ id: vfs, label: ADC full scale input (after the amplifier), family: voltage, unit: V, default: {vfs:g}, min: 0 }}
  - {{ id: nb, label: ADC resolution (bits), default: {nb}, min: 1 }}
  - id: bip
    label: ADC input
    default: {bip}
    options:
      - {{ label: 'Bipolar (one bit is the sign)', value: 1 }}
      - {{ label: 'Unipolar', value: 0 }}
  - {{ id: h, label: Headroom above the linear estimate, family: percent, unit: '%', default: {hh * 100:g}, min: 0 }}
  - {{ id: dv, label: Thermocouple voltage across the range (linear estimate), family: voltage, unit: mV, decimals: 3 }}
  - {{ id: g, label: Highest gain that keeps the range inside full scale, decimals: 2 }}
  - {{ id: gp, label: Power of two PGA gain to use (at or below that), decimals: 0 }}
  - {{ id: so, label: Output sensitivity with that gain (per °C), family: voltage, unit: mV, decimals: 4 }}
  - {{ id: tmx, label: Temperature at ADC full scale with that gain (linear), family: temperature, unit: C, imperialUnit: F, decimals: 0 }}
  - {{ id: lsb, label: One ADC code (LSB), family: voltage, unit: mV, decimals: 5 }}
  - {{ id: res, label: Resolution (°C per code), family: tempdiff, unit: K, imperialUnit: F, decimals: 4 }}
equations:
  - dv = s * 1e-6 * (t2 - t1)
  - g = vfs / (dv * (1 + h))
  - gp = 2^floor(log2(g))
  - so = gp * s * 1e-6
  - tmx = t1 + vfs / so
  - lsb = vfs / 2^(nb - bip)
  - res = lsb / so
chart: {{ x: t2, y: g, from: 100, to: 1300 }}
faq:
  - q: Should the lowest temperature be the cold junction temperature?
    a: "Enter the lowest hot junction temperature you need to read. If the cold junction sits above it, the thermocouple voltage goes negative there, which a bipolar ADC can read and a unipolar one cannot without an offset."
  - q: Why does the calculator round the gain down to a power of two?
    a: "Programmable gain amplifiers inside ADCs usually step in powers of two, as in TI's example with a gain of 32. Rounding down keeps the top of the range inside full scale; a fixed gain amplifier can use the exact value instead."
related: [electronics/instrumentation-amplifier-gain, electronics/adc-resolution, electronics/op-amp-gain, engineering/pt100-resistance, engineering/rtd-lead-wire-error, engineering/plc-analog-scaling]
''', f'''
## Why a thermocouple needs gain at all

Analog Devices puts it plainly in the AD8494 to AD8497 data sheet: a thermocouple's low level output, typically tens of microvolts per °C, requires amplification. TI's SBAA274 gives the Seebeck coefficients at 0 °C used in this calculator, and the table turns them into the signal across a 0 to 400 °C range, the gain that fits it into a 2.048 V input with 10% headroom, and the resolution of a 16 bit bipolar ADC:

| Type | Seebeck (µV/°C at 0 °C) | 0 to 400 °C span (mV) | Gain needed | PGA gain | °C per code |
|---|---|---|---|---|---|
{tabt}
Type S makes the point: with a quarter of the sensitivity of type K, it needs about four times the gain for the same resolution.

## Sizing the gain for type K from 0 to 1000 °C

With the defaults, a type K thermocouple read from {t1:g} to {t2:g} °C into an ADC with a {vfs:g} V full scale, 16 bits, bipolar:

- Signal span (linear): {ts} µV/°C × {t2 - t1:g} °C = **{A['dv'] * 1000:.2f} mV**.
- Highest gain with 10% headroom: {vfs:g} ÷ ({A['dv'] * 1000:.2f} mV × 1.1) = **{A['g']:.2f}**.
- Power of two PGA gain at or below it: **{A['gp']}**, giving {A['so'] * 1000:.4f} mV per °C at the ADC.
- One code: {vfs:g} V ÷ 2¹⁵ = {A['lsb'] * 1e6:.1f} µV, so the resolution is {A['lsb'] * 1e6:.1f} µV ÷ {A['so'] * 1000:.4f} mV = **{A['res']:.4f} °C per code**.
- Full scale on the linear estimate is reached at about {A['tmx']:.0f} °C.

This matches the choice in TI's note, where type K spans about −6.5 to 55 mV over its whole range and a PGA gain of 32 turns 55 mV into 1.76 V against a 2.048 V reference.

<p class="formula">Gain = V full scale ÷ (S × (T high − T low) × (1 + headroom))</p>
<p class="formula">Resolution = (V full scale ÷ 2ᴺ) ÷ (Gain × S)</p>

Why the headroom? Without it the gain would be {g0:.2f}, and the real type K emf at 1000 °C, {k1000 * 1000:.3f} mV by the ITS-90 reference function, would drive the input {over * 100:.1f}% past full scale.

## The straight line bends

Every source agrees that thermocouple voltage is nonlinear with temperature; Analog Devices describes the reference functions as polynomials above sixth order. Using one Seebeck coefficient is fine for choosing a gain, not for converting readings. For type K, the ITS-90 emf against the {ts} µV/°C straight line:

| Temperature (°C) | ITS-90 emf (mV) | Linear estimate (mV) | Difference (mV) | Error if read linearly (°C) |
|---|---|---|---|---|
{tabk}
![Line chart of the percentage by which the ITS-90 emf of types K, J, T and E exceeds a straight line from the 0 °C Seebeck coefficient, from 10 to 1000 °C](/charts/thermocouple-linear-gain-error.svg)

Type K stays within a few percent of its line over most of its range, which is why it suits simple gain sizing; types T and E curve upward much faster, so give them more headroom or size the gain from the table emf at the top temperature. The AD8495 shows the same compromise in silicon: a fixed gain of 122.4 for 5 mV per °C, equivalent to {ad:.2f} µV/°C, with AN-1087 quoting ±2 °C only from −25 to 400 °C for that part.

## Trading range for resolution

For type K into 2.048 V with a 16 bit bipolar ADC, each PGA step halves both the input range and the size of a code. The top temperature is found from the ITS-90 function:

| PGA gain | Input full scale (mV) | Top temperature (°C) | °C per code (near 0 °C) |
|---|---|---|---|
{tabg}
Beyond a gain of 32 the range starts to cut into the type K span, so a higher gain only makes sense when the process never gets that hot.

## Mistakes that cost degrees

- **Sizing from the 0 °C slope alone.** Check the real emf at the top temperature; for types T and E the linear estimate is far too low.
- **Forgetting the cold junction.** The amplified voltage is the difference between hot and cold junctions, so readings need cold junction compensation and a reference function to become temperature.
- **Ignoring the sign bit.** A bipolar ADC spends one bit on negative values; TI's example divides by 2¹⁵ for a 16 bit converter.
- **Confusing resolution with accuracy.** A code of {A['res']:.3f} °C says nothing about the thermocouple's own tolerance, which for class 1 type K in TI's table is ±1.5 °C or 0.4% of temperature. Wiring, drift and calibration matter more; see these [ways to improve thermocouple accuracy](ib:improve-thermocouple-accuracy).
''')

print(len(DONE), 'pages:', ' '.join(DONE))
