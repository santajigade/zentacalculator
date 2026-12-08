"""Part B (2026-12-08): improve 4 engineering pages from the first batch (published 2026-10-27), never improved by an
improve*.py, with descriptions under 120 characters:
engineering/mass-flow-rate, engineering/dp-flow-square-root, engineering/thermal-expansion,
engineering/flow-meter-k-factor.

Every equation, worked example, table and FAQ figure was re-checked here from the DEFAULT inputs.
Fixes: DP low flow cutoff FAQ said 1 to 6% of DP (10 to 24% of flow), contradicting the body and the low flow cutoff
calculator (5 to 10% of flow); thermal expansion 100 m table mixed half-even and half-up rounding (86 vs 260 mm),
the "about 10 times" plastic claim (really 4.3 times for PVC, 16.7 times for HDPE) and the copper coefficient (16.5
in the selector, 17 in the table); K-factor FAQ called the 6.7 ms period the pulse width (the pulse is about 3.3 ms
at 50% duty). Descriptions rewritten to 120-160 characters, dash characters removed from the lines touched,
one new computed section and one new FAQ per page, related links pointed at the closest existing calculators.
Run once on the original files."""
import sys, os, math
from decimal import Decimal, ROUND_HALF_UP
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml
from inplace import edit, BASE
U = '2026-12-08'
EN, EM = chr(0x2013), chr(0x2014)


def fm(cid):
    return yaml.safe_load(open(os.path.join(BASE, cid + '.mdx')).read().split('---', 2)[1])


def c(x, n=0):
    return f"{x:,.{n}f}"


def hu(x, n=0):
    """round half up, with thousands separators"""
    q = Decimal(1).scaleb(-n)
    return f"{Decimal(repr(x)).quantize(q, rounding=ROUND_HALF_UP):,}"


for cid, ph in [('engineering/mass-flow-rate', 'mass flow rate calculator'),
                ('engineering/dp-flow-square-root', 'dp flow square root calculator'),
                ('engineering/thermal-expansion', 'thermal expansion calculator'),
                ('engineering/flow-meter-k-factor', 'flow meter k-factor calculator')]:
    d = fm(cid)
    assert ph in d['intro'].split('\n\n')[0].lower(), cid

# ======================================================================= Mass flow rate
Q0, r0 = 50.0, 998.0
m0 = Q0 * r0
assert m0 == 49900 and round(m0 / 3600, 2) == 13.86
assert round(1.01325e5 / (287.05 * 273.15), 3) == 1.292
assert round(500 * 1.2922) == 646
assert round(646 / (801325 / (287.05 * 303.15)), 1) == 70.2
assert round(2000 / 835, 3) == 2.395 and round(2000 / 835 * 1000 / 60, 1) == 39.9
phi = (1350 - 998) / (2650 - 998)
assert round(phi, 4) == 0.2131 and round(phi * 2650 * 80 / 1000, 2) == 45.17
assert round(30 * 998 + 20 * 965.31) == 49246
# water density at 1.01325 bar (IAPWS-95 reference values, kg/m3)
wd = [(10, 999.70), (20, 998.21), (40, 992.22), (60, 983.20), (80, 971.79), (90, 965.31)]
wrows = ''
for t, rho in wd:
    m = rho * Q0
    wrows += f"| {t} °C | {rho:.2f} | {c(m)} | {(m - m0) / m0 * 100:+.2f}% |\n".replace('+-', '-')
m80 = 971.79 * Q0
assert round((m0 - m80) / m80 * 100, 1) == 2.7
# combined uncertainty example
u_m = math.sqrt(0.5 ** 2 + 0.3 ** 2)
assert round(u_m, 2) == 0.58

