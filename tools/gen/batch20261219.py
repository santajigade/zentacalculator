"""Batch daily/2026-12-19 (goes live 2026-12-19 at 07:30 IST): 2 calculators.
Engineering (pump operating point, where the pump curve meets the system curve) and electrical (arc flash incident
energy by the Lee method, with the arc flash boundary at 1.2 cal/cm2).
Every table, figure and worked example is computed here from the calculator defaults.
Shapes: data led ending on common mistakes (pump operating point), explainer ending on a checklist (arc flash).

Sources opened in this run:
- E. Maurer, Hydraulics and Water Resources, ch. 7 "Pumps and how they operate in a hydraulic system" (Santa Clara
  University): system curve h_p = h_s + h_f = h_s + KQ^2 with h_f from Darcy-Weisbach; pump curve fits including
  h = h_shutoff + cQ^2; "Where they intersect defines the operating point".
- Wilo USA, "Mastering the System Curve" (2024): the system curve starts at the static head and rises with flow;
  fittings and valves contribute to friction loss; "If the curves do not intersect, the selected pump is not suitable".
- Inshaw and Wilson, "Arc Flash Hazard Analysis and Mitigation" (ABB library, WPRC 2004): Lee method used for
  locations over 15 kV; incident energy directly proportional to arc clearing time; in open air it falls with the
  square of distance; working distances generally 18 inches for low voltage; Lee's 1.2 cal/cm2 curable burn level.
- Nielsen, ABB PCIC Europe paper EUR21_07: theoretically derived equations proven very conservative; 1.2 cal/cm2
  as the limit for a 2nd degree burn; 1 cal = 4.184 J; IEEE 1584-2002 empirical model for 208 V to 15 kV and
  700 A to 106 kA bolted fault current; 455 mm typical working distance.
"""
import sys, math, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from page import page
from ib import intro as _intro
from svgchart import line_chart
D = '2026-12-19'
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


# ---------------------------------------------------------------- Pump operating point
G0, RHO = 9.80665, 1000.0


def duty(Hs, hf, Qs, H0, Hr, Qp):
    """Flows in m3/h, heads in m. System h = Hs + K Q^2, pump h = H0 - c Q^2."""
    K = hf / Qs ** 2
    c = (H0 - Hr) / Qp ** 2
    Q = math.sqrt(max(H0 - Hs, 0) / (K + c))
    H = Hs + K * Q * Q
    Pw = RHO * G0 * (Q / 3600) * H / 1000  # kW
    return dict(K=K, c=c, Q=Q, H=H, P=Pw, r=Q / Qp, fr=(H - Hs) / H if H else 0)


pHs, phf, pQs, pH0, pHr, pQp = 15.0, 20.0, 100.0, 50.0, 40.0, 120.0
B = duty(pHs, phf, pQs, pH0, pHr, pQp)
assert abs(B['K'] - 0.002) < 1e-15 and abs(B['Q'] - math.sqrt(35 / (0.002 + 10 / 14400))) < 1e-12
print('pump', B)

CASES = [('As designed', pHs, phf), ('Valve throttled (friction doubled)', pHs, 2 * phf),
         ('Fouled line (friction up 50%)', pHs, 1.5 * phf), ('Larger pipe (friction halved)', pHs, 0.5 * phf),
         ('Tank 10 m higher', pHs + 10, phf), ('Tank 10 m lower', pHs - 10, phf), ('Tank 35 m higher', pHs + 35, phf)]
tabp = ''
for name, hs, hf in CASES:
    d = duty(hs, hf, pQs, pH0, pHr, pQp)
    tabp += (f"| {name} | {hs:g} | {d['Q']:.1f} | {d['H']:.1f} | {d['r'] * 100:.0f}% | {d['P']:.1f} |\n")
dT, dU, dL = duty(pHs, 2 * phf, pQs, pH0, pHr, pQp), duty(pHs + 10, phf, pQs, pH0, pHr, pQp), duty(pHs - 10, phf, pQs, pH0, pHr, pQp)

