"""Batch daily/2026-12-29 (goes live 2026-12-29 at 07:30 IST): 2 calculators.
Ultrasonic transit-time flow (engineering) and thermowell wake frequency screening (engineering).
Every table, figure and worked example is computed here from the calculator defaults.
Shapes: deep analysis, formula first, worked readings, a computed profile factor table, a figure plus a liquids table,
ending on advice (ultrasonic); comparison, opening on the 1974 rule against the 2010 standard, then the formulas,
the worked well checked against a published result, two figures, ending on an outlook of what the screen misses
(thermowell).

Sources opened in this run:
- arXiv 2511.19310 (transit-time flow in partially filled pipes): v = L (t_down - t_up) / (2 t_up t_down cos theta);
  flow profile correction factor defined as area mean velocity over the mean velocity along the acoustic chord.
- Engineering ToolBox, speed of sound in liquids: water 0 degC 1402, 20 degC 1482 m/s; sea water 3.5 % 20 degC 1522;
  ethanol 20 degC 1159; methanol 20 degC 1116; kerosene 1324; lubricating oil 25 degC 1461; glycerol 25 degC 1920 m/s.
- AZoM, grade 316L: density 8000 kg/m3, elastic modulus 193 GPa for 316/L/H.
- Emerson Rosemount white paper on thermowell calculations: 1974 fixed Strouhal number 0.22, TW-2010 lets designers
  conservatively use 0.22; cantilever model with corrections for added fluid mass, sensor mass, non-uniform profile and
  mounting compliance; 1974 ratio limit 0.8; fs < 0.8 fn,c and in-line 2 fs < 0.8 fn,c; Scruton number below 2.5 means
  the in-line resonance must be evaluated; Monju (1995) failed by in-line resonance with a 1974-designed well;
  TW-2010 released July 2010; four criteria (frequency, dynamic stress, static stress, hydrostatic pressure);
  low-velocity exemption below 0.64 m/s with other geometric conditions.
- WIKA WP017 white paper: TW-2016 calculator example, 4 m/s, root 25 mm, tip 19 mm, bore 6.6 mm, insertion 250 mm,
  316L, Ns 0.22, fs 46 Hz, fn,c 289 Hz, ratio 0.16, ratio limit 0.8, passed.
- ABB TD/TP-002: frequency ratio must be 0.8 or lower, the standard demands 20 % margin, many engineers use 25 to 30 %.
"""
import sys, math, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from page import page
from ib import intro as _intro
from svgchart import line_chart
D = '2026-12-29'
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


# ---------------------------------------------------------------- ultrasonic transit time
def us(D_mm, th_deg, tu_us, td_us, k):
    Dm, th, tu, td = D_mm / 1000, math.radians(th_deg), tu_us * 1e-6, td_us * 1e-6
    L = Dm / math.sin(th)
    c = L / 2 * (1 / td + 1 / tu)
    vp = L / (2 * math.cos(th)) * (tu - td) / (tu * td)
    v = k * vp
    Q = v * math.pi / 4 * Dm ** 2
    return dict(L=L, c=c, vp=vp, v=v, Q=Q, dt=(tu - td) * 1e9, X=L * math.cos(th))


def times(D_mm, th_deg, c, vp):
    """forward model: transit times (s) for path-average velocity vp."""
    th = math.radians(th_deg)
    L = D_mm / 1000 / math.sin(th)
    return L / (c - vp * math.cos(th)), L / (c + vp * math.cos(th))


def kfac(n):
    # power law u = umax (1 - r/R)^(1/n): line mean along a diameter n/(n+1), area mean 2n^2/((n+1)(2n+1))
    line = n / (n + 1)
    area = 2 * n * n / ((n + 1) * (2 * n + 1))
    return area / line


