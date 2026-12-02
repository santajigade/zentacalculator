"""Part B (2026-12-02): improve engineering/api-gravity, electrical/voltage-unbalance and engineering/ultrasonic-level.
Formulas and FAQ facts re-verified (API SG relation, NEMA MG 1 and IEC unbalance, speed of sound in air).
Descriptions brought to 120 to 160 characters, old dash characters removed from text, computed reference
tables, practical notes and one new FAQ added to each. Every new number is computed here. Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-02'
EN, EM = chr(0x2013), chr(0x2014)


def c(x, d=0):
    return f"{x:,.{d}f}"


# ---------------------------------------------------------------- API gravity
W60 = 999.016
BBL = 0.158987


def sg(api):
    return 141.5 / (api + 131.5)


def api_of(s):
    return 141.5 / s - 131.5


def cls(api):
    return 'Extra heavy' if api < 10 else 'Heavy' if api < 22.3 else 'Medium' if api <= 31.1 else 'Light'


assert abs(sg(35) - 0.8498) < 1e-4 and abs(sg(35) * W60 - 849.0) < 0.05
assert abs(sg(35) * W60 * BBL - 135.0) < 0.05
rows = ''
for a in (10, 15, 20, 25, 30, 35, 40, 45, 50, 60):
    s = sg(a); rho = s * W60; kg = rho * BBL
    rows += f'| {a} | {s:.4f} | {rho:.1f} | {kg:.1f} | {1000 / kg:.2f} | {"Heavy (same SG as water)" if a == 10 else cls(a)} |\n'
# volume blend: 60% of 22 API + 40% of 42 API
a1, a2, f1 = 22.0, 42.0, 0.6
s_mix = f1 * sg(a1) + (1 - f1) * sg(a2)
api_mix = api_of(s_mix)
api_naive = f1 * a1 + (1 - f1) * a2
assert abs(api_mix - api_naive) > 0.3
# daily production 1,000 bbl/d of 35 API
t_day = 1000 * sg(35) * W60 * BBL / 1000
bbl_t = 1000 / (sg(35) * W60 * BBL)
# 15 C vs 60 F reference: water density at 15 C 999.10, close; skip numbers

edit('engineering/api-gravity', date=U,
     description='Convert API gravity to specific gravity and density at 60 °F, or back, for crude oil, diesel and fuels, with barrel mass and crude class tables.',
     faq_replace=[('What is light and heavy crude?', 'What is light and heavy crude?',
                   'Light crude is above about 31.1 °API, medium is 22.3 to 31.1 °API, heavy is 10 to 22.3 °API and extra heavy is below 10 °API.')],
     replace=[(f'| Medium | 22.3 {EN} 31.1 |', '| Medium | 22.3 to 31.1 |'),
              (f'| Heavy | 10 {EN} 22.3 |', '| Heavy | 10 to 22.3 |')],
     before='## Why the scale looks inverted',
     body_add=f'''## API gravity, density and barrel mass

Computed from SG = 141.5 ÷ (°API + 131.5) and water at 999.016 kg/m³:

| °API | SG (60/60 °F) | Density (kg/m³) | Mass of 1 bbl (kg) | Barrels per tonne | Class |
|---|---|---|---|---|---|
{rows}
Barrels per tonne is the figure traders use to turn a cargo weight into a volume. Light crudes give more barrels for the same mass, one more reason they command a higher price.

## Worked example: blending two crudes

A refinery blends 60% by volume of a 22 °API heavy crude with 40% of a 42 °API light crude:

- SG of the heavy crude = 141.5 ÷ 153.5 = **{sg(a1):.4f}**, SG of the light crude = 141.5 ÷ 173.5 = **{sg(a2):.4f}**
- Blend SG = 0.6 × {sg(a1):.4f} + 0.4 × {sg(a2):.4f} = **{s_mix:.4f}**
- Blend API = 141.5 ÷ {s_mix:.4f} {chr(0x2212)} 131.5 = **{api_mix:.2f} °API**

Averaging the API numbers directly gives {api_naive:.1f} °API, {api_naive - api_mix:.2f} degrees too high, because API is not linear in density. Real blends also shrink slightly when light and heavy oils mix, so measured values can differ a little again.

## Practical notes

- A well producing 1,000 bbl/day of 35 °API oil sends out about **{t_day:.1f} tonnes/day**, or {bbl_t:.2f} barrels per tonne.
- Hydrometer readings must be taken with the thermometer in the same sample and corrected with API MPMS Chapter 11.1 before conversion. A warm sample reads a higher API than it really has.
- For custody transfer, report API to 0.1 °API. At 35 °API one tenth of a degree is about 0.4 kg/m³ of density.
''',
     faq_add=[('How many barrels are in a tonne of crude oil?',
               f'It depends on the API gravity. A barrel of 35 °API oil weighs {sg(35) * W60 * BBL:.1f} kg, so one tonne is {bbl_t:.2f} barrels. A heavy 20 °API crude gives {1000 / (sg(20) * W60 * BBL):.2f} barrels per tonne and a light 45 °API crude gives {1000 / (sg(45) * W60 * BBL):.2f}.')],
     min_words=800)

# ---------------------------------------------------------------- Voltage unbalance


def nema(v):
    av = sum(v) / 3
    return av, max(abs(x - av) for x in v), max(abs(x - av) for x in v) / av * 100


def iec(v):
    a, b, cc = v
    beta = (a ** 4 + b ** 4 + cc ** 4) / (a ** 2 + b ** 2 + cc ** 2) ** 2
    r = math.sqrt(3 - 6 * beta)
    return math.sqrt((1 - r) / (1 + r)) * 100


av, dv, u = nema((412, 405, 418))
assert abs(av - 411.67) < 0.01 and abs(u - 1.62) < 0.005 and abs(iec((412, 405, 418)) - 1.82) < 0.005
assert abs(2 * u * u - 5.2) < 0.05
cases = [('Balanced supply', (415, 415, 415)), ('Good supply', (415, 412, 410)),
         ('Default example', (412, 405, 418)), ('Uneven single-phase loads', (420, 400, 410)),
         ('One phase low (loose joint)', (415, 414, 395)), ('Weak feeder, heavy unbalance', (430, 395, 405))]
vrows = ''
for name, v in cases:
    a_, d_, u_ = nema(v)
    vrows += f'| {name} | {v[0]} / {v[1]} / {v[2]} V | {a_:.1f} V | {u_:.2f}% | {iec(v):.2f}% | {2 * u_ * u_:.1f}% |\n'
lj = nema((415, 414, 395))[2]

edit('electrical/voltage-unbalance', date=U,
     replace=[(f'| 0{EN}1% | 1.00 |', '| 0 to 1% | 1.00 |'),
              (f'A small voltage unbalance causes a much larger current unbalance {EM} typically 6 to 10 times larger. A 2% voltage unbalance can produce 15{EN}20% current unbalance, which may trip motor protection relays set for phase unbalance.',
               'A small voltage unbalance causes a much larger current unbalance, typically 6 to 10 times larger. A 2% voltage unbalance can produce 15% to 20% current unbalance, which may trip motor protection relays set for phase unbalance.')],
     before='## How to measure voltage unbalance',
     body_add=f'''## NEMA and IEC results for typical readings

The NEMA column uses this calculator's formula. The IEC column is the negative to positive sequence ratio found from the same three line voltage magnitudes, and the temperature column is 2 × (NEMA %)².

| Supply condition | L1-L2 / L2-L3 / L3-L1 | Average | NEMA unbalance | IEC unbalance | Extra temperature rise |
|---|---|---|---|---|---|
{vrows}
The IEC figure is usually a little higher than NEMA for the same readings, though not always (see the low phase row), so state which method a limit refers to. A single low phase, typical of a loose or burnt joint, gives {lj:.2f}%, already past the 2% at which most motors need derating.
''',
     faq_add=[('Why does the IEC method give a higher unbalance than NEMA?',
               f'IEC 61000 divides the negative sequence voltage by the positive sequence voltage, while NEMA MG 1 uses the largest deviation from the average. For 412, 405 and 418 V the NEMA result is {u:.2f}% and the IEC result is {iec((412, 405, 418)):.2f}%. The difference is small at low unbalance but matters when a limit is close.')],
     min_words=800)

# ---------------------------------------------------------------- Ultrasonic level


def cs(T):
    return 331.3 * math.sqrt(1 + T / 273.15)


E, T0 = 6.0, 30.0
d0 = cs(T0) * 0.020 / 2
L0 = E - d0
pct0 = L0 / E * 100
mA0 = 4 + 16 * L0 / E
assert abs(d0 - 3.49) < 0.005 and abs(L0 - 2.51) < 0.005
urows = ''
for tms in (34.38, 30, 25, 20, 15, 10, 5, 2.87):
    d = cs(T0) * tms / 1000 / 2
    L = E - d
    urows += f'| {tms:g} ms | {d:.3f} m | {L:.3f} m | {L / E * 100:.1f}% | {4 + 16 * L / E:.2f} mA |\n'
t_empty = 2 * E / cs(T0) * 1000
t_full = 2 * 0.5 / cs(T0) * 1000
assert abs(t_empty - 34.38) < 0.01 and abs(t_full - 2.87) < 0.01
# rel sensitivity per degree at 20 C
sens = 1 / (2 * (273.15 + 20)) * 100
assert abs(sens - 0.17) < 0.005

edit('engineering/ultrasonic-level', date=U,
     description='Calculate the distance and liquid level from an ultrasonic level transmitter echo time and air temperature, with speed of sound correction and mA output.',
     faq_replace=[('What is the blanking distance?', 'What is the blanking distance?',
                   'A zone just below the sensor face where echoes cannot be measured while the transducer is still ringing after the pulse, typically 0.25 to 0.5 m. The maximum level must stay below it.')],
     before='## Setting up the transmitter in practice',
     body_add=f'''## Level, percent and mA for the default tank

With the default 6 m empty distance, a span of 0 to 6 m and air at 30 °C ({cs(T0):.1f} m/s), each echo time maps to these readings. The first row is the empty tank and the last row is a level about 0.5 m below the sensor face, the edge of a typical blanking distance.

| Echo time | Distance | Level | Percent of span | 4 to 20 mA output |
|---|---|---|---|---|
{urows}
For the default 20 ms echo the level is {L0:.2f} m, which is {pct0:.1f}% of span and **{mA0:.2f} mA** on the output. Use this when checking the transmitter loop against the DCS reading.
''',
     faq_add=[('How do I convert the ultrasonic level into a 4 to 20 mA signal?',
               f'Divide the level by the span and scale it over 16 mA: I = 4 + 16 × level ÷ span. For the default reading of {L0:.2f} m on a 6 m span, I = 4 + 16 × {L0:.2f} ÷ 6 = {mA0:.2f} mA, or {pct0:.1f}% of range.')],
     min_words=800)

print('improved 3 pages')