# figure 1: pump curve and three system curves
qs = [i * 0.5 for i in range(0, 361)]
line_chart('pump-operating-point-curves',
           'Pump curve against three system curves',
           'Flow rate (m³/h)', 'Head (m)',
           [('pump curve', [(q, pH0 - B['c'] * q * q) for q in qs]),
            (f"system as designed (duty {B['Q']:.0f} m³/h, {B['H']:.1f} m)", [(q, pHs + B['K'] * q * q) for q in qs]),
            ('valve throttled', [(q, pHs + 2 * B['K'] * q * q) for q in qs]),
            ('tank 10 m higher', [(q, pHs + 10 + B['K'] * q * q) for q in qs])],
           xticks=[0, 20, 40, 60, 80, 100, 120, 140, 160, 180], yticks=[0, 10, 20, 30, 40, 50, 60, 70],
           xlim=(0, 180), ylim=(0, 70),
           notes=[('point', B['Q'], B['H'], ''),
                  ('point', dT['Q'], dT['H'], ''), ('point', dU['Q'], dU['H'], '')],
           legend_xy=(86, 58))
assert abs((pH0 - B['c'] * B['Q'] ** 2) - B['H']) < 1e-9

# figure 2: duty flow against static head for three friction levels
hss = [i * 0.25 for i in range(0, 201)]
line_chart('pump-operating-flow-vs-static-head',
           'Duty flow falls as the static head rises',
           'Static head (m)', 'Flow at the operating point (m³/h)',
           [('friction halved', [(h, duty(h, 0.5 * phf, pQs, pH0, pHr, pQp)['Q']) for h in hss]),
            ('as designed', [(h, duty(h, phf, pQs, pH0, pHr, pQp)['Q']) for h in hss]),
            ('valve throttled', [(h, duty(h, 2 * phf, pQs, pH0, pHr, pQp)['Q']) for h in hss])],
           xticks=[0, 10, 20, 30, 40, 50], yticks=[0, 30, 60, 90, 120, 150, 180],
           xlim=(0, 55), ylim=(0, 180),
           notes=[('vline', pH0, ''), ('point', pHs, B['Q'], '')],
           legend_xy=(470, 70))
assert abs(duty(pHs, phf, pQs, pH0, pHr, pQp)['Q'] - B['Q']) < 1e-12

