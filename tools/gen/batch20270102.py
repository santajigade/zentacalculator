"""Batch daily/2027-01-02 (goes live 2027-01-02 at 07:30 IST): 2 calculators.
1. AWG wire gauge calculator (electrical). Shape: comparison, opening on the geometric series, then the exact
   numbers against the shop rules of thumb, a worked example, the full gauge table and a figure, ending on common
   mistakes.
2. Op amp slew rate calculator (electronics). Shape: deep analysis, starting from where a sine is steepest, then a
   worked example, a waveform figure of slew limiting, a bandwidth table and figure, and ending on a decision table
   of the slew rate common signals need.
Every table, figure and worked example is computed here from the calculator defaults.

Sources opened in this run:
- RF Cafe, Copper wire gauge table (rfcafe.com/references/electrical/wire-cu.htm): "By definition, 36 AWG is 0.0050
  inches in diameter, and 0000 (four-ought) is 0.4600 inches in diameter"; 39 steps from 36 to 0000; ASTM B 258-02
  defines the ratio between successive sizes as the 39th root of 92, about 1.1229322; "a change of 3 wire sizes
  represents approximately a doubling (or halving) of cross-sectional area"; 0 is n = 0, 00 is n = -1, 000 is
  n = -2, 0000 is n = -3.
- UCSB Physics 13 handout, AWG (physics.ucsb.edu/~phys13/lipman/handouts/awg.pdf): D36 = 0.005 in = 0.127 mm,
  Dn = D36 x 92^((36-n)/39), n negative for 00 and larger; resistivity of copper 1.678e-8 ohm m at 20 C.
- Analog Devices MT-045 (Rev.0, 10/08), Op amp bandwidth: slew rate is the maximum rate of change of voltage at the
  output; FPBW = slew rate / (2 pi Vp), the maximum frequency at which slew limiting does not occur for rated output;
  a 1 V peak, 1 MHz sine needs at least 6.28 V/us; designers choose an op amp with SR in excess of this figure since
  real op amps show increasing distortion before the slew limit; FPBW and SR depend somewhat on supply voltage and
  load, particularly capacitive load.
- TI SLOA332A section 6: SR = VPP x pi x f; if the slew rate is not high enough the sine wave becomes triangular with
  a reduced amplitude.
"""
import sys, math, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from page import page
from ib import intro as _intro
from svgchart import line_chart
D = '2027-01-02'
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


# ---------------------------------------------------------------- AWG
RHO = 1.724e-8  # ohm m, the annealed copper value the site's wire resistance calculator uses
R92 = 92 ** (1 / 39)


def awg(n, rho=RHO):
    d = 0.127e-3 * 92 ** ((36 - n) / 39)  # m
    a = math.pi / 4 * d ** 2  # m2
    cmil = (d / 25.4e-6) ** 2
    rkm = rho / a * 1000
    r1k = rho / a * 304.8
    return d, a, cmil, rkm, r1k


def gname(n):
    return {0: '0 (1/0)', -1: '00 (2/0)', -2: '000 (3/0)', -3: '0000 (4/0)'}.get(n, str(n))


N0 = 12
d0, a0, c0, rk0, rf0 = awg(N0)
print('awg12', d0 * 1e3, a0 * 1e6, c0, rk0, rf0)
assert abs(awg(36)[0] - 0.127e-3) < 1e-12 and abs(awg(-3)[0] / 25.4e-3 - 0.46) < 1e-9

rows = ''
for n in [-3, -2, -1, 0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 30, 36, 40]:
    d, a, c, rk, rf = awg(n)
    rows += f'| {gname(n)} | {d * 1e3:.3f} | {d / 25.4e-6:.1f} | {a * 1e6:.4g} | {c:,.0f} | {rk:.4g} | {rf:.4g} |\n'