UD, UTH, UTU, UTD = 200.0, 45.0, 191.07, 190.70
UK = round(kfac(7), 3)
u = us(UD, UTH, UTU, UTD, UK)
print('us', u, u['Q'] * 3600)
# laminar parabolic profile: line mean 2/3, area mean 1/2
k_lam = 0.5 / (2 / 3)
assert abs(k_lam - 0.75) < 1e-12
# check forward model round trip
tu_, td_ = times(UD, UTH, u['c'], u['vp'])
assert abs(tu_ * 1e6 - UTU) < 1e-6 and abs(td_ * 1e6 - UTD) < 1e-6
rows_k = ''
for n in (5, 6, 7, 8, 9, 10):
    kk = kfac(n)
    rows_k += f'| 1/{n} | {n / (n + 1):.4f} | {2 * n * n / ((n + 1) * (2 * n + 1)):.4f} | {kk:.4f} | {(1 / kk - 1) * 100:.1f}% |\n'
err_lam = (UK / k_lam - 1) * 100

LIQ = [('Water, 0 °C', 1402), ('Water, 20 °C', 1482), ('Sea water 3.5%, 20 °C', 1522), ('Lubricating oil, 25 °C', 1461),
       ('Kerosene', 1324), ('Ethanol, 20 °C', 1159), ('Methanol, 20 °C', 1116), ('Glycerol, 25 °C', 1920)]
VV = 2.0
rows_liq = ''
for name, c in LIQ:
    tu1, td1 = times(UD, UTH, c, VV)
    rows_liq += f'| {name} | {c:,} | {td1 * 1e6:.2f} µs | {tu1 * 1e6:.2f} µs | {(tu1 - td1) * 1e9:.0f} ns |\n'
tw, dw = times(UD, UTH, 1482, VV)
tg, dg = times(UD, UTH, 1920, VV)
ratio_wg = (tw - dw) / (tg - dg)

# figure: time difference against mean velocity for four pipe sizes, water 20 degC, 45 degrees, k from 1/7 law
SIZES = [50, 100, 200, 500]
ser = []
for Dm in SIZES:
    pts = []
    for i in range(0, 51):
        vm = i * 0.1
        a, b = times(Dm, UTH, 1482, vm / UK)
        pts.append((vm, (a - b) * 1e9))
    ser.append((f'D = {Dm} mm', pts))
# point check: the example (200 mm) at its mean velocity
a, b = times(UD, UTH, u['c'], u['vp'])
assert abs((a - b) * 1e9 - u['dt']) < 1e-6
a50, b50 = times(50, UTH, 1482, 0.1 / UK)
dt50 = (a50 - b50) * 1e9
a500, b500 = times(500, UTH, 1482, 5 / UK)
line_chart('ultrasonic-transit-time-difference-vs-velocity',
           'Transit time difference grows with pipe size and flow velocity',
           'Mean flow velocity (m/s), water at 20 °C, 45° path', 'Upstream minus downstream time (ns)',
           ser, xticks=[0, 1, 2, 3, 4, 5], yticks=[0, 500, 1000, 1500, 2000, 2500], xlim=(0, 5), ylim=(0, 2500),
           notes=[('point', u['v'], u['dt'], ''), ('text', 1.8, 460, f"Example {u['dt']:.0f} ns")], legend_xy=(86, 70))