P('engineering', 'pump-operating-point-calculator', f'''
title: Pump Operating Point Calculator (Pump and System Curve)
description: Find a centrifugal pump's operating point where its curve meets the system curve, from static head, friction loss and two points on the pump curve.
category: engineering
{intro("A centrifugal pump does not deliver its nameplate flow; it delivers whatever flow makes its head equal the head the piping demands. This pump operating point calculator fits a simple pump curve and a system curve, then solves for the flow and head where they cross.",
       "Process and building services engineers use it to check a pump selection, to predict what throttling a valve or raising a tank will do, and to explain why a pump falls short of its rated flow.", 'pump operating point calculator')}
keywords: [pump operating point calculator, pump duty point calculator, system curve calculator, pump curve and system curve intersection, pump system curve, static head and friction head, pump operating point]
published: {D}
updated: {D}
variables:
  - {{ id: Hs, label: Static head (lift from suction level to delivery level), family: length, unit: m, imperialUnit: ft, default: {pHs:g} }}
  - {{ id: hf, label: System friction head at a known flow, family: length, unit: m, imperialUnit: ft, default: {phf:g}, min: 0 }}
  - {{ id: Qs, label: Flow at which that friction head applies, family: flow, unit: m3h, imperialUnit: gpm, default: {pQs:g}, min: 0 }}
  - {{ id: H0, label: Pump shutoff head (zero flow), family: length, unit: m, imperialUnit: ft, default: {pH0:g}, min: 0 }}
  - {{ id: Hr, label: Pump head at its rated flow, family: length, unit: m, imperialUnit: ft, default: {pHr:g}, min: 0 }}
  - {{ id: Qp, label: Pump rated flow, family: flow, unit: m3h, imperialUnit: gpm, default: {pQp:g}, min: 0 }}
  - {{ id: Q, label: Flow at the operating point, family: flow, unit: m3h, imperialUnit: gpm, decimals: 1 }}
  - {{ id: H, label: Head at the operating point, family: length, unit: m, imperialUnit: ft, decimals: 2 }}
  - {{ id: r, label: Operating flow as a share of rated flow, family: percent, unit: '%', decimals: 1 }}
  - {{ id: Pw, label: Hydraulic power for water (1000 kg/m³), family: power, unit: kW, imperialUnit: hp, decimals: 2 }}
  - id: st
    label: Result
    decimals: 0
    bands:
      - {{ max: 0.5, label: 'No crossing: the shutoff head does not exceed the static head, so the pump delivers no flow', color: '#dc2626' }}
      - {{ max: 1e9, label: 'Operating point found where the two curves cross', color: '#16a34a' }}
equations:
  - Q = sqrt(max(H0 - Hs, 0) / (hf / Qs^2 + (H0 - Hr) / Qp^2))
  - H = Hs + hf / Qs^2 * Q^2
  - r = Q / Qp
  - Pw = 1000 * 9.80665 * Q * H
  - st = step(H0 - Hs)
chart: {{ x: Hs, y: Q, from: 0, to: 50 }}
faq:
  - q: My pump curve is not a parabola. Is the result still valid?
    a: "The calculator fits h = H0 minus cQ², a common form that passes through the shutoff head and one rated point. Near the rated point it is usually close. If the manufacturer's curve droops or rises differently, read the crossing off the real curve, or enter a rated point close to where you expect to operate."
  - q: Does fluid density change the operating point?
    a: "No. Head is energy per unit weight, so a pump develops the same head in any fluid of similar viscosity and the curves cross at the same flow. Density changes the pressure and power: the power output here assumes water at 1000 kg/m³."
related: [engineering/pump-power, engineering/pump-affinity-laws, engineering/darcy-weisbach-head-loss, engineering/npsh-available, engineering/pressure-to-head, engineering/control-valve-kv-cv]
''', f'''
## Seven versions of the same pumping job

The default case is a transfer pump rated {pHr:g} m at {pQp:g} m³/h with a shutoff head of {pH0:g} m. It lifts water {pHs:g} m, and the pipework loses {phf:g} m of head at {pQs:g} m³/h. Change one thing at a time and the pump settles somewhere else on its curve:

| Change | Static head (m) | Flow (m³/h) | Head (m) | Share of rated flow | Hydraulic power (kW) |
|---|---|---|---|---|---|
{tabp}
Three results stand out. Doubling the friction with a throttled valve cuts the flow from {B['Q']:.1f} to {dT['Q']:.1f} m³/h, but the head rises, because the pump moves left along its curve. Lowering the tank by 10 m gains {dL['Q'] - B['Q']:.1f} m³/h while raising it by 10 m loses {B['Q'] - dU['Q']:.1f} m³/h: the effect is not symmetric. And at 35 m higher the static head equals the shutoff head, so the pump only churns. Wilo puts it plainly: if the curves do not intersect, the pump is not suitable for the system.

## Where the two curves cross

The system curve starts at the static head and climbs with the square of flow, because Darcy-Weisbach friction grows with velocity squared. The SCU hydraulics text writes it as h = h<sub>s</sub> + KQ², and fits the pump with forms such as h = h<sub>shutoff</sub> + cQ² (c negative). The calculator uses those two forms:

<p class="formula">K = h<sub>f</sub> ÷ Q<sub>s</sub>² &nbsp;&nbsp; c = (H<sub>0</sub> − H<sub>r</sub>) ÷ Q<sub>p</sub>² &nbsp;&nbsp; Q = √((H<sub>0</sub> − H<sub>s</sub>) ÷ (K + c)) &nbsp;&nbsp; H = H<sub>s</sub> + KQ²</p>

For the defaults: K = {phf:g} ÷ {pQs:g}² = {B['K']:.4f} m per (m³/h)², and c = ({pH0:g} − {pHr:g}) ÷ {pQp:g}² = {B['c']:.6f}. Then Q = √(({pH0:g} − {pHs:g}) ÷ ({B['K']:.4f} + {B['c']:.6f})) = **{B['Q']:.1f} m³/h**, and H = {pHs:g} + {B['K']:.4f} × {B['Q']:.1f}² = **{B['H']:.2f} m**. That is {B['r'] * 100:.1f}% of the rated flow, and the hydraulic power for water is 1000 × 9.80665 × ({B['Q']:.1f} ÷ 3600) × {B['H']:.2f} = **{B['P']:.2f} kW**. Divide by the pump efficiency in the [pump power calculator](/engineering/pump-power/) to size the motor.

![Line chart of a pump head curve falling from 50 m and three rising system curves, as designed, with the valve throttled and with the tank 10 m higher, with the operating points marked where each crosses the pump curve](/charts/pump-operating-point-curves.svg)

The blue pump curve is the same in every case; only the system curve moves. Throttling a valve makes the curve steeper, so the crossing slides up and to the left. A higher tank lifts the whole curve without changing its shape, so the crossing moves left along the pump curve to a lower flow and a higher head.

## Static head takes flow faster than friction does

![Line chart of operating flow against static head from 0 to 50 m for three friction levels, showing flow falling to zero at the 50 m shutoff head](/charts/pump-operating-flow-vs-static-head.svg)

All three lines reach zero at the {pH0:g} m shutoff head, marked by the dashed line, however small the friction. The curves also steepen as they approach it, so on a duty where static head is a large share of the shutoff head, a small change in tank level or suction level swings the flow a lot. In the default case friction is {B['fr'] * 100:.0f}% of the total head at the operating point. Halving it with a larger pipe gives more flow at low lift, but the gain shrinks as the lift rises. If the pump is too large rather than too small, the [pump affinity laws calculator](/engineering/pump-affinity-laws/) shows what a speed reduction or impeller trim does to the pump curve. The difference between pump types is covered in this comparison of [centrifugal and positive displacement pumps](ib:centrifugal-vs-positive-displacement-pump).

## Mistakes that move the real operating point

- **Using rated flow as the design flow.** The rated point is only one point on the pump curve. The system decides where the pump runs.
- **Friction measured at one flow, used at another.** The friction head entered must belong to the flow entered next to it. The square law takes care of every other flow.
- **Forgetting suction conditions.** Static head is delivery level minus suction level. A sump that draws down during pumping raises the static head and cuts the flow, as the second chart shows. Moving right on the curve also raises the NPSH the pump needs; check it with the [NPSH available calculator](/engineering/npsh-available/).
- **Treating a parallel or series pair as one curve.** Two pumps in parallel add flows at the same head; in series they add heads at the same flow. Build that combined curve first, then fit H<sub>0</sub> and the rated point to it.
''')