edit('engineering/mass-flow-rate', date=U,
     description=("Convert volumetric flow to mass flow and back with fluid density: m³/h to kg/h, t/h, lb/h and kg/s, "
                  "with water, gas and slurry worked examples."),
     related=['engineering/pipe-flow-velocity', 'engineering/heat-duty', 'engineering/gas-flow-correction',
              'engineering/orifice-flow', 'engineering/mass-balance'],
     faq_add=[('How accurate is a mass flow worked out from a volumetric meter?',
               f'The relative errors of the volume reading and the density combine roughly as the square root of the sum of their squares. A meter good to 0.5% with a density known to 0.3% gives about {u_m:.2f}% on mass flow, which is why custody transfer uses Coriolis meters or measured density.')],
     replace=[
         ('For oils and fuels the effect is larger ' + EM + ' around 0.07' + EN + '0.1% per °C.',
          'For oils and fuels the effect is larger, around 0.07 to 0.1% per °C.'),
     ],
     before='## Typical densities',
     body_add=f'''## Water density and mass flow at different temperatures

A volumetric meter reading 50 m³/h passes a different mass at each temperature. The densities below are reference values for pure water at atmospheric pressure; the last column compares each mass flow with the calculator default of 998 kg/m³.

| Water temperature | Density (kg/m³) | Mass flow at 50 m³/h (kg/h) | vs 49,900 kg/h |
|---|---|---|---|
{wrows}
For a hot water or condensate line, enter the density at the meter temperature rather than the cold value. At 80 °C the default would overstate the mass by {(m0 - m80) / m80 * 100:.1f}%, enough to upset an energy balance or a heat meter reading.
''')

# ======================================================================= DP flow square root
dPm, Qm = 250.0, 100.0
assert math.sqrt(62.5 / dPm) * Qm == 50
assert round(4 + 16 * 0.64, 2) == 14.24 and round(4 + 16 * 0.8, 2) == 16.8
assert round(math.sqrt((16.8 - 4) / 16) * 100, 1) == 89.4
dp75 = dPm * 0.75 ** 2
assert round(dp75, 1) == 140.6
drows = ''
for fp in (10, 20, 30, 40, 50, 60, 70, 80, 90, 100):
    r = fp / 100
    dp = dPm * r * r
    drows += f"| {fp}% | {fp * Qm / 100:.0f} | {dp:.1f} | {r * r * 100:.0f}% | {4 + 16 * r * r:.2f} | {4 + 16 * r:.2f} |\n"
assert '| 50% | 50 | 62.5 | 25% | 8.00 | 12.00 |' in drows

edit('engineering/dp-flow-square-root', date=U,
     description=("Convert differential pressure to flow with square root extraction for orifice, venturi and DP flow "
                  "transmitters, with DP, mA and percent flow tables."),
     related=['engineering/orifice-flow', 'engineering/low-flow-cutoff', 'engineering/turndown-ratio',
              'engineering/4-20ma-scaling', 'engineering/venturi-flow'],
     faq_replace=[
         ('Where is the square root applied', 'Where is the square root applied, in the transmitter or the control system?',
          'Either, but never both. Applying it twice is a common commissioning error that makes readings far too high at low flow.'),
         ('What is low-flow cut-off?', 'What is low-flow cut-off?',
          'Near zero the square root curve is very steep, so tiny DP noise causes large flow swings. Most systems force the flow to zero below a cutoff of about 5% to 10% of flow, which is only 0.25% to 1% of DP.'),
         ('What DP corresponds to 50% flow?', 'What DP corresponds to 50% flow?',
          '25% of the DP range. On the default 0 to 250 mbar range that is 62.5 mbar, and a transmitter with linear DP output sends 8 mA at that point, not 12 mA.'),
     ],
     faq_add=[('How do I work out the DP a transmitter should see at a given flow?',
               f'Square the flow fraction and multiply by the DP range: ΔP = ΔPmax × (Q ÷ Qmax)². For 75 m³/h on a 0 to 100 m³/h, 0 to 250 mbar meter, ΔP = 250 × 0.75² = {dp75:.1f} mbar.')],
     replace=[
         ('often 5' + EN + '10% of flow,', 'often 5 to 10% of flow,'),
         ('- **Setting the cutoff too high.** A 10% flow cutoff hides real low flow during start up; set it just above the noise level.',
          '- **Setting the cutoff too high.** A cutoff of 15% or 20% of flow hides real low flow during start up; set it just above the noise level, usually within the 5 to 10% band.'),
     ],
     before='## Checking the loop in the field',
     body_add=f'''## DP, output current and flow across the default range

For the default 0 to 250 mbar, 0 to 100 m³/h meter, this table gives the DP the transmitter should see at each flow and the current it sends in each output mode. Use it as the check sheet for a loop test.

| Flow % | Flow (m³/h) | DP (mbar) | DP % | mA, linear DP output | mA, square root output |
|---|---|---|---|---|---|
{drows}
Half of the flow range sits below 25% of DP, so a transmitter with linear DP output spends only 4 mA of its 16 mA span on the bottom half of the flow range. That is why reading the mA alone is misleading: 8 mA means 50% flow on a linear DP loop but 25% flow on a square root loop.
''')