P('engineering', 'ultrasonic-flow-meter-calculator', f'''
title: Ultrasonic Flow Meter Calculator (Transit Time Method)
description: Calculate flow velocity, volumetric flow and speed of sound from the upstream and downstream transit times of an ultrasonic flow meter path.
category: engineering
{intro("A transit-time meter sends sound pulses diagonally across a pipe, with and against the flow, and the small difference between the two travel times gives the velocity. This ultrasonic flow meter calculator turns the two transit times, pipe diameter and path angle into path velocity, mean velocity, flow rate and the speed of sound in the liquid.",
       "Instrument engineers use it to check a meter reading by hand, understand [how ultrasonic flow meters work](ib:how-ultrasonic-flow-meter-works) and judge whether a small line gives a measurable time difference.", 'ultrasonic flow meter calculator')}
keywords: [ultrasonic flow meter calculator, transit time flow meter calculation, transit time ultrasonic flow formula, ultrasonic flow velocity calculation, time of flight flow meter, clamp on ultrasonic flow calculation]
published: {D}
updated: {D}
variables:
  - {{ id: D, label: Pipe inside diameter, family: length, unit: mm, imperialUnit: in, default: {UD:g}, min: 0 }}
  - {{ id: th, label: Path angle to the pipe axis, family: angle, unit: deg, default: {UTH:g}, min: 1, max: 89 }}
  - {{ id: tu, label: Upstream transit time (against the flow), family: seconds, unit: us, default: {UTU:g}, min: 0 }}
  - {{ id: td, label: Downstream transit time (with the flow), family: seconds, unit: us, default: {UTD:g}, min: 0 }}
  - {{ id: k, label: Profile correction factor, default: {UK:g}, min: 0, help: 'Area mean velocity divided by path mean velocity. About 0.93 for a fully developed turbulent profile (1/7 power law), 0.75 for laminar flow.' }}
  - {{ id: L, label: Acoustic path length in the liquid, family: length, unit: mm, imperialUnit: in, decimals: 2 }}
  - {{ id: dt, label: Time difference, family: seconds, unit: ns, decimals: 1 }}
  - {{ id: c, label: Speed of sound in the liquid, family: velocity, unit: ms, imperialUnit: fts, decimals: 1 }}
  - {{ id: vp, label: Path mean velocity, family: velocity, unit: ms, imperialUnit: fts, decimals: 4 }}
  - {{ id: v, label: Mean flow velocity, family: velocity, unit: ms, imperialUnit: fts, decimals: 4 }}
  - {{ id: Q, label: Volumetric flow rate, family: flow, unit: m3h, imperialUnit: gpm, decimals: 2 }}
equations:
  - L = D / sin(th)
  - dt = tu - td
  - c = L / 2 * (1 / td + 1 / tu)
  - vp = L / (2 * cos(th)) * (tu - td) / (tu * td)
  - v = k * vp
  - Q = v * pi / 4 * D^2
faq:
  - q: Why does the meter need the angle?
    a: "Only the part of the velocity along the sound path changes the travel time, and that part is v cos θ. The angle also sets how long the path is for a given diameter, so a wrong angle shifts both the path length and the projection."
related: [engineering/magnetic-flow-meter-sizing-calculator, engineering/pipe-flow-velocity, engineering/reynolds-number, physics/speed-of-sound, engineering/ultrasonic-level, physics/doppler-effect]
''', f'''
## Two travel times, one velocity

A pulse going downstream rides with the flow, so it arrives sooner than one going upstream along the same path. If the sound speed in the liquid is c and the path makes an angle θ with the pipe axis, the two times over a path of length L are t<sub>down</sub> = L ÷ (c + v cos θ) and t<sub>up</sub> = L ÷ (c − v cos θ). Taking the reciprocals and subtracting removes c completely:

<p class="formula">v<sub>path</sub> = L ÷ (2 cos θ) × (t<sub>up</sub> − t<sub>down</sub>) ÷ (t<sub>up</sub> × t<sub>down</sub>)</p>

This is the same equation given in a 2025 arXiv paper on transit-time metering (its eq. 2). Adding the reciprocals instead removes the velocity and returns the speed of sound, a free diagnostic:

<p class="formula">c = L ÷ 2 × (1 ÷ t<sub>down</sub> + 1 ÷ t<sub>up</sub>) &nbsp;&nbsp; L = D ÷ sin θ &nbsp;&nbsp; Q = k × v<sub>path</sub> × π D² ÷ 4</p>

Because c cancels, a change of liquid temperature, and so of sound speed, does not enter the velocity equation. Doppler meters work on reflections instead, as set out in [transit time versus Doppler meters](ib:transit-time-vs-doppler-ultrasonic-flow-meter).

## Reading {UTU:g} and {UTD:g} µs on a {UD:g} mm line

A single diametral path at {UTH:g}° on a {UD:g} mm bore reports t<sub>up</sub> = {UTU:g} µs and t<sub>down</sub> = {UTD:g} µs.

1. Path length: L = {UD / 1000:g} ÷ sin {UTH:g}° = **{u['L'] * 1000:.2f} mm**, with an axial offset of {u['X'] * 1000:.2f} mm between the transducers
2. Time difference: {UTU:g} − {UTD:g} = **{u['dt']:.0f} ns**
3. Speed of sound: {u['L']:.5f} ÷ 2 × (1 ÷ {UTD:g} µs + 1 ÷ {UTU:g} µs) = **{u['c']:.1f} m/s**, which matches water at 20 °C (1482 m/s in the Engineering ToolBox table)
4. Path velocity: {u['L']:.5f} ÷ (2 × cos {UTH:g}°) × {u['dt'] * 1e-9:.2e} ÷ ({UTU:g} × {UTD:g} × 10⁻¹²) = **{u['vp']:.4f} m/s**
5. Mean velocity: {UK:g} × {u['vp']:.4f} = **{u['v']:.4f} m/s**
6. Flow: {u['v']:.4f} × π ÷ 4 × {UD / 1000:g}² = {u['Q']:.5f} m³/s = **{u['Q'] * 3600:.1f} m³/h**

The whole flow rate rests on a difference of {u['dt']:.0f} ns between two times near 191 µs, about {u['dt'] / (UTU * 1000) * 100:.2f}% of either reading.

## Why the profile factor is not 1

A diametral path averages the velocity along a line through the centre, where the liquid moves fastest, while the flow rate needs the average over the whole cross section. The paper defines the flow profile correction factor exactly that way, as area mean velocity over chord mean velocity. For a laminar parabolic profile the line average along a diameter is 2/3 of the centre velocity and the area average is 1/2, so k = **{k_lam:g}**. For turbulent flow the power-law profile u = u<sub>max</sub>(1 − r/R)<sup>1/n</sup> gives the values below (computed here from that profile; real meters calibrate this against Reynolds number):

| Profile exponent | Line mean ÷ u<sub>max</sub> | Area mean ÷ u<sub>max</sub> | k | Error if k = 1 is used |
|---|---|---|---|---|
{rows_k}
The default k = {UK:g} is the 1/7 power law. Using it on a laminar flow overstates the flow by {err_lam:.0f}%, so a viscous oil at low velocity needs its own factor.

## Nanoseconds decide the low end

![Line chart of upstream minus downstream transit time in nanoseconds against mean flow velocity from 0 to 5 m/s for water, with straight lines for pipe diameters of 50, 100, 200 and 500 mm; the 500 mm line reaches about {(a500 - b500) * 1e9:,.0f} ns at 5 m/s while the 50 mm line stays near the bottom, and the {UD:g} mm example is marked at {u['dt']:.0f} ns](/charts/ultrasonic-transit-time-difference-vs-velocity.svg)

At a fixed angle the time difference grows with diameter and velocity in proportion, roughly 2 D v cot θ ÷ c². The steep 500 mm line is easy to measure; the 50 mm line is the problem. At 0.1 m/s in a 50 mm water line the meter has to resolve **{dt50:.1f} ns**, A path that crosses the pipe more than once lengthens L and multiplies Δt by the number of crossings.

The liquid matters even more, because Δt falls with the square of the sound speed. Same pipe, angle and a 2 m/s path velocity, using sound speeds from the Engineering ToolBox:

| Liquid | Sound speed (m/s) | t<sub>down</sub> | t<sub>up</sub> | Δt |
|---|---|---|---|---|
{rows_liq}
Glycerol gives only 1/{ratio_wg:.2f} of the water time difference; in practice its viscosity also pushes the flow toward the laminar factor above.

## Where the transit-time method fits

- **Full pipes.** The equations assume the whole path is liquid of one sound speed; a part-full pipe changes the path and needs its own correction, which is the subject of the arXiv paper.
- **Use the c reading as a check.** If the computed sound speed drifts far from the liquid's known value, suspect a wrong diameter, angle or wall setting before suspecting the flow.
- **Know which k the meter uses.** Compare like with like when checking a meter reading by hand, and expect a change of profile after bends; the [ultrasonic flow meter troubleshooting notes](ib:ultrasonic-flow-meter-troubleshooting) cover installation effects.
- **Small lines, low flows.** Estimate Δt with this calculator first; if it is only a few nanoseconds, plan a multi-traverse mount or a different meter type.
''')

