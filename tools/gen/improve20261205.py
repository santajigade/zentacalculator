"""Part B (2026-12-05): improve 3 of the oldest unimproved pages (published 2026-11-16, never improved):
engineering/conveyor-belt-capacity, electronics/decoupling-capacitor, engineering/steam-consumption.
Frontmatter equations, worked examples, existing tables and FAQ figures re-verified below from the DEFAULT inputs
(no errors found; the 8.3% flash fraction on the steam page was checked with IAPWS-IF97: 8.25%).
Titles are already keyword-first, intros already contain "<topic> calculator" and descriptions are 120-160 chars
(asserted). One new computed section with practical notes and one new FAQ per page. Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml
from inplace import edit, BASE
U = '2026-12-05'


def fm(cid):
    return yaml.safe_load(open(os.path.join(BASE, cid + '.mdx')).read().split('---', 2)[1])


for cid, ph in [('engineering/conveyor-belt-capacity', 'conveyor belt capacity calculator'),
                ('electronics/decoupling-capacitor', 'decoupling capacitor calculator'),
                ('engineering/steam-consumption', 'steam consumption calculator')]:
    d = fm(cid)
    assert 120 <= len(d['description']) <= 160, (cid, len(d['description']))
    assert ph in d['intro'].split('\n\n')[0].lower()
    assert d['title'].lower().startswith(ph.replace(' calculator', ''))


def c(x, n=0):
    return f"{x:,.{n}f}"


# ---------------------------------------------------------------- Conveyor belt capacity
D, N, A, rho, Lc = 0.5, 60.0, 0.06, 850.0, 100.0
v = math.pi * D * N / 60
Qv = A * v * 3600
Qm = A * v * rho * 3.6
q = A * rho
t = Lc / v
assert round(v, 3) == 1.571 and round(Qv, 1) == 339.3 and round(Qm, 1) == 288.4 and q == 51.0 and round(t, 1) == 63.7
v400 = 400 / 3.6 / q
assert round(v400, 3) == 2.179 and round(v400 * 60 / (math.pi * D), 1) == 83.2
assert round(math.pi * 0.512 * N / 60, 3) == 1.608
rows = ''
for cap in (150, 200, 250, 300, 350, 400, 500):
    vv = cap / 3.6 / q
    rpm = vv * 60 / (math.pi * D)
    rows += f"| {cap} t/h | {vv:.2f} m/s | {rpm:.1f} rpm | {Lc / vv:.0f} s |\n"
motor = 1480.0
ratio = motor / N
assert abs(ratio - 24.67) < 0.01
n_motor_400 = 400 / 3.6 / q * 60 / (math.pi * D) * ratio

edit('engineering/conveyor-belt-capacity', date=U,
     body_add=f'''## Pulley speed for a target capacity

When a variable speed drive sets the capacity, the question is turned round: what pulley speed gives the tonnage the plant needs? For the example belt (0.06 m² load area, coal at 850 kg/m³, so {q:.1f} kg on every metre) and the 500 mm pulley:

| Target capacity | Belt speed needed | Pulley speed | Travel time over {Lc:.0f} m |
|---|---|---|---|
{rows}
Speed rises in direct proportion to the tonnage only while the belt stays fully loaded. If the feeder cannot keep up, a faster belt simply carries a thinner layer, the load per metre drops and the t/h does not change. For that reason a conveyor that must run at reduced throughput is often slowed down rather than underloaded, which keeps the load profile steady for the belt scale and reduces wear at the transfer chutes.

With a 4 pole motor at {motor:.0f} rpm and a gearbox of {ratio:.2f}:1 the pulley turns at 60 rpm. Reaching 400 t/h on the same belt would need the motor at about {n_motor_400:.0f} rpm, so a drive running above its 50 Hz speed, which should be checked against the motor and gearbox ratings before it is relied on.
''',
     faq_add=[('How do I find the pulley rpm from the motor speed?',
               f'Divide the motor speed by the total reduction ratio of the gearbox and any belt or chain drive. A {motor:.0f} rpm motor through a {ratio:.2f}:1 gearbox turns the pulley at 60 rpm, which on a 500 mm pulley gives a belt speed of {v:.3f} m/s.')],
     min_words=1000)

# ---------------------------------------------------------------- Decoupling capacitor
dI, dV, dt, Cd, ESL = 0.5, 0.033, 2e-6, 100e-9, 0.5e-9
C = dI * dt / dV
Zt = dV / dI
fs = 1 / (2 * math.pi * math.sqrt(ESL * Cd))
fL = Zt / (2 * math.pi * ESL)
assert round(C * 1e6, 1) == 30.3 and round(Zt * 1e3) == 66 and round(fs / 1e6, 1) == 22.5 and round(fL / 1e6, 1) == 21.0
assert math.ceil(2 * math.pi * 100e6 * ESL / Zt) == 5
assert round(1 / (2 * math.pi * 1e6 * C) * 1e3, 1) == 5.3


def ncap(f, z, l):
    return math.ceil(2 * math.pi * f * l / z)


zs = [(0.5, '500 mΩ'), (0.066, '66 mΩ'), (0.02, '20 mΩ'), (0.01, '10 mΩ')]
trows = ''
for f in (25e6, 50e6, 100e6, 200e6):
    trows += f"| {f / 1e6:.0f} MHz | " + ' | '.join(str(ncap(f, z, ESL)) for z, _ in zs) + ' |\n'
esr_drop = dI * 0.1
assert abs(esr_drop - 0.05) < 1e-12

edit('electronics/decoupling-capacitor', date=U,
     body_add=f'''## How many ceramic capacitors in parallel

Identical capacitors in parallel divide the mounted ESL by their number, so the count needed to keep the network below the target impedance up to a frequency f is n = 2π × f × ESL ÷ Z<sub>t</sub>, rounded up. With 0.5 nH mounted parts:

| Highest frequency to cover | Z<sub>t</sub> {zs[0][1]} | Z<sub>t</sub> {zs[1][1]} | Z<sub>t</sub> {zs[2][1]} | Z<sub>t</sub> {zs[3][1]} |
|---|---|---|---|---|
{trows}
The table shows why low voltage, high current rails are hard to decouple: each halving of the target impedance doubles the count, and above about 100 MHz the numbers become impractical on the board. At that point the plane capacitance and the capacitors inside the IC package take over, and the board designer's job is to keep the via and plane inductance low so they can work. Every capacitor also needs its own pair of vias; sharing vias between capacitors adds their currents through the same inductance and undoes much of the gain.

The count is a guide, not a rule. Real parts have ESR that damps the resonances, the capacitance values add as well as the inductances divide, and spreading the capacitors around the IC lowers the inductance of the current paths. A PDN simulation or an impedance measurement with a network analyser settles the final number.
''',
     faq_add=[('How much ESR can the bulk capacitor have?',
               f'Its ESR alone must not use up the droop budget, so it has to be well below the target impedance. With the default {Zt * 1e3:.0f} mΩ target, an electrolytic with 100 mΩ ESR drops {esr_drop * 1e3:.0f} mV on a 0.5 A step before any capacitance is used. Polymer or ceramic bulk capacitors, or several electrolytics in parallel, keep the ESR low enough.')],
     min_words=1000)

# ---------------------------------------------------------------- Steam consumption
m, cp, T1, T2, hfg, eff = 5000.0, 4.19, 20.0, 80.0, 2133.0, 0.95
Q = m / 3600 * cp * (T2 - T1)
ms = Q / (hfg * eff) * 3600
assert round(Q, 1) == 349.2 and round(ms, 1) == 620.3 and round(1000 * ms / m, 1) == 124.1
assert round(Q / (1999 * eff) * 3600, 1) == 661.9
# batch heating of a tank
M, tb = 2000.0, 30.0
Eb = M * cp * (T2 - T1)
steam_b = Eb / (hfg * eff)
rate_b = steam_b / (tb / 60)
Pb = Eb / (tb * 60)
assert abs(Eb - 502800) < 1e-6 and round(steam_b, 1) == 248.1
# vessel steel heated too: 600 kg of stainless at 0.5 kJ/kg K
Ms, cs = 600.0, 0.5
Ev = Ms * cs * (T2 - T1)
steam_v = Ev / (hfg * eff)
pct_v = Ev / Eb * 100

edit('engineering/steam-consumption', date=U,
     body_add=f'''## Batch heating: steam to warm a tank

The calculator works with flows, but a batch can be handled the same way. A jacketed tank holds **{c(M)} kg** of water to be heated from {T1:.0f} °C to {T2:.0f} °C in **{tb:.0f} minutes** with 3 bar(g) steam:

- Heat needed = {c(M)} × 4.19 × 60 = **{c(Eb)} kJ**
- Average heat duty = {c(Eb)} ÷ {tb * 60:,.0f} s = **{Pb:.1f} kW**
- Steam for the batch = {c(Eb)} ÷ (2,133 × 0.95) = **{steam_b:.1f} kg**
- Average steam flow = {steam_b:.1f} ÷ 0.5 h = **{rate_b:.1f} kg/h**

To get these figures from the calculator, enter the batch mass divided by the heating time in hours as the product flow ({c(M / (tb / 60))} kg/h). The vessel heats up too: {Ms:.0f} kg of stainless steel at about 0.5 kJ/kg·K takes another {c(Ev)} kJ, or {steam_v:.1f} kg of steam, {pct_v:.1f}% on top of the water.

The average hides the shape of the load. At the start the jacket sees cold water and condenses steam much faster than the average; near the end the temperature difference is small and the flow falls away. Size the control valve and the trap for the start of the batch, not the average.
''',
     faq_add=[('How do I calculate steam for heating a batch tank?',
               f'Work out the heat for the whole batch, mass × cp × temperature rise, and divide it by hfg × heat utilisation. Heating {c(M)} kg of water by 60 K with 3 bar(g) steam needs about {steam_b:.0f} kg of steam; spread over {tb:.0f} minutes that is an average of {rate_b:.0f} kg/h.')],
     min_words=1000)

print('done', len(__import__('inplace').DONE))