# rule of thumb comparison
rule = ''
for steps, claim, exact, kind in [
        (3, 'area doubles', R92 ** 6, 'area'), (6, 'diameter doubles', R92 ** 6, 'diameter'),
        (6, 'area four times', R92 ** 12, 'area'), (10, 'area ten times', R92 ** 20, 'area'),
        (1, 'area up about 26%', R92 ** 2, 'area')]:
    if steps == 3:
        exact = R92 ** 6
    elif steps == 6 and kind == 'diameter':
        exact = R92 ** 6
    rule += f'| {steps} gauge{"s" if steps > 1 else ""} larger | {claim} | {exact:.4f} | {abs(exact / {"area doubles": 2, "diameter doubles": 2, "area four times": 4, "area ten times": 10, "area up about 26%": 1.26}[claim] - 1) * 100:.2f}% |\n'
E3 = R92 ** 6
E10 = R92 ** 20

# figure: area on log scale against gauge
pts_a = [(n, math.log10(awg(n)[1] * 1e6)) for n in range(-3, 41)]
pts_r = [(n, math.log10(awg(n)[3])) for n in range(-3, 41)]
assert abs(dict(pts_a)[12] - math.log10(a0 * 1e6)) < 1e-12
yt = [-2, -1, 0, 1, 2, 3]
ylab = {-2: '0.01', -1: '0.1', 0: '1', 1: '10', 2: '100', 3: '1000'}
line_chart('awg-area-and-resistance-per-km-vs-gauge',
           'Copper area and resistance per km across AWG 0000 to 40',
           'AWG number (0000 = −3, 000 = −2, 00 = −1)', 'mm² or Ω/km (log scale)',
           [('Cross-section area (mm²)', pts_a), ('Resistance at 20 °C (Ω/km)', pts_r)],
           xticks=[-3, 0, 5, 10, 15, 20, 25, 30, 35, 40], yticks=yt, xlim=(-3, 40), ylim=(-2.5, 3.5),
           ylabels=ylab,
           notes=[('vline', 12, f'12 AWG: {a0 * 1e6:.3f} mm², {rk0:.2f} Ω/km'),
                  ('point', 12, math.log10(a0 * 1e6), ''), ('point', 12, math.log10(rk0), '')],
           legend_xy=(90, 300))