# ---------------------------------------------------------------- Arc flash (Lee method)
CLEE = 5.12e5  # cal/cm2 with V in kV, Ibf in kA, t in s, D in mm (2.142e6 J/cm2 / 4.184)
assert abs(2.142e6 / 4.184 - CLEE) / CLEE < 1e-3


def lee(V, I, t, Dmm, Eb=1.2):
    E = CLEE * V * I * t / Dmm ** 2
    Db = math.sqrt(CLEE * V * I * t / Eb)
    return dict(E=E, J=E * 4.184, Db=Db)


aV, aI, at, aD = 33.0, 10.0, 0.1, 900.0
A = lee(aV, aI, at, aD)
print('arc', A)

TIMES = [0.05, 0.1, 0.2, 0.5, 1.0]
CURR = [5, 10, 20]
taba = ''
for t in TIMES:
    taba += f"| {t * 1000:g} ms | " + ' | '.join(f"{lee(aV, i, t, aD)['E']:.1f}" for i in CURR) + f" | {lee(aV, aI, t, aD)['Db'] / 1000:.2f} m |\n"
A02, A05 = lee(aV, aI, 0.2, aD), lee(aV, aI, 0.5, aD)

# figure 1: incident energy against working distance
ds = [300 + i * 5 for i in range(0, 841)]
line_chart('arc-flash-incident-energy-vs-distance',
           'Lee incident energy against working distance, 33 kV, 10 kA',
           'Working distance (mm)', 'Incident energy (cal/cm²)',
           [('cleared in 50 ms', [(d, lee(aV, aI, 0.05, d)['E']) for d in ds]),
            ('cleared in 100 ms', [(d, lee(aV, aI, 0.1, d)['E']) for d in ds]),
            ('cleared in 200 ms', [(d, lee(aV, aI, 0.2, d)['E']) for d in ds])],
           xticks=[500, 1000, 1500, 2000, 2500, 3000, 3500, 4000, 4500], yticks=[0, 10, 20, 30, 40, 50, 60],
           xlim=(300, 4500), ylim=(0, 60),
           notes=[('hline', 1.2, ''), ('point', aD, A['E'], f"{A['E']:.1f} cal/cm² at 900 mm"),
                  ('vline', A['Db'], 'boundary, 100 ms')],
           legend_xy=(470, 70))
assert abs(lee(aV, aI, 0.1, 900)['E'] - A['E']) < 1e-12