# ---------------------------------------------------------------- thermowell wake frequency
# first root of cos(x) cosh(x) = -1 (clamped-free beam, first mode), by bisection
lo, hi = 1.5, 2.5
for _ in range(200):
    mid = (lo + hi) / 2
    if (math.cos(lo) * math.cosh(lo) + 1) * (math.cos(mid) * math.cosh(mid) + 1) <= 0:
        hi = mid
    else:
        lo = mid
BL = (lo + hi) / 2
print('beta L', BL)
assert abs(BL - 1.8751) < 1e-4


def tw(V, B_mm, d_mm, L_mm, E_GPa, rho, Ns):
    B, d, L, E = B_mm / 1000, d_mm / 1000, L_mm / 1000, E_GPa * 1e9
    fs = Ns * V / B
    I = math.pi * (B ** 4 - d ** 4) / 64
    m = rho * math.pi * (B ** 2 - d ** 2) / 4
    fn = BL ** 2 / (2 * math.pi * L ** 2) * math.sqrt(E * I / m)
    fn2 = BL ** 2 / (2 * math.pi * L ** 2) * math.sqrt(E * (B ** 2 + d ** 2) / (16 * rho))
    assert abs(fn - fn2) < 1e-9 * fn
    return dict(fs=fs, fn=fn, r=fs / fn, ri=2 * fs / fn, Vmax=0.8 * fn * B / Ns, Vmi=0.4 * fn * B / Ns, I=I, m=m)


