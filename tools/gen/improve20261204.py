"""Part B (2026-12-04): improve 3 of the oldest unimproved pages (published 2026-11-15/16, never improved):
electrical/soft-starter-current, engineering/interface-level, chemistry/reactor-conversion.
Frontmatter equations, worked examples, existing tables and FAQ figures re-verified below from the DEFAULT inputs
(no errors found); descriptions rewritten keyword-first at 120-160 chars; one new computed section with practical
notes and one new FAQ per page. No en/em dashes were present. Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-04'
g0 = 9.80665
MINUS = chr(0x2212)


def sgn(x, fmt):
    s = format(x, fmt)
    return s.replace('-', MINUS)


# ---------------------------------------------------------------- Soft starter current
FLC, k, LRT, Il, Tl = 100.0, 6.5, 1.60, 3.5, 0.30   # percent family stored as fractions
Is = Il * FLC
Idol = k * FLC
v = Il / k
Ts = v ** 2 * LRT
mg = Ts / Tl
Ilmin = k * math.sqrt(Tl / LRT)
assert Is == 350 and Idol == 650
assert round(v * 100, 1) == 53.8 and round(Ts * 100, 1) == 46.4 and round(mg, 2) == 1.55 and round(Ilmin, 2) == 2.81
# FAQ: 3.5 of 6.5 -> 54% voltage, 29% of locked rotor torque
assert round(v * 100) == 54 and round(v ** 2 * 100) == 29
# existing table rows
for il, vv, ts, pct in ((2.0, 31, 15, 9), (3.0, 46, 34, 21), (4.0, 62, 61, 38), (5.0, 77, 95, 59)):
    x = il / k
    assert (round(x * 100), round(x * x * LRT * 100), round(x * x * 100)) == (vv, ts, pct), il
for tl, a1, a2 in ((0.10, 1.62, 1.99), (0.15, 1.99, 2.44), (0.35, 3.04, 3.72), (0.80, 4.60, 5.63), (1.0, 5.14, 6.29)):
    assert round(k * math.sqrt(tl / LRT), 2) == a1 and round(k * math.sqrt(1.5 * tl / LRT), 2) == a2, tl
# new: supply kVA during start at 400 V
VL = 400.0
kva = lambda i: math.sqrt(3) * VL * i / 1000
rows = ''
for il in (2.5, 3.0, 3.5, 4.0, 4.5):
    x = il / k
    t = x * x * LRT
    rows += f"| {il:.1f} × FLC | {il * FLC:.0f} A | {kva(il * FLC):.0f} kVA | {t * 100:.1f}% | {t / Tl:.2f} |\n"
rows += f"| Direct on line | {Idol:.0f} A | {kva(Idol):.0f} kVA | {LRT * 100:.1f}% | {LRT / Tl:.2f} |\n"
k_dol, k_ss = kva(Idol), kva(Is)
assert round(k_dol) == 450 and round(k_ss) == 242
cut = 1 - k_ss / k_dol
assert round(cut * 100) == 46
edit('electrical/soft-starter-current', date=U,
     description='Soft starter current calculator: starting current, motor voltage and starting torque from the current limit setting, plus the minimum limit for the load.',
     body_add=f'''## Supply current and kVA during the start

The supply, and any generator feeding it, must carry the current limit for the whole start. For the default 100 A motor on a 400 V supply, with locked rotor current 6.5 × FLC, locked rotor torque 160% and a 30% load:

| Current limit | Line current | Starting kVA (√3 × V × I) | Starting torque | Torque ÷ load torque |
|---|---|---|---|---|
{rows}
At the default 3.5 × FLC the start draws about {k_ss:.0f} kVA instead of {k_dol:.0f} kVA, a cut of {cut * 100:.0f}%, while the torque margin of {mg:.2f} still starts the pump. Dropping to 2.5 × FLC would cut the kVA further but leave a margin below 1, so the motor would stall at the limit.

## Practical notes

- Read the locked rotor current and torque from the actual motor datasheet. IE3 and IE4 motors often have 7 to 8 × FLC locked rotor current, which lowers the voltage, and the torque, at a given current limit.
- The torque margin at breakaway is not the whole story. Check the load curve near 70 to 80% speed as well, where some motors have a pull-up torque dip.
- On a generator, compare the starting kVA with the generator's motor starting kVA rating for the allowed voltage dip, not its continuous rating.
- If the start time at the chosen limit is long, check the soft starter's starts per hour and its thermal rating for that start time.
''',
     faq_add=[('How much does a soft starter reduce the starting kVA?',
               f'In proportion to the current. A 100 A motor with 6.5 × FLC locked rotor current draws about {k_dol:.0f} kVA direct on line at 400 V. With a 3.5 × FLC current limit it draws about {k_ss:.0f} kVA, {cut * 100:.0f}% less, but the starting torque falls to {Ts * 100:.1f}% of full-load torque.')],
     min_words=900)

# ---------------------------------------------------------------- Interface level
H, s1, s2, sf, h = 2.0, 0.85, 1.0, 0.934, 1.2   # lengths in m (SI base of mm inputs)
dp = (s2 * h + s1 * (H - h) - sf * H) * 1000 * g0
lrv = (s1 - sf) * H * 1000 * g0
urv = (s2 - sf) * H * 1000 * g0
span = (s2 - s1) * H * 1000 * g0
pc = (dp - lrv) / span
assert round(dp / 100, 2) == 1.18 and round(lrv / 100, 2) == -16.48 and round(urv / 100, 2) == 12.94
assert round(span / 100, 2) == 29.42 and abs(pc - 0.6) < 1e-9
for hh, mb, mm in ((0.5, -9.12, -93), (1.0, -1.77, -18), (1.5, 5.59, 57)):
    d = (s2 * hh + s1 * (H - hh) - sf * H) * 1000 * g0
    assert round(d / 100, 2) == mb and round(d / g0) == mm, hh
# FAQ and common mistakes: 0.01 SG oil error at 50% -> 3.3% of range
assert round(0.01 * 1.0 / ((s2 - s1) * H) * 100, 1) == 3.3
# new: reading error from density errors, configured with the defaults
erows = ''
for hh in (0.0, 0.5, 1.0, 1.5, 2.0):
    e_oil = 0.01 * (H - hh) / ((s2 - s1) * H)
    e_w = 0.01 * hh / ((s2 - s1) * H)
    e_brine = 0.05 * hh / ((s2 - s1) * H)
    erows += f"| {hh / H * 100:.0f}% ({hh:.1f} m) | +{e_oil * 100:.1f}% | +{e_w * 100:.1f}% | +{e_brine * 100:.1f}% |\n"
e_b12 = 0.05 * h / ((s2 - s1) * H)
assert round(e_b12 * 100) == 20
# check by full recomputation: water really SG 1.05, interface truly at 1.2 m
dp_b = (1.05 * h + s1 * (H - h) - sf * H) * 1000 * g0
assert abs((dp_b - lrv) / span - pc - e_b12) < 1e-9
edit('engineering/interface-level', date=U,
     description='Interface level calculator for DP transmitters: oil and water interface from the DP reading, with LRV, URV and span for remote seal interface measurement.',
     body_add=f'''## How density errors shift the reading

The transmitter is ranged with the design densities, so any change in the real densities shows up as a false interface movement. For the default separator (2,000 mm taps, oil SG 0.85 over water SG 1, span {span / 100:.2f} mbar), the reading error in % of range is:

| True interface | Oil SG 0.01 high | Water SG 0.01 high | Water SG 0.05 high (salty produced water) |
|---|---|---|---|
{erows}
An oil density error matters most with the interface low, because the oil column is then tallest; a water density error matters most with the interface high. At the default 1,200 mm interface, produced water of SG 1.05 instead of 1.00 makes the transmitter read {(pc + e_b12) * 100:.0f}% instead of {pc * 100:.0f}%.

## Practical notes

- Sample both liquids at operating temperature before ranging. Light oils lose about 0.0007 SG per °C, so a 20 °C change moves the oil SG by about 0.014.
- If the water salinity changes with the field or the season, re-range the transmitter or compensate with a density measurement.
- Check the reading with the vessel full and a known interface from try cocks, a sight glass or a sample. One check point near 50% catches most ranging mistakes.
- Keep both seal capillaries at the same temperature and route them together, so the fill fluid columns stay equal.
''',
     faq_add=[('How much does a change in water salinity affect a DP interface reading?',
               f'A lot when the density difference is small. In the default separator with oil SG 0.85 and a 2,000 mm tap distance, water of SG 1.05 instead of 1.00 makes a true 60% interface read about {(pc + e_b12) * 100:.0f}%, an error of {e_b12 * 100:.0f}% of range.')],
     min_words=900)

# ---------------------------------------------------------------- Reactor conversion
V, v0, kr, CA0 = 2.0, 4.0, 1.5, 2.0          # tau family seconds: SI base is s
tau = V / v0 * 3600                           # m3 / (m3/h) in SI: v0 = 4/3600 m3/s
assert abs(tau - V / (v0 / 3600)) < 1e-9
Da = kr * tau / 3600
Xc = Da / (1 + Da)
Xp = 1 - math.exp(-Da)
Cc = CA0 * (1 - Xc)
Cp = CA0 * (1 - Xp)
rV = (math.exp(Da) - 1) / Da
assert tau == 1800 and Da == 0.75
assert round(Xc * 100, 2) == 42.86 and round(Xp * 100, 2) == 52.76
assert round(Cc, 4) == 1.1429 and round(Cp, 4) == 0.9447 and round(rV, 3) == 1.489 and round(rV * V, 2) == 2.98
# FAQ figures
assert round(0.9 / (kr * 0.1), 2) == 6.0 and round(-math.log(0.1) / kr, 3) == 1.535
assert round(2 * (10 ** 0.5 - 1), 2) == 4.32 and round(10 * (10 ** 0.1 - 1), 2) == 2.59
# existing tables
for d_, xc, xp, r in ((0.5, 33.3, 39.3, 1.30), (2, 66.7, 86.5, 3.19), (5, 83.3, 99.3, 29.48)):
    assert (round(d_ / (1 + d_) * 100, 1), round((1 - math.exp(-d_)) * 100, 1), round((math.exp(d_) - 1) / d_, 2)) == (xc, xp, r)
for X, dc, dpf, ratio in ((0.8, 4.0, 1.609, 2.49), (0.99, 99.0, 4.605, 21.50)):
    assert round(X / (1 - X), 2) == dc and round(-math.log(1 - X), 3) == dpf and round(X / (1 - X) / -math.log(1 - X), 2) == ratio
assert round(5 * (10 ** 0.2 - 1), 3) == 2.924
# text: 25% more feed -> CSTR 37.5%
d25 = Da / 1.25
assert round(d25 / (1 + d25) * 100, 1) == 37.5
# new: temperature effect with Arrhenius, Ea = 60 kJ/mol, k = 1.5 1/h at 60 C
Ea, R, T0 = 60000.0, 8.314462618, 333.15
trows = ''
res = {}
for Tc in (40, 50, 60, 70, 80):
    kk = kr * math.exp(-Ea / R * (1 / (Tc + 273.15) - 1 / T0))
    dd = kk * tau / 3600
    res[Tc] = (kk, dd / (1 + dd), 1 - math.exp(-dd))
    trows += f"| {Tc} °C | {kk:.3f} | {dd:.3f} | {dd / (1 + dd) * 100:.1f}% | {(1 - math.exp(-dd)) * 100:.1f}% |\n"
assert abs(res[60][1] - Xc) < 1e-12
k70 = res[70][0]
assert 1.87 < k70 / kr < 1.89
edit('chemistry/reactor-conversion', date=U,
     description='Reactor conversion calculator for first order reactions: CSTR and PFR conversion from volume, feed flow and rate constant, with space time and Damköhler number.',
     body_add=f'''## Effect of reactor temperature

The rate constant rises steeply with temperature, so a few degrees can matter more than a larger reactor. Taking the default reactor (2 m³, 4 m³/h, τ = 0.5 h) with k = 1.5 h⁻¹ at 60 °C and an activation energy of 60 kJ/mol, the [Arrhenius equation](/chemistry/arrhenius-equation/) gives:

| Temperature | k (h⁻¹) | Da | CSTR conversion | PFR conversion |
|---|---|---|---|---|
{trows}
A 10 °C rise from 60 to 70 °C multiplies k by {k70 / kr:.2f}, lifting the CSTR from {res[60][1] * 100:.1f}% to {res[70][1] * 100:.1f}% conversion. Getting the same gain at 60 °C would need a CSTR {k70 / kr:.2f} times larger, so temperature is often the cheaper lever, as long as selectivity, safety and cooling allow it.

## Practical notes

- Fit k from data taken at the reactor temperature, or correct it with a measured activation energy. Extrapolating a lab rate constant over 20 °C or more can be badly wrong.
- A real stirred tank with poor mixing or short circuiting gives less conversion than the ideal CSTR; a residence time distribution test shows how far it is from ideal.
- For exothermic reactions, check that the cooling can remove the heat at the higher conversion before raising the temperature.
- When the target conversion is high, compare a train of CSTRs or a tubular reactor with one large tank; the volume saving grows quickly above 90%.
''',
     faq_add=[('How does temperature change the conversion in a reactor?',
               f'Through the rate constant. With an activation energy of 60 kJ/mol, k rises about {k70 / kr:.2f} times from 60 to 70 °C. In the default reactor with τ = 0.5 h and k = 1.5 h⁻¹ at 60 °C, that lifts CSTR conversion from {res[60][1] * 100:.1f}% to {res[70][1] * 100:.1f}% and PFR conversion from {res[60][2] * 100:.1f}% to {res[70][2] * 100:.1f}%.')],
     min_words=900)

print('improved', 3)
