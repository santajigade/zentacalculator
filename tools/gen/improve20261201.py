"""Part B (2026-12-01): improve chemistry/gcv-to-ncv, chemistry/combustion-air and math/unit-circle.
Formulas and FAQ facts re-verified; every new number is computed here. Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-01'
MINUS = chr(0x2212)


def neg(x, d):
    return f"{x:.{d}f}".replace('-', MINUS)


# ---------------------------------------------------------------- GCV to NCV
LH, WH = 2.442, 8.936


def ncv(g, h, mo):
    return g - LH * (WH * h + mo)


assert abs(ncv(45.6, 0.135, 0) - 42.654) < 1e-3
# boiler efficiency on GCV basis converted to NCV basis
fuels = [('Natural gas (methane)', 55.5, 0.2513, 0), ('Diesel', 45.6, 0.135, 0),
         ('Indian coal (as fired)', 16.7, 0.028, 0.06), ('Wood, 30% moisture', 14.0, 0.06 * 0.7, 0.3)]
erow = ''
eff = {}
for nm, g, h, mo in fuels:
    n = ncv(g, h, mo)
    e_n = 0.85 * g / n
    eff[nm] = e_n
    erow += f"| {nm} | {g:.1f} | {n:.2f} | 85.0% | {e_n * 100:.1f}% |\n"
e_d = eff['Diesel']
# moisture at which wood (20 MJ/kg, 6% H dry) yields zero net heat
# 20(1-x) - 2.442(8.936*0.06(1-x) + x) = 0
a = 20 - LH * WH * 0.06
x0 = a / (a + LH)
# price per useful MJ example: coal at 16.7 GCV, wet vs dry basis error
g_ad, m_ad, m_ar = 18.0, 0.04, 0.12
g_ar = g_ad * (1 - m_ar) / (1 - m_ad)

edit('chemistry/gcv-to-ncv', date=U, phrase='GCV to NCV calculator',
     intro=("The gross calorific value of a fuel counts the heat recovered when the water formed in combustion condenses; "
            "the net value assumes that water leaves the stack as vapour. This GCV to NCV calculator subtracts the latent "
            "heat of that water, worked out from the fuel's hydrogen and moisture.\n\n"
            "Energy auditors, boiler engineers and fuel buyers use it to compare efficiencies, fuel prices and emission "
            "factors quoted on different bases."),
     description='Convert gross calorific value (GCV, HHV) to net calorific value (NCV, LHV) from fuel hydrogen and moisture, in MJ/kg, kcal/kg and BTU/lb.',
     before='## Practical notes',
     body_add=f'''## Converting a boiler efficiency between GCV and NCV

The heat output of a boiler is the same whichever basis you use, so an efficiency moves in inverse proportion to the calorific value it is divided by: η<sub>NCV</sub> = η<sub>GCV</sub> × GCV ÷ NCV. For a diesel boiler measured at 85.0% on GCV, η<sub>NCV</sub> = 85.0 × 45.6 ÷ 42.654 = **{e_d * 100:.1f}%**. The same 85% boiler looks very different on other fuels:

| Fuel | GCV (MJ/kg) | NCV (MJ/kg) | Efficiency on GCV | Same boiler on NCV |
|---|---|---|---|---|
{erow}
Gas and wet biomass show the biggest jump because they form the most water per MJ. When two suppliers quote efficiencies, convert both to one basis before comparing.

## Correcting the GCV to the moisture you actually burn

Laboratories often report coal on an air-dried basis, with only a few percent of moisture, while the coal reaching the mill carries more. The dry part scales by (1 − M<sub>ar</sub>) ÷ (1 − M<sub>ad</sub>). Coal with a GCV of 18.0 MJ/kg at 4% air-dried moisture, fired at 12% total moisture, has an as-received GCV of 18.0 × 0.88 ÷ 0.96 = **{g_ar:.2f} MJ/kg**. Enter that figure with 12% moisture and the as-received hydrogen; entering the air-dried GCV with the as-received moisture overstates the NCV.
''',
     faq_add=[('How do I convert a boiler efficiency from GCV to NCV basis?',
               f'Multiply by GCV ÷ NCV, because the useful heat is the same on both bases. A diesel boiler at 85.0% on GCV (45.6 MJ/kg) is {e_d * 100:.1f}% on NCV (42.65 MJ/kg). Divide by the same ratio to go from NCV back to GCV.'),
              ('At what moisture does wet wood give no net heat?',
               f'With 20 MJ/kg GCV and 6% hydrogen when dry, the NCV falls to zero at about {x0 * 100:.0f}% moisture on an as-received basis: all the heat released goes into evaporating water. In practice wood above about 55 to 60% moisture will not sustain a flame without support fuel.')],
     min_words=800)

# Common mistakes for gcv-to-ncv appended at the end
edit('chemistry/gcv-to-ncv', date=U,
     body_add='''## Common mistakes

- **Entering percentages as whole numbers in a spreadsheet.** The formula takes mass fractions: 13.5% hydrogen is 0.135, and using 13.5 makes the NCV hugely negative.
- **Counting the moisture twice.** Some fuel analyses report hydrogen including the hydrogen bound in moisture. Subtract 0.1119 × M from it before using this formula, or the latent heat of the moisture is charged twice.
- **Using 2.257 MJ/kg instead of 2.442 MJ/kg.** 2.257 MJ/kg is the latent heat at 100 °C. Calorific values are referred to 25 °C, where the figure is 2.442 MJ/kg.
- **Comparing kcal/kg on different bases.** A coal priced at 4,000 kcal/kg GCV air dried is not the same coal as 4,000 kcal/kg NCV as received; convert both before comparing price per useful kcal.
- **Applying the mass formula to MJ/Nm³ figures.** Gas values per normal cubic metre must be converted to MJ/kg with the gas density first.
''')

# ---------------------------------------------------------------- Combustion air
C, H, O, S, EA, mf = 0.859, 0.12, 0.007, 0.005, 0.15, 100.0
O2r = 2.6641 * C + 7.9360 * H + 0.9981 * S - O
A0 = O2r / 0.2314
A = A0 * (1 + EA)
Qn = A * mf / 1.2922
assert abs(A0 - 14.00) < 0.01 and abs(A * mf - 1610) < 1
co2 = 3.6641 * C
h2o = 8.936 * H
so2 = 1.9981 * S
n2 = (1 - 0.2314) * A
o2x = 0.2314 * A - O2r
tot = co2 + h2o + so2 + n2 + o2x
assert abs(tot - (A + C + H + O + S)) < 1e-3
frow = ''
for nm, v in (('CO₂', co2), ('H₂O', h2o), ('SO₂', so2), ('N₂ and argon', n2), ('Excess O₂', o2x)):
    frow += f"| {nm} | {v:.3f} | {v * mf:,.0f} | {v / tot * 100:.1f}% |\n"
T_in, p_in = 40.0, 1.01325
Qa = Qn * (T_in + 273.15) / 273.15 * 1.01325 / p_in
# flue gas oxygen by volume, dry, approx: moles
nO2 = o2x / 31.998
nN2 = n2 / 28.16
nCO2 = co2 / 44.009
nSO2 = so2 / 64.064
o2_dry = nO2 / (nO2 + nN2 + nCO2 + nSO2) * 100

edit('chemistry/combustion-air', date=U, phrase='combustion air calculator',
     intro=("Every kilogram of fuel needs a fixed mass of oxygen to burn completely, set by its carbon, hydrogen and sulphur "
            "content. This combustion air calculator works out the stoichiometric oxygen and air from the ultimate analysis, "
            "then adds excess air to give the actual air to fuel ratio and air flow.\n\n"
            "Boiler, furnace and burner engineers use it to size forced draft fans, set burner air and check combustion "
            "test results."),
     before='## Practical notes',
     body_add=f'''## Flue gas produced

All the air and fuel (except ash and moisture handling) leaves as flue gas, so the gas mass is the actual air plus the burnt fuel. For the heavy fuel oil example at 15% excess air and 100 kg/h:

| Product | kg per kg fuel | kg/h | Mass share |
|---|---|---|---|
{frow}| **Total** | **{tot:.2f}** | **{tot * mf:,.0f}** | 100% |

CO₂ is 3.664 × C, water is 8.936 × H, SO₂ is 1.998 × S, the nitrogen and argon are 76.86% of the air mass, and the excess oxygen is what the air brought minus what the fuel used. On a dry volume basis that excess oxygen is about **{o2_dry:.1f}% O₂**, which is the figure a flue gas analyser should read at 15% excess air on this fuel. Induced draft fans and stacks are sized on this gas flow, not on the air flow.

## From normal cubic metres to fan inlet flow

Fans move actual volume. The example needs {Qn:,.0f} Nm³/h at 0 °C; if the fan draws air at {T_in:.0f} °C and atmospheric pressure, the inlet flow is {Qn:,.0f} × {T_in + 273.15:.2f} ÷ 273.15 = **{Qa:,.0f} m³/h**. Add the margin your design code requires (often 10 to 20% on flow) and correct further for altitude, where lower pressure raises the actual volume again.
''',
     faq_add=[('How much flue gas does 1 kg of fuel produce?',
               f'Roughly the actual air plus the fuel burnt. Heavy fuel oil at 15% excess air needs {A:.2f} kg of air per kg and produces about {tot:.2f} kg of flue gas per kg, of which {co2:.2f} kg is CO₂ and {h2o:.2f} kg is water vapour.'),
              ('How do I convert combustion air from Nm³/h to actual m³/h?',
               f'Multiply by (T + 273.15) ÷ 273.15 and by 1.01325 ÷ p, with T in °C and p in bar absolute. {Qn:,.0f} Nm³/h of air drawn at {T_in:.0f} °C and 1.01325 bar is about {Qa:,.0f} m³/h at the fan inlet.')],
     min_words=800)

edit('chemistry/combustion-air', date=U,
     body_add='''## Common mistakes

- **Mixing dry and as-fired analyses.** A dry coal analysis applied to wet coal flow overstates the air by the moisture fraction; convert the analysis to the as-fired basis first.
- **Forgetting the oxygen already in the fuel.** Oven-dry wood is about 43% oxygen by mass; ignoring it raises the theoretical oxygen from 1.38 to 1.81 kg per kg, overstating the air by about 31%.
- **Using 21% instead of 23.14%.** Oxygen is 20.95% of air by volume but 23.14% by mass. Dividing a mass of oxygen by 0.21 overstates the air by about 10%.
- **Sizing the fan in Nm³/h.** A fan at 40 °C moves about 15% more actual volume than the normal flow suggests.
- **Treating excess air as a percentage of the actual air.** Excess air is measured against the stoichiometric air: 15% excess means 1.15 × A<sub>0</sub>, not A<sub>0</sub> ÷ 0.85.
''')

# ---------------------------------------------------------------- Unit circle
def red(t):
    t0 = t % 360.0
    q = int(t0 // 90) + 1
    r = min(t0 % 180, 180 - t0 % 180)
    return t0, q, r


cases = [-210, 510, -45, 1000, 765, -1110]
urow = ''
for t in cases:
    t0, q, r = red(t)
    s, c = math.sin(math.radians(t)), math.cos(math.radians(t))
    urow += f"| {neg(t, 0)}° | {t0:.0f}° | {q} | {r:.0f}° | {neg(s, 4)} | {neg(c, 4)} |\n"
t0, q, r = red(1000)
assert (t0, q, r) == (280.0, 4, 80.0)
s1000 = math.sin(math.radians(1000))
c1000 = math.cos(math.radians(1000))
# radians example
rad = 4.0
deg = math.degrees(rad)
t0r, qr, rr = red(deg)

edit('math/unit-circle', date=U,
     before='## Unit circle exact values',
     body_add=f'''## Negative and large angles

Any angle can be brought back to one turn by adding or subtracting 360° until it lies between 0° and 360°. For **1000°**: 1000 − 2 × 360 = **280°**, which is in quadrant 4 with a reference angle of 360° − 280° = **80°**. In quadrant 4 sine is negative and cosine positive, so sin 1000° = −sin 80° = **{neg(s1000, 6)}** and cos 1000° = cos 80° = **{neg(c1000, 6)}**.

| Angle | Coterminal (0° to 360°) | Quadrant | Reference angle | sin θ | cos θ |
|---|---|---|---|---|---|
{urow}
The same works in radians with 2π in place of 360°. An angle of 4 rad is {deg:.2f}°, in quadrant {qr}, with a reference angle of {rr:.2f}° (4 − π = {4 - math.pi:.4f} rad).
'''.replace('1000 − 2', '1000 ' + MINUS + ' 2').replace('360° − 280°', '360° ' + MINUS + ' 280°').replace('= −sin', '= ' + MINUS + 'sin').replace('(4 − π', '(4 ' + MINUS + ' π'),
     faq_add=[('How do I find sin or cos of an angle larger than 360°?',
               f'Subtract whole turns of 360° until the angle is between 0° and 360°, then use its reference angle and quadrant. 1000° reduces to 280° in quadrant 4, so sin 1000° = {MINUS}sin 80° = {neg(s1000, 4)} and cos 1000° = cos 80° = {neg(c1000, 4)}.')],
     min_words=800)