TV, TB, Td, TL, TE, TR, TN = 4.0, 19.0, 6.6, 250.0, 193.0, 8000.0, 0.22
t = tw(TV, TB, Td, TL, TE, TR, TN)
print('tw', t)
WIKA_fn, WIKA_fs, WIKA_r = 289, 46, 0.16
assert round(t['fs']) == WIKA_fs

# table: ratio across lengths and velocities
LENS = [150, 200, 250, 300, 400, 500]
VELS = [1, 2, 4, 8]
rows_r = ''
for Lm in LENS:
    cells = []
    for V in VELS:
        rr = tw(V, TB, Td, Lm, TE, TR, TN)['r']
        cells.append(f'{rr:.2f}' + (' ✗' if rr >= 0.8 else (' (in-line)' if 2 * rr >= 0.8 else '')))
    rows_r += f'| {Lm} mm | {tw(1, TB, Td, Lm, TE, TR, TN)["fn"]:.0f} Hz | ' + ' | '.join(cells) + ' |\n'

# figure 1: shedding frequency vs velocity with the two limits for the example well
xs = [i * 0.25 for i in range(0, 97)]
fsl = [(x, TN * x / (TB / 1000)) for x in xs]
assert abs(dict(fsl)[TV] - t['fs']) < 1e-9
line_chart('thermowell-shedding-frequency-vs-velocity',
           'Vortex shedding frequency against the thermowell limits',
           'Fluid velocity (m/s)', 'Frequency (Hz)',
           [('Shedding frequency fs (Ns = 0.22, 19 mm tip)', fsl)],
           xticks=[0, 4, 8, 12, 16, 20, 24], yticks=[0, 50, 100, 150, 200, 250, 300], xlim=(0, 24), ylim=(0, 300),
           notes=[('hline', 0.8 * t['fn'], f"0.8 fn = {0.8 * t['fn']:.0f} Hz (transverse limit)"),
                  ('hline', 0.4 * t['fn'], f"0.4 fn = {0.4 * t['fn']:.0f} Hz (in-line limit)"),
                  ('point', TV, t['fs'], ''), ('text', 11.5, 35, f"Example: {t['fs']:.1f} Hz at {TV:g} m/s")],
           legend_xy=(86, 60))