# ======================================================================= Thermal expansion
assert round(12e-6 * 50 * 60 * 1000) == 36
assert round(200e9 * 12e-6 * 60 / 1e6) == 144
A100 = math.pi / 4 * (114.3 ** 2 - 102.26 ** 2)
assert round(A100) == 2048 and round(144 * A100 / 1000) == 295
assert round(12e-6 * 80 * 170 * 1000, 1) == 163.2 and round(12e-6 * 80 * 15 * 1000, 1) == 14.4
mats = [('Carbon steel', 12), ('Stainless steel 304/316', 17.3), ('Copper', 16.5), ('Aluminium', 23.1),
        ('Cast iron', 10.5), ('PVC', 52), ('HDPE', 200), ('Glass', 9)]
fp = open(os.path.join(BASE, 'engineering/thermal-expansion.mdx')).read()
i0 = fp.index('| Material | ΔT 20 K | ΔT 50 K | ΔT 100 K | ΔT 150 K |')
i1 = fp.index('\n\n', i0)
old_tbl = fp[i0:i1]
new_tbl = '| Material | ΔT 20 K | ΔT 50 K | ΔT 100 K | ΔT 150 K |\n|---|---|---|---|---|'
for nm, a in mats:
    new_tbl += f"\n| {nm} | " + ' | '.join(hu(a * 1e-6 * 100 * dT * 1000) + ' mm' for dT in (20, 50, 100, 150)) + ' |'
assert '| Stainless steel 304/316 | 35 mm | 87 mm | 173 mm | 260 mm |' in new_tbl
# water volume expansion 10 -> 80 C, 1000 L
dV = 1000 * (999.70 / 971.79 - 1)
assert round(dV, 1) == 28.7
# guided cantilever leg: L = sqrt(3 E D d / S)
E, S = 200e9, 100e6
gc = lambda D, d: math.sqrt(3 * E * D * d / S)
L0 = gc(0.1143, 0.036)
assert round(L0, 2) == 4.97
grows = ''
for dn, od in [('DN25', 33.4), ('DN50', 60.3), ('DN80', 88.9), ('DN100', 114.3), ('DN150', 168.3), ('DN200', 219.1)]:
    grows += f"| {dn} ({od} mm) | {gc(od / 1000, 0.036):.2f} | {gc(od / 1000, 0.1):.2f} | {gc(od / 1000, 0.2):.2f} |\n"

edit('engineering/thermal-expansion', date=U,
     description=("Calculate linear thermal expansion of pipes, rails and bars in steel, stainless, copper, aluminium, "
                  "PVC and HDPE, with loop leg length and restrained stress."),
     related=['engineering/pipe-heat-loss', 'engineering/barlow-formula', 'engineering/hydrostatic-test-pressure',
              'conversion/temperature-converter'],
     faq_add=[('How long should the leg of a pipe expansion loop be?',
               f'A first estimate treats the leg as a guided cantilever: L = √(3 E D ΔL ÷ σ). For a DN100 steel line (114.3 mm OD) taking the default 36 mm of growth with E = 200 GPa and an allowed bending stress of 100 MPa, L = {L0:.2f} m. A formal pipe stress analysis then confirms or shortens it.')],
     replace=[
         ('The same run in HDPE would grow about **600 mm** ' + EM + ' plastic pipes need much more allowance.',
          'The same run in HDPE would grow about **600 mm**, so plastic pipes need much more allowance.'),
         ('| Copper | 17 |', '| Copper | 16.5 to 17 |'),
         ('Plastic pipes expand about **10 times** more than steel for the same temperature change.',
          f'For the same temperature change PVC moves about **{52 / 12:.1f} times** and HDPE about **{200 / 12:.1f} times** as much as carbon steel.'),
         ('A 1,000 L closed heating system warmed from 10 °C to 80 °C expands by roughly 25' + EN + '30 L, which is why an expansion vessel is needed.',
          f'A 1,000 L closed heating system warmed from 10 °C to 80 °C expands by 1,000 × (999.70 ÷ 971.79 {chr(0x2212)} 1) = **{dV:.1f} L**, using the water densities at the two temperatures, which is why an expansion vessel is needed.'),
         ('creates 120 MPa of stress ' + EM + ' a large share of the yield strength of common steels.',
          'creates 120 MPa of stress, a large share of the yield strength of common steels.'),
         (old_tbl, new_tbl),
     ],
     before='## How expansion is measured',
     body_add=f'''## Leg length to absorb the movement

A loop or an L offset takes up expansion by bending. Treating the leg as a guided cantilever, the bending stress is σ = 3 E D ΔL ÷ L², so the shortest leg that keeps the stress at an allowed value σ is:

<p class="formula">L = √(3 × E × D × ΔL ÷ σ)</p>

With E = 200 GPa for carbon steel and a conservative allowed bending stress of 100 MPa, the default 36 mm of growth on a DN100 line (114.3 mm OD) needs a leg of √(3 × 200,000 × 0.1143 × 0.036 ÷ 100) = **{L0:.2f} m**.

| Pipe size (OD) | Leg for 36 mm (m) | Leg for 100 mm (m) | Leg for 200 mm (m) |
|---|---|---|---|
{grows}
Bigger pipes need longer legs because a stiffer, larger diameter section reaches the stress limit sooner for the same deflection. The method ignores elbow flexibility, which helps, and friction at guides, which hurts, so it is a sizing check before the stress analysis to ASME B31.3 or EN 13480, not a replacement for it.
''')