# figure 2: boundary against clearing time for three fault currents
ts = [0.01 + i * 0.005 for i in range(0, 199)]
line_chart('arc-flash-boundary-vs-clearing-time',
           'Arc flash boundary (1.2 cal/cm²) at 33 kV',
           'Arc clearing time (s)', 'Arc flash boundary (m)',
           [('20 kA', [(t, lee(aV, 20, t, aD)['Db'] / 1000) for t in ts]),
            (f"10 kA ({A['Db'] / 1000:.2f} m at 0.1 s)", [(t, lee(aV, 10, t, aD)['Db'] / 1000) for t in ts]),
            ('5 kA', [(t, lee(aV, 5, t, aD)['Db'] / 1000) for t in ts])],
           xticks=[0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0], yticks=[0, 3, 6, 9, 12, 15, 18],
           xlim=(0, 1.0), ylim=(0, 18),
           notes=[('point', at, A['Db'] / 1000, '')],
           legend_xy=(86, 60))
assert abs(lee(aV, 10, 0.1, aD)['Db'] - A['Db']) < 1e-9

P('electrical', 'arc-flash-incident-energy-calculator', f'''
title: Arc Flash Incident Energy Calculator (Lee Method)
description: Estimate arc flash incident energy in cal/cm² and J/cm² with the Lee method, plus the 1.2 cal/cm² arc flash boundary, from voltage, fault current and time.
category: electrical
{intro("This arc flash incident energy calculator applies the Lee method: it treats the arc as an open air source and returns the energy reaching a worker at the working distance, in cal/cm² and J/cm², with the distance at which it falls to 1.2 cal/cm².",
       "Protection engineers use it as a quick, conservative screen above 15 kV, where the IEEE 1584 empirical model does not apply, and to see how much faster clearing would cut [arc flash](ib:what-is-arc-flash) exposure.", 'arc flash incident energy calculator')}
keywords: [arc flash incident energy calculator, arc flash calculator, lee method arc flash, ralph lee equation, arc flash boundary calculator, incident energy cal/cm2, arc flash above 15 kV]
published: {D}
updated: {D}
variables:
  - {{ id: V, label: System voltage (line to line), family: voltage, unit: kV, imperialUnit: kV, default: {aV:g}, min: 0 }}
  - {{ id: I, label: Bolted three phase fault current, family: current, unit: kA, imperialUnit: kA, default: {aI:g}, min: 0 }}
  - {{ id: t, label: Arc clearing time (relay plus breaker), family: seconds, unit: s, imperialUnit: s, default: {at:g}, min: 0 }}
  - {{ id: Dw, label: Working distance, family: length, unit: mm, imperialUnit: in, default: {aD:g}, min: 0 }}
  - {{ id: E, label: Incident energy (cal/cm²), decimals: 2 }}
  - {{ id: EJ, label: Incident energy (J/cm²), decimals: 1 }}
  - {{ id: Db, label: Arc flash boundary (1.2 cal/cm²), family: length, unit: m, imperialUnit: ft, decimals: 2 }}
  - id: st
    label: At the working distance
    decimals: 0
    bands:
      - {{ max: 0.5, label: 'Below 1.2 cal/cm²: outside the arc flash boundary', color: '#16a34a' }}
      - {{ max: 1e9, label: 'Above 1.2 cal/cm²: inside the arc flash boundary', color: '#dc2626' }}
equations:
  - E = 5.12e5 * (V / 1000) * (I / 1000) * t / (Dw * 1000)^2
  - EJ = E * 4.184
  - Db = sqrt(5.12e5 * (V / 1000) * (I / 1000) * t / 1.2) / 1000
  - st = step(E - 1.2)
chart: {{ x: t, y: E, from: 0.02, to: 0.5 }}
faq:
  - q: Why does the Lee method give such high values?
    a: "It assumes all the arc power is radiated from a point and reaches the worker, with no losses. Nielsen's ABB paper notes that the theoretically derived equations have been proven very conservative. Use it as an upper bound, not as the label value where an empirical model applies."
related: [electrical/transformer-short-circuit, electrical/earth-fault-loop-impedance, electrical/breaker-size-calculator, electrical/per-unit, electrical/transformer-current, electrical/kva-to-kw]
''', f'''
## What the Lee equation assumes

Ralph Lee's theoretical model treats the arc as a point source in open air whose radiated energy spreads out equally in all directions. The energy that reaches a surface then grows in direct proportion to the time the arc lasts and falls with the square of the distance:

<p class="formula">E = 5.12 × 10<sup>5</sup> × V × I<sub>bf</sub> × t ÷ D² &nbsp;&nbsp; D<sub>B</sub> = √(5.12 × 10<sup>5</sup> × V × I<sub>bf</sub> × t ÷ 1.2)</p>

Multiplying by 4.184 J per calorie turns the constant into about {CLEE * 4.184 / 1e6:.3f} × 10<sup>6</sup> for J/cm². E is in cal/cm², V in kV, I<sub>bf</sub> (bolted fault current) in kA, t in seconds and D in mm. D<sub>B</sub> is the distance, in mm, at which E falls to 1.2 cal/cm². That threshold goes back to Lee's curable burn level; Nielsen's ABB paper describes 1.2 cal/cm² as the limit that keeps injury to at most a second degree burn.

Inshaw and Wilson's ABB paper explains where the method still matters: IEEE 1584 sets out an empirical model, and for locations over 15 kV the Lee method is used. Nielsen lists the IEEE 1584-2002 empirical range as 208 V to 15 kV, three phase, with bolted fault currents of 700 A to 106 kA. Below 15 kV the empirical model, which accounts for the arc gap and enclosure, should give the study value. The steps of a boundary study are covered in this [NFPA 70E arc flash boundary calculation](ib:nfpa-70e-arc-flash-boundary-calculation) guide.

## A 33 kV feeder cleared in 100 ms

Take a {aV:g} kV outdoor switchyard with a bolted fault current of {aI:g} kA, a protection scheme that clears in {at * 1000:g} ms and a worker at {aD:g} mm.

E = 5.12 × 10<sup>5</sup> × {aV:g} × {aI:g} × {at:g} ÷ {aD:g}² = **{A['E']:.2f} cal/cm²**, or {A['E']:.2f} × 4.184 = **{A['J']:.1f} J/cm²**.

D<sub>B</sub> = √(5.12 × 10<sup>5</sup> × {aV:g} × {aI:g} × {at:g} ÷ 1.2) = **{A['Db']:,.0f} mm**, so anyone closer than {A['Db'] / 1000:.2f} m during a fault is above the burn threshold.

![Line chart of Lee incident energy against working distance from 300 to 4500 mm at 33 kV and 10 kA for clearing times of 50, 100 and 200 ms, with the 1.2 cal/cm2 threshold and the 100 ms boundary marked](/charts/arc-flash-incident-energy-vs-distance.svg)

The curves drop steeply over the first metre and then flatten towards the dashed 1.2 cal/cm² line. Each doubling of the clearing time doubles every point on its curve, but the boundary moves out only by √2, because energy falls with distance squared.

## Clearing time is the lever that matters most

Inshaw and Wilson stress that incident energy is directly proportional to arc clearing time, so reducing the arcing time is very beneficial. The table holds the voltage at {aV:g} kV and the working distance at {aD:g} mm:

| Clearing time | E at 5 kA (cal/cm²) | E at 10 kA (cal/cm²) | E at 20 kA (cal/cm²) | Boundary at 10 kA |
|---|---|---|---|---|
{taba}
Going from a {at * 1000:g} ms clearing time to a 500 ms backup time multiplies the incident energy by {A05['E'] / A['E']:.0f}, from {A['E']:.1f} to {A05['E']:.1f} cal/cm². The fault current has the same linear effect, so a lower fault level from a high impedance transformer helps just as much as faster clearing, provided the protection still operates quickly at the lower current. The [transformer short circuit calculator](/electrical/transformer-short-circuit/) gives the bolted fault current at a transformer secondary.

![Line chart of arc flash boundary in metres against arc clearing time from 0 to 1 s at 33 kV for fault currents of 5, 10 and 20 kA, rising with the square root of time](/charts/arc-flash-boundary-vs-clearing-time.svg)

The boundary grows with the square root of time and current, so it rises fastest at short clearing times. At 20 kA and one second it reaches {lee(aV, 20, 1.0, aD)['Db'] / 1000:.1f} m, so the clearing time used for the study must be the one that actually applies, including any backup protection that might clear the fault.

## Before you put the number on a label

- **Check the voltage.** Under 15 kV, use the IEEE 1584 empirical model; this result is only an upper bound.
- **Use the clearing time of the device that really clears the fault**, including breaker opening time, at the arcing current, not the bolted current.
- **Set the working distance for the task.** Inshaw and Wilson note 18 inches for low voltage work, with medium voltage distances set from procedures and equipment configuration.
- **Remember the open air assumption.** The model has no term for the enclosure, the electrode gap or the arc voltage, so it cannot tell a switchgear cubicle from an outdoor bus.
- **Recheck after changes** to protection settings, transformer size or source fault level.
''')
print(len(DONE), 'pages:', ' '.join(DONE))