P('electrical', 'awg-wire-gauge-calculator', f'''
title: AWG Wire Gauge Calculator (AWG to mm², Diameter, Ω/km)
description: Convert any AWG wire gauge from 0000 to 40 to diameter in mm and inches, area in mm² and circular mils, and copper resistance per km and per 1000 ft.
category: electrical
{intro("American wire gauge numbers run backwards and do not map neatly onto metric cable sizes. This AWG wire gauge calculator turns any gauge from 0000 to 40 into diameter, cross-section in mm² and circular mils, and copper resistance per kilometre and per 1,000 feet, straight from the defining formula.",
       "Electricians, panel builders and instrument engineers use it to match North American wire to metric terminals and to check resistance for [cable sizing](ib:cable-size-for-load-current).", 'AWG wire gauge calculator')}
keywords: [awg wire gauge calculator, awg to mm2, awg to mm, awg wire size chart, awg to circular mils, wire gauge resistance per km, american wire gauge calculator]
published: {D}
updated: {D}
chart: {{ x: n, y: A, from: -3, to: 40 }}
variables:
  - {{ id: n, label: AWG number, default: {N0}, min: -3, max: 46, help: 'Enter 0 for 1/0, -1 for 2/0 (00), -2 for 3/0 (000) and -3 for 4/0 (0000).' }}
  - {{ id: rho, label: Conductor resistivity at 20 °C, suffix: Ω·m, default: {RHO:g}, min: 0, help: 'Annealed copper 1.724e-8. Change it for other metals.' }}
  - {{ id: d, label: Diameter, family: length, unit: mm, imperialUnit: in, decimals: 4 }}
  - {{ id: A, label: Cross-section area, family: area, unit: mm2, decimals: 4 }}
  - {{ id: cmil, label: Area in circular mils, suffix: cmil, decimals: 0 }}
  - {{ id: rkm, label: Resistance per km, suffix: Ω/km, decimals: 3 }}
  - {{ id: rkf, label: Resistance per 1000 ft, suffix: Ω/1000 ft, decimals: 3 }}
equations:
  - d = 0.000127 * 92^((36 - n) / 39)
  - A = pi / 4 * d^2
  - cmil = (d / 0.0000254)^2
  - rkm = rho / A * 1000
  - rkf = rho / A * 304.8
faq:
  - q: Why does my resistance differ from a published table?
    a: "Tables differ in the resistivity and temperature they assume. The UCSB handout uses pure copper at 1.678 × 10⁻⁸ Ω·m and 20 °C, while RF Cafe quotes values at 25 °C. This calculator uses annealed copper at 20 °C; enter another resistivity to match a table."
related: [electrical/wire-resistance, electrical/cable-voltage-drop, electrical/busbar-size, electrical/skin-depth, electrical/earth-conductor-size]
''', f'''
## One ratio builds every gauge
AWG is not a list of unrelated sizes. It is a geometric series pinned at two ends: 36 AWG is 0.005 in (0.127 mm) and 0000 is 0.46 in. There are 39 steps between them, so each gauge is the 39th root of 92 times the next smaller one, about {R92:.7f}. ASTM B258 sets that ratio.
<p class="formula">d<sub>n</sub> = 0.127 mm × 92<sup>(36 − n)/39</sup> &nbsp;&nbsp;&nbsp; A = π d² ÷ 4 &nbsp;&nbsp;&nbsp; R′ = ρ ÷ A</p>
The ought sizes continue the count below zero: 0 (1/0) is n = 0, 00 is n = −1, 000 is n = −2 and 0000 is n = −3. Circular mils are the diameter in thousandths of an inch, squared. Resistance per length uses ρ in Ω·m and A in m², giving Ω/m, then scaled to a kilometre or 1,000 ft.
## Shop rules of thumb against the exact series
A few shortcuts follow from the fixed ratio. Here is how close each one is to the exact series.
| Step | Rule of thumb | Exact factor | Error of the rule |
|---|---|---|---|
{rule}
RF Cafe's version, that 3 sizes double or halve the area, is off by only {abs(E3 / 2 - 1) * 100:.2f}%. The ten-gauge shortcut is worse, {E10:.3f} rather than 10, so a 10 AWG conductor has {E10:.2f} times the area of a 20 AWG one. For a quick estimate either is fine; for a resistance budget use the formula.
## 12 AWG copper, step by step
1. Diameter: 0.127 × 92<sup>(36 − 12)/39</sup> = 0.127 × {92 ** (24 / 39):.4f} = **{d0 * 1e3:.4f} mm** ({d0 / 25.4e-3:.4f} in)
2. Area: π × {d0 * 1e3:.4f}² ÷ 4 = **{a0 * 1e6:.4f} mm²**
3. Circular mils: ({d0 / 25.4e-6:.2f} mil)² = **{c0:,.0f} cmil**
4. Resistance per km: {RHO:g} Ω·m ÷ {a0:.4e} m² × 1,000 = **{rk0:.3f} Ω/km**
5. Per 1,000 ft: {RHO:g} ÷ {a0:.4e} × 304.8 = **{rf0:.3f} Ω/1000 ft**
So 12 AWG sits between the metric 2.5 mm² and 4 mm² steps that the [wire resistance calculator](/electrical/wire-resistance/) tabulates. A 30 m two-wire run (60 m of conductor) adds {rk0 * 0.06:.3f} Ω at 20 °C.
## AWG 0000 to 40 in metric and imperial units
| AWG | Diameter (mm) | Diameter (mil) | Area (mm²) | Area (cmil) | Ω/km at 20 °C | Ω/1000 ft |
|---|---|---|---|---|---|---|
{rows}
![Line chart on a log scale of copper cross-section in mm² and resistance in Ω/km against AWG number from 0000 to 40; area falls and resistance rises as straight lines in opposite directions, with 12 AWG marked at {a0 * 1e6:.3f} mm² and {rk0:.2f} Ω/km](/charts/awg-area-and-resistance-per-km-vs-gauge.svg)
On a log scale both lines are straight and mirror each other: every gauge step multiplies the area by the same factor and the resistance by its inverse. Across the full range from 0000 to 40 the area changes by a factor of {awg(-3)[1] / awg(40)[1]:,.0f}.
## Mistakes that give the wrong wire
- **Reading a bigger number as a bigger wire.** 14 AWG is thinner than 12 AWG. Gauge numbers count drawing steps, so they fall as the wire grows.
- **Typing 00 as 0.** 2/0 is n = −1, not 0. The difference is one full step, about {(R92 ** 2 - 1) * 100:.0f}% of area.
- **Comparing diameter with mm².** A 2.5 mm² wire is not 2.5 mm across. Convert to area before matching an AWG size to a metric one.
- **Using one-way length for loop resistance.** A two-wire circuit carries current out and back, so double the route length before multiplying by Ω/km.
- **Treating the Ω/km column as the ampacity.** Resistance sets voltage drop and heating, but the current a wire may carry also depends on insulation, installation and grouping, which a local wiring code defines.
''')