# figure 2: maximum velocity vs unsupported length for three tip diameters (transverse 0.8 limit)
ser2 = []
for Bm in (16.0, 19.0, 22.0):
    ser2.append((f'Tip {Bm:g} mm', [(Lm, tw(1, Bm, Td, Lm, TE, TR, TN)['Vmax']) for Lm in range(150, 601, 10)]))
assert abs(dict(ser2[1][1])[250] - t['Vmax']) < 1e-9
line_chart('thermowell-maximum-velocity-vs-length',
           'Velocity at which fs reaches 0.8 fn falls fast with length',
           'Unsupported length L (mm)', 'Maximum fluid velocity (m/s)',
           ser2, xticks=[150, 200, 300, 400, 500, 600], yticks=[0, 10, 20, 30, 40, 50, 60], xlim=(150, 600), ylim=(0, 60),
           notes=[('point', TL, t['Vmax'], ''), ('text', 430, 22, f"Example well, L = {TL:g} mm: {t['Vmax']:.1f} m/s")], legend_xy=(560, 70))
v_400 = tw(1, TB, Td, 400, TE, TR, TN)['Vmax']
v_500 = tw(1, TB, Td, 500, TE, TR, TN)['Vmax']

P('engineering', 'thermowell-wake-frequency-calculator', f'''
title: Thermowell Wake Frequency Calculator (Screening Check)
description: Screen a thermowell for flow-induced vibration by comparing vortex shedding frequency with the natural frequency against the 0.8 and in-line limits.
category: engineering
{intro("Fluid flowing past a thermowell sheds vortices that push the well from side to side and back and forth. This thermowell wake frequency calculator compares that shedding frequency with the natural frequency of the well as a cantilever and reports the frequency ratio.",
       "Instrument and piping engineers use it as a quick first screen when choosing an [immersion length](ib:thermowell-u-length-wake-frequency), before running the full ASME PTC 19.3 TW check on the final design.", 'thermowell wake frequency calculator')}
keywords: [thermowell wake frequency calculator, thermowell calculation, wake frequency calculation, thermowell natural frequency, ASME PTC 19.3 frequency ratio, thermowell vibration, strouhal frequency thermowell]
published: {D}
updated: {D}
variables:
  - {{ id: V, label: Fluid velocity, family: velocity, unit: ms, imperialUnit: fts, default: {TV:g}, min: 0 }}
  - {{ id: B, label: Tip outside diameter, family: length, unit: mm, imperialUnit: in, default: {TB:g}, min: 0, help: 'For a tapered well use the tip diameter; the uniform tip model gives a lower natural frequency than the taper.' }}
  - {{ id: d, label: Bore diameter, family: length, unit: mm, imperialUnit: in, default: {Td:g}, min: 0 }}
  - {{ id: L, label: Unsupported length, family: length, unit: mm, imperialUnit: in, default: {TL:g}, min: 0 }}
  - {{ id: E, label: Elastic modulus (GPa), default: {TE:g}, min: 0, help: '193 GPa for 316 stainless steel at room temperature. Use the value at the process temperature when known.' }}
  - {{ id: rho, label: Thermowell material density, family: density, unit: kgm3, default: {TR:g}, min: 0 }}
  - {{ id: Ns, label: Strouhal number, default: {TN:g}, min: 0 }}
  - {{ id: fs, label: Vortex shedding (wake) frequency, family: frequency, unit: Hz, decimals: 1 }}
  - {{ id: fn, label: Natural frequency (uniform cantilever), family: frequency, unit: Hz, decimals: 1 }}
  - {{ id: r, label: Frequency ratio fs ÷ fn (limit 0.8), decimals: 3 }}
  - {{ id: ri, label: In-line ratio 2 fs ÷ fn (limit 0.8), decimals: 3 }}
  - {{ id: Vmax, label: Velocity at which fs ÷ fn reaches 0.8, family: velocity, unit: ms, imperialUnit: fts, decimals: 2 }}
equations:
  - fs = Ns * V / B
  - fn = 1.8751^2 / (2 * pi * L^2) * sqrt(E * 1e9 * (B^2 + d^2) / (16 * rho))
  - r = fs / fn
  - ri = 2 * fs / fn
  - Vmax = 0.8 * fn * B / Ns
chart: {{ x: L, y: r, from: 100, to: 600 }}
faq:
  - q: Should I use this result to approve a thermowell?
    a: "No. It is a screening check of the frequency criterion only. The full ASME PTC 19.3 TW evaluation adds correction factors to the natural frequency and checks dynamic stress, static stress and pressure, which this calculator does not."
  - q: Does a velocity collar or support fix a failing ratio?
    a: "A support near the tip shortens the effective unsupported length, and the natural frequency rises with 1 ÷ L², so it can. The cheaper first options are a shorter well or a larger tip diameter, both visible in the table above."
related: [engineering/vortex-shedding-frequency, engineering/reynolds-number, engineering/beam-deflection, engineering/pipe-flow-velocity, engineering/pt100-resistance]
''', f'''
## The 1974 rule against the 2010 standard

The frequency check comes in two generations, the 1974 edition of ASME PTC 19.3 and the TW-2010 standard that replaced its thermowell method. Emerson's white paper on thermowell calculations sets out the differences:

| Item | PTC 19.3 (1974) | PTC 19.3 TW-2010 |
|---|---|---|
| Strouhal number | Fixed at 0.22 | Varies with Reynolds number; 0.22 allowed as a conservative value |
| Natural frequency | Simple formula with loosely defined terms | Cantilever beam with corrections for added fluid mass, sensor mass, tapered profile and mounting compliance |
| Frequency limit | fs ÷ fn not above 0.8 | fs < 0.8 f<sub>n,c</sub>; in-line resonance checked as 2 fs < 0.8 f<sub>n,c</sub> when the Scruton number is below 2.5 |
| Further criteria | Not part of this comparison | Dynamic stress, static stress and hydrostatic pressure limits |

The change was driven by failures. Emerson cites the Monju reactor leak in 1995: the well was designed to the 1974 rules, yet it failed through in-line resonance, which that edition did not consider. TW-2010 was released in July 2010; the [ASME PTC 19.3 TW-2016 overview](ib:thermowell-design-standard-asme-ptc-19-3-tw-2016) covers the later edition. This calculator reproduces the frequency part of both, with a simplified natural frequency.

## Shedding frequency and natural frequency in two lines

<p class="formula">f<sub>s</sub> = N<sub>s</sub> V ÷ B &nbsp;&nbsp;&nbsp; f<sub>n</sub> = (1.8751² ÷ 2π L²) √(E I ÷ m)</p>

N<sub>s</sub> is the Strouhal number, V the fluid velocity and B the tip diameter. The second equation is the first bending mode of a uniform cantilever: 1.8751 is the first root of cos x cosh x = −1 (computed here as {BL:.5f}). For a tube of outside diameter B and bore d, I = π(B⁴ − d⁴) ÷ 64 and m = ρ π(B² − d²) ÷ 4, which simplifies to

<p class="formula">f<sub>n</sub> = (1.8751² ÷ 2π L²) √(E (B² + d²) ÷ 16 ρ)</p>

so the natural frequency falls with the square of the unsupported length and does not depend on how thick the wall is beyond the B² + d² term.

## A {TL:g} mm well in {TV:g} m/s flow

Take a 316 stainless steel well (E = {TE:g} GPa and ρ = {TR:g} kg/m³, the AZoM values for 316 grades) with a {TB:g} mm tip, {Td:g} mm bore and {TL:g} mm unsupported length, at {TV:g} m/s.

1. Shedding frequency: 0.22 × {TV:g} ÷ {TB / 1000:g} = **{t['fs']:.1f} Hz**
2. Natural frequency: 1.8751² ÷ (2π × {TL / 1000:g}²) × √({TE:g}e9 × ({TB / 1000:g}² + {Td / 1000:g}²) ÷ (16 × {TR:g})) = **{t['fn']:.1f} Hz**
3. Ratio: {t['fs']:.1f} ÷ {t['fn']:.1f} = **{t['r']:.3f}**, well under 0.8
4. In-line ratio: 2 × {t['fs']:.1f} ÷ {t['fn']:.1f} = **{t['ri']:.3f}**, also under 0.8
5. Velocity at which the ratio would reach 0.8: **{t['Vmax']:.1f} m/s**

WIKA's white paper runs a similar well (19 mm tip, 25 mm root, 6.6 mm bore, 250 mm insertion, 316L, 4 m/s) through its TW-2016 calculator and reports f<sub>s</sub> = {WIKA_fs} Hz, f<sub>n,c</sub> = {WIKA_fn} Hz and a ratio of {WIKA_r}. The shedding frequency matches; the natural frequency here is {(1 - t['fn'] / WIKA_fn) * 100:.0f}% lower because the uniform model ignores the stiffer 25 mm root. Ignoring the taper errs on the safe side, but the added fluid mass and mounting compliance that the standard also applies push the other way.

![Line chart of vortex shedding frequency against fluid velocity from 0 to 24 m/s for a 19 mm tip, a straight line rising from 0, crossing a horizontal line at 0.4 fn = {0.4 * t['fn']:.0f} Hz and then 0.8 fn = {0.8 * t['fn']:.0f} Hz, with the 4 m/s example marked at {t['fs']:.1f} Hz](/charts/thermowell-shedding-frequency-vs-velocity.svg)

The figure shows the margin as velocity rises: the shedding line crosses the in-line limit at {t['Vmi']:.1f} m/s and the transverse limit at {t['Vmax']:.1f} m/s, both far above the {TV:g} m/s design point.

## Length is the lever

Frequency ratio fs ÷ fn for the same {TB:g} mm by {Td:g} mm section (✗ above 0.8; "in-line" where 2 fs ÷ fn reaches 0.8):

| Unsupported length | f<sub>n</sub> | 1 m/s | 2 m/s | 4 m/s | 8 m/s |
|---|---|---|---|---|---|
{rows_r}
![Line chart of the velocity at which the frequency ratio reaches 0.8 against unsupported length from 150 to 600 mm for tip diameters of 16, 19 and 22 mm; all three curves fall steeply, from over 40 m/s at 150 mm to under 10 m/s at 600 mm, with the example marked at {t['Vmax']:.1f} m/s](/charts/thermowell-maximum-velocity-vs-length.svg)

Doubling the length cuts the allowed velocity to a quarter, while a bigger tip helps only in proportion. For the {TB:g} mm tip the limit drops from {t['Vmax']:.1f} m/s at 250 mm to {v_400:.1f} m/s at 400 mm and {v_500:.1f} m/s at 500 mm, which is why long wells in fast steam or gas lines are the classic failure case.

## What this screen does not tell you

- **Margin policy.** ABB's note says the standard demands a 20% margin, which is the 0.8 limit, and that many engineers ask for 25 to 30%.
- **Low-velocity exemption.** Emerson lists conditions under which TW-2010 waives the frequency check, starting with velocity below 0.64 m/s, plus wall, length, diameter and material limits that must all hold.
- **Stress and pressure.** A ratio that passes still needs the dynamic stress, static stress and pressure checks of the full standard.
- **Passing through in-line resonance.** Emerson lists five conditions that must all hold for a well to be allowed to operate through it, the first being that the process fluid is a gas, and another that the peak stress at resonance stays below the fatigue limit.
''')

print(len(DONE), 'pages:', ' '.join(DONE))
