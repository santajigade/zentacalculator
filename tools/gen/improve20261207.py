"""Part B (2026-12-07): improve 4 pages from the first batch (published 2026-10-27), last touched 2026-11-20/21,
never improved by an improve*.py and with descriptions under 120 characters:
engineering/darcy-weisbach-head-loss, engineering/pitot-tube-velocity, engineering/pump-power,
engineering/reynolds-number.

Every equation, worked example, table and FAQ figure was re-checked here from the DEFAULT inputs.
Fixes: Darcy bar per 100 m table recomputed with stated water properties (three cells were 0.001 bar off);
pump efficiency FAQ contradicted the page's own table (50-75% vs 40-65% for small pumps) and the motor margin FAQ
contradicted the motor table; Reynolds worked example used 998.2 kg/m3 instead of the 998 default.
Descriptions rewritten to 120-160 characters, dash characters removed from the lines touched, one new computed
section and one new FAQ per page, related links pointed at the closest existing calculators.
Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml
from inplace import edit, BASE
U = '2026-12-07'
g = 9.80665
M = chr(0x2212)  # minus sign


def fm(cid):
    return yaml.safe_load(open(os.path.join(BASE, cid + '.mdx')).read().split('---', 2)[1])


def c(x, n=0):
    return f"{x:,.{n}f}"


for cid, ph in [('engineering/darcy-weisbach-head-loss', 'pipe pressure drop calculator'),
                ('engineering/pitot-tube-velocity', 'pitot tube velocity calculator'),
                ('engineering/pump-power', 'pump power calculator'),
                ('engineering/reynolds-number', 'reynolds number calculator')]:
    d = fm(cid)
    assert ph in d['intro'].split('\n\n')[0].lower(), cid


def sj(D, v, rho=998.2, mu=1.002e-3, eps=0.045e-3):
    Re = rho * v * D / mu
    return 0.25 / math.log10(eps / (3.7 * D) + 5.74 / Re ** 0.9) ** 2, Re


# ======================================================================= Darcy Weisbach
f0, L0, D0, v0, r0 = 0.02, 100.0, 0.1, 1.77, 998.0
hf0 = f0 * L0 / D0 * v0 ** 2 / (2 * g)
dp0 = r0 * g * hf0 / 1e5
assert round(hf0, 2) == 3.19 and round(dp0, 3) == 0.313
fsj, Re0 = sj(0.1, 1.77, rho=998)
assert round(Re0) == 176293 and round(fsj, 4) == 0.0189
assert round(fsj * 1000 * v0 ** 2 / (2 * g), 2) == 3.02
assert round(5.65 * v0 ** 2 / (2 * g), 2) == 0.90
f20, _ = sj(0.1, 1.77 * 1.2, rho=998)
assert round(f20 * 1.44 / fsj, 2) == 1.41

bores = [('DN25', 26.6), ('DN50', 52.5), ('DN80', 77.9), ('DN100', 102.3), ('DN150', 154.1)]
old_rows = {'DN25': '| DN25 (26.6 mm) | 0.530 | 1.128 | 1.941 |', 'DN50': '| DN50 (52.5 mm) | 0.224 | 0.479 | 0.826 |',
            'DN80': '| DN80 (77.9 mm) | 0.137 | 0.294 | 0.507 |', 'DN100': '| DN100 (102.3 mm) | 0.098 | 0.210 | 0.362 |',
            'DN150': '| DN150 (154.1 mm) | 0.059 | 0.127 | 0.220 |'}
dw_replace = []
for nm, Dmm in bores:
    D = Dmm / 1000
    cells = [sj(D, v)[0] * 100 / D * v * v / 2 * 998.2 / 1e5 for v in (1.0, 1.5, 2.0)]
    dw_replace.append((old_rows[nm], f"| {nm} ({Dmm} mm) | " + ' | '.join(f"{x:.3f}" for x in cells) + ' |'))

# line sizing for a pressure drop budget
Qs, Ls, budget = 60 / 3600, 250.0, 1.0
size_rows = ''
pick = None
for nm, Dmm in [('DN65', 62.7), ('DN80', 77.9), ('DN100', 102.3), ('DN150', 154.1)]:
    D = Dmm / 1000
    v = Qs / (math.pi * D * D / 4)
    f, Re = sj(D, v)
    hf = f * Ls / D * v * v / (2 * g)
    dp = 998.2 * g * hf / 1e5
    ok = dp <= budget
    if ok and pick is None:
        pick = (nm, v, Re, f, hf, dp)
    size_rows += f"| {nm} ({Dmm} mm) | {v:.2f} | {c(Re)} | {f:.4f} | {hf:.2f} | {dp:.2f} | {'Yes' if ok else 'No'} |\n"
assert pick[0] == 'DN100' and round(pick[5], 2) == 0.93
# laminar oil
Re_o = 880 * 1 * 0.05 / 0.1
f_o = 64 / Re_o
hf_o = f_o * 100 / 0.05 * 1 / (2 * g)
dp_o = 880 * g * hf_o / 1e5
assert Re_o == 440 and round(hf_o, 1) == 14.8 and round(dp_o, 2) == 1.28
f_w, _ = sj(0.05, 1.0)
dp_w = f_w * 100 / 0.05 * 1 / 2 * 998.2 / 1e5
assert round(dp_w, 2) == 0.24 and 5 < dp_o / dp_w < 6

edit('engineering/darcy-weisbach-head-loss', date=U,
     title='Pipe Pressure Drop Calculator (Darcy Weisbach Head Loss)',
     description=("Calculate pipe friction head loss and pressure drop with the Darcy Weisbach equation, "
                  "with roughness, fitting K values and bar per 100 m tables."),
     related=['engineering/minor-losses', 'engineering/reynolds-number', 'engineering/hazen-williams',
              'engineering/pipe-flow-velocity', 'engineering/pump-power'],
     faq_replace=[
         ('What is the Darcy', 'What is the Darcy Weisbach equation?',
          'It gives the friction loss in a full pipe: head loss = f × (L ÷ D) × v² ÷ 2g. It works for any liquid and any flow regime, as long as the right friction factor is used.'),
         ('How do I find the friction factor?', 'How do I find the friction factor?',
          'For laminar flow (Re below 2,300), f = 64 ÷ Re. For turbulent flow, use the Moody chart, the Colebrook equation or the Swamee Jain approximation with the pipe roughness. Values of 0.015 to 0.03 cover most commercial steel pipes carrying water.'),
         ('Does this include losses from valves', 'Does this include losses from valves and fittings?',
          'No, only straight pipe. Add fittings as an equivalent length of pipe, or work out their K factor losses separately and add them to the result.'),
     ],
     faq_add=[('What pressure drop does a viscous oil give in laminar flow?',
               f'A 100 cP oil at 880 kg/m³ flowing at 1 m/s in a 50 mm pipe has Re = {Re_o:.0f}, so f = 64 ÷ {Re_o:.0f} = {f_o:.4f}. '
               f'Over 100 m that is {hf_o:.1f} m of oil head, or {dp_o:.2f} bar, more than five times the {dp_w:.2f} bar that water loses at the same speed in the same pipe.')],
     replace=dw_replace + [
         ('Pressure drop rises with the **square** of velocity. Doubling the flow in the same pipe gives four times the loss \u2014 the chart shows the curve.',
          'Pressure drop rises with the **square** of velocity. Doubling the flow in the same pipe gives about four times the loss, as the chart shows.'),
         ('Water at 20 °C, ε = 0.045 mm, friction factor from Swamee Jain, result in bar per 100 m:',
          'Water at 20 °C (998.2 kg/m³, 1.002 mPa·s), ε = 0.045 mm, friction factor from Swamee Jain, result in bar per 100 m:'),
     ],
     before='## Measuring friction loss on site',
     body_add=f'''## Worked example: choosing a line size for a pressure drop budget

A transfer line must carry {Qs * 3600:.0f} m³/h of water over {Ls:.0f} m of new steel pipe, and the pump can spare {budget:.1f} bar for straight pipe friction. Each candidate size uses its schedule 40 bore, ε = 0.045 mm and the Swamee Jain friction factor:

| Pipe (bore) | Velocity (m/s) | Re | f | h<sub>f</sub> (m) | ΔP (bar) | Within {budget:.1f} bar? |
|---|---|---|---|---|---|---|
{size_rows}
{pick[0]} is the smallest size that fits, at {pick[1]:.2f} m/s and {pick[5]:.2f} bar. The step from DN80 to DN100 cuts the loss by about three quarters, which is the 1 ÷ D⁵ effect at work. With fittings still to add, many designers would check whether the small remaining margin is enough or go one size up at the cost of a dearer pipe.

## Practical notes

- Water lines are usually designed for 1 to 3 m/s on the discharge side and below about 1.5 m/s on pump suctions, which keeps friction and noise moderate.
- Quote the result in metres of the fluid when it feeds a pump calculation, since pump curves are drawn in head, not pressure.
- For long water mains, the [Hazen Williams calculator](/engineering/hazen-williams/) is a quick cross check, but it only applies to water near room temperature.
''')

# ======================================================================= Pitot tube
v_def = math.sqrt(2 * 500 / 1.2)
assert round(v_def, 1) == 28.9
rho150 = 101325 * 0.02897 / (8.314 * 423.15)
v150 = 0.84 * math.sqrt(2 * 120 / rho150)
Q150 = v150 * math.pi * 0.6 ** 2 * 3600
assert round(rho150, 3) == 0.834 and round(v150, 2) == 14.25 and abs(Q150 - 58006) < 5  # page figure confirmed
pr = [410, 480, 520, 495, 430]
assert round(sum(math.sqrt(2 * p / 1.2) for p in pr) / 5, 3) == 27.872
assert round(math.sqrt(2 * sum(pr) / 5 / 1.2), 3) == 27.899
trows = ''
for T in [0, 20, 50, 100, 150, 200]:
    rho = 101325 * 0.02897 / (8.314 * (T + 273.15))
    trows += f"| {T} °C | {rho:.3f} | {math.sqrt(2 * 250 / rho):.2f} |\n"
v20 = math.sqrt(2 * 250 / (101325 * 0.02897 / (8.314 * 293.15)))
v200 = math.sqrt(2 * 250 / (101325 * 0.02897 / (8.314 * 473.15)))
wrows = ''
for v in [0.5, 1.0, 1.5, 2.0, 3.0]:
    dp = 0.5 * 998 * v * v
    wrows += f"| {v:.1f} | {c(dp, 1)} | {dp / (998 * g) * 1000:.1f} |\n"
dp_lo, dp_hi = 0.5 * 1.2 * 9 - 1, 0.5 * 1.2 * 9 + 1
v_lo, v_hi = math.sqrt(2 * dp_lo / 1.2), math.sqrt(2 * dp_hi / 1.2)
assert round(v_lo, 2) == 2.71 and round(v_hi, 2) == 3.27

edit('engineering/pitot-tube-velocity', date=U,
     description=("Calculate air or liquid velocity from Pitot tube differential pressure, density and probe coefficient, "
                  "with Pa and inH2O tables and hot gas corrections."),
     related=['engineering/pipe-flow-velocity', 'engineering/orifice-flow', 'physics/bernoulli-equation',
              'engineering/gas-flow-correction', 'engineering/air-changes-per-hour'],
     faq_add=[('What is the lowest air velocity a Pitot tube can measure?',
               f'In practice about 3 m/s. At that speed the velocity pressure is only {0.5 * 1.2 * 9:.1f} Pa, so a gauge that resolves ±1 Pa leaves the velocity anywhere from {v_lo:.2f} to {v_hi:.2f} m/s. '
               'Below that, a thermal or vane anemometer is the better tool.')],
     replace=[
         ('- **Estimate**: in fully developed turbulent pipe flow, average velocity is roughly 0.8\u20130.85 times the centreline velocity.',
          '- **Estimate**: in fully developed turbulent pipe flow, average velocity is roughly 0.8 to 0.85 times the centreline velocity.'),
     ],
     before='## How it is measured in practice',
     body_add=f'''## Same reading, different air temperature

A Pitot tube senses velocity pressure, ½ρv², so the same gauge reading means a higher velocity in lighter, hotter air. For 250 Pa on a standard tube (C = 1) at 101.325 kPa, with density from the ideal gas law for dry air:

| Air temperature | Density (kg/m³) | Velocity for 250 Pa (m/s) |
|---|---|---|
{trows}
Between 20 °C and 200 °C the reading is unchanged, yet the true velocity rises from {v20:.2f} to {v200:.2f} m/s, {100 * (v200 / v20 - 1):.0f}% more. This is why oven exhausts, dryers and boiler stacks always need a measured gas temperature alongside the Pitot reading.

## Pitot tubes in water

In liquids the dynamic pressure is much larger for the same speed, because water is over 800 times denser than air. With water at 998 kg/m³:

| Velocity (m/s) | Dynamic pressure (Pa) | Head (mm of water) |
|---|---|---|
{wrows}
A reading of 2,000 Pa therefore means {math.sqrt(2 * 2000 / 998):.2f} m/s. The head column is simply v² ÷ 2g, the height the water would rise in an open tube facing the flow, which is how Henri Pitot first measured river currents.
''')

# ======================================================================= Pump power
Ph = 998 * g * 50 / 3600 * 30
Ps = Ph / 0.7
assert round(Ph / 1000, 3) == 4.078 and round(Ps / 1000, 3) == 5.826
assert round(Ps / 1000 / 0.7457, 2) == 7.81
assert round(Ps / 0.9 / 1000 * 6000) == 38837 and round(Ps / 0.9 / 1000 * 6000 * 8, -2) == 310700
assert round(6 / 0.9 * 8000 * 0.12, -2) == 6400
assert round(0.8 ** 3 * 100) == 51
Hf = 2.9e5 / (998 * g) + 0.5
Phf = 998 * g * 0.0125 * Hf
assert round(Hf, 2) == 30.13 and round(Phf / 1000, 2) == 3.69 and round(Phf / 5900 * 100, 1) == 62.5
for Qh, row in [(5, [0.19, 0.39, 0.58, 0.97, 1.55]), (50, [1.94, 3.88, 5.83, 9.71, 15.53]), (200, [7.77, 15.53, 23.30, 38.84, 62.14])]:
    assert [round(998 * g * Qh / 3600 * H / 0.7 / 1000, 2) for H in (10, 20, 30, 50, 80)] == row
arows = ''
for r in [1.0, 0.9, 0.8, 0.7, 0.6]:
    arows += f"| {r * 100:.0f}% | {r * 50:.0f} | {r * r * 30:.1f} | {Ps * r ** 3 / 1000:.2f} | {r ** 3 * 100:.0f}% |\n"

edit('engineering/pump-power', date=U,
     title='Pump Power Calculator (Hydraulic and Shaft Power in kW)',
     description=("Calculate pump hydraulic power and shaft power in kW or hp from flow, head, density and efficiency, "
                  "with motor sizing, running cost and speed tables."),
     related=['engineering/darcy-weisbach-head-loss', 'engineering/pump-affinity-laws', 'engineering/npsh-available',
              'engineering/pressure-to-head', 'electrical/three-phase-motor-power'],
     faq_replace=[
         ('What motor size should I choose?', 'What motor size should I choose?',
          'Pick the next standard motor size above the shaft power at the highest expected duty, with a margin of about 20 to 25% for small motors up to 7.5 kW, 15% up to 22 kW and 10% above that.'),
         ('What is a typical centrifugal pump efficiency?', 'What is a typical centrifugal pump efficiency?',
          'About 40 to 65% for small pumps under 5 kW, 65 to 80% for medium pumps and 80 to 90% for large pumps, each at its best efficiency point.'),
     ],
     faq_add=[('How do I convert pump power from kW to hp?',
               f'Divide kW by 0.7457 for mechanical horsepower. The default shaft power of {Ps / 1000:.2f} kW is {Ps / 1000 / 0.7457:.2f} hp, so a 10 hp motor (7.5 kW) is the usual choice.')],
     replace=[
         ('| Small centrifugal (< 5 kW) | 40 \u2013 65% |\n| Medium centrifugal | 65 \u2013 80% |\n| Large centrifugal | 80 \u2013 90% |\n| Positive displacement | 70 \u2013 90% |',
          '| Small centrifugal (< 5 kW) | 40 to 65% |\n| Medium centrifugal | 65 to 80% |\n| Large centrifugal | 80 to 90% |\n| Positive displacement | 70 to 90% |'),
         ('| Up to 7.5 kW | +20\u201325% | Next standard size up |\n| 7.5\u201322 kW | +15% | Next standard size up |',
          '| Up to 7.5 kW | +20 to 25% | Next standard size up |\n| 7.5 to 22 kW | +15% | Next standard size up |'),
         ('Reducing speed by 20% with a VFD cuts power to about 51% \u2014 a large energy saving compared with throttling a valve.',
          'Reducing speed by 20% with a VFD cuts power to about 51%, a large energy saving compared with throttling a valve.'),
         ('with a margin of at least 0.5\u20131 m.', 'with a margin of at least 0.5 to 1 m. Check it with the [NPSH available calculator](/engineering/npsh-available/).'),
         ('Use the [Darcy\u2013Weisbach calculator](/engineering/darcy-weisbach-head-loss/) for the pipe friction part.',
          'Use the [pipe pressure drop calculator](/engineering/darcy-weisbach-head-loss/) for the pipe friction part.'),
     ],
     before='## Checking a pump in the field',
     body_add=f'''## Shaft power at reduced speed

Slowing the default pump with a variable speed drive moves flow, head and power along the affinity laws (flow ∝ n, head ∝ n², power ∝ n³), assuming the efficiency stays near {0.7 * 100:.0f}%:

| Speed | Flow (m³/h) | Head (m) | Shaft power (kW) | Power vs full speed |
|---|---|---|---|---|
{arows}
These figures hold when the system is mostly friction, such as a circulating loop. Where a large part of the head is static lift, the whole pump curve falls to {0.6 ** 2 * 100:.0f}% of its full speed head at 60% speed, so a system with 15 m of static lift may get little or no flow instead of the {0.6 * 50:.0f} m³/h in the table. Work out the static and friction parts separately, then use the [pump affinity laws calculator](/engineering/pump-affinity-laws/) on the point where the reduced speed curve meets the system curve.
''')

# ======================================================================= Reynolds number
Re_def = 998 * 2 * 0.1 / 0.001002
assert round(Re_def) == 199202
assert round(998.2 * 1 * 0.05 / 0.001792 * 999.8 / 998.2) == 27896
assert round(2300 * 1.002e-3 / (998.2 * 0.025) * 1000) == 92
assert round(1.204 * 6 * (2 * 0.4 * 0.2 / 0.6) / 1.81e-5) == 106431
Qr = 50 / 3600
Re_q = 4 * 998 * Qr / (math.pi * 0.1 * 1.002e-3)
v_q = Qr / (math.pi * 0.1 ** 2 / 4)
assert round(v_q, 3) == 1.768
crow = ''
fluids = [('Water, 20 °C', 998, 1.002e-3), ('Light oil, 100 cP', 880, 0.1), ('Air, 20 °C', 1.204, 1.81e-5)]
for nm, rho, mu in fluids:
    for Dmm in (25, 50, 100):
        D = Dmm / 1000
        crow += f"| {nm} | {Dmm} | {2300 * mu / (rho * D):.3f} | {4000 * mu / (rho * D):.3f} |\n"

edit('engineering/reynolds-number', date=U,
     title='Reynolds Number Calculator (Laminar or Turbulent Flow)',
     description=("Calculate the Reynolds number for pipe or duct flow from density, velocity, diameter and viscosity, "
                  "and see if the flow is laminar or turbulent."),
     related=['engineering/pipe-flow-velocity', 'engineering/darcy-weisbach-head-loss', 'engineering/kinematic-viscosity',
              'engineering/vortex-shedding-frequency', 'engineering/orifice-flow'],
     faq_add=[('How do I calculate the Reynolds number from flow rate?',
               f'Use Re = 4ρQ ÷ (πDμ), which avoids working out the velocity first. For 50 m³/h of water in a 100 mm bore, '
               f'Re = 4 × 998 × {Qr:.5f} ÷ (π × 0.1 × 0.001002) = {c(Re_q)}, and the mean velocity is {v_q:.2f} m/s.')],
     replace=[
         ('- **ρ** \u2014 density (kg/m³)\n- **v** \u2014 mean velocity (m/s)\n- **D** \u2014 inner diameter (m)\n- **μ** \u2014 dynamic viscosity (Pa·s; 1 cP = 0.001 Pa·s)\n\nRe has no units \u2014 as long as the inputs are consistent.',
          '- **ρ** is density (kg/m³)\n- **v** is mean velocity (m/s)\n- **D** is inner diameter (m)\n- **μ** is dynamic viscosity (Pa·s; 1 cP = 0.001 Pa·s)\n\nRe has no units, as long as the inputs are consistent.'),
         ('Water at 20 °C (ρ = 998.2 kg/m³, μ = 1.002 cP) flowing at 2 m/s in a 100 mm pipe:\n\nRe = 998.2 × 2 × 0.1 ÷ 0.001002 ≈ **199,000** → turbulent',
          f'Water at about 20 °C (ρ = 998 kg/m³, μ = 1.002 cP = 0.001002 Pa·s) flowing at 2 m/s in a 100 mm (0.1 m) bore:\n\nRe = 998 × 2 × 0.1 ÷ 0.001002 = **{c(Re_def)}**, far above 4,000, so the flow is turbulent'),
         ('| 2,300 \u2013 4,000 | Transitional |', '| 2,300 to 4,000 | Transitional |'),
         ('- **Orifice plates**: discharge coefficients are well defined above about Re = 5,000\u201310,000.\n- **Vortex meters**: need Re above about 10,000\u201320,000 to shed vortices reliably.',
          '- **Orifice plates**: discharge coefficients are well defined above about Re = 5,000 to 10,000.\n- **Vortex meters**: need Re above about 10,000 to 20,000 to shed vortices reliably.'),
         ('Flow of a 100 cP oil at 1 m/s in a 50 mm pipe gives Re ≈ 450 \u2014 laminar.',
          'Flow of a 100 cP oil (880 kg/m³) at 1 m/s in a 50 mm pipe gives Re = 440, which is laminar.'),
         ('| Diesel | 2 \u2013 4 |', '| Diesel | 2 to 4 |'),
         ('| Honey | 2,000 \u2013 10,000 |', '| Honey | 2,000 to 10,000 |'),
         ('## Result with the default values\n\nThe defaults describe water at about 20 °C (998 kg/m³, 1.002 cP) at 2 m/s in a 100 mm bore. Re = 998 × 2 × 0.1 ÷ 0.001002 = **199,202**, well into the turbulent band.\n',
          f'''## Velocity at the regime limits

Rearranging the formula gives the velocity at which a fluid reaches Re = 2,300 (end of laminar flow) and Re = 4,000 (start of fully turbulent flow): v = Re × μ ÷ (ρD).

| Fluid | Bore (mm) | Laminar below (m/s) | Turbulent above (m/s) |
|---|---|---|---|
{crow}
Water is laminar only at a few centimetres per second, so almost every water line runs turbulent. A 100 cP oil in a 25 mm line stays laminar up to about {2300 * 0.1 / (880 * 0.025):.1f} m/s, faster than most oil lines ever run, which is why lube and fuel oil systems need laminar friction factors and meters suited to low Reynolds numbers.
'''),
     ])

print('done')