# ---------------------------------------------------------------- op amp slew rate
SR0, VP0, F0 = 0.5, 10.0, 20000.0  # V/us, V, Hz


def fpbw(sr, vp):
    return sr * 1e6 / (2 * math.pi * vp)


def sr_req(f, vp):
    return 2 * math.pi * f * vp / 1e6


FP0 = fpbw(SR0, VP0)
REQ0 = sr_req(F0, VP0)
VMAX0 = SR0 * 1e6 / (2 * math.pi * F0)
MARG0 = SR0 / REQ0
print('slew', FP0, REQ0, VMAX0, MARG0)
assert abs(sr_req(1e6, 1) - 6.283185) < 1e-5  # MT-045: 6.28 V/us for 1 V peak at 1 MHz


def slew_sim(sr, vp, f, cycles=2, nstep=4000):
    T = cycles / f
    dt = T / nstep
    y = 0.0
    out, inp = [], []
    # run one cycle first to settle
    for k in range(-nstep // cycles, nstep + 1):
        t = k * dt
        x = vp * math.sin(2 * math.pi * f * t)
        step = max(-sr * 1e6 * dt, min(sr * 1e6 * dt, x - y))
        y += step
        if k >= 0:
            inp.append((t * 1e6, x))
            out.append((t * 1e6, y))
    return inp, out


inp, out = slew_sim(SR0, VP0, F0)
OUT_PK = max(v for _, v in out)
print('slewed peak', OUT_PK)
line_chart('op-amp-slew-rate-limited-sine-20-khz',
           'A 10 V peak, 20 kHz sine through a 0.5 V/µs op amp',
           'Time (µs)', 'Output voltage (V)',
           [('Ideal output', [p for p in inp[::10]]), ('Slew limited output', [p for p in out[::10]])],
           xticks=[0, 20, 40, 60, 80, 100], yticks=[-10, -5, 0, 5, 10], xlim=(0, 100), ylim=(-12, 14.5),
           notes=[('hline', 0, '')],
           legend_xy=(90, 60), legend_row=True)

VPS = [0.5 + 0.05 * i for i in range(291)]
ser = []
for sr in [0.5, 2, 13, 50]:
    ser.append((f'{sr:g} V/µs', [(v, math.log10(fpbw(sr, v))) for v in VPS]))
assert abs(dict(ser[0][1])[10.0] - math.log10(FP0)) < 1e-9 if 10.0 in dict(ser[0][1]) else True
assert abs(math.log10(fpbw(0.5, VPS[190])) - math.log10(FP0)) < 1e-9 and abs(VPS[190] - 10) < 1e-9
yt = [3, 4, 5, 6, 7]
line_chart('op-amp-full-power-bandwidth-vs-peak-voltage',
           'Full power bandwidth against output peak for four slew rates',
           'Output peak voltage Vp (V)', 'Full power bandwidth (log scale)',
           ser, xticks=[0, 2, 4, 6, 8, 10, 12, 14], yticks=yt, xlim=(0, 15), ylim=(3, 7.2),
           ylabels={3: '1 kHz', 4: '10 kHz', 5: '100 kHz', 6: '1 MHz', 7: '10 MHz'},
           notes=[('hline', math.log10(20000), ''), ('text', 14.8, 4.13, '20 kHz audio limit'),
                  ('point', 10, math.log10(FP0), ''),
                  ('text', 9.6, 3.6, f'0.5 V/µs at 10 V: {FP0:,.0f} Hz')],
           legend_xy=(430, 66))

rows_bw = ''
for sr in [0.5, 2, 13, 20, 50]:
    rows_bw += f'| {sr:g} V/µs | ' + ' | '.join(f'{fpbw(sr, v) / 1e3:,.1f} kHz' for v in [1, 5, 10, 13]) + ' |\n'

need = ''
for what, f, vp in [('Audio line output, 20 kHz at 10 V peak', 20000, 10), ('Audio at 2 V peak', 20000, 2),
                    ('Ultrasonic driver, 100 kHz at 5 V peak', 100000, 5), ('1 MHz at 1 V peak', 1e6, 1),
                    ('Sensor signal, 1 kHz at 10 V peak', 1000, 10)]:
    r = sr_req(f, vp)
    need += f'| {what} | {r:.3f} V/µs | {2 * r:.3f} V/µs |\n'

P('electronics', 'op-amp-slew-rate-calculator', f'''
title: Op Amp Slew Rate Calculator (Full Power Bandwidth)
description: Find the full power bandwidth from an op amp's slew rate, the slew rate a sine needs, and the largest undistorted peak at your signal frequency.
category: electronics
{intro("An op amp can only move its output so fast, and a large fast sine asks for more speed than a small slow one. This op amp slew rate calculator gives the full power bandwidth for your output swing, the slew rate your signal needs and the largest peak that stays undistorted.",
       "Circuit designers and students use it when picking an [op amp](ib:operational-amplifier-op-amp-basics) for audio, drivers or sensor outputs, before a triangle-shaped output shows up on the scope.", 'op amp slew rate calculator')}
keywords: [op amp slew rate calculator, full power bandwidth calculator, slew rate formula, slew rate sine wave, fpbw op amp, required slew rate, slew rate distortion]
published: {D}
updated: {D}
chart: {{ x: vp, y: fp, from: 0.5, to: 15 }}
variables:
  - {{ id: sr, label: Op amp slew rate, suffix: V/µs, default: {SR0:g}, min: 0 }}
  - {{ id: vp, label: Output peak voltage (Vp), family: voltage, unit: V, default: {VP0:g}, min: 0 }}
  - {{ id: f, label: Signal frequency, family: frequency, unit: kHz, default: {F0 / 1000:g}, min: 0 }}
  - {{ id: fp, label: Full power bandwidth, family: frequency, unit: kHz, decimals: 3 }}
  - {{ id: req, label: Slew rate the signal needs, suffix: V/µs, decimals: 4 }}
  - {{ id: vmax, label: Largest undistorted peak at this frequency, family: voltage, unit: V, decimals: 3 }}
  - {{ id: m, label: Slew rate margin (available ÷ needed), decimals: 3 }}
equations:
  - fp = sr * 1e6 / (2 * pi * vp)
  - req = 2 * pi * f * vp / 1e6
  - vmax = sr * 1e6 / (2 * pi * f)
  - m = sr / req
faq:
  - q: Is full power bandwidth the same as the gain bandwidth product?
    a: "No. Gain bandwidth is a small signal limit set by the open loop gain; full power bandwidth is a large signal limit set by slew rate. Check both: TI's application note sizes the gain bandwidth separately from the slew rate for the same signal."
  - q: Does a square wave have a slew rate requirement?
    a: "Its edges are, in principle, infinitely steep, so the output edge simply ramps at the op amp's slew rate. A 10 V step on a 0.5 V/µs part takes about 20 µs, which is what to compare with the pulse width."
related: [electronics/op-amp-gain, electronics/instrumentation-amplifier-gain, electronics/rc-filter, electronics/snr, electronics/adc-resolution]
''', f'''
## Where a sine is steepest
A sine V<sub>p</sub> sin(2πft) changes fastest where it crosses zero, and the slope there is 2πfV<sub>p</sub>. Analog Devices' MT-045 tutorial defines slew rate as the maximum rate of change of voltage at the output, so an op amp reproduces the sine only if its slew rate is at least that slope.
<p class="formula">SR<sub>needed</sub> = 2π f V<sub>p</sub> &nbsp;&nbsp;&nbsp; FPBW = SR ÷ (2π V<sub>p</sub>) &nbsp;&nbsp;&nbsp; V<sub>p,max</sub> = SR ÷ (2π f)</p>
All three are the same equation solved for a different unknown. SR is in V/s (the calculator multiplies V/µs by 10⁶), f in Hz and V<sub>p</sub> in volts. The full power bandwidth is the highest frequency at which the full rated swing comes out without slew limiting. MT-045's own check: a 1 V peak at 1 MHz needs {sr_req(1e6, 1):.2f} V/µs.
The key point is that V<sub>p</sub> sits in the denominator. Halve the swing and the same amplifier handles twice the frequency, which is why a part that looks slow on paper is often fine at small signal levels.
## A 0.5 V/µs amplifier asked for 10 V at 20 kHz
1. Slope the signal needs: 2π × {F0:,.0f} × {VP0:g} = {REQ0 * 1e6:,.0f} V/s = **{REQ0:.4f} V/µs**
2. Full power bandwidth at {VP0:g} V peak: {SR0:g} × 10⁶ ÷ (2π × {VP0:g}) = **{FP0:,.1f} Hz** ({FP0 / 1000:.3f} kHz)
3. Largest clean peak at {F0 / 1000:g} kHz: {SR0:g} × 10⁶ ÷ (2π × {F0:,.0f}) = **{VMAX0:.3f} V**
4. Margin: {SR0:g} ÷ {REQ0:.4f} = **{MARG0:.3f}**, well below 1
The amplifier is {1 / MARG0:.2f} times too slow. It can deliver the full 10 V peak only up to about {FP0 / 1000:.1f} kHz, or a 20 kHz sine only up to {VMAX0:.2f} V peak.
![Line chart of output voltage against time over 100 µs for a 10 V peak, 20 kHz sine; the ideal sine reaches ±10 V while the slew limited output is a triangle with straight ramps that peaks at about {OUT_PK:.1f} V and lags the input](/charts/op-amp-slew-rate-limited-sine-20-khz.svg)
The simulation steps the output toward the input no faster than 0.5 V/µs. After the first cycle the output settles into straight ramps, a triangle of about {OUT_PK:.1f} V peak that lags the sine. This matches TI's description in SLOA332: when the slew rate is too low, the sine becomes triangular with a reduced amplitude. The harmonics of that triangle are the distortion a listener or an ADC sees.
## How bandwidth shrinks with swing
| Slew rate | 1 V peak | 5 V peak | 10 V peak | 13 V peak |
|---|---|---|---|---|
{rows_bw}
![Line chart on a log scale of full power bandwidth against output peak from 0.5 to 15 V for slew rates of 0.5, 2, 13 and 50 V/µs, with a dashed line at 20 kHz; the 0.5 V/µs line crosses below 20 kHz above about {0.5e6 / (2 * math.pi * 20000):.2f} V peak, and the point at 10 V is marked at {FP0:,.0f} Hz](/charts/op-amp-full-power-bandwidth-vs-peak-voltage.svg)
Each line falls as 1/V<sub>p</sub>, so on a log scale every factor of 10 in slew rate moves the curve up by one decade of bandwidth. Read across the dashed 20 kHz line: 0.5 V/µs covers audio only to {0.5e6 / (2 * math.pi * 20000):.2f} V peak, 2 V/µs to {2e6 / (2 * math.pi * 20000):.1f} V, and 13 V/µs clears the whole chart.
## Why the data sheet slew rate is a ceiling
MT-045 advises choosing an op amp with a slew rate in excess of the computed figure, because real op amps show rising distortion before they reach the slew limit. It also notes that slew rate and full power bandwidth depend somewhat on supply voltage and on the load, particularly a capacitive one. A margin of two or more over the needed value is a sensible starting point when distortion matters; at a margin near 1 the calculator's result is the edge of clipping, not a design.
## Slew rate common signals need
| Signal | Minimum slew rate | With a 2× margin |
|---|---|---|
{need}
A slow sensor output at 1 kHz is comfortable for almost any op amp, even at 10 V. Full swing audio is where parts slower than about 2 V/µs run out, and anything in the hundreds of kilohertz at several volts calls for a fast amplifier chosen with the margin above.
''')
print(len(DONE), 'pages:', ' '.join(DONE))