# ======================================================================= Flow meter K-factor
K0, Q0lm = 450.0, 6.0
assert K0 * Q0lm / 60 == 45 and K0 * 20 / 60 == 150
assert round(1000 / 150, 1) == 6.7 and round(1000 / 150 / 2, 1) == 3.3
assert round(1700 / 3.785, 1) == 449.1 and round(1700 * 25 / 60, 1) == 708.3
assert round(22610 / 50, 1) == 452.2 and round(22610 / 450, 2) == 50.24 and round(50 / (22610 / 450), 4) == 0.9951
krows = ''
for K in (1, 5, 50, 450, 1000):
    krows += f"| {c(K)} pulse{'s' if K > 1 else ''}/L | {1000 / K:,.{0 if K <= 50 else 2}f} | {c(65535 / K, 1)} | {c(4294967295 / K / 1000, 1)} |\n"
v16 = 65535 / K0
t16 = v16 / Q0lm
assert round(v16, 1) == 145.6 and round(t16, 1) == 24.3

edit('engineering/flow-meter-k-factor', date=U,
     description=("Convert pulse frequency to flow rate and back with a flow meter K-factor in pulses per litre, for "
                  "turbine, PD and paddle wheel meters and PLC counters."),
     related=['engineering/turndown-ratio', 'engineering/pipe-flow-velocity', 'engineering/4-20ma-scaling',
              'engineering/plc-analog-scaling'],
     faq_replace=[
         ('Why does my PLC count fewer pulses than the flow meter sends?',
          'Why does my PLC count fewer pulses than the flow meter sends?',
          'Usually because the pulses are read by a normal input in the PLC scan or blocked by the input filter. At 150 Hz the pulse period is 6.7 ms and each pulse is high for only about 3.3 ms at 50% duty, shorter than a typical scan, so use a high speed counter input with the filter set below the pulse width.'),
     ],
     faq_add=[('How often will a PLC pulse counter roll over?',
               f'Divide the counter range by the K-factor to get the volume it can hold. A 16 bit counter (65,535) at 450 pulses/L fills after {v16:.1f} L, only {t16:.1f} minutes at 6 L/min, so totals must be moved into a larger register or a 32 bit counter must be used.')],
     replace=[
         ('At the maximum flow of 20 L/min the output reaches 150 Hz ' + EM + ' check the PLC input can count that fast.',
          'At the maximum flow of 20 L/min the output reaches 150 Hz, so check the PLC input can count that fast.'),
     ],
     before='## How the pulses are counted in practice',
     body_add=f'''## Volume per pulse and counter capacity

The K-factor also sets the totaliser resolution and how quickly a counter register fills. A 16 bit unsigned counter holds 65,535 pulses and a 32 bit counter 4,294,967,295.

| K-factor | Volume per pulse (mL) | 16 bit counter full at (L) | 32 bit counter full at (m³) |
|---|---|---|---|
{krows}
For the default meter at 6 L/min, a 16 bit counter rolls over every {t16:.1f} minutes. Either read the counter often and add the difference to a floating point or 32 bit total, handling the wrap from 65,535 to 0, or configure the high speed counter as 32 bit. At the other end, a 1 pulse/L meter cannot resolve a 0.5 L dose, so small batches need a meter with a higher K-factor.
''')

print('done')
