"""Backlog completion (2026-12-07, run on the evening of 2026-12-06 at Santaji's request "finish all backlogs now"): the remaining 121 backlog pages, including the 61 featured pages earlier runs skipped (edited with allow_featured=True; featured flag unchanged). Assembled from twenty sections; edits applied in place by inplace.edit. Run once on the original files."""

# ======================================================================= SECTION _expand_c1.py
"""Expand (2026-12-07), section c1: electronics/led-resistor, physics/ideal-gas-law, physics/speed-distance-time,
chemistry/moles, chemistry/molarity, statistics/z-score, statistics/mean-median-mode (all featured pages).
Rewrites each intro as 2 short paragraphs, adds worked examples, practice notes, computed reference tables,
Common mistakes and FAQs. Every number is computed here from each page's default inputs and equations.
Run once on the original files."""
import sys, os, math, statistics
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-07'
M = chr(0x2212)  # minus sign
F = dict(date=U, allow_featured=True)


def c(x, d=0):
    return f"{x:,.{d}f}"


def close(a, b, tol=1e-6):
    return abs(a - b) <= tol * max(1.0, abs(b))


E12 = [1.0, 1.2, 1.5, 1.8, 2.2, 2.7, 3.3, 3.9, 4.7, 5.6, 6.8, 8.2]


def e12_up(r):
    dec = 10 ** math.floor(math.log10(r))
    for k in (1, 10):
        for v in E12:
            if v * dec * k >= r - 1e-9:
                return v * dec * k
    raise ValueError(r)


# ---------------------------------------------------------------- LED resistor
Vs, Vf, n, If = 12.0, 2.0, 3, 0.020
Vr = Vs - n * Vf
R = Vr / If
P = If ** 2 * R
assert close(R, 300) and close(P, 0.12)
R12 = e12_up(R)
assert R12 == 330
I12 = Vr / R12
P12 = I12 ** 2 * R12
eff = n * Vf / Vs * 100
assert close(eff, 50)
I_char = (14.4 - n * Vf) / R12          # car alternator charging voltage
assert round(I_char * 1000, 1) == 25.5
# white LED string with little headroom
Rw = (12 - 3 * 3.2) / 0.02
assert close(Rw, 120)
Iw_lo = (12 - 3 * 3.0) / Rw
Iw_hi = (12 - 3 * 3.4) / Rw
led_rows = ''
for k in range(1, 6):
    vr = 12 - k * 2.0
    r = vr / 0.02
    r12 = e12_up(r)
    i = vr / r12
    led_rows += (f"| {k} | {c(vr, 1)} V | {c(r)} Ω | {c(r12)} Ω | {i * 1000:.1f} mA | "
                 f"{i ** 2 * r12 * 1000:.0f} mW | {k * 2.0 / 12 * 100:.0f}% |\n")

edit('electronics/led-resistor', **F,
     intro=("Every LED needs its current limited, and a series resistor is the simplest way to do it. "
            "This LED resistor calculator finds the resistor value and its power for one LED or a series string, "
            "using the [LED resistor calculation](https://www.instrumentationblog.in/led-resistor-calculation/) "
            "method.\n\n"
            "Hobbyists, panel builders and maintenance technicians use it to size indicator lamps on 5 V, 12 V "
            "and 24 V supplies, and the [LED working principle](https://www.instrumentationblog.in/led-working-principle/) "
            "explains why the current matters."),
     phrase='LED resistor calculator',
     body_add=f'''## Worked example with the default inputs

Three red LEDs (2.0 V each) in series on a 12 V supply at 20 mA:

1. Voltage left for the resistor = 12 {M} 3 × 2.0 = **{Vr:.1f} V**
2. R = {Vr:.1f} ÷ 0.020 = **{R:.0f} Ω**
3. P = 0.020² × {R:.0f} = **{P * 1000:.0f} mW**

{R:.0f} Ω is not an E12 value, so round up to **{R12:.0f} Ω**. The current becomes {Vr:.0f} ÷ {R12:.0f} = {I12 * 1000:.1f} mA and the resistor dissipates {P12 * 1000:.0f} mW. Twice the calculated {P * 1000:.0f} mW is {2 * P * 1000:.0f} mW, so a 0.25 W resistor is enough. Half of the supply power ({eff:.0f}%) reaches the LEDs and the rest heats the resistor.

## Series strings on a 12 V supply

Red LEDs at 2.0 V and 20 mA, with the resistor rounded up to the next E12 value:

| LEDs in series | Resistor voltage | Exact R | E12 value | Actual current | Resistor power | Supply used by LEDs |
|---|---|---|---|---|---|---|
{led_rows}
Longer strings waste less power in the resistor, but the margin left for the resistor shrinks, so the current becomes more sensitive to supply and forward voltage changes.

## Checking the current on a real board

Measure the voltage across the resistor with a multimeter and divide by its resistance: 6.0 V across {R12:.0f} Ω means {I12 * 1000:.1f} mA. This is easier and safer than breaking the circuit to insert an ammeter. The multimeter diode test range shows an LED's forward voltage at a small test current, which is a little lower than its value at 20 mA.

## Common mistakes

- **Designing for the nominal supply only.** A 12 V car system runs at about 14.4 V while charging. The {R12:.0f} Ω string above then carries {I_char * 1000:.1f} mA instead of {I12 * 1000:.1f} mA.
- **Leaving too little voltage for the resistor.** Three white LEDs at 3.2 V on 12 V need only {Rw:.0f} Ω. If the actual forward voltage is 3.0 V the current rises to {Iw_lo * 1000:.0f} mA; at 3.4 V it falls to {Iw_hi * 1000:.0f} mA.
- **Taking the forward voltage from the wrong colour or current.** Blue and white LEDs need about 1 V more than red ones, and the datasheet value is quoted at a specific current.
- **Choosing a resistor rated exactly at the calculated power.** It will run hot; use at least twice the dissipation.
- **Rounding the resistor down.** A lower value raises the current above the LED rating. Round up instead.
''',
     faq_add=[('How can I check the LED current in a finished circuit?',
               f'Measure the voltage across the series resistor and divide it by the resistance. For the default string, 6.0 V across {R12:.0f} Ω means {I12 * 1000:.1f} mA.'),
              ('Why do LEDs in a car fail even with the right resistor?',
               f'The supply is about 14.4 V while the alternator charges, not 12 V. A resistor sized for 12 V lets more current flow: {I_char * 1000:.1f} mA instead of {I12 * 1000:.1f} mA for three red LEDs with {R12:.0f} Ω. Size the resistor for 14.4 V or use a constant-current driver.')])

# ---------------------------------------------------------------- Ideal gas law
Rg = 8.314462618
T0 = 273.15
V0 = 1 * Rg * T0 / 101.325   # kPa and L
assert round(V0, 2) == 22.41
V25 = Rg * 298.15 / 101.325
assert round(V25, 2) == 24.47
# compressed nitrogen cylinder: 50 L water capacity, 200 bar gauge, 15 C
Pc = 200 * 100 + 101.325     # kPa absolute
Tc = 288.15
nc = Pc * 50 / (Rg * Tc)
mc = nc * 28.014 / 1000
Vfree = nc * Rg * Tc / 101.325 / 1000   # m3 at 1 atm, 15 C
assert 415 < nc < 425 and 11.5 < mc < 12.0
# Celsius mistake
wrong = Rg * 25 / 101.325
gas_rows = ''
for t in [-50, 0, 20, 25, 50, 100, 150, 200]:
    Tk = t + T0
    v = Rg * Tk / 101.325
    rho = 101325 * 0.028965 / (Rg * Tk)
    gas_rows += f"| {M if t < 0 else ''}{abs(t)} °C | {Tk:.2f} K | {v:.2f} L | {rho:.3f} kg/m³ |\n"
rho20 = 101325 * 0.028965 / (Rg * 293.15)
assert round(rho20, 3) == 1.204

edit('physics/ideal-gas-law', **F,
     intro=("The ideal gas law, PV = nRT, links the pressure, volume, temperature and amount of a gas. "
            "This ideal gas law calculator solves for whichever of the four you leave blank, using absolute pressure and kelvin.\n\n"
            "Students use it for chemistry and physics problems, and engineers use it to estimate gas in cylinders, "
            "vessel pressures after heating and gas densities for flow work."),
     phrase='ideal gas law calculator',
     body_add=f'''## Worked example: a nitrogen cylinder

A 50 L cylinder reads 200 bar on its gauge at 15 °C. How much nitrogen does it hold?

1. Absolute pressure = 200 bar + 1.013 bar = {Pc:,.0f} kPa
2. Temperature = 15 + 273.15 = {Tc:.2f} K
3. n = PV ÷ RT = {Pc:,.0f} × 50 ÷ ({Rg:.3f} × {Tc:.2f}) = **{nc:.0f} mol**
4. Mass = {nc:.0f} × 28.014 g/mol = **{mc:.2f} kg**
5. Released at 1 atm and 15 °C it would fill about **{Vfree:.2f} m³**

At 200 bar real nitrogen is a few percent less compressible than an ideal gas, so the true contents are slightly lower. Gas suppliers use compressibility tables for billing, but the ideal gas law is close enough for planning how long a cylinder lasts.

## Molar volume and air density by temperature

1 mol of ideal gas at 101.325 kPa, and the density of dry air (M = 28.965 g/mol) at the same conditions:

| Temperature | Kelvin | Volume of 1 mol | Air density |
|---|---|---|---|
{gas_rows}
Heating any gas at constant pressure from 0 °C to 100 °C raises its volume by about 37%, the ratio 373.15 ÷ 273.15.

## Where the law is used in practice

Process engineers apply it to convert flow meter readings between actual and standard conditions, to size receivers for compressed air and to check that a sealed vessel stays below its design pressure when the sun warms it. Laboratory work uses it to find moles of a gas collected over a known volume.

## Common mistakes

- **Entering gauge pressure.** A tyre gauge reading of 2.2 bar is about 3.2 bar absolute. Using the gauge value underestimates the gas by about a third.
- **Using °C directly in the formula by hand.** Writing T = 25 instead of 298.15 K gives {wrong:.2f} L for 1 mol at 1 atm instead of {V25:.2f} L. The calculator converts for you, but hand checks often slip.
- **Mixing R with the wrong units.** 0.08206 needs litres and atmospheres; 8.314 needs kPa and litres, or Pa and cubic metres.
- **Comparing results at different standard conditions.** 22.41 L and 22.71 L are both quoted as STP molar volume, for 101.325 kPa and 100 kPa.
- **Applying it close to condensation.** Steam at 100 °C and 1 atm, refrigerants and gases at very high pressure deviate noticeably.
''',
     faq_replace=[('What volume does 1 mole of gas occupy?', 'How much gas is in a compressed gas cylinder?',
                   f'Use n = PV ÷ RT with absolute pressure. A 50 L cylinder at 200 bar gauge and 15 °C holds about {nc:.0f} mol of nitrogen, which is {mc:.1f} kg or about {Vfree:.1f} m³ at atmospheric pressure.')],
     faq_add=[('Why does pressure rise when a sealed container is heated?',
               'With volume and amount fixed, pressure is proportional to absolute temperature. A tyre at 220 kPa absolute and 20 °C reaches about 243 kPa absolute at 50 °C.')])

# ---------------------------------------------------------------- Speed, distance and time
d, v = 150.0, 60.0
t = d / v
assert t == 2.5
stop = 20 / 60
t_tot = t + stop
avg = d / t_tot
assert round(avg, 1) == 52.9
t70 = d / 70
saved = (t - t70) * 60
assert round(saved, 1) == 21.4
spd_rows = ''
for k in [5, 10, 30, 50, 60, 80, 100, 120]:
    mph = k / 1.609344
    ms = k / 3.6
    pace = 60 / k
    pm, ps = divmod(round(pace * 60), 60)
    spd_rows += f"| {k} km/h | {mph:.1f} mph | {ms:.2f} m/s | {pm}:{ps:02d} min/km |\n"


def hm(h):
    m = round(h * 60)
    return f"{m // 60} h {m % 60:02d} min"


edit('physics/speed-distance-time', **F,
     intro=("Speed is distance divided by time, and the same relation gives distance or travel time when the other two are known. "
            "This speed, distance and time calculator solves for the value you leave blank and handles mixed units.\n\n"
            "Drivers plan journey times with it, students check motion problems, and runners and cyclists "
            "use it to work out how far or how fast they went."),
     phrase='speed, distance and time calculator',
     body_add=f'''## Worked example: adding a break to the default journey

The default trip is 150 km at 60 km/h, which takes {t} h ({hm(t)}). Add a 20 minute stop:

- Total time = 2.5 h + 0.333 h = {t_tot:.3f} h, which is **{hm(t_tot)}**
- Average speed for the whole trip = 150 ÷ {t_tot:.3f} = **{avg:.1f} km/h**

Driving at 70 km/h instead of 60 km/h cuts the moving time to {t70:.3f} h ({hm(t70)}), a saving of only **{saved:.1f} minutes** on this distance. The same 20 minute stop costs almost as much as the extra speed saves.

## Speed in different units

| Speed | Miles per hour | Metres per second | Pace |
|---|---|---|---|
{spd_rows}
To go from km/h to m/s divide by 3.6; to go from km/h to mph divide by 1.609344.

## How speed is measured

A car speedometer is built to read at or slightly above true speed, so a GPS app often shows a lower figure. GPS speed comes from position changes over a short interval and is accurate on open roads but lags in tunnels. Sports watches use GPS or foot pods, and police radar measures the Doppler shift of a reflected signal. For journey planning, use route distance from a map rather than the straight line between two points.

## Common mistakes

- **Reading decimal hours as minutes.** 2.5 h is 2 h 30 min, not 2 h 50 min, and 1.75 h is 1 h 45 min.
- **Averaging two speeds.** Equal distances at 60 and 120 km/h average 80 km/h, not 90, because more time is spent at the slower speed.
- **Mixing m/s and km/h.** 20 m/s is 72 km/h; using the figures interchangeably is off by a factor of 3.6.
- **Leaving out stops.** Fuel, food and traffic lights lower the average speed well below the cruising speed.
- **Using straight line distance.** Roads are typically longer than the direct line between two towns, so travel time is underestimated.
''',
     faq_add=[('How do I convert km/h to m/s?',
               'Divide by 3.6, because 1 km/h is 1,000 m in 3,600 s. 90 km/h is 25 m/s, and 10 m/s is 36 km/h.'),
              ('How much time do I save by driving faster?',
               f'Less than most people expect. On 150 km, going 70 km/h instead of 60 km/h saves {saved:.1f} minutes. The saving shrinks further once stops and slower sections are included.')])

# ---------------------------------------------------------------- Moles
NA = 6.02214076e23
m, Mw = 36.0, 18.015
nm = m / Mw
N = nm * NA
assert round(nm, 3) == 1.998 and f"{N:.3e}" == '1.203e+24'
atoms = N * 3
# reaction: CaCO3 -> CaO + CO2, make 10 g CO2
n_co2 = 10 / 44.01
m_caco3 = n_co2 * 100.09
m_pure = m_caco3 / 0.98
assert round(n_co2, 4) == 0.2272 and round(m_caco3, 2) == 22.74
elems = [('Hydrogen (H)', 1.008), ('Carbon (C)', 12.011), ('Sodium (Na)', 22.990), ('Aluminium (Al)', 26.982),
         ('Iron (Fe)', 55.845), ('Copper (Cu)', 63.546), ('Silver (Ag)', 107.87), ('Gold (Au)', 196.97)]


def sci(x):
    e = math.floor(math.log10(x))
    return f"{x / 10 ** e:.3f} × 10<sup>{e}</sup>"


el_rows = ''.join(f"| {nm_} | {mm} | {1 / mm:.4f} mol | {sci(NA / mm)} |\n" for nm_, mm in elems)

edit('chemistry/moles', **F,
     intro=("The mole lets chemists count atoms and molecules by weighing them: one mole is 6.022 × 10²³ particles. "
            "This moles calculator converts between mass, moles and number of particles using the molar mass.\n\n"
            "Students use it for stoichiometry homework, and lab staff use it to work out how many grams "
            "to weigh for a reaction or how many molecules a sample contains."),
     phrase='moles calculator',
     body_add=f'''## Worked example: grams needed for a reaction

Heating calcium carbonate gives CaCO₃ → CaO + CO₂. How much CaCO₃ releases 10 g of CO₂?

1. Moles of CO₂ = 10 ÷ 44.01 = **{n_co2:.4f} mol**
2. The equation is 1 : 1, so CaCO₃ needed = {n_co2:.4f} mol
3. Mass of CaCO₃ = {n_co2:.4f} × 100.09 = **{m_caco3:.2f} g**
4. If the limestone is 98% pure, weigh {m_caco3:.2f} ÷ 0.98 = **{m_pure:.2f} g**

## Atoms in one gram of common elements

| Element | Molar mass (g/mol) | Moles in 1 g | Atoms in 1 g |
|---|---|---|---|
{el_rows}
Light elements pack far more atoms into each gram: 1 g of hydrogen holds about 195 times as many atoms as 1 g of gold.

## Moles in the laboratory

Balances weigh in grams, so every recipe in moles passes through the molar mass. Use the molar mass of the exact form you weigh, including water of crystallisation, and correct for purity printed on the reagent bottle. Small amounts are usually expressed in millimoles (mmol), where 1 mmol of water weighs 18.015 mg.

## Common mistakes

- **Confusing atoms and molecules.** 32 g of O₂ is 1 mol of molecules but 2 mol of oxygen atoms.
- **Counting molecules when atoms are asked for.** The default 36 g of water has {N:.3e} molecules but {atoms:.3e} atoms, because each molecule has three atoms.
- **Ignoring water of hydration.** CuSO₄·5H₂O is 249.69 g/mol, not 159.61 g/mol.
- **Mixing milligrams and grams.** 36 mg of water is {nm:.3f} mmol, not {nm:.3f} mol.
- **Rounding the molar mass too early.** Rounding 18.015 to 18 changes results in the fourth figure, which matters in titrations.
''',
     faq_add=[('How many atoms are in 36 g of water?',
               f'36 g is {nm:.3f} mol of molecules, or {N:.3e} molecules. Each molecule has 2 hydrogen atoms and 1 oxygen atom, so there are {atoms:.3e} atoms.'),
              ('What is a millimole?',
               'One thousandth of a mole. Dividing a mass in milligrams by the molar mass in g/mol gives millimoles directly: 100 mg of NaCl is 100 ÷ 58.44 = 1.711 mmol.')])

# ---------------------------------------------------------------- Molarity
mm_, Mm, Vm = 5.844, 58.44, 0.100
nn = mm_ / Mm
cc = nn / Vm
assert close(nn, 0.1) and close(cc, 1.0)
# prepare 250 mL of 0.15 M NaCl
m250 = 0.15 * 0.250 * 58.44
assert round(m250, 4) == 2.1915
# 500 mL 0.2 M copper sulfate
cu_hyd = 0.2 * 0.5 * 249.69
cu_an = 0.2 * 0.5 * 159.61
reagents = [('Hydrochloric acid (HCl)', 37, 1.19, 36.46), ('Sulfuric acid (H₂SO₄)', 98, 1.84, 98.08),
            ('Nitric acid (HNO₃)', 70, 1.42, 63.01), ('Acetic acid, glacial', 100, 1.049, 60.05),
            ('Ammonia solution (NH₃)', 28, 0.90, 17.03), ('Phosphoric acid (H₃PO₄)', 85, 1.685, 98.00)]
r_rows = ''
mol = {}
for name, w, dens, mw in reagents:
    cm = 10 * w * dens / mw
    mol[name] = cm
    r_rows += f"| {name} | {w}% | {dens} g/mL | {mw} | {cm:.1f} M |\n"
hcl = mol['Hydrochloric acid (HCl)']
assert round(hcl, 1) == 12.1

edit('chemistry/molarity', **F,
     intro=("Molarity is the number of moles of solute in one litre of solution, the most used unit of concentration in chemistry labs. "
            "This molarity calculator finds the concentration, the mass to weigh out or the volume to make.\n\n"
            "Students, lab technicians and quality control analysts use it to prepare standard solutions, "
            "buffers and reagents accurately before titrations, assays and calibrations."),
     phrase='molarity calculator',
     body_add=f'''## Worked example: preparing a solution

Make 250 mL of 0.15 M sodium chloride:

1. Moles needed = 0.15 mol/L × 0.250 L = 0.0375 mol
2. Mass = 0.0375 × 58.44 = **{m250:.4f} g**
3. Dissolve in about 200 mL of water, transfer to a 250 mL volumetric flask and fill to the mark.

For 500 mL of 0.2 M copper sulfate, weigh **{cu_hyd:.2f} g** of the blue pentahydrate or {cu_an:.2f} g of the anhydrous salt. Both give 0.1 mol of Cu²⁺.

## Molarity of concentrated reagents

Stock acids are sold by mass percent. Molarity = 10 × percent × density ÷ molar mass:

| Reagent | Mass percent | Density | Molar mass (g/mol) | Molarity |
|---|---|---|---|---|
{r_rows}
Exact strength varies by batch, so check the label or certificate before making standards.

## Accuracy in practice

The volumetric flask sets the accuracy: a class A 100 mL flask is good to about ±0.1 mL. Solution volume changes slightly with temperature, so molarity does too, which is why precise physical chemistry often uses molality (mol/kg of solvent) instead. Weigh solutes that absorb moisture, such as sodium hydroxide, quickly and standardise the solution by titration.

## Common mistakes

- **Adding solute to the full volume of water.** 5.844 g of NaCl in 100 mL of water gives slightly more than 100 mL of solution and a molarity below 1.0 M.
- **Using the anhydrous molar mass for a hydrate.** For copper sulfate pentahydrate this would give only {cu_an / cu_hyd * 100:.0f}% of the intended concentration.
- **Forgetting to convert mL to L.** 0.1 mol in 100 mL is 1.0 M, not 0.001 M.
- **Ignoring purity.** A 99% pure reagent needs 1% more mass for the same molarity.
- **Pipetting concentrated acid into a flask before water.** Always add acid to water when diluting stock reagents.
''',
     faq_add=[('What is the molarity of concentrated hydrochloric acid?',
               f'Typical 37% HCl has a density of about 1.19 g/mL, so its molarity is 10 × 37 × 1.19 ÷ 36.46 = {hcl:.1f} M.'),
              ('Does molarity change with temperature?',
               'Slightly. The solution expands when warmed, so the same moles occupy more volume and the molarity falls. Molality, based on the mass of solvent, does not change with temperature.')])

# ---------------------------------------------------------------- Z-score


def ncdf(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


zx = (85 - 70) / 10
pz = ncdf(zx)
assert zx == 1.5 and round(pz * 100, 1) == 93.3
# quality control part
zq = (50.12 - 50.00) / 0.05
pq = 1 - ncdf(zq)
assert round(zq, 1) == 2.4
# z for a sample mean
se = 10 / math.sqrt(25)
zm = (74 - 70) / se
assert zm == 2.0
pm_ = 1 - ncdf(zm)
tail_rows = ''
for z in [1.0, 1.5, 2.0, 2.5, 3.0, 3.5]:
    two = 2 * (1 - ncdf(z))
    tail_rows += f"| ±{z:.1f} | {two * 100:.3f}% | 1 in {c(1 / two)} | {two * 1000:.1f} |\n"

edit('statistics/z-score', **F,
     intro=("A z-score tells you how many standard deviations a value lies above or below the mean. "
            "This z-score calculator finds the z-score of a value and its percentile under a normal distribution.\n\n"
            "Students, teachers and analysts use it to compare results from different tests, "
            "flag unusual measurements in quality control, check growth chart results and turn raw exam scores into percentiles."),
     phrase='z-score calculator',
     body_add=f'''## Worked example: a part outside the usual range

Shaft lengths have a mean of 50.00 mm and a standard deviation of 0.05 mm. A shaft measures 50.12 mm.

- z = (50.12 {M} 50.00) ÷ 0.05 = **{zq:.1f}**
- Share of shafts this long or longer = 1 {M} Φ({zq:.1f}) = **{pq * 100:.2f}%**

About 8 shafts in 1,000 would be this long by chance, so a single one is worth noting but a run of them suggests the machine has drifted.

## How rare is a value beyond ±z?

Two-sided tail areas of the normal distribution:

| Beyond | Probability | Roughly | Expected per 1,000 values |
|---|---|---|---|
{tail_rows}
## Z-score of a sample mean

When you compare an average rather than a single value, divide by the standard error σ ÷ √n. A class of 25 students averages 74 on a test with mean 70 and SD 10: the standard error is {se:.0f}, so z = (74 {M} 70) ÷ {se:.0f} = **{zm:.1f}**. A class this strong happens by chance only {pm_ * 100:.1f}% of the time, even though a single student scoring 74 is unremarkable (z = 0.4).

## Common mistakes

- **Using the percentile for skewed data.** The percentile assumes a normal distribution. Incomes or reaction times are skewed, so their percentiles should come from the data itself.
- **Dividing by the variance.** The formula needs the standard deviation; dividing by σ² gives meaningless values.
- **Forgetting the standard error for averages.** Comparing a mean with σ instead of σ ÷ √n hides real differences.
- **Mixing up the sign.** Values below the mean give negative z-scores; dropping the sign turns the 7th percentile into the 93rd.
- **Mixing sample and population standard deviation.** With small samples, the n {M} 1 version is larger and gives smaller z-scores.
''',
     faq_add=[('How do I calculate a z-score for a sample mean?',
               f'Divide the difference from the population mean by the standard error, σ ÷ √n. A mean of 74 from 25 people, with population mean 70 and SD 10, gives z = 4 ÷ {se:.0f} = {zm:.1f}.'),
              ('What is the difference between a z-score and a t statistic?',
               'A t statistic replaces the population standard deviation with the sample standard deviation and is read from the t distribution, which has heavier tails for small samples. With about 30 or more values the two give similar results. A bone density T-score is a different idea: it compares you with healthy young adults rather than people of your own age.')])

# ---------------------------------------------------------------- Mean, median and mode
data = [3, 7, 7, 2, 9, 7, 4, 5, 2]
mean = statistics.mean(data)
med = statistics.median(data)
mode = statistics.mode(data)
assert round(mean, 3) == 5.111 and med == 5 and mode == 7 and sum(data) == 46
d2 = data + [50]
mean2 = statistics.mean(d2)
med2 = statistics.median(d2)
assert mean2 == 9.6 and med2 == 6.0
freq_rows = ''
cum = 0
for val in sorted(set(data)):
    k = data.count(val)
    cum += k
    freq_rows += f"| {val} | {k} | {cum} | {k / len(data) * 100:.1f}% |\n"
# grouped mean check: class averages of different sizes
a_n, a_m, b_n, b_m = 30, 72.0, 10, 60.0
wrong_avg = (a_m + b_m) / 2
right_avg = (a_n * a_m + b_n * b_m) / (a_n + b_n)
assert right_avg == 69.0 and wrong_avg == 66.0

edit('statistics/mean-median-mode', **F,
     intro=("The mean, median and mode are three ways to describe the centre of a data set, and comparing them shows whether the data are skewed. "
            "This mean, median and mode calculator also gives the range and the count of values you enter.\n\n"
            "Students check homework with it, teachers summarise test marks, and analysts paste "
            "spreadsheet columns to get a quick picture of typical values."),
     phrase='mean, median and mode calculator',
     body_add=f'''## Frequency table of the default data

| Value | Frequency | Cumulative | Share |
|---|---|---|---|
{freq_rows}
The median is the 5th of 9 sorted values. The cumulative column reaches 5 at the value 5, which confirms the median.

## Worked example: one outlier

Add the value 50 to the default data, for example a typing error for 5:

| Statistic | Original 9 values | With 50 added |
|---|---|---|
| Mean | {mean:.3f} | {mean2:.1f} |
| Median | {med:g} | {med2:g} |
| Mode | {mode} | {statistics.mode(d2)} |

The mean nearly doubles while the median moves by only one and the mode does not change. That is why the median is preferred for data with extreme values.

## Doing it in a spreadsheet

Excel and Google Sheets use AVERAGE, MEDIAN and MODE.SNGL (or MODE). MODE.MULT lists every mode when there is a tie. Blank cells are ignored, but cells containing 0 are included, so check that missing values are really blank.

## Common mistakes

- **Taking the middle value before sorting.** The middle of the unsorted default list is 9, not the median 5.
- **Forgetting the even count rule.** With an even number of values the median is the mean of the two middle ones.
- **Averaging group averages.** A class of {a_n} averaging {a_m:.0f} and a class of {b_n} averaging {b_m:.0f} have a combined mean of {right_avg:.0f}, not {wrong_avg:.0f}.
- **Counting zeros for missing data.** A 0 entered for an absent student drags the mean down.
- **Reporting a mode for continuous data.** Measurements such as 12.31 and 12.34 rarely repeat, so group them into classes first.
''',
     faq_add=[('How does one outlier change the mean and median?',
               f'Adding 50 to the default nine values raises the mean from {mean:.2f} to {mean2:.1f}, but the median only moves from {med:g} to {med2:g}. The median resists extreme values.'),
              ('How do I find the median of an even number of values?',
               'Sort the values and average the two in the middle. For 2, 4, 6, 9 the median is (4 + 6) ÷ 2 = 5.')])

print('done', len(__import__('inplace').DONE))

# ======================================================================= SECTION _expand_c2.py
"""Expand (2026-12-07), section c2: math/weighted-average, math/square-root, math/gcf-lcm, math/circle,
math/percentage, math/average, biology/centrifuge-rcf, construction/roof-pitch (all featured pages).
Rewrites each intro as 2 short paragraphs, adds worked examples from the default inputs, practice notes,
computed reference tables, Common mistakes and FAQs. Every number is computed here. Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-07'
EM = chr(0x2014)
EN = chr(0x2013)


def c(x, d=0):
    return f"{x:,.{d}f}"


# ---------------------------------------------------------------- Weighted average
xs, ws = [85, 72, 90], [30, 20, 50]
W = sum(ws)
prod = [x * w for x, w in zip(xs, ws)]
wa = sum(prod) / W
assert W == 100 and abs(wa - 84.9) < 1e-9
simple = sum(xs) / 3
assert abs(simple - 82.333) < 0.001
# what final exam score is needed for an overall 88?
need = (88 * W - 85 * 30 - 72 * 20) / 50
assert abs(need - 96.2) < 1e-9
# sensitivity: final exam weight varies, assignments and midterm share the rest 60:40
srows = ''
for fw in [30, 40, 50, 60, 70]:
    rest = 100 - fw
    a_w, m_w = rest * 0.6, rest * 0.4
    v = (85 * a_w + 72 * m_w + 90 * fw) / 100
    srows += f"| {fw}% | {a_w:.0f}% | {m_w:.0f}% | {v:.2f} |\n"
# GPA example with credits
gpa = [('Mathematics', 4, 9), ('Physics', 3, 8), ('Chemistry lab', 2, 10), ('English', 1, 7)]
gc = sum(cr for _, cr, _ in gpa)
gp = sum(cr * g for _, cr, g in gpa)
gpa_v = gp / gc
assert gc == 10 and gp == 87 and abs(gpa_v - 8.7) < 1e-9
grow = ''.join(f"| {n} | {g} | {cr} | {g * cr} |\n" for n, cr, g in gpa)
plain_gpa = sum(g for _, _, g in gpa) / 4
assert plain_gpa == 8.5

edit('math/weighted-average', date=U, allow_featured=True,
     description='Calculate a weighted average (weighted mean) from up to five values and weights, for grades, GPA, prices, portfolios and survey scores.',
     intro=("A weighted average counts some values more than others, so each value moves the result in proportion to its weight. "
            "This weighted average calculator multiplies each value by its weight, adds the products and divides by the total weight.\n\n"
            "Students use it for course grades and GPA, shoppers and traders for average purchase prices, "
            "and analysts for portfolio returns and survey scores where groups differ in size."),
     phrase='weighted average calculator',
     body_add=f'''## Worked example with the default inputs

The default rows are a course with assignments worth 30, a midterm worth 20 and a final exam worth 50.

1. Products: 85 × 30 = {prod[0]:,}, 72 × 20 = {prod[1]:,}, 90 × 50 = {prod[2]:,}.
2. Sum of products = {sum(prod):,}. Sum of weights = {W}.
3. Weighted average = {sum(prod):,} ÷ {W} = **{wa:.1f}**.

The plain mean of the three scores is {simple:.2f}. The weighted result is higher because the strongest score (90) carries half the weight.

To reach an overall 88 with the same assignment and midterm marks, the final exam would need (88 × 100 − 85 × 30 − 72 × 20) ÷ 50 = **{need:.1f}**.

## How much the final exam weight matters

Same three scores, with the assignment and midterm splitting the remaining weight 60:40:

| Final exam weight | Assignments | Midterm | Weighted grade |
|---|---|---|---|
{srows}
## GPA with credit hours

Grade points are weighted by credits, so a 4 credit course counts four times as much as a 1 credit course.

| Course | Grade point | Credits | Points × credits |
|---|---|---|---|
{grow}
GPA = {gp} ÷ {gc} = **{gpa_v:.1f}**. A plain average of the four grade points would give {plain_gpa:.1f}, which understates the result because the strong grades sit in the larger courses.

## Common mistakes

- **Dividing by the number of values instead of the sum of weights.** With weights 30, 20 and 50 the divisor is 100, not 3.
- **Mixing weight scales.** Use either percentages or credits for every row, never 30% for one row and 3 credits for another.
- **Averaging averages from groups of different size.** Two classes averaging 70 (40 students) and 80 (10 students) have a combined mean of 72, not 75; use class sizes as weights.
- **Leaving a value in an unused row with a non-zero weight.** A blank row must have weight 0, or the zero value drags the result down.
- **Using percentage weights that do not reach 100 and assuming they do.** The calculator divides by the real total, so a missing 10% component simply drops out rather than counting as zero marks.
''',
     faq_add=[('What final exam score do I need for a target grade?',
               f'Subtract the weighted points you already have from the target times the total weight, then divide by the exam weight. With 85 (30%) and 72 (20%), reaching 88 needs (8,800 minus 2,550 minus 1,440) divided by 50, which is {need:.1f}.'),
              ('Can a weight be negative?',
               'Not for ordinary averages. Weights represent importance, credits or quantities, so they must be zero or positive; the calculator does not accept negative weights.')])

# ---------------------------------------------------------------- Square root
x = 50.0
r = math.sqrt(x)
cb = x ** (1 / 3)
assert abs(r - 7.0710678) < 1e-6 and abs(cb - 3.6840315) < 1e-6
g = [7.0]
for _ in range(3):
    g.append((g[-1] + x / g[-1]) / 2)
assert abs(g[1] - 7.0714286) < 1e-6 and abs(g[2] - r) < 1e-8
nrows = ''.join(f"| {i} | {g[i]:.10f} | {abs(g[i] - r):.2e} |\n" for i in range(4))
# practical: diagonal of a square room and side of a square plot
side_from_area = math.sqrt(50)
diag5 = 5 * math.sqrt(2)
assert abs(diag5 - 7.0710678) < 1e-6
# table: simplified radicals and decimals for non-perfect squares
simp = []
for n in [8, 12, 18, 20, 27, 32, 45, 50, 75, 98, 200]:
    k = max(k for k in range(1, int(math.isqrt(n)) + 1) if n % (k * k) == 0)
    simp.append((n, k, n // (k * k)))
srow = ''.join(f"| {n} | {k}√{m} | {math.sqrt(n):.4f} |\n" for n, k, m in simp)
assert (50, 5, 2) in simp and (98, 7, 2) in simp

edit('math/square-root', date=U, allow_featured=True,
     description="Find the square root, cube root and square of any number, with tables of perfect squares, simplified radicals and Newton's method steps.",
     intro=("A square root is the number that gives the original value when multiplied by itself, so the square root of 49 is 7. "
            "This square root calculator also returns the cube root and the square, and works backwards from a known root.\n\n"
            "Students use it to check homework and simplify radicals, while engineers, builders and analysts "
            "need roots for diagonals, RMS values, standard deviations and sizes found from an area."),
     phrase='square root calculator',
     body_add=f'''## Worked example with the default input

For the default number 50:

- Square root: √50 = **{r:.4f}**, because {r:.4f} × {r:.4f} = {r * r:.4f}.
- Simplified radical: 50 = 25 × 2, so √50 = 5√2 = 5 × 1.41421 = {5 * math.sqrt(2):.4f}.
- Cube root: ∛50 = **{cb:.4f}**, because {cb:.4f}³ = {cb ** 3:.4f}.
- Square: 50² = **2,500**.

### Newton's method from a guess of 7

| Step | Estimate | Error |
|---|---|---|
{nrows}
Each step roughly doubles the number of correct digits, which is why calculators and computers use this method.

## Simplified radicals and decimals

| n | Simplest form | √n |
|---|---|---|
{srow}
## Square roots in practice

- **Square plot from its area.** A 50 m² square floor has sides of √50 = {side_from_area:.2f} m.
- **Diagonal of a square.** A square with 5 m sides has a diagonal of 5√2 = {diag5:.2f} m, the same number as √50, since the diagonal squared is 25 + 25.
- **Scaling by area.** Doubling the area of a square or circle multiplies its side or radius by √2, about 1.414, not by 2.
- **Statistics.** A standard deviation is the square root of the variance, so a variance of 50 gives a spread of about 7.07.

## Common mistakes

- **Splitting a root over a sum.** √(9 + 16) = 5, while √9 + √16 = 7.
- **Forgetting the negative root when solving equations.** x² = 50 has two solutions, about ±7.07, even though √50 itself means the positive one.
- **Stopping simplification too early.** √72 = 2√18 is not finished; the largest square factor is 36, giving 6√2.
- **Confusing the square root with dividing by 2.** Half of 50 is 25, but √50 is about 7.07.
- **Taking the even root of a negative number on a real calculator.** √(negative) is imaginary; the cube root of a negative number is real, for example ∛(−27) = −3.
''',
     faq_add=[('How do I simplify a square root?',
               'Find the largest perfect square that divides the number, take its root outside and leave the rest under the sign. For 98 the largest square factor is 49, so √98 = 7√2.'),
              ('Why does a square root have two answers?',
               'Both 7.07 and minus 7.07 square to 50, so the equation x² = 50 has two solutions. The symbol √ by convention means only the positive (principal) root.')])

# ---------------------------------------------------------------- GCF and LCM
a, b = 84, 36
gg = math.gcd(a, b)
ll = a * b // gg
assert gg == 12 and ll == 252 and a * b == 3024 == gg * ll
# fraction addition 5/84 + 7/36 with the LCM
num = 5 * (ll // a) + 7 * (ll // b)
assert ll // a == 3 and ll // b == 7 and num == 64
fg = math.gcd(num, ll)
assert fg == 4
# Euclid steps for a larger pair
p, q = 1071, 462
steps = []
while q:
    steps.append((p, q, p // q, p % q))
    p, q = q, p % q
assert p == 21
erows = ''.join(f"| {i + 1} | {u:,} = {qq} × {v} + {rr} |\n" for i, (u, v, qq, rr) in enumerate(steps))
lcm_big = 1071 * 462 // 21
# three numbers
t3 = (84, 36, 60)
g3 = math.gcd(math.gcd(*t3[:2]), t3[2])
l3 = math.lcm(*t3)
assert g3 == 12 and l3 == 1260

edit('math/gcf-lcm', date=U, allow_featured=True,
     intro=("The greatest common factor is the largest whole number that divides two numbers exactly, and the least common multiple is the smallest number both divide into. "
            "This GCF and LCM calculator finds both, also known as HCF and LCM, and shows the product rule.\n\n"
            "Students use it to simplify and add fractions, teachers to set ratio problems, and planners "
            "to work out repeating schedules, pack sizes and the largest tile that fits a floor."),
     phrase='GCF and LCM calculator',
     body_add=f'''## Worked example with the default inputs

For 84 and 36:

1. Euclid: 84 = 2 × 36 + 12, then 36 = 3 × 12 + 0. The GCF is **{gg}**.
2. LCM = 84 × 36 ÷ {gg} = 3,024 ÷ {gg} = **{ll}**.
3. Check: GCF × LCM = {gg} × {ll} = {gg * ll:,}, the same as 84 × 36.

### Using the LCM to add fractions

5/84 + 7/36: the least common denominator is {ll}. Since {ll} ÷ 84 = {ll // a} and {ll} ÷ 36 = {ll // b}, the sum is (5 × {ll // a} + 7 × {ll // b}) / {ll} = {num}/{ll}. The GCF of {num} and {ll} is {fg}, so the answer simplifies to **{num // fg}/{ll // fg}**.

## Euclid's algorithm on a larger pair

For 1,071 and 462 the remainders shrink quickly:

| Step | Division |
|---|---|
{erows}
The last non-zero remainder, **21**, is the GCF, and the LCM is 1,071 × 462 ÷ 21 = {lcm_big:,}. Factor trees would take much longer for numbers this size.

## More than two numbers

Work in pairs. For 84, 36 and 60: GCF(84, 36) = 12 and GCF(12, 60) = **{g3}**. LCM(84, 36) = 252 and LCM(252, 60) = **{l3:,}**. The product rule GCF × LCM = a × b only holds for two numbers, so do not use it for three.

## Common mistakes

- **Mixing up the two.** The GCF is never larger than the smaller number, and the LCM is never smaller than the larger number.
- **Multiplying the numbers to get the LCM.** 84 × 36 = 3,024 is a common multiple, but the least one is 252, twelve times smaller.
- **Taking the highest powers for the GCF.** In prime factorisation the GCF uses the lowest power of each shared prime and ignores primes that are not shared.
- **Stopping Euclid one step early.** The GCF is the last non-zero remainder, not the final remainder of 0 or the last quotient.
- **Applying GCF × LCM = a × b to three numbers.** For 84, 36 and 60 the product is 181,440, while GCF × LCM = {g3 * l3:,}.
''',
     faq_add=[('What is the GCF of 1071 and 462?',
               f'21. Euclid gives 1071 = 2 × 462 + 147, 462 = 3 × 147 + 21 and 147 = 7 × 21 + 0. The LCM is {lcm_big:,}.'),
              ('Can the GCF be 1?',
               'Yes. Numbers whose only common factor is 1, such as 17 and 23 or 8 and 15, are called coprime, and their LCM equals their product.')])

# ---------------------------------------------------------------- Circle
r0 = 5.0
d0, C0, A0 = 2 * r0, 2 * math.pi * r0, math.pi * r0 ** 2
assert abs(C0 - 31.4159) < 1e-4 and abs(A0 - 78.5398) < 1e-4
A_m2 = A0 / 1e4
A_in2 = A0 / 2.54 ** 2
assert abs(A_in2 - 12.174) < 1e-3
# tree trunk: diameter from tape circumference
trows = ''
for circ in [50, 100, 150, 200, 250, 300]:
    dd = circ / math.pi
    ba = math.pi * (dd / 200) ** 2   # basal area, m2
    trows += f"| {circ} cm | {dd:.1f} cm | {ba:.3f} m² |\n"
# doubling check
assert abs(math.pi * 10 ** 2 / A0 - 4) < 1e-12

edit('math/circle', date=U, allow_featured=True,
     intro=("Radius, diameter, circumference and area all follow from a single measurement of a circle and the constant π. "
            "This circle calculator takes whichever one you know and returns the other three in the units you choose.\n\n"
            "Students use it for geometry homework, and makers, gardeners and engineers use it to size round tables, "
            "pipes, ponds, tree trunks and circular paving, where the edge length and the surface area both matter."),
     phrase='circle calculator',
     body_add=f'''## Worked example with the default input

A circle with the default radius of 5 cm:

- Diameter = 2 × 5 = **{d0:.0f} cm**
- Circumference = 2 × π × 5 = **{C0:.4f} cm**
- Area = π × 5² = π × 25 = **{A0:.4f} cm²**, which is {A_m2:.6f} m² or {A_in2:.3f} in²

Doubling the radius to 10 cm gives an area of {math.pi * 100:.2f} cm², exactly four times as much, while the circumference only doubles to {2 * C0:.2f} cm.

## Measuring a circle you cannot reach across

For a tree trunk, column or tank, wrap a tape around it and divide by π to get the diameter. Foresters do this at breast height (1.3 m) and also work out the trunk's cross-sectional (basal) area:

| Circumference | Diameter | Cross-section area |
|---|---|---|
{trows}
The same trick gives the outside diameter of a pipe from a string wrapped around it.

## Common mistakes

- **Using the diameter in πr².** A 10 cm diameter circle has area π × 5² = {A0:.2f} cm², not π × 10² = {math.pi * 100:.2f} cm².
- **Converting area units with the length factor.** 1 m² is 10,000 cm², not 100 cm², because both dimensions scale.
- **Rounding π to 3 for real work.** That underestimates the area by about 4.5%, enough to short a paving or paint order.
- **Measuring the radius from the wrong point.** On a ring or pipe, say whether the size is inside or outside; for a pipe wall use the ring formula with both radii.
- **Mixing circumference and area units.** Circumference is a length (cm, m, ft); area is squared (cm², m², ft²).
''',
     faq_add=[('How do I find the diameter from the circumference?',
               'Divide the circumference by π. A tape measurement of 100 cm around a trunk gives a diameter of about 31.8 cm.'),
              ('What is the area of a circle with radius 5 cm?',
               f'π × 25, about {A0:.2f} cm². Its circumference is about {C0:.2f} cm.')])

# ---------------------------------------------------------------- Percentage
P, X = 0.15, 240.0
Y = P * X
assert abs(Y - 36) < 1e-12
# reverse: price after 15% discount is 204, original?
after = X * (1 - P)
assert abs(after - 204) < 1e-9
orig = after / (1 - P)
assert abs(orig - 240) < 1e-9
# GST-inclusive 18%: price 1180 includes tax
incl = 1180.0
base = incl / 1.18
assert abs(base - 1000) < 1e-9
# fractions table
fr = [(1, 2), (1, 3), (1, 4), (1, 5), (1, 6), (1, 8), (3, 8), (2, 3), (3, 4), (5, 8), (7, 8)]
frow = ''.join(f"| {n}/{d} | {n / d:.4f} | {n / d * 100:.2f}% |\n" for n, d in fr)
# successive changes
seq = X * 1.2 * 0.8
assert abs(seq - 230.4) < 1e-9

edit('math/percentage', date=U, allow_featured=True,
     intro=("A percentage expresses a part of a whole as a number out of 100, so 15% means 15 hundredths. "
            "This percentage calculator works out the part, the whole or the percentage itself, whichever one you leave blank.\n\n"
            "Students use it for marks, shoppers for discounts and tax, and business owners for margins, "
            "commissions and shares of a budget, where a quick and exact answer avoids costly slips."),
     phrase='percentage calculator',
     replace=[('- **Adding percentages in sequence.** A 20% rise followed by a 20% fall does not return to the start: 100 → 120 → 96.',
               '- **Adding percentages in sequence.** A 20% rise followed by a 20% fall does not return to the start: 100 → 120 → 96.\n'
               f'- **Reversing a discount by adding the same percentage back.** If 240 is cut by 15% to {after:.0f}, adding 15% of {after:.0f} gives {after * 1.15:.1f}, not 240. Divide by 0.85 instead.\n'
               '- **Taking tax out of an inclusive price by subtracting the rate.** 18% GST on a price of 1,180 is not 18% of 1,180 (212.40); the pre-tax price is 1,180 ÷ 1.18 = 1,000, so the tax is 180.\n'
               '- **Using the wrong whole.** "What percent of the class passed" divides by the class size, not by the number who failed.')],
     body_add=f'''## Worked example with the default inputs

15% of 240:

1. Convert the percentage: 15 ÷ 100 = 0.15.
2. Multiply: 0.15 × 240 = **{Y:.0f}**.
3. Check the other two directions: 36 ÷ 240 = 0.15 = 15%, and 36 ÷ 0.15 = 240.

If 240 is a price and 15% comes off, the customer pays 240 − 36 = {after:.0f}. Working back from {after:.0f} to the original price means dividing by 1 − 0.15 = 0.85: {after:.0f} ÷ 0.85 = {orig:.0f}.

Two changes in a row multiply: 240 raised by 20% and then cut by 20% is 240 × 1.2 × 0.8 = {seq:.1f}, a net fall of 4%.

## Fraction, decimal and percent equivalents

| Fraction | Decimal | Percent |
|---|---|---|
{frow}
These are handy for mental checks: 3/8 of a bill is 37.5% of it, and two thirds of a target is 66.67%.
''',
     faq_add=[('How do I find the original price before a discount?',
               f'Divide the sale price by 1 minus the discount as a decimal. A price of {after:.0f} after a 15% discount was {after:.0f} ÷ 0.85 = {orig:.0f} before it.'),
              ('How do I remove 18% GST from a price that includes it?',
               'Divide the inclusive price by 1.18. A price of 1,180 including 18% GST is 1,000 before tax, so the tax part is 180.')])

# ---------------------------------------------------------------- Average
data = [12, 15, 9, 21, 15, 18, 10]
n = len(data)
mean = sum(data) / n
srt = sorted(data)
med = srt[n // 2]
assert sum(data) == 100 and abs(mean - 14.2857) < 1e-4 and med == 15
dev = [v - mean for v in data]
assert abs(sum(dev)) < 1e-9
# outlier effect table
orows = ''
for add in [None, 40, 100, 500]:
    dd = data + ([add] if add else [])
    ss = sorted(dd)
    m = len(dd)
    mdn = ss[m // 2] if m % 2 else (ss[m // 2 - 1] + ss[m // 2]) / 2
    orows += f"| {'none' if add is None else add} | {sum(dd) / m:.2f} | {mdn:g} |\n"
# trimmed mean: drop min and max
trim = sorted(data)[1:-1]
tmean = sum(trim) / len(trim)
assert abs(tmean - 14.0) < 1e-9
# averaging averages
avg_wrong = (70 + 80) / 2
avg_right = (70 * 40 + 80 * 10) / 50
assert avg_right == 72
# average speed
hspeed = 2 / (1 / 60 + 1 / 40)
assert abs(hspeed - 48) < 1e-9

edit('math/average', date=U, allow_featured=True,
     intro=("An average summarises a list of numbers with one representative value. "
            "This average calculator takes a pasted list and returns the mean, median, minimum, maximum, range, sum and count together.\n\n"
            "Students use it for marks and lab readings, and teachers, shop owners and analysts use it for scores, "
            "daily sales and survey data, where seeing the mean beside the median shows whether outliers are skewing the picture."),
     phrase='average calculator',
     body_add=f'''## Worked example with the default list

For 12, 15, 9, 21, 15, 18 and 10:

- Count n = {n}, sum = {sum(data)}.
- Mean = {sum(data)} ÷ {n} = **{mean:.2f}**.
- Sorted list: {', '.join(map(str, srt))}. The 4th value, **{med}**, is the median.
- Minimum {min(data)}, maximum {max(data)}, range **{max(data) - min(data)}**.
- The deviations from the mean ({', '.join(f'{v - mean:+.2f}' for v in data)}) add up to zero, which is a quick way to check a hand calculation.

Dropping the lowest and highest values (9 and 21) leaves a trimmed mean of {sum(trim)} ÷ {len(trim)} = **{tmean:.1f}**, close to the full mean, so this list has no strong outliers.

## How one extreme value moves the mean and median

The default list with one extra value added:

| Added value | Mean | Median |
|---|---|---|
{orows}
A single value of 500 multiplies the mean by more than four, while the median barely moves. That is why salaries, house prices and response times are usually reported as medians.

## Common mistakes

- **Averaging averages.** Two classes averaging 70 (40 students) and 80 (10 students) have a combined mean of {avg_right:.0f}, not {avg_wrong:.0f}. Weight each group by its size.
- **Counting blank cells as zeros.** A missing reading pasted as 0 pulls the mean down; leave it out instead.
- **Taking the plain mean of speeds or rates.** Going out at 60 km/h and back at 40 km/h over the same distance averages {hspeed:.0f} km/h, not 50.
- **Forgetting to sort before reading the median.** The middle of the list as typed (21 here) is not the median.
- **Reporting the mean of a skewed list without the median.** When the two differ a lot, give both so readers can see the skew.
''',
     faq_add=[('What is a trimmed mean?',
               f'It is the mean after dropping a set share of the lowest and highest values. Removing the 9 and the 21 from the default list leaves a trimmed mean of {tmean:.1f}. Judges in sports and official inflation measures use trimmed means to limit the effect of extremes.')])

# ---------------------------------------------------------------- Centrifuge RCF
K = (2 * math.pi / 60) ** 2 / 9.80665 / 100   # per cm
assert abs(K - 1.118e-5) < 0.001e-5
rpm0, rad0 = 12000.0, 8.5
rcf0 = 0.00001118 * rad0 * rpm0 ** 2
assert round(rcf0) == 13684
# protocol 4,000 x g moved from a 15.5 cm swing-bucket rotor to the 8.5 cm rotor
rpm_sw = math.sqrt(4000 / (0.00001118 * 15.5))
rpm_fa = math.sqrt(4000 / (0.00001118 * 8.5))
assert round(rpm_sw) == 4804 and round(rpm_fa) == 6488
# same 12,000 rpm at rmin, rav, rmax of an example rotor
radii = [('r<sub>min</sub> (top of tube)', 4.6), ('r<sub>av</sub>', 6.55), ('r<sub>max</sub> (bottom of tube)', 8.5)]
rrows = ''.join(f"| {nm} | {rr} cm | {0.00001118 * rr * rpm0 ** 2:,.0f} × g |\n" for nm, rr in radii)
half = 0.00001118 * rad0 * (rpm0 / 2) ** 2
assert abs(half / rcf0 - 0.25) < 1e-12
# radius mistaken: diameter entered
wrong = 0.00001118 * 17 * rpm0 ** 2

edit('biology/centrifuge-rcf', date=U, allow_featured=True,
     description='Convert RCF (× g) to RPM and RPM to g-force for any centrifuge rotor radius, for example 1000 × g at 10 cm is about 2,990 rpm. Includes ready tables.',
     intro=("Relative centrifugal force (RCF) is the force a spinning sample feels, written as a multiple of g, and it depends on both speed and rotor radius. "
            "This RCF to RPM calculator converts in either direction for any radius you enter.\n\n"
            "Lab staff use it to run a published protocol on their own centrifuge, since a fixed rpm gives a different g-force "
            "on every rotor, and the wrong force can leave pellets loose or damage cells."),
     phrase='RCF to RPM calculator',
     body_add=f'''## Worked example with the default inputs

At 12,000 rpm with an 8.5 cm rotor radius:

1. rpm² = 12,000² = 144,000,000.
2. RCF = 1.118 × 10⁻⁵ × 8.5 × 144,000,000 = **{rcf0:,.0f} × g**.

The constant 1.118 × 10⁻⁵ is (2π ÷ 60)² ÷ 980.665 cm/s², which turns rpm into angular speed and divides by standard gravity; it works out to {K * 1e5:.4f} × 10⁻⁵.

### Moving a protocol between rotors

A protocol written for 4,000 × g on a swing-bucket rotor with a 15.5 cm radius ran at {rpm_sw:,.0f} rpm. On the 8.5 cm fixed-angle rotor the same 4,000 × g needs √(4,000 ÷ (1.118 × 10⁻⁵ × 8.5)) = **{rpm_fa:,.0f} rpm**. Copying the rpm instead would give only {0.00001118 * 8.5 * rpm_sw ** 2:,.0f} × g.

## Force along the tube

The radius changes from the top to the bottom of a tube, so one speed gives a range of forces. For an example rotor at 12,000 rpm:

| Position | Radius | RCF |
|---|---|---|
{rrows}
Protocols usually mean r<sub>max</sub> unless they say otherwise. Material near the top of the tube feels about half the force at the bottom.

## Common mistakes

- **Entering the rotor diameter.** Using 17 cm instead of the 8.5 cm radius doubles the result to {wrong:,.0f} × g and the real spin runs at half the intended force.
- **Scaling rpm linearly.** RCF goes with rpm squared, so halving the speed to 6,000 rpm cuts the force to a quarter, {half:,.0f} × g.
- **Copying rpm from a paper.** Without the rotor radius the rpm is meaningless; convert the published × g for your rotor.
- **Ignoring the tube and adapter limits.** Many plastic tubes and adapters are rated below the rotor maximum, so check the lower of the two ratings.
- **Skipping balance.** Tubes opposite each other should match in mass, usually to within about 0.1 g for a microcentrifuge; follow the manufacturer's tolerance.
''',
     faq_add=[('How do I convert a protocol from one centrifuge to another?',
               f'Keep the × g value and the time, not the rpm. Work out the rpm from your own rotor radius: 4,000 × g needs about {rpm_sw:,.0f} rpm at 15.5 cm and {rpm_fa:,.0f} rpm at 8.5 cm.')])

# ---------------------------------------------------------------- Roof pitch
rise, run = 1.5, 4.5
ang = math.degrees(math.atan(rise / run))
x12 = 12 * rise / run
raf = math.hypot(rise, run)
fac = raf / run
assert abs(ang - 18.4349) < 1e-4 and abs(x12 - 4) < 1e-12 and abs(raf - 4.7434) < 1e-4
# gable roof: span 9 m, length 12 m, eave overhang 0.5 m, gable overhang 0.3 m each end
ov, L, gov = 0.5, 12.0, 0.3
raf_ov = (run + ov) * fac
roof_len = L + 2 * gov
area = 2 * raf_ov * roof_len
squares = area / 9.290304
assert abs(raf_ov - 5.2705) < 1e-4 and abs(area - 132.82) < 0.01
bundles = math.ceil(squares * 3 * 1.10)
# degrees to pitch table
drows = ''
for dg in [10, 15, 20, 22.5, 25, 30, 35, 40, 45]:
    t = math.tan(math.radians(dg))
    drows += f"| {dg:g}° | {12 * t:.2f}/12 | {t * 100:.1f}% | {1 / math.cos(math.radians(dg)):.3f} |\n"
# old 'one-third pitch' = rise/span 1/3 -> 8/12
assert abs(12 * (1 / 3) * 2 - 8) < 1e-12

edit('construction/roof-pitch', date=U, allow_featured=True,
     description='Calculate roof pitch as an angle, ratio (x:12) and percentage, plus rafter length, from rise and run, with degree to pitch tables and roof area.',
     intro=("Roof pitch measures how steep a roof is, as a rise over a run, an angle or a percentage slope. "
            "This roof pitch calculator converts rise and run into all three and gives the rafter length from wall plate to ridge.\n\n"
            "Builders, roofers and homeowners use it to choose roofing that suits the slope, order rafters "
            "and covering, and check that a design will shed rain and snow."),
     phrase='roof pitch calculator',
     body_add=f'''## Worked example with the default inputs

A rise of 1.5 m over a run of 4.5 m (a 9 m wide building):

- Angle = tan⁻¹(1.5 ÷ 4.5) = **{ang:.2f}°**
- Pitch = 12 × 1.5 ÷ 4.5 = **{x12:.0f}/12**, slope {rise / run * 100:.1f}%
- Rafter = √(1.5² + 4.5²) = **{raf:.3f} m**, a rafter factor of {fac:.4f}

### Estimating the roof covering

Add a 0.5 m eave overhang and a 0.3 m overhang at each gable end on a 12 m long house:

1. Rafter length with overhang = (4.5 + 0.5) × {fac:.4f} = {raf_ov:.3f} m.
2. Roof length = 12 + 2 × 0.3 = {roof_len:.1f} m.
3. Area of both slopes = 2 × {raf_ov:.3f} × {roof_len:.1f} = **{area:.1f} m²**, or {squares:.1f} roofing squares of 100 sq ft.
4. At 3 bundles of shingles per square plus 10% for waste, order about {bundles} bundles.

## Angle to pitch conversion

| Angle | Pitch | Slope | Rafter factor |
|---|---|---|---|
{drows}
## Measuring an existing roof

From inside the loft, hold a spirit level horizontally against the underside of a rafter, mark 12 in (or 300 mm) along it, and measure straight up to the rafter. That vertical distance is the rise per 12 in (or per 300 mm). On a phone, an inclinometer app laid on a rafter gives the angle directly.

## Common mistakes

- **Using the full span as the run.** On a symmetric gable the run is half the building width; using the full 9 m here would give a pitch of 2/12.
- **Forgetting the overhang.** The rafter result runs from wall plate to ridge only; eaves add their length times the rafter factor.
- **Confusing old pitch fractions with x/12.** A traditional "one third pitch" means rise ÷ span = 1/3, which is 8/12, not 4/12.
- **Treating slope percent as an angle.** A 100% slope is 45°, not 90°, and a 33% slope is about 18.4°.
- **Cutting rafters to the ridge centre line.** Shorten each rafter by half the ridge board thickness, measured along the slope.
''',
     faq_add=[('What pitch is a 30 degree roof?',
               f'About {12 * math.tan(math.radians(30)):.2f}/12, a slope of {math.tan(math.radians(30)) * 100:.1f}%. A rafter on a 30° roof is {1 / math.cos(math.radians(30)):.3f} times its horizontal run.'),
              ('How do I work out roof area from pitch?',
               f'Multiply the plan area including overhangs by the rafter factor. For the 4/12 example the factor is {fac:.4f}, giving {area:.1f} m² over both slopes.')])

print('c2 done', __import__('inplace').DONE)

# ======================================================================= SECTION _expand_c3.py
"""Expand (2026-12-07), section c3: construction/paint-calculator, construction/brick-calculator,
construction/concrete-slab, ecology/solar-output, ecology/mark-recapture (all featured pages).
Rewrites each intro as 2 short paragraphs, adds a worked example from the default inputs, practice notes,
a computed reference table, Common mistakes and new FAQs. Every number is computed here from each page's
default inputs and equations. Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-07'
M_ = chr(0x2212)


def c(x, d=0):
    return f"{x:,.{d}f}"


# ---------------------------------------------------------------- Paint
P, H, dw, coats, cov = 16.0, 2.7, 5.0, 2, 10.0
A = P * H - dw
Lp = A * coats / cov
assert abs(A - 38.2) < 1e-9 and abs(Lp - 7.64) < 1e-9
GAL = 3.785411784
gal = Lp / GAL
assert abs(gal - 2.018) < 0.001
# cheapest tin mix: fewest litres bought that cover Lp, using 1, 2.5 and 5 L tins
best = None
for n5 in range(0, 4):
    for n25 in range(0, 5):
        for n1 in range(0, 9):
            v = 5 * n5 + 2.5 * n25 + n1
            if v + 1e-9 >= Lp:
                key = (v, n5 + n25 + n1)
                if best is None or key < best[0]:
                    best = (key, n5, n25, n1)
(buy, ntins), n5, n25, n1 = best
assert buy == 8 and (n5, n25, n1) == (1, 0, 3)
spare = buy - Lp
ceil_area = 5 * 3
ceil_L = ceil_area * 2 / cov
assert ceil_L == 3.0
mist_L = A / 7  # new plaster mist coat at about 7 m2/L
# reference table: litres for the default 38.2 m2 by coverage and number of coats
covs = [6, 8, 10, 12, 14]
prow = ''.join(f"| {cv} m²/L | {A / cv:.1f} L | {2 * A / cv:.1f} L | {3 * A / cv:.1f} L |\n" for cv in covs)
assert f"{2 * A / 8:.1f}" == '9.6'

edit('construction/paint-calculator', date=U, allow_featured=True,
     intro=("Wall paint is bought by the litre or gallon, but what you need depends on the area to cover, the number of coats and how far each litre spreads. "
            "This paint calculator works out the paintable wall area after doors and windows and the paint needed for it.\n\n"
            "Homeowners use it before a trip to the shop so they buy the right number of tins, and decorators use it to price "
            "a job and avoid running short halfway through a wall."),
     phrase='paint calculator',
     body_add=f'''## Worked example: turning litres into tins

The default room has 16 m of wall at 2.7 m high with 5 m² of doors and windows, painted in 2 coats of a paint that covers 10 m² per litre.

1. Gross wall area = 16 × 2.7 = {P * H:.1f} m²
2. Paintable area = {P * H:.1f} {M_} 5 = **{A:.1f} m²**
3. Paint = {A:.1f} × 2 ÷ 10 = **{Lp:.2f} L** (about {gal:.2f} US gallons)
4. Tins are usually sold as 1 L, 2.5 L and 5 L. The smallest combination that covers {Lp:.2f} L is one 5 L tin and three 1 L tins, **{buy:.0f} L** in total, leaving {spare:.2f} L for touch-ups.

If the ceiling (5 × 3 m = {ceil_area} m²) gets the same 2 coats, it needs another {ceil_L:.1f} L, usually of a separate ceiling white. On fresh plaster, add a thinned mist coat first: at about 7 m² per litre that is roughly {mist_L:.1f} L for these walls.

## Paint for the default room by coverage and coats

{A:.1f} m² of paintable wall:

| Coverage on the tin | 1 coat | 2 coats | 3 coats |
|---|---|---|---|
{prow}
Thick or textured paints sit at the top of the table; a good quality emulsion on smooth, sound walls often reaches the bottom rows.

## Using the result in practice

The coverage printed on a tin is measured on smooth, sealed test panels. Real walls absorb more, and some paint stays in the tray, on the roller and in the tin, so decorators often add about 10% to the calculated figure. Measure the walls with a tape at skirting level, use the height from floor to ceiling, and only subtract openings larger than about half a square metre. Small items such as switches and sockets are not worth deducting.

When you need more than one tin of a tinted colour, pour them all into a bucket and mix them together before you start. Slight batch differences then cannot show as a line halfway across a wall.

## Common mistakes

- **Calculating one coat.** Almost every wall needs two coats for an even finish, which doubles the paint.
- **Trusting the tin on rough surfaces.** Brick, render and new plaster can take twice the paint the label suggests.
- **Including the ceiling and woodwork in the wall figure.** Ceilings, skirting and doors use different paints and should be worked out separately.
- **Forgetting the primer.** A big change from dark to light, or bare plaster, needs a primer or mist coat on top of the finish coats.
- **Buying exactly the calculated amount.** Keep a little spare for touch-ups; the same colour mixed later rarely matches perfectly.
''',
     faq_add=[('Should I mix several tins of the same colour together?',
               'Yes, if the colour is tinted to order. Mixing all the tins in one bucket, known as boxing, removes small shade differences between batches so they cannot show on the wall.'),
              ('How much extra paint should I allow for waste?',
               f'About 10% covers what is left in the tray and roller and slightly porous patches. For the default room that turns {Lp:.2f} L into about {Lp * 1.1:.1f} L.')])

# ---------------------------------------------------------------- Brick
L, Hb, op, bl, bh, j, w = 10.0, 2.0, 2.0, 0.215, 0.065, 0.010, 0.05
Ab = L * Hb - op
per = 1 / ((bl + j) * (bh + j))
raw = Ab * per
n = math.ceil(round(raw * (1 + w), 6))
assert abs(per - 59.259) < 0.001 and n == 1120
assert abs(raw - 1066.67) < 0.01
face_only = 1 / (bl * bh)
# mortar per m2 of half-brick wall (102.5 mm thick), solid bricks, no frog
t = 0.1025
mort_m2 = t - per * bl * bh * t
mort = mort_m2 * Ab
mort_w = mort * 1.2
assert abs(mort_m2 - 0.01762) < 0.0001
pallets = math.ceil(n / 500)
days = n / 400
# table: bricks per m2 by joint thickness for three brick sizes
joints = [6, 8, 10, 12]
sizes = [('215 × 65 (UK)', 215, 65), ('190 × 90 (India modular)', 190, 90), ('194 × 57 (US modular)', 194, 57)]
jrow = ''
for name, a, b in sizes:
    jrow += f"| {name} | " + ' | '.join(f"{1e6 / ((a + jj) * (b + jj)):.1f}" for jj in joints) + ' |\n'
assert f"{1e6 / ((215 + 10) * (65 + 10)):.1f}" == '59.3'

edit('construction/brick-calculator', date=U, allow_featured=True,
     intro=("The number of bricks in a wall comes from its net face area and the size of one brick plus its mortar joint. "
            "This brick calculator subtracts doors and windows, works out bricks per square metre and adds a waste allowance.\n\n"
            "Self builders use it to order bricks for garden walls and extensions, and bricklayers use it to price labour, "
            "plan mortar and decide how many pallets to have delivered."),
     phrase='brick calculator',
     body_add=f'''## Worked example: bricks, mortar and labour for the default wall

The default is a 10 m × 2 m half-brick wall with 2 m² of openings, built with 215 × 65 mm bricks and 10 mm joints.

1. Net area = 10 × 2 {M_} 2 = **{Ab:.0f} m²**
2. One brick plus its joint covers 0.225 × 0.075 = {(bl + j) * (bh + j):.6f} m², so bricks per m² = **{per:.2f}**
3. Bricks before waste = {Ab:.0f} × {per:.2f} = {raw:.1f}
4. With 5% waste = {raw:.1f} × 1.05 = **{n:,} bricks**

Mortar fills the space between bricks. For a 102.5 mm thick wall, each square metre holds 0.1025 m³ of wall, of which {per:.2f} solid bricks take up {per * bl * bh * t:.4f} m³, leaving **{mort_m2:.4f} m³ of mortar per m²**. Over {Ab:.0f} m² that is {mort:.3f} m³, or about {mort_w:.2f} m³ once 20% is added for frogs, droppings and mixing losses.

At 500 bricks a pallet the order is {pallets} pallets, or 2 pallets plus {n - 1000} loose bricks if the supplier sells part loads. A bricklayer averaging 400 bricks a day would take about {days:.1f} days.

## Bricks per m² by joint thickness

Half-brick wall, bricks per square metre of face (no waste):

| Brick face (mm) | 6 mm joint | 8 mm joint | 10 mm joint | 12 mm joint |
|---|---|---|---|---|
{jrow}
A thinner joint packs more bricks into each square metre, which is why the joint must match what the bricklayer will actually lay.

## How walls are set out on site

Bricklayers check brick sizes against the drawings with a gauge rod marked in courses of 75 mm for UK bricks, so four courses rise 300 mm. Lengths are planned in multiples of 225 mm where possible so that the wall finishes on whole or half bricks rather than awkward cuts. Piers, corners and openings all add cut bricks, which is where most waste comes from.

## Common mistakes

- **Dividing by the brick size without the joint.** 1 ÷ (0.215 × 0.065) gives {face_only:.1f} bricks per m², about 20% too many.
- **Forgetting the second skin.** A one-brick (215 mm) wall or a brick and brick cavity wall needs twice the bricks of a half-brick wall.
- **Not subtracting openings.** A door and two windows can easily remove 3 to 4 m² from a small wall.
- **Using UK sizes for local bricks.** Indian modular bricks are 90 mm high, so a wall needs far fewer of them per square metre.
- **Skipping the waste allowance.** Broken and cut bricks are normal; allow 5% on plain walls and up to 10% on walls with many corners and piers.
''',
     faq_add=[('How do I count bricks for a cavity wall?',
               'Work out each leaf separately. If both leaves are brick, double the half-brick figure; if the inner leaf is concrete block, count bricks for the outer leaf only and calculate the blocks on their own.'),
              ('Why does the joint thickness change the brick count?',
               f'Each brick occupies its own size plus one joint. With 215 × 65 mm bricks the count falls from {1e6 / (221 * 71):.1f} per m² with 6 mm joints to {1e6 / (227 * 77):.1f} with 12 mm joints.')])

# ---------------------------------------------------------------- Concrete slab
Lc, Wc, T, wc = 4.0, 3.0, 0.100, 0.10
V = Lc * Wc * T * (1 + wc)
yd = V / 0.764554858
bags = math.ceil(V / 0.018)
assert abs(V - 1.32) < 1e-9 and abs(yd - 1.7265) < 0.0001 and bags == 74
mass = V * 2400
bag_mass = bags * 40
subbase = Lc * Wc * 0.1
perim = 2 * (Lc + Wc)
V110 = Lc * Wc * 0.110
over = (V110 / (Lc * Wc * T) - 1) * 100
per_m3 = 1 / 0.018
assert round(per_m3) == 56
# reference table: volume for 10 m2 of slab by thickness
ths = [75, 100, 125, 150, 200]
crow = ''
for th in ths:
    v = 10 * th / 1000 * 1.1
    crow += f"| {th} mm | {v:.2f} m³ | {v / 0.764554858:.2f} yd³ | {math.ceil(v / 0.018 - 1e-9)} |\n"
assert '| 100 mm | 1.10 m³ |' in crow

edit('construction/concrete-slab', date=U, allow_featured=True,
     intro=("A concrete slab's volume is its length times width times thickness, plus an allowance for waste and uneven ground. "
            "This concrete slab calculator gives that volume in cubic metres and cubic yards and the number of 40 kg pre-mix bags.\n\n"
            "Homeowners use it for patios, shed bases and paths, and builders use it to order ready-mix for "
            "driveways and garage floors without paying for a part load they did not need."),
     phrase='concrete slab calculator',
     body_add=f'''## Worked example: ordering for the default patio

The default slab is 4 m × 3 m and 100 mm thick with a 10% waste allowance.

1. Net volume = 4 × 3 × 0.100 = {Lc * Wc * T:.2f} m³
2. With 10% waste = {Lc * Wc * T:.2f} × 1.10 = **{V:.2f} m³**, or {yd:.2f} cubic yards
3. Bags at about 0.018 m³ each = {V:.2f} ÷ 0.018 = {V / 0.018:.1f}, so **{bags} bags**
4. Normal concrete weighs about 2,400 kg per m³, so the slab weighs roughly {c(mass)} kg. The {bags} bags weigh {c(bag_mass)} kg to carry and mix by hand.

The slab also needs {perim:.0f} m of formwork around its edge and, under it, about {subbase:.1f} m³ of compacted hardcore for a 100 mm sub-base. If the sub-base is 10 mm low on average, the slab becomes 110 mm thick and needs {V110:.2f} m³ before waste, {over:.0f}% more than planned, which is why the waste allowance matters.

## Concrete for every 10 m² of slab

Including 10% waste:

| Thickness | Volume | Cubic yards | 40 kg bags |
|---|---|---|---|
{crow}
Scale the row by your area in tens of square metres; a 25 m² driveway at 150 mm needs 2.5 times the 150 mm row.

## Measuring and pouring in practice

Measure the slab at the formwork, not at the dug area, and check the depth at several points with a straight edge across the forms. Thickened edges under walls or around the perimeter add volume that a single thickness does not show, so work them out as separate strips. Ready-mix suppliers quote by the cubic metre (or cubic yard in the US) and often charge extra for small loads, so confirm the minimum order before choosing between bags and a truck.

## Common mistakes

- **Typing thickness in the wrong unit.** 100 mm is 0.1 m; entering 100 m or 10 cm in a metre field gives a wildly wrong volume.
- **Ordering the net volume.** Ground is never perfectly level and some concrete is always lost, so add 5 to 10%.
- **Forgetting thickened edges and footings.** These can add a large share of the volume on small slabs.
- **Assuming every bag yields the same.** A 40 kg bag gives about 0.018 m³, but 20 kg and 25 kg bags give proportionally less; check the label.
- **Pouring onto soft ground.** Without a compacted sub-base the slab settles and cracks, whatever volume you ordered.
''',
     faq_add=[('How many 40 kg bags of concrete make one cubic metre?',
               f'At about 0.018 m³ per bag, roughly {per_m3:.1f}, so buy 56 bags for each cubic metre before any waste allowance.'),
              ('How much does a cubic metre of concrete weigh?',
               'Normal reinforced or plain concrete weighs about 2,400 kg per cubic metre, so even a small patio slab weighs several tonnes.')])

# ---------------------------------------------------------------- Solar output
kw, psh, pr = 3.0, 5.0, 0.75
d = kw * psh * pr
m = d * 30
y = d * 365
assert d == 11.25 and m == 337.5 and y == 4106.25
need_kw = 300 / 30 / (psh * pr)
panels = math.ceil(kw * 1000 / 400)
kw8 = panels * 0.4
d8 = kw8 * psh * pr
assert panels == 8 and abs(d8 - 12.0) < 1e-9
loss_t = (55 - 25) * 0.4
pr_meas = 9.8 / (kw * 4.6)
assert abs(pr_meas - 0.710) < 0.001
# table: daily kWh by system size and peak sun hours, PR 0.75
sz = [1, 2, 3, 5, 10]
hs = [3, 4, 5, 6]
from decimal import Decimal, ROUND_HALF_UP


def r1(x):
    return str(Decimal(repr(x)).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP))


srow = ''.join(f"| {s} kWp | " + ' | '.join(r1(s * h * 0.75) for h in hs) + ' |\n' for s in sz)
assert '| 3 kWp | 6.8 | 9.0 | 11.3 | 13.5 |' in srow and '| 1 kWp | 2.3 |' in srow

edit('ecology/solar-output', date=U, allow_featured=True,
     intro=("A solar PV system's energy depends on its rated size, the sunshine at the site and the losses between panel and socket. "
            "This solar panel output calculator multiplies those to give expected kWh per day, month and year.\n\n"
            "Homeowners use it to judge whether a proposed system covers their electricity use, and installers and "
            "energy auditors use it to check quotes and spot systems that are underperforming."),
     phrase='solar panel output calculator',
     body_add=f'''## Worked example: does 3 kWp cover a 300 kWh bill?

With the defaults of 3 kWp, 5 peak sun hours and a performance ratio of 75%:

1. Daily energy = 3 × 5 × 0.75 = **{d:.2f} kWh**
2. Monthly energy (30 days) = {d:.2f} × 30 = **{m:.1f} kWh**
3. Yearly energy = {d:.2f} × 365 = **{c(y, 2)} kWh**

A household using 300 kWh a month needs 300 ÷ 30 ÷ (5 × 0.75) = **{need_kw:.2f} kWp** on average, so the default system covers it with some margin. Built from 400 W panels, 3 kWp needs {kw * 1000 / 400:.1f} panels; rounding up to {panels} panels gives {kw8:.1f} kWp and {d8:.1f} kWh a day.

Heat is one of the larger losses. On a summer day a panel can run at 55 °C; with a typical power temperature coefficient of {M_}0.4% per °C, that is {loss_t:.0f}% below its rated output at 25 °C.

## Daily energy by system size and sun hours

kWh per day, performance ratio 75%:

| System size | 3 h | 4 h | 5 h | 6 h |
|---|---|---|---|---|
{srow}
## Checking a real system

Most inverters log daily energy. Divide a day's kWh by system size times that day's peak sun hours (from a local irradiance source) to get the actual performance ratio. If a 3 kWp system made 9.8 kWh on a day with 4.6 peak sun hours, its PR was 9.8 ÷ (3 × 4.6) = {pr_meas:.3f}, a little below the 0.75 assumed here. A ratio that falls steadily over weeks usually points to dirt, new shading or a failed string.

## Common mistakes

- **Using daylight hours instead of peak sun hours.** A 12 hour day might give only 4 to 5 peak sun hours, because morning and evening light is weak.
- **Assuming summer output all year.** Winter yield can be half of summer or less at higher latitudes, so use the annual average for yearly figures.
- **Ignoring partial shade.** A chimney shadow over one panel can drag down a whole string on a simple string inverter.
- **Taking monthly figures times 12.** The monthly result uses 30 days, so twelve of them total 360 days, not 365.
- **Leaving out losses entirely.** Multiplying kWp by sun hours alone overstates output by 15 to 25%.
''',
     faq_add=[('How can I tell if my solar panels are underperforming?',
               'Compare logged daily kWh with system size times peak sun hours for the same day. A performance ratio well below 0.7 on clear days suggests soiling, shading, a wiring fault or an inverter problem.'),
              ('How many panels are in a 3 kW system?',
               f'It depends on panel rating. With 400 W panels it is {panels} panels ({kw8:.1f} kWp); with 330 W panels it is {math.ceil(3000 / 330)} panels.')])

# ---------------------------------------------------------------- Mark-recapture
Mm, Cc, R = 50, 40, 8
N = Mm * Cc / R
Nc = (Mm + 1) * (Cc + 1) / (R + 1) - 1
assert N == 250 and round(Nc) == 231
var = (Mm + 1) * (Cc + 1) * (Mm - R) * (Cc - R) / ((R + 1) ** 2 * (R + 2))
se = math.sqrt(var)
lo, hi = Nc - 1.96 * se, Nc + 1.96 * se
assert abs(se - 58.9) < 0.1
cv = se / Nc * 100
# table: expected recaptures and precision for a population of 250
Ntrue = 250
plans = [(30, 30), (50, 40), (60, 60), (80, 80), (100, 100)]
mrow = ''
for a, b in plans:
    er = a * b / Ntrue
    v = (a + 1) * (b + 1) * (a - er) * (b - er) / ((er + 1) ** 2 * (er + 2))
    mrow += f"| {a} | {b} | {er:.1f} | {math.sqrt(v) / Ntrue * 100:.0f}% |\n"
assert '| 50 | 40 | 8.0 |' in mrow

edit('ecology/mark-recapture', date=U, allow_featured=True,
     intro=("Mark-recapture estimates how many animals live in an area by marking a first sample, releasing it and counting marked animals in a second sample. "
            "This mark-recapture calculator gives both the Lincoln-Petersen and the less biased Chapman population estimate.\n\n"
            "Ecology students use it for field practicals with snails, beetles or fish, and wildlife managers use it "
            "to track populations where counting every animal is impossible."),
     phrase='mark-recapture calculator',
     body_add=f'''## Worked example: estimate and 95% interval

With the defaults, 50 animals are marked, 40 are caught in the second sample and 8 of those carry marks.

1. Lincoln-Petersen: N = 50 × 40 ÷ 8 = **{N:.0f}**
2. Chapman: N = 51 × 41 ÷ 9 {M_} 1 = {Nc:.2f}, shown as **{Nc:.0f}**
3. Variance = 51 × 41 × 42 × 32 ÷ (9² × 10) = {var:.1f}
4. Standard error = √{var:.1f} = {se:.1f}, which is {cv:.0f}% of the estimate
5. Approximate 95% interval = {Nc:.0f} ± 1.96 × {se:.1f} = **{lo:.0f} to {hi:.0f}**

The interval is wide because only 8 animals were recaptured. Doubling both sample sizes would roughly quadruple the expected recaptures and narrow it sharply.

## Planning sample sizes for a population of about 250

Expected recaptures R = M × C ÷ N, and the precision that follows from the Chapman variance:

| Marked (M) | Second catch (C) | Expected R | Standard error as % of N |
|---|---|---|---|
{mrow}
Run a rough pilot or use an earlier survey to guess N, then pick M and C large enough to expect at least 10 recaptures.

## Running a survey in the field

Mark animals in a way that lasts the study and does not change behaviour: a paint dot under a beetle's wing case, a fin clip or numbered tag on fish, or a dot of varnish on a snail shell. Release them where they were caught and leave enough time for them to mix, often a day for invertebrates. Sample the second time with the same method, effort and area as the first. For three or more sampling sessions, the Schnabel method pools all the captures into one estimate, and open population models such as Jolly-Seber allow for births and deaths.

## Common mistakes

- **Sampling an open population.** Animals arriving or leaving between samples break the estimate; keep the gap short.
- **Marks that wear off.** Lost marks make recaptures look rarer and push the estimate up.
- **Trap-happy or trap-shy animals.** If marked animals return to bait, R rises and the population is underestimated; if they avoid traps, it is overestimated.
- **Too few recaptures.** With fewer than about 7 recaptures, Lincoln-Petersen is strongly biased upwards, so use Chapman and report the interval.
- **Releasing animals in a different spot.** Marked animals then do not mix evenly with the unmarked ones.
''',
     faq_add=[('How many animals should I mark?',
               'Enough that you expect at least 10 marked animals in the second sample. Since R is about M × C ÷ N, a population of around 250 needs about 50 marked and 50 caught to give 10 recaptures.'),
              ('Can I use more than two sampling sessions?',
               'Yes. The Schnabel method combines several closed-population sessions into one estimate, and the Jolly-Seber model handles open populations with births, deaths and migration between sessions.')])

print('done', len(__import__('inplace').DONE))

# ======================================================================= SECTION _expand_c4.py
"""Expand (2026-12-07), section c4: ecology/ev-vs-petrol, finance/roas, finance/future-value, finance/rd,
finance/fd, finance/gst, finance/mortgage, finance/ppf, finance/income-tax-india (all featured pages).
Rewrites each intro as 2 short paragraphs, adds worked examples, practice notes, computed reference tables,
Common mistakes and FAQs. Every number is computed here from each page's default inputs and equations.
Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-07'
EN = chr(0x2013)
EM = chr(0x2014)


def c(x, d=0):
    return f"{x:,.{d}f}"


def inr(x):
    """Indian digit grouping, whole rupees."""
    neg = x < 0
    s = str(int(round(abs(x))))
    if len(s) <= 3:
        out = s
    else:
        head, tail = s[:-3], s[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        out = ','.join(parts) + ',' + tail
    return ('-' if neg else '') + '₹' + out


# ======================================================================== EV vs petrol
d, ev, pe, ic, pf = 12000.0, 16.0, 0.15, 7.0, 1.6
cev = d / 100 * ev * pe
cic = d / 100 * ic * pf
sav = cic - cev
assert abs(cev - 288) < 1e-9 and abs(cic - 1344) < 1e-9 and abs(sav - 1056) < 1e-9
wall = ev / 0.9                       # kWh/100 km at the socket with 10% loss
cev_w = d / 100 * wall * pe
pbe = ic * pf / ev                    # electricity price where costs are equal
assert abs(pbe - 0.70) < 1e-12
mix_p = 0.8 * 0.15 + 0.2 * 0.45
cev_mix = d / 100 * ev * mix_p
sav_mix = cic - cev_mix
assert abs(cev_mix - 403.2) < 1e-9
per100 = ic * pf - ev * pe            # saving per 100 km
dist_rows = ''
for dd in (5000, 10000, 15000, 20000, 30000):
    s_ = dd / 100 * per100
    dist_rows += f"| {c(dd)} km | {c(s_)} | {5000 / s_:.1f} years |\n"
price_rows = ''
for p_ in (0.10, 0.20, 0.30, 0.50, 0.70):
    k = ev * p_
    price_rows += f"| {p_:.2f} | {k:.2f} | {ic * pf - k:.2f} |\n"

edit('ecology/ev-vs-petrol', date=U, allow_featured=True,
     intro=("Running cost is where electric cars usually beat petrol cars, because a kilowatt hour of electricity buys more distance than a litre of fuel. "
            "This EV vs petrol car running cost calculator compares the yearly energy bill of both from your distance, consumption and local prices.\n\n"
            "Car buyers use it to judge whether a higher EV price pays back, and fleet managers use it to compare vehicles on cost per kilometre before switching."),
     phrase='EV vs petrol car running cost calculator',
     body_add=f'''## Worked example: charging losses and public charging

The default case gives an EV energy bill of **{c(cev)}** and a petrol bill of **{c(cic)}**, a saving of **{c(sav)}** a year. Two adjustments make it more realistic.

1. **Charging losses.** The trip computer reports energy taken from the battery. About 10% more is drawn from the socket, so the wall figure is {ev:.0f} ÷ 0.9 = {wall:.2f} kWh per 100 km. The EV bill becomes {d / 100:.0f} × {wall:.2f} × {pe:.2f} = **{c(cev_w)}**, and the saving falls to **{c(cic - cev_w)}**.
2. **Some fast charging.** If 80% of charging is at home at {pe:.2f} and 20% is at a public fast charger at 0.45, the average price is {mix_p:.2f} per kWh. The EV bill becomes **{c(cev_mix, 1)}** and the saving **{c(sav_mix, 1)}**.

The break-even electricity price, where both cars cost the same per km, is {ic:.0f} × {pf:.2f} ÷ {ev:.0f} = **{pbe:.2f} per kWh**. Charging only at fast chargers priced near that level removes the running cost advantage.

## Saving and payback by yearly distance

Same cars and prices as the default ({per100:.2f} saved per 100 km), with an EV that costs 5,000 more to buy:

| Distance per year | Yearly saving | Payback of 5,000 |
|---|---|---|
{dist_rows}
High mileage drivers recover a price premium quickly. At low mileage the energy saving alone takes a long time to pay back the difference.

## EV cost per 100 km by electricity price

At {ev:.0f} kWh per 100 km, compared with the petrol car's {ic * pf:.2f} per 100 km:

| Electricity price per kWh | EV cost per 100 km | Saving per 100 km |
|---|---|---|
{price_rows}
## Measuring your own consumption

- **Petrol car:** fill the tank to the brim, reset the trip meter, drive normally, then fill again. Litres added ÷ km driven × 100 gives L/100 km. Repeat over two or three tanks.
- **EV:** use the kWh reported by a home charger app or a smart meter for a few weeks, divided by km driven. This includes charging losses, unlike the dashboard figure.
- Winter heating, motorway speeds and short trips all raise EV consumption, so use a yearly average rather than a summer week.

## Common mistakes

- **Mixing battery and wall energy.** The dashboard kWh per 100 km leaves out charging losses. Multiply it by about 1.1 or use metered energy.
- **Using the official rated consumption.** Test cycle figures are usually lower than real driving, for both EVs and petrol cars. Use your own measured numbers where you can.
- **Ignoring time of use tariffs.** An off-peak night rate can be half the day rate. Enter the price you actually pay when the car charges.
- **Comparing different sized cars.** A small petrol hatchback against a large electric SUV is not a like for like comparison. Pick cars of similar size and use.
- **Counting only energy.** Purchase price, insurance and resale value often matter more over the life of the car than the energy saving alone.
''',
     faq_add=[('What electricity price makes an EV cost the same as petrol?',
               f'Divide the petrol cost per 100 km by the EV consumption. With 7 L/100 km at 1.60 per litre and an EV using 16 kWh/100 km, the break-even price is {pbe:.2f} per kWh. Below that the EV is cheaper to run.'),
              ('Does using public fast chargers wipe out the saving?',
               f'Partly. Charging 20% of the time at 0.45 per kWh and the rest at home at 0.15 raises the default EV bill from {c(cev)} to {c(cev_mix)} a year, which still saves about {c(sav_mix)} compared with petrol.')])


# ======================================================================== ROAS
sp, rev, m = 1000.0, 4000.0, 0.40
roas = rev / sp
pr = rev * m - sp
be = 1 / m
roi = pr / sp
assert roas == 4 and abs(pr - 600) < 1e-9 and abs(be - 2.5) < 1e-12 and abs(roi - 0.6) < 1e-12
sp2, roas2 = 2000.0, 3.2
rev2 = sp2 * roas2
pr2 = rev2 * m - sp2
iroas = (rev2 - rev) / (sp2 - sp)
assert abs(pr2 - 560) < 1e-9 and abs(iroas - 2.4) < 1e-12
ref = 0.15
pr_ref = rev * (1 - ref) * m - sp
assert abs(pr_ref - 360) < 1e-9
roas_rows = ''
for R in (1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0):
    p_ = sp * R * m - sp
    roas_rows += f"| {R:.1f}× | {c(sp * R)} | {c(p_)} | {p_ / sp * 100:.0f}% |\n"

edit('finance/roas', date=U, allow_featured=True,
     intro=("Return on ad spend is the revenue a campaign brings in for each unit of currency spent on ads. "
            "This ROAS calculator works out ROAS, profit after ad spend, marketing ROI and the break-even ROAS set by your gross margin.\n\n"
            "Performance marketers, store owners and agencies use it to decide which Google, Meta or marketplace campaigns to scale, which to cut, "
            "and what ROAS target a product can actually afford."),
     phrase='ROAS calculator',
     body_add=f'''## Worked example: is it worth doubling the budget?

The default campaign spends {c(sp)}, earns {c(rev)} and has a {m * 100:.0f}% margin, so ROAS is **{roas:.1f}×** and profit after ad spend is **{c(pr)}**.

Suppose the budget is doubled to {c(sp2)} and, as usually happens, the extra spend reaches less interested buyers, so the blended ROAS drops to {roas2}×:

- Revenue = {c(sp2)} × {roas2} = {c(rev2)}
- Profit = {c(rev2)} × {m:.2f} − {c(sp2)} = **{c(pr2)}**
- Incremental ROAS on the extra {c(sp2 - sp)} = ({c(rev2)} − {c(rev)}) ÷ {c(sp2 - sp)} = **{iroas:.1f}×**

A blended {roas2}× still looks healthy, but the extra spend returned only {iroas:.1f}×, below the {be:.1f}× break-even, and profit fell from {c(pr)} to {c(pr2)}. Judge budget increases by the ROAS of the extra spend, not the campaign average.

## Profit per {c(sp)} of spend at a {m * 100:.0f}% margin

| ROAS | Revenue | Profit after ad spend | Marketing ROI |
|---|---|---|---|
{roas_rows}
Every step of 1× above break-even adds {c(sp * m)} of profit per {c(sp)} spent at this margin.

## Getting honest inputs

- **Revenue:** use net sales value excluding GST or VAT and shipping charged to the customer, after discounts.
- **Margin:** take selling price minus product cost, packaging, payment fees and fulfilment. A 50% product markup is not a 50% margin.
- **Returns:** if {ref * 100:.0f}% of revenue is refunded and the goods cannot be resold, the default campaign's profit drops from {c(pr)} to **{c(pr_ref)}**.

## Common mistakes

- **Reading platform ROAS as true ROAS.** Each ad platform counts the sales it touched, so the totals across platforms often add up to more than the shop actually sold. Check against store or accounting data.
- **Including tax and shipping in revenue.** GST, VAT and delivery fees are not income for the business and inflate ROAS.
- **Using markup instead of margin.** Break-even ROAS is 1 ÷ margin. A product bought at 60 and sold at 100 has a 40% margin, not 67%.
- **Scaling on average ROAS.** As shown above, the last unit of spend can lose money while the average still looks profitable.
- **Judging too early.** A few days of data or a handful of orders can swing ROAS widely. Wait for enough conversions before cutting or scaling.
''',
     faq_add=[('What is incremental or marginal ROAS?',
               f'It is the extra revenue divided by the extra spend when a budget changes. Raising spend from {c(sp)} to {c(sp2)} and revenue from {c(rev)} to {c(rev2)} gives an incremental ROAS of {iroas:.1f}×, below the {be:.1f}× break-even, so the increase lost money.'),
              ('Should ROAS include GST, VAT or shipping fees?',
               'No. Use revenue after discounts and excluding taxes and delivery charges collected from customers. Including them overstates ROAS and can make a loss making campaign look profitable.')])


# ======================================================================== Future value
PV, PMT, r, t = 10000.0, 500.0, 0.08, 20
i = r / 12
n = 12 * t
g = (1 + i) ** n
FV_l = PV * g
FV_p = PMT * (g - 1) / i
FV = FV_l + FV_p
Ct = PV + PMT * n
assert round(FV) == 343778 and round(FV_l) == 49268 and round(FV_p) == 294510 and Ct == 130000
FV_due = FV_l + FV_p * (1 + i)
real = FV / 1.05 ** 20


def fvr(rate):
    j = rate / 12
    gg = (1 + j) ** n
    return PV * gg + PMT * (gg - 1) / j


FV7 = fvr(0.07)
fee_loss = FV - FV7
goal = 1_000_000
grows = ''
for yrs in (10, 20, 30):
    cells = []
    for rate in (0.06, 0.08, 0.10):
        j = rate / 12
        N = 12 * yrs
        cells.append(c(goal * j / ((1 + j) ** N - 1)))
    grows += f"| {yrs} years | " + ' | '.join(cells) + ' |\n'

edit('finance/future-value', date=U, allow_featured=True,
     intro=("Future value is what a lump sum and a stream of regular savings grow to once compound returns are added. "
            "This future value calculator combines a starting amount, monthly deposits, an annual return and a number of years into one projected total.\n\n"
            "Savers use it to check whether a retirement or education plan is on track, and planners use it in reverse to find the monthly deposit a goal requires."),
     phrase='future value calculator',
     body_add=f'''## Worked example: deposit timing, inflation and fees

The default plan ({c(PV)} to start, {c(PMT)} a month, 8% for 20 years) reaches **{c(FV)}**. Three changes show how sensitive that figure is.

1. **Deposits at the start of each month.** Each deposit earns one extra month of growth, so the deposit part is multiplied by (1 + {i:.6f}). The total becomes **{c(FV_due)}**, {c(FV_due - FV)} more.
2. **Inflation of 5% a year.** {c(FV)} ÷ 1.05<sup>20</sup> = **{c(real)}** in today's money. Inflation takes away more than half of the nominal figure, so compare goals in today's prices.
3. **A 1% yearly fee.** Earning 7% instead of 8% gives **{c(FV7)}**, so the fee costs {c(fee_loss)} over 20 years, about {fee_loss / Ct * 100:.0f}% of everything contributed.

## Monthly deposit needed for {c(goal)}

Starting from nothing, deposits at the end of each month:

| Time | 6% a year | 8% a year | 10% a year |
|---|---|---|---|
{grows}
Doubling the time from 10 to 20 years cuts the required deposit by far more than half, which is the case for starting early.

## Choosing a realistic return

Use a rate that matches the asset. Bank deposits and government savings schemes pay a fixed rate. Bond funds vary a little. Equity returns swing from year to year, so a single average rate is only a planning figure, and the actual path will be bumpier. Running the calculator at a low, middle and high rate gives a range rather than one number.

## Common mistakes

- **Entering a yearly deposit in the monthly field.** 6,000 a year is 500 a month. Entering 6,000 overstates the result twelvefold.
- **Treating the result as today's money.** A large future figure buys less after inflation. Deflate it before comparing with today's prices.
- **Ignoring fees and tax.** A fund charge or tax on returns lowers the effective rate. Enter the return after costs.
- **Mixing deposit timing.** This calculator assumes end of month deposits. SIPs and many savings plans take money at the start, which grows slightly more.
- **Expecting a smooth line.** A constant rate is a simplification. Poor returns near the end of a plan hurt more than the same returns early on.
''',
     faq_add=[('How much does a 1% fee reduce future value?',
               f'For 10,000 plus 500 a month over 20 years, earning 7% instead of 8% lowers the result from {c(FV)} to {c(FV7)}, a difference of {c(fee_loss)}.'),
              ('How much do I need to save each month to reach one million?',
               f'Starting from nothing at 8% a year, about {c(goal * (0.08 / 12) / ((1 + 0.08 / 12) ** 240 - 1))} a month for 20 years, or about {c(goal * (0.08 / 12) / ((1 + 0.08 / 12) ** 360 - 1))} a month for 30 years.')])


# ======================================================================== RD
R, rr, nm = 5000.0, 0.07, 60
q = rr / 4
M = R * ((1 + q) ** (nm / 3) - 1) / (1 - (1 + q) ** (-1 / 3))
assert round(M) == 359664
parts = [R * (1 + q) ** ((nm - j + 1) / 3) for j in range(1, nm + 1)]
assert abs(sum(parts) - M) < 1e-6
first, last = parts[0], parts[-1]
fac = M / R
targets = ''
for T in (100000, 200000, 500000, 1000000):
    targets += f"| {inr(T)} | {inr(T / fac)} | {inr(T / fac * nm)} |\n"
I_rd = M - R * nm
post = I_rd * (1 - 0.312)
need5 = 500000 / fac

edit('finance/rd', date=U, allow_featured=True,
     intro=("A recurring deposit takes a fixed sum from your account every month and pays a fixed interest rate on it until maturity. "
            "This RD calculator works out the maturity amount, the total deposited and the interest, using the quarterly compounding Indian banks follow.\n\n"
            "Salaried savers use it to plan for a known expense such as fees or a vehicle down payment, and to compare bank and post office RDs before opening one."),
     phrase='RD calculator',
     body_add=f'''## Worked example: what each instalment earns

The default RD of {inr(R)} a month for {nm} months at 7% matures at **{inr(M)}**. The interest is not spread evenly, because each instalment is invested for a different time:

- The **first** instalment stays for all {nm} months, 20 quarters: {inr(R)} × 1.0175<sup>20</sup> = **{inr(first)}**.
- The **last** instalment stays for 1 month, one third of a quarter: {inr(R)} × 1.0175<sup>1/3</sup> = **{inr(last)}**.
- Adding all {nm} instalment values gives {inr(sum(parts))}, the same as the formula.

On average the money is invested for only about half the tenure, which is why an RD earns much less interest than an FD of the full {inr(R * nm)} would.

## Monthly deposit needed for a target (5 years, 7%)

Each rupee deposited monthly for 60 months grows to {fac:.4f} rupees at maturity.

| Target at maturity | Monthly deposit | Total deposited |
|---|---|---|
{targets}
## Tax on RD interest

RD interest is added to your income each year and taxed at your slab rate. For someone in the 30% slab plus 4% cess (31.2%), the {inr(I_rd)} of interest in the default case leaves roughly **{inr(post)}** after tax. Banks may deduct TDS once yearly interest crosses the threshold; TDS is an advance, not the final tax.

## Common mistakes

- **Entering years as months.** Tenure here is in months. A 5 year RD is 60, not 5.
- **Expecting FD returns on the full amount.** Later instalments earn very little, so total interest is roughly half that of a lump sum FD of the same total.
- **Using simple interest.** Banks compound RD interest quarterly. Simple interest understates maturity, especially beyond 3 years.
- **Missing instalments.** Late payments attract a penalty and several missed months can lead to the account being closed early at a lower rate.
- **Assuming premature closure keeps the rate.** Closing early usually earns the rate for the period actually completed, minus a penalty.
''',
     faq_add=[('How much should I deposit monthly to get ₹5 lakh in 5 years?',
               f'At 7% compounded quarterly, about {inr(need5)} a month for 60 months. You deposit about {inr(need5 * 60)} and the rest is interest.'),
              ('Why is RD interest lower than FD interest on the same total?',
               'In an FD the whole amount earns interest from day one. In an RD each instalment starts earning only when it is paid, so on average the money is invested for about half the tenure.')])


# ======================================================================== FD
P, rf, tf = 100000.0, 0.07, 5
A = P * (1 + rf / 4) ** (4 * tf)
yq = (1 + rf / 4) ** 4 - 1
assert round(A) == 141478 and abs(yq * 100 - 7.19) < 0.01
comp_rows = ''
for name, k in (('Yearly', 1), ('Half-yearly', 2), ('Quarterly', 4), ('Monthly', 12)):
    a_ = P * (1 + rf / k) ** (k * tf)
    comp_rows += f"| {name} | {inr(a_)} | {inr(a_ - P)} | {((1 + rf / k) ** k - 1) * 100:.2f}% |\n"
payout_q = P * rf / 4
nc_total = payout_q * 4 * tf
assert abs(payout_q - 1750) < 1e-9 and abs(nc_total - 35000) < 1e-6
dbl = math.log(2) / (4 * math.log(1 + rf / 4))
post_fd = (A - P) * (1 - 0.312)
assert abs(dbl - 9.99) < 0.01

edit('finance/fd', date=U, allow_featured=True,
     intro=("A fixed deposit locks a lump sum with a bank or post office for a set term at a guaranteed rate. "
            "This FD calculator shows the maturity amount, interest earned and effective yearly yield for quarterly, monthly, half-yearly or yearly compounding.\n\n"
            "Savers, retirees and small businesses use it to compare bank offers, plan FD ladders and check what a deposit pays before locking money away."),
     phrase='FD calculator',
     body_add=f'''## Worked example: cumulative or quarterly payout

{inr(P)} for {tf} years at 7%:

- **Cumulative FD:** interest is reinvested every quarter, so the deposit grows to **{inr(A)}**, earning {inr(A - P)}.
- **Non-cumulative FD with quarterly payout:** the bank pays {inr(P)} × 7% ÷ 4 = **{inr(payout_q)}** every quarter. Over 20 quarters that is {inr(nc_total)}, and the {inr(P)} is returned at the end.

The cumulative option earns {inr(A - P - nc_total)} more because interest earns interest. The payout option suits someone who needs regular income and will spend it.

At 7% compounded quarterly, money doubles in ln 2 ÷ (4 × ln 1.0175) = **{dbl:.1f} years**.

## Same deposit, different compounding

{inr(P)} at 7% for {tf} years:

| Compounding | Maturity | Interest | Effective yield |
|---|---|---|---|
{comp_rows}
The difference between yearly and monthly compounding is only {inr(P * (1 + rf / 12) ** (12 * tf) - P * (1 + rf) ** tf)} here, so the rate itself matters far more than how often it compounds.

## Interest after tax

For a depositor in the 30% slab with 4% cess, the default {inr(A - P)} of interest is worth roughly **{inr(post_fd)}** after tax, a post-tax return of about {rf * (1 - 0.312) * 100:.2f}% a year. Depositors with income below the taxable limit keep all of it.

## Common mistakes

- **Comparing headline rates with different compounding.** Compare effective yields, as in the table above.
- **Assuming compounding on a payout FD.** Interest that is paid out does not earn further interest, so a non-cumulative FD pays less in total.
- **Treating TDS as the final tax.** TDS is deducted at a flat rate. The actual tax depends on your slab and may be higher or refundable.
- **Ignoring short tenure rules.** Many banks pay simple interest on deposits of less than six months, so the compounding figure overstates them.
- **Breaking the FD early without checking the penalty.** Premature withdrawal usually pays the rate for the period completed, reduced by a penalty.
''',
     faq_add=[('How long does an FD take to double?',
               f'At 7% compounded quarterly, about {dbl:.1f} years. The rule of 72 (72 ÷ 7) gives a quick estimate of about 10.3 years.'),
              ('How much does a ₹1 lakh non-cumulative FD pay each quarter?',
               f'At 7% a year it pays {inr(payout_q)} a quarter, or {inr(payout_q * 4)} a year. Monthly payout options pay a little less per year because the bank discounts for paying early.')])


# ======================================================================== GST
Ag, gg = 10000.0, 0.18
B = Ag
G = B * gg
assert abs(G - 1800) < 1e-9 and abs(B + G - 11800) < 1e-9
incl_rows = ''
for lab, rt in (('5%', 0.05), ('18%', 0.18), ('40%', 0.40), ('3%', 0.03)):
    base = 1000 / (1 + rt)
    incl_rows += f"| {lab} | ₹{base:,.2f} | ₹{1000 - base:,.2f} |\n"
a1, a2 = 4000.0, 6000.0
t1, t2 = a1 * 0.05, a2 * 0.18
tt = t1 + t2
assert abs(t1 - 200) < 1e-9 and abs(t2 - 1080) < 1e-9 and abs(tt - 1280) < 1e-9
inp = 6000.0
itc = inp * 0.18
net = G - itc
assert abs(itc - 1080) < 1e-9 and abs(net - 720) < 1e-9
disc_ok = (Ag - 1000) * 1.18
disc_bad = Ag * 1.18 - 1000

edit('finance/gst', date=U, allow_featured=True,
     intro=("Goods and Services Tax is charged on most sales of goods and services in India, at a rate set by the item's HSN or SAC code. "
            "This GST calculator adds GST to a base price or extracts it from an inclusive price, and splits it into CGST and SGST.\n\n"
            "Shopkeepers, freelancers and accountants use it to prepare invoices and quotes, and buyers use it to see how much tax sits inside a price."),
     phrase='GST calculator',
     body_add=f'''## Worked example: an invoice with two rates

A shop in Pune sells two items to a customer in the same state: one at {inr(a1)} taxed at 5% and one at {inr(a2)} taxed at 18%.

- GST on item 1 = {c(a1)} × 5% = {inr(t1)}
- GST on item 2 = {c(a2)} × 18% = {inr(t2)}
- Total GST = **{inr(tt)}**, shown as {inr(tt / 2)} CGST and {inr(tt / 2)} SGST
- Invoice total = **{inr(a1 + a2 + tt)}**

If the same goods were sent to a buyer in another state, the whole {inr(tt)} would be charged as IGST instead.

## How input tax credit works

A registered trader who buys stock for {inr(inp)} plus 18% GST pays {inr(itc)} of GST on the purchase. When the goods are sold for {inr(Ag)} plus 18% ({inr(G)} of GST), the trader pays the government only the difference: {inr(G)} − {inr(itc)} = **{inr(net)}**. GST is meant to tax only the value added at each stage.

## GST inside ₹1,000 of inclusive price

| Rate | Price before GST | GST included |
|---|---|---|
{incl_rows}
## Common mistakes

- **Charging CGST and SGST on an inter-state sale.** When the place of supply is in another state, the full rate is IGST.
- **Using pre GST 2.0 rates.** Many items moved from 12% to 5% and from 28% to 18% on 22 September 2025. Check the current rate for the HSN code.
- **Applying a discount after GST.** A discount shown on the invoice reduces the taxable value. {inr(Ag)} less a {inr(1000)} discount is {inr(Ag - 1000)} plus GST, {inr(disc_ok)}, not {inr(disc_bad)}.
- **Claiming credit on blocked items.** Input tax credit is not available on some purchases, such as food, personal use items and certain vehicles.
- **Composition dealers adding GST to bills.** A business under the composition scheme cannot collect GST from customers and issues a bill of supply instead.
''',
     faq_add=[('How does input tax credit reduce the GST I pay?',
               f'GST paid on business purchases is set off against GST collected on sales. Collecting {inr(G)} on a sale after paying {inr(itc)} on the stock leaves {inr(net)} to pay in cash.'),
              ('Can a composition dealer charge GST on the invoice?',
               'No. Businesses registered under the composition scheme pay tax at a fixed rate on their turnover from their own pocket. They cannot show GST on the bill or collect it from customers.')])


# ======================================================================== Mortgage
H, dp, rm, tm = 400000.0, 0.20, 0.065, 30
Pm = H * (1 - dp)
im = rm / 12
nmo = 12 * tm
Mm = Pm * im * (1 + im) ** nmo / ((1 + im) ** nmo - 1)
Im = Mm * nmo - Pm
assert abs(Pm - 320000) < 1e-6 and round(Mm, 2) == 2022.62 and round(Im) == 408142
int1 = Pm * im
prin1 = Mm - int1
assert abs(int1 - 1733.33) < 0.01


def bal(k):
    return Pm * (1 + im) ** k - Mm * ((1 + im) ** k - 1) / im


brows = ''
for yrs in (5, 10, 15, 20, 25):
    b = bal(12 * yrs)
    paid_int = Mm * 12 * yrs - (Pm - b)
    brows += f"| {yrs} | {c(b)} | {c(Pm - b)} | {c(paid_int)} | {(H - b) / H * 100:.0f}% |\n"
# one extra payment a year, as Mm/12 added every month
extra = Mm / 12
b = Pm
k = 0
tot = 0.0
while b > 1e-9:
    it = b * im
    pay = min(Mm + extra, b + it)
    b = b + it - pay
    tot += pay
    k += 1
saved_m = nmo - k
int_x = tot - Pm
assert 60 <= saved_m <= 80
old_line = ('Paying one extra monthly payment a year on a 30-year loan at 6.5% shortens it by about 5' + EN +
            '6 years and saves a large share of the interest. Check that your lender has no prepayment penalty first.')
new_line = (f'Paying one extra monthly payment a year (about {c(extra, 2)} added to each payment) on this 30-year loan at 6.5% clears it in '
            f'{k // 12} years {k % 12} months, {saved_m // 12} years {saved_m % 12} months early, and cuts total interest from {c(Im)} to {c(int_x)}. '
            'Check that your lender has no prepayment penalty first.')

edit('finance/mortgage', date=U, allow_featured=True,
     intro=("A mortgage is repaid in equal monthly instalments that cover interest first and then a growing share of the loan. "
            "This mortgage calculator turns the home price, down payment, interest rate and term into the monthly principal and interest payment and the total interest.\n\n"
            "Home buyers use it to set a budget before viewing properties, and owners use it to compare refinancing, a shorter term or extra repayments."),
     phrase='mortgage calculator',
     replace=[(old_line, new_line)],
     body_add=f'''## Worked example: where the first payment goes

On the default loan of {c(Pm)} at 6.5%, the monthly rate is 6.5% ÷ 12 = {im * 100:.4f}%.

- Interest in month 1 = {c(Pm)} × {im:.6f} = **{c(int1, 2)}**
- Principal repaid in month 1 = {c(Mm, 2)} − {c(int1, 2)} = **{c(prin1, 2)}**

Only about {prin1 / Mm * 100:.0f}% of the first payment reduces the debt. The split shifts every month as the balance falls, and principal overtakes interest about {next(j for j in range(1, nmo + 1) if Mm - bal(j - 1) * im > bal(j - 1) * im) // 12} years into the loan.

## Balance and equity over time

{c(Pm)} at 6.5% over 30 years, on a {c(H)} home with no change in its value:

| After year | Balance owed | Principal repaid | Interest paid | Equity |
|---|---|---|---|---|
{brows}
After 10 years about {(Pm - bal(120)) / Pm * 100:.0f}% of the loan is repaid, which matters if you plan to sell or refinance early.

## Common mistakes

- **Budgeting on principal and interest only.** Property tax, insurance and any mortgage insurance can add hundreds a month.
- **Confusing the rate with the APR.** The APR includes fees and is the better figure for comparing lenders.
- **Forgetting closing costs.** Legal, valuation and arrangement fees are paid up front, on top of the down payment.
- **Borrowing the maximum offered.** A lender's limit is not a comfortable payment. Leave room for repairs and rate rises.
- **Ignoring a rate reset.** On adjustable or fixed period loans the payment can change at the end of the initial period. Run the calculator at a higher rate to test it.
''',
     faq_add=[('How much of my first mortgage payment is interest?',
               f'On {c(Pm)} at 6.5% over 30 years, {c(int1, 2)} of the first {c(Mm, 2)} payment is interest and only {c(prin1, 2)} repays the loan.'),
              ('What will I still owe after 10 years?',
               f'On the default loan, about {c(bal(120))} of the original {c(Pm)}, because early payments are mostly interest.')])


# ======================================================================== PPF
Pp, rp, npy = 150000.0, 0.071, 15
F = Pp * ((1 + rp) ** npy - 1) / rp * (1 + rp)
assert round(F) == 4068209
F_end = F / (1 + rp)
loss = F - F_end
# year by year with deposit at the start of each year
yrows = ''
balp = 0.0
for y in range(1, npy + 1):
    balp += Pp
    it = balp * rp
    balp += it
    if y in (1, 3, 5, 7, 10, 12, 15):
        yrows += f"| {y} | {inr(Pp * y)} | {inr(it)} | {inr(balp)} |\n"
assert abs(balp - F) < 1e-3
# monthly deposits of 12,500 by the 5th of each month
mon = Pp / 12
bm = 0.0
for y in range(npy):
    it = sum((bm + mon * kk) for kk in range(1, 13)) * rp / 12
    bm += Pp + it
F_mon = bm
assert F_mon < F

edit('finance/ppf', date=U, allow_featured=True,
     intro=("The Public Provident Fund is a government-backed 15 year savings account in India with a rate set every quarter and tax-free interest. "
            "This PPF calculator projects the maturity value, total deposits and interest for any yearly deposit and for 5 year extensions.\n\n"
            "Salaried employees, self-employed people and parents use it to plan long term, low risk savings and to decide whether to extend the account at maturity."),
     phrase='PPF calculator',
     body_add=f'''## Worked example: annual, monthly or late deposits

The same {inr(Pp)} a year for 15 years at 7.1% gives different results depending on when it goes in:

- **Once a year by 5 April:** every deposit earns a full year of interest. Maturity = **{inr(F)}**.
- **{inr(mon)} a month by the 5th of each month:** each instalment earns interest only from its month, so maturity = **{inr(F_mon)}**, {inr(F - F_mon)} less.
- **Once a year at the end of March:** the deposit earns almost nothing in its first year. Maturity ≈ {inr(F)} ÷ 1.071 = **{inr(F_end)}**, {inr(loss)} less than depositing in April.

Interest is calculated each month on the lowest balance between the 5th and the end of the month and credited on 31 March, so depositing early in the financial year matters.

## Year by year growth (₹1.5 lakh a year, 7.1%)

| Year | Deposited so far | Interest that year | Balance at year end |
|---|---|---|---|
{yrows}
In year 15 the interest alone is more than the yearly deposit, which is why extensions are so powerful.

## Common mistakes

- **Depositing after the 5th.** Money paid on the 6th earns no interest for that month.
- **Paying more than ₹1.5 lakh in a year.** The excess earns no interest and does not qualify for deduction. It is returned without interest.
- **Missing the ₹500 minimum.** The account becomes discontinued. It can be revived by paying the missed minimum for each year plus a penalty of ₹50 per year.
- **Assuming 7.1% is fixed.** The government reviews the rate every quarter, and it applies to the whole balance, not just new deposits.
- **Letting an extension with deposits lapse.** To keep depositing after 15 years you must ask the bank or post office within one year of maturity. Otherwise the account continues without deposits.
''',
     faq_add=[('What if I deposit monthly instead of once a year?',
               f'Monthly deposits by the 5th earn a little less because later instalments are in the account for fewer months. {inr(mon)} a month for 15 years at 7.1% gives about {inr(F_mon)}, against {inr(F)} for one deposit each April.'),
              ('What happens if I miss the minimum PPF deposit?',
               'The account becomes discontinued and cannot take loans or partial withdrawals. You can revive it by paying ₹500 for each missed year plus a penalty of ₹50 per year of default.')])


# ======================================================================== Income tax India
def tax_new(G, sal=1):
    x = max(0, G - 75000 * sal)
    s = (0.05 * max(0, min(x, 800000) - 400000) + 0.10 * max(0, min(x, 1200000) - 800000)
         + 0.15 * max(0, min(x, 1600000) - 1200000) + 0.20 * max(0, min(x, 2000000) - 1600000)
         + 0.25 * max(0, min(x, 2400000) - 2000000) + 0.30 * max(0, x - 2400000))
    s = min(s, max(0, x - 1200000))
    return s * 1.04


def tax_old(G, Dd, sal=1):
    x = max(0, G - 50000 * sal - Dd)
    s = 0.05 * max(0, min(x, 500000) - 250000) + 0.20 * max(0, min(x, 1000000) - 500000) + 0.30 * max(0, x - 1000000)
    if x <= 500000:
        s = 0
    return s * 1.04


Gt, Ddt = 1500000, 200000
Tn, To = tax_new(Gt), tax_old(Gt, Ddt)
assert round(Tn) == 97500 and round(To) == 195000 and round(Tn / 12) == 8125


def breakeven(G):
    tn = tax_new(G)
    if tn == 0:
        return G - 50000 - 500000
    lo, hi = 0.0, float(G)
    for _ in range(200):
        mid = (lo + hi) / 2
        if tax_old(G, mid) > tn:
            lo = mid
        else:
            hi = mid
    return hi


be15 = breakeven(1500000)
assert abs(be15 - 543750) < 1
be_rows = ''
for S in (1000000, 1275000, 1500000, 2000000, 2500000, 3000000):
    be_rows += f"| {inr(S)} | {inr(tax_new(S))} | {inr(breakeven(S))} |\n"
for S, Dd_, nw, od in ((1000000, 150000, 0, 75400), (1500000, 450000, 97500, 117000), (2500000, 375000, 319800, 452400),
                       (2500000, 600000, 319800, 382200)):
    assert round(tax_new(S)) == nw and round(tax_old(S, Dd_)) == od

edit('finance/income-tax-india', date=U, allow_featured=True,
     intro=("Resident individuals in India can pay income tax under the default new regime or opt for the old regime with its deductions. "
            "This income tax calculator works out the tax for FY 2026-27 under both, with standard deduction, rebate, surcharge and 4% cess.\n\n"
            "Salaried employees use it to choose a regime before declaring it to their employer, and pensioners and freelancers use it to plan advance tax."),
     phrase='income tax calculator',
     faq_replace=[('Which regime is better for me?', 'Which regime is better for me?',
                   f'Enter your deductions. The old regime wins only when deductions are large. For a salary of ₹15 lakh you need more than about {inr(be15)} of deductions before the old regime costs less.')],
     body_add=f'''## Deductions needed for the old regime to win

The table shows, for salaried income, the old regime deductions at which both regimes cost the same. Claim more than this and the old regime is cheaper.

| Salary | New regime tax | Break-even deductions (old regime) |
|---|---|---|
{be_rows}
For the default salary of {inr(Gt)}, the new regime tax is {inr(Tn)}. The old regime matches it only when deductions reach {inr(be15)}, which means taxable income of {inr(Gt - 50000 - be15)}: 12,500 + 20% × 4,06,250 = 93,750, plus 4% cess = 97,500. Up to {inr(1275000)} the new regime tax is nil, so the old regime can only tie, by bringing taxable income down to ₹5 lakh.

## How the tax is collected during the year

Your employer estimates the yearly tax under the regime you declare and deducts it in equal monthly parts as TDS. In the default case that is about **{inr(Tn / 12)} a month**. Interest, rent and other income are not covered by salary TDS, so declare them to the employer or pay advance tax in instalments to avoid interest for late payment.

## Common mistakes

- **Claiming 80C, 80D or HRA in the new regime.** These are not allowed there. The employer's NPS contribution under section 80CCD(2) and the standard deduction are among the few that are.
- **Reading the ₹12 lakh limit as gross salary.** The rebate applies to taxable income. With the ₹75,000 standard deduction, salary up to ₹12.75 lakh is tax-free.
- **Applying the rebate to special-rate income.** Capital gains taxed at special rates are not covered by the new regime rebate, so tax can be due even below ₹12 lakh.
- **Forgetting the 4% cess.** Slab tax plus surcharge is multiplied by 1.04. Leaving it out understates the bill.
- **Choosing a regime on habit.** Deductions change from year to year, for example when a home loan ends. Rerun the comparison every year before declaring.
''',
     faq_add=[('Can I claim any deduction in the new regime?',
               'Only a few. The ₹75,000 standard deduction for salary and pension, the employer contribution to NPS under section 80CCD(2) and the family pension deduction are allowed. Most others, such as 80C, 80D and HRA, are not.')])

print('done', len(__import__('inplace').DONE))

# ======================================================================= SECTION _expand_c5.py
"""Expand (2026-12-07), section c5: health/body-fat, health/calories-burned, health/bmr,
conversion/miles-to-km, conversion/kg-to-lb, conversion/inches-to-cm (all featured pages).
Rewrites each intro as 2 short paragraphs, adds worked examples, practice notes, computed reference tables,
Common mistakes and FAQs. Every number is computed here from each page's default inputs and equations.
Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-07'
log10 = math.log10


def c(x, d=0):
    return f"{x:,.{d}f}"


def close(a, b, tol=1e-6):
    assert abs(a - b) < tol, (a, b)


# ---------------------------------------------------------------- Body fat (US Navy)
def navy_m(H, N, W):
    return 495 / (1.0324 - 0.19077 * log10(W - N) + 0.15456 * log10(H)) - 450


def navy_f(H, N, W, Hp):
    return 495 / (1.29579 - 0.35004 * log10(W + Hp - N) + 0.221 * log10(H)) - 450


H, N, W, Hp = 178.0, 38.0, 85.0, 95.0
d_wn = W - N
lw, lh = log10(d_wn), log10(H)
den = 1.0324 - 0.19077 * lw + 0.15456 * lh
bf = 495 / den - 450
close(bf, navy_m(H, N, W))
assert round(bf, 1) == 16.4
mass = 80.0
fat = mass * bf / 100
lean = mass - fat
# effect of 1 cm tape error on waist
bf_w1 = navy_m(H, N, W + 1)
bf_n1 = navy_m(H, N + 1, W)
# reference table: waist vs body fat for the default man
wrows = ''.join(f"| {w} cm | {navy_m(H, N, w):.1f}% |\n" for w in range(75, 111, 5))
# women's table: hip vs body fat at 165 cm, neck 33, waist 75
frows = ''.join(f"| {hp} cm | {navy_f(165, 33, 75, hp):.1f}% |\n" for hp in (90, 95, 100, 105, 110))
assert round(navy_f(165, 33, 75, 100), 1) == 29.4
# goal: waist needed for 12% at same neck/height (solve by bisection)
lo_, hi_ = N + 1, W
for _ in range(80):
    mid = (lo_ + hi_) / 2
    if navy_m(H, N, mid) > 12:
        hi_ = mid
    else:
        lo_ = mid
w12 = (lo_ + hi_) / 2

edit('health/body-fat', date=U, allow_featured=True,
     intro=("The US Navy method estimates body fat percentage from a few tape measurements and your height, with no special equipment. "
            "This body fat calculator applies the Navy formulas for men (neck and waist) and women (neck, waist and hips).\n\n"
            "People tracking a diet or training plan use it to follow fat loss that the bathroom scale hides, "
            "and coaches use it as a cheap, repeatable check between more expensive DEXA or caliper tests."),
     phrase='body fat calculator',
     body_add=f'''## Worked example with the default inputs

A man is {H:.0f} cm tall with a {N:.0f} cm neck and an {W:.0f} cm waist measured at the navel.

1. Waist minus neck = {W:.0f} − {N:.0f} = {d_wn:.0f} cm, and log₁₀({d_wn:.0f}) = {lw:.4f}
2. log₁₀(height) = log₁₀({H:.0f}) = {lh:.4f}
3. Denominator = 1.0324 − 0.19077 × {lw:.4f} + 0.15456 × {lh:.4f} = {den:.4f}
4. Body fat = 495 ÷ {den:.4f} − 450 = **{bf:.1f}%**

If he weighs {mass:.0f} kg, his fat mass is {mass:.0f} × {bf / 100:.3f} = **{fat:.1f} kg** and his lean mass is **{lean:.1f} kg**. To reach 12% at the same neck size, the formula needs a waist of about {w12:.1f} cm, roughly {W - w12:.1f} cm less than now.

## How the waist drives the estimate

For the same man (height {H:.0f} cm, neck {N:.0f} cm), only the waist changes:

| Waist at navel | Estimated body fat |
|---|---|
{wrows}
Each extra 5 cm of waist adds roughly 3 to 4 percentage points in this range. That is why the tape position matters so much: measuring 1 cm too loose at the waist moves the result from {bf:.1f}% to {bf_w1:.1f}%, while a neck reading 1 cm too large drops it to {bf_n1:.1f}%.

For women the hip measurement is added to the waist. At 165 cm, neck 33 cm and waist 75 cm:

| Hip | Estimated body fat |
|---|---|
{frows}
## Measuring in practice

Use a flexible, non-stretch tape. Stand relaxed, breathe out normally and do not pull the stomach in. Read the neck just below the Adam's apple with the tape sloping slightly down at the front. Take two or three readings of each site and use the average, and measure at the same time of day each week, ideally before breakfast.

## Common mistakes

- **Sucking in the stomach.** Holding the breath or tensing the abdomen can take 2 to 3 cm off the waist and several points off the result.
- **Measuring the waist at the wrong place.** Men measure at the navel; women at the narrowest point. Measuring men at the trouser line usually reads low.
- **Pulling the tape tight.** The tape should sit flat on the skin without denting it.
- **Expecting accuracy at the extremes.** Very muscular people with thick necks can read too low, and people with a lot of abdominal fat can read too high, because the formula was fitted to service members of typical build.
- **Comparing methods week to week.** Switching between a smart scale, calipers and the tape mixes errors. Track one method over time.
''',
     faq_add=[('Does the Navy method work for very muscular people?',
               'It is less reliable for them. A thick, muscular neck lowers the estimate, so strength athletes can read several points below a DEXA scan. For them the trend over time is more useful than the single number.'),
              ('Why do women need a hip measurement?',
               'Women typically store more fat around the hips and thighs, so waist and neck alone miss much of it. The women\'s formula adds hip to waist before subtracting neck, which captures that lower body fat.')])

# ---------------------------------------------------------------- Calories burned (MET)
met, m, t = 3.5, 70.0, 30.0
kcal = met * 3.5 * m / 200 * t
assert round(kcal) == 129
per_min = met * 3.5 * m / 200
net = (met - 1) * 3.5 * m / 200 * t
# weekly plan: 5 walks of 30 min + 2 runs of 30 min at 8.3
walks = 5 * kcal
runs = 2 * 8.3 * 3.5 * m / 200 * t
week = walks + runs
week_net = 5 * net + 2 * (8.3 - 1) * 3.5 * m / 200 * t
fat_kg = week_net / 7700
# minutes to burn 100 kcal
acts = [('Yoga', 2.5), ('Walking, moderate', 3.5), ('Cricket', 4.8), ('Swimming, moderate', 5.8),
        ('Football / soccer', 7.0), ('Running, 8 km/h', 8.3), ('Running, 10 km/h', 9.8)]
mrows = ''
for name, mt in acts:
    cells = ' | '.join(f"{100 / (mt * 3.5 * w / 200):.0f} min" for w in (55, 70, 85, 100))
    mrows += f"| {name} ({mt:g} MET) | {cells} |\n"
assert round(100 / (3.5 * 3.5 * 70 / 200)) == 23

edit('health/calories-burned', date=U, allow_featured=True,
     intro=("Calories burned during exercise depend on body weight, duration and how hard the activity is, expressed in METs. "
            "This calories burned calculator uses MET values from the Compendium of Physical Activities to estimate energy use for walking, running, cycling, sport and housework.\n\n"
            "People planning weight loss use it to see what a workout adds to their daily budget, and coaches use it to compare sessions of different length and intensity."),
     phrase='calories burned calculator',
     body_add=f'''## Worked example with the default inputs

A {m:.0f} kg person walks at a moderate pace (MET {met}) for {t:.0f} minutes.

1. Calories per minute = {met} × 3.5 × {m:.0f} ÷ 200 = {per_min:.3f} kcal
2. Calories for the walk = {per_min:.3f} × {t:.0f} = **{kcal:.0f} kcal**
3. Net calories above rest = ({met} − 1) × 3.5 × {m:.0f} ÷ 200 × {t:.0f} = **{net:.0f} kcal**

### A week of activity

If the same person walks like this on 5 days and adds two 30-minute runs at 8 km/h (MET 8.3), the week totals {c(walks)} + {c(runs)} = **{c(week)} kcal** gross, or about {c(week_net)} kcal above resting. At roughly 7,700 kcal per kg of body fat, that is about {fat_kg:.2f} kg of fat a week if food intake stays the same. Real results are usually smaller, because people tend to eat a little more and move a little less on other parts of the day.

## Minutes needed to burn 100 kcal

| Activity | 55 kg | 70 kg | 85 kg | 100 kg |
|---|---|---|---|---|
{mrows}
A lighter person needs noticeably longer for the same burn, which is why calorie counts from a friend's app rarely match your own.

## Using the estimate in practice

The MET method suits planning: comparing a 45-minute swim with a 30-minute run, or checking how much a daily walk adds over a month. For tracking, log the activity and duration honestly and use the net figure if you already count your resting needs from the [BMR calculator](/health/bmr/). Intervals, hills and heat raise the true burn; coasting downhill or long rests between sets lower it.

## Common mistakes

- **Adding gross calories on top of TDEE.** Your daily estimate already includes resting energy, so add the net figure, not the gross one, or the exercise is counted twice.
- **Picking a MET that is too high.** A gentle swim or a social game is not the moderate or vigorous entry. If you can hold a conversation easily, choose the lower option.
- **Counting the whole session time.** A 60-minute gym visit with rests may be 25 to 30 minutes of actual lifting.
- **Using clothing or bag weight as body weight.** Enter your body weight; carrying a load is a different activity with its own MET.
- **Eating back every calorie.** Since estimates can be 10 to 20% off, eating back all of them often erases the planned deficit.
''',
     faq_add=[('How long do I need to walk to burn 100 calories?',
               f'At a moderate pace a {m:.0f} kg person burns about {per_min:.1f} kcal a minute, so it takes about {100 / per_min:.0f} minutes. A heavier person needs less time and a lighter person more.'),
              ('Should I use gross or net calories?',
               f'Use net calories (MET minus 1) when your daily budget already includes your resting needs, as a TDEE does. For the default 30-minute walk the gross figure is {kcal:.0f} kcal but the extra energy is about {net:.0f} kcal.')])

# ---------------------------------------------------------------- BMR (Mifflin St Jeor)
s, age, w, h, act = 5, 30, 70.0, 1.75, 1.375
bmr = 10 * w + 625 * h - 5 * age + s
tdee = bmr * act
close(bmr, 1648.75)
assert round(tdee) == 2267
levels = [('Sedentary', 1.2), ('Light', 1.375), ('Moderate', 1.55), ('Active', 1.725), ('Very active', 1.9)]
lrows = ''.join(f"| {n} | {f} | {c(bmr * f)} kcal | {c(bmr * f - 400)} kcal | {c(bmr * f + 250)} kcal |\n" for n, f in levels)
target = tdee - 400
weeks_kg = 7700 / (400 * 7)
bmr10 = 10 * (w - 10) + 625 * h - 5 * age + s
drop = bmr - bmr10
floor_m = 1500

edit('health/bmr', date=U, allow_featured=True,
     intro=("Basal metabolic rate is the energy your body burns at complete rest, and multiplying it by an activity factor estimates your daily calorie needs. "
            "This BMR calculator uses the Mifflin St Jeor equation and shows both BMR and maintenance calories (TDEE).\n\n"
            "People planning to lose, keep or gain weight use it as a starting calorie target, "
            "and dietitians and coaches use it to set intake before adjusting from real weight changes."),
     phrase='BMR calculator',
     body_add=f'''## From BMR to a calorie target

The default person is a 30-year-old man, {w:.0f} kg and {h * 100:.0f} cm, with BMR {c(bmr)} kcal/day. The activity level changes his daily needs much more than any detail of the formula:

| Activity level | Factor | Maintenance (TDEE) | Gentle loss (−400) | Lean gain (+250) |
|---|---|---|---|---|
{lrows}
At the default light activity, a 400 kcal deficit gives a target of about **{c(target)} kcal/day**. With roughly 7,700 kcal in a kilogram of body fat, that deficit takes about {weeks_kg:.1f} weeks per kg, or close to 0.36 kg a week.

### Worked example: BMR after weight loss

If he loses 10 kg and nothing else changes, BMR becomes 10 × {w - 10:.0f} + 6.25 × {h * 100:.0f} − 5 × {age} + 5 = **{c(bmr10)} kcal/day**, {drop:.0f} kcal lower than before, and his light-activity TDEE falls by {drop * act:.0f} kcal. This is why progress slows as weight comes off and the target needs updating every few kilograms.

## How BMR is measured

The equations predict BMR. A measured value comes from indirect calorimetry: you lie still after an overnight fast while a hood or mask records oxygen used and carbon dioxide produced. Some clinics and sports labs offer it. For most people the Mifflin St Jeor estimate plus two or three weeks of weight tracking gives a usable answer without a test.

## Common mistakes

- **Eating at BMR to lose weight.** BMR is energy at total rest. Eating only that much usually means a large deficit once daily movement is added. Start from TDEE minus a modest amount instead.
- **Choosing an activity level for one hard session.** The factor describes a typical week. One gym visit does not make a desk worker moderately active.
- **Never recalculating.** BMR falls as weight drops, as the example above shows. Recheck after every 3 to 5 kg change.
- **Treating the result as exact.** Individual BMR can differ from the prediction by about 10% either way. Use the trend in your weight over several weeks to fine tune.
- **Using it during pregnancy or illness.** These equations are for healthy adults; needs in pregnancy, breastfeeding, growth or illness are different and should come from a professional.
''',
     faq_add=[('Does BMR go down when I lose weight?',
               f'Yes. In the Mifflin St Jeor equation every kilogram lost lowers BMR by 10 kcal a day, so a 10 kg loss lowers it by {drop:.0f} kcal. Recalculate your target after every few kilograms.'),
              ('Should I ever eat below my BMR?',
               'Most adults should not without medical supervision. A modest deficit from TDEE is easier to sustain, protects muscle better and still leads to steady weight loss.')])

# ---------------------------------------------------------------- Miles to km
MI = 1.609344
mi = 10.0
km = mi * MI
m_ = km * 1000
ft = mi * 5280
close(km, 16.09344)
close(ft, 52800)
NM = 1.852
mi_nm = MI / NM
# pace conversion table: min/mile -> min/km
def mmss(x):
    total = round(x * 60)
    return f"{total // 60}:{total % 60:02d}"


paces = [6, 7, 8, 9, 10, 12, 15]
prows = ''.join(f"| {p}:00 per mile | {mmss(p / MI)} per km | {60 / p * MI:.2f} km/h |\n" for p in paces)
# fuel economy mpg -> L/100 km (US and UK gallons)
USG, UKG = 3.785411784, 4.54609
frows = ''.join(f"| {g} mpg | {100 * USG / (g * MI):.1f} | {100 * UKG / (g * MI):.1f} |\n" for g in (20, 25, 30, 40, 50))
approx = mi * 1.6
err_pct = (km - approx) / km * 100

edit('conversion/miles-to-km', date=U, allow_featured=True,
     intro=("Miles are still used on roads in the US and UK, while most of the world measures distance in kilometres, and one statute mile is exactly 1.609344 km. "
            "This miles to km calculator converts both ways and also shows metres and feet.\n\n"
            "Runners use it to read race distances and training plans, drivers to understand road signs and trip lengths abroad, "
            "and students to check textbook problems that mix the two systems."),
     phrase='miles to km calculator',
     body_add=f'''## Worked example with the default input

Convert {mi:.0f} miles:

- Kilometres = {mi:.0f} × 1.609344 = **{km:.5f} km**
- Metres = {km:.5f} × 1,000 = **{c(m_, 2)} m**
- Feet = {mi:.0f} × 5,280 = **{c(ft)} ft**

The quick rule of multiplying by 1.6 gives {approx:.0f} km, only {err_pct:.1f}% short, which is fine for signs but not for course measurement.

## Running pace: per mile to per km

Training plans written in miles give pace per mile. Divide the pace by 1.609344 to get pace per km:

| Pace per mile | Pace per km | Speed |
|---|---|---|
{prows}
## Fuel economy: mpg to litres per 100 km

Fuel economy is not a straight multiplication because the units are inverted. The litres per 100 km figure is 100 × litres per gallon ÷ (mpg × 1.609344):

| Fuel economy | L/100 km (US gallon) | L/100 km (UK gallon) |
|---|---|---|
{frows}
## Common mistakes

- **Using a nautical mile.** At sea and in aviation a mile is 1.852 km, about {mi_nm:.3f} of it per statute mile. Mixing them up gives a 15% error.
- **Rounding to 1.6 over long distances.** On a 500-mile trip the shortcut leaves out about {500 * (MI - 1.6):.1f} km.
- **Converting pace by multiplying.** A pace in minutes per mile gets smaller in minutes per km, so divide by 1.609344, as in the table above.
- **Treating mpg as one unit.** A UK gallon is about 20% larger than a US gallon, so the same mpg number means different fuel use in each country.
''',
     faq_add=[('How do I convert a pace per mile to a pace per km?',
               f'Divide the pace by 1.609344. An 8:00 per mile pace is {mmss(8 / MI)} per km, and a 10:00 per mile pace is {mmss(10 / MI)} per km.'),
              ('Is a nautical mile the same as a mile?',
               f'No. A nautical mile is exactly 1,852 m, while a statute mile is 1,609.344 m. One nautical mile is about {NM / MI:.4f} statute miles.')])

# ---------------------------------------------------------------- Kg to lb
LB = 0.45359237
kg = 70.0
lb = kg / LB
st = lb / 14
oz = lb * 16
assert round(lb, 3) == 154.324
st_whole = int(st)
st_rem = lb - st_whole * 14
shortcut = kg * 2 * 1.1
# gym plates and luggage
items = [('Olympic plate 45 lb', 45, 'lb'), ('Olympic plate 20 kg', 20, 'kg'), ('Plate 25 lb', 25, 'lb'), ('Plate 10 kg', 10, 'kg'),
         ('Checked bag limit 23 kg', 23, 'kg'), ('Checked bag limit 50 lb', 50, 'lb'), ('Cabin bag 7 kg', 7, 'kg'), ('Cabin bag 10 kg', 10, 'kg')]
irows = ''
for name, v, u in items:
    if u == 'kg':
        irows += f"| {name} | {v} kg | {v / LB:.2f} lb |\n"
    else:
        irows += f"| {name} | {v * LB:.2f} kg | {v} lb |\n"
bar_lb = 45 + 2 * 45 * 2       # 45 lb bar + two 45 lb plates per side
bar_kg_equiv = bar_lb * LB
kgbar = 20 + 2 * 20 * 2

edit('conversion/kg-to-lb', date=U, allow_featured=True,
     intro=("Kilograms are the metric unit of mass, while pounds are used in the US and for body weight alongside stone in the UK. One kilogram is about 2.2046 pounds. "
            "This kg to lbs calculator converts both ways and adds stone and ounces.\n\n"
            "Travellers use it to check baggage limits, gym users to match kilogram and pound plates, "
            "and anyone comparing body weight, recipes or shipping weights across countries."),
     phrase='kg to lbs calculator',
     body_add=f'''## Worked example with the default input

Convert {kg:.0f} kg:

- Pounds = {kg:.0f} ÷ 0.45359237 = **{lb:.4f} lb**
- Stone = {lb:.4f} ÷ 14 = **{st:.4f} st**, which is {st_whole} st {st_rem:.1f} lb
- Ounces = {lb:.4f} × 16 = **{c(oz, 1)} oz**

The double-and-add-10% shortcut gives {shortcut:.0f} lb, about {lb - shortcut:.1f} lb under the exact figure.

## Gym plates and baggage limits

| Item | Kilograms | Pounds |
|---|---|---|
{irows}
A 45 lb plate is not quite a 20 kg plate. A bar loaded with two 45 lb plates on each side ({bar_lb} lb with a 45 lb bar) is {bar_kg_equiv:.1f} kg, while the metric version ({kgbar} kg with 20 kg plates) is {kgbar / LB:.1f} lb, so lifts recorded in one gym do not carry over exactly to the other.

## Where each unit is used

Pounds remain standard in the US for body weight, food labels (alongside grams) and freight. The UK uses stone and pounds for body weight but kilograms in shops and medicine. Airlines quote limits in both, and the familiar 23 kg and 50 lb limits are treated as the same allowance even though 23 kg is slightly more.

## Common mistakes

- **Writing stone as a decimal.** 11.02 st is not 11 st 2 lb. Multiply the decimal part by 14 to get pounds.
- **Using 2.2 for large numbers.** On 1,000 kg of cargo the rounded factor is about 4.6 lb short.
- **Confusing mass with force.** In engineering, a pound force (lbf) is a force of about 4.448 N, not a mass. Use the pressure or torque converters for those.
- **Mixing troy and ordinary pounds.** Precious metals use the troy system, where a troy pound is 12 troy ounces, about 373 g.
''',
     faq_add=[('Is a 45 lb plate the same as a 20 kg plate?',
               f'Close but not equal. A 45 lb plate is {45 * LB:.2f} kg and a 20 kg plate is {20 / LB:.2f} lb, so each pound plate is about {(20 / LB - 45) * LB:.2f} kg lighter.'),
              ('How many pounds is a 23 kg baggage allowance?',
               f'23 kg is {23 / LB:.2f} lb. Airlines treat it as the 50 lb limit, but a bag weighed at exactly 50 lb is {50 * LB:.2f} kg.')])

# ---------------------------------------------------------------- Inches to cm
IN = 2.54
inch = 12.0
cm = inch * IN
mm = cm * 10
feet = inch / 12
close(cm, 30.48)
# height example 5 ft 9 in
h_in = 5 * 12 + 9
h_cm = h_in * IN
# 16:9 screens
diag = [24, 32, 43, 55, 65, 75]
k = math.hypot(16, 9)
srows = ''
for d in diag:
    wcm = d * 16 / k * IN
    hcm = d * 9 / k * IN
    srows += f"| {d} in | {d * IN:.1f} cm | {wcm:.1f} cm | {hcm:.1f} cm |\n"
w55 = 55 * 16 / k * IN
h55 = 55 * 9 / k * IN
quick = inch * 2.5

edit('conversion/inches-to-cm', date=U, allow_featured=True,
     intro=("Inches remain common for screens, clothing, tools and pipe sizes, while centimetres are the metric standard, and one inch is exactly 2.54 cm. "
            "This inches to cm calculator converts both ways and also shows millimetres and feet.\n\n"
            "Shoppers use it to check screen and clothing sizes, DIY workers to read imperial drawings and tools, "
            "and students to turn heights and lengths from US sources into metric units."),
     phrase='inches to cm calculator',
     body_add=f'''## Worked example with the default input

Convert {inch:.0f} inches:

- Centimetres = {inch:.0f} × 2.54 = **{cm:.2f} cm**
- Millimetres = {cm:.2f} × 10 = **{mm:.1f} mm**
- Feet = {inch:.0f} ÷ 12 = **{feet:.0f} ft**

### Height in feet and inches

A height of 5 ft 9 in is 5 × 12 + 9 = {h_in} inches, so {h_in} × 2.54 = **{h_cm:.2f} cm**. Always turn the feet into inches first, then convert once.

## Screen sizes in centimetres (16:9)

A screen size is the diagonal. For a 16:9 panel the width is diagonal × 16 ÷ √(16² + 9²) and the height is diagonal × 9 ÷ √(16² + 9²):

| Screen size | Diagonal | Width | Height |
|---|---|---|---|
{srows}
These are the visible picture sizes; the frame adds a little to each.

## Reading imperial drawings and tools

Imperial tape measures are marked in sixteenths of an inch. Convert the whole reading as a decimal, so 3 5/16 in = 3.3125 in = {3.3125 * IN:.2f} cm. Spanners and drill bits in fractional inches have close metric matches but are rarely identical; a 1/2 in spanner is 12.7 mm, between 12 and 13 mm sizes.

## Common mistakes

- **Taking a TV size as its width.** A 55-inch TV is {55 * IN:.1f} cm on the diagonal but only about {w55:.0f} cm wide.
- **Reading nominal pipe sizes as real sizes.** A 1/2 inch steel pipe has an outside diameter of about 21.3 mm, not 12.7 mm. Pipe and lumber sizes are names, not measurements.
- **Using 2.5 as the factor.** It is close for small sizes, but {inch:.0f} in becomes {quick:.0f} cm instead of {cm:.2f} cm, and the gap grows with length.
- **Mixing up the inch and foot marks.** 6' is six feet and 6" is six inches; on a sketch the difference is a factor of 12.
''',
     faq_add=[('What are the width and height of a 55-inch TV in cm?',
               f'For a 16:9 screen the picture is about {w55:.1f} cm wide and {h55:.1f} cm high, on a diagonal of {55 * IN:.1f} cm. The frame adds a little more.'),
              ('How do I convert a height in feet and inches to cm?',
               f'Turn it into inches first (feet × 12 + inches), then multiply by 2.54. For 5 ft 9 in that is {h_in} in, or {h_cm:.2f} cm.')])

print('done', len(__import__('inplace').DONE))

# ======================================================================= SECTION _expand_c6.py
"""Expand (2026-12-07), section c6: conversion/meters-to-feet, conversion/sq-m-to-sq-ft,
conversion/temperature-converter, conversion/fahrenheit-to-celsius, conversion/mm-to-inches.
Rewrites each intro as 2 short paragraphs, adds worked examples, practice notes, computed reference tables,
Common mistakes and FAQs. Every number is computed here from each page's default inputs and equations.
Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-07'
M = chr(0x2212)   # minus sign
FT = 0.3048
IN = 0.0254


def c(x, d=0):
    return f"{x:,.{d}f}"


def ftin(m, d=1):
    """metres -> (feet, inches) with carry after rounding."""
    tot_in = round(m / IN, d)
    f = int(tot_in // 12)
    i = round(tot_in - 12 * f, d)
    if i >= 12:
        f, i = f + 1, round(i - 12, d)
    return f, i


# ======================================================================== Meters to feet
m0 = 1.0
ft0 = m0 / FT
in0 = m0 / IN
yd0 = m0 / (3 * FT)
f0, i0 = ftin(m0, 2)
assert abs(ft0 - 3.28084) < 1e-5 and abs(in0 - 39.3701) < 1e-4 and abs(yd0 - 1.09361) < 1e-5
assert (f0, i0) == (3, 3.37)
two_f, two_i = ftin(2.0, 2)
assert (two_f, two_i) == (6, 6.74)
# carry trap: 1.828 m
trap = 1.828
trap_ft = trap / FT
trap_raw_in = (trap_ft - int(trap_ft)) * 12
assert int(trap_ft) == 5 and round(trap_raw_in, 1) == 12.0
tf, ti = ftin(trap, 1)
assert (tf, ti) == (6, 0.0)
# dividing instead of multiplying
wrong_div = 1.8 / 3.28084
# 3.3 shortcut error
short_err = (3.3 - ft0) / ft0 * 100
assert abs(short_err - 0.584) < 0.01

sports = [('Football goal width (8 yd)', 7.32), ('Cricket pitch, stump to stump (22 yd)', 20.12),
          ('Tennis court length', 23.77), ('Short course swimming pool', 25.0),
          ('Olympic swimming pool', 50.0), ('Sprint race', 100.0), ('Running track lap (lane 1)', 400.0)]
srows = ''
for name, mm in sports:
    f, i = ftin(mm, 1)
    srows += f"| {name} | {c(mm, 2)} m | {c(mm / FT, 2)} ft | {c(f)} ft {i:.1f} in |\n"
assert abs(23.77 / FT - 77.99) < 0.01 and abs(20.12 / FT - 66.01) < 0.01

edit('conversion/meters-to-feet', date=U, allow_featured=True,
     intro=("A metre is a little longer than a yard: it equals 3.28084 feet, because the foot is defined as exactly 0.3048 m. "
            "This meters to feet calculator turns any length in metres into decimal feet, inches, centimetres and yards, and every field converts back.\n\n"
            "People use it to state a height in feet and inches, to read metric room plans in the US or UK, "
            "and to make sense of sports, track and pool distances quoted in metres."),
     phrase='meters to feet calculator',
     body_add=f'''## Worked example: 1 metre

The calculator opens at **1 m**. Because 1 ft = 0.3048 m exactly, every other field is a division:

- Feet: 1 ÷ 0.3048 = **{ft0:.5f} ft**
- Inches: 1 ÷ 0.0254 = **{in0:.4f} in**
- Yards: 1 ÷ 0.9144 = **{yd0:.5f} yd**
- Centimetres: 1 × 100 = **100 cm**

In feet and inches, the 0.28084 ft left over is 0.28084 × 12 = {(ft0 - 3) * 12:.2f} in, so 1 m is **{f0} ft {i0:.2f} in**. Doubling it, 2 m is {two_f} ft {two_i:.2f} in, a common figure for a doorway clearance or a tall person.

## Sports distances in feet

Many metric sports dimensions began life as imperial ones, which is why some of them convert to round numbers of feet.

| Distance | Metres | Feet | Feet and inches |
|---|---|---|---|
{srows}
A tennis court is 78 ft and a cricket pitch is 22 yards (66 ft); the metric figures are rounded versions of those.

## Where metres to feet comes up

- **Height on forms.** US and UK forms often ask for feet and inches, while medical records abroad use metres or centimetres.
- **Ceilings and storeys.** A 2.4 m ceiling is {2.4 / FT:.2f} ft and a 2.7 m ceiling is {2.7 / FT:.2f} ft, close to the 8 ft and 9 ft ceilings common in American houses.
- **Water depth.** Pool and boating signs may show depth in metres; 1.2 m is {1.2 / FT:.2f} ft.

## Common mistakes

- **Dividing by 3.28 instead of multiplying.** 1.8 m ÷ 3.28084 gives {wrong_div:.3f}, which is neither feet nor metres. Metres to feet always gets bigger: 1.8 m is {1.8 / FT:.2f} ft.
- **Reading 3.28 ft as 3 ft 2.8 in.** The decimal is a fraction of a foot, not inches. 0.28 ft is {0.28 * 12:.2f} in, so 3.28 ft is about 3 ft 3.4 in.
- **Not carrying 12 inches.** {trap} m is {trap_ft:.4f} ft, and the leftover {trap_ft - 5:.4f} ft is {trap_raw_in:.2f} in, which rounds to 12.0 in. Write it as {tf} ft {ti:.0f} in, never 5 ft 12 in.
- **Using 3.3 as the factor.** It overstates every length by {short_err:.2f}%, which is half a foot over a 25 m pool.

''',
     faq_add=[('Why is 1 metre not exactly 3.28 feet?',
               f'The foot is fixed at 0.3048 m, so a metre is 1 ÷ 0.3048 = {ft0:.9f} ft. The decimal never ends, so any factor you use is rounded; 3.28084 is accurate to about 1 part in a million.'),
              ('What is 2 metres in feet and inches?',
               f'2 m is {2 / FT:.4f} ft, which is {two_f} ft {two_i:.2f} in.')])


# ======================================================================== Square metres to square feet
SQ = FT * FT                 # 0.09290304 m2
A0 = 100.0
sqft0 = A0 / SQ
sqyd0 = A0 / (0.9144 ** 2)
acre0 = A0 / 4046.8564224
assert abs(sqft0 - 1076.39) < 0.01 and abs(sqyd0 - 119.599) < 0.001 and abs(acre0 - 0.0247105) < 1e-7
k = 1 / SQ
assert abs(k - 10.7639104) < 1e-7
# flooring example
L, W = 4.2, 3.6
room = L * W
room_ft = room / SQ
tiles_raw = room_ft / 4
tiles = math.ceil(tiles_raw * 1.10)
assert abs(room - 15.12) < 1e-9 and abs(room_ft - 162.75) < 0.01 and tiles == 45
# rounding 10.764 to 10
r10 = (10 - k) / k * 100
# 3 x 4 room
r34 = 12 / SQ
rooms = [(3.0, 3.0), (3.0, 4.0), (3.6, 4.2), (4.0, 5.0), (5.0, 6.0), (6.0, 8.0)]
rrows = ''
for a, b in rooms:
    m2 = a * b
    s = m2 / SQ
    rrows += f"| {a:g} × {b:g} m | {m2:g} m² | {c(s, 1)} sq ft | {math.ceil(s / 4 * 1.1)} |\n"

edit('conversion/sq-m-to-sq-ft', date=U, allow_featured=True,
     intro=("A square metre is the area of a square one metre on each side, and it holds 10.764 square feet. "
            "This sq m to sq ft calculator converts square metres into square feet, square yards and acres, and you can type in any box to go the other way.\n\n"
            "Home buyers use it to compare flat sizes between listings, while builders, tilers and interior designers "
            "use it to price flooring, paint and rent quoted per square foot."),
     phrase='sq m to sq ft calculator',
     body_add=f'''## Worked example: 100 m²

The calculator opens at **100 m²**. One square foot is 0.3048 × 0.3048 = 0.09290304 m², so:

- Square feet: 100 ÷ 0.09290304 = **{c(sqft0, 2)} sq ft**
- Square yards: 100 ÷ 0.83612736 = **{sqyd0:.3f} sq yd**
- Acres: 100 ÷ 4,046.856 = **{acre0:.7f} acre**

A 100 m² flat is therefore just under 1,080 sq ft, a typical size for a 2 BHK apartment.

## Worked example: tiling a room

A bedroom measures {L} × {W} m. Its floor is {L} × {W} = {room:.2f} m², which is {room:.2f} × {k:.4f} = **{room_ft:.2f} sq ft**. Tiles of 2 × 2 ft cover 4 sq ft each, so the bare count is {tiles_raw:.2f}. Adding 10% for cuts and breakage gives {tiles_raw * 1.1:.2f}, so buy **{tiles} tiles**.

## Room sizes and 2 × 2 ft tiles

| Room | Area | Area in sq ft | 2 × 2 ft tiles with 10% spare |
|---|---|---|---|
{rrows}
## Common mistakes

- **Rounding 10.764 down to 10.** It looks harmless but understates area by {abs(r10):.1f}%. On a 100 m² flat that is {c(sqft0 - 1000)} sq ft missing from the quote.
- **Converting price the wrong way.** A price per sq ft must be multiplied by 10.764 to get a price per m². Dividing gives a figure more than 100 times too small.
- **Comparing carpet area with super built-up area.** Two listings in different units can both be correct and still differ by a fifth, because one counts walls, lobbies and stairs.
- **Treating square yards as square feet.** One square yard is 9 sq ft. Indian plot sizes in gaj are square yards, so 100 gaj is 900 sq ft, not 100.
''',
     faq_add=[('How many square feet is a 3 m by 4 m room?',
               f'The floor is 12 m², and 12 × 10.7639 = {r34:.2f} sq ft. Always multiply the two sides in metres first, then convert the area once.'),
              ('Is 1 square metre exactly 10.764 square feet?',
               f'Not exactly. Since one square foot is exactly 0.09290304 m², one square metre is {k:.7f} sq ft. Rounding to 10.764 is accurate to better than 1 part in 100,000.')])


# ======================================================================== Temperature converter
C0 = 37.0
F0 = C0 * 9 / 5 + 32
K0 = C0 + 273.15
R0 = F0 + 459.67
assert abs(F0 - 98.6) < 1e-9 and abs(K0 - 310.15) < 1e-9 and abs(R0 - 558.27) < 1e-9
assert abs(R0 - K0 * 1.8) < 1e-9
wrong_order = (C0 + 32) * 1.8
assert abs(wrong_order - 124.2) < 1e-9
ratio = (40 + 273.15) / (20 + 273.15)
ref = [('Liquid nitrogen boils', -195.8), ('Dry ice sublimes', -78.5), ('Water freezes', 0.0),
       ('Standard reference temperature', 25.0), ('Water boils at 1 atm', 100.0),
       ('Tin melts', 231.93), ('Aluminium melts', 660.3), ('Iron melts', 1538.0)]
trows = ''
for name, t in ref:
    f = t * 9 / 5 + 32
    kk = t + 273.15
    trows += f"| {name} | {t:g} | {f:.1f} | {kk:.2f} | {f + 459.67:.2f} |\n"
trows = trows.replace('| -', '| ' + M)
assert abs(-195.8 + 273.15 - 77.35) < 1e-9

edit('conversion/temperature-converter', date=U, allow_featured=True,
     intro=("Celsius, Fahrenheit and Kelvin start from different zero points and use different degree sizes, so converting needs an offset as well as a factor. "
            "This temperature conversion calculator links all three scales: type in any field and the other two update.\n\n"
            "Students use it for science homework, engineers for gas law and heat calculations that need kelvin, "
            "and travellers and cooks for weather forecasts and recipes from another country."),
     phrase='temperature conversion calculator',
     body_add=f'''## Worked example: 37 °C

The calculator opens at **37 °C**, normal body temperature.

1. Multiply by 9/5: 37 × 1.8 = {C0 * 1.8:.1f}.
2. Add 32: {C0 * 1.8:.1f} + 32 = **{F0:.1f} °F**.
3. For kelvin, add 273.15: 37 + 273.15 = **{K0:.2f} K**.

Engineers working in US units sometimes need Rankine, the absolute scale with Fahrenheit sized degrees: {F0:.1f} + 459.67 = **{R0:.2f} °R**, which is also {K0:.2f} × 1.8.

## Why absolute temperature matters

Gas laws, radiation and reaction rates depend on absolute temperature, so a value in °C or °F must be changed to K or °R before it goes into a formula. Warming air from 20 °C to 40 °C doubles the Celsius number, but the absolute temperature rises only from 293.15 K to 313.15 K, a factor of {ratio:.3f}. At constant pressure the gas expands by about {(ratio - 1) * 100:.1f}%, not 100%.

## Temperatures across all four scales

| Reference point | °C | °F | K | °R |
|---|---|---|---|---|
{trows}
Melting and boiling points are at standard atmospheric pressure.

## Common mistakes

- **Adding 32 before multiplying.** (37 + 32) × 1.8 = {wrong_order:.1f}, far from the correct {F0:.1f} °F. Multiply first, then add 32.
- **Writing °K.** Kelvin is an absolute unit and has no degree sign: the reading is 310.15 K.
- **Adding 273 for precise work.** The offset is 273.15. The 0.15 K gap is small for weather but matters in calibration and gas law work.
- **Quoting a percentage change in °C or °F.** A rise from 10 °C to 20 °C is not 100% hotter, because the zero of the Celsius scale is arbitrary. Use kelvin for ratios.
- **Using the full formula for a temperature change.** A rise of 5 K is a rise of 5 °C and of 9 °F; offsets cancel out when you subtract two readings.
''',
     faq_add=[('What is the Rankine scale?',
               'Rankine is an absolute scale whose degree is the same size as a Fahrenheit degree. Zero °R is absolute zero, so °R = °F + 459.67, or K × 1.8. It still appears in some US thermodynamics and HVAC calculations.'),
              ('Why do gas law calculations need kelvin?',
               'The ideal gas law treats volume and pressure as proportional to absolute temperature. Celsius and Fahrenheit put zero at an arbitrary point, so using them would give wrong ratios and even negative volumes.')])


# ======================================================================== Fahrenheit to Celsius
Fd = 98.6
Cd = (Fd - 32) * 5 / 9
Kd = Cd + 273.15
assert abs(Cd - 37) < 1e-9 and abs(Kd - 310.15) < 1e-9
wrong_mult = Fd * 5 / 9 - 32
assert abs(wrong_mult - 22.78) < 0.01
fev = (100.4 - 32) * 5 / 9
hundred = (100 - 32) * 5 / 9
assert abs(fev - 38) < 1e-9
room72 = (72 - 32) * 5 / 9
frows = ''
for f in (0, 20, 40, 60, 80, 100, 120, 350, 400):
    ex = (f - 32) * 5 / 9
    est = (f - 30) / 2
    frows += f"| {f} °F | {ex:.1f} °C | {est:.1f} °C | {est - ex:+.1f} °C |\n"
frows = frows.replace('| -', '| ' + M).replace(' -', ' ' + M)
assert abs((0 - 30) / 2 - (-32 * 5 / 9) - 2.78) < 0.01
steps = ' · '.join(f"{32 + 9 * j} °F = {5 * j} °C" for j in range(0, 9))

edit('conversion/fahrenheit-to-celsius', date=U, allow_featured=True,
     intro=("Fahrenheit puts water's freezing point at 32 degrees and boiling point at 212, while Celsius uses 0 and 100. "
            "This Fahrenheit to Celsius calculator subtracts the 32 degree offset and scales by 5/9 for you, and also shows the reading in kelvin.\n\n"
            "It helps anyone reading an American recipe, a US weather forecast or a Fahrenheit fever thermometer, "
            "and students checking homework answers in either direction."),
     phrase='fahrenheit to celsius calculator',
     body_add=f'''## Worked example: 98.6 °F

The calculator opens at **98.6 °F**, the traditional figure for normal body temperature.

1. Subtract 32: 98.6 {M} 32 = 66.6.
2. Multiply by 5/9: 66.6 × 5 ÷ 9 = **{Cd:.1f} °C**.
3. Add 273.15 for kelvin: **{Kd:.2f} K**.

The 5/9 comes from the size of the degrees. Between freezing and boiling, Fahrenheit counts 212 {M} 32 = 180 degrees and Celsius counts 100, so one Fahrenheit degree is 100/180 = 5/9 of a Celsius degree.

## Exact pairs every 9 °F

Because 9 °F equals 5 °C, these pairs convert exactly and make good anchors for mental arithmetic:

{steps}.

## How good is the quick estimate?

The "subtract 30 and halve" shortcut is handy for weather but drifts away from the exact answer at the extremes.

| Fahrenheit | Exact Celsius | Estimate (°F {M} 30) ÷ 2 | Estimate error |
|---|---|---|---|
{frows}
It is within about 2 °C between 40 °F and 80 °F, but at oven temperatures it is 17 to 20 °C too low, so use the exact formula for cooking.

## Reading a thermometer

Digital fever thermometers often switch between °F and °C with a button, and a reading of 100 °F is only {hundred:.1f} °C. The fever threshold most doctors use is 100.4 °F, which is exactly {fev:.0f} °C. Readings also vary with where they are taken: oral, ear, forehead and armpit readings differ by a few tenths of a degree.

## Common mistakes

- **Multiplying before subtracting 32.** 98.6 × 5/9 {M} 32 = {wrong_mult:.1f}, which would mean dangerous hypothermia. Subtract 32 first, then multiply.
- **Multiplying by 1.8 instead of dividing.** 1.8 is the factor for Celsius to Fahrenheit. Going from °F to °C you divide by 1.8, which is the same as multiplying by 5/9.
- **Trusting the shortcut for ovens.** At 400 °F the estimate gives 185 °C, while the exact answer is 204.4 °C, so food can end up undercooked.
- **Treating 100 °F as a fever.** It is {hundred:.1f} °C, a little above average but below the 38 °C threshold.
''',
     faq_add=[('Why does the formula use 5/9?',
               'Water freezes and boils 180 Fahrenheit degrees apart but only 100 Celsius degrees apart, so each Fahrenheit degree is 100/180 = 5/9 of a Celsius degree. The 32 is subtracted first because the two scales also start at different points.'),
              ('What is 72 °F in Celsius?',
               f'72 °F is ({72} {M} 32) × 5/9 = {room72:.1f} °C, a typical indoor thermostat setting.')])


# ======================================================================== MM to inches
mm0 = 25.0
in_ = mm0 / 25.4
cm0 = mm0 / 10
um0 = mm0 * 1000
assert abs(in_ - 0.984252) < 1e-6 and cm0 == 2.5 and um0 == 25000


def nearest(x, den):
    n = round(x * den)
    g = math.gcd(n, den)
    return n, den, n / den


n32, _, v32 = nearest(in_, 32)
n64, _, v64 = nearest(in_, 64)
assert n32 == 31 and n64 == 63
err64 = (v64 - in_) * 25.4
err1 = (1 - in_) * 25.4
assert abs(err64 - 0.003125) < 1e-6 and abs(err1 - 0.4) < 1e-9


def frac(n, den):
    g = math.gcd(n, den)
    n, den = n // g, den // g
    if n % den == 0:
        return f"{n // den}"
    w, r = divmod(n, den)
    return (f"{w} " if w else '') + f"{r}/{den}"


mrows = ''
for mm in (3, 5, 6, 8, 10, 12, 13, 16, 19, 22, 25):
    x = mm / 25.4
    n, den, v = nearest(x, 64)
    mrows += f"| {mm} mm | {x:.4f} in | {frac(n, den)} in | {(v - x) * 25.4:+.3f} mm |\n"
mrows = mrows.replace(' -', ' ' + M)
tol = 0.05 / 25.4
r25 = (25.4 - 25) / 25.4 * 100
lumber = (round(1.5 * 25.4, 2), round(3.5 * 25.4, 2))
assert lumber == (38.1, 88.9)
f32 = 25.4 / 32

edit('conversion/mm-to-inches', date=U,
     intro=("An inch is defined as exactly 25.4 millimetres, so converting is a single division. "
            "This mm to inches calculator shows the result in decimal inches, centimetres and micrometres, and you can enter inches to get millimetres back.\n\n"
            "Machinists, engineers and woodworkers use it to read metric drawings with imperial tools, "
            "pick the closest drill bit or spanner, and check that a metric part will fit an inch sized hole."),
     phrase='mm to inches calculator',
     body_add=f'''## Worked example: 25 mm to the nearest fraction

The calculator opens at **25 mm**.

- Inches: 25 ÷ 25.4 = **{in_:.6f} in**
- Centimetres: 25 ÷ 10 = **{cm0:g} cm**
- Micrometres: 25 × 1,000 = **{c(um0)} µm**

Tape measures and drill sets use fractions, so the next step is often the nearest fraction. {in_:.6f} × 32 = {in_ * 32:.3f}, which rounds to {n32}/32 in; {in_:.6f} × 64 = {in_ * 64:.3f}, which rounds to **{n64}/64 in** ({v64:.6f} in). That fraction is only {err64 * 1000:.1f} µm larger than 25 mm, while a full inch is {err1:.1f} mm larger.

## Metric sizes to the nearest 1/64 inch

| Metric | Decimal inch | Nearest 1/64 in | Difference |
|---|---|---|---|
{mrows}
A positive difference means the fractional size is larger than the metric one. Differences above about 0.1 mm are enough to make a bolt rattle in a hole or a dowel bind.

## Converting tolerances

Convert the tolerance as well as the size. A bore of 25.00 ± 0.05 mm is {in_:.4f} ± {tol:.4f} in. Rounding the tolerance down to ± 0.001 in would make the drawing about twice as strict as intended, and rounding it up to ± 0.002 in would loosen it slightly.

## Common mistakes

- **Using 25 instead of 25.4.** It makes every inch value {r25:.1f}% too large, which over a 600 mm cabinet is almost 0.4 in.
- **Assuming 25 mm and 1 inch are interchangeable.** A 1 inch shaft will not enter a 25 mm bearing, because it is {err1:.1f} mm larger.
- **Reading a thou as a millimetre.** One thou (mil) is 0.001 in, which is only 0.0254 mm. A 2 mil plastic film is about 0.05 mm thick, not 2 mm.
- **Converting nominal timber sizes.** A 2 × 4 inch stud is actually 1.5 × 3.5 in, or {lumber[0]} × {lumber[1]} mm. Convert the actual size, not the trade name.
''',
     faq_add=[('How do I turn millimetres into a fraction of an inch?',
               f'Divide by 25.4, multiply the decimal by 16, 32 or 64, and round to a whole number. 25 mm is {in_:.4f} in; × 64 = {in_ * 64:.2f}, so the nearest fraction is {n64}/64 in.'),
              ('How many mm is 1/32 inch?',
               f'1/32 in is 25.4 ÷ 32 = {f32:.5f} mm, a little under 0.8 mm. That is the usual resolution of an imperial tape measure.')])

print('done', __import__('inplace').DONE)

# ======================================================================= SECTION _expand_c7.py
"""Expand (2026-12-07), section c7: conversion/sq-ft-to-sq-m, conversion/liters-to-gallons, conversion/cm-to-inches,
conversion/energy-converter, conversion/area-converter (featured).
Rewrites each intro as 2 short paragraphs, adds worked examples, practice notes, computed reference tables,
Common mistakes and FAQs. Every number is computed here from each page's default inputs and exact unit factors.
Run once on the original files."""
import sys, os, math
from fractions import Fraction
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-07'

FT = 0.3048
FT2 = FT ** 2                 # 0.09290304 m2
YD2 = 0.9144 ** 2             # 0.83612736 m2
IN = 0.0254
GAL_US = 3.785411784
GAL_UK = 4.54609
BTU = 1055.05585
THERM = 105505585.0
KCAL = 4184.0
ACRE = 4046.8564224


def c(x, d=0):
    return f"{x:,.{d}f}"


# ---------------------------------------------------------------- Square feet to square metres
A = 1000.0
m2 = A * FT2
yd = A * FT2 / YD2
assert abs(m2 - 92.90304) < 1e-9 and abs(yd - 111.1111) < 1e-3
tile = 0.6 * 0.6
tiles_net = m2 / tile
tiles = math.ceil(tiles_net * 1.10)
assert abs(tiles_net - 258.064) < 1e-3 and tiles == 284
err10 = (m2 - A / 10) / m2 * 100          # dividing by 10 instead of 10.764
assert abs(err10 - (-7.639)) < 0.01
err09 = (m2 - A * 0.09) / m2 * 100        # rounding the factor to 0.09
assert abs(err09 - 3.125) < 0.01
# loading: super built-up 1,000 with 25% loading -> carpet
carpet = A / 1.25
rooms = [(10, 10), (10, 12), (12, 12), (12, 14), (14, 16), (15, 20), (20, 25)]
rrows = ''.join(f"| {a} ft × {b} ft | {a * b:,} sq ft | {a * FT:.2f} m × {b * FT:.2f} m | {a * b * FT2:.2f} m² |\n" for a, b in rooms)
assert abs(12 * 14 * FT2 - 15.61) < 0.005

edit('conversion/sq-ft-to-sq-m', date=U,
     intro=("Property sizes in India, the US and the UK are often quoted in square feet, while building plans, tenders and most international listings use square metres. "
            "This square feet to square meters calculator converts any area between sq ft, m² and square yards using the exact factor of 0.09290304 m² per sq ft.\n\n"
            "Home buyers, architects, flooring installers and families moving abroad use it to compare listings, check drawings and order tiles or carpet in the unit the supplier sells."),
     phrase='square feet to square meters calculator',
     body_add=f'''## Worked example: a {c(A)} sq ft flat

The default input is a flat of {c(A)} sq ft.

1. One foot is exactly 0.3048 m, so one square foot is 0.3048 × 0.3048 = 0.09290304 m².
2. Floor area in square metres = {c(A)} × 0.09290304 = **{m2:.2f} m²**.
3. One square yard is 9 sq ft, so the same flat is {c(A)} ÷ 9 = **{yd:.2f} sq yd**.
4. To tile the whole floor with 600 × 600 mm tiles (0.36 m² each): {m2:.2f} ÷ 0.36 = {tiles_net:.1f} tiles. Adding 10% for cuts and breakage gives {tiles_net * 1.1:.1f}, so order **{tiles} tiles**.

If the {c(A)} sq ft is a super built-up figure with a 25% loading, the carpet area is only {c(A)} ÷ 1.25 = {c(carpet)} sq ft, or {carpet * FT2:.2f} m². Tiles are always ordered for carpet area, never for super built-up area.

## Room sizes in feet and square metres

Rooms are often described by their sides in feet. Converting each side to metres and multiplying gives the same answer as converting the area.

| Room | Area | Sides in metres | Area in m² |
|---|---|---|---|
{rrows}
## Where the conversion is used in practice

Developers in India quote carpet area in square feet on brochures, while RERA registrations and many municipal approvals state the same area in square metres. Flooring, paint coverage and waterproofing products sold internationally are priced per m², so a contractor working from a sq ft plan converts before ordering. Office leases abroad and overseas property portals almost always list m², which makes this conversion the first step when comparing a flat at home with one in Dubai, London or Singapore.

## Common mistakes

- **Dividing by 10.** It is quick but wrong by {abs(err10):.1f}%: {c(A)} sq ft becomes 100 m² instead of {m2:.1f} m².
- **Using 0.3048 for area.** That factor converts feet to metres. For area it has to be squared, which gives 0.0929.
- **Rounding the factor to 0.09.** That understates every area by about {err09:.1f}%, enough to short a tile order on a large floor.
- **Comparing carpet area with super built-up area.** Convert like with like, or the cheaper looking price per m² may simply hide a high loading.
- **Converting a price the wrong way.** A price per sq ft is multiplied by 10.764 to get the price per m², not divided.
''',
     faq_add=[('How many square yards is 1,000 sq ft?',
               f'1,000 sq ft is {yd:.2f} square yards, because one square yard is exactly 9 sq ft. In square metres it is {m2:.2f} m².'),
              ('Why is 1 sq ft 0.0929 m² and not 0.3048 m²?',
               'Because area has two dimensions. A square foot is 0.3048 m on each side, so its area is 0.3048 × 0.3048 = 0.09290304 m².')])


# ---------------------------------------------------------------- Litres to gallons
L = 10.0
us = L / GAL_US
uk = L / GAL_UK
assert abs(us - 2.64172) < 1e-5 and abs(uk - 2.19969) < 1e-5
ratio = GAL_UK / GAL_US
assert abs(ratio - 1.20095) < 1e-5
tank = 1000.0
assert abs(tank / GAL_US - 264.172) < 1e-3
price_l = 1.80
pus = price_l * GAL_US
puk = price_l * GAL_UK
err4 = (4 - GAL_US) / GAL_US * 100
assert abs(err4 - 5.669) < 0.01
prow = ''.join(f"| {p:.2f} | {p * GAL_US:.2f} | {p * GAL_UK:.2f} |\n" for p in [0.80, 1.00, 1.20, 1.50, 1.80, 2.00, 2.50])
DRY = 4.40488377086
assert abs(DRY - 268.8025 * 0.016387064) < 1e-6

edit('conversion/liters-to-gallons', date=U,
     intro=("Litres are the metric unit of liquid volume, while gallons still appear on US fuel pumps, older British documents and many equipment manuals. "
            "This liters to gallons calculator converts litres into US gallons (3.785411784 L) and UK imperial gallons (4.54609 L) side by side, so the two are never mixed.\n\n"
            "Drivers, boat owners, aquarium keepers and travellers use it to compare tank sizes, fuel prices and container volumes quoted in the other system."),
     phrase='liters to gallons calculator',
     body_add=f'''## Worked example: a {L:.0f} litre jerry can

The default input is {L:.0f} litres, the size of a common jerry can.

1. US gallons = {L:.0f} ÷ 3.785411784 = **{us:.4f} US gal**.
2. UK gallons = {L:.0f} ÷ 4.54609 = **{uk:.4f} UK gal**.
3. Check: {us:.4f} ÷ {uk:.4f} = {us / uk:.5f}, which is the size ratio of the two gallons.

So the can holds a little over two and a half US gallons but only about two and a fifth imperial gallons. A 1,000 litre IBC water tank works the same way: {tank / GAL_US:.1f} US gallons or {tank / GAL_UK:.1f} UK gallons.

## Price per litre to price per gallon

Fuel and bulk liquids are priced per litre in most of the world and per gallon in the US. Multiply a price per litre by the litres in a gallon to compare them. At {price_l:.2f} per litre, a US gallon costs {pus:.2f} and an imperial gallon {puk:.2f}.

| Price per litre | Per US gallon | Per UK gallon |
|---|---|---|
{prow}
The currency does not matter; the multiplier is the same for dollars, pounds, euros or rupees.

## Where litres and gallons meet

Car and motorcycle manuals sold worldwide list oil and coolant capacities in litres with US quarts or gallons in brackets. Aquarium sizes are sold in US gallons even in many metric countries, so a "20 gallon" tank holds about {20 * GAL_US:.1f} L. Marine fuel tanks, garden sprayers and paint tins imported from the US are labelled in gallons, while the pump or the shop in Europe or India sells by the litre.

## Common mistakes

- **Treating a gallon as 4 litres.** That overstates a US gallon by {err4:.1f}% and understates an imperial gallon by about {(GAL_UK - 4) / GAL_UK * 100:.0f}%.
- **Using the US gallon for British figures.** Older UK fuel and tank data use the imperial gallon, which is {ratio:.4f} times larger.
- **Multiplying instead of dividing.** Litres to gallons divides by 3.785 or 4.546; multiplying gives a figure about 14 to 21 times too large.
- **Forgetting the US dry gallon.** It is {DRY:.3f} L and applies only to dry goods such as grain, never to fuel or water.
- **Comparing prices without converting.** A price per gallon always looks about four times higher than a price per litre for the same fuel.
''',
     faq_add=[('How do I convert a price per litre to a price per gallon?',
               f'Multiply the price per litre by 3.785411784 for a US gallon or by 4.54609 for a UK gallon. At {price_l:.2f} per litre that is {pus:.2f} per US gallon or {puk:.2f} per UK gallon.'),
              ('Is there a US dry gallon?',
               f'Yes. The US dry gallon is {DRY:.3f} L and is used only for dry goods such as grain or produce. Liquids in the US use the 3.785 L liquid gallon.')])


# ---------------------------------------------------------------- CM to inches
cm = 10.0
inch = cm / 2.54
mm = cm * 10
ft = inch / 12
assert abs(inch - 3.937008) < 1e-6 and abs(ft - 0.328084) < 1e-6
fr = Fraction(round(inch * 16), 16)
whole = int(fr)
rem = fr - whole
assert fr == Fraction(63, 16) and whole == 3 and rem == Fraction(15, 16)
fr_err_mm = (float(fr) * 25.4 - mm)
assert abs(fr_err_mm - 0.0125) < 1e-9
err25 = (2.54 - 2.5) / 2.54 * 100
assert abs(err25 - 1.5748) < 1e-3


def frac16(x_in):
    f = Fraction(round(x_in * 16), 16)
    w = int(f)
    r = f - w
    s = (f"{w} " if w else '') + (f"{r.numerator}/{r.denominator}" if r else '')
    return (s.strip() or '0') + ' in', (float(f) * 25.4)


frows = ''
for v in [1, 2, 2.5, 5, 7.5, 12, 15, 20, 25, 30]:
    s, back = frac16(v / 2.54)
    frows += f"| {v:g} cm | {v / 2.54:.4f} in | {s} | {back - v * 10:+.2f} mm |\n".replace('+-', '-')

edit('conversion/cm-to-inches', date=U,
     intro=("Centimetres are the metric unit for short lengths, while inches remain standard in the US and for screens, timber, pipes and clothing. "
            "This cm to inches calculator converts centimetres to decimal inches, millimetres and feet at once, using the exact definition of 2.54 cm per inch.\n\n"
            "Tailors, woodworkers, online shoppers and students use it to read product sizes, mark cuts on an imperial tape and check answers without rounding errors."),
     phrase='cm to inches calculator',
     body_add=f'''## Worked example: {cm:.0f} cm in inches and fractions

The default input is {cm:.0f} cm.

1. Inches = {cm:.0f} ÷ 2.54 = **{inch:.4f} in**.
2. Millimetres = {cm:.0f} × 10 = **{mm:.0f} mm**.
3. Feet = {inch:.4f} ÷ 12 = **{ft:.4f} ft**.
4. To mark it on a tape graduated in sixteenths: {inch:.4f} × 16 = {inch * 16:.2f}, which rounds to 63 sixteenths, or **{whole} {rem.numerator}/{rem.denominator} in**.
5. That mark is {float(fr):.4f} in = {float(fr) * 25.4:.4f} mm, only {fr_err_mm:.4f} mm longer than the true {mm:.0f} mm.

## Centimetres to the nearest 1/16 inch

Imperial tapes and rulers are marked in fractions rather than decimals. The table rounds each length to the nearest sixteenth and shows how far the mark is from the true metric length.

| Centimetres | Decimal inches | Nearest 1/16 in | Error |
|---|---|---|---|
{frows}
An error under 1 mm is fine for carpentry and sewing; machining needs the decimal value or a metric rule.

## Reading sizes in practice

Online stores list furniture, luggage and monitors in both units, but the two figures are often rounded separately, so a "60 cm (24 in)" shelf is really {60 / 2.54:.2f} in. Sewing patterns from Europe use centimetres for seam allowances (1.5 cm is about 5/8 in). Woodworkers reading a metric plan with an imperial tape convert each cut to the nearest sixteenth before marking, which keeps the cumulative error small.

## Common mistakes

- **Multiplying by 2.54.** That converts inches to centimetres. For cm to inches, divide.
- **Using 2.5 as a shortcut.** It inflates the inch figure by {err25:.2f}%, so 100 cm comes out as 40 in instead of {100 / 2.54:.2f} in.
- **Reading decimal feet as feet and inches.** 5.6 ft is 5 ft {0.6 * 12:.1f} in, not 5 ft 6 in.
- **Rounding to the nearest 1/4 inch for fine work.** That can be up to about 3 mm off, too much for joinery or framing.
- **Measuring screens across the width.** Screen sizes in inches are diagonals, so a width in cm will not match the advertised size.
''',
     faq_add=[('How do I write a cm length as a fraction of an inch?',
               f'Divide by 2.54, multiply the decimal part by 16 and round to the nearest whole number. {cm:.0f} cm is {inch:.4f} in, and 0.937 × 16 is about 15, so it is {whole} {rem.numerator}/{rem.denominator} in.')])


# ---------------------------------------------------------------- Energy converter
E = 1.0  # kWh
J = E * 3.6e6
kcal = J / KCAL
btu = J / BTU
therm = J / THERM
assert abs(kcal - 860.421) < 1e-3 and abs(btu - 3412.14) < 0.01 and abs(therm - 0.0341214) < 1e-6
kwh_per_therm = THERM / 3.6e6
assert abs(kwh_per_therm - 29.3071) < 1e-4
# heating cost comparison
gas_price, boiler = 1.20, 0.90
el_price, cop = 0.15, 3.0
gas_heat = gas_price / kwh_per_therm / boiler
hp_heat = el_price / cop
res_heat = el_price
assert abs(gas_heat - 0.04550) < 1e-4 and abs(hp_heat - 0.05) < 1e-12
# UK gas meter conversion
vol, cv, vcf = 100.0, 39.5, 1.02264
gkwh = vol * vcf * cv / 3.6
assert abs(gkwh - 1122.06) < 0.01
erows = ''.join(f"| {p:.2f} | {p / 3.6:.4f} | {p * kwh_per_therm:.2f} | {p * 1e6 / (btu):.2f} |\n"
                for p in [0.05, 0.10, 0.15, 0.20, 0.30])

edit('conversion/energy-converter', date=U,
     intro=("Energy appears on electricity bills in kilowatt-hours, on gas bills in therms or cubic metres, on food labels in kilocalories and on heating data sheets in BTU. "
            "This energy conversion calculator converts any value between kWh, Wh, MJ, kJ, J, kcal, BTU and therms in one step.\n\n"
            "Homeowners use it to compare gas and electric heating costs, engineers to check heat loads, and nutrition students to move between kcal and kJ on food labels."),
     phrase='energy conversion calculator',
     body_add=f'''## Worked example: one kilowatt-hour in every unit

The default input is {E:.0f} kWh.

1. Joules = 1 × 1,000 W × 3,600 s = **{c(J)} J**, which is {J / 1e6:.1f} MJ or {c(J / 1000)} kJ.
2. Kilocalories = {c(J)} ÷ 4,184 = **{kcal:.2f} kcal**.
3. BTU (International Table) = {c(J)} ÷ 1,055.05585 = **{c(btu, 2)} BTU**.
4. Therms = {c(J)} ÷ 105,505,585 = **{therm:.5f} therm**, so one therm is {kwh_per_therm:.4f} kWh.

## Worked example: is gas or electric heating cheaper?

Gas at {gas_price:.2f} per therm burned in a {boiler * 100:.0f}% efficient boiler costs {gas_price:.2f} ÷ {kwh_per_therm:.3f} ÷ {boiler:.2f} = **{gas_heat:.4f} per kWh of heat**. Electricity at {el_price:.2f} per kWh in a heat pump with a seasonal COP of {cop:.0f} costs {el_price:.2f} ÷ {cop:.0f} = **{hp_heat:.4f} per kWh of heat**, while a plain electric heater costs the full {res_heat:.2f}. Converting both fuels to kWh is what makes the comparison possible.

## Energy price conversions

| Price per kWh | Per MJ | Per therm | Per million BTU |
|---|---|---|---|
{erows}
## Gas meters, cubic metres and kWh

Gas meters record volume, not energy. In the UK, suppliers turn cubic metres into kWh with: kWh = m³ × 1.02264 × calorific value ÷ 3.6. The 1.02264 corrects for temperature and pressure, and the calorific value (around 39 to 40 MJ/m³) is printed on the bill. For {vol:.0f} m³ at {cv} MJ/m³ that gives {c(gkwh, 1)} kWh. US meters read in hundreds of cubic feet (CCF), which the utility converts to therms with a similar heat content factor.

## Common mistakes

- **Mixing kW and kWh.** kW is a rate; kWh is the amount used. A 1 kW heater uses 1 kWh only if it runs for an hour.
- **Treating calories and Calories as equal.** A food Calorie is a kilocalorie, 1,000 times a small calorie.
- **Confusing BTU with BTU/h.** Air conditioner ratings in BTU/h are power, not energy.
- **Reading a gas meter as energy.** Cubic metres or CCF must be multiplied by heat content before comparing with electricity.
- **Comparing fuels without efficiency.** A therm of gas in a 90% boiler delivers less useful heat than the conversion alone suggests.
''',
     faq_add=[('How do I convert gas in cubic metres to kWh?',
               f'Multiply the volume by the volume correction factor (1.02264 in the UK) and the calorific value in MJ/m³, then divide by 3.6. {vol:.0f} m³ at {cv} MJ/m³ is about {c(gkwh)} kWh.'),
              ('How many kWh are in a therm?',
               f'One therm is 100,000 BTU, or {kwh_per_therm:.2f} kWh.')])


# ---------------------------------------------------------------- Area converter (featured)
a = 100.0
ft2 = a / FT2
yd2 = a / YD2
ac = a / ACRE
ha = a / 1e4
in2 = a / IN ** 2
assert abs(ft2 - 1076.391) < 1e-3 and abs(yd2 - 119.599) < 1e-3 and abs(ac - 0.0247105) < 1e-7 and abs(in2 - 155000.31) < 0.01
# a field 120 m x 85 m
fw, fl = 120.0, 85.0
fa = fw * fl
assert fa == 10200
fha, fac = fa / 1e4, fa / ACRE
assert abs(fac - 2.5205) < 1e-4
spaces = [('Parking space', 2.5, 5.0), ('Badminton court (doubles)', 13.4, 6.1), ('Tennis court (doubles)', 23.77, 10.97),
          ('Basketball court (FIBA)', 28.0, 15.0), ('Football pitch (105 × 68 m)', 105.0, 68.0)]
srows = ''.join(f"| {n} | {w * h:,.1f} m² | {w * h / FT2:,.0f} sq ft | {w * h / ACRE:.3f} acre |\n" for n, w, h in spaces)
pitch = 105 * 68
assert pitch == 7140

edit('conversion/area-converter', date=U, allow_featured=True,
     intro=("Area is measured in square metres, square feet, acres, hectares and many local land units, depending on the country and the job. "
            "This area conversion calculator converts any value between m², ft², yd², acres, hectares, km², in² and cm² at once.\n\n"
            "Property buyers, surveyors, farmers and builders use it to compare land and floor areas quoted in different units and to check plans, deeds and quotes before money changes hands."),
     phrase='area conversion calculator',
     replace=[('- **Forgetting walls and columns** when comparing carpet area with built-up area in property listings.',
               '- **Forgetting walls and columns** when comparing carpet area with built-up area in property listings.\n'
               '- **Treating a hectare as 2 acres.** It is 2.471 acres, so the shortcut loses almost a fifth of the land.\n'
               '- **Using a local land unit from another region.** A bigha or guntha differs between states, so confirm the local size first.')],
     body_add=f'''## Worked example: {a:.0f} m² in every unit

The default input is {a:.0f} m², a typical two to three bedroom apartment.

1. Square feet = {a:.0f} ÷ 0.09290304 = **{c(ft2, 2)} ft²**.
2. Square yards = {a:.0f} ÷ 0.83612736 = **{yd2:.2f} yd²**.
3. Acres = {a:.0f} ÷ 4,046.8564224 = **{ac:.5f} acre**.
4. Hectares = {a:.0f} ÷ 10,000 = **{ha:.2f} ha**.
5. Square inches = {a:.0f} ÷ 0.00064516 = **{c(in2, 0)} in²**.

## Worked example: a rectangular field

A field measures {fw:.0f} m by {fl:.0f} m. Its area is {fw:.0f} × {fl:.0f} = {c(fa)} m², which is {fha:.2f} ha or {fac:.3f} acres. The quickest route is to multiply the sides in metres first and convert the area once at the end.

## Familiar areas for scale

| Space | Square metres | Square feet | Acres |
|---|---|---|---|
{srows}
A hectare ({c(1e4)} m²) is about {1e4 / pitch:.1f} full size football pitches, and an acre is roughly {ACRE / pitch * 100:.0f}% of one.

## Measuring area in practice

Land deeds and revenue records state area in the unit used by the local registry, often acres, hectares or a traditional unit. Surveyors measure boundaries with a total station or GPS and compute area from the corner coordinates, while map tools give a quick estimate by tracing the outline. For buildings, plans give room dimensions; add rectangles together for an L shaped room rather than measuring the diagonal.
''',
     faq_add=[('How big is a hectare in everyday terms?',
               f'A hectare is a square 100 m on each side, or {c(1e4)} m². That is about {1e4 / pitch:.1f} football pitches of 105 × 68 m, or {1e4 / ACRE:.3f} acres.'),
              ('How many square inches are in a square foot?',
               'Exactly 144, because a square foot is 12 inches by 12 inches.')])

print('done', len(__import__('inplace').DONE))

# ======================================================================= SECTION _expand_c8.py
"""Expand (2026-12-07), section c8: conversion/pressure-converter, conversion/km-to-miles, conversion/torque-converter,
conversion/lbs-to-kg, conversion/length-converter, conversion/kw-to-hp.
Rewrites each intro as 2 short paragraphs, adds worked examples from the default inputs, practice notes,
computed reference tables, Common mistakes and FAQs. Every number is computed here. Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-07'


def c(x, d=0):
    return f"{x:,.{d}f}"


def g(x, sig=6):
    """Significant-figure format with thousands separators."""
    s = f"{x:.{sig}g}"
    if 'e' in s:
        return s
    if '.' in s:
        a, b = s.split('.')
        return f"{int(a):,}.{b}" if a not in ('-0',) else s
    return f"{int(s):,}"


# ================================================================ Pressure converter (default 1 bar)
PA = {'bar': 1e5, 'psi': 6894.757293168361, 'kPa': 1e3, 'MPa': 1e6, 'mbar': 100.0, 'atm': 101325.0,
      'mmHg': 133.322387415, 'inH2O': 249.08891, 'mH2O': 9806.65}
p = 1e5
conv = {k: p / v for k, v in PA.items()}
assert abs(conv['psi'] - 14.50377) < 1e-5 and abs(conv['atm'] - 0.986923) < 1e-6
assert abs(conv['mmHg'] - 750.0616) < 1e-4 and abs(conv['inH2O'] - 401.4631) < 1e-3 and abs(conv['mH2O'] - 10.19716) < 1e-5
# transmitter range example: 0 to 250 mbar DP transmitter in inH2O and the 4-20 mA point at 100 mbar
rng = 250 * 100 / PA['inH2O']
ma = 4 + 16 * 100 / 250
assert abs(rng - 100.366) < 1e-3 and abs(ma - 10.4) < 1e-12
# kgf/cm2 to bar
kgfcm2 = 98066.5 / 1e5
psi_in = PA['psi'] / PA['inH2O']
assert abs(psi_in - 27.68) < 0.01
low = [1, 10, 50, 100, 250, 500, 1000, 2500, 5000]
lrows = ''.join(f"| {c(pa)} Pa | {pa / 100:g} mbar | {pa / PA['inH2O']:.3f} | {pa / 9.80665:.1f} | {pa / PA['mmHg']:.3f} |\n" for pa in low)

edit('conversion/pressure-converter', date=U, allow_featured=True,
     description='Convert pressure between bar, psi, kPa, MPa, atm, mbar, mmHg, inH2O and mH2O for gauges, transmitters, tyres, hydraulics and weather data.',
     intro=("Pressure is force per unit area, but gauges, transmitters and datasheets quote it in bar, psi, kPa, MPa, mmHg or a column of water. "
            "This pressure conversion calculator converts one value into all nine units at once.\n\n"
            "Instrument technicians use it to match a transmitter range to the plant drawing, mechanics check tyre and "
            "hydraulic settings, and engineers read datasheets written in another unit system."),
     phrase='pressure conversion calculator',
     body_add=f'''## Worked example with the default value

The calculator opens at **1 bar**, which is exactly 100,000 Pa. Each other unit is that pascal value divided by the size of the unit in pascals:

| Unit | Size in Pa | 1 bar equals |
|---|---|---|
| psi | {PA['psi']:.4f} | {conv['psi']:.5f} psi |
| kPa | 1,000 | {conv['kPa']:g} kPa |
| MPa | 1,000,000 | {conv['MPa']:g} MPa |
| mbar | 100 | {conv['mbar']:g} mbar |
| atm | 101,325 | {conv['atm']:.6f} atm |
| mmHg | {PA['mmHg']:.4f} | {conv['mmHg']:.2f} mmHg |
| inH₂O (4 °C) | {PA['inH2O']:.3f} | {conv['inH2O']:.2f} inH₂O |
| mH₂O | 9,806.65 | {conv['mH2O']:.4f} mH₂O |

## Using it on a transmitter range

A differential pressure transmitter on a filter is ranged 0 to 250 mbar, but the vendor sheet asks for the span in inches of water. 250 mbar is 25,000 Pa, and 25,000 ÷ {PA['inH2O']:.3f} = **{rng:.2f} inH₂O**, so the span is entered as 0 to {rng:.1f} inH₂O. A reading of 100 mbar on that range sits at 4 + 16 × 100 ÷ 250 = **{ma:.1f} mA** on the loop.

## Low pressure and draft units

Ventilation, burner draft and filter differential pressures are small, so they are quoted in Pa, mbar or water column rather than bar:

| Pascals | mbar | inH₂O | mmH₂O | mmHg |
|---|---|---|---|---|
{lrows}
A clean HVAC filter typically shows 50 to 125 Pa, roughly 0.2 to 0.5 inH₂O, and is usually changed when the drop doubles.

## Common mistakes

- **Mixing gauge and absolute values.** A vacuum gauge reading of {0.8:g} bar absolute is about 0.21 bar below atmosphere, not 0.8 bar of vacuum.
- **Treating kgf/cm² as bar.** Older gauges marked kg/cm² read {kgfcm2:.5f} bar per unit, so copying the number straight across overstates the pressure by about 2%.
- **Confusing mmHg with mmH₂O.** Mercury is about 13.6 times denser than water, so 1 mmHg is about 13.6 mmH₂O.
- **Dropping a factor of 1,000 between bar and mbar.** A 25 mbar draft transmitter entered as 25 bar is a thousand times too large.
- **Ignoring the water reference temperature.** inH₂O at 60 °F or 68 °F differs from the 4 °C value used here by about 0.2%, which matters on custody transfer meters.
''',
     faq_add=[('How do I convert kg/cm² to bar?',
               f'Multiply by {kgfcm2:.5f}. One kilogram-force per square centimetre is 98,066.5 Pa, so 10 kg/cm² is {10 * kgfcm2:.4f} bar.'),
              ('How many inches of water are in 1 psi?',
               f'About {psi_in:.2f} inH₂O at the 4 °C reference, so a 0 to 1 psi draft range is 0 to {psi_in:.1f} inH₂O.')])

# ================================================================ km to miles (default 10 km)
MI = 1.609344
km = 10.0
mi = km / MI
nm = km * 1000 / 1852
assert abs(mi - 6.213712) < 1e-6 and abs(nm - 5.399568) < 1e-6
err06 = (0.6 * km - mi) / mi * 100
err58 = (km * 5 / 8 - mi) / mi * 100
assert abs(err06 + 3.44) < 0.01 and abs(err58 - 0.58) < 0.01
paces = [(4, 0), (4, 30), (5, 0), (5, 30), (6, 0), (6, 30), (7, 0), (8, 0)]
prows = ''
for m_, s_ in paces:
    sk = m_ * 60 + s_
    sm = sk * MI
    t10 = sk * 10
    prows += f"| {m_}:{s_:02d} /km | {int(sm // 60)}:{round(sm % 60):02d} /mi | {int(t10 // 60)}:{t10 % 60:02d} | {3600 / sk:.2f} km/h |\n"
# 5:00/km check
assert abs(300 * MI - 482.8) < 0.1
# road trip: 420 km at 6.5 L/100 km
trip_km = 420
trip_mi = trip_km / MI
mpg_us = 235.214583 / 6.5

edit('conversion/km-to-miles', date=U,
     description='Convert km to miles and miles to km: 1 km = 0.621371 miles. Charts for race distances, running pace, road trips and odometer readings.',
     intro=("A kilometre is 1,000 metres and a mile is exactly 1,609.344 metres, so one kilometre is about 0.621 miles. "
            "This km to miles calculator converts a distance into miles, metres and nautical miles in one step.\n\n"
            "Runners use it to translate race distances and training paces, travellers read road signs and car odometers "
            "abroad, and drivers compare trip distances between maps that use different units."),
     phrase='km to miles calculator',
     body_add=f'''## Worked example with the default value

The calculator opens at **10 km**, the distance of a standard 10K road race.

1. Miles = 10 ÷ 1.609344 = **{mi:.4f} mi**
2. Metres = 10 × 1,000 = **10,000 m**
3. Nautical miles = 10,000 ÷ 1,852 = **{nm:.4f} nmi**

The quick rule of multiplying by 0.6 gives {0.6 * km:g} miles, {abs(err06):.1f}% short. Multiplying by 5/8 gives {km * 5 / 8:g} miles, only {err58:.2f}% over, which is why the Fibonacci trick works so well.

## Running pace: min/km to min/mile

Watches and treadmills may show pace per kilometre or per mile. A pace per mile is the pace per km multiplied by 1.609344:

| Pace per km | Pace per mile | 10K time (min:s) | Speed |
|---|---|---|---|
{prows}
A 5:00 per km runner finishes a 10K in 50 minutes and runs each mile in about 8:03.

## Distances on the road

A 420 km drive is {trip_mi:.0f} miles. If the car uses 6.5 L/100 km, that is about {mpg_us:.1f} US mpg. Road signs in the UK show miles, while most of Europe uses kilometres, so hire car odometers may differ from the map.

## Common mistakes

- **Using 0.6 on long distances.** Over 1,000 km the shortcut loses {1000 * (0.621371 - 0.6):.0f} miles.
- **Mixing up nautical and statute miles.** A nautical mile is 1,852 m, about 15% longer than a land mile.
- **Converting a pace like a distance.** Minutes per km are multiplied by 1.609 to get minutes per mile, not divided.
- **Rounding the half marathon.** It is 21.0975 km (13.1094 mi); entering 21 km understates it by about 98 m.
''',
     faq_add=[('How do I convert a running pace from min/km to min/mile?',
               'Multiply the pace in seconds per km by 1.609344. A 5:00 per km pace is 300 s, and 300 × 1.609344 = 482.8 s, which is 8:03 per mile.'),
              ('Why do GPS watches show a longer distance than the race?',
               'Courses are measured along the shortest legal line, and runners rarely follow it exactly. A 10K often reads 10.1 to 10.2 km on a watch.')])

# ================================================================ Torque converter (default 100 N m)
LBF = 4.4482216152605
FT = 0.3048
NM_LBFT = LBF * FT
T = 100.0
lbft = T / NM_LBFT
lbin = lbft * 12
kgfm = T / 9.80665
knm = T / 1000
assert abs(lbft - 73.7562) < 1e-4 and abs(lbin - 885.0746) < 1e-3 and abs(kgfm - 10.19716) < 1e-5
# torque wrench with extension: set = target * L / (L + E)
L = 0.45
target = 100.0
ext = [0.05, 0.10, 0.15, 0.20, 0.30]
erows = ''.join(f"| {e * 1000:.0f} mm | {target * L / (L + e):.1f} N·m | {target * L / (L + e) / NM_LBFT:.1f} lbf·ft |\n" for e in ext)
set10 = target * L / (L + 0.10)
assert abs(set10 - 81.8) < 0.05
# servo torque: kgf.cm to N.m
servo = 20 * 0.0980665
ozin = 0.0070615518333
assert abs(servo - 1.96133) < 1e-5
# power at rpm
pw = T * 2 * math.pi * 3000 / 60 / 1000
assert abs(pw - 31.42) < 0.01

edit('conversion/torque-converter', date=U,
     description='Convert torque between N·m, kN·m, lbf·ft, lbf·in and kgf·m for bolt specs, torque wrench settings, engines and electric motors.',
     intro=("Torque is a turning force, the product of a force and the lever arm it acts on. "
            "This torque conversion calculator converts newton-metres, pound-force feet, pound-force inches, kilogram-force metres and kilonewton-metres in one go.\n\n"
            "Mechanics use it to set a torque wrench from a manual in another unit, and engineers compare motor, "
            "gearbox and engine torque figures from suppliers in different countries."),
     phrase='torque conversion calculator',
     body_add=f'''## Worked example with the default value

The calculator opens at **100 N·m**. One lbf·ft is {LBF:.4f} N × 0.3048 m = {NM_LBFT:.5f} N·m, so:

1. lbf·ft = 100 ÷ {NM_LBFT:.5f} = **{lbft:.3f} lbf·ft**
2. lbf·in = {lbft:.3f} × 12 = **{lbin:.1f} lbf·in**
3. kgf·m = 100 ÷ 9.80665 = **{kgfm:.3f} kgf·m**
4. kN·m = 100 ÷ 1,000 = **{knm:g} kN·m**

At 3,000 rpm, 100 N·m carries 100 × 2π × 3,000 ÷ 60 = **{pw:.1f} kW** of power.

## Torque wrench with an extension

A crowfoot or extension adds length beyond the wrench's own lever, so the wrench must be set lower than the target. For an extension in line with the handle:

<p class="formula">wrench setting = target × L ÷ (L + E)</p>

For a 100 N·m target with a {L * 1000:.0f} mm wrench (L measured from the handle grip to the square drive):

| Extension E | Wrench setting | Same in lbf·ft |
|---|---|---|
{erows}
If the extension is turned 90° to the handle, the effective length does not change and no correction is needed.

## Units on small motors and servos

Hobby servos are often rated in kgf·cm and small motors in oz·in. A 20 kgf·cm servo delivers 20 × 0.0980665 = {servo:.3f} N·m, and 1 oz·in is {ozin * 1000:.3f} mN·m.

## Common mistakes

- **Reading lbf·in as lbf·ft.** A 25 lbf·in spec set as 25 lbf·ft is twelve times too tight and can strip a small thread.
- **Confusing kgf·cm with kgf·m.** They differ by a factor of 100; servo and motor catalogues mostly use kgf·cm.
- **Forgetting the extension correction.** With a 100 mm extension on a {L * 1000:.0f} mm wrench, a 100 N·m setting delivers about {100 * (L + 0.1) / L:.0f} N·m.
- **Using a click wrench below 20% of its range.** Accuracy usually falls away there; choose a smaller wrench instead.
- **Lubricating threads specified dry.** Oil on a thread rated dry raises the clamping force for the same torque, so follow the manual's condition.
''',
     faq_add=[('How do I convert kgf·cm to N·m for a servo?',
               f'Multiply by 0.0980665. A 20 kgf·cm servo is {servo:.2f} N·m, and a 35 kgf·cm servo is {35 * 0.0980665:.2f} N·m.'),
              ('How do I set a torque wrench when using an extension?',
               f'Multiply the target torque by L ÷ (L + E), where L is the wrench length and E the extension. For 100 N·m with a 450 mm wrench and a 100 mm extension, set {set10:.1f} N·m.')])

# ================================================================ lbs to kg (default 150 lb)
LB = 0.45359237
w = 150.0
kg = w * LB
oz = w * 16
st = w / 14
gr = kg * 1000
assert abs(kg - 68.0388555) < 1e-6 and oz == 2400 and abs(st - 10.7142857) < 1e-6
st_whole = int(st)
st_lb = w - st_whole * 14
assert st_whole == 10 and st_lb == 10
est22 = w / 2.2
est_err = (est22 - kg) / kg * 100
assert abs(est_err - 0.21) < 0.01
# baby birth weights in lb oz
babies = [(5, 8), (6, 0), (6, 8), (7, 0), (7, 8), (8, 0), (8, 8), (9, 0), (9, 8), (10, 0)]
brows = ''.join(f"| {a} lb {b} oz | {a + b / 16:.3f} lb | {(a + b / 16) * LB:.3f} kg | {(a + b / 16) * LB * 1000:,.0f} g |\n" for a, b in babies)
b78 = (7 + 8 / 16) * LB
assert abs(b78 - 3.40194) < 1e-5

edit('conversion/lbs-to-kg', date=U, allow_featured=True,
     description='Convert lbs to kg and kg to lbs: 1 lb = 0.4536 kg. Charts from 1 to 405 lb, pounds and ounces to kg, luggage limits, gym plates and a mental trick.',
     intro=("One pound is defined as exactly 0.45359237 kilograms, so dividing by about 2.2 turns pounds into kilograms. "
            "This lbs to kg calculator also shows the same weight in ounces, stone and grams.\n\n"
            "People use it for body weight readings from US scales, luggage limits set in kilograms, gym plates "
            "sold in either unit, and recipes or shipping labels written in pounds and ounces."),
     phrase='lbs to kg calculator',
     body_add=f'''## Worked example with the default value

The calculator opens at **150 lb**.

1. Kilograms = 150 × 0.45359237 = **{kg:.4f} kg**
2. Ounces = 150 × 16 = **{oz:,.0f} oz**
3. Stone = 150 ÷ 14 = **{st:.4f} st**, which is {st_whole} st {st_lb:.0f} lb
4. Grams = {kg:.4f} × 1,000 = **{gr:,.1f} g**

The divide by 2.2 shortcut gives {est22:.2f} kg, only {est_err:.2f}% high, which is close enough for everyday use but not for a lab balance.

## Pounds and ounces to kilograms

Birth weights, parcels and fish are often given in pounds and ounces. Turn the ounces into a fraction of a pound first (ounces ÷ 16), then multiply by 0.45359237:

| Pounds and ounces | Decimal pounds | Kilograms | Grams |
|---|---|---|---|
{brows}
A baby of 7 lb 8 oz weighs {b78:.2f} kg, not the {7.8 * LB:.2f} kg you get from typing 7.8.

## Where the conversion matters

Airline bag limits are set in kilograms, so a 50 lb US limit is {50 * LB:.1f} kg and a 23 kg limit is {23 / LB:.1f} lb. Hospitals record weight in kilograms because most dosing tables are per kg, so a weight given in pounds is converted before any calculation.

## Common mistakes

- **Typing pounds and ounces as a decimal.** 7 lb 8 oz is 7.5 lb; entering 7.8 adds {(7.8 - 7.5) * LB * 1000:.0f} g.
- **Halving instead of dividing by 2.2.** Halving 150 lb gives 75 kg, {75 - kg:.1f} kg too high.
- **Rounding twice.** Convert from the original pound value, not from a rounded kilogram figure that is then converted back.
- **Mixing up mass and force.** Pound-force (lbf) is a force; on Earth 150 lbf matches the weight of {kg:.1f} kg, but engineering loads should be converted to newtons.
''',
     faq_add=[('How do I convert 7 lb 8 oz to kg?',
               f'Divide the ounces by 16 to get 7.5 lb, then multiply by 0.45359237: 7.5 lb = {b78:.3f} kg, about {b78 * 1000:,.0f} g.'),
              ('How accurate is dividing pounds by 2.2?',
               f'It reads about {est_err:.1f}% high because 1 kg is really 2.20462 lb. For 150 lb the shortcut gives {est22:.2f} kg against an exact {kg:.2f} kg.')])

# ================================================================ Length converter (default 1 m)
m = 1.0
vals = {'ft': m / FT, 'in': m / 0.0254, 'cm': 100.0, 'mm': 1000.0, 'km': 0.001, 'yd': m / 0.9144, 'mi': m / 1609.344}
assert abs(vals['ft'] - 3.280840) < 1e-6 and abs(vals['in'] - 39.370079) < 1e-6 and abs(vals['yd'] - 1.093613) < 1e-6
ft_whole = int(vals['ft'])
in_rem = (vals['ft'] - ft_whole) * 12
assert ft_whole == 3 and abs(in_rem - 3.3701) < 1e-4
fr = [(1, 16), (1, 8), (3, 16), (1, 4), (5, 16), (3, 8), (1, 2), (5, 8), (3, 4), (7, 8), (1, 1)]
frows = ''.join(f"| {a}/{b} in | {a / b:.4f} in | {a / b * 25.4:.3f} mm |\n" if b != 1 else f"| 1 in | 1.0000 in | 25.400 mm |\n" for a, b in fr)
survey = 1200 / 3937
diff_mi = 5280 * (survey - FT) * 1000
assert abs(diff_mi - 3.219) < 0.001
dec = 5.75
assert int(dec) == 5 and (dec - 5) * 12 == 9

edit('conversion/length-converter', date=U, allow_featured=True,
     intro=("Length can be measured in metric units such as millimetres, metres and kilometres or in imperial units such as inches, feet, yards and miles. "
            "This length conversion calculator converts one value into all eight units at once.\n\n"
            "Builders and fabricators use it to move between drawings in different systems, students check homework, "
            "and shoppers compare furniture, fabric and room sizes listed in feet or metres."),
     phrase='length conversion calculator',
     body_add=f'''## Worked example with the default value

The calculator opens at **1 metre**. Because the inch is exactly 0.0254 m, every result is exact or a clean repeating decimal:

| Unit | Calculation | 1 m equals |
|---|---|---|
| Feet | 1 ÷ 0.3048 | {vals['ft']:.5f} ft |
| Inches | 1 ÷ 0.0254 | {vals['in']:.4f} in |
| Centimetres | 1 × 100 | 100 cm |
| Millimetres | 1 × 1,000 | 1,000 mm |
| Kilometres | 1 ÷ 1,000 | 0.001 km |
| Yards | 1 ÷ 0.9144 | {vals['yd']:.5f} yd |
| Miles | 1 ÷ 1,609.344 | {vals['mi']:.9f} mi |

In feet and inches, 1 m is {ft_whole} ft {in_rem:.2f} in: take the whole feet, then multiply the decimal part by 12.

## Fractional inches to millimetres

Tape measures, drill bits and spanners in imperial sizes use fractions of an inch. Each value below is the fraction × 25.4 mm:

| Fraction | Decimal inch | Millimetres |
|---|---|---|
{frows}
A 3/8 in drill is {3 / 8 * 25.4:.3f} mm, so the nearest metric bit is 9.5 mm.

## Common mistakes

- **Reading decimal feet as feet and inches.** 5.75 ft is 5 ft 9 in, not 5 ft 7.5 in.
- **Converting areas with the length factor.** Square metres to square feet uses 3.28084², about 10.764, not 3.28.
- **Using the US survey foot for building work.** It is 1200/3937 m and differs from the international foot by only 2 parts per million, about {diff_mi:.1f} mm per mile; it matters only in older US land surveys.
- **Mixing cm and mm on drawings.** Engineering drawings are normally in millimetres, so a dimension of 250 means 25 cm.
- **Rounding fractions too early.** Rounding 3/16 in to 5 mm instead of {3 / 16 * 25.4:.2f} mm leaves a {(5 - 3 / 16 * 25.4):.2f} mm gap, enough to spoil a press fit.
''',
     faq_add=[('How do I convert decimal feet to feet and inches?',
               'Keep the whole number as feet and multiply the decimal part by 12 for inches. 5.75 ft is 5 ft plus 0.75 × 12 = 9 in, so 5 ft 9 in.'),
              ('What is the US survey foot?',
               'It is a foot of exactly 1200/3937 m used in older US land records. It is about 2 parts per million longer than the international foot of 0.3048 m and was retired for new work at the end of 2022.')])

# ================================================================ kW to HP (default 1 kW)
HP = 745.69987158227022
PS = 735.49875
P = 1000.0
hp = P / HP
ps = P / PS
assert abs(hp - 1.341022) < 1e-6 and abs(ps - 1.359622) < 1e-6
rpm = 1450
ratings = [0.75, 1.5, 2.2, 4, 5.5, 7.5, 11, 15, 22, 37, 55, 75]
trows = ''.join(f"| {k:g} kW | {k * 1000 / HP:.2f} hp | {9549.297 * k / rpm:.1f} N·m | {9549.297 * k / 2900:.1f} N·m |\n" for k in ratings)
t75 = 9549.297 * 7.5 / 1450
assert abs(t75 - 49.39) < 0.01
boiler = 9809.5
inp = 7.5 / 0.9
assert abs(inp - 8.33) < 0.01

edit('conversion/kw-to-hp', date=U,
     description='Convert kW to hp and hp to kW for motors, engines and pumps: 1 kW = 1.341 hp. Chart from 0.37 to 500 kW in mechanical hp and metric PS, plus motor torque.',
     intro=("Kilowatts and horsepower both measure power, the rate of doing work, and 1 kW is about 1.341 mechanical horsepower. "
            "This kW to HP calculator converts kilowatts, mechanical hp, metric PS and watts in both directions.\n\n"
            "Electricians and maintenance engineers use it to match IEC motor ratings to US nameplates, pump buyers "
            "compare catalogues, and car buyers compare engine outputs quoted in kW, hp or PS."),
     phrase='kW to HP calculator',
     body_add=f'''## Worked example with the default value

The calculator opens at **1 kW** (1,000 W). Mechanical horsepower is 550 ft·lbf/s, which is {HP:.3f} W, and metric horsepower (PS) is 75 kgf·m/s, which is {PS:.3f} W:

1. hp = 1,000 ÷ {HP:.3f} = **{hp:.4f} hp**
2. PS = 1,000 ÷ {PS:.3f} = **{ps:.4f} PS**
3. W = 1 × 1,000 = **1,000 W**

So 1 kW is {(ps / hp - 1) * 100:.2f}% more in PS than in hp, which is why European brochures quote slightly larger numbers.

## Motor rating, horsepower and shaft torque

Shaft torque follows from power and speed: T (N·m) = 9,549 × P (kW) ÷ rpm. The table uses 1,450 rpm (4-pole) and 2,900 rpm (2-pole) motors on 50 Hz:

| Rating | Horsepower | Torque at 1,450 rpm | Torque at 2,900 rpm |
|---|---|---|---|
{trows}
A 7.5 kW 4-pole motor delivers about {t75:.1f} N·m, twice the torque of the same rating at 2-pole speed.

## Common mistakes

- **Treating PS as hp.** 100 PS is {100 * PS / HP:.1f} hp, so a car listed at 150 PS is about 148 hp.
- **Comparing shaft output with electrical input.** A 7.5 kW motor at 90% efficiency draws about {inp:.2f} kW from the supply.
- **Using boiler horsepower.** A boiler hp is about {boiler / 1000:.2f} kW of steam output, more than 13 times a mechanical hp.
- **Quoting wheel power as engine power.** Dynamometer wheel figures are typically 10 to 20% below the brake power at the crank.
- **Assuming the hp label is exact.** A motor sold as 10 hp is 7.5 kW, which is {7.5 * 1000 / HP:.2f} hp.
''',
     faq_add=[('How much torque does a 7.5 kW motor produce?',
               f'At a 4-pole speed of 1,450 rpm it gives 9,549 × 7.5 ÷ 1,450 = {t75:.1f} N·m. A 2-pole motor at 2,900 rpm gives about {9549.297 * 7.5 / 2900:.1f} N·m.'),
              ('What is boiler horsepower?',
               f'It is a steam boiler rating of about {boiler:,.1f} W, the heat needed to evaporate 34.5 lb of water per hour at 100 °C. It is not interchangeable with mechanical horsepower.')])

print('done', len(__import__('inplace').DONE))

# ======================================================================= SECTION _expand_c9.py
"""Expand (2026-12-07), section c9: conversion/flow-rate-converter, conversion/speed-converter,
conversion/number-to-million, everyday-life/time-duration, everyday-life/hours-worked.
Rewrites each intro as 2 short paragraphs, adds worked examples from the default inputs, practice notes,
computed reference tables, Common mistakes and FAQs, and replaces old en/em dashes in the text it touches.
Titles are left unchanged. Every number is computed here. Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-07'
EN = chr(0x2013)
EM = chr(0x2014)


def c(x, d=0):
    return f"{x:,.{d}f}"


def indian(n):
    s = str(int(round(n)))
    if len(s) <= 3:
        return s
    head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2:
        parts.insert(0, head[-2:])
        head = head[:-2]
    if head:
        parts.insert(0, head)
    return ','.join(parts) + ',' + tail


def hmm(h):
    m = round(h * 60)
    return f"{m // 60} h {m % 60:02d} min"


# ---------------------------------------------------------------- Flow rate converter
GAL = 3.785411784          # L per US gallon
UKGAL = 4.54609            # L per UK gallon
FT3 = 28.316846592         # L per cubic foot
Q = 10.0                   # m3/h default
lmin = Q * 1000 / 60
ls = Q * 1000 / 3600
gpm = lmin / GAL
ukgpm = lmin / UKGAL
cfm = lmin / FT3
m3s = Q / 3600
assert abs(lmin - 166.6667) < 1e-3 and abs(ls - 2.7778) < 1e-4
assert abs(gpm - 44.029) < 1e-3 and abs(cfm - 5.886) < 1e-3
bpd = Q * 24 / 0.158987294928   # oil barrels per day
# pipe velocity table, internal diameters
ids = [25, 40, 50, 80, 100]
flows = [1, 2, 5, 10, 20, 50]
vrows = ''
for f in flows:
    cells = []
    for d in ids:
        v = f / 3600 / (math.pi * (d / 1000) ** 2 / 4)
        cells.append(f"{v:.2f}")
    vrows += f"| {f} m³/h | " + ' | '.join(cells) + ' |\n'
v50 = Q / 3600 / (math.pi * 0.05 ** 2 / 4)
assert abs(v50 - 1.415) < 0.001
# tank fill time at default
tank = 15.0  # m3
tfill = tank / Q * 60  # minutes
assert tfill == 90

edit('conversion/flow-rate-converter', date=U,
     intro=("Flow rate is quoted in many units: cubic metres per hour, litres per minute, US gallons per minute and cubic feet per minute. "
            "This flow rate conversion calculator turns a value typed in any of six units into all the others at once.\n\n"
            "Process engineers, plumbers and HVAC technicians use it to compare pump curves, flow meter ranges "
            "and datasheets written in different unit systems before they size a pipe or order equipment."),
     phrase='flow rate conversion calculator',
     description='Convert volumetric flow between m³/h, L/min, L/s, US gpm, CFM and m³/s for pumps, pipes and flow meters, with worked examples and tables.',
     replace=[('the others update instantly ' + EM + ' handy for pump curves', 'the others update instantly, which is handy for pump curves'),
              ('design velocities are 1' + EN + '3 m/s for water pipes', 'design velocities are 1 to 3 m/s for water pipes'),
              ('reference conditions ' + EM + ' **Nm³/h**', 'reference conditions, such as **Nm³/h**'),
              ('get kg/h ' + EM + ' use the [mass flow', 'get kg/h, or use the [mass flow')],
     body_add=f'''## Worked example with the default value

The calculator opens with **{Q:.0f} m³/h**, a typical small transfer pump. Every other unit follows from 1 m³ = 1,000 L, 1 h = 60 min = 3,600 s, 1 US gallon = 3.785411784 L and 1 ft³ = 28.316846592 L.

1. L/min = {Q:.0f} × 1,000 ÷ 60 = **{lmin:.2f} L/min**
2. L/s = {Q:.0f} × 1,000 ÷ 3,600 = **{ls:.4f} L/s**
3. US gpm = {lmin:.3f} ÷ 3.785411784 = **{gpm:.2f} gpm**
4. CFM = {lmin:.3f} ÷ 28.316846592 = **{cfm:.3f} ft³/min**
5. m³/s = {Q:.0f} ÷ 3,600 = **{m3s:.6f} m³/s**

The same pump moves {ukgpm:.2f} UK gallons per minute and about {bpd:.0f} oil barrels per day. A {tank:.0f} m³ day tank fed by it fills in {tfill:.0f} minutes, and in a 50 mm bore the water moves at {v50:.2f} m/s.

## Pipe velocity at common flow rates (m/s)

Velocity = flow ÷ bore area. Internal diameters are shown; real pipe bores vary with schedule and material.

| Flow | 25 mm | 40 mm | 50 mm | 80 mm | 100 mm |
|---|---|---|---|---|---|
{vrows}
For clean water, velocities between about 1 and 3 m/s keep friction losses and noise reasonable. Below 0.5 m/s solids can settle; above 3 m/s erosion and water hammer become a concern.

## Reading flow units on real equipment

Pump nameplates in Europe and Asia usually state m³/h, while American pumps give gpm at a stated head. Electromagnetic and ultrasonic flow meters let you choose the display unit, so check the configured unit before comparing readings with a design sheet. Dosing pumps are rated in L/h, and cooling tower and chiller data often use L/s or US gpm per ton. Compressed air is sold in CFM or m³/min, but those figures are usually free air delivery at intake conditions, not the volume inside the pressurised pipe.

## Common mistakes

- **Mixing US and UK gallons.** One UK gallon per minute is {UKGAL / GAL:.3f} US gpm, so a pump quoted at 100 UK gpm delivers about {100 * UKGAL / GAL:.0f} US gpm.
- **Confusing L/s and L/min.** They differ by a factor of 60; {ls:.2f} L/s and {lmin:.0f} L/min are the same flow.
- **Treating Nm³/h or SCFM as actual flow.** Gas volumes at reference conditions shrink when compressed. Correct for pressure and temperature before sizing a pipe.
- **Reading CFM as cubic feet per second.** CFM is per minute; cfs (per second) is 60 times larger and appears in river and dam data.
- **Ignoring the meter's span.** A flow meter is most accurate in the middle of its range, so convert the design flow to the meter's unit and check it sits well inside the span.
''',
     faq_add=[('How many UK gallons per minute is 1 m³/h?',
               f'1 m³/h is {1000 / 60 / UKGAL:.3f} UK (imperial) gallons per minute, compared with {1000 / 60 / GAL:.3f} US gallons per minute.'),
              ('What is the difference between ACFM and SCFM?',
               'ACFM is the actual volume flowing at the pressure and temperature in the pipe. SCFM is that flow corrected to a standard reference condition, so it describes the amount of gas regardless of compression.')])


# ---------------------------------------------------------------- Speed converter
MI = 1609.344
NM = 1852.0
FT = 0.3048
V = 100.0
ms = V / 3.6
mph = V * 1000 / MI
kn = V * 1000 / NM
fts = ms / FT
assert abs(mph - 62.137) < 1e-3 and abs(ms - 27.778) < 1e-3 and abs(kn - 53.996) < 1e-3 and abs(fts - 91.134) < 1e-3
t_km = 3600 / V           # seconds per km
react = ms * 1.5          # metres in 1.5 s reaction time
assert t_km == 36
# Beaufort lower bounds in knots
bft = [(0, 'Calm', 0), (1, 'Light air', 1), (2, 'Light breeze', 4), (3, 'Gentle breeze', 7), (4, 'Moderate breeze', 11),
       (5, 'Fresh breeze', 17), (6, 'Strong breeze', 22), (7, 'Near gale', 28), (8, 'Gale', 34), (9, 'Strong gale', 41),
       (10, 'Storm', 48), (11, 'Violent storm', 56), (12, 'Hurricane force', 64)]
brows = ''
for f, name, k in bft:
    brows += f"| {f} | {name} | {k} | {k * NM / 1000:.0f} | {k * NM / MI:.0f} | {k * NM / 3600:.1f} |\n"

edit('conversion/speed-converter', date=U,
     intro=("Speed is measured in km/h on most roads, m/s in science, mph in the US and UK, and knots at sea and in the air. "
            "This speed conversion calculator switches a value typed in any of those units, or ft/s, into all the others instantly.\n\n"
            "Drivers check foreign speed limits with it, sailors and pilots compare wind and ground speed, "
            "and students convert textbook answers into SI units before using them in physics formulas."),
     phrase='speed conversion calculator',
     description='Convert speed between km/h, mph, m/s, ft/s and knots: 1 km/h = 0.6214 mph. Includes a km/h to mph chart from 10 to 400 km/h and a wind speed table.',
     replace=[('| Cycling | 15' + EN + '25 |', '| Cycling | 15 to 25 |')],
     faq_replace=[('What is 322 km/h in mph?', 'What is 322 km/h in mph?',
                   '200.1 mph, the kind of top speed reached by supercars and MotoGP bikes.')],
     body_add=f'''## Worked example with the default value

The calculator opens at **{V:.0f} km/h**, a common motorway limit. It converts through metres per second, using exact definitions: 1 mile = 1,609.344 m, 1 nautical mile = 1,852 m and 1 ft = 0.3048 m.

1. m/s = {V:.0f} ÷ 3.6 = **{ms:.3f} m/s**
2. mph = {V:.0f} × 1,000 ÷ 1,609.344 = **{mph:.3f} mph**
3. knots = {V:.0f} × 1,000 ÷ 1,852 = **{kn:.3f} kn**
4. ft/s = {ms:.3f} ÷ 0.3048 = **{fts:.2f} ft/s**

The m/s figure is the useful one for safety thinking: at {V:.0f} km/h a car covers {ms:.1f} m every second, so a 1.5 second reaction time uses {react:.1f} m of road before the brakes are even applied, and each kilometre takes {t_km:.0f} seconds.

## Wind speed on the Beaufort scale

Weather services report wind in knots, km/h, mph or m/s depending on the country. The table gives the lower limit of each Beaufort force, converted from knots.

| Force | Description | Knots | km/h | mph | m/s |
|---|---|---|---|---|---|
{brows}
## Which unit is used where

Road signs use km/h almost everywhere, with mph in the United States, the United Kingdom and a few other countries. Aviation and shipping use knots because one nautical mile matches one minute of latitude, which makes chart work simple. Physics and engineering formulas expect m/s, and ft/s still appears in American ballistics, fluid flow and elevator specifications. Lift and escalator speeds are usually quoted in m/s, while conveyor belts often use m/min.

## Common mistakes

- **Treating a knot as a mile per hour.** A knot is {NM / MI:.4f} mph, so a 30 kn boat is doing about {30 * NM / MI:.1f} mph.
- **Multiplying by 3.6 the wrong way.** m/s to km/h is ×3.6; km/h to m/s is ÷3.6. A sprinter at 10 m/s runs 36 km/h, not 2.8.
- **Saying knots per hour.** A knot already means per hour; knots per hour would be an acceleration.
- **Using the 0.6 shortcut for precise work.** 0.6 × 130 km/h gives 78 mph, but the true figure is {130 * 1000 / MI:.1f} mph.
- **Treating Mach 1 as a fixed speed.** The speed of sound depends on air temperature, falling from about 340 m/s at sea level to about 295 m/s at airliner cruise height.
''',
     faq_add=[('How do I convert knots to km/h?',
               f'Multiply by 1.852. A 20 kn wind is {20 * 1.852:.2f} km/h, or {20 * NM / 3600:.2f} m/s.'),
              ('How far do you travel in one second at 100 km/h?',
               f'About {ms:.1f} metres, because 100 km/h divided by 3.6 is {ms:.2f} m/s.')])


# ---------------------------------------------------------------- Number to million
N = 2_500_000
mil, bil, lakh, crore = N / 1e6, N / 1e9, N / 1e5, N / 1e7
assert (mil, lakh, crore) == (2.5, 25.0, 0.25) and abs(bil - 0.0025) < 1e-15
assert indian(N) == '25,00,000'
billions = [0.25, 0.5, 1, 2, 3.5, 5, 10, 25, 50, 100, 500, 1000]
brows2 = ''
for b in billions:
    n = b * 1e9
    cr = n / 1e7
    lc = cr / 1e5
    bs = f"{b:g}"
    brows2 += f"| {bs} billion | {c(n)} | {indian(n)} | {c(cr)} crore | {lc:g} lakh crore |\n"
assert indian(1e9) == '1,00,00,00,000'

edit('conversion/number-to-million', date=U, allow_featured=True,
     intro=("How do you write 2.5 million in numbers? It is 2,500,000, or 25 lakh in the Indian system. "
            "This number to million calculator turns any figure into millions, billions, lakhs and crores in both directions.\n\n"
            "Students, accountants and journalists use it when Indian reports in lakh and crore sit next to global figures "
            "in million and billion, so salaries, budgets and valuations can be compared without miscounting zeros."),
     phrase='number to million calculator',
     description='Convert numbers to millions, billions, lakhs and crores: 2.5 million in numbers is 2,500,000 (25 lakh). Instant two-way converter with tables.',
     replace=[('multiply by 1,000,000 ' + EM + ' move the decimal point six places right.',
               'multiply by 1,000,000, which moves the decimal point six places right.')],
     faq_replace=[('How do you write 23.4 million in numbers?', 'How do you write 23.4 million in numbers?',
                   '23,400,000, because 23.4 × 1,000,000 = 23,400,000. In India that is 2.34 crore (2,34,00,000).')],
     body_add=f'''## Worked example with the default number

The calculator opens with **{c(N)}**. Dividing by each place value gives every field:

1. Millions = {c(N)} ÷ 1,000,000 = **{mil:g} million**
2. Billions = {c(N)} ÷ 1,000,000,000 = **{bil:g} billion**
3. Lakhs = {c(N)} ÷ 1,00,000 = **{lakh:g} lakh**
4. Crores = {c(N)} ÷ 1,00,00,000 = **{crore:g} crore**

Written with Indian commas the same number is **{indian(N)}**: the last three digits stay together and every pair to the left gets its own comma. A property listed at ₹{indian(N)} is therefore a 25 lakh flat, or 2.5 million rupees in an international report.

## Billion to crore

Global company results and national budgets are usually stated in billions, while Indian news gives the same figures in crore or lakh crore.

| Billion | In numbers | Indian format | Crore | Lakh crore |
|---|---|---|---|---|
{brows2}
## Common mistakes

- **Putting Indian commas in an international number.** 25,00,000 and 2,500,000 are the same value, but mixing the two styles in one table makes figures look ten times larger or smaller.
- **Reading lakh crore as lakh.** One lakh crore is 10<sup>12</sup>, a trillion, not 10<sup>5</sup>. Budget headlines use it often.
- **Counting zeros instead of places.** A crore has seven zeros, a million six; dropping one zero turns 4.5 crore into 4.5 million instead of 45 million.
- **Assuming "mn" and "bn" mean the same everywhere.** Most modern sources use the short scale (a billion is 10<sup>9</sup>), but older European texts may mean 10<sup>12</sup>.
- **Converting currency and scale in one step.** Change ₹ to $ at the exchange rate first, then rescale, or the other way round, but do not mix lakh rupees with million dollars.
''',
     faq_add=[('How do you write 1.5 crore in numbers?',
               f'1.5 crore is {indian(1.5e7)} in the Indian format, or {c(1.5e7)} (15 million) in the international format.'),
              ('What is 1 lakh crore in billions?',
               'One lakh crore is 1,000 billion, which is 1 trillion, because 1 lakh crore = 100,000 × 10,000,000 = 1,000,000,000,000.')])


# ---------------------------------------------------------------- Time duration
a, b = 22.5, 6.75
h = (b - a) % 24
m = h * 60
assert h == 8.25 and m == 495
pairs = [(9.0, 17.5), (8.75, 12.25), (13.25, 18.0), (7.5, 19.5), (18.0, 2.0), (23.25, 7.0), (6.0, 14.0), (21.75, 5.5)]


def hhmm(x):
    mins = round(x * 60) % 1440
    return f"{mins // 60:02d}:{mins % 60:02d}"


prow = ''
for s, e in pairs:
    d = (e - s) % 24
    prow += f"| {hhmm(s)} | {hhmm(e)} | {hmm(d)} | {d:.2f} | {round(d * 60)} |\n"
# time zone example: flight 22:30 departure, 06:45 arrival, destination 2.5 h ahead
tz = 2.5
flight = h - tz
assert flight == 5.75
# daylight saving: night of spring forward loses 1 h
dst_fwd = h - 1
dst_back = h + 1
# subtraction-as-decimals error: 17:40 - 9:15 done as 17.40 - 9.15
wrong = 17.40 - 9.15
right = (17 + 40 / 60) - (9 + 15 / 60)
assert abs(right - 8 - 25 / 60) < 1e-12

edit('everyday-life/time-duration', date=U,
     intro=("The time between two clock times decides how long a shift, journey or event lasts, including periods that cross midnight. "
            "This time duration calculator gives the gap between a start and end time in decimal hours and in minutes.\n\n"
            "Shift workers, travellers, parents tracking sleep and anyone filling in a timesheet use it, "
            "because subtracting times by hand across midnight or in base 60 is easy to get wrong."),
     phrase='time duration calculator',
     description='Find the time between two clock times in hours and minutes, even across midnight. Time duration calculator with formula, worked examples and tables.',
     replace=[('- Shift lengths and timesheets ' + EM + ' see the', '- Shift lengths and timesheets: see the')],
     faq_replace=[('What is 8.25 hours in hours and minutes?', 'What is 8.25 hours in hours and minutes?',
                   '8 hours 15 minutes. Multiply the decimal part by 60: 0.25 × 60 = 15.'),
                  ('Can it handle more than 24 hours?', 'Can it handle more than 24 hours?',
                   'No. For longer periods, use the days between dates calculator.')],
     body_add=f'''## Worked example with the default times

The calculator opens with a start of **22:30** and an end of **06:45**, a typical night shift or overnight journey.

1. Convert both clock times to decimal hours: 22:30 = 22 + 30 ÷ 60 = {a} and 06:45 = 6 + 45 ÷ 60 = {b}.
2. Subtract: {b} − {a} = {b - a}. The result is negative, so the end time is on the next day.
3. Add 24 hours (the calculator uses mod 24): {b - a} + 24 = **{h} hours**.
4. Minutes = {h} × 60 = **{m:.0f} minutes**.
5. In hours and minutes: 0.25 × 60 = 15, so the duration is **{hmm(h)}**.

## Common time spans

| Start | End | Duration | Decimal hours | Minutes |
|---|---|---|---|---|
{prow}
## Time zones and daylight saving

The calculator works on one clock. If a flight leaves at 22:30 and lands at 06:45 local time in a city {tz} hours ahead, the time in the air is {h} − {tz} = **{hmm(flight)}**, not {hmm(h)}. Convert both times to the same zone first.

Daylight saving changes do the same thing within one city. On the night clocks go forward, a 22:30 to 06:45 shift lasts only {hmm(dst_fwd)}; on the night they go back it lasts {hmm(dst_back)}. Payroll systems usually record the real elapsed time.

## Common mistakes

- **Subtracting clock times as decimals.** 17:40 minus 9:15 is not {wrong:.2f} hours. Convert minutes first: {right:.4f} hours, or 8 h 25 min.
- **Mixing up 12 AM and 12 PM.** 12 AM is midnight (00:00) and 12 PM is noon. Entering noon as midnight changes a shift by 12 hours.
- **Forgetting the next day.** A negative result means the end falls after midnight; add 24 hours rather than taking the absolute value, which would give 15.75 hours for the default times.
- **Rounding decimal hours too early.** 8 h 10 min is 8.17 hours, not 8.10. Keep the minutes or at least two decimals until the final step.
- **Using it for multi-day spans.** A 30 hour event shows as 6 hours here; use a date calculator for anything longer than a day.
''',
     faq_add=[('How many minutes are between 9:15 and 17:40?',
               f'{round(right * 60)} minutes. That is 8 hours 25 minutes, or {right:.2f} decimal hours.'),
              ('Does the time duration calculator allow for daylight saving time?',
               'No. It measures clock time on a single 24-hour clock. On the night clocks change, subtract or add the hour yourself.')])


# ---------------------------------------------------------------- Hours worked
st, en_, br, rate = 9.0, 17.5, 30.0, 20.0
hw = (en_ - st) % 24 - br / 60
pay = hw * rate
assert hw == 8 and pay == 160
# overtime week: 5 shifts 9:00 to 18:30 with 30 min break
day = (18.5 - 9) % 24 - 0.5
week = day * 5
reg = min(week, 40)
ot = week - reg
gross = reg * rate + ot * rate * 1.5
assert day == 9 and week == 45 and gross == 950
# pay table
hrs = [4, 6, 7.5, 8, 9, 10]
rates = [15, 20, 25, 30]
ptab = ''
for hh in hrs:
    ptab += f"| {hh:g} h | " + ' | '.join(c(hh * r, 2) for r in rates) + ' |\n'
# quarter-hour rounding example: clock in 8:53, out 17:38
cin, cout = 8 + 53 / 60, 17 + 38 / 60
raw = cout - cin - 0.5


def q15(x):
    return round(x * 4) / 4


rounded = q15(cout) - q15(cin) - 0.5
assert abs(raw - (8 + 15 / 60)) < 1e-12 and rounded == 8.25
# decimal entry error: 8:30 typed as 8.30
err_pay = 8.30 * rate
true_pay = 8.5 * rate

hw_rows = []
for s_, e_ in [('9:00', '17:00'), ('9:00', '17:30'), ('8:00', '17:00'), ('7:00', '15:30'), ('10:00', '19:00'), ('22:00', '06:00')]:
    hw_rows.append(('| ' + s_ + EN + e_ + ' |', '| ' + s_ + ' to ' + e_ + ' |'))

edit('everyday-life/hours-worked', date=U, allow_featured=True,
     intro=("A time card adds up the hours between clocking in and clocking out, minus any unpaid breaks. "
            "This hours worked calculator does that for one shift, handles night shifts past midnight and multiplies by your hourly rate.\n\n"
            "Hourly employees use it to check payslips, freelancers to bill clients accurately, and small business owners "
            "to total shifts for payroll and spot overtime before it is missed."),
     phrase='hours worked calculator',
     description='Calculate hours worked from start and end time minus unpaid breaks, plus pay for the shift. Handles night shifts, with overtime and timesheet examples.',
     replace=hw_rows,
     body_add=f'''## Worked example with the default shift

The calculator opens with a shift from **9:00 to 17:30**, a **30 minute** unpaid break and a rate of **20** per hour.

1. Shift length = 17.5 − 9 = 8.5 hours (17:30 is 17 + 30 ÷ 60 = 17.5).
2. Break in hours = 30 ÷ 60 = 0.5.
3. Hours worked = 8.5 − 0.5 = **{hw:g} hours**.
4. Pay = {hw:g} × {rate:g} = **{c(pay, 2)}**.

## Worked example: a week with overtime

Five shifts of 9:00 to 18:30 with a 30 minute break give {day:g} hours a day and {week:g} hours a week. Under a rule that pays 1.5 times the rate above 40 hours a week:

- Regular pay = {reg:g} × {rate:g} = {c(reg * rate, 2)}
- Overtime pay = {ot:g} × {rate:g} × 1.5 = {c(ot * rate * 1.5, 2)}
- **Gross pay = {c(gross, 2)}**, compared with {c(week * rate, 2)} if every hour were paid at the normal rate.

## Pay by hours and rate

| Hours | 15 per hour | 20 per hour | 25 per hour | 30 per hour |
|---|---|---|---|---|
{ptab}
## How clock rounding changes the total

Many time clocks round each punch to the nearest quarter hour. Clocking in at 8:53 and out at 17:38 with a 30 minute break is {hmm(raw)} of real time. Rounded to 9:00 and 17:45, it is still {hmm(rounded)}, because both punches moved by 7 minutes. Rounding is fair only when it works in both directions over time; compare your own records with the payslip now and then.

## Common mistakes

- **Typing 8:30 as 8.30.** Eight and a half hours is 8.5 in decimal. Entering 8.30 pays {c(err_pay, 2)} instead of {c(true_pay, 2)} at a rate of {rate:g}.
- **Deducting paid breaks.** Only unpaid breaks come off. Short rest breaks are paid in many jobs, so check the contract before entering them.
- **Applying daily overtime to a weekly rule.** Some places pay overtime after 8 hours a day, others only after 40 hours a week. The same timesheet can give different pay under each rule.
- **Splitting a night shift by date.** A 22:00 to 06:00 shift is one 8 hour period. Entering it as two separate days often loses the break or double counts it.
- **Forgetting unpaid travel or setup time.** If you must be on site and working before your shift starts, record the real start time, since that time is usually paid.
''',
     faq_add=[('Are breaks counted as hours worked?',
               'Unpaid meal breaks are not. Short paid rest breaks are counted. Enter only the unpaid part in the break box; the rules depend on your contract and local labour law.'),
              ('How do I calculate overtime pay from my hours?',
               f'Find the hours above the overtime threshold and multiply them by the overtime rate. With 45 hours in a week, a 40 hour threshold and 1.5 times a rate of {rate:g}, pay is 40 × {rate:g} + 5 × {rate * 1.5:g} = {c(gross, 0)}.')])

print('done', len(__import__('inplace').DONE))

# ======================================================================= SECTION _expand_c10.py
"""Expand (2026-12-07), section c10: everyday-life/typing-speed, everyday-life/fuel-economy, everyday-life/habit-cost,
everyday-life/grade-needed, everyday-life/days-until.
Rewrites intros as 2 short paragraphs where needed, adds worked examples, practice notes, computed reference tables,
Common mistakes and FAQs. Every number is computed here from each page's default inputs and equations.
Run once on the original files."""
import sys, os, math, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-07'
EM = chr(0x2014)
EN = chr(0x2013)


def c(x, d=0):
    return f"{x:,.{d}f}"


# ---------------------------------------------------------------- Typing speed
ch, er, t = 1250.0, 5.0, 5.0
gross = ch / 5 / t
net = gross - er / t
assert gross == 50 and net == 49
# Same 5 errors on tests of different lengths, same 50 WPM pace
trow = ''
for mins in (1, 2, 3, 5, 10):
    chars = 250 * mins
    g = chars / 5 / mins
    n = g - 5 / mins
    acc = (chars - 5) / chars * 100
    trow += f"| {mins} min | {c(chars)} | {g:.0f} | {n:.1f} | {acc:.2f}% |\n"
assert abs((250 - 5) / 250 * 100 - 98.0) < 1e-9
# corrected errors: backspacing 5 errors costs about 2 keystrokes each plus a pause
fix_chars = 5 * 2
gross_fix = (ch - fix_chars) / 5 / t
assert abs(gross_fix - 49.6) < 1e-9

edit('everyday-life/typing-speed', date=U,
     replace=[('Use all ten fingers, keep your eyes on the screen, and practise accuracy first ' + EM + ' speed follows.',
               'Use all ten fingers, keep your eyes on the screen, and practise accuracy first. Speed follows once the movements are automatic.')],
     body_add=f'''## Same errors, different test lengths

Five uncorrected errors cost very different amounts depending on how long the test runs. At a steady pace of 250 characters per minute (50 gross WPM):

| Test length | Characters | Gross WPM | Net WPM | Accuracy |
|---|---|---|---|---|
{trow}
On a 1 minute test the 5 errors cut the score to 45 WPM, while over 10 minutes the same 5 errors cost only half a word per minute. When comparing your result with a job requirement, check the test length the employer uses as well as whether they quote gross or net WPM.

## Corrected errors still cost time

Fixing a mistake with backspace keeps net WPM clean but uses keystrokes that are not counted as text. If the 5 errors in the default test had been corrected instead, each taking roughly one backspace and one retype, the passage would hold about {c(ch - fix_chars)} counted characters in the same 5 minutes, giving about {gross_fix:.1f} gross WPM and the same {gross_fix:.1f} net WPM. Correcting as you go is usually still the better habit, because uncorrected errors on a real document have to be found and fixed later.
''',
     faq_add=[('Should I correct mistakes during a typing test?',
               f'Usually yes. A corrected error only costs the few keystrokes spent fixing it, while an uncorrected one removes a full word per minute from a short test. In the default 5 minute test, correcting all 5 errors would give about {gross_fix:.1f} net WPM instead of {net:.1f}.'),
              ('Is a 1 minute typing test accurate?',
               'It gives a quick snapshot but tends to read a few WPM higher than a 5 or 10 minute test, because there is no time for fatigue and every error weighs more heavily. For job applications or progress tracking, use the same longer test each time.')])

# ---------------------------------------------------------------- Fuel economy
USG, UKG, MI = 3.785411784, 4.54609, 1.609344
kUS = 100 * USG / MI
kUK = 100 * UKG / MI
assert abs(kUS - 235.2146) < 1e-4 and abs(kUK - 282.4809) < 1e-4
L100 = 7.0
kml = 100 / L100
mus = kUS / L100
muk = kUK / L100
assert abs(kml - 14.2857) < 1e-4 and abs(mus - 33.60) < 0.01 and abs(muk - 40.35) < 0.01
trip = 500
litres = trip * L100 / 100
assert litres == 35
# reference table: fuel needed for common trips
trows = ''
for econ in (4, 5, 6, 7, 8, 10, 12):
    trows += f"| {econ} L/100 km | {kUS / econ:.1f} | {100 * econ / 100:.0f} L | {500 * econ / 100:.0f} L | {15000 * econ / 100:,.0f} L |\n"
# fill-up measurement example
added, dist = 38.4, 520.0
meas = added / dist * 100
assert abs(meas - 7.3846) < 1e-3

edit('everyday-life/fuel-economy', date=U,
     intro=('Fuel economy is quoted as litres per 100 km in most countries, as km per litre in India and as miles per gallon in the US and UK. '
            'This fuel economy calculator converts between L/100 km, km/L, US mpg and UK mpg so any two figures can be compared directly.\n\n'
            'Car buyers use it to compare brochures from different markets, and drivers and fleet managers use it to check '
            'real fill-up results against the official rating.'),
     phrase='fuel economy calculator',
     replace=[('Type a value in **any** field ' + EM + ' L/100 km, km/L, US mpg or UK mpg ' + EM + ' and the others update.',
               'Type a value in **any** field (L/100 km, km/L, US mpg or UK mpg) and the others update.')],
     body_add=f'''## Worked example with the default value

A car rated at **7 L/100 km**:

1. km/L = 100 ÷ 7 = **{kml:.2f} km/L**
2. US mpg = 235.2146 ÷ 7 = **{mus:.2f} mpg**
3. UK mpg = 282.4809 ÷ 7 = **{muk:.2f} mpg**

The two constants come from the unit definitions: 235.2146 is 100 × {USG} L ÷ {MI} km, and 282.4809 is 100 × {UKG} L ÷ {MI} km. A {trip} km trip in this car uses {trip} × 7 ÷ 100 = **{litres:.0f} L** of fuel.

## Working out economy from a fill-up

Suppose the tank was filled, {dist:.0f} km were driven and the next fill took {added} L. Then L/100 km = {added} ÷ {dist:.0f} × 100 = **{meas:.2f} L/100 km**, which is {100 / meas:.2f} km/L or {kUS / meas:.1f} US mpg. That is about {(meas / 7 - 1) * 100:.0f}% more fuel than the 7 L/100 km rating, a typical gap between test figures and mixed real driving.

## Fuel needed by economy and distance

| Economy | US mpg | 100 km | 500 km | 15,000 km a year |
|---|---|---|---|---|
{trows}
Because fuel used scales directly with L/100 km, this table is easier to read than one built on mpg: going from 10 to 8 L/100 km saves 300 L over 15,000 km, whatever the price per litre.

## Common mistakes

- **Mixing US and UK gallons.** A British review quoting 50 mpg means about {kUK / 50:.2f} L/100 km, but a US figure of 50 mpg means {kUS / 50:.2f} L/100 km.
- **Averaging mpg values.** Two legs at 20 and 40 mpg over equal distances average 26.7 mpg, not 30, because the thirsty leg burns more fuel. Average L/100 km instead.
- **Trusting the trip computer alone.** Dashboard figures are often a few percent optimistic. The fill-up method above uses the litres actually paid for.
- **Comparing test cycles.** WLTP, older NEDC, EPA and Indian ARAI ratings use different driving cycles, so a car can show different official numbers in each market.
- **Converting CNG or EV figures with litres.** CNG is sold in kg and electric cars use kWh, so km/kg and kWh/100 km need their own comparison.
''',
     faq_add=[('Is km/L the same as mileage?',
               f'Yes. In India and some other markets "mileage" usually means km per litre. A car that gives {kml:.1f} km/L uses 7 L/100 km.'),
              ('How do I average fuel economy over several tanks?',
               'Add up all the litres and all the kilometres across the tanks, then divide total litres by total distance and multiply by 100. Averaging the per-tank mpg figures gives a misleading result when tanks cover different distances.')])

# ---------------------------------------------------------------- Habit cost
hc, hf = 4.5, 5.0
hy = hc * hf * 52
hm = hy / 12
hd = hy * 10
assert hy == 1170 and hm == 97.5 and hd == 11700
per_week = hc * hf
four_week = per_week * 4
assert four_week == 90
gap = hm - four_week
frows = ''
for f in range(1, 8):
    y = hc * f * 52
    frows += f"| {f} | {y / 12:.2f} | {c(y)} | {c(y * 10)} | {c(hy - y)} |\n"
cut3 = hy - hc * 3 * 52
assert cut3 == 468
# price rise: 4.50 growing 5% a year over 10 years
infl = sum(hy * 1.05 ** k for k in range(10))
assert abs(infl - 14716.4) < 1

edit('everyday-life/habit-cost', date=U,
     description='Habit cost calculator: see what a daily coffee, snack, cigarettes or subscription really costs per month, per year and over ten years.',
     intro=('Small purchases repeated every week turn into large yearly sums. '
            'This habit cost calculator multiplies the price each time by how often you buy it to show the cost per month, per year and over ten years.\n\n'
            'People use it when setting a budget, deciding which habit to cut first or working out how much a change '
            'could put towards savings, debt repayment or an investment plan.'),
     phrase='habit cost calculator',
     body_add=f'''## Worked example step by step

The default habit is a {hc:.2f} coffee bought {hf:.0f} times a week:

1. Weekly cost = {hc:.2f} × {hf:.0f} = **{per_week:.2f}**
2. Yearly cost = {per_week:.2f} × 52 weeks = **{c(hy)}**
3. Monthly cost = {c(hy)} ÷ 12 = **{hm:.2f}**
4. Ten-year cost = {c(hy)} × 10 = **{c(hd)}**

Note that the monthly figure is {hm:.2f}, not 4 × {per_week:.2f} = {four_week:.2f}. A month averages 52 ÷ 12 = 4.33 weeks, and the {gap:.2f} difference adds up to a whole extra month of coffee each year.

## Cost by how often you buy it

For the same {hc:.2f} item:

| Times per week | Per month | Per year | 10 years | Saved per year vs 5 times |
|---|---|---|---|---|
{frows}
Dropping from 5 to 3 coffees a week saves {c(cut3)} a year while keeping the habit on most working days.

## Allowing for price rises

The ten-year total assumes today's price. If the coffee price rises 5% a year, the same habit costs about **{c(infl)}** over the decade, roughly {c(infl - hd)} more than the flat estimate.

## Common mistakes

- **Multiplying the weekly cost by 4 for a month.** That understates every month by about 8%, as the worked example shows.
- **Leaving out extras.** Delivery fees, tips, a pastry with the coffee or parking near the café belong in the cost each time.
- **Entering days per month in the weekly field.** The calculator expects times per week; a daily habit is 7, a working-day habit is 5.
- **Treating the investment figure as guaranteed.** The 8% growth table is illustrative only; actual returns vary and may be taxed.
- **Counting the gross saving when you switch.** Making coffee at home still costs beans and milk, so subtract the home cost to find the true saving.
''',
     faq_add=[('Why is the monthly cost more than four times the weekly cost?',
               f'A year has 52 weeks, which is 4.33 weeks per month on average. At {per_week:.2f} a week the month comes to {hm:.2f}, not {four_week:.2f}.'),
              ('How much do I save by cutting a habit from 5 to 3 times a week?',
               f'At {hc:.2f} each time, the yearly cost falls from {c(hy)} to {c(hc * 3 * 52)}, a saving of {c(cut3)} a year or {c(cut3 * 10)} over ten years.')])

# ---------------------------------------------------------------- Grade needed
cur, w, tg = 78.0, 0.30, 80.0
need = (tg - cur * (1 - w)) / w
assert abs(need - 84.6667) < 1e-3
part = cur * (1 - w)
assert abs(part - 54.6) < 1e-9
wrows = ''
for ww in (0.10, 0.20, 0.25, 0.30, 0.40, 0.50):
    n = (tg - cur * (1 - ww)) / ww
    wrows += f"| {ww * 100:.0f}% | {n:.1f}% |\n"
assert abs((tg - cur * 0.9) / 0.1 - 98) < 1e-9
# two remaining components: project 10% and final 30%, coursework so far 60% weight at 78
done_w, rem_w = 0.60, 0.40
blk = (tg - cur * done_w) / rem_w
assert abs(blk - 83.0) < 1e-9
# if project scores 75, what is needed on final
proj = 75.0
fin = (tg - cur * done_w - proj * 0.10) / 0.30
assert abs(fin - 85.6667) < 1e-3
# course grade from a final score of 70
got = cur * (1 - w) + 70 * w
assert abs(got - 75.6) < 1e-9

edit('everyday-life/grade-needed', date=U,
     intro=('The score you need on a final exam depends on your grade so far, how much the final is worth and the course grade you are aiming for. '
            'This final exam grade calculator rearranges the weighted average to give the exact exam score required.\n\n'
            'Students use it to set a realistic target before revision starts, and tutors and parents use it '
            'to show how much one exam can still change a course result.'),
     phrase='final exam grade calculator',
     faq_replace=[('How is the score needed on the final calculated?', 'How is the score needed on the final calculated?',
                   'Needed = (target minus current grade × (1 minus the final weight)) ÷ final weight, with the weight written as a decimal.'),
                  ('What if the result is above 100%?', 'What if the result is above 100%?',
                   'The target cannot be reached with this final alone. Consider a lower target, or ask whether extra credit or a resit is available.')],
     body_add=f'''## Worked example step by step

With the default current grade of {cur:.0f}%, a final worth {w * 100:.0f}% and a target of {tg:.0f}%:

1. Coursework contribution = {cur:.0f} × (1 minus {w:.2f}) = {cur:.0f} × {1 - w:.2f} = **{part:.1f}** points
2. Points still needed = {tg:.0f} minus {part:.1f} = **{tg - part:.1f}**
3. Score needed = {tg - part:.1f} ÷ {w:.2f} = **{need:.1f}%**

Check: {cur:.0f} × {1 - w:.1f} + {need:.2f} × {w:.1f} = {cur * (1 - w) + need * w:.1f}%. Working the other way, a final score of 70% would give {got:.1f}% for the course.

## How the final's weight changes the target

Same current grade ({cur:.0f}%) and target ({tg:.0f}%), with different exam weights:

| Final exam weight | Score needed |
|---|---|
{wrows}
When the target is above your current grade, a heavier final helps: the gap is spread over more of the course. A light final worth 10% would need {(tg - cur * 0.9) / 0.1:.0f}% to lift the grade by just 2 points.

## Worked example with two components left

Suppose the {cur:.0f}% covers work worth 60% of the course, and a project worth 10% and a final worth 30% remain. Treated as one block worth 40%, you need ({tg:.0f} minus {cur:.0f} × 0.6) ÷ 0.4 = **{blk:.1f}%** on average across both. If the project comes back at {proj:.0f}%, the final then needs ({tg:.0f} minus {cur * done_w:.1f} minus {proj * 0.1:.1f}) ÷ 0.3 = **{fin:.1f}%**.

## Common mistakes

- **Entering the weight of work already done.** The weight box is for the final exam only; the calculator assumes everything else makes up the rest.
- **Using a simple average for the current grade.** If assignments had different weights, the current grade must be weighted the same way, or the result will be off.
- **Forgetting ungraded work.** If some coursework is not yet marked, it belongs in the remaining block, as in the two-component example above.
- **Ignoring rounding rules.** Some schools round 79.5% up to 80% and some do not; check before relying on a borderline result.
- **Mixing letter grades and percentages.** Convert letters to the percentage your syllabus uses before entering them.
''',
     faq_add=[('Why do I need a lower score when the final is worth more?',
               f'If your target is above your current grade, a heavier final spreads the gap over more of the course. With {cur:.0f}% now and a target of {tg:.0f}%, a final worth 50% needs {(tg - cur * 0.5) / 0.5:.0f}%, but one worth 10% needs {(tg - cur * 0.9) / 0.1:.0f}%.'),
              ('How do I handle a project and a final that are both still to come?',
               f'Combine their weights into one block and find the average needed across them, then split it once one result is known. With a 10% project and a 30% final remaining, the default case needs {blk:.0f}% on average.')])

# ---------------------------------------------------------------- Days until
d0 = datetime.date(2026, 12, 7)
d1 = d0 + datetime.timedelta(days=60)
assert d1 == datetime.date(2027, 2, 5) and d0.weekday() == 0


def wd(a, b):
    """Mon to Fri from a (inclusive) to b (exclusive), as on the page."""
    n = 0
    d = a
    while d < b:
        if d.weekday() < 5:
            n += 1
        d += datetime.timedelta(days=1)
    return n


dd = (d1 - d0).days
wks = dd / 7
wdays = wd(d0, d1)
hrs = dd * 24
assert dd == 60 and wdays == 44 and hrs == 1440
# public holidays inside the window (fixed-date ones): 25 Dec 2026 (Fri), 1 Jan 2027 (Fri), 26 Jan 2027 (Tue)
hol = [datetime.date(2026, 12, 25), datetime.date(2027, 1, 1), datetime.date(2027, 1, 26)]
assert all(h.weekday() < 5 for h in hol)
real = wdays - len(hol)


def fmt(d):
    return f"{d.day} {d.strftime('%B %Y')}"


events = [('New Year\'s Day', datetime.date(2027, 1, 1)), ('Valentine\'s Day', datetime.date(2027, 2, 14)),
          ('Start of the Indian financial year', datetime.date(2027, 4, 1)), ('Mid-year (1 July)', datetime.date(2027, 7, 1)),
          ('Independence Day (India)', datetime.date(2027, 8, 15)), ('Christmas Day', datetime.date(2027, 12, 25))]
erows = ''
for name, d in events:
    n = (d - d0).days
    erows += f"| {name} | {fmt(d)} | {n} | {n / 7:.1f} | {wd(d0, d)} |\n"
assert (datetime.date(2027, 12, 25) - d0).days == 383

edit('everyday-life/days-until', date=U,
     description='Days until calculator: count down the days, weeks, working days and hours left until a birthday, holiday, exam, deadline or event.',
     intro=('A countdown tells you how much time is left before a birthday, holiday, exam or launch. '
            'This days until calculator counts the calendar days from today to the event date and also shows weeks, working days and approximate hours.\n\n'
            'Students use it to pace revision, planners and project teams use the working-day figure for deadlines, '
            'and families use it to count down to trips and celebrations.'),
     phrase='days until calculator',
     replace=[('Set the **event date**. The days, weeks, working days and approximate hours remaining are shown. Share the link with friends ' + EM + ' the date is saved in it.',
               'Set the **event date**. The days, weeks, working days and approximate hours remaining are shown. Share the link with friends; the date is saved in it.')],
     faq_replace=[('How many days until my event?', 'How many days until my event?',
                   'Choose the event date and the number of days from today is shown instantly.'),
                  ('Can I share the countdown?', 'Can I share the countdown?',
                   'Yes. Use Share link and the event date is saved in the link.')],
     body_add=f'''## Worked example with fixed dates

The default event is 60 days after today. Taking today as Monday {fmt(d0)}, the event falls on {d1.strftime('%A')} {fmt(d1)}:

1. Days to go = {dd}
2. Weeks to go = {dd} ÷ 7 = **{wks:.1f}** (8 weeks and 4 days)
3. Working days = Monday to Friday from today up to the day before the event = **{wdays}**
4. Hours to go = {dd} × 24 = **{c(hrs)}** (from midnight today)

The working-day count does not remove public holidays. Christmas Day, New Year's Day and Republic Day (26 January) all fall on weekdays in this window, so an office in India closed on those days would have {real} working days left.

## Countdown to fixed dates from {fmt(d0)}

| Event | Date | Days | Weeks | Working days |
|---|---|---|---|---|
{erows}
Moving festivals such as Diwali, Eid or Easter change date every year, so enter the date for the year you need. The table shows the working days before any holidays are taken out.

## Common mistakes

- **Expecting today to count.** The result counts full days from today, so the day before the event shows 1, not 2.
- **Forgetting holidays in the working-day figure.** As the worked example shows, three holidays turn {wdays} working days into {real}.
- **Reading hours as exact.** Hours are counted from midnight; an event at 6 pm tomorrow is 42 hours away at midnight today, not 24.
- **Using last year's festival date.** Lunar and church calendars shift each year, so a reused date can be weeks out.
- **Counting from the wrong time zone.** Someone in another country may be a day ahead or behind near midnight, so share the date rather than the number of days.
''',
     faq_add=[('Why is my working-day count higher than my real working days?',
               f'The calculator counts every Monday to Friday and does not know your public holidays, leave or shift pattern. Subtract those days yourself; in a 60 day countdown from {fmt(d0)}, three weekday holidays reduce {wdays} working days to {real}.'),
              ('Does the countdown handle leap years?',
               'Yes. It uses real calendar dates, so 29 February is counted in leap years such as 2028 and skipped in other years.')])

print('done', len(__import__('inplace').DONE))

# ======================================================================= SECTION _expand_c11.py
"""Expand (2026-12-07), section c11: everyday-life/tv-size, everyday-life/reading-time,
everyday-life/sleep-calculator, everyday-life/tip-calculator, everyday-life/unit-price.
Rewrites each intro as 2 short paragraphs, adds worked examples from the default inputs, practice notes,
computed reference tables, Common mistakes and FAQs. Every number is computed here. Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-07'
IN = 0.0254


def hhmm(h):
    m = round(h * 60) % (24 * 60)
    return f"{m // 60:02d}:{m % 60:02d}"


def mmss(minutes):
    s = round(minutes * 60)
    return f"{s // 60} min {s % 60:02d} s"


# ---------------------------------------------------------------- TV size
d, r = 55.0, 1.7777778
k = math.sqrt(r * r + 1)
w_in, h_in = d * r / k, d / k
vd_m = 1.2 * d * IN
area = w_in * h_in
fov = 2 * math.degrees(math.atan(w_in / (2 * 1.2 * d)))
assert abs(w_in * IN * 100 - 121.8) < 0.05 and abs(h_in * IN * 100 - 68.5) < 0.05
assert abs(vd_m - 1.676) < 0.001 and abs(fov - 40.0) < 0.1 and abs(area - 1292.5) < 1
ratios = [('16:9', 16 / 9), ('21:9', 7 / 3), ('16:10', 1.6), ('4:3', 4 / 3)]
tvrows = ''
for name, rr in ratios:
    kk = math.sqrt(rr * rr + 1)
    ww, hh = d * rr / kk, d / kk
    tvrows += f"| {name} | {ww * IN * 100:.1f} cm | {hh * IN * 100:.1f} cm | {ww * hh * IN * IN * 1e4:,.0f} cm² | {ww * hh / area * 100:.0f}% |\n"
r21 = 7 / 3
pct21 = (d * r21 / math.sqrt(r21 ** 2 + 1)) * (d / math.sqrt(r21 ** 2 + 1)) / area * 100
assert 80 < pct21 < 85
# 4:3 picture on the 16:9 default screen
pill_w = h_in * 4 / 3
pill_pct = pill_w * h_in / area * 100
assert abs(pill_pct - 75.0) < 0.1
# 21:9 diagonal needed to match the 55 inch 16:9 height
k21 = math.sqrt((7 / 3) ** 2 + 1)
d21 = h_in * k21
assert abs(d21 - 68.4) < 0.1

edit('everyday-life/tv-size', date=U,
     intro=("A screen's diagonal and aspect ratio fix its width, height and a sensible seating distance. "
            "This TV size calculator turns a diagonal in inches into the visible width and height and a recommended 4K viewing distance.\n\n"
            "Home buyers use it to check that a set fits a wall, cabinet or alcove before ordering, and installers use it "
            "to plan bracket positions and match screen size to the sofa distance."),
     phrase='TV size calculator',
     body_add=f'''## Worked example: a 55-inch 16:9 TV

With the default inputs (55″, 16:9):

1. √(r² + 1) = √(1.7778² + 1) = {k:.4f}
2. Width = 55 × 1.7778 ÷ {k:.4f} = {w_in:.2f} in = **{w_in * IN * 100:.1f} cm**
3. Height = 55 ÷ {k:.4f} = {h_in:.2f} in = **{h_in * IN * 100:.1f} cm**
4. Viewing distance = 1.2 × 55 in = {1.2 * d:.0f} in = **{vd_m:.2f} m**

The visible picture covers {area:,.0f} square inches. At {vd_m:.2f} m the screen fills a horizontal angle of {fov:.1f}°, which is where the 1.2 factor comes from: it is the distance at which a 16:9 screen spans about 40° of your view, the figure home cinema guides aim for with 4K content.

## Same 55″ diagonal, different aspect ratios

The diagonal alone does not tell you how much picture you get. A wider shape spreads the same diagonal over less area:

| Aspect ratio | Width | Height | Screen area | Area vs 16:9 |
|---|---|---|---|---|
{tvrows}
An old 4:3 programme shown on the default 16:9 screen keeps the full {h_in * IN * 100:.1f} cm height but uses only {pill_w * IN * 100:.1f} cm of width, about {pill_pct:.0f}% of the panel. To match the height of a 55″ 16:9 TV, a 21:9 ultrawide needs a diagonal of about {d21:.0f}″.

## Using the numbers when you shop

Tape the width and height on the wall with masking tape and sit in your usual seat for a few evenings. It shows whether the size feels right far better than a showroom does, because shop floors are large and make every TV look small. For a cabinet, compare its top width with the TV's foot spacing in the spec sheet, not with the screen width: many sets have feet near the outer edges.

## Common mistakes

- **Measuring the frame instead of the picture.** The advertised diagonal is the visible panel. A thin bezel adds 1 to 2 cm on each side, and the stand adds height.
- **Comparing diagonals across shapes.** A 34″ ultrawide monitor is much shorter than a 34″ 16:9 screen, as the table shows.
- **Using the 4K distance for HD sources.** Broadcast HD and DVDs look soft at 1.2 times the diagonal. If most of what you watch is 1080p or lower, sit nearer 1.5 to 2 times.
- **Measuring the sofa distance from the wall.** Measure from your eyes to where the screen will be. A wall bracket can bring the screen 5 to 10 cm forward; a TV on a deep unit can sit 30 cm or more in front of the wall.
- **Mixing units.** Diagonals are sold in inches while room plans are often in centimetres. Use the unit switch rather than converting by hand.
''',
     faq_add=[('Why is the recommended distance 1.2 times the diagonal?',
               f'At 1.2 times the diagonal a 16:9 screen fills about {fov:.0f}° of your horizontal view, the angle commonly recommended for 4K viewing. For a 55-inch TV that is about {vd_m:.2f} m.'),
              ('Is a 21:9 screen bigger than a 16:9 screen with the same diagonal?',
               f'No. At 55 inches a 21:9 screen is wider but much shorter, so it has about {pct21:.0f}% of the area of a 16:9 screen.')],
     min_words=520)

# ---------------------------------------------------------------- Reading time
W, wpm = 1500, 238
t = W / wpm
assert abs(t - 6.3025) < 1e-3
t_talk = W / 130
t_aloud = W / 183
speeds = [('Slow, careful reading', 150), ('Reading aloud', 183), ('Average silent reading', 238),
          ('Fast reading', 350), ('Speaking or presenting', 130)]
rrows = ''.join(f"| {n} | {s} wpm | {mmss(W / s)} | {W / s / 60 * 5:.1f} h |\n" for n, s in speeds)
# five articles of the default length
assert abs(W / 150 - 10.0) < 1e-9
# images, using a 12 s first image decreasing by 1 s to a 3 s floor
imgs = 6
img_s = sum(max(12 - i, 3) for i in range(imgs))
assert img_s == 57
t_img = t + img_s / 60

edit('everyday-life/reading-time', date=U,
     intro=("Reading time is the word count divided by a reading or speaking speed. "
            "This reading time calculator estimates how many minutes a text takes to read silently, read aloud or deliver as a talk.\n\n"
            'Bloggers and publishers use it for the "min read" label on articles, students use it to plan study sessions, '
            "and speakers use it to trim a script to fit a fixed time slot."),
     phrase='reading time calculator',
     body_add=f'''## Worked example with the default inputs

A 1,500-word article at the average silent reading speed of 238 words per minute:

- Time = 1,500 ÷ 238 = **{t:.2f} minutes**, or {mmss(t)}
- Read aloud at 183 wpm it takes {t_aloud:.1f} minutes, and presented at 130 wpm {t_talk:.1f} minutes, almost twice as long as reading it silently.
- If the article carries {imgs} images and you allow 12 seconds for the first, one second less for each next image and at least 3 seconds each, the images add {img_s} s, giving {t_img:.1f} minutes in total.

A site would usually label this a 7 minute read by rounding up, so readers finish a little early rather than late.

## The default 1,500 words at every speed

| Reading style | Speed | Time for 1,500 words | Time for five such articles |
|---|---|---|---|
{rrows}
## How people use reading time estimates

Editors use the estimate to keep newsletters to a fixed length, for example a five-minute read of about 1,200 words. Teachers time reading assignments so a chapter fits a homework slot. Speech writers work the other way: they start from the time allowed and multiply by about 130 words per minute, then cut. Audiobook narrators often run close to 150 to 160 words per minute, so a 1,500-word chapter lasts about ten minutes of audio.

## Common mistakes

- **Counting words that nobody reads in full.** Code blocks, references and tables are scanned, not read word by word. Leave them out of the count or the estimate runs long.
- **Using silent reading speed for a talk.** Speaking is far slower than reading. A 1,500-word script read at 238 wpm sounds rushed; plan on 130 wpm and add time for slides and pauses.
- **Ignoring difficulty.** Technical or legal text can drop to 100 to 150 wpm. Pick the slow option for contracts, exam reading or a language you are still learning.
- **Applying English speeds to other languages.** Word counts differ between languages. German compounds make fewer, longer words, and Chinese or Japanese text is measured in characters, not words.
- **Rounding down for the label.** A 6.3 minute article shown as "6 min read" sets an expectation the reader will miss. Round up.
''',
     faq_add=[('How do I add images to the reading time?',
               f'A common approach allows 12 seconds for the first image and one second less for each next one, down to 3 seconds. Six images add {img_s} seconds, so a 1,500-word article at 238 wpm becomes about {t_img:.1f} minutes.'),
              ('Does reading speed differ in other languages?',
               'Yes. Words per minute only compares fairly within one language, because words are longer in some languages and Chinese and Japanese are counted in characters. Use a speed measured for the language you are reading.')],
     min_words=520)

# ---------------------------------------------------------------- Sleep calculator
bed, cyc, fall = 22.75, 6, 15
wake = bed + fall / 60 + cyc * 1.5
assert hhmm(wake) == '08:00'
wake5 = bed + fall / 60 + 5 * 1.5
assert hhmm(wake5) == '06:30'
# reverse: alarm 06:30, 5 cycles
bed_needed = 6.5 - 5 * 1.5 - fall / 60
assert hhmm(bed_needed) == '22:45'
srows = ''
for f in (5, 15, 30, 45):
    srows += f"| {f} min | " + ' | '.join(hhmm(bed + f / 60 + c * 1.5) for c in (4, 5, 6)) + f" | {(f / 60 + 6 * 1.5):.2f} h |\n"
assert '08:00' in srows

edit('everyday-life/sleep-calculator', date=U, allow_featured=True,
     intro=("Sleep runs in cycles of about 90 minutes, and waking near the end of one usually feels easier than waking from deep sleep. "
            "This sleep calculator adds your time to fall asleep and a whole number of cycles to your bedtime to give a wake-up time.\n\n"
            "Students, shift workers and parents use it to plan an alarm or a bedtime that fits a fixed start time, "
            "and to see how many full cycles a short night really allows."),
     phrase='sleep calculator',
     body_add=f'''## Worked example with the default inputs

Bedtime 22:45, 15 minutes to fall asleep, 6 cycles:

1. Sleep starts at 22:45 + 15 min = 23:00.
2. Six cycles of 90 minutes = 9 hours.
3. Wake-up time = 23:00 + 9 h = **{hhmm(wake)}**.

Choosing 5 cycles instead moves the alarm to {hhmm(wake5)} with 7.5 hours of sleep. Working backwards, someone whose alarm is fixed at 06:30 and who wants 5 cycles needs to be in bed by {hhmm(bed_needed)}.

## Wake-up times from a 22:45 bedtime

How long you take to fall asleep shifts every option by the same amount:

| Time to fall asleep | 4 cycles | 5 cycles | 6 cycles | Time in bed for 6 cycles |
|---|---|---|---|---|
{srows}
If you regularly need 30 minutes or more to drift off, enter that figure rather than the default 15 minutes, or the suggested alarm will land in the middle of a cycle.

## Using the calculator in practice

Shift workers can treat the start of a day sleep as the bedtime: going to bed at 08:30 after a night shift with 5 cycles points to an alarm around 16:15. For naps, people often aim for either a short rest of 10 to 20 minutes, which tends to stay in light sleep, or one full 90-minute cycle when there is time. Keeping the same wake-up time on work days and days off matters more than hitting a cycle boundary exactly.

## Common mistakes

- **Leaving out the time to fall asleep.** Cycles start when you fall asleep, not when you lie down. Without that delay the alarm comes too early.
- **Treating 90 minutes as exact.** Cycles vary between people and lengthen later in the night, so the result is a target window of about 15 minutes, not a precise moment.
- **Choosing 4 cycles every night.** Six hours fits the cycle pattern but is below the 7 hours recommended for adults. Use it for an occasional early start only.
- **Hitting snooze.** Snoozing breaks the end of the cycle you planned for. Set the alarm for the real wake-up time instead.
- **Sleeping in at weekends to catch up.** A late wake-up shifts your body clock and makes the Sunday night bedtime harder. Keep weekend wake times within about an hour of weekdays.
''',
     faq_add=[('How long should a nap be?',
               'A short nap of 10 to 20 minutes usually stays in light sleep and is easy to wake from. If you have time, one full cycle of about 90 minutes is the other common choice. Naps late in the afternoon can make it harder to fall asleep at night.'),
              ('Why do I still feel groggy after waking at the end of a cycle?',
               'Some grogginess, called sleep inertia, is normal after any sleep and usually fades within 15 to 30 minutes. Light, movement and a regular wake-up time help. Feeling unrefreshed most mornings despite enough sleep is worth discussing with a doctor.')],
     min_words=520)

# ---------------------------------------------------------------- Tip calculator
b, tp, n = 85.0, 0.15, 4
tip = b * tp
tot = b + tip
pp = tot / n
assert abs(tip - 12.75) < 1e-9 and abs(tot - 97.75) < 1e-9 and abs(pp - 24.4375) < 1e-9
pp_r = round(pp + 1e-9, 2)
assert abs(pp_r - 24.44) < 1e-9
over = round(pp_r * n - tot, 2)
assert abs(over - 0.01) < 1e-9
pp_up = math.ceil(pp)
extra_tip_pct = (pp_up * n - b) / b * 100
assert pp_up == 25 and abs(extra_tip_pct - 17.647) < 0.01
trows = ''
for people in (2, 3, 4, 5, 6):
    trows += f"| {people} | " + ' | '.join(f"{b * (1 + p) / people:.2f}" for p in (0.10, 0.15, 0.18, 0.20)) + " |\n"
assert '| 4 | 23.38 | 24.44 | 25.07 | 25.50 |' in trows
# tip on the original price after a 20% coupon
coupon_bill = b * 0.8
tip_coupon = coupon_bill * tp

edit('everyday-life/tip-calculator', date=U, allow_featured=True,
     intro=("A tip is a percentage of the bill added for good service, and sharing the total evenly takes a quick division. "
            "This tip calculator works out the tip, the total including tip and what each person pays when a group splits the bill.\n\n"
            "Diners use it at the table to settle a shared meal fairly, and travellers use it to apply the local tipping "
            "custom without doing percentages in their head."),
     phrase='tip calculator',
     body_add=f'''## Worked example with the default inputs

A bill of 85.00, a 15% tip and 4 people:

1. Tip = 85.00 × 0.15 = **{tip:.2f}**
2. Total = 85.00 + {tip:.2f} = **{tot:.2f}**
3. Each person = {tot:.2f} ÷ 4 = {pp:.4f}, shown as **{pp_r:.2f}**

Four payments of {pp_r:.2f} come to {pp_r * n:.2f}, {over:.2f} more than the total, because of rounding. Many groups simply round each share up to a whole amount: at {pp_up:.2f} each the table pays {pp_up * n:.2f}, which works out to a tip of {extra_tip_pct:.1f}% of the bill.

## Each person's share of an 85.00 bill

| People | 10% tip | 15% tip | 18% tip | 20% tip |
|---|---|---|---|---|
{trows}
## Settling a group bill in practice

When one person pays by card and the others send money back, agree on the per-person figure before anyone pays so nobody is short. If drinks or starters were shared but mains were not, split the shared part evenly, add each person's own items, then apply the tip percentage to each subtotal. In places where staff pool tips, one combined tip on the whole bill is easier for the restaurant than several small ones.

## Common mistakes

- **Tipping on top of a service charge.** If the bill already includes service, adding a full tip pays for service twice.
- **Tipping on the discounted price.** With a coupon or voucher the server did the same work. On this bill a 20% voucher would cut a 15% tip from {tip:.2f} to {tip_coupon:.2f} if it were based on the reduced amount.
- **Typing 0.15 instead of 15.** The tip field takes a percentage. Entering 0.15 gives a tip of about 0.13, not {tip:.2f}.
- **Rounding each share down.** Four shares of 24.43 leave the table {tot - 24.43 * 4:.2f} short. Round shares up and let the extra go to the tip.
- **Splitting evenly when orders differ a lot.** An even split suits similar orders. When one diner ordered much more, split by items first.
''',
     faq_add=[('Should I tip on the price before a coupon or discount?',
               f'Etiquette guides usually suggest tipping on the original price, because the service was the same. On an 85.00 bill with a 20% voucher, 15% of the original is {tip:.2f}, while 15% of the discounted {coupon_bill:.2f} would be only {tip_coupon:.2f}.'),
              ('Why do the split amounts not add up exactly to the total?',
               f'Each share is rounded to two decimals. 97.75 split 4 ways is {pp:.4f}, shown as {pp_r:.2f}, and four of those make {pp_r * n:.2f}. The extra cent can simply go to the tip.')],
     min_words=520)

# ---------------------------------------------------------------- Unit price
pa, qa, pb, qb = 4.5, 750.0, 6.2, 1200.0
ua, ub = pa / qa * 100, pb / qb * 100
sav = (1 - ub / ua) * 100
assert abs(ua - 0.6) < 1e-9 and abs(ub - 0.516667) < 1e-5 and abs(sav - 13.89) < 0.01
same_qty_a = pa / qa * qb
saving_money = same_qty_a - pb
assert abs(same_qty_a - 7.2) < 1e-9 and abs(saving_money - 1.0) < 1e-9
be_rows = ''
for q in (500, 1000, 1200, 1500, 2000, 2500):
    be_rows += f"| {q:,} g | {pa / qa * q:.2f} | {pa / qa * 1000:.2f} |\n"
per_kg_a, per_kg_b = pa / qa * 1000, pb / qb * 1000
per_lb_b = pb / qb * 453.59237
assert abs(per_kg_a - 6.0) < 1e-9 and abs(per_kg_b - 5.1667) < 1e-4

edit('everyday-life/unit-price', date=U,
     intro=("Unit price is the price divided by the quantity, so packs of different sizes can be compared on the same basis. "
            "This unit price calculator finds the price per 100 grams, millilitres or items for two products and shows which is cheaper and by how much.\n\n"
            "Shoppers use it in the supermarket aisle to see past pack sizes and special offers, and small businesses "
            "use it to compare supplier quotes for stock bought in different quantities."),
     phrase='unit price calculator',
     body_add=f'''## Worked example with the default inputs

Product A costs 4.50 for 750 g and product B costs 6.20 for 1,200 g.

1. A per 100 g = 4.50 ÷ 750 × 100 = **{ua:.3f}**
2. B per 100 g = 6.20 ÷ 1,200 × 100 = **{ub:.3f}**
3. Saving = 1 − {ub:.4f} ÷ {ua:.3f} = **{sav:.1f}%** cheaper per gram for B

In money terms, 1,200 g bought at A's rate would cost {same_qty_a:.2f}, so pack B saves {saving_money:.2f}. Per kilogram the prices are {per_kg_a:.2f} for A and {per_kg_b:.2f} for B, and per pound B costs {per_lb_b:.2f}.

## How much a pack can cost before it stops beating A

Product A works out at {per_kg_a:.2f} per kg. Any other pack is the better deal only if it costs less than these prices:

| Pack size | Price that matches A | A's price per kg |
|---|---|---|
{be_rows}
Pack B at 1,200 g would need to cost more than 7.20 before A became the better buy, so at 6.20 it has a clear margin.

## Using unit prices in the shop

Most supermarkets print a unit price on the shelf label in small type, usually per 100 g, per kg or per litre. It is quick to compare two labels when they use the same basis, but one shelf may show per 100 g and the next per kg, a factor of ten apart. For loose fruit and vegetables sold by the item, weigh a typical item on the scale to turn a price each into a price per kg.

## Common mistakes

- **Using the wrong weight for tinned food.** Tins of vegetables, fruit or tuna show a net weight and a drained weight. Compare drained weight if you pour the liquid away.
- **Comparing grams with millilitres.** Products sold by volume and by weight are not directly comparable unless the density is close to water, as it is for milk but not for honey or oil.
- **Confusing ounces and fluid ounces.** Ounces measure weight and fluid ounces measure volume. Convert both packs to the same kind of unit first.
- **Mixing price per 100 g and per kg.** A label showing 0.60 per 100 g is the same as 6.00 per kg. Check the basis before deciding which is cheaper.
- **Comparing items of different sizes per item.** A pack of 12 small eggs and a pack of 10 large eggs are not equal per item. Compare by weight when sizes differ.
''',
     faq_add=[('What is drained weight and should I use it?',
               'Drained weight is what is left in a tin or jar after the liquid is poured off. If you throw the liquid away, compare products by drained weight, because a pack with more liquid can look cheaper per gram on the net weight.'),
              ('How much can product B cost before A becomes the better deal?',
               f'Multiply A\'s price per gram by B\'s quantity. With the defaults that is 4.50 ÷ 750 × 1,200 = {same_qty_a:.2f}, so B stays the better buy at any price below {same_qty_a:.2f}.')],
     min_words=520)

print('done', len(__import__('inplace').DONE))

# ======================================================================= SECTION _expand_c12.py
"""Expand (2026-12-07), section c12: everyday-life/commute-time, everyday-life/days-between-dates,
everyday-life/date-plus-days, everyday-life/fuel-cost, everyday-life/rent-split.
Rewrites each intro as 2 short paragraphs, adds worked examples, practice notes, computed reference tables,
Common mistakes and FAQs. Every number is computed here from each page's default inputs and equations
(date pages use fixed explicit dates because their defaults follow today's date). Run once on the original files."""
import sys, os, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-07'
ND = chr(0x2013)
MD = chr(0x2014)


def c(x, d=0):
    return f"{x:,.{d}f}"


def fmt(d):
    return f"{d.strftime('%A')} {d.day} {d.strftime('%B %Y')}"


def workdays(a, b):
    """Mon to Fri from a (inclusive) to b (exclusive), as in src/lib/expr.ts."""
    n = 0
    d = a
    while d < b:
        if d.weekday() < 5:
            n += 1
        d += dt.timedelta(days=1)
    return n


def months_between(a, b):
    m = (b.year - a.year) * 12 + (b.month - a.month)
    if b.day < a.day:
        m -= 1
    return m


# ---------------------------------------------------------------- Commute time
m, d, w, v = 40.0, 5.0, 46.0, 15.0
h = m * 2 * d * w / 60
days = h / 24
val = h * v
assert abs(h - 306.667) < 0.001 and abs(days - 12.78) < 0.01 and abs(val - 4600) < 1e-6
trips = 2 * d * w
km1 = 18.0
km_yr = km1 * 2 * d * w
fuel_l = km_yr * 7 / 100
fuel_cost = fuel_l * 1.60
assert km_yr == 8280 and abs(fuel_l - 579.6) < 1e-9 and abs(fuel_cost - 927.36) < 1e-9
total = val + fuel_cost
hyb = ''
for dd in [5, 4, 3, 2, 1]:
    hh = m * 2 * dd * w / 60
    hyb += f"| {dd} | {hh:.0f} h | {hh / 24:.1f} | {h - hh:.0f} h | {c((h - hh) * v)} |\n"
h3 = m * 2 * 3 * w / 60
saved3 = h - h3
assert abs(saved3 - 122.667) < 0.001
# door to door: 40 min = 8 walk + 27 train + 5 wait
walk, train, wait = 8, 27, 5
assert walk + train + wait == 40
useful = train * 2 * d * w / 60
assert abs(useful - 207.0) < 1e-9

edit('everyday-life/commute-time', date=U,
     description='Work out the hours, days and money your commute costs each year from one-way minutes, workdays and weeks worked, then compare hybrid working options.',
     intro=("A commute that feels short each morning adds up to hundreds of hours over a working year. "
            "This commute time calculator multiplies your one-way minutes by two trips, your commuting days and your working weeks, then converts the total into full days and money.\n\n"
            "People comparing a job offer, a house move or a hybrid working deal use it to put a number on travel time, "
            "and employers use it when weighing office days against staff wellbeing."),
     phrase='commute time calculator',
     faq_replace=[('How much time do I spend commuting?', 'How much time do I spend commuting?',
                   f'A 40-minute commute each way, 5 days a week for 46 weeks, adds up to about {h:.0f} hours, or nearly 13 full days a year.'),
                  ('How does remote work change this?', 'How does remote work change this?',
                   'Reduce the commuting days per week. Two home-working days cut commuting time by 40%.')],
     faq_add=[('Should I count door to door or just the drive or train ride?',
               'Count door to door: walking to the stop, waiting, the ride, parking and the walk into the building. The time you lose to the journey is the whole trip, not only the part on the vehicle.'),
              ('How much time does one home-working day a week save?',
               f'With a 40-minute commute and 46 working weeks, each home day saves {40 * 2 * w / 60:.0f} hours a year, which is about {40 * 2 * w / 60 / 8:.1f} eight-hour working days.')],
     body_add=f'''## Worked example with the default inputs

A 40-minute commute each way, 5 days a week, 46 working weeks, with time valued at 15 per hour:

1. Trips per year = 2 × 5 × 46 = **{trips:.0f} one-way journeys**
2. Hours = 40 × {trips:.0f} ÷ 60 = **{h:.1f} hours**
3. Full days = {h:.1f} ÷ 24 = **{days:.1f} days**
4. Value of that time = {h:.2f} × 15 = **{c(val)}**

If the same journey is an {km1:.0f} km drive in a car using 7 L/100 km with fuel at 1.60 per litre, the car covers {c(km_yr)} km a year, burns {fuel_l:.1f} L and costs **{fuel_cost:.2f}** in fuel. Time plus fuel comes to about **{c(total)}** a year before parking, tolls and wear.

## Hybrid working: hours saved per year

40 minutes each way, 46 working weeks, time valued at 15 per hour:

| Office days per week | Commuting per year | Full days | Saved vs 5 days | Value saved |
|---|---|---|---|---|
{hyb}
Moving from five office days to three saves {saved3:.0f} hours a year, roughly three working weeks.

## Measuring your real commute

Time it door to door for a full week rather than using the journey planner's best case. A 40-minute trip might be an {walk}-minute walk, {wait} minutes on the platform and {train} minutes on the train. Only the train part can be used for reading or email, so the useful time is {train} × {trips:.0f} ÷ 60 = {useful:.0f} hours a year and the rest is simply lost. Note the worst day as well as the average; a commute that is 40 minutes most days but 70 minutes every Friday changes the total more than people expect.

## Common mistakes

- **Entering the round trip as the one-way time.** The calculator already doubles the minutes, so typing 80 for a 40-minute each-way journey gives twice the real total.
- **Using 52 working weeks.** Holidays, public holidays and sick days usually leave 44 to 47 commuting weeks.
- **Ignoring hybrid days.** If you work from home on Mondays and Fridays, enter 3 days, not 5.
- **Valuing time at gross salary only for paid work.** Many people put a lower value on commuting time they can use for reading, and a higher one on driving time that cannot be used at all.
- **Leaving out cost.** Hours are only half the picture; add fuel or fares with the fuel cost calculator before comparing two homes or jobs.
''')

# ---------------------------------------------------------------- Days between dates
s1, s2 = dt.date(2027, 1, 1), dt.date(2027, 4, 11)
ddays = (s2 - s1).days
wk = ddays / 7
mo = months_between(s1, s2)
wd = workdays(s1, s2)
assert ddays == 100 and mo == 3 and abs(wk - 14.2857) < 1e-3
assert s1.weekday() == 4 and s2.weekday() == 6
weekend = ddays - wd
# leave: Mon 2027-08-02 to Fri 2027-08-13 inclusive
l1, l2 = dt.date(2027, 8, 2), dt.date(2027, 8, 13)
lv_cal = (l2 - l1).days + 1
lv_wd = workdays(l1, l2 + dt.timedelta(days=1))
assert lv_cal == 12 and lv_wd == 10
# interest on 10,000 at 6% simple for the 100-day period
intr = 10000 * 0.06 * ddays / 365
assert abs(intr - 164.38) < 0.01
# reference table: working days per quarter in 2027 (Mon to Fri only)
qrows = ''
yr_wd = 0
for q, (a, b) in enumerate([((1, 1), (4, 1)), ((4, 1), (7, 1)), ((7, 1), (10, 1)), ((10, 1), (1, 1))], 1):
    da = dt.date(2027, *a)
    db = dt.date(2028 if q == 4 else 2027, *b)
    n = (db - da).days
    wdq = workdays(da, db)
    yr_wd += wdq
    qrows += f"| Q{q} 2027 | {n} | {wdq} | {n - wdq} |\n"
assert yr_wd == workdays(dt.date(2027, 1, 1), dt.date(2028, 1, 1)) == 261

edit('everyday-life/days-between-dates', date=U, allow_featured=True,
     intro=("The number of days between two dates drives interest charges, notice periods, rent and project schedules. "
            "This days between dates calculator subtracts the start date from the end date and also gives weeks, completed months and Monday to Friday working days.\n\n"
            "HR teams use it to count leave and notice, accountants to work out interest periods, "
            "and project managers to see how many working days really remain before a deadline."),
     phrase='days between dates calculator',
     faq_replace=[('Can the start date be after the end date?', 'Can the start date be after the end date?',
                   'Yes. The result will be negative, which is a quick way to see how many days ago something happened.'),
                  ('How many working days are in a year?', 'How many working days are in a year?',
                   f'A year has 260 to 262 weekdays ({yr_wd} in 2027), and after public holidays most countries have about 245 to 255 working days.')],
     faq_add=[('Why does a 100-day period show only 3 completed months?',
               'Completed months count whole calendar months from the start day. From 1 January to 11 April only three months (to 1 April) are complete; the extra 10 days do not make a fourth.'),
              ('How do I count leave days for a holiday?',
               f'Set the start date to your first day off and the end date to the day after your last day off. For {l1.day} to {l2.day} August 2027 that gives {lv_cal} calendar days and {lv_wd} working days, so {lv_wd} days of annual leave.')],
     body_add=f'''## Worked example with fixed dates

The calculator opens with today as the start and a date 100 days later as the end, so the default figures change daily. Here the same 100-day gap is worked with fixed dates: start {fmt(s1)}, end {fmt(s2)}.

1. Days between = {s2.isoformat()} minus {s1.isoformat()} = **{ddays} days**
2. Weeks = {ddays} ÷ 7 = **{wk:.2f} weeks**
3. Completed months: 1 January to 1 April is 3 whole months, and 11 April is before 1 May, so **{mo} months**
4. Working days, counting the start day but not the end day: **{wd}**, leaving {weekend} Saturdays and Sundays

If 10,000 earned 6% simple interest over that period on an actual/365 basis, the interest would be 10,000 × 0.06 × {ddays} ÷ 365 = **{intr:.2f}**.

## Working days in each quarter of 2027

Monday to Friday only, before public holidays:

| Quarter | Calendar days | Working days | Weekend days |
|---|---|---|---|
{qrows}
The whole of 2027 has {yr_wd} weekdays. Quarters differ by a few days, which matters when comparing output or billing between quarters.

## Counting days in contracts and banking

Banks and lenders use day count conventions. Actual/365 divides the exact number of days by 365, actual/360 divides by 360 and slightly raises the interest, and 30/360 treats every month as 30 days. Contracts often say "within 30 days of" a date, which normally means the count starts the day after. When a deadline lands on a weekend, many agreements move it to the next working day, so check the end date's weekday as well as the count.

## Common mistakes

- **Forgetting to add 1 for inclusive counts.** A leave period from Monday to Friday is 5 days off, but end minus start gives 4.
- **Assuming working days exclude holidays.** Only Saturdays and Sundays are removed; subtract public holidays for your region.
- **Reading completed months as a decimal.** 100 days is about 3.3 months on average, but the completed months figure is a whole number based on calendar dates.
- **Mixing date formats.** 04/11 is 4 November in most countries and 11 April in the US; check the picker shows the date you meant.
- **Counting 365 days as one year across a leap day.** A period that includes 29 February needs 366 days to reach the same date next year.
''')

# ---------------------------------------------------------------- Add days to a date
inv = dt.date(2026, 11, 15)
due = inv + dt.timedelta(days=90)
assert due == dt.date(2027, 2, 13) and due.weekday() == 5
due_wd = due + dt.timedelta(days=2)
assert due_wd.weekday() == 0
back = dt.date(2027, 3, 1) - dt.timedelta(days=30)
assert back == dt.date(2027, 1, 30)
wk6 = dt.date(2027, 3, 1) + dt.timedelta(days=42)
assert wk6 == dt.date(2027, 4, 12)
# reference table: 90 days from the 1st of each month in 2027
mrows = ''
for mth in range(1, 13):
    a = dt.date(2027, mth, 1)
    b = a + dt.timedelta(days=90)
    m3 = dt.date(2027 + (mth + 2) // 12, (mth + 2) % 12 + 1, 1)
    gap = (b - m3).days
    mrows += f"| {a.day} {a.strftime('%B')} | {b.day} {b.strftime('%B')} ({b.strftime('%a')}) | {m3.day} {m3.strftime('%B')} | {gap:+d} |\n"
# 10 working days from Friday 2027-01-15
start_f = dt.date(2027, 1, 15)
k, x = 0, start_f
while k < 10:
    x += dt.timedelta(days=1)
    if x.weekday() < 5:
        k += 1
assert x == dt.date(2027, 1, 29) and (x - start_f).days == 14

edit('everyday-life/date-plus-days', date=U,
     description='Add or subtract any number of days from a date to find the resulting date and weekday, for deadlines, notice periods and payment terms.',
     intro=("Adding a number of days to a date sounds simple until month lengths, leap years and weekends get in the way. "
            "This add days to a date calculator takes a start date and a positive or negative number of days and returns the exact resulting date and its weekday.\n\n"
            "Office staff use it for payment terms and notice periods, shoppers for return windows, "
            "and anyone with a deadline to check the date it really falls on."),
     phrase='add days to a date calculator',
     faq_replace=[('How do I subtract days?', 'How do I subtract days?',
                   'Enter a negative number, such as -30.'),
                  ('Can I find how many days are between two dates here?', 'Can I find how many days are between two dates here?',
                   'Yes. Press × on Days and set both dates, or use the days between dates calculator.')],
     faq_add=[('Is 3 months the same as 90 days?',
               'Not exactly. Three calendar months run from 89 to 92 days depending on the months involved, so 90 days from 1 March lands on 30 May, two days before 1 June.'),
              ('What if the resulting date falls on a weekend?',
               f'The calculator shows the plain calendar date. Many contracts move a weekend deadline to the next working day, so 90 days after {inv.day} November 2026 ({due.strftime("%A")} {due.day} February 2027) would become {due_wd.strftime("%A")} {due_wd.day} February.')],
     body_add=f'''## Worked example with fixed dates

The calculator starts from today, so its default result changes daily. Here is the same 90-day addition with a fixed start: an invoice dated {fmt(inv)} on 90-day terms.

1. Days left in November after the 15th: 30 minus 15 = 15
2. December adds 31 (total 46) and January adds 31 (total 77)
3. 90 minus 77 = 13, so the date is 13 February
4. Result: **{fmt(due)}**, a Saturday, so payment is usually expected on {fmt(due_wd)}

Going backwards works the same way: 1 March 2027 minus 30 days is **{fmt(back)}**, because February 2027 has only 28 days. Adding 6 weeks (42 days) to 1 March 2027 gives {fmt(wk6)}.

## 90 days compared with 3 calendar months (2027)

| Start | Plus 90 days | Plus 3 months | Difference |
|---|---|---|---|
{mrows}
The two only agree when the three months total exactly 90 days. Contracts that say "3 months" mean the calendar date, not 90 days.

## Calendar days or working days

Courts, tax offices and companies sometimes count working days instead of calendar days. Ten working days from {fmt(start_f)} is {fmt(x)}, which is 14 calendar days later because two weekends fall in between. Count public holidays as well if the rule says "business days". When a law or contract does not say, ask; the difference can be a week or more for longer periods.

## Common mistakes

- **Counting the start day as day 1.** Adding 1 day to Monday gives Tuesday; if your rule counts the start day itself, add one day fewer.
- **Treating months as 30 days.** "Net 30" is 30 days, but "one month" from 31 January ends at the end of February, not on 2 March.
- **Typing a minus sign the wrong way.** Use a negative number to go back; entering 30 for "30 days ago" moves forward.
- **Ignoring time zones on international deadlines.** A date that ends at midnight in one country can already be the next day for the other party.
- **Forgetting leap years.** Adding 365 days to a date before 29 February 2028 lands one day earlier than the same date next year.
''')

# ---------------------------------------------------------------- Fuel cost
D, C, P, N = 350.0, 7.0, 1.6, 1
f_m3 = D * 1000 / 1000 * C / 100 / 1000
fuel = f_m3 * 1000
cost = fuel * P
assert abs(fuel - 24.5) < 1e-9 and abs(cost - 39.2) < 1e-9
rt_fuel = 2 * D * C / 100
rt_cost = rt_fuel * P
per4 = rt_cost / 4
assert abs(rt_cost - 78.4) < 1e-9 and abs(per4 - 19.6) < 1e-9
per_km = C / 100 * P
mpg_l = 235.215 / 30
assert abs(mpg_l - 7.84) < 0.01
# brim to brim
refill, dist = 42.3, 612.0
meas = refill / dist * 100
assert abs(meas - 6.91) < 0.01
# reference table: trip distance vs fuel and cost at the defaults
trows = ''
for dk in [25, 50, 100, 250, 500, 1000]:
    fl = dk * C / 100
    trows += f"| {dk:,} km | {fl:.2f} L | {fl * P:.2f} | {fl * P / 2:.2f} | {fl * P / 4:.2f} |\n"
# speed effect: +15% consumption
hi_cost = D * C * 1.15 / 100 * P
assert abs(hi_cost - 45.08) < 1e-9

edit('everyday-life/fuel-cost', date=U, allow_featured=True,
     description='Calculate the fuel needed and the cost of a trip from distance, fuel consumption in L/100 km and fuel price, then split the cost between passengers.',
     intro=("The fuel cost of a car journey comes down to three numbers: distance, how much fuel the car uses per 100 km and the price per litre. "
            "This fuel cost calculator turns them into litres needed, total trip cost and the share for each passenger.\n\n"
            "Drivers use it to budget road trips and holidays, car sharers to split costs fairly, "
            "and small businesses to estimate the running cost of delivery runs and site visits."),
     phrase='fuel cost calculator',
     faq_replace=[('My car shows mpg', 'My car shows mpg. What do I enter?',
                   'Convert it to L/100 km with the fuel economy converter. 30 US mpg is about 7.84 L/100 km.'),
                  ('Should I include the return journey?', 'Should I include the return journey?',
                   'Yes. Enter the total distance for a round trip.')],
     faq_add=[('How do I measure my real fuel consumption?',
               f'Fill the tank to the top, reset the trip meter, drive normally, then fill to the top again. Divide the litres added by the kilometres driven and multiply by 100: {refill} L after {dist:.0f} km is {meas:.2f} L/100 km.'),
              ('Why is my trip more expensive than the calculator says?',
               f'Real consumption is often higher than the brochure figure because of speed, traffic, cold starts and loads. If the car uses 15% more than 7 L/100 km, the 350 km trip costs {hi_cost:.2f} instead of {cost:.2f}.')],
     body_add=f'''## Worked example: a shared return trip

The default inputs give {fuel:.1f} L and {cost:.2f} for a one-way 350 km trip. For a weekend away with four people, the return journey doubles the distance:

1. Fuel = 700 × 7 ÷ 100 = **{rt_fuel:.0f} L**
2. Cost = {rt_fuel:.0f} × 1.60 = **{rt_cost:.2f}**
3. Per person = {rt_cost:.2f} ÷ 4 = **{per4:.2f}**

Each kilometre costs {per_km:.3f} in fuel at these figures, which is a handy number for quick checks on shorter detours.

## Trip cost by distance

7 L/100 km and 1.60 per litre:

| Distance | Fuel | Cost | Per person (2) | Per person (4) |
|---|---|---|---|---|
{trows}
## Finding your car's real consumption

The trip computer and the official figure are both estimates. The brim-to-brim method is more honest: fill up, reset the trip meter, drive at least a few hundred kilometres, fill up again and divide. For example {refill} L after {dist:.0f} km is {meas:.2f} L/100 km. Repeat it two or three times across normal driving, because one tank of motorway cruising or city traffic can be unrepresentative.

## Common mistakes

- **Entering km per litre in the L/100 km box.** 14 km/L is 7.1 L/100 km, not 14; a higher km/L figure means lower consumption.
- **Using mpg from a different country.** A UK gallon is 4.546 L and a US gallon 3.785 L, so 40 mpg means different things.
- **Pricing the wrong fuel.** Premium petrol and diesel prices differ, and motorway service stations often charge more than town stations.
- **Leaving out the return leg.** Enter the full round-trip distance unless you are only splitting one direction.
- **Splitting by fuel alone.** Tolls, parking and ferry fares can be larger than the fuel bill on some routes; share them separately.
''')

# ---------------------------------------------------------------- Rent split
R, sh, a1, a2, a3 = 2400.0, 0.40, 14.0, 11.0, 9.0
A = a1 + a2 + a3
p1 = R * sh / 3 + R * (1 - sh) * a1 / A
p2 = R * sh / 3 + R * (1 - sh) * a2 / A
p3 = R * sh / 3 + R * (1 - sh) * a3 / A
assert round(p1, 2) == 912.94 and round(p2, 2) == 785.88 and round(p3, 2) == 701.18
assert abs(p1 + p2 + p3 - R) < 1e-9
rate = R * (1 - sh) / A
common_each = R * sh / 3
# en-suite premium: 5% of rent from rooms 2 and 3 equally
prem = 0.05 * R
q1, q2, q3 = p1 + prem, p2 - prem / 2, p3 - prem / 2
assert round(q1, 2) == 1032.94 and round(q2, 2) == 725.88 and round(q3, 2) == 641.18
# two people, rooms 14 and 11 m2, by hand
t1 = R * sh / 2 + R * (1 - sh) * a1 / (a1 + a2)
t2 = R * sh / 2 + R * (1 - sh) * a2 / (a1 + a2)
assert abs(t1 + t2 - R) < 1e-9
assert round(t1, 2) == 1286.40 and round(t2, 2) == 1113.60
srows = ''
for s in [0.0, 0.2, 0.3, 0.4, 0.5, 0.6, 1.0]:
    r1 = R * s / 3 + R * (1 - s) * a1 / A
    r3 = R * s / 3 + R * (1 - s) * a3 / A
    r2 = R - r1 - r3
    srows += f"| {s * 100:.0f}% | {r1:.2f} | {r2:.2f} | {r3:.2f} | {r1 - r3:.2f} |\n"

edit('everyday-life/rent-split', date=U,
     description='Split rent fairly between three roommates: shared space is divided equally and the rest by bedroom floor area. See each person’s monthly share.',
     intro=("When bedrooms differ in size, an equal three-way split leaves the person in the smallest room paying for space they do not have. "
            "This rent split calculator divides an agreed common-area share equally and the remainder in proportion to each bedroom's floor area.\n\n"
            "Flatmates use it before signing a lease or when someone moves in, "
            "and landlords letting by the room use it to set prices that tenants can see are fair."),
     phrase='rent split calculator',
     faq_replace=[('What percentage should be for shared space?', 'What percentage should be for shared space?',
                   'Often 30 to 50%, depending on how much of the home is shared living area.')],
     replace=[('For two roommates, set one room size to 0 and adjust ' + MD + ' or agree on the split you all find fair.',
               'The calculator always divides the common share by three. For two roommates, setting a room to 0 still charges that room a third of the common share, so use the two-person method in the worked example below.')],
     faq_add=[('How do I split rent between two people with this method?',
               f'Divide the common share by two instead of three and split the rest by the two room areas. With 2,400 rent, 40% common and rooms of 14 and 11 m², that is {t1:.2f} and {t2:.2f}.'),
              ('How do I measure a bedroom for the split?',
               'Measure the floor length and width at floor level and multiply them. Include built-in wardrobes that only that room uses, and leave out shared hallways and bathrooms unless they belong to one room.')],
     body_add=f'''## Worked example with the default inputs

Rent 2,400 a month, 40% for common areas, rooms of 14, 11 and 9 m² ({A:.0f} m² in total):

1. Common share = 2,400 × 0.40 = 960, or **{common_each:.2f}** each
2. Private share = 2,400 × 0.60 = 1,440, which is **{rate:.2f} per m²** of bedroom
3. Room 1 = {common_each:.2f} + {rate:.4f} × 14 = **{p1:.2f}**
4. Room 2 = {common_each:.2f} + {rate:.4f} × 11 = **{p2:.2f}**
5. Room 3 = {common_each:.2f} + {rate:.4f} × 9 = **{p3:.2f}**

Check: {p1:.2f} + {p2:.2f} + {p3:.2f} = {p1 + p2 + p3:,.2f}, the full rent.

If Room 1 also has an en-suite worth 5% of the rent ({prem:.0f}), that amount moves from the other two rooms equally: **{q1:.2f}**, **{q2:.2f}** and **{q3:.2f}**.

**Two flatmates** (rooms of 14 and 11 m²): {R * sh / 2:.0f} each for the common share plus 1,440 split 14 : 11 gives **{t1:.2f}** and **{t2:.2f}**.

## How the common-area share changes the split

Rent 2,400, rooms of 14, 11 and 9 m²:

| Common share | Room 1 | Room 2 | Room 3 | Gap, Room 1 to Room 3 |
|---|---|---|---|---|
{srows}
At 0% the split is purely by floor area; at 100% everyone pays the same. A larger common share narrows the gap between the biggest and smallest room.

## Agreeing the numbers in practice

Measure every room the same way, at floor level and wall to wall, and write the areas down for everyone to see. Agree the common-area percentage first, before anyone knows which room they will get, so the decision is not biased. Revisit the split when someone leaves or the rent rises, and keep bills separate, since heating and internet use depend on people, not room size.

## Common mistakes

- **Mixing units.** Enter all rooms in m² or all in sq ft; one room in feet makes it look ten times larger.
- **Using the room count for two people.** The formula divides the common share by three, so a two-bedroom flat needs the two-person calculation above.
- **Counting shared bathrooms in one room.** Only space used by one person belongs in their room area.
- **Rounding each share down.** Rounding all three down leaves the rent a little short; round one share so the total still matches.
- **Forgetting the deposit.** If shares differ, split the deposit in the same proportions so each person risks the same fraction.
''')

print('done')

# ======================================================================= SECTION _expand_c13.py
"""Expand (2026-12-07), section c13: everyday-life/inverter-battery-backup, everyday-life/cost-per-use,
everyday-life/electricity-cost, food/butter-converter, food/pizza-size.
Rewrites each intro as 2 short paragraphs, adds worked examples, practice notes, computed reference tables,
Common mistakes and FAQs. Every number is computed here from each page's default inputs and equations.
Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-07'


def c(x, d=0):
    return f"{x:,.{d}f}"


# ---------------------------------------------------------------- Inverter battery backup
ah, v, n, load, eff, dod = 150.0, 12.0, 1, 300.0, 0.85, 0.80
wh = ah * v * n * eff * dod
t = wh / load
assert abs(wh - 1224) < 1e-9 and abs(t - 4.08) < 1e-9
dc_w = load / eff
amps = dc_w / (v * n)
crate = ah / amps
assert abs(amps - 29.41) < 0.01
ah_used = ah * dod
charge_a = 15.0
recharge_h = ah_used * 1.2 / charge_a
assert abs(recharge_h - 9.6) < 1e-9
# sizing for 6 h at 300 W
t6 = 6.0
ah6 = load * t6 / (v * eff * dod)
assert abs(ah6 - 220.588) < 0.01
# 24 V pair
t24 = 2 * ah * v * eff * dod / load
arows = ''
for L in (100, 200, 300, 400, 600, 800):
    cells = ' | '.join(f"{L * h / (12 * eff * dod):.0f} Ah" for h in (2, 4, 6, 8))
    arows += f"| {L} W | {cells} |\n"

inv_intro = ("An inverter battery backup calculator estimates how many hours a charged battery bank will keep your load running during a power cut, "
             "or how many ampere hours you need for a target time. See [how to calculate battery backup time](https://www.instrumentationblog.in/calculate-battery-backup-time/).\n\n"
             "Homeowners use it before buying an inverter, and electricians use it to size batteries and explain why "
             "[float and boost charging](https://www.instrumentationblog.in/industrial-battery-charger-float-boost/) matters for battery life.")

edit('everyday-life/inverter-battery-backup', date=U, allow_featured=True,
     intro=inv_intro, phrase='inverter battery backup calculator',
     body_add=f'''## Worked example with the default inputs

One 150 Ah, 12 V battery feeds a 300 W load through an inverter that is 85% efficient, and you plan to use 80% of the capacity.

1. Usable energy = 150 × 12 × 1 × 0.85 × 0.80 = **{c(wh)} Wh**
2. Backup time = {c(wh)} ÷ 300 = **{t:.2f} hours**, about 4 hours 5 minutes
3. Power drawn from the battery = 300 ÷ 0.85 = {dc_w:.1f} W, so the battery current is {dc_w:.1f} ÷ 12 = **{amps:.1f} A**
4. That is roughly a C/{crate:.0f} discharge rate, gentle enough for a tubular battery to deliver close to its rated Ah.

Two of the same batteries in series on a 24 V inverter double the energy and give **{t24:.1f} hours** at the same load. To reach 6 hours on a single 12 V bank you would need {load:.0f} × 6 ÷ (12 × 0.85 × 0.80) = **{ah6:.0f} Ah**, so a 220 Ah battery is the practical choice.

## Battery Ah needed for a target backup (12 V, 85% efficiency, 80% DoD)

| Load | 2 h | 4 h | 6 h | 8 h |
|---|---|---|---|---|
{arows}
For a 24 V system, halve the Ah figure and use two batteries in series.

## Recharge time after a long cut

Taking 80% out of a 150 Ah battery removes {ah_used:.0f} Ah. Lead-acid batteries need about 20% extra charge to make up for losses, so a typical 15 A home charger needs about {ah_used:.0f} × 1.2 ÷ 15 = **{recharge_h:.1f} hours** to refill it. In areas with daily cuts, check that the grid supply is on long enough to recharge, or the backup will shrink day by day.

## Common mistakes

- **Adding appliance labels without checking what runs together.** A fridge compressor and a TV may never be on at the same moment, while fans run all night. Use the load that is actually on during the cut.
- **Leaving out inverter efficiency.** Ignoring the 10 to 20% lost in the inverter overstates backup by the same share.
- **Using the full Ah rating of a lead-acid battery.** Draining it to zero every day can cut its life to a year or less. Keep DoD near 50 to 80%.
- **Confusing the inverter VA rating with backup.** A bigger inverter does not run longer; only more battery energy does.
- **Testing backup on a new battery.** Lead-acid capacity rises over the first few cycles and falls with age, so measure again after a few months.
''',
     faq_add=[('How much current does the inverter take from the battery?',
               f'Divide the load by the inverter efficiency and the battery voltage. A 300 W load at 85% efficiency on 12 V draws about {amps:.1f} A from the battery.'),
              ('How long does an inverter battery take to recharge?',
               f'Roughly the Ah used times 1.2, divided by the charging current. Refilling {ah_used:.0f} Ah with a 15 A charger takes about {recharge_h:.1f} hours.')])

# ---------------------------------------------------------------- Cost per use
p, run, u = 120.0, 0.0, 60
cpu = (p + run) / u
assert cpu == 2.0
upk = 30.0
cpu_upk = (p + upk) / u
resale = 40.0
cpu_res = (p + upk - resale) / u
assert abs(cpu_upk - 2.5) < 1e-9 and abs(cpu_res - 110 / 60) < 1e-9
rent = 5.0
be_uses = math.ceil(p / rent)
assert be_uses == 24
urows = ''
for uu in (10, 20, 30, 60, 120, 240):
    urows += f"| {uu} | {p / uu:.2f} | {(p + upk) / uu:.2f} | {(p + upk - resale) / uu:.2f} |\n"

edit('everyday-life/cost-per-use', date=U,
     intro=("Cost per use spreads everything you pay for an item over the number of times you actually use it. "
            "This cost per use calculator adds running and upkeep costs to the price and works as a cost per wear calculator for clothes and shoes.\n\n"
            "Shoppers use it to choose between a cheap item and a durable one, and households use it to check "
            "whether a gym plan, gadget or subscription is earning its keep."),
     phrase='cost per use calculator',
     body_add=f'''## Worked example with the default inputs

A purchase of 120 with no running costs, used 60 times:

1. Total cost = 120 + 0 = 120
2. Cost per use = 120 ÷ 60 = **{cpu:.2f}**

Now add 30 of cleaning and repairs over its life: (120 + 30) ÷ 60 = **{cpu_upk:.2f}** per use. If you expect to sell it for 40 at the end, the net cost is 110 and the cost per use falls to **{cpu_res:.2f}**.

If you could rent or pay per use for 5 instead, buying only wins once you use it at least 120 ÷ 5 = **{be_uses} times**.

## Cost per use as uses grow (price 120)

| Uses | No upkeep | With 30 upkeep | With 30 upkeep and 40 resale |
|---|---|---|---|
{urows}
The first few dozen uses bring the cost down fastest. After that, extra use still helps, but each one matters less.

## Using it before you buy

Estimate uses honestly from past behaviour. Look at how often you wore the last similar item or how many times you went to the gym last quarter. A realistic count of uses tells you more than the discount on the price tag.

## Common mistakes

- **Counting planned uses instead of likely ones.** A rowing machine bought for 200 sessions that gets used 15 times costs over 13 times as much per use.
- **Leaving out consumables.** Printer ink, coffee capsules and dry cleaning can cost more than the item over its life.
- **Ignoring resale.** Bikes, cameras and branded furniture often sell for a good share of their price, which lowers the true cost.
- **Comparing items with different lifetimes over one year.** Spread each item over its full life, or compare cost per use over the same period.
- **Forgetting the pay per use option.** A day pass, rental or taxi can beat ownership when you only need something occasionally.
''',
     faq_add=[('How do I compare buying with renting?',
               f'Divide the purchase cost (plus upkeep, minus resale) by the rental price per use. That gives the number of uses where buying breaks even. A 120 item against a 5 rental breaks even at {be_uses} uses.'),
              ('Does cost per use work for services as well as things?',
               'Yes. For a subscription or membership, use the fee for the period and the number of times you used it in that period, then compare with the pay as you go price.')])

# ---------------------------------------------------------------- Electricity cost
P, h, r = 1500.0, 3.0, 0.15
en = P * h / 1000
cd = en * r
cm = cd * 30
cy = cd * 365
assert en == 4.5 and abs(cd - 0.675) < 1e-12 and abs(cm - 20.25) < 1e-9 and abs(cy - 246.375) < 1e-9
sb_w, sb_h = 5.0, 21.0
sb_kwh_day = sb_w * sb_h / 1000
sb_kwh_yr = sb_kwh_day * 365
sb_cost = sb_kwh_yr * r
assert abs(sb_kwh_yr - 38.325) < 1e-9
# thermostat cycling: heater runs 60% of the time
duty = 0.6
cy_duty = cy * duty
prices = (0.10, 0.15, 0.20, 0.30)
erows = ''
for w in (10, 60, 150, 500, 1000, 1500, 2000, 3000):
    erows += f"| {c(w)} W | " + ' | '.join(f"{w / 1000 * pr:.4f}" if w < 100 else f"{w / 1000 * pr:.3f}" for pr in prices) + " |\n"

edit('everyday-life/electricity-cost', date=U, allow_featured=True,
     intro=("An appliance's running cost comes from its power, the hours it runs and your price per kWh. "
            "This electricity cost calculator converts watts and daily hours into kWh and cost per day, month and year. For a whole home or plant, see "
            "[electrical energy consumption calculation](https://www.instrumentationblog.in/electrical-energy-consumption-calculation/).\n\n"
            "Households use it to find which appliances drive the bill, and landlords and facility managers use it to budget for heaters, pumps and air conditioning."),
     phrase='electricity cost calculator',
     body_add=f'''## Worked example with the default inputs

A 1,500 W heater runs 3 hours a day at 0.15 per kWh.

1. Energy per day = 1,500 × 3 ÷ 1,000 = **{en:.1f} kWh**
2. Cost per day = {en:.1f} × 0.15 = **{cd:.3f}**
3. Cost per month (30 days) = {cd:.3f} × 30 = **{cm:.2f}**
4. Cost per year = {cd:.3f} × 365 = **{cy:.2f}**

A heater with a thermostat rarely runs flat out. If it is on for 60% of those 3 hours, the yearly cost falls to about **{cy_duty:.2f}**.

## Cost per hour of use by power and tariff

| Power | 0.10/kWh | 0.15/kWh | 0.20/kWh | 0.30/kWh |
|---|---|---|---|---|
{erows}
Read across to your own tariff and multiply by the hours you use the appliance.

## Standby power adds up

A set top box drawing {sb_w:.0f} W on standby for {sb_h:.0f} hours a day uses {sb_kwh_day:.3f} kWh a day, which is **{sb_kwh_yr:.1f} kWh a year**, or about **{sb_cost:.2f}** at 0.15 per kWh. Several such devices can cost as much as running a fridge for a few months.

## Measuring real consumption

The most reliable method is a plug-in energy meter. Leave it on for a full day or a week, read the kWh and divide by the days. For wired loads such as a water heater or AC, read the main meter before and after a timed run with everything else off.

## Common mistakes

- **Mixing up W and kWh.** Watts are a rate; kWh is energy used over time. 1,000 W for one hour is 1 kWh.
- **Using the nameplate power for cycling appliances.** Fridges, ACs and thermostatic heaters run only part of the time, so the label figure overstates the cost.
- **Using the cheapest slab rate.** Tiered tariffs charge more as use grows; use total bill ÷ total units for a realistic price.
- **Forgetting fixed charges and taxes.** Meter rent, demand charges and duties are added on top of the per unit price.
- **Treating VA as watts.** A UPS or motor rated in VA may draw fewer watts; use the watt figure for energy.
''',
     faq_add=[('How much does a 1,000 W appliance cost per hour?',
               'It uses 1 kWh in an hour, so the cost per hour equals your price per kWh. At 0.15 per kWh that is 0.15 per hour.'),
              ('Why is my bill higher than the total for my appliances?',
               'Bills include fixed charges, taxes, standby loads and appliances you forgot to list, such as pumps and chargers. Tiered tariffs also make the last units cost more than the average.')])

# ---------------------------------------------------------------- Butter converter
st = 1.0
g = st * 113.4
cup = st / 2
tb = st * 8
oz = g / 28.3495
assert abs(g - 113.4) < 1e-9 and cup == 0.5 and tb == 8 and abs(oz - 4.0001) < 0.001
g_tb = 113.4 / 8
g_tsp = g_tb / 3
blk = 250.0
blk_st = blk / 113.4
blk_tb = blk / g_tb
assert abs(blk_st - 2.2046) < 0.001 and abs(blk_tb - 17.637) < 0.001
US_CUP_ML = 236.5882365
dens = 113.4 / (0.5 * US_CUP_ML)       # g per mL implied by the converter
metric_cup_g = 250 * dens
aus_tb_g = 20 * dens
assert abs(dens - 0.9586) < 0.001
brows = ''
for gg in (25, 50, 75, 100, 125, 150, 200, 250, 500):
    brows += f"| {gg} g | {gg / 113.4:.2f} | {gg / g_tb:.1f} | {gg / 113.4 / 2:.2f} | {gg / 28.3495:.2f} oz |\n"

edit('food/butter-converter', date=U,
     intro=("Butter is measured in US sticks, cups, tablespoons, ounces or grams depending on where a recipe comes from. "
            "This butter conversion calculator turns any one of those amounts into all the others using 113.4 g per stick.\n\n"
            "Home bakers use it when an American recipe meets a kitchen scale, and pastry cooks use it to scale "
            "laminated doughs and buttercream precisely, because a few grams of butter change texture."),
     phrase='butter conversion calculator',
     body_add=f'''## Worked example with the default input

One US stick of butter:

1. Grams = 1 × 113.4 = **{g:.1f} g**
2. Cups = 1 ÷ 2 = **{cup} cup**
3. Tablespoons = 1 × 8 = **{tb:.0f} tbsp**, so one tablespoon is {g_tb:.2f} g and one teaspoon {g_tsp:.2f} g
4. Ounces = {g:.1f} ÷ 28.3495 = **{oz:.2f} oz**

Going the other way, a recipe that asks for a 250 g block needs {blk_st:.2f} sticks, or 2 sticks plus {blk_tb - 16:.1f} tablespoons ({blk_tb:.1f} tbsp in total).

## Metric butter amounts in US measures

| Grams | Sticks | Tablespoons | Cups | Ounces |
|---|---|---|---|---|
{brows}
## Measuring butter without a scale

US sticks have tablespoon marks on the wrapper, so cut along the lines. For a block without marks, use water displacement: fill a measuring jug to 1 cup of cold water, add butter until the level rises by the amount you need, then drain. Packing soft butter into a cup leaves air pockets and usually gives too little.

## Common mistakes

- **Measuring whipped butter by volume.** Whipped butter has air beaten in, so a cup of it weighs far less than {g * 2:.0f} g. Weigh it, or use regular butter.
- **Using a metric cup as a US cup.** A 250 mL metric cup holds about {metric_cup_g:.0f} g of butter, not {g * 2:.0f} g.
- **Assuming all tablespoons match.** An Australian tablespoon is 20 mL, about {aus_tb_g:.1f} g of butter instead of {g_tb:.1f} g.
- **Swapping melted for softened butter.** The weight is the same, but melted butter makes cookies spread and cakes denser.
- **Using salted butter without adjusting salt.** At 1.5 to 2% salt, a stick carries about 2 g of salt.
''',
     faq_add=[('How many grams is a tablespoon of butter?',
               f'About {g_tb:.1f} g, since a 113.4 g stick has 8 tablespoons. A teaspoon is about {g_tsp:.1f} g.'),
              ('How do I measure butter without a scale?',
               'Use the tablespoon marks on a stick wrapper, or use water displacement: note the water level in a measuring jug, add butter until it rises by the amount you need, then drain the water.')])

# ---------------------------------------------------------------- Pizza size
d1, p1, d2, p2 = 12.0, 12.0, 16.0, 18.0
a1 = math.pi * (d1 / 2) ** 2
a2 = math.pi * (d2 / 2) ** 2
more = a2 / a1 - 1
val = 1 - (p2 / a2) / (p1 / a1)
assert abs(a1 - 113.097) < 0.001 and abs(a2 - 201.062) < 0.001
assert abs(more - 7 / 9) < 1e-12 and abs(val - 0.15625) < 1e-12
ppa1 = p1 / a1
ppa2 = p2 / a2
fair16 = ppa1 * a2
two12 = 2 * a1
frows = ''
for d in (8, 10, 12, 14, 16, 18, 20):
    a = math.pi * (d / 2) ** 2
    top = ((d - 2) / d) ** 2 * 100
    frows += f"| {d} in | {a:.0f} in² | {ppa1 * a:.2f} | {top:.0f}% |\n"
sq_side = math.sqrt(a2)
assert abs(sq_side - 14.18) < 0.01

edit('food/pizza-size', date=U,
     intro=("Pizza area grows with the square of the diameter, so a slightly larger pizza holds a lot more food. "
            "This pizza size calculator works out the area of two pizzas, how much more one gives and which is cheaper per square inch.\n\n"
            "Families and office organisers use it to choose between two mediums and one large, and pizzeria owners "
            "use it to check that their menu prices stay fair across sizes."),
     phrase='pizza size calculator',
     body_add=f'''## Worked example with the default inputs

Pizza A is 12 inches for 12; pizza B is 16 inches for 18.

1. Area A = π × 6² = **{a1:.1f} in²**; area B = π × 8² = **{a2:.1f} in²**
2. B has {a2:.1f} ÷ {a1:.1f} minus 1 = **{more * 100:.1f}% more pizza**
3. Price per square inch: A = 12 ÷ {a1:.1f} = {ppa1:.4f}; B = 18 ÷ {a2:.1f} = {ppa2:.4f}
4. B is 1 minus {ppa2:.4f} ÷ {ppa1:.4f} = **{val * 100:.1f}% cheaper** per square inch

At A's price per square inch, a fair price for the 16-inch would be {fair16:.2f}, so paying 18 saves {fair16 - p2:.2f}. Two 12-inch pizzas give {two12:.0f} in² for 24, which is more food than one 16-inch but costs 6 more.

## Fair price by size (matching 12 inches for 12) and topped share

| Diameter | Area | Same value price | Share inside a 1 in crust |
|---|---|---|---|
{frows}
If a menu price is below the middle column, that size is better value than the 12-inch. The last column shows why big pizzas feel more filling: more of the area sits inside the crust.

## Ordering for a group

Plan by area, not by number of pizzas. A hungry adult eats about three slices of a 14-inch pizza, roughly 58 in². Multiply by the number of people and divide by the area of the size you are ordering, then round up.

## Common mistakes

- **Comparing diameters instead of areas.** 16 inches is only a third more than 12 inches across but about {more * 100:.0f}% more pizza.
- **Assuming two smalls equal one large.** Two 8-inch pizzas have 101 in², just half of one 16-inch.
- **Mixing inches and centimetres.** A "30 cm" pizza is about 11.8 in, not 12; enter both sizes in the same unit.
- **Treating a square pizza as round.** Use side × side; a {sq_side:.1f} inch square has the same area as a 16-inch round pizza.
- **Ignoring delivery fees and deals.** A per-order fee makes one large order cheaper than several small ones.
''',
     faq_add=[('How do I compare a square or rectangular pizza with a round one?',
               f'Work out the rectangle as length × width and compare it with π × radius² of the round one. A 16-inch round pizza has about {a2:.0f} in², the same as a {sq_side:.1f}-inch square.'),
              ('What price would make the larger pizza a fair deal?',
               f'Multiply the smaller pizza\'s price per square inch by the larger area. With 12 inches for 12, a fair 16-inch price is {fair16:.2f}.')])

print('done', len(__import__('inplace').DONE))

# ======================================================================= SECTION _expand_c14.py
"""Expand (2026-12-07), section c14: food/food-cost, food/party-drinks, food/liquid-weight, food/oven-temperature,
food/grams-to-cups, food/bakers-percentage, food/cooking-converter.
Rewrites thin intros as 2 short paragraphs, adds worked examples from the default inputs, practice notes,
computed reference tables, Common mistakes and FAQs. Every number is computed here. Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-07'


def c(x, d=0):
    return f"{x:,.{d}f}"


CUP = 236.5882365      # US cup, mL
TBSP = CUP / 16
TSP = TBSP / 3
FLOZ = CUP / 8

# ---------------------------------------------------------------- Food cost
tc, n, fc = 36.0, 12, 0.30
cps = tc / n
price = cps / fc
assert abs(cps - 3) < 1e-12 and abs(price - 10) < 1e-12
rise_rows = ''
for r in [0, 5, 10, 15, 20]:
    nc = cps * (1 + r / 100)
    rise_rows += f"| {r}% | {nc:.2f} | {nc / price * 100:.1f}% | {nc / fc:.2f} |\n"
nc10 = cps * 1.10
assert abs(nc10 / price * 100 - 33.0) < 1e-9
# weekly volume view
covers = 80
gp_week = (price - cps) * covers
gp_week_10 = (price - nc10) * covers
lost = gp_week - gp_week_10
assert abs(lost - 24.0) < 1e-9

edit('food/food-cost', date=U,
     body_add=f'''## Worked example: a supplier price rise

The lasagne still sells at {price:.2f}, but the cheese and mince go up so the whole recipe costs 10% more. The plate cost becomes {cps:.2f} × 1.10 = **{nc10:.2f}**, and the food cost rises to {nc10:.2f} ÷ {price:.2f} = **{nc10 / price * 100:.1f}%**. To get back to 30% the price must move to {nc10:.2f} ÷ 0.30 = **{nc10 / fc:.2f}**.

If the kitchen sells {covers} portions a week and leaves the price alone, gross profit falls from {gp_week:.2f} to {gp_week_10:.2f}, a loss of {lost:.2f} a week on one dish.

| Ingredient cost rise | New plate cost | Food cost at {price:.2f} | Price to hold 30% |
|---|---|---|---|
{rise_rows}
## How kitchens use plate costing

Most restaurants keep a costing sheet for every dish: each ingredient with its purchase price, usable yield and the weight that goes on the plate. The sheet total is the figure entered here as the recipe cost. Head chefs review the sheets when invoices change, and owners compare the theoretical food cost with the actual figure from stock counts (opening stock plus purchases minus closing stock, divided by food sales). A gap of more than two or three points usually means waste, over portioning or theft rather than a pricing problem.
''',
     faq_add=[('How does a supplier price rise change my food cost?',
               f'Food cost rises in the same proportion as the plate cost. A 10% rise on a {cps:.2f} plate sold at {price:.2f} moves food cost from 30% to {nc10 / price * 100:.0f}%, and the price must rise to {nc10 / fc:.2f} to hold 30%.'),
              ('What is the difference between theoretical and actual food cost?',
               'Theoretical food cost comes from recipe costing sheets like this calculator. Actual food cost comes from stock counts and invoices. The difference shows waste, over portioning and errors in the recipes.')])

# ---------------------------------------------------------------- Party drinks
g, h = 50, 4
d = math.ceil(g * (2 + (h - 1)))
ice = g * 0.7
wat = g * 0.5
assert d == 250 and abs(ice - 35) < 1e-9 and abs(wat - 25) < 1e-9
beer = d * 0.40
wine = d * 0.30
spir = d * 0.15
soft = d * 0.15
cases = math.ceil(beer / 24)
wb = math.ceil(wine / 5)
shots_per = 750 / 45
sb = math.ceil(spir / shots_per)
soft_l = math.ceil(soft) * 0.25
sbot = math.ceil(soft_l / 2)
ice_bags = math.ceil(ice / 5)
assert (beer, cases, wb, sb, ice_bags) == (100, 5, 15, 3, 7)
assert abs(soft_l - 9.5) < 1e-9 and sbot == 5
irows = ''
for gg in [20, 30, 50, 75, 100, 150]:
    irows += f"| {gg} | {gg * 0.7:.0f} kg | {math.ceil(gg * 0.7 / 5)} | {gg * 0.5:.0f} L | {math.ceil(gg * 0.5 / 1.5)} |\n"

edit('food/party-drinks', date=U,
     intro=("Drinks planning comes down to guests, hours and a rule for how fast people drink. "
            "This party drinks calculator uses 2 drinks per guest in the first hour and 1 per hour after, then adds ice and drinking water.\n\n"
            "Hosts, wedding planners and office event organisers use it to write a shopping list, "
            "avoid running dry halfway through the evening and stop over buying stock that has to be stored or returned."),
     phrase='party drinks calculator',
     body_add=f'''## Worked example: 50 guests for 4 hours

1. Drinks = 50 × (2 + 3) = **{d}**
2. Ice = 50 × 0.7 kg = **{ice:.0f} kg**, which is {ice_bags} bags of 5 kg
3. Water = 50 × 0.5 L = **{wat:.0f} L**

Splitting the {d} drinks with the mix above gives a shopping list:

- Beer, 40%: {beer:.0f} bottles or cans, so **{cases} cases of 24**
- Wine, 30%: {wine:.0f} glasses at 5 per bottle, so **{wb} bottles**
- Spirits, 15%: {spir:.1f} shots at about {shots_per:.1f} per 750 mL bottle, so **{sb} bottles** plus mixers
- Soft drinks, 15%: {math.ceil(soft)} glasses of 250 mL is {soft_l:.1f} L, so **{sbot} bottles of 2 L**

## Ice and water by guest count

| Guests | Ice | 5 kg bags | Drinking water | 1.5 L bottles |
|---|---|---|---|---|
{irows}
## Planning in practice

Caterers adjust the base rule for the crowd. Daytime events and family gatherings drink less alcohol and far more soft drinks, while a summer garden party needs extra ice and water. Many shops take back unopened cases, so it is cheaper to buy slightly more than to send someone out mid party. Keep at least one in four drinks alcohol free, and make sure drivers have something better than tap water.

## Common mistakes

- **Counting children as drinkers.** Count them separately for juice and water, or the beer and wine totals come out far too high.
- **Forgetting ice for chilling.** The 0.7 kg per guest is for glasses. A tub of bottles needs roughly its own weight in ice again.
- **Buying spirits without mixers.** Each spirit shot needs 150 to 200 mL of tonic, cola or juice.
- **Using the rule for a very long event.** After about 5 hours people slow down, so trim the later hours rather than adding a full drink per guest each hour.
- **Ignoring the weather.** Hot days push soft drink and water use up sharply.
''',
     faq_add=[('How many cases of beer do I need for 50 guests?',
               f'For a 4 hour party with 40% of drinks as beer, about {beer:.0f} bottles, which is {cases} cases of 24.'),
              ('How much ice do I need for 100 guests?',
               'About 70 kg for drinks, or 14 bags of 5 kg, plus extra if you chill bottles in tubs or the day is hot.')])

# ---------------------------------------------------------------- Liquid weight
liquids = [('Water', 1.0), ('Milk', 1.03), ('Vegetable oil', 0.92), ('Honey', 1.42), ('Maple syrup', 1.32), ('Heavy cream', 0.99)]
v = 250
m_w = v * 1.0
assert m_w == 250
hon_ml = 100 / 1.42
oil_ml = 100 / 0.92
assert abs(hon_ml - 70.4) < 0.05 and abs(oil_ml - 108.7) < 0.05
lrows = ''.join(f"| {nm} | {TBSP * r:.1f} g | {100 * r:.0f} g | {1000 * r:,.0f} g | {100 / r:.1f} mL |\n" for nm, r in liquids)
same = ', '.join(f"{nm.lower()} {v * r:.1f} g" for nm, r in liquids[1:])

edit('food/liquid-weight', date=U,
     intro=("A cup of honey weighs far more than a cup of oil because every liquid has its own density. "
            "This liquid volume to weight calculator multiplies millilitres, cups or spoons by the density of the liquid you pick to give grams, and works backwards from grams to volume.\n\n"
            "Bakers following recipes in grams, cooks scaling sauces and anyone with only a measuring jug or only a scale use it to switch between the two."),
     phrase='liquid volume to weight calculator',
     body_add=f'''## Worked example with the default values

250 mL of water at 1.00 g/mL weighs 250 × 1.00 = **{m_w:.0f} g**. Keeping the same 250 mL and changing the liquid gives {same}.

Working backwards, a recipe asking for 100 g of honey needs 100 ÷ 1.42 = **{hon_ml:.1f} mL**, and 100 g of oil needs 100 ÷ 0.92 = **{oil_ml:.1f} mL**.

## Weight of common measures

| Liquid | 1 tbsp ({TBSP:.1f} mL) | 100 mL | 1 litre | Volume of 100 g |
|---|---|---|---|---|
{lrows}
## Using a scale instead of a jug

Put the bowl on the scale, press tare, and pour until the display reads the weight. This is faster than a jug for sticky syrups, avoids reading a meniscus and leaves one less thing to wash. Many bread recipes give water in grams for this reason, since 1 mL of water is 1 g.

## Common mistakes

- **Treating every liquid as water.** Weighing 250 g of honey when the recipe means 250 mL adds about 30% less honey than intended.
- **Mixing US and metric cups.** A US cup is {CUP:.1f} mL and a metric cup 250 mL, a difference of {(250 / CUP - 1) * 100:.1f}%.
- **Measuring crystallised honey.** Set honey traps air and weighs less per spoon; warm it gently first or weigh it.
- **Reading the jug from above.** Read the level at eye level, at the bottom of the curved surface.
''',
     faq_add=[('How many mL is 100 g of oil?',
               f'About {oil_ml:.0f} mL, because vegetable oil weighs about 0.92 g per mL.'),
              ('How much does a tablespoon of honey weigh?',
               f'About {TBSP * 1.42:.0f} g for a US tablespoon of {TBSP:.1f} mL at 1.42 g/mL.')])

# ---------------------------------------------------------------- Oven temperature
C0 = 180
F0 = C0 * 9 / 5 + 32
fan0 = C0 - 20
gm0 = (F0 - 250) / 25
assert F0 == 356 and fan0 == 160 and abs(gm0 - 4.24) < 1e-9
F2 = 425
C2 = (F2 - 32) * 5 / 9
assert abs(C2 - 218.33) < 0.01
orows = ''
for F in range(275, 476, 25):
    cc = (F - 32) * 5 / 9
    orows += f"| {F} °F | {cc:.1f} °C | {(F - 250) / 25:.0f} | {cc - 20:.0f} °C |\n"

edit('food/oven-temperature', date=U,
     intro=("Recipes give oven heat in Celsius, Fahrenheit or gas marks, and fan ovens run hotter than the dial suggests. "
            "This oven temperature calculator converts a conventional setting to Fahrenheit, the fan oven equivalent and an approximate gas mark.\n\n"
            "Home bakers following recipes from another country, cooks with a new fan oven and anyone reading an old family recipe use it to bake at the heat the recipe writer intended."),
     phrase='oven temperature calculator',
     body_add=f'''## Worked example with the default values

A recipe says 180 °C in a conventional oven.

1. Fahrenheit = 180 × 9 ÷ 5 + 32 = **{F0:.0f} °F**, which recipes round to 350 °F
2. Fan oven = 180 - 20 = **{fan0} °C**
3. Gas mark = ({F0:.0f} - 250) ÷ 25 = **{gm0:.2f}**, so gas mark 4

Going the other way, an American recipe at 425 °F is ({F2} - 32) × 5 ÷ 9 = **{C2:.1f} °C**. Recipes round this to 220 °C, which is 200 °C fan or gas mark 7.

## Exact conversions in 25 °F steps

| °F | °C (exact) | Gas mark | Fan °C |
|---|---|---|---|
{orows}
The gas mark rule (°F minus 250, divided by 25) only holds from gas mark 1 upward. Below that, gas ½ is about 120 °C and gas ¼ about 110 °C.

## Preheating and pans

Most ovens need 10 to 15 minutes to reach temperature, longer with a baking stone. Dark metal and glass dishes absorb more heat, so many bakers lower the setting by about 15 °C (25 °F) when using them.

## Common mistakes

- **Reducing twice for a fan oven.** If the recipe already gives a fan temperature, do not take another 20 °C off.
- **Using the exact figure instead of the recipe's round number.** 180 °C and 350 °F are treated as the same setting; nobody sets 356 °F.
- **Applying the gas mark formula at low heat.** It gives gas 0 at 250 °F, which is really gas ½.
- **Opening the door often.** Each opening can drop the temperature by 10 to 25 °C and slows rising cakes.
- **Trusting the dial.** Check with an oven thermometer before blaming the conversion.
''',
     faq_add=[('What is 425 °F in Celsius?',
               f'{C2:.1f} °C, usually written as 220 °C, which is about 200 °C in a fan oven and gas mark 7.'),
              ('What gas mark is 350 °F?',
               'Gas mark 4, which is 180 °C conventional or about 160 °C fan.')])

# ---------------------------------------------------------------- Grams to cups
dflour, gr = 120, 250
cups = gr / dflour
tb = cups * 16
assert abs(cups - 2.0833) < 1e-4 and abs(tb - 33.33) < 0.01
extra_tb = (cups - 2) * 16
assert abs(extra_tb - 1.333) < 0.001
ing = [('Flour', 120), ('Sugar', 200), ('Butter', 227), ('Milk', 245)]
grows = ''
for w in [50, 100, 125, 200, 250, 500]:
    grows += f"| {w} g | " + ' | '.join(f"{w / dd:.2f}" for _, dd in ing) + ' |\n'
f500 = 500 / 120
s100 = 100 / 200
scoop = 140
err = (scoop / 120 - 1) * 100
assert abs(err - 16.7) < 0.05

edit('food/grams-to-cups', date=U, allow_featured=True,
     intro=("A cup of flour weighs much less than a cup of sugar, so a gram amount turns into a different number of cups for each ingredient. "
            "This grams to cups calculator uses typical weights per US cup to convert both ways and gives the tablespoon equivalent.\n\n"
            "Home bakers using a recipe written in grams without a scale, or a cups recipe with one, use it to measure "
            "flour, sugar, butter and liquids without guessing."),
     phrase='grams to cups calculator',
     body_add=f'''## Worked example with the default values

The recipe needs 250 g of all-purpose flour. At 120 g per cup:

1. Cups = 250 ÷ 120 = **{cups:.3f} cups**
2. Tablespoons = {cups:.3f} × 16 = **{tb:.1f} tbsp**
3. In practice that is 2 level cups plus ({cups:.3f} - 2) × 16 = **{extra_tb:.1f} tbsp**

If the same flour were scooped straight from the bag at about {scoop} g per cup, 2 cups plus a spoon would hold roughly {err:.0f}% more flour than the recipe wants.

## Common recipe weights in cups

| Weight | Flour | Sugar | Butter | Milk |
|---|---|---|---|---|
{grows}
## How to fill a cup for these figures

The 120 g flour figure assumes spooned and levelled: stir the flour, spoon it into a dry measuring cup until heaped, then sweep the top flat with a knife. Brown sugar is pressed into the cup. Liquids go in a jug read at eye level, not in a dry cup filled to the brim.

## Common mistakes

- **Scooping flour with the cup.** It packs the flour and can add 15 to 20% more than the recipe expects.
- **Using one weight for every ingredient.** 250 g is about 2 cups of flour but only 1.25 cups of sugar.
- **Mixing US and metric cups.** A metric cup holds 250 mL, about 6% more than a US cup.
- **Loose brown sugar.** Recipes mean packed brown sugar unless they say otherwise.
- **Converting butter by volume when it is sold by weight.** Weigh it, or use the 113 g stick markings.
''',
     faq_add=[('How many cups is 500 g of flour?',
               f'About {f500:.2f} cups at 120 g per cup, so 4 cups plus about {(f500 - 4) * 16:.1f} tablespoons.'),
              ('How many cups is 100 g of sugar?',
               f'{s100:.2f} cup of granulated sugar, at 200 g per cup.')])

# ---------------------------------------------------------------- Baker's percentage
f, hp, sp, yp = 500, 0.70, 0.02, 0.01
w, s, y = f * hp, f * sp, f * yp
tot = f + w + s + y
assert (round(w, 9), round(s, 9), round(y, 9), round(tot, 9)) == (350, 10, 5, 865)
# pizza dough for 4 balls of 250 g at 65%, 2.8%, 0.2%
balls, bw = 4, 250
pz = (0.65, 0.028, 0.002)
pflour = balls * bw / (1 + sum(pz))
pw, ps, py = (pflour * p for p in pz)
assert abs(pflour + pw + ps + py - 1000) < 1e-9
# levain
lev = 100
true_f = f + lev / 2
true_w = w + lev / 2
true_h = true_w / true_f * 100
assert abs(true_h - 72.73) < 0.01
hrows = ''.join(f"| {hh}% | {f * hh / 100:.0f} g | {f + f * hh / 100 + s + y:.0f} g |\n" for hh in range(55, 90, 5))

edit('food/bakers-percentage', date=U,
     intro=("In baker's percentage every ingredient is written as a share of the flour weight, with flour fixed at 100%. "
            "This baker's percentage calculator turns flour weight, hydration, salt and yeast percentages into gram weights and a total dough weight.\n\n"
            "Home bread bakers, pizza makers and bakery staff use it to scale a formula up or down without "
            "changing the dough, and to compare hydration between recipes at a glance."),
     phrase="baker's percentage calculator",
     body_add=f'''## Worked example with the default values

500 g of flour at 70% hydration, 2% salt and 1% instant yeast:

1. Water = 500 × 0.70 = **{w:.0f} g**
2. Salt = 500 × 0.02 = **{s:.0f} g**
3. Yeast = 500 × 0.01 = **{y:.0f} g**
4. Total dough = 500 + {w:.0f} + {s:.0f} + {y:.0f} = **{tot:.0f} g**

## Worked example: four pizza balls

For 4 balls of 250 g at 65% hydration, 2.8% salt and 0.2% yeast, the total percentage is 167.0%, so flour = 1,000 ÷ 1.670 = **{pflour:.0f} g**, water **{pw:.0f} g**, salt **{ps:.1f} g** and yeast **{py:.1f} g**. Weigh the salt and yeast on a scale that reads to 0.1 g, since a spoon cannot measure 1.2 g reliably.

## Water and dough weight for 500 g flour

| Hydration | Water | Total dough (2% salt, 1% yeast) |
|---|---|---|
{hrows}
## Adding a levain

A 100 g levain at 100% hydration holds 50 g of flour and 50 g of water. Added to the default dough, the true totals are {true_f:.0f} g flour and {true_w:.0f} g water, so the real hydration is {true_h:.1f}%, not 70%.

## Common mistakes

- **Taking percentages of the total dough.** Every percentage is of the flour only; flour is always 100%.
- **Leaving the levain out of hydration.** As above, a 100 g starter adds almost 3 points of hydration.
- **Treating milk as water.** Whole milk is about 87% water, so 100 g of milk adds roughly 87 g of water to the hydration.
- **Swapping yeast types at the same percentage.** Active dry yeast needs about 25% more weight than instant yeast.
- **Measuring tiny amounts by spoon.** Salt and yeast at 1 to 2% are only a few grams in a home batch.
''',
     faq_add=[('Does milk count toward hydration?',
               'Mostly. Whole milk is about 87% water, so count about 87% of its weight as water when working out hydration.'),
              ('How do I scale a dough to a target weight?',
               f'Add up all the percentages, divide the target dough weight by that total, and the result is the flour weight. For the default formula the total is 173%, so 1,000 g of dough needs {1000 / 1.73:.0f} g of flour.')])

# ---------------------------------------------------------------- Cooking converter
v0 = 1
ml = v0 * CUP
assert abs(ml - 236.588) < 0.001 and abs(ml / TBSP - 16) < 1e-9 and abs(ml / TSP - 48) < 1e-9
mc = ml / 250
assert abs(mc - 0.9464) < 0.0001
q34 = 0.75 * CUP
au_tb = ml / 20
crows = ''
for lab, fr in [('1/8 cup', 1 / 8), ('1/4 cup', 1 / 4), ('1/3 cup', 1 / 3), ('1/2 cup', 1 / 2), ('2/3 cup', 2 / 3),
                ('3/4 cup', 3 / 4), ('1 1/2 cups', 1.5), ('2 cups', 2)]:
    mm = fr * CUP
    crows += f"| {lab} | {mm:.1f} mL | {fr * 16:g} tbsp | {fr * 48:g} tsp | {mm / 250:.2f} |\n"

edit('food/cooking-converter', date=U, allow_featured=True,
     intro=("Recipes measure liquids in US cups, millilitres, tablespoons, teaspoons and fluid ounces, and the cup itself differs between countries. "
            "This cooking measurement calculator converts any one of these units into all the others at once.\n\n"
            "Home cooks using recipes from American, British or Australian sources, and bakers converting a recipe "
            "for a jug marked in millilitres, use it to keep quantities right."),
     phrase='cooking measurement calculator',
     body_add=f'''## Worked example with the default values

1 US cup converts to:

- Millilitres: **{ml:.2f} mL**
- Tablespoons: {ml:.2f} ÷ {TBSP:.2f} = **16 tbsp**
- Teaspoons: **48 tsp**
- Fluid ounces: **8 US fl oz**
- Metric cups: {ml:.2f} ÷ 250 = **{mc:.3f}**

So a metric cup holds about {(1 / mc - 1) * 100:.1f}% more than a US cup. A recipe asking for 3/4 US cup needs {q34:.1f} mL, which is a little under 3/4 of a metric cup. In Australian 20 mL tablespoons, 1 US cup is only {au_tb:.1f} tablespoons.

## US cup fractions

| US measure | Millilitres | Tablespoons | Teaspoons | Metric cups |
|---|---|---|---|---|
{crows}
## Which measures a recipe uses

American recipes use US cups and spoons. Australian, New Zealand and Canadian recipes use 250 mL cups, and Australian tablespoons are 20 mL. Older British recipes may use a 284 mL cup or imperial pints of 568 mL, while modern British recipes mostly use grams and millilitres. For small amounts the differences hardly matter, but in baking a whole cup of liquid out by 13 mL can change a batter.

## Common mistakes

- **Using an Australian tablespoon for a US recipe.** It holds 20 mL, a third more than a US tablespoon, which matters for salt and baking powder.
- **Confusing fluid ounces with ounces of weight.** A fluid ounce is volume; 8 fl oz of honey weighs far more than 8 oz.
- **Converting a UK pint as a US pint.** 568 mL against 473 mL is a 20% difference.
- **Using heaped spoons.** Spoon measures in recipes are level unless stated.
- **Using a dessert spoon as a tablespoon.** A dessert spoon is about 10 mL.
''',
     faq_add=[('How many tablespoons are in 1/4 cup?',
               f'4 US tablespoons, which is {CUP / 4:.1f} mL.'),
              ('Is a fluid ounce the same as an ounce of weight?',
               f'No. A US fluid ounce is {FLOZ:.2f} mL of volume. Only for water does it weigh close to an ounce (about {FLOZ:.1f} g against 28.35 g).')])

print('done', len(__import__('inplace').DONE))

# ======================================================================= SECTION _expand_c15.py
"""Expand (2026-12-07), section c15: food/meat-per-person, food/cake-pan, food/rice-water, food/brine,
food/yeast-converter, food/sugar-to-honey, food/turkey-cooking-time.
Rewrites each intro as 2 short paragraphs, adds worked examples, practice notes, computed reference tables,
Common mistakes and FAQs. Every number is computed here from each page's default inputs and equations.
Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-07'
LB = 0.45359237
CUP = 236.5882365  # US cup, mL


def c(x, d=0):
    return f"{x:,.{d}f}"


# ---------------------------------------------------------------- Meat per person
a, k, per, y = 12, 4, 0.25, 0.60
eq = a + k / 2
ck = eq * per
raw = ck / y
assert eq == 14 and abs(ck - 3.5) < 1e-12 and abs(raw - 5.8333) < 1e-3
extra = raw * 1.15
# split the same 3.5 kg cooked across two meats
ck_b, ck_c = ck * 0.6, ck * 0.4
raw_b, raw_c = ck_b / 0.55, ck_c / 0.75
assert abs(ck_b - 2.1) < 1e-12 and abs(ck_c - 1.4) < 1e-12
mrows = ''
for guests in (10, 20, 30, 50):
    ckg = guests * 0.25
    mrows += (f"| {guests} adults | {ckg:.1f} kg | {ckg / 0.75:.1f} kg | {ckg / 0.60:.1f} kg | "
              f"{ckg / 0.55:.1f} kg |\n")

edit('food/meat-per-person', date=U,
     intro=("Buying meat for a crowd is a balance between running out and throwing food away. This meat per person "
            "calculator turns adults, children, appetite and cooked yield into the cooked weight to serve and the raw "
            "weight to buy.\n\n"
            "Hosts use it before a barbecue or family party, and caterers use it to price a menu, because slow-cooked "
            "cuts like brisket lose far more weight than chicken breast."),
     phrase='meat per person calculator',
     body_add=f'''## Worked example: a barbecue for 12 adults and 4 children

Using the default inputs, with a standard appetite of 250 g cooked per adult and a 60% cooked yield:

1. Children count as half an adult, so the party eats like 12 + 4 / 2 = **{eq:.0f} adults**.
2. Cooked meat needed = {eq:.0f} × 0.25 kg = **{ck:.1f} kg**.
3. Raw meat to buy = {ck:.1f} / 0.60 = **{raw:.2f} kg**.
4. With 15% extra for second helpings, the order becomes {extra:.2f} kg.

Most barbecues serve more than one meat. If {ck:.1f} kg cooked is split 60% brisket and 40% boneless chicken, the brisket share is {ck_b:.1f} kg cooked, or {raw_b:.2f} kg raw at a 55% yield, and the chicken share is {ck_c:.1f} kg cooked, or {raw_c:.2f} kg raw at 75%. That is {raw_b + raw_c:.2f} kg in total, close to the single-meat answer because the two yields average out near 60%.

## Raw meat to buy by party size (250 g cooked per adult)

| Guests | Cooked meat | Raw at 75% (chicken breast) | Raw at 60% (pork shoulder) | Raw at 55% (brisket) |
|---|---|---|---|---|
{mrows}
## Planning in practice

Order slow-cooked cuts by raw weight, because the butcher sells them raw, but plan plates by cooked weight. Brisket and pork shoulder are usually smoked whole, so round up to the next whole cut rather than buying an exact figure. For a buffet with several meats, the total cooked weight per adult stays about the same; it is shared between the dishes, not added up.

## Common mistakes

- **Using cooked weights as the shopping list.** A 3.5 kg cooked target means nearly 6 kg of raw brisket, not 3.5 kg.
- **Counting children as adults.** Young children eat roughly half a portion, which can cut a large order by 10% or more.
- **Ignoring bone weight.** Bone-in ribs and whole chickens need far more raw weight per person than the boneless yields in the calculator.
- **Planning a full portion of every meat at a buffet.** Two meats at 250 g each doubles the order for the same appetite.
- **Forgetting the cooking time of big cuts.** A whole brisket can take 10 to 14 hours, so buying more than the smoker holds causes problems on the day.
''',
     faq_add=[('How much brisket should I buy for 20 people?',
               f'At 250 g cooked per adult and a 55% yield, 20 adults need 5 kg cooked, which is about {5 / 0.55:.1f} kg of raw untrimmed brisket.'),
              ('How do I split the meat between two dishes?',
               'Keep the total cooked weight per adult the same and share it between the meats, then divide each share by that meat\'s own cooked yield to get the raw weight.')])

# ---------------------------------------------------------------- Cake pan
RND = math.pi / 4
assert abs(RND - 0.785398) < 1e-6
kf = 25 ** 2 / 20 ** 2
assert abs(kf - 1.5625) < 1e-12
a20, a25 = RND * 20 ** 2, RND * 25 ** 2
batter20 = 900.0  # g batter for a 20 cm round
batter25 = batter20 * kf
eggs20 = 3
eggs25 = eggs20 * kf
# square equivalent of a 25 cm round
sq_eq = math.sqrt(a25)
# depth with same batter
d20 = 4.0
d_in_25 = d20 / kf
crow = ''
for dr in (15, 18, 20, 23, 25, 28, 30):
    ar = RND * dr ** 2
    crow += f"| {dr} cm round | {ar:.0f} cm² | {ar / a20:.2f} | {math.sqrt(ar):.1f} cm square |\n"

edit('food/cake-pan', date=U,
     intro=("When a recipe was written for one tin and you own another, the batter has to be scaled to the new pan. "
            "This cake pan size calculator compares the areas of round and square tins and gives the factor to "
            "multiply every ingredient by.\n\n"
            "Home bakers use it to move a family recipe into a bigger tin, and small cake businesses use it to price "
            "tiers, since a modest change in diameter changes the batter a lot."),
     phrase='cake pan size calculator',
     body_add=f'''## Worked example: 20 cm round to 25 cm round

With the default inputs, both tins are round:

1. Area of the 20 cm tin = 0.7854 × 20² = **{a20:.1f} cm²**.
2. Area of the 25 cm tin = 0.7854 × 25² = **{a25:.1f} cm²**.
3. Multiply ingredients by {a25:.1f} / {a20:.1f} = **{kf:.4f}**, shown as 1.56.

If the original recipe makes {batter20:.0f} g of batter with {eggs20} eggs, the larger tin needs {batter25:.0f} g of batter and {eggs25:.2f} eggs. Round to 5 eggs, or beat 5 eggs and weigh out about {eggs25 * 50:.0f} g at 50 g each. If you kept the original batter, it would sit only {d_in_25:.2f} cm deep instead of {d20:.0f} cm and bake into a thin, dry layer.

## Pan size scaling table (relative to a 20 cm round)

| Pan | Area | Factor vs 20 cm round | Square tin of equal area |
|---|---|---|---|
{crow}
A 25 cm round holds the same as a {sq_eq:.1f} cm square, so a 22 cm square tin is a close swap.

## Using the factor in practice

Multiply every ingredient, including raising agents and salt, by the same factor. For factors above about 1.5, bake in the larger tin at the same temperature but expect 10 to 20 minutes more for a deep cake. For tiered cakes, scale each tier separately from its own tin and total the batter before mixing.

## Common mistakes

- **Scaling by diameter instead of area.** A 25 cm tin is 25% wider than a 20 cm one but holds 56% more batter.
- **Treating a square and a round of the same size as equal.** A square tin has about 27% more area than a round of the same width.
- **Ignoring depth.** The factor assumes the same batter depth; a deeper tin of the same diameter needs more batter.
- **Rounding eggs down every time.** Losing half an egg in a large cake makes it drier; weigh beaten egg instead.
- **Keeping the original baking time.** A much bigger or deeper cake needs longer, so test with a skewer.
''',
     faq_add=[('How much batter goes in a 25 cm round tin?',
               f'About {kf:.2f} times the batter for a 20 cm round. A recipe making {batter20:.0f} g of batter for 20 cm becomes about {batter25:.0f} g for 25 cm.'),
              ('What size square tin equals a 25 cm round tin?',
               f'A square of about {sq_eq:.1f} cm has the same area, so a 22 cm square tin is the closest common size.')])

# ---------------------------------------------------------------- Rice water
rc_cups, ratio = 2.0, 1.5
wc = rc_cups * ratio
rc_m3 = rc_cups * CUP / 1e6
serv = rc_m3 / 0.0001182941
assert wc == 3.0 and abs(serv - 4.0) < 1e-3
rc_ml, wc_ml = rc_cups * CUP, wc * CUP
rice_g = rc_cups * 185  # basmati about 185 g per US cup
cooked_cups = rc_cups * 3
rrows = ''
for name, r in [('Basmati', 1.5), ('Jasmine', 1.25), ('Long-grain white', 2.0), ('Short-grain / sushi', 1.2),
                ('Brown rice', 2.25), ('Wild rice', 3.0)]:
    rrows += f"| {name} | {r} | {r * 1:.2f} cups | {r * 2:.2f} cups | {r * 4:.1f} cups | {r * CUP * 2:.0f} mL |\n"

edit('food/rice-water', date=U,
     intro=("Too little water leaves rice hard in the middle and too much turns it sticky. This rice to water ratio "
            "calculator multiplies the amount of rice by the right ratio for the variety and estimates how many "
            "servings it makes.\n\n"
            "Home cooks use it when switching between basmati, jasmine and brown rice, and hostel or canteen cooks use "
            "it to scale a pot for a larger group without guessing the water."),
     phrase='rice to water ratio calculator',
     body_add=f'''## Worked example: 2 cups of basmati

With the default inputs:

1. Water = 2 cups × 1.5 = **{wc:.0f} cups**.
2. In millilitres, 2 US cups of rice is {rc_ml:.0f} mL and the water is {wc_ml:.0f} mL.
3. Servings = 2 cups / 0.5 cup per serving = **{serv:.0f} servings**.

Two cups of basmati weighs roughly {rice_g:.0f} g and cooks to about {cooked_cups:.0f} cups of rice. If you soaked the rice for 30 minutes, start with slightly less water, about 2¾ cups, because the grains have already absorbed some.

## Water for common amounts of rice

| Rice | Ratio | 1 cup rice | 2 cups rice | 4 cups rice | Water for 2 cups (mL) |
|---|---|---|---|---|---|
{rrows}
The long-grain white option in the calculator uses 2 cups of water, which suits an open pan or a softer result; with a tight lid, 1.5 to 1.75 cups is usually enough.

## Cooking by the absorption method

Bring rice and measured water to a boil, cover tightly, drop to the lowest heat and leave the lid on until the time is up. Lifting the lid lets steam escape, which is the water the ratio was counting on. In a wide pan more water evaporates, so very large batches cooked in a wide pot can need a little less water per cup than small ones in a deep pot.

## Common mistakes

- **Mixing cup sizes.** A rice cooker cup is about 180 mL, smaller than a US cup of {CUP:.0f} mL; use the same cup for rice and water.
- **Using the white rice ratio for brown rice.** Brown rice keeps its bran and needs more water and about three times the cooking time.
- **Not adjusting after soaking.** Soaked basmati needs less water, or it turns soft.
- **Scaling the water straight up for big pots.** In large batches evaporation is a smaller share, so reduce the ratio slightly.
- **Stirring during cooking.** Stirring releases starch and makes the rice gluey.
''',
     faq_add=[('How many millilitres of water for 2 cups of basmati rice?',
               f'About {wc_ml:.0f} mL, which is 3 US cups. Use about 50 mL less if the rice was soaked first.'),
              ('Do I need more water when cooking a large batch of rice?',
               'Not in proportion. Less water is lost to steam per cup of rice in a big pot, so many cooks cut the ratio slightly for large batches.')])

# ---------------------------------------------------------------- Brine
w, p = 1000.0, 0.05
s = w * p
sg = s / 2
assert s == 50 and sg == 25
pct_total = s / (w + s) * 100
assert abs(pct_total - 4.762) < 1e-3
# a 3 L bucket for a turkey
w3 = 3000.0
s3, sg3 = w3 * p, w3 * p / 2
# converting a 5% of-water brine to a 2% of-total ferment for 800 g cabbage plus 200 g water
veg = 800.0
salt_ferm = veg * 0.02
brows = ''
for pc in (2, 3, 3.5, 5, 6, 8, 10):
    sw = 1000 * pc / 100
    brows += f"| {pc}% | {sw:.0f} g | {sw / (1000 + sw) * 100:.2f}% | {sw * 4:.0f} g |\n"

edit('food/brine', date=U,
     intro=("A brine is salt dissolved in water, and its strength decides whether meat turns juicy, pickles ferment "
            "safely or food ends up far too salty. This brine calculator works out the salt for any weight of water "
            "and an optional sugar amount.\n\n"
            "Home cooks use it before brining a turkey or pork chops, and fermenters use it for sauerkraut and "
            "pickles, where a weak brine lets spoilage microbes grow."),
     phrase='brine calculator',
     body_add=f'''## Worked example: 1 litre of 5% brine

With the default inputs:

1. Salt = 1,000 g × 0.05 = **{s:.0f} g**.
2. Sugar (optional, half the salt) = {s:.0f} / 2 = **{sg:.0f} g**.
3. Measured against the total weight, the brine is {s:.0f} / {w + s:.0f} = {pct_total:.2f}% salt.

A 6 kg turkey usually needs about 3 litres of brine to cover it, so the same strength takes {s3:.0f} g of salt and {sg3:.0f} g of sugar. Dissolve the salt in about a litre of hot water, then add the rest as cold water or ice so the brine is fridge cold before the bird goes in.

## Salt by strength, with the percentage of total

| Strength (of water) | Salt per litre | Strength of total weight | Salt for 4 litres |
|---|---|---|---|
{brows}
For weak fermenting brines the two ways of stating strength differ by less than a tenth of a percent, but at 10% they differ by almost one percentage point.

## Brine for fermentation versus brining meat

Fermentation recipes often give salt as a percentage of the vegetables plus water. For dry-salted sauerkraut, 2% of the cabbage weight is standard, so {veg:.0f} g of shredded cabbage takes {salt_ferm:.0f} g of salt and no added water. Brining meat uses salt as a percentage of water only, with the meat held in the fridge at 4 °C or below.

## Common mistakes

- **Measuring salt by the spoon.** Table salt is about twice as dense as flaky kosher salt, so a spoon measure can double the strength.
- **Using iodised salt for ferments.** Iodine and anti-caking agents can cloud the brine; plain non-iodised salt works best.
- **Adding warm brine to raw meat.** Cool the brine fully first so the meat stays below 4 °C.
- **Brining pre-salted meat.** Many supermarket turkeys are already injected with a salt solution and turn too salty if brined again.
- **Reusing raw meat brine.** It carries raw meat juices and must be discarded.
''',
     faq_add=[('How much salt for 3 litres of 5% brine?',
               f'{s3:.0f} g of salt for 3,000 g of water, plus {sg3:.0f} g of sugar if the recipe uses it.'),
              ('Is a 5% brine 5% of the water or of the total?',
               f'This calculator uses 5% of the water weight. Measured against water plus salt, 50 g in 1,000 g of water is {pct_total:.2f}%.')])

# ---------------------------------------------------------------- Yeast
inst = 7.0
act = inst * 1.25
fresh = inst * 3
assert act == 8.75 and fresh == 21
# a recipe using 500 g flour at 1.4% instant yeast
flour = 500.0
inst_r = flour * 0.014
fresh_r = inst_r * 3
# 25 g fresh yeast block to dry
block = 25.0
inst_b = block / 3
act_b = inst_b * 1.25
yrows = ''
for g in (2, 3.5, 5, 7, 10, 14, 21):
    yrows += f"| {g} g | {g * 1.25:.2f} g | {g * 3:.1f} g | {g / 3.1:.2f} tsp |\n"

edit('food/yeast-converter', date=U,
     intro=("Bread recipes name one yeast, but the cupboard often holds another. This yeast converter calculator "
            "turns an amount of instant yeast into the matching active dry and fresh cake yeast, so the dough rises "
            "in the expected time.\n\n"
            "Home bakers use it when a recipe from another country calls for fresh yeast, and pizza makers use it to "
            "set small yeast amounts for long, cool fermentation."),
     phrase='yeast converter calculator',
     body_add=f'''## Worked example: one 7 g sachet

With the default input of 7 g of instant yeast:

1. Active dry = 7 × 1.25 = **{act:.2f} g**.
2. Fresh yeast = 7 × 3 = **{fresh:.0f} g**.

A common European block of fresh yeast weighs {block:.0f} g. Converting the other way, it matches {inst_b:.2f} g of instant or {act_b:.2f} g of active dry yeast. A loaf from {flour:.0f} g of flour at 1.4% instant yeast needs {inst_r:.1f} g instant, which becomes {fresh_r:.0f} g of fresh yeast.

## Yeast conversion table

| Instant | Active dry | Fresh (cake) | Instant in teaspoons |
|---|---|---|---|
{yrows}
Teaspoon values assume about 3.1 g of instant yeast per level teaspoon; weigh small amounts when you can.

## How bakers use the conversion

For a same-day loaf, convert directly. For an overnight rise in the fridge, many bakers use a third to a half of the converted amount, because time does the work of extra yeast. Very small amounts are easier to measure as fresh yeast, which is one reason pizza makers often prefer it.

## Common mistakes

- **Swapping teaspoons instead of grams.** Fresh yeast is moist and crumbly, so a spoon of it is not the same as a spoon of dry granules.
- **Adding instant yeast to very hot water.** Liquid above about 60 °C kills yeast of every type.
- **Assuming old active dry yeast is fine.** Proof it in warm water with sugar; if it does not foam in 10 minutes, replace it.
- **Using the full converted amount for a slow fridge rise.** The dough can over-proof and collapse.
- **Putting salt directly onto fresh yeast.** Strong salt contact draws water out of the cells; mix salt into the flour instead.
''',
     faq_add=[('How much dry yeast replaces a 25 g block of fresh yeast?',
               f'About {inst_b:.1f} g of instant yeast or {act_b:.1f} g of active dry yeast.'),
              ('How much yeast for 500 g of flour?',
               f'About 1 to 1.5% of the flour weight in instant yeast for a same-day loaf, for example {inst_r:.0f} g, which is {fresh_r:.0f} g fresh.')])

# ---------------------------------------------------------------- Sugar to honey
sc = 1.0
h = sc * 0.75
lr = sc * 0.25
soda = (sc * CUP / 1e6) / 0.0002365882365 * 0.25
assert h == 0.75 and lr == 0.25 and abs(soda - 0.25) < 1e-9
h_ml, lr_ml = h * CUP, lr * CUP
# weights: sugar about 200 g per cup, honey about 340 g per cup
sugar_g = 200.0
honey_g = h * 340
water_in_honey = honey_g * 0.17
srows = ''
for cups in (0.25, 0.5, 0.75, 1, 1.5, 2):
    srows += f"| {cups:g} cup | {cups * 0.75:.3g} cup | {cups * 0.75 * CUP:.0f} mL | {cups * 0.25 * CUP:.0f} mL | {cups * 0.25:.3g} tsp |\n"

edit('food/sugar-to-honey', date=U,
     intro=("Honey is sweeter than sugar and is about one sixth water, so a straight swap makes a wet, overly sweet "
            "bake. This sugar to honey substitution calculator gives the honey to use, how much to cut other "
            "liquids and the baking soda to add.\n\n"
            "Home bakers use it to reduce refined sugar in cakes and muffins, and cooks use it when honey or maple "
            "syrup is what the pantry has."),
     phrase='sugar to honey substitution calculator',
     body_add=f'''## Worked example: replacing 1 cup of sugar

With the default input of 1 cup of sugar:

1. Honey = 1 × 0.75 = **{h:.2f} cup** ({h_ml:.0f} mL).
2. Reduce other liquids by 1 × 0.25 = **{lr:.2f} cup** ({lr_ml:.0f} mL).
3. Baking soda = **{soda:.2f} teaspoon**.

By weight, a cup of granulated sugar is about {sugar_g:.0f} g and ¾ cup of honey is about {honey_g:.0f} g. About 17% of honey is water, so that honey brings in roughly {water_in_honey:.0f} g of water, which is why the milk or water in the recipe is cut. Then lower the oven by about 15 °C (25 °F).

## Substitution table

| Sugar in recipe | Honey | Honey (mL) | Reduce liquids by | Baking soda |
|---|---|---|---|---|
{srows}
## When the swap works best

Honey suits moist bakes such as muffins, quick breads, granola bars and dense cakes, where its moisture is welcome. In recipes with little liquid to remove, such as shortbread, replace only part of the sugar, for example half, and keep the rest granulated.

## Common mistakes

- **Swapping cup for cup.** A full cup of honey for a cup of sugar makes the bake too sweet and too wet.
- **Forgetting to cut the liquid.** Without the reduction the batter is runny and the centre may stay underbaked.
- **Keeping the oven temperature.** Honey browns sooner, so the outside darkens before the inside sets.
- **Leaving out the baking soda in acidic batters.** Honey's acidity can stop the batter rising evenly.
- **Using honey in meringues or crisp biscuits.** These depend on sugar crystals and do not set properly with a liquid sweetener.
''',
     faq_add=[('How many grams of honey replace 200 g of sugar?',
               f'About {honey_g:.0f} g, which is ¾ cup, because honey is denser than sugar. Cut other liquids by about {lr_ml:.0f} mL.'),
              ('Can I replace only half the sugar with honey?',
               'Yes. Apply the same rules to the half you replace: use ¾ of that amount as honey and reduce the liquid by ¼ of it.')])

# ---------------------------------------------------------------- Turkey cooking time
rate, m = 40, 6.0
t_min = m * rate
t_h = m * rate / 60
rest = 15 + m * 3
assert t_min == 240 and t_h == 4 and rest == 33
stuffed = m * 44
heat_out = 30
total = t_min + rest + heat_out
serve_h, serve_m = 14, 0  # serve at 14:00
start = serve_h * 60 + serve_m - total
trows = ''
for kg in (3, 4, 5, 6, 7, 8, 9, 10):
    tt = kg * 40
    trows += (f"| {kg} kg ({kg / LB:.1f} lb) | {tt // 60:.0f} h {tt % 60:02.0f} min | "
              f"{kg * 44 // 60:.0f} h {kg * 44 % 60:02.0f} min | {15 + kg * 3:.0f} min |\n")

edit('food/turkey-cooking-time', date=U, allow_featured=True,
     intro=("Roasting time grows with the weight of the bird or joint, and a thermometer confirms when it is done. "
            "This turkey cooking time calculator estimates roasting time at about 180 °C for turkey, chicken, beef, "
            "pork and lamb, plus a resting time.\n\n"
            "Home cooks use it to plan a holiday meal backwards from serving time, and caterers use it to schedule "
            "several roasts through one oven on a busy day."),
     phrase='turkey cooking time calculator',
     replace=[('A 6 kg unstuffed turkey: 6 × 40 = 240 minutes = **4 hours**, then rest about 30 minutes.',
               f'A 6 kg unstuffed turkey: 6 × 40 = 240 minutes = **4 hours**, then rest about {rest:.0f} minutes (15 + 6 × 3).')],
     body_add=f'''## Worked example: planning a 2 pm turkey lunch

A 6 kg unstuffed turkey with the default settings:

1. Roasting time = 6 × 40 = **{t_min:.0f} minutes**, which is {t_h:.0f} hours.
2. Resting time = 15 + 6 × 3 = **{rest:.0f} minutes**.
3. Add about {heat_out} minutes for heating the oven and taking the chill off the bird.
4. Total = {t_min:.0f} + {rest:.0f} + {heat_out} = {total:.0f} minutes, so start at {start // 60:.0f}:{start % 60:02.0f} for a 14:00 lunch.

If the same bird is stuffed, the 44 minute rate gives {stuffed:.0f} minutes, {stuffed - t_min:.0f} minutes longer, and the stuffing in the centre must also reach 74 °C (165 °F). Start checking the thigh temperature about 45 minutes before the estimate ends.

## Turkey roasting and resting times at about 180 °C

| Weight | Unstuffed (40 min/kg) | Stuffed (44 min/kg) | Resting |
|---|---|---|---|
{trows}
These are the calculator's estimates at 180 °C (350 °F). The USDA table above uses a cooler 160 to 165 °C (325 °F) oven, which is why its times for a 6 kg bird are slightly shorter than a simple per kg rule would suggest.

## Common mistakes

- **Roasting a partly frozen bird.** The centre stays cold long after the skin browns; the bird must be fully thawed first.
- **Trusting the clock over a thermometer.** Oven accuracy and bird shape vary, so the thigh must read 74 °C (165 °F).
- **Measuring at the bone.** Bone conducts heat and gives a falsely high reading; probe the thickest meat instead.
- **Carving straight from the oven.** Juices run out onto the board; rest the bird for the suggested time.
- **Opening the oven every few minutes.** Each opening loses heat and adds minutes to the roast.
''',
     faq_add=[('When should I put a 6 kg turkey in the oven for a 2 pm meal?',
               f'Allow about {t_min:.0f} minutes of roasting, {rest:.0f} minutes of resting and {heat_out} minutes of preparation, so start at about {start // 60:.0f}:{start % 60:02.0f}.'),
              ('How much longer does a stuffed turkey take?',
               f'At about 44 minutes per kg instead of 40, a 6 kg stuffed turkey needs about {stuffed - t_min:.0f} minutes more, and the stuffing must reach 74 °C (165 °F).')])

print('done', len(__import__('inplace').DONE))

# ======================================================================= SECTION _expand_c16.py
"""Expand (2026-12-07), section c16: food/turkey-thawing, food/recipe-scaler, sports/bowling-handicap,
sports/effective-field-goal, sports/cycling-gear-speed, sports/cricket-run-rate.
Rewrites thin intros as 2 short paragraphs, adds worked examples, practice notes, computed reference tables,
Common mistakes and FAQs where missing. Every number is computed here from each page's default inputs and equations.
Old dash characters are written as chr() so this script contains none. Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-07'
N = chr(0x2013)   # en dash in old text being replaced
D = chr(0x2014)   # em dash in old text being replaced
LB = 0.45359237


def c(x, d=0):
    return f"{x:,.{d}f}"


# ---------------------------------------------------------------- Turkey thawing
m = 7.0
lb = m / LB
fr_d = lb / 4            # days at 4 lb per day
fr_d5 = lb / 5           # days at 5 lb per day
cw_h = lb * 0.5          # hours in cold water
assert abs(lb - 15.432) < 0.001 and abs(fr_d - 3.858) < 0.001 and abs(cw_h - 7.716) < 0.001
fr_h = fr_d * 24
changes = math.floor(cw_h * 60 / 30)
assert round(fr_h) == 93 and changes == 15
# start time for a Thursday 15:00 roast: count back fr_h hours plus a 24 h buffer
back = fr_h + 24
back_days = back / 24
assert abs(back_days - 4.858) < 0.001
# reference table in pounds (USDA bands are given in pounds)
trows = ''
for p in [10, 12, 14, 16, 18, 20, 22, 24]:
    trows += f"| {p} lb ({p * LB:.1f} kg) | {p / 5:.1f} days | {p / 4:.1f} days | {p * 0.5:.0f} hours |\n"

edit('food/turkey-thawing', date=U,
     intro=("A frozen turkey has to thaw slowly at a safe temperature, in the refrigerator or in cold water, and the time "
            "it needs grows with its weight. This turkey thawing time calculator turns the bird's weight into fridge days "
            "and cold water hours using the USDA rules of thumb.\n\n"
            "Home cooks use it to decide which day the turkey must leave the freezer before a holiday meal, and caterers "
            "use it to schedule several birds without any of them sitting at unsafe temperatures."),
     phrase='turkey thawing time calculator',
     description=("Turkey thawing time calculator: enter the bird's weight to get days in the fridge and hours in cold water, "
                  "with USDA guidance and a worked plan."),
     replace=[(f'1. **Refrigerator** (safest): about 24 hours per 4{N}5 lb (2 kg) at 4 °C or below. A thawed turkey can stay in the fridge for 1{N}2 more days.',
               '1. **Refrigerator** (safest): about 24 hours per 4 to 5 lb (about 2 kg) at 4 °C or below. A thawed turkey can stay in the fridge for 1 to 2 more days.'),
              (f'Never thaw a turkey on the counter at room temperature {D} the outside',
               'Never thaw a turkey on the counter at room temperature: the outside')],
     faq_replace=[('How long does a turkey take to thaw in the fridge?', 'How long does a turkey take to thaw in the fridge?',
                   'About 24 hours for every 4 to 5 lb (1.8 to 2.3 kg), so a 7 kg (15.4 lb) bird needs about 3 to 4 days.')],
     body_add=f'''## Worked example: planning a Thursday roast

The default bird weighs 7 kg, which is {lb:.2f} lb.

1. Fridge time at the slower rule of 4 lb per day: {lb:.2f} ÷ 4 = **{fr_d:.2f} days**, about {fr_h:.0f} hours. At the faster rule of 5 lb per day it is {fr_d5:.2f} days, so the real figure lies between about 3 and 4 days.
2. Cold water time at 30 minutes per pound: {lb:.2f} × 0.5 = **{cw_h:.2f} hours**, with the water changed about {changes} times.
3. For a meal at 3 pm on Thursday, the fridge thaw alone means moving the bird out of the freezer about {fr_h:.0f} hours earlier, around 10 pm on Sunday. Adding a one day safety margin ({back_days:.1f} days in total) points to Sunday morning or Saturday night.

A fridge thawed turkey keeps for 1 to 2 days once soft, so starting early costs nothing, while starting late forces a cold water finish on the morning of the meal.

## Thawing times by weight in pounds

USDA guidance is written in pounds, so this table uses the shop label weight. The two fridge columns show the 5 lb and 4 lb per day rules.

| Turkey weight | Fridge (5 lb/day) | Fridge (4 lb/day) | Cold water |
|---|---|---|---|
{trows}
Fridges that run near 2 °C thaw at the slow end, and a fridge that is opened often or packed tight with holiday food can be slower still.

## How to check that it has thawed

- The cavity should have no ice crystals and the giblet and neck bags should pull out easily.
- The thighs and wings should move freely at the joints.
- If the centre is still icy on the day, finish it in cold water, or roast it and allow extra time, checking that the thickest part of the thigh and breast reaches 74 °C (165 °F).

## Common mistakes

- **Using warm or hot water.** Warm water heats the outer meat into the danger zone of 4 to 60 °C while the inside stays frozen. Only cold tap water, changed every 30 minutes, is safe.
- **Putting the bird on a high shelf without a tray.** Thawing releases juice that can drip on ready to eat food. Keep it in a roasting tin on the bottom shelf.
- **Leaving the wrapping open in cold water.** Water gets in, waterlogs the meat and can carry bacteria from the sink. Use the original wrap if intact or a sealed leak proof bag.
- **Refrigerating a cold water thawed turkey for tomorrow.** A bird thawed in water or the microwave must be cooked straight away.
- **Planning from the kilogram weight with pound rules.** 7 kg is not 7 lb; mixing them up would plan less than half the thawing time needed.
''',
     faq_add=[('How can I tell if my turkey is fully thawed?',
               'The cavity should be free of ice, the giblet bag should come out easily and the leg joints should move freely. If ice remains inside, finish the thaw in cold water or allow extra roasting time.'),
              ('What if the turkey is still frozen on the day I want to cook it?',
               'You can switch to cold water at about 30 minutes per remaining pound, or roast it partly frozen. A fully frozen turkey takes at least 50% longer to roast, and it is done when the thickest part reaches 74 °C (165 °F).')])


# ---------------------------------------------------------------- Recipe scaler
s0, s1, q0 = 4.0, 10.0, 250.0
k = s1 / s0
q1 = q0 * k
assert k == 2.5 and q1 == 625
recipe = [('Dried pasta', 250, 'g'), ('Eggs', 2, 'large'), ('Chopped tomatoes', 400, 'g'),
          ('Olive oil', 30, 'mL'), ('Salt', 1, 'tsp'), ('Chilli flakes', 0.5, 'tsp')]
rrows = ''
sc = {}
for name, amt, unit in recipe:
    sc[name] = amt * k
    rrows += f"| {name} | {amt:g} {unit} | {amt * k:g} {unit} |\n"
assert sc['Eggs'] == 5 and sc['Chopped tomatoes'] == 1000 and sc['Olive oil'] == 75
salt_start = sc['Salt'] * 0.75
chilli_start = sc['Chilli flakes'] * 0.75
assert salt_start == 1.875 and chilli_start == 0.9375
cans = sc['Chopped tomatoes'] / 400
assert cans == 2.5
# scaling factor table
frow = ''
for a in [2, 4, 6, 8, 12]:
    frow += f"| {a} | " + ' | '.join(f"{b / a:.3g}" for b in [2, 4, 6, 8, 10, 12]) + ' |\n'
# pan area factor by diameter (round pans)
pan = [(18, 20), (20, 23), (20, 25), (23, 28)]
prow = ''.join(f"| {a} cm to {b} cm round | {(b / a) ** 2:.2f} |\n" for a, b in pan)
assert abs((25 / 20) ** 2 - 1.5625) < 1e-12
egg_g = 1.6 * 50

edit('food/recipe-scaler', date=U, allow_featured=True,
     intro=("Scaling a recipe up or down means multiplying every ingredient by the same factor: new servings divided by "
            "original servings. This recipe scaling calculator finds that factor and the new amount of each ingredient, "
            "keeping whatever unit you typed.\n\n"
            "Home cooks use it to double a dinner or halve a cake, and caterers and cafes use it to turn a family recipe "
            "into batch quantities without converting every line by hand."),
     phrase='recipe scaling calculator',
     description=("Recipe scaler: enter original and new servings to get the scaling factor and new ingredient amounts, "
                  "with a worked example and tips for salt, eggs and pans."),
     replace=[(f'The scaling factor and new amount are calculated {D} the unit stays the same as you entered it.',
               'The scaling factor and new amount are calculated, and the unit stays the same as you entered it.')],
     body_add=f'''## Worked example: a pasta bake for 10

A pasta bake written for 4 people is needed for 10. The scaling factor is 10 ÷ 4 = **{k:g}**, so the default 250 g of pasta becomes 250 × {k:g} = **{q1:g} g**. Scaling every line the same way gives:

| Ingredient | For 4 | For 10 (× {k:g}) |
|---|---|---|
{rrows}
Then adjust the lines that need judgement:

- **Tomatoes:** {sc['Chopped tomatoes']:g} g is {cans:g} tins of 400 g. Two tins plus half of a third, or three tins with a slightly looser sauce, both work.
- **Salt and chilli:** start at 75% of the scaled amount, about {salt_start:g} tsp of salt (a scant 2 tsp) and {chilli_start:.2f} tsp of chilli (just under 1 tsp), then taste.
- **Eggs:** {sc['Eggs']:g} is a whole number here. If the factor gave 1.6 eggs, beat 2 eggs and weigh out {egg_g:.0f} g.

## Scaling factors at a glance

Rows are the servings the recipe was written for, columns are the servings you need.

| Original servings | to 2 | to 4 | to 6 | to 8 | to 10 | to 12 |
|---|---|---|---|---|---|---|
{frow}
## Scaling by pan size instead of servings

For cakes and tray bakes the pan sets the batch size. The factor is the ratio of pan areas, which for round pans is the square of the diameter ratio:

| Pan change | Scaling factor |
|---|---|
{prow}
Enter the factor by setting original servings to 1 and new servings to the factor, so moving from a 20 cm to a 25 cm pan multiplies every ingredient by {(25 / 20) ** 2:.2f}.

## Common mistakes

- **Scaling cups of flour without weighing.** A cup of flour can hold 120 to 140 g depending on how it is filled, and the error multiplies with the batch. Weigh dry ingredients when scaling up.
- **Multiplying the baking time by the factor.** A double batch spread over two pans bakes in the original time; one deep pan needs a lower oven and longer, so test early.
- **Rounding every line in the same direction.** Rounding all ingredients up adds richness and liquid; round the main ingredient to a convenient size and keep the others in proportion to it.
- **Forgetting equipment volume.** A 2.5 times batch of soup in a 5 L pot that was half full for 4 people will overflow.
- **Scaling serving size and servings at once.** If the new guests eat bigger portions, increase the new servings figure instead of adding extra to single ingredients.
''',
     faq_add=[('How do I scale a recipe that gives its yield in pieces, such as cookies?',
               'Use pieces instead of servings. A batch that makes 24 cookies scaled to 60 uses a factor of 60 ÷ 24 = 2.5, exactly like going from 4 to 10 servings.'),
              ('How do I scale a cake recipe to a bigger pan?',
               'Use the ratio of pan areas. For round pans square the diameter ratio: going from 20 cm to 25 cm gives (25 ÷ 20)² = 1.56, so multiply every ingredient by about 1.56.')])


# ---------------------------------------------------------------- Bowling handicap
pins, g, basis, pct = 2610, 15, 220, 0.90
avg = pins // g
hc = max(0, math.floor((basis - avg) * pct))
assert avg == 174 and hc == 41
weeks = [(190, 182, 201), (168, 205, 193), (210, 187, 199), (176, 214, 208)]
wrows = ''
tp, tg = pins, g
hist = []
for i, w in enumerate(weeks, 1):
    tp += sum(w)
    tg += 3
    a = tp // tg
    h = max(0, math.floor((basis - a) * pct))
    hist.append((a, h))
    wrows += f"| Week {i} | {' / '.join(str(x) for x in w)} | {c(tp)} | {tg} | {a} | {h} |\n"
assert hist[-1][0] == 183 and hist[-1][1] == 33

edit('sports/bowling-handicap', date=U,
     body_add=f'''## How a rising average changes your handicap

Handicap follows your average, so improving bowlers receive fewer pins as the season goes on. Starting from the default 2,610 pins in 15 games (average {avg}, handicap {hc}), here are four more weeks of three games each:

| Week | Games | Total pins | Games bowled | Average | Handicap |
|---|---|---|---|---|---|
{wrows}
After four weeks the average has climbed to {hist[-1][0]} and the handicap has dropped from {hc} to {hist[-1][1]} pins, which is {(hc - hist[-1][1]) * 3} pins less per three game series. Each pin of average is worth 0.9 pins of handicap at 90%, so the drop is roughly 0.9 times the rise in average, with truncation sometimes adding or saving a pin.
''',
     faq_add=[('Does my handicap change during the season?',
               f'Yes, in most leagues it is recalculated after each week from your updated average. In the example on this page four good weeks lift the average from {avg} to {hist[-1][0]} and cut the handicap from {hc} to {hist[-1][1]}.')])


# ---------------------------------------------------------------- Effective field goal
fg, fga, tpm, ft, fta = 8, 17, 3, 5, 6
pts = 2 * fg + tpm + ft
efg = (fg + 0.5 * tpm) / fga
ts = pts / (2 * (fga + 0.44 * fta))
assert pts == 24 and abs(efg - 0.5588) < 1e-4 and abs(ts - 0.6110) < 1e-4
# second game, pooled vs averaged
fg2, fga2, tp2 = 2, 10, 0
efg2 = (fg2 + 0.5 * tp2) / fga2
pooled = (fg + fg2 + 0.5 * (tpm + tp2)) / (fga + fga2)
avg_pct = (efg + efg2) / 2
assert abs(pooled - 0.4259) < 1e-4 and abs(avg_pct - 0.3794) < 1e-4
# threes needed for 60% eFG with 8 of 17
t_need = (0.60 * fga - fg) / 0.5
assert abs(t_need - 4.4) < 1e-9
t_whole = math.ceil(t_need)
efg_t = (fg + 0.5 * t_whole) / fga
srows = ''
for t in range(0, 7):
    srows += f"| {t} | {(fg + 0.5 * t) / fga * 100:.1f}% | {(2 * fg + t + ft) / (2 * (fga + 0.44 * fta)) * 100:.1f}% |\n"

edit('sports/effective-field-goal', date=U,
     body_add=f'''## Combining games: pool the totals

Percentages from different games should not be averaged, because each game has a different number of shots. Suppose the default game (8 of 17 with 3 threes, eFG% {efg * 100:.1f}%) is followed by a 2 of 10 night with no threes (eFG% {efg2 * 100:.1f}%):

- Average of the two percentages: ({efg * 100:.1f} + {efg2 * 100:.1f}) ÷ 2 = {avg_pct * 100:.1f}%, which is wrong.
- Pooled totals: (10 + 0.5 × 3) ÷ 27 = **{pooled * 100:.1f}%**, the correct two game eFG%.

The 17 shot game deserves more weight than the 10 shot game, and pooling gives it that automatically. Enter season totals in the calculator rather than averaging game lines.

## How each made three moves the numbers

Holding the default line at 8 of 17 with 5 of 6 free throws, and changing how many of the 8 makes were threes:

| Threes made | eFG% | TS% |
|---|---|---|
{srows}
Reaching a 60% eFG% on 8 of 17 needs (0.60 × 17 {chr(0x2212)} 8) ÷ 0.5 = {t_need:.1f} threes, so {t_whole} made threes, which gives {efg_t * 100:.1f}%.
''',
     faq_add=[('Should I average a player\'s eFG% across games?',
               f'No. Add up makes, threes and attempts for all games and calculate once. Averaging a {efg * 100:.1f}% game and a {efg2 * 100:.1f}% game gives {avg_pct * 100:.1f}%, but the pooled figure is {pooled * 100:.1f}% because the first game had more shots.')])


# ---------------------------------------------------------------- Cycling gear speed
cad, cr, cg, wc = 90.0, 50.0, 15.0, 2.105
gr = cr / cg
dev = gr * wc
v = dev * cad / 60 * 3.6
assert abs(gr - 3.3333) < 1e-4 and abs(dev - 7.0167) < 1e-4 and abs(v - 37.89) < 0.01
# which cog gives 30 km/h at 90 rpm on a 50 ring?
dev_need = 30 / 3.6 * 60 / cad
ratio_need = dev_need / wc
cog_need = cr / ratio_need
assert abs(cog_need - 18.94) < 0.01
v19 = cr / 19 * wc * cad / 60 * 3.6
assert abs(v19 - 29.91) < 0.01
# climbing: 34/28 at 70 rpm
v_climb = 34 / 28 * wc * 70 / 60 * 3.6
assert abs(v_climb - 10.74) < 0.01
diam_in = wc / math.pi / 0.0254
cogs = [11, 12, 13, 14, 15, 16, 17, 19, 21, 23, 25, 28]
crows = ''
for t in cogs:
    crows += (f"| {t} | {50 / t * wc * cad / 60 * 3.6:.1f} km/h | {50 / t * diam_in:.0f} | "
              f"{34 / t * wc * cad / 60 * 3.6:.1f} km/h | {34 / t * diam_in:.0f} |\n")
# 1% rollout error
err = v * 0.01

edit('sports/cycling-gear-speed', date=U,
     intro=("Bicycle speed is set by three things: the gear ratio between chainring and cog, the rolling circumference "
            "of the wheel and how fast you turn the pedals. This cycling gear and speed calculator returns the ratio, "
            "the development per pedal turn and the road speed.\n\n"
            "Road riders, commuters and gravel cyclists use it to choose chainrings and cassettes, to check that a gear "
            "suits a planned climb, and to see what cadence they need to hold a target speed."),
     phrase='cycling gear and speed calculator',
     description=("Cycling gear and speed calculator: enter cadence, chainring, cog and wheel size to get gear ratio, "
                  "development and speed, with cassette tables."),
     replace=[(f'Most recreational riders pedal at 70{N}90 rpm; trained cyclists often prefer 85{N}100 rpm.',
               'Most recreational riders pedal at 70 to 90 rpm; trained cyclists often prefer 85 to 100 rpm.')],
     faq_replace=[('What is a good cadence?', 'What is a good cadence?',
                   'Many riders spin at 80 to 95 rpm on flat roads; climbing is often slower, around 60 to 80 rpm.'),
                  ('What is a good cycling cadence?', 'How do I measure my wheel circumference?',
                   'Mark the tyre and the floor, roll the bike one full wheel turn with your weight on it and measure the distance between the marks. Typing that rollout in metres is more accurate than a size chart.')],
     body_add=f'''## Worked example: choosing a cog for a target speed

With the default 50 tooth chainring, a 700×25c wheel (2.105 m) and 90 rpm:

1. Gear ratio = 50 ÷ 15 = **{gr:.2f}**.
2. Development = {gr:.4f} × 2.105 = **{dev:.2f} m** per pedal turn.
3. Speed = {dev:.4f} × 90 ÷ 60 = {dev * 1.5:.3f} m/s = **{v:.1f} km/h**.

To ride a group at 30 km/h at the same cadence, the development must be 30 ÷ 3.6 × 60 ÷ 90 = {dev_need:.3f} m. That needs a ratio of {dev_need:.3f} ÷ 2.105 = {ratio_need:.3f}, so a cog of 50 ÷ {ratio_need:.3f} = {cog_need:.1f} teeth. A 19 tooth cog gives {v19:.1f} km/h. On a steep climb in the 34/28 gear at 70 rpm the same wheel moves at only {v_climb:.1f} km/h.

## Speed and gear inches across an 11 to 28 cassette

Speeds at 90 rpm on a 700×25c wheel (about {diam_in:.1f} inches in diameter) for a compact 50/34 chainset:

| Cog | 50 ring speed | 50 ring gear inches | 34 ring speed | 34 ring gear inches |
|---|---|---|---|---|
{crows}
Several gears overlap, for example 50/25 and 34/17 both give a ratio of 2.00. Riders normally choose the one that keeps the chain line straight.

## Using gear speed in practice

Bike computers ask for a wheel circumference to turn wheel revolutions into speed, and the same figure drives this calculator. Track and fixed gear riders use the development to set a single gear for an event, and touring riders plan the lowest gear so a loaded climb stays above about 60 rpm.

## Common mistakes

- **Typing the rim size instead of the rollout.** A 700c rim says nothing about tyre height; a 28 mm tyre rolls about 1.5% farther than a 25 mm one.
- **Ignoring tyre pressure and load.** A soft or loaded tyre squashes and shortens the rollout, so speeds read about 1% high, which is {err:.2f} km/h at {v:.1f} km/h.
- **Swapping chainring and cog.** The ratio is front teeth divided by rear teeth; entering them the other way round gives 0.30 instead of 3.33.
- **Comparing gear inches with development.** Gear inches use wheel diameter and development uses circumference, so they differ by a factor of π and the units differ.
- **Planning around cross chained gears.** The big ring with the biggest cog, or the small ring with the smallest, wears the chain and adds friction; pick the matching gear on the other ring.
''',
     faq_add=[('Which cog gives 30 km/h at 90 rpm with a 50 tooth chainring?',
               f'About a 19 tooth cog. The exact requirement is {cog_need:.1f} teeth on a 700×25c wheel, and a 19 gives {v19:.1f} km/h at 90 rpm.')])


# ---------------------------------------------------------------- Cricket run rate
runs, balls = 168, 120
ov = balls / 6
rr = runs / ov
assert ov == 20 and abs(rr - 8.4) < 1e-12
# mid innings: 87 for 3 after 11.4 overs
r2, b2 = 87, 11 * 6 + 4
ov2 = b2 / 6
rr2 = r2 / ov2
wrong = r2 / 11.4
assert abs(ov2 - 11.6667) < 1e-4 and abs(rr2 - 7.4571) < 1e-4 and abs(wrong - 7.6316) < 1e-4
rem = (120 - b2) / 6
proj = r2 + rr2 * rem
assert abs(proj - 149.14) < 0.01
prow = ''
for x in [rr2, 9, 10, 12]:
    lab = f'{x:.2f} (current)' if x == rr2 else f'{x:.0f}'
    prow += f"| {lab} | {r2 + x * rem:.0f} |\n"
trow = ''
for x in [4, 5, 6, 7, 8, 9, 10, 11, 12]:
    trow += f"| {x} | {x / 6:.2f} | {x / 6 * 100:.1f} | {x * 20} | {x * 50} |\n"

edit('sports/cricket-run-rate', date=U, allow_featured=True,
     intro=("Run rate is the average number of runs a batting side scores per over, the basic measure of scoring speed "
            "in Test, ODI and T20 cricket. This cricket run rate calculator turns runs and balls faced into decimal "
            "overs and runs per over, so 15.3 overs is handled correctly as 93 balls.\n\n"
            "Scorers, captains, commentators and fantasy players use it to track the current run rate during an "
            "innings, project a final total and compare scoring speed across matches."),
     phrase='cricket run rate calculator',
     description=("Cricket run rate calculator: enter runs and balls faced to get decimal overs and runs per over, "
                  "with projected totals, overs notation and examples."),
     replace=[('| Test | 3' + N + '3.5 runs per over |', '| Test | 3 to 3.5 runs per over |'),
              ('| ODI | 5.5' + N + '6.5 runs per over |', '| ODI | 5.5 to 6.5 runs per over |'),
              ('| T20 | 8' + N + '9 runs per over |', '| T20 | 8 to 9 runs per over |'),
              ('In cricket, "15.3 overs" means 15 overs and 3 balls ' + D + ' not 15.3 as a decimal.',
               'In cricket, "15.3 overs" means 15 overs and 3 balls, not 15.3 as a decimal.')],
     faq_replace=[('How is run rate calculated?', 'How is run rate calculated?',
                   'Run rate = runs ÷ overs. Overs must be decimal: 15.3 overs (15 overs and 3 balls) is 15.5 overs, so enter the balls (93) to avoid errors.'),
                  ('What is a good T20 run rate?', 'What is a good T20 run rate?',
                   'A rate of 8 to 9 runs per over is competitive in many T20 matches today; above 10 is very strong.')],
     body_add=f'''## Worked example: run rate in the middle of an innings

The default is a completed T20 innings: 168 runs from 120 balls is 120 ÷ 6 = {ov:g} overs, so the run rate is 168 ÷ 20 = **{rr:.2f}**.

Midway through another innings the score is 87 for 3 after 11.4 overs:

1. Balls faced = 11 × 6 + 4 = {b2}.
2. Decimal overs = {b2} ÷ 6 = {ov2:.3f}.
3. Run rate = 87 ÷ {ov2:.3f} = **{rr2:.2f}**. Dividing by 11.4 instead would give {wrong:.2f}, which is wrong.
4. With {rem:.3f} overs left, the projected total at the current rate is 87 + {rr2:.2f} × {rem:.3f} = **{proj:.0f}**.

Teams usually accelerate at the end, so commentators often show several projections:

| Run rate for the remaining overs | Projected 20 over total |
|---|---|
{prow}
## Run rate, runs per ball and full innings totals

| Run rate | Runs per ball | Team strike rate | T20 total (20 overs) | ODI total (50 overs) |
|---|---|---|---|---|
{trow}
Team strike rate is runs per 100 balls, the same scale used for batters, so a run rate of 9 equals a strike rate of 150.

## How run rate is used

Scorers update the current run rate after every ball, captains compare it with the required rate when chasing, and tournaments use the full innings run rates of both sides to work out net run rate. In rain affected matches the target is set by the DLS method, not by run rate alone.

## Common mistakes

- **Treating overs notation as a decimal.** 11.4 overs is 11 overs and 4 balls, or 11.667 overs, not 11.4.
- **Counting wides and no balls as balls faced.** Their runs count, but they are not legal deliveries and do not add to the ball count.
- **Leaving out extras.** Byes, leg byes, wides and no balls are part of the team total, so they belong in the runs figure.
- **Projecting without wickets in mind.** At 87 for 3 a side can accelerate; at 87 for 7 the current rate may not even hold.
- **Using actual overs for an all out side in net run rate.** For net run rate a team bowled out counts its full quota of overs, unlike the plain run rate on this page.
''',
     faq_add=[('Do wides and no balls count in run rate?',
               'Their runs count towards the total, but they are not legal deliveries, so they do not add to the balls faced. A side that scores 8 runs from an over including one wide has faced 6 legal balls, not 7.'),
              ('What is the difference between run rate and strike rate?',
               'Run rate is runs per over (6 balls) and strike rate is runs per 100 balls. A run rate of 8.40 equals a strike rate of 140.')])

print('done', __import__('inplace').DONE)

# ======================================================================= SECTION _expand_c17.py
"""Expand (2026-12-07), section c17: sports/pace-speed-converter, sports/cricket-batting, sports/win-percentage,
sports/one-rep-max (featured), sports/football-points, sports/baseball-batting.
Adds worked examples, practice notes, computed reference tables, Common mistakes and FAQs where missing, rewrites
thin intros as 2 short paragraphs and replaces old en/em dashes in the bodies and FAQs of these pages with plain
wording. Every number is computed here from each page's default inputs and equations. Titles are left unchanged.
Run once on the original files."""
import sys, os, math, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml
from inplace import edit, BASE
U = '2026-12-07'
EN, EM = chr(0x2013), chr(0x2014)


def parts(cid):
    s = open(os.path.join(BASE, cid + '.mdx')).read()
    _, fm, body = s.split('---', 2)
    return yaml.safe_load(fm), body


def undash(t):
    t = re.sub(r'\s*' + EM + r'\s*', ', ', t)
    t = re.sub(r'(\S)' + EN + r'(\S)', r'\1 to \2', t)
    return t.replace(' ' + EN + ' ', ', ').replace(EN, ' to ')


def dash_fixes(cid):
    """Body line replacements and FAQ replacements that remove old en/em dashes."""
    fm, body = parts(cid)
    rep = []
    for line in body.split('\n'):
        if (EN in line or EM in line) and body.count(line) == 1:
            rep.append((line, undash(line)))
    fr = [(f['q'], f['q'], undash(f['a'])) for f in fm['faq'] if EN in f['a'] or EM in f['a']]
    return rep, fr


def mmss(m):
    s = round(m * 60)
    return f"{s // 60}:{s % 60:02d}"


# ---------------------------------------------------------------- Pace to speed converter
pk = 6.0
kmh = 60 / pk
pm = pk * 1.609344
mph = 60 / pm
assert kmh == 10 and mmss(pm) == '9:39' and abs(mph - 6.2137) < 1e-4
lap400 = pk * 0.4
assert mmss(lap400) == '2:24'
lrows = ''
for p in [3.5, 4.0, 4.5, 5.0, 5.5, 6.0, 6.5, 7.0]:
    lrows += f"| {mmss(p)} | {60 / p:.1f} | {mmss(p * 0.1)} | {mmss(p * 0.2)} | {mmss(p * 0.4)} | {mmss(p * 1.609344)} |\n"
ms = kmh / 3.6
assert abs(ms - 2.7778) < 1e-4

edit('sports/pace-speed-converter', date=U,
     body_add=f'''## Track laps and short reps

On a 400 m track, intervals are set as lap times rather than pace or speed. Split the pace per km into the distance of the rep: a 400 m lap is 0.4 of a kilometre, so at the default {mmss(pk)} per km one lap takes {pk} × 0.4 = {lap400:.1f} minutes, or **{mmss(lap400)}**. The same pace is {ms:.2f} m/s, which is how sprint and lab treadmills often show speed.

| Pace per km | km/h | 100 m | 200 m | 400 m lap | Pace per mile |
|---|---|---|---|---|---|
{lrows}
Use the 100 m column for strides and hill reps and the 400 m column for interval sessions. On lane 2 and outward a lap is longer than 400 m, so expect a slightly slower split for the same effort.
''',
     faq_add=[('How long is a 400 m lap at 5:00 per km pace?',
               f'Two minutes. A lap is 0.4 km, so multiply the pace by 0.4: 5.0 × 0.4 = 2.0 minutes. At {mmss(pk)} per km a lap takes {mmss(lap400)}.')],
     min_words=520)

# ---------------------------------------------------------------- Cricket batting
runs, outs, balls = 1240.0, 28.0, 980.0
avg = runs / outs
sr = runs / balls * 100
assert round(avg, 2) == 44.29 and round(sr, 2) == 126.53
inns, no = 35, 7
assert inns - no == outs
bpd = balls / outs
assert bpd == 35.0
fours, sixes = 100, 25
bpct = (4 * fours + 6 * sixes) / runs * 100
assert abs(bpct - 44.35) < 0.01
rpi = runs / inns
trows = ''
for tgt in [45, 46, 48, 50]:
    need_out = math.ceil(tgt * (outs + 1) - runs)
    need_no = max(0, math.ceil(tgt * outs - runs))
    trows += f"| {tgt} | {need_out} | {need_no} |\n"
assert math.ceil(45 * 29 - 1240) == 65 and math.ceil(50 * 29 - 1240) == 210 and math.ceil(45 * 28 - 1240) == 20
# strike rate per format at the same 44.29 average: balls per dismissal implied
srows = ''
for fmt, s in [('Test', 55), ('ODI', 90), ('T20', 135)]:
    srows += f"| {fmt} | {s} | {avg / s * 100:.0f} balls |\n"
rep, fr = dash_fixes('sports/cricket-batting')

edit('sports/cricket-batting', date=U,
     intro=('Batting average shows how many runs a cricketer scores per dismissal, and strike rate shows how quickly those runs come. '
            'This cricket batting average calculator works out both from runs, dismissals and balls faced, or solves for any value you leave blank.\n\n'
            'Players, club statisticians, coaches and fantasy cricket fans use it to update season figures after each innings, '
            'compare batters across formats and see how one big score moves a career average.'),
     phrase='cricket batting average calculator',
     replace=rep, faq_replace=fr,
     body_add=f'''## Worked example with the default figures

A batter has made {runs:,.0f} runs in {inns} innings, was not out {no} times and faced {balls:,.0f} legal balls.

1. Dismissals = {inns} innings minus {no} not outs = **{outs:.0f}**
2. Average = {runs:,.0f} ÷ {outs:.0f} = {avg:.4f}, shown as **{avg:.2f}**
3. Strike rate = {runs:,.0f} ÷ {balls:,.0f} × 100 = **{sr:.2f}** runs per 100 balls
4. Balls per dismissal = {balls:,.0f} ÷ {outs:.0f} = **{bpd:.0f}**, so the batter survives about {bpd:.0f} balls on average
5. If {fours} fours and {sixes} sixes were hit, boundary runs = {4 * fours} + {6 * sixes} = {4 * fours + 6 * sixes}, which is **{bpct:.1f}%** of all runs

Runs per innings ({rpi:.1f}) is lower than the average because the seven not outs add runs without adding dismissals.

## Runs needed to reach a target average

Starting from {runs:,.0f} runs and {outs:.0f} dismissals, the next innings needs these scores:

| Target average | Runs needed if dismissed | Runs needed if not out |
|---|---|---|
{trows}
A not out innings is far cheaper because the dismissal count stays at {outs:.0f}. Late in a career one innings barely moves the average, which is why long careers settle into a steady figure.

## How the same average plays in each format

| Format | Typical good strike rate | Balls per dismissal at a {avg:.2f} average |
|---|---|---|
{srows}
A Test batter with this average occupies the crease for well over a session, while a T20 batter with the same average needs only about {avg / 135 * 100:.0f} balls, so the two numbers must be read together.

## Where the figures come from

Club scorers keep balls faced in the batting section of the scorebook, ticking each legal delivery the striker receives, and most scoring apps total them automatically. Official averages are kept separately for each format and level, so Test, ODI, T20 International, first class and domestic T20 figures are never added together.

## Common mistakes

- **Dividing by innings instead of dismissals.** {runs:,.0f} ÷ {inns} = {rpi:.2f}, which understates the true average of {avg:.2f}.
- **Counting wides as balls faced.** Wides are not balls faced by the striker, but no-balls are, so a strike rate built from overs bowled is wrong.
- **Treating retired hurt as out.** A batter who retires hurt and does not come back is recorded as retired not out, which adds no dismissal.
- **Judging from a handful of innings.** After 5 innings one score of 100 can swing the average by 20 or more runs.
- **Mixing formats.** A T20 strike rate of 126 is ordinary, while the same figure in Test cricket would be extraordinary.
''',
     faq_add=[('Does retiring hurt count as a dismissal?',
               'No. A batter who retires hurt or ill and does not return is recorded as retired not out, so the runs count and no dismissal is added. A batter who retires for any other reason without the umpire\'s consent is retired out, which counts as a dismissal.'),
              ('How many runs do I need to lift my average to 50?',
               f'Multiply the target by the dismissals after the innings and subtract current runs. With {runs:,.0f} runs and {outs:.0f} outs, reaching 50 needs {math.ceil(50 * 29 - 1240)} runs if dismissed next time, or {math.ceil(50 * 28 - 1240)} if not out.')])

# ---------------------------------------------------------------- Win percentage
w, l, t = 42, 28, 2
pct = (w + t / 2) / (w + l + t)
assert round(pct, 3) == 0.597
season, left = 82, 82 - 72
assert left == 10
pts = w + t / 2
wrows = ''
for tgt in [0.500, 0.550, 0.575, 0.600, 0.625, 0.650]:
    need = tgt * season - pts
    k = max(0, math.ceil(need - 1e-9))
    if k > left:
        res = 'Not possible'
    elif k == 0:
        res = 'Already reached'
    else:
        res = f'{k} of {left} ({k}-{left - k})'
    wrows += f"| .{round(tgt * 1000):03d} | {tgt * season:.1f} | {res} |\n"
assert math.ceil(0.55 * 82 - 43) == 3 and math.ceil(0.6 * 82 - 43 - 1e-9) == 7
best = (pts + left) / season
worst = pts / season
rep, fr = dash_fixes('sports/win-percentage')

edit('sports/win-percentage', date=U, replace=rep, faq_replace=fr,
     body_add=f'''## Wins needed from the last {left} games

The default team is 42-28-2 with {left} games left in an {season}-game season. Each target needs target × {season} win points, and the team already has {pts:.0f}:

| Final target | Win points needed | Wins needed from the last {left} |
|---|---|---|
{wrows}
Even losing every remaining game leaves the team at {worst:.3f}, and winning all {left} lifts it to {best:.3f}. Showing the best and worst finish like this is a quick way to see which targets are still live.
''',
     faq_add=[('How do I turn a win percentage back into wins?',
               f'Multiply the percentage by games played. A .597 record over 72 games is 0.597 × 72 = 43 win points, which is 42 wins plus half of 2 ties.')],
     min_words=520)

# ---------------------------------------------------------------- One-rep max (featured)
W, R = 80.0, 6
rm = W * (1 + R / 30)
assert abs(rm - 96) < 1e-9
w80, w70 = rm * 0.8, rm * 0.7
assert abs(w80 - 76.8) < 1e-9 and abs(w70 - 67.2) < 1e-9
brz = W * 36 / (37 - R)
lom = W * R ** 0.1
assert abs(brz - 92.903) < 1e-3 and abs(lom - 95.70) < 0.01
prows = ''
for p, reps in [(95, '1 to 2'), (90, '3'), (85, '4 to 5'), (80, '6 to 8'), (75, '8 to 10'), (70, '10 to 12'), (60, 'warm up'), (50, 'warm up')]:
    x = rm * p / 100
    prows += f"| {p}% | {x:.1f} kg | {round(x / 2.5) * 2.5:.1f} kg | {reps} |\n"
crows = ''
for reps in [3, 5, 8, 10]:
    e = W * (1 + reps / 30)
    b = W * 36 / (37 - reps)
    lo = W * reps ** 0.1
    crows += f"| 80 kg × {reps} | {e:.1f} kg | {b:.1f} kg | {lo:.1f} kg | {max(e, b, lo) - min(e, b, lo):.1f} kg |\n"
rep, fr = dash_fixes('sports/one-rep-max')

edit('sports/one-rep-max', date=U, allow_featured=True,
     intro=('Your one-rep max (1RM) is the heaviest load you can lift once with good form. This one-rep max calculator estimates it '
            'from a lighter set using the Epley formula, then gives the weights for 80% and 70% of that maximum.\n\n'
            'Lifters, coaches and physiotherapists use it to set training loads for squats, bench presses and deadlifts '
            'without the injury risk of testing a true single, and to track strength between training blocks.'),
     phrase='one-rep max calculator',
     replace=rep, faq_replace=fr,
     body_add=f'''## Worked example with the default set

A lifter benches {W:.0f} kg for {R} clean reps.

1. 1RM = {W:.0f} × (1 + {R} ÷ 30) = {W:.0f} × {1 + R / 30:.1f} = **{rm:.1f} kg**
2. 80% of 1RM = {rm:.0f} × 0.8 = **{w80:.1f} kg**, a load for sets of about 8
3. 70% of 1RM = {rm:.0f} × 0.7 = **{w70:.1f} kg**, a load for sets of about 12
4. Cross check: Brzycki gives {W:.0f} × 36 ÷ {37 - R} = {brz:.1f} kg and Lombardi gives {W:.0f} × {R}<sup>0.1</sup> = {lom:.1f} kg

The three estimates sit within {rm - brz:.1f} kg of each other, so a working 1RM of about 95 kg is a sensible figure to plan from.

## Training loads from a {rm:.0f} kg max

Barbells load in 2.5 kg steps with 1.25 kg plates on each side, so each target is rounded to the nearest 2.5 kg:

| % of 1RM | Exact load | Bar load | Typical reps |
|---|---|---|---|
{prows}
## How far the formulas drift apart

| Set | Epley | Brzycki | Lombardi | Spread |
|---|---|---|---|---|
{crows}
The spread grows with reps, which is why a set of 3 to 5 gives a more trustworthy estimate than a set of 10.

## Running a test set

Warm up with an empty bar, then sets at about 50%, 70% and 85% of the expected max with few reps. Pick a load you expect to lift 3 to 6 times, stop when bar speed slows sharply or form breaks, and record only the clean reps. Re-estimate every training block, usually every 4 to 8 weeks, rather than every session.

## Common mistakes

- **Counting grinders and cheat reps.** A rep with a bounce off the chest or a half squat inflates the estimate; enter only reps you would count in competition.
- **Estimating from sets of 12 or more.** Endurance takes over and the formulas disagree by several kilograms.
- **Using one lift's 1RM for another.** A bench press max says nothing about the overhead press or incline bench.
- **Testing when tired.** A set done at the end of a session or after poor sleep underestimates the true max.
- **Planning every set at 90% or more.** Most training volume belongs in the 70% to 85% range; heavy singles are occasional.
''',
     faq_add=[('Can I use this for pull-ups or dips?',
               'Yes, if you count total load. Add body weight and any added weight, for example 75 kg body weight plus a 10 kg belt for 6 reps gives 85 × 1.2 = 102 kg total, so the added load at a true max is about 27 kg.'),
              ('How often should I re-estimate my 1RM?',
               'Once per training block, typically every 4 to 8 weeks. Strength changes slowly, and testing too often adds fatigue without changing the training loads much.')])

# ---------------------------------------------------------------- Football points
fw, fd, fl, gf, ga = 18, 8, 6, 55, 30
P = 3 * fw + fd
G = fw + fd + fl
ppg = P / G
assert P == 62 and G == 32 and round(ppg, 2) == 1.94 and gf - ga == 25
left38 = 38 - G
proj = ppg * 38
maxp = P + 3 * left38
two = 2 * fw + fd
assert left38 == 6 and abs(proj - 73.625) < 1e-9 and maxp == 80 and two == 44
frows = ''
for tgt in [66, 70, 74, 78, 80]:
    need = tgt - P
    # fewest wins: wins plus draws from the remaining games, draws fill the rest
    wins = next(x for x in range(left38 + 1) if 3 * x + (left38 - x) >= need)
    draws = max(0, need - 3 * wins)
    frows += f"| {tgt} | {need} | {need / left38:.2f} | {wins} W, {draws} D |\n"
    if tgt == 74:
        ex74 = (wins, draws)
assert ex74 == (3, 3)
gpg, cpg = gf / G, ga / G
rep, fr = dash_fixes('sports/football-points')

edit('sports/football-points', date=U,
     intro=('League tables award 3 points for a win, 1 for a draw and none for a loss. This football points calculator totals a '
            'team\'s points from wins, draws and losses and adds points per game and goal difference.\n\n'
            'Fans, coaches, fantasy players and amateur league secretaries use it to check the table, compare teams with games '
            'in hand and work out how many points are still needed for a title, a top four place or survival.'),
     phrase='football points calculator',
     replace=rep, faq_replace=fr,
     body_add=f'''## Worked example with the default record

A team has won {fw}, drawn {fd} and lost {fl}, scoring {gf} and conceding {ga}.

1. Matches played = {fw} + {fd} + {fl} = **{G}**
2. Points = 3 × {fw} + {fd} = {3 * fw} + {fd} = **{P}**
3. Points per game = {P} ÷ {G} = {ppg:.4f}, shown as **{ppg:.2f}**
4. Goal difference = {gf} minus {ga} = **+{gf - ga}**
5. Over a 38-game season that rate projects to {ppg:.4f} × 38 = **{proj:.1f} points**, and the most the team can reach with {left38} games left is {P} + 3 × {left38} = **{maxp}**

Under the old 2 points for a win system the same record would be worth only {two} points.

## Results needed from the last {left38} games

| Final target | Points still needed | Points per game needed | Fewest wins, with draws |
|---|---|---|---|
{frows}
Draws matter: 74 points needs only {ex74[0]} wins if {ex74[1]} of the other games are drawn. Anything above {maxp} is out of reach.

## How tables are used in practice

Points per game decides tables when a season cannot be finished. In 2019 to 2020 Ligue 1 and the lower divisions of the English Football League ranked teams this way after the season was stopped. Scoring rates are also worth tracking: this team scores {gpg:.2f} goals and concedes {cpg:.2f} per match, a profile that usually sits near the top four.

## Common mistakes

- **Comparing totals with games in hand.** A team with {P} points from {G} games is ahead on rate of a team with 64 from 35, which averages only {64 / 35:.2f}.
- **Assuming goal difference is always the first tie-breaker.** La Liga and Serie A use head-to-head results before goal difference.
- **Forgetting points deductions.** Deducted points come off the total but goals scored and conceded stay as they are.
- **Writing goal difference without a sign.** +{gf - ga} and minus {gf - ga} are very different positions; always show the sign.
- **Using 2 points for a win on modern tables.** Almost every league has used 3 points since the mid 1990s.
''',
     faq_add=[('How is points per game used when a season is cut short?',
               'The league divides each team\'s points by matches played and ranks by that figure, sometimes with a weighting for home and away games. It was used in 2020 when several leagues could not finish their seasons.'),
              ('Does a points deduction change goal difference?',
               'No. A deduction removes points only, so the team keeps its goals scored, goals conceded and goal difference.')])

# ---------------------------------------------------------------- Baseball batting
ab, h, bb, hbp, sf = 500, 150, 60, 5, 5
AVG = h / ab
OBP = (h + bb + hbp) / (ab + bb + hbp + sf)
assert AVG == 0.3 and round(OBP, 3) == 0.377
mixes = [('Singles hitter', 125, 20, 3, 2), ('Balanced', 100, 30, 3, 17), ('Power hitter', 85, 30, 0, 35)]
mrows = ''
for name, s1, s2, s3, hr in mixes:
    assert s1 + s2 + s3 + hr == h
    slg = (s1 + 2 * s2 + 3 * s3 + 4 * hr) / ab
    iso = slg - AVG
    mrows += f"| {name} | {s1} / {s2} / {s3} / {hr} | .{round(AVG * 1000):03d} | .{round(slg * 1000):03d} | .{round(iso * 1000):03d} | .{round((OBP + slg) * 1000):03d} |\n"
slg_b = (100 + 60 + 9 + 68) / ab
assert abs(slg_b - 0.474) < 1e-9
ops_b = OBP + slg_b
assert round(ops_b, 3) == 0.851
rep, fr = dash_fixes('sports/baseball-batting')

edit('sports/baseball-batting', date=U, replace=rep, faq_replace=fr,
     body_add=f'''## Same average, different hitters

Batting average treats every hit the same. Splitting the default 150 hits by type shows how much slugging (SLG), isolated power (ISO = SLG minus AVG) and OPS can differ for three .300 hitters with the same .377 OBP. The hit columns are singles / doubles / triples / home runs:

| Profile | 1B / 2B / 3B / HR | AVG | SLG | ISO | OPS |
|---|---|---|---|---|---|
{mrows}
For the balanced line, total bases = 100 + 2 × 30 + 3 × 3 + 4 × 17 = 237, so SLG = 237 ÷ 500 = .474 and OPS = .377 + .474 = **.{round(ops_b * 1000)}**. The power hitter's extra home runs lift OPS far more than a few extra singles would.
''',
     faq_add=[('How do I get slugging and OPS from these numbers?',
               'Add total bases (1 for a single, 2 for a double, 3 for a triple, 4 for a home run), divide by at-bats for SLG, then add OBP. With 100 singles, 30 doubles, 3 triples and 17 home runs in 500 at-bats, SLG is .474 and OPS is .851.')],
     min_words=520)

print('done', __import__('inplace').DONE)

# ======================================================================= SECTION _expand_c18.py
"""Expand (2026-12-07), section c18: sports/swim-pace, sports/baseball-era, sports/race-time-predictor,
sports/net-run-rate, sports/jump-height, sports/pace-calculator.
Rewrites intros as 2 short paragraphs (baseball-era already had one), adds worked examples from the default inputs,
practice notes, computed tables, Common mistakes and new FAQs, and removes dashes from the FAQs it rewrites.
Every number is computed here. Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-07'
EM = chr(0x2014)
EN = chr(0x2013)
G0 = 9.80665


def ms(sec, tenths=False):
    """m:ss (or m:ss.s) from seconds."""
    if tenths:
        sec = round(sec, 1)
        m = int(sec // 60)
        return f"{m}:{sec - 60 * m:04.1f}"
    sec = round(sec)
    return f"{sec // 60}:{sec % 60:02d}"


def hms(sec):
    sec = round(sec)
    return f"{sec // 3600}:{sec % 3600 // 60:02d}:{sec % 60:02d}"


# ================================================================ Swim pace
D, T = 1500.0, 30 * 60.0
p100 = T / (D / 100)
assert p100 == 120
YD = 0.9144
d_yd = D / YD
p100yd = T / (d_yd / 100)
assert abs(p100yd - 109.728) < 1e-6
lengths25, lengths50 = D / 25, D / 50
# CSS from the page's example, and training paces from it
css = ((7 * 60 + 20) - (3 * 60 + 30)) / 2
assert css == 115
# metre to yard pace table
yrows = ''
for pm in (90, 100, 110, 120, 130, 140, 150, 165, 180):
    py = pm * YD
    yrows += f"| {ms(pm)} | {ms(py, True)} | {ms(pm * 4)} | {hms(pm * 19)} |\n"
# send-off intervals for 10 x 100 m at default pace with rest
sendoffs = [(5, p100 + 5), (10, p100 + 10), (15, p100 + 15), (20, p100 + 20)]
srows = ''.join(f"| {r} s | {ms(s)} | {10 * s / 60:.1f} min |\n" for r, s in sendoffs)
assert ms(p100 + 15) == '2:15'

edit('sports/swim-pace', date=U,
     intro=("Swim pace is the time you take to cover 100 metres or 100 yards, the unit coaches use for sets and race targets. "
            "This swim pace calculator turns a distance and a total time into pace per 100, or a pace into a finish time.\n\n"
            "Triathletes, masters swimmers and coaches use it to plan send-off intervals, convert between metre and yard pools "
            "and check whether a target swim split is realistic."),
     phrase='swim pace calculator',
     faq_replace=[('What is CSS?', 'What is CSS?',
                   'Critical Swim Speed is a threshold pace estimated from 400 m and 200 m time trials, used to set training intensity. '
                   f'With a 7:20 400 m and a 3:30 200 m it is {ms(css)} per 100 m.'),
                  ('What is a good swim pace?', 'What is a good swim pace?',
                   'Many adult fitness swimmers swim 2:00 to 2:30 per 100 m; competitive age-group triathletes are often under 1:45.')],
     faq_add=[('How do I set a send-off interval from my pace?',
               f'Add the rest you want to your pace per 100. At {ms(p100)} per 100 m, a 15 s rest gives a {ms(p100 + 15)} send-off, '
               f'so 10 x 100 m takes {10 * (p100 + 15) / 60:.1f} minutes on the clock.'),
              ('How many lengths is 1,500 m?',
               f'{lengths25:.0f} lengths of a 25 m pool or {lengths50:.0f} lengths of a 50 m pool. In a 25 yd pool, 1,500 m is about {d_yd / 25:.1f} lengths, so most swimmers do 66 lengths (1,650 yd), the US "mile" swim.')],
     body_add=f'''## Worked example with the default inputs

A swimmer covers {D:,.0f} m in {T / 60:.0f} minutes ({T:,.0f} s).

1. Distance in hundreds: {D:,.0f} ÷ 100 = {D / 100:.0f}
2. Pace: {T:,.0f} s ÷ {D / 100:.0f} = **{p100:.0f} s per 100 m** ({ms(p100)} per 100 m)
3. The same swim in a yard pool: {D:,.0f} m ÷ 0.9144 = {d_yd:,.1f} yd, so the pace is {T:,.0f} ÷ {d_yd / 100:.3f} = **{p100yd:.1f} s per 100 yd** ({ms(p100yd, True)})
4. In a 25 m pool that is {lengths25:.0f} lengths, or {lengths50:.0f} lengths in a 50 m pool.

A {ms(p100)} pace is solid recreational swimming and close to the Olympic distance triathlon swim of a mid-pack age grouper.

## Metre and yard pace equivalents

A yard is 0.9144 m, so pace per 100 yd is pace per 100 m multiplied by 0.9144. The last two columns show the time for 400 m and for the 1.9 km half Ironman swim at each pace.

| Pace /100 m | Pace /100 yd | 400 m | 1,900 m |
|---|---|---|---|
{yrows}
## Using pace for interval training

Pool sets are swum on a send-off: you leave the wall at fixed times on the pace clock and rest for whatever is left. For 10 x 100 m at the default pace of {ms(p100)}:

| Rest wanted | Send-off | Set time |
|---|---|---|
{srows}
Threshold sets based on CSS usually leave 10 to 20 s of rest per 100 m; endurance sets leave less. If you miss the send-off by more than a few seconds on the later repeats, the interval is too tight.

## Common mistakes

- **Mixing up pool units.** A 1:50 per 100 yd swimmer is not a 1:50 per 100 m swimmer; the metre pace is about {110 / YD - 110:.0f} s slower.
- **Timing with rest included.** If you stop the watch at the end of a set with rests, you measure average send-off, not swim pace.
- **Using pool pace for open water.** No push-offs and sighting make open water pace several seconds per 100 m slower without a wetsuit.
- **Reading decimal seconds as minutes.** 120 s per 100 m is 2:00, not 1:20.
- **Testing CSS when tired.** Swim the 400 m and 200 m trials fresh, with a full recovery between them, or the threshold pace comes out too slow.
''')

# ================================================================ Baseball ERA
ER, IP, H, BB = 45, 150.0, 130, 40
era = 9 * ER / IP
whip = (H + BB) / IP
assert round(era, 2) == 2.70 and round(whip, 2) == 1.13
targets = [2.50, 3.00, 3.50, 4.00, 4.50]
erows = ''
for e in targets:
    max_er = math.floor(e * IP / 9 + 1e-9)
    erows += f"| {e:.2f} | {e * IP / 9:.1f} | {max_er} | {max_er - ER:+d} |\n"
assert math.floor(3.00 * IP / 9) == 50
wrows = ''
for w in (1.00, 1.10, 1.20, 1.30, 1.40):
    br = w * IP
    wrows += f"| {w:.2f} | {br:.0f} | {w * 9:.1f} | {br - (H + BB):+.0f} |\n"
# runners per nine
r9 = whip * 9
assert abs(r9 - 10.2) < 1e-9

edit('sports/baseball-era', date=U,
     faq_replace=[('How is ERA calculated?', 'How is ERA calculated?',
                   'ERA = 9 × earned runs ÷ innings pitched, which is the number of earned runs a pitcher allows per nine innings.')],
     faq_add=[('How many earned runs can a pitcher allow and keep an ERA under 3.00?',
               f'Multiply the target by innings and divide by 9. Over {IP:.0f} innings an ERA of 3.00 allows {3 * IP / 9:.0f} earned runs, '
               f'so the example pitcher, at {ER}, has {50 - ER} earned runs to spare.'),
              ('What is a good WHIP?',
               f'In modern Major League Baseball about 1.30 is average and anything under 1.10 is excellent. The default pitcher, at {whip:.2f}, '
               f'allows about {r9:.1f} base runners per nine innings.')],
     body_add=f'''## Earned run budget for a season

ERA can be turned round to find how many earned runs a pitcher can allow and still meet a target: ER = ERA × IP ÷ 9. For the default {IP:.0f} innings:

| Target ERA | Earned runs (exact) | Most whole earned runs | Against the current {ER} |
|---|---|---|---|
{erows}
## WHIP in base runners

WHIP × IP gives the walks plus hits allowed. At {IP:.0f} innings:

| WHIP | Walks + hits | Base runners per nine innings | Against the current {H + BB} |
|---|---|---|---|
{wrows}
WHIP ignores hit batters and runners who reach on errors, so the real number of runners is usually a little higher. A pitcher with a low WHIP but a high ERA is often giving up home runs, because a solo home run is one hit but always an earned run.

## How official scorers decide what is earned

The scorer reconstructs each inning as if no errors or passed balls had happened. Any run that would have scored anyway is earned; runs that score only because the defence failed to make the third out are unearned. Relievers inherit no responsibility for runners already on base: those runs are charged to the pitcher who put them there.
''')

# ================================================================ Race time predictor
d1, t1, d2 = 5.0, 25 * 60.0, 21.0975
ratio = d2 / d1
t2 = t1 * ratio ** 1.06
assert abs(ratio - 4.2195) < 1e-9 and hms(t2) == '1:55:00'
pace2 = t2 / d2
pace1 = t1 / d1
mar = t1 * (42.195 / d1) ** 1.06
# exponent sensitivity: marathon from three races
xrows = ''
for name, dd, tt in [('5K in 25:00', 5.0, 1500.0), ('10K in 50:00', 10.0, 3000.0), ('Half in 1:50:00', 21.0975, 6600.0)]:
    cells = ' | '.join(hms(tt * (42.195 / dd) ** k) for k in (1.06, 1.07, 1.08))
    xrows += f"| {name} | {cells} |\n"
h107 = 6600 * (42.195 / 21.0975) ** 1.08 - 6600 * (42.195 / 21.0975) ** 1.06
back5 = t2 * (5 / d2) ** 1.06
assert abs(back5 - t1) < 1e-6

edit('sports/race-time-predictor', date=U,
     intro=("A runner's recent race result says a lot about what they can do over another distance, if the slowdown with distance is allowed for. "
            "This race time calculator uses the Riegel formula to predict a finish time from one recent race.\n\n"
            "Runners use it to pick a realistic goal and target pace before a 10K, half marathon or marathon, and coaches use it to compare "
            "results over different distances on one scale."),
     phrase='race time calculator',
     replace=[(f'Some coaches use 1.07{EN}1.08 for marathon', 'Some coaches use 1.07 to 1.08 for marathon')],
     faq_add=[('Can I predict a shorter race from a longer one?',
               f'Yes, the formula works both ways. A {hms(t2)} half marathon predicts a 5K of {ms(back5)}, the exact reverse of the default example. '
               'Short races also depend on speed work, so runners trained only for long distances often run slower than this.'),
              ('How much does the exponent change a marathon prediction?',
               f'For a 1:50:00 half marathon, moving from 1.06 to 1.08 adds about {h107 / 60:.1f} minutes to the predicted marathon. '
               'Use the higher exponent if your longest training runs are under about 30 km.')],
     body_add=f'''## Worked example with the default inputs

A runner has just run {d1:.0f} km in {t1 / 60:.0f}:00 and wants a half marathon ({d2} km) goal.

1. Distance ratio: {d2} ÷ {d1:.0f} = {ratio:.4f}
2. Ratio to the power 1.06: {ratio:.4f}<sup>1.06</sup> = {ratio ** 1.06:.4f}
3. Predicted time: {t1 / 60:.0f} min × {ratio ** 1.06:.4f} = {t2 / 60:.2f} min = **{hms(t2)}**
4. Goal pace: {hms(t2)} ÷ {d2} km = **{ms(pace2)} per km**, against {ms(pace1)} per km in the 5K.

The prediction asks for a pace {pace2 - pace1:.0f} s per km slower than the 5K, which is what the 1.06 exponent builds in. The same 5K predicts a marathon of {hms(mar)}.

## How the exponent changes marathon predictions

Riegel's 1.06 fits trained runners. Higher values model a steeper slowdown and suit runners with lower mileage.

| Recent race | Exponent 1.06 | Exponent 1.07 | Exponent 1.08 |
|---|---|---|---|
{xrows}
The gap grows with the distance jump: from a 5K the three exponents spread the marathon by more than ten minutes, from a half marathon by only a few.

## Using a prediction in practice

Run the first third of the target race at or slightly slower than the predicted pace and check how it feels; most runners who miss a predicted marathon time do so by starting faster than their prediction. A tune-up half marathon four to six weeks before a marathon gives a much better forecast than a 5K run months earlier.

## Common mistakes

- **Using an old result.** Fitness changes in weeks; a race from last season can be minutes away from current form.
- **Predicting from a training run.** The formula needs an all-out race effort; a comfortable long run makes the prediction too slow.
- **Ignoring the course.** A flat, fast 5K predicts a hilly half marathon too optimistically.
- **Trusting big jumps in distance.** A 5K to marathon prediction needs marathon training behind it; without long runs the real time is often 10 to 20 minutes slower.
- **Mixing units.** Enter both distances in the same unit; a 5K entered as 5 and a half marathon entered as 13.1 miles gives nonsense.
''')

# ================================================================ Net run rate
rf, bf, ra, bb = 1650, 1140, 1580, 1200
of, ob = bf / 6, bb / 6
nrr = rf / of - ra / ob
assert of == 190 and ob == 200 and round(nrr, 3) == 0.784
# effect of the next T20 match, batting first and scoring 170 in 20 overs
nrows = ''
for label, s_for, b_for, s_ag, b_ag in [
        ('Win by 50 runs', 170, 120, 120, 120),
        ('Win by 10 runs', 170, 120, 160, 120),
        ('Lose, opponents chase 171 in 18 overs', 170, 120, 171, 108),
        ('Bowled out for 120, lose by 50 runs', 120, 120, 170, 120)]:
    n2 = (rf + s_for) / ((bf + b_for) / 6) - (ra + s_ag) / ((bb + b_ag) / 6)
    nrows += f"| {label} | {n2:+.3f} | {n2 - nrr:+.3f} |\n"
win50 = (rf + 170) / ((bf + 120) / 6) - (ra + 120) / ((bb + 120) / 6)
# averaging per-match NRR is wrong: two matches
m1 = 101 / 10 - 100 / 20          # chased 101 in 10 overs
m2 = 150 / 20 - 151 / 15          # opponents chased 151 in 15 overs
avg = (m1 + m2) / 2
agg = (101 + 150) / 30 - (100 + 151) / 35
assert abs(m1 - 5.1) < 1e-9 and abs(avg - 1.2667) < 1e-3 and abs(agg - 1.1952) < 1e-3

edit('sports/net-run-rate', date=U,
     description="Net run rate calculator for cricket tournaments: enter runs and balls for and against to get NRR, with the all out rule and worked examples.",
     intro=("Net run rate (NRR) separates cricket teams that finish level on points by comparing how fast they score with how fast they concede. "
            "This net run rate calculator takes tournament totals of runs and balls, for and against, and returns NRR.\n\n"
            "Team analysts, fans and tournament organisers use it during a league to see what margin of victory a side needs to climb "
            "above a rival on the table."),
     phrase='net run rate calculator',
     faq_replace=[('How is net run rate calculated?', 'How is net run rate calculated?',
                   'NRR = runs scored ÷ overs faced minus runs conceded ÷ overs bowled, using totals across all matches, not an average of each match.')],
     faq_add=[('Are no result matches included in net run rate?',
               'No. Under ICC playing conditions, matches abandoned without a result are left out of NRR entirely. Completed matches decided on the DLS method count, using the revised overs.'),
              ('Why can I not average each match\'s net run rate?',
               f'Because NRR is built from aggregate runs and overs. Two matches with NRRs of {m1:+.2f} and {m2:+.2f} average {avg:+.2f}, '
               f'but the tournament NRR from the totals (251 runs in 30 overs for, 251 in 35 against) is {agg:+.2f}, because the matches lasted different numbers of overs.')],
     body_add=f'''## Worked example with the default inputs

A team has scored {rf:,} runs from {bf:,} balls and conceded {ra:,} runs from {bb:,} balls.

1. Overs faced: {bf:,} ÷ 6 = {of:.0f} overs; overs bowled: {bb:,} ÷ 6 = {ob:.0f} overs
2. Run rate for: {rf:,} ÷ {of:.0f} = {rf / of:.3f}
3. Run rate against: {ra:,} ÷ {ob:.0f} = {ra / ob:.3f}
4. NRR = {rf / of:.3f} minus {ra / ob:.3f} = **{nrr:+.3f}**

The team scores about {(rf / of - ra / ob):.2f} runs per over more than its opponents. Working in balls avoids the usual error with overs written as 18.4, which is 18 overs and 4 balls (112 balls), not 18.4 overs.

## How one more match moves the NRR

Suppose the next game is a T20 and the team bats first and makes 170 in 20 overs. Starting from {nrr:+.3f}:

| Result | New NRR | Change |
|---|---|---|
{nrows}
A big win lifts NRR, but a narrow win can still lower it: 170 runs in 20 overs is a rate of 8.50, below the team's current {rf / of:.2f}, so a 10 run win nudges NRR down. A heavy defeat while bowled out costs the most, which is why sides chasing a semi-final place often need a specific margin.

## The rules that change the overs

- **All out:** a team bowled out is charged its full quota of overs (20 in a T20, 50 in an ODI), whatever overs it actually faced.
- **Successful chase:** the chasing side is charged only the overs it took, so winning quickly helps NRR.
- **Reduced matches:** in a rain-shortened game the revised overs and target under DLS are used for both sides.
- **No result:** abandoned matches are excluded from both runs and overs.

## Common mistakes

- **Typing overs as decimals.** 18.2 overs means 18 overs and 2 balls, 18.333 in decimal; entering 18.2 overstates the run rate slightly.
- **Forgetting the all out rule.** A side bowled out for 120 in 15 overs must be charged 20 overs, not 15.
- **Averaging match NRRs.** Only tournament totals give the official figure.
- **Including abandoned games.** Matches without a result add nothing to runs or overs.
- **Using runs per ball.** NRR is quoted in runs per over; dividing by balls gives a number six times smaller.
''')

# ================================================================ Jump height
t = 0.550
h = G0 * t ** 2 / 8
v = G0 * t / 2
assert round(h * 100, 1) == 37.1 and round(v, 2) == 2.70
rise = t / 2
mass = 75
sayers = 60.7 * h * 100 + 45.3 * mass - 2055
assert round(sayers) == 3593
frames240 = t * 240
assert abs(frames240 - 132) < 1e-9
jrows = ''
for inch in (10, 15, 20, 25, 30, 35):
    hh = inch * 0.0254
    tt = math.sqrt(8 * hh / G0)
    vv = math.sqrt(2 * G0 * hh)
    jrows += f"| {inch} in ({hh * 100:.1f} cm) | {tt * 1000:.0f} ms | {vv:.2f} m/s | {tt * 240:.0f} |\n"
# effect of a 20 ms timing error
h_plus = G0 * (t + 0.020) ** 2 / 8
err_cm = (h_plus - h) * 100

edit('sports/jump-height', date=U,
     description="Vertical jump height calculator from hang time: enter flight time to get jump height and take-off speed, with a frame counting method.",
     intro=("A vertical jump can be measured without a wall or a tape, because the time spent in the air fixes how high the body rose. "
            "This vertical jump height calculator turns flight time into jump height and take-off speed.\n\n"
            "Coaches, physiotherapists and athletes use it with jump mats or slow motion video to test leg power, track training "
            "and check fatigue before a session."),
     phrase='vertical jump height calculator',
     replace=[(f'overstates height {EM} land with straight legs', 'overstates height, so land with straight legs')],
     faq_replace=[('How do I measure hang time?', 'How do I measure hang time?',
                   'Use a jump mat, force plate or slow motion video, and count the time from take-off to landing.'),
                  ('What is a good vertical jump?', 'What is a good vertical jump?',
                   'Around 40 to 50 cm is typical for active adult men and 30 to 40 cm for women; elite basketball players can exceed 75 cm.')],
     faq_add=[('How accurate is a phone video measurement?',
               f'At 240 frames per second each frame is about 4 ms. Misjudging take-off or landing by 20 ms in a {t * 1000:.0f} ms jump changes the height by about {err_cm:.1f} cm, so average three jumps.'),
              ('Why does a jump mat give a different result from a jump and reach test?',
               'A mat measures the rise of the centre of mass from flight time, while jump and reach adds arm reach and shoulder lift at the top, so the two numbers are not directly comparable.')],
     body_add=f'''## Worked example with the default inputs

An athlete is in the air for {t * 1000:.0f} ms.

1. Time rising: {t:.3f} ÷ 2 = {rise:.3f} s (the rise and the fall take equal time)
2. Jump height: h = 9.80665 × {t:.2f}² ÷ 8 = **{h * 100:.1f} cm** ({h / 0.0254:.1f} in)
3. Take-off speed: v = 9.80665 × {t:.2f} ÷ 2 = **{v:.2f} m/s**
4. For a {mass} kg athlete the Sayers equation gives 60.7 × {h * 100:.1f} + 45.3 × {mass} minus 2,055 = **{sayers:,.0f} W** of peak power.

On 240 fps video this jump lasts {frames240:.0f} frames.

## Target heights in inches

Many teams record jumps in inches. This table gives the flight time, take-off speed and 240 fps frame count needed for each height:

| Jump height | Flight time | Take-off speed | Frames at 240 fps |
|---|---|---|---|
{jrows}
## Jump tests in training

The countermovement jump (dip and jump with hands on hips) is the standard test; a squat jump from a held half squat removes the stretch reflex and is usually 2 to 4 cm lower. Adding an arm swing raises height by roughly 10 percent. Many strength coaches test three jumps before heavy sessions: a drop of more than about 5 percent from the athlete's normal is a common sign of fatigue.

## Common mistakes

- **Tucking the knees in the air.** Landing with bent hips or knees lengthens the flight and inflates the height.
- **Comparing different jump types.** Countermovement, squat and arm swing jumps give different numbers; test the same way every time.
- **Counting frames carelessly.** Take-off is the first frame with both toes off the ground, landing the first frame with a toe touching.
- **Using jump and reach norms.** Standing reach tests measure something different, so their benchmarks do not apply to flight time results.
- **Testing on a soft surface.** Grass or sand absorbs energy and lowers the jump; use a firm floor for repeat tests.
''')

# ================================================================ Pace calculator (featured)
d, tm = 10.0, 55 * 60.0
pk = tm / d
pm = pk * 1.609344
spd = d / (tm / 3600)
assert pk == 330 and ms(pm) == '8:51' and round(spd, 1) == 10.9
half_split = tm / 2
neg1, neg2 = 28 * 60.0, 27 * 60.0
assert neg1 + neg2 == tm
krows = ''
for k in range(1, 11):
    even = pk * k
    neg = neg1 / 5 * k if k <= 5 else neg1 + neg2 / 5 * (k - 5)
    krows += f"| {k} km | {ms(even)} | {ms(neg)} |\n"
gps = 10.15
watch_pace = tm / gps
assert ms(watch_pace) == '5:25'
mile_pace_from_watch = watch_pace * 1.609344

edit('sports/pace-calculator', date=U, allow_featured=True,
     intro=("Running pace is the time you take for each kilometre or mile, and it ties together distance, finish time and speed. "
            "This running pace calculator finds your pace per km and per mile and your average speed from a distance and a time.\n\n"
            "Runners use it to set goal paces before a race, plan split times for a watch band, and check what pace a target "
            "time needs in training."),
     phrase='running pace calculator',
     faq_replace=[('How do I calculate running pace?', 'How do I calculate running pace?',
                   'Divide your time by the distance. 55 minutes for 10 km is 5.5 minutes per km, which is 5:30 per km.')],
     faq_add=[('Why does my watch show a faster pace than my official result?',
               f'GPS usually measures a race slightly long because you do not run the exact shortest line. If a 10 km race reads {gps} km on the watch, '
               f'a {hms(tm)[2:]} finish shows {ms(watch_pace)} per km instead of {ms(pk)}.'),
              ('Should I use gun time or chip time for pace?',
               'Use chip time. It runs from when you cross the start mat to the finish, while gun time includes the wait to reach the start line in a big field.')],
     body_add=f'''## Worked example with the default inputs

A runner finishes {d:.0f} km in {tm / 60:.0f}:00.

1. Pace per km: {tm:,.0f} s ÷ {d:.0f} km = {pk:.0f} s = **{ms(pk)} per km** (5.50 decimal minutes)
2. Pace per mile: {pk:.0f} s × 1.609344 = {pm:.1f} s = **{ms(pm)} per mile**
3. Average speed: {d:.0f} km ÷ {tm / 3600:.4f} h = **{spd:.2f} km/h**
4. Halfway split at even pace: **{ms(half_split)}** at 5 km.

## Split plan for the default 10 km

Cumulative times at each kilometre, run evenly or as a negative split (28:00 for the first 5 km, 27:00 for the second, so {ms(neg1 / 5)} then {ms(neg2 / 5)} per km):

| Marker | Even pace | Negative split |
|---|---|---|
{krows}
Both plans finish in {tm / 60:.0f}:00, but the negative split banks less early speed and usually feels easier over the final 3 km.

## Pace on a GPS watch

Race courses are measured along the shortest legal line, while a runner weaving round others covers 1 to 2 percent more. On a {gps} km watch reading the displayed average is {ms(watch_pace)} per km ({ms(mile_pace_from_watch)} per mile), not the official {ms(pk)}. To hit an official target, aim for a watch pace about 5 s per km faster, or use manual lap splits at the course markers.

## Common mistakes

- **Reading decimal pace as minutes and seconds.** 5.50 min/km is 5:30, not 5:50.
- **Trusting GPS distance over course markers.** A watch that reads long makes the pace look faster than the official result.
- **Using gun time.** In a crowded start, gun time can add a minute or more and makes the pace look slower than it was.
- **Mixing kilometres and miles.** A 5:30 pace per km is 8:51 per mile; entering a mile distance as kilometres gives a pace 1.6 times too slow.
- **Planning an even pace on a hilly course.** Aim for even effort instead; climbs cost time that the descents only partly give back.
''')

print('done', len(__import__('inplace').DONE))

# ======================================================================= SECTION _expand_c19.py
"""Expand (2026-12-07), section c19: sports/golf-handicap, sports/running-cadence, other/screen-ppi,
other/cat-age, other/grade-percentage, other/aspect-ratio, other/download-time.
Rewrites each intro as 2 short paragraphs, adds worked examples, practice notes, computed reference tables,
Common mistakes and FAQs. Every number is computed here from each page's default inputs and equations.
Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-07'
M = chr(0x2212)


def c(x, d=0):
    return f"{x:,.{d}f}"


def mmss(minutes):
    s = round(minutes * 60)
    return f"{s // 60}:{s % 60:02d}"


# ---------------------------------------------------------------- Golf score differential
s, cr, sl, pcc = 92.0, 71.2, 128.0, 0.0
sd = 113 / sl * (s - cr - pcc)
assert abs(sd - 18.3625) < 1e-9
# 20 recent rounds on mixed courses: (score, rating, slope)
rounds = [(92, 71.2, 128), (88, 70.1, 125), (95, 72.4, 134), (90, 69.8, 121), (86, 71.2, 128),
          (97, 72.4, 134), (89, 70.1, 125), (91, 69.8, 121), (94, 71.2, 128), (87, 70.1, 125),
          (93, 72.4, 134), (85, 69.8, 121), (96, 71.2, 128), (90, 70.1, 125), (88, 72.4, 134),
          (92, 69.8, 121), (89, 71.2, 128), (98, 70.1, 125), (87, 72.4, 134), (91, 69.8, 121)]
assert len(rounds) == 20
diffs = [round(113 / b * (a - r), 1) for a, r, b in rounds]
best8 = sorted(diffs)[:8]
hi = round(sum(best8) / 8, 1)
ch = hi * 128 / 113 + (71.2 - 72)
ph = ch * 0.95
best8_txt = ', '.join(f"{d:.1f}" for d in best8)
slopes = [100, 113, 120, 128, 135, 145, 155]
grows = ''.join(f"| {b} | {113 / b * (92 - 71.2):.1f} | {113 / b * (92 - 71.2 - 1):.1f} | {113 / b * (92 - 71.2 + 1):.1f} |\n" for b in slopes)

edit('sports/golf-handicap', date=U,
     intro=("A score differential measures one round against the difficulty of the course and tees you played. "
            "This golf handicap calculator turns your adjusted gross score, course rating, slope rating and PCC into the differential used by the World Handicap System.\n\n"
            "Club golfers use it to check the figure their app posts, and to see how their Handicap Index will move before the next revision."),
     phrase='golf handicap calculator',
     description='Calculate a golf score differential from adjusted gross score, course rating, slope and PCC, the number the World Handicap System averages.',
     body_add=f'''## Worked example: from 20 rounds to a playing handicap

The default round is 92 on tees rated 71.2 with slope 128 and no PCC adjustment:

- Strokes over the rating: 92 {M} 71.2 {M} 0 = 20.8
- Slope factor: 113 ÷ 128 = {113 / 128:.4f}
- Differential: {113 / 128:.4f} × 20.8 = {sd:.4f}, shown as **{sd:.1f}**

Now suppose this is one of 20 recent rounds played on three courses. Each round gets its own differential using the rating and slope of the tees played that day. Sorting the 20 values, the best eight are {best8_txt}. Their average is {sum(best8) / 8:.3f}, so the Handicap Index is **{hi:.1f}**.

On the default course (slope 128, rating 71.2, par 72) that index gives a Course Handicap of {hi:.1f} × 128 ÷ 113 + (71.2 {M} 72) = {ch:.2f}, which rounds to **{round(ch)}**. In an individual stroke play competition the recommended allowance is 95%, so the Playing Handicap is {ch:.2f} × 0.95 = {ph:.2f}, rounded to **{round(ph)}** (the allowance is applied before rounding).

## How slope changes the same score

A gross 92 on a course rated 71.2 gives a different differential depending on slope, and on the PCC set for the day:

| Slope | PCC 0 | PCC +1 | PCC {M}1 |
|---|---|---|---|
{grows}
A high slope shrinks the differential because the same strokes over rating are a better effort on a harder course for a higher handicap player.

## Caps and exceptional scores

The index cannot rise without limit. Once you have 20 scores, a **soft cap** halves any increase of more than 3.0 strokes above your lowest index of the last 12 months, and a **hard cap** stops it rising more than 5.0. A single differential 7.0 to 9.9 strokes below your index cuts the index by a further 1.0, and 10.0 or more cuts it by 2.0. The maximum Handicap Index is 54.0.

## Common mistakes

- **Using the gross score.** Holes must be capped at net double bogey first. An 8 on a par 4 hole where you receive one stroke is entered as 7, because the limit is par 4 + 2 + 1 stroke.
- **Taking rating and slope from the wrong tees.** Men's and women's ratings differ even from the same tee box, so use the pair printed for your gender and tees.
- **Subtracting par instead of course rating.** Par only enters the Course Handicap formula, never the score differential.
- **Treating PCC as your own adjustment.** PCC is calculated by the handicap authority from all scores returned that day and is between {M}1 and +3. Leave it at 0 until it is published.
- **Expecting the index to change after every round.** Only rounds that enter or leave the best eight of the last 20 move it.
''',
     faq_add=[('What is the maximum Handicap Index?',
               'Under the World Handicap System the maximum Handicap Index is 54.0 for all golfers. Course Handicaps can be higher than 54 on courses with a high slope rating.'),
              ('What is the difference between Course Handicap and Playing Handicap?',
               f'Course Handicap is the strokes you receive from a given set of tees. Playing Handicap applies the format allowance, such as 95% for individual stroke play, so an unrounded Course Handicap of {ch:.2f} becomes {round(ph)}.')])

# ---------------------------------------------------------------- Running cadence
cad, stp = 170.0, 1.1
v = cad * stp / 60            # m/s
vk = v * 3.6
pk = 1000 / v / 60
assert abs(vk - 11.22) < 1e-9 and abs(pk - 5.3476) < 1e-3
# runner raising cadence 5% at the same pace
c0, s0 = 160.0, 1.2
c1 = c0 * 1.05
s1 = c0 * s0 / c1
p0 = 1000 / (c0 * s0)
assert abs(c1 - 168) < 1e-9 and abs(s1 - 1.142857) < 1e-6
paces = [7.0, 6.0, 5.0, 4.5, 4.0, 3.5]
cads = [160, 170, 180, 190]
prow = ''
for p in paces:
    prow += f"| {mmss(p)} /km | " + ' | '.join(f"{1000 / p / cc:.2f} m" for cc in cads) + ' |\n'
step_5min_180 = 1000 / 5 / 180

edit('sports/running-cadence', date=U,
     intro=("Cadence is how many steps you take per minute, and step length is how far each one carries you. "
            "This running cadence calculator multiplies the two to give speed and pace, or works back to your step length from a known pace.\n\n"
            "Runners and coaches use it to check whether a faster pace came from quicker or longer steps, and to plan gradual cadence changes when working on overstriding."),
     phrase='running cadence calculator',
     description='Calculate running speed and pace from cadence and step length, or find the step length behind a pace, with a step length table by pace.',
     body_add=f'''## Worked example: the default run and a 5% cadence change

At the defaults of {cad:.0f} steps per minute and {stp} m per step:

- Distance per minute: {cad:.0f} × {stp} = {cad * stp:.0f} m
- Speed: {cad * stp:.0f} ÷ 60 = {v:.4f} m/s, or **{vk:.2f} km/h**
- Pace: 1,000 ÷ {cad * stp:.0f} = {pk:.4f} min/km, which is **{mmss(pk)} per km**

A runner currently at {c0:.0f} spm with {s0} m steps runs {mmss(p0)} per km. Raising cadence by 5% gives {c1:.0f} spm. To hold the same easy pace, each step must shorten to {c0 * s0:.0f} ÷ {c1:.0f} = **{s1:.3f} m**, about {(s0 - s1) * 100:.1f} cm shorter. That shorter step usually lands closer under the hips, which is the point of the change.

## Step length needed for each pace

Step length (one foot to the other) that each cadence needs to hold a pace:

| Pace | 160 spm | 170 spm | 180 spm | 190 spm |
|---|---|---|---|---|
{prow}
At a fixed 170 spm, going from 6:00 to 4:00 per km needs a step 50% longer. Real runners raise both, but step length usually does most of the work.

## Using cadence in training

Measure cadence on a flat stretch at your normal easy pace, then again at threshold pace. A gap of 10 to 15 spm between the two is normal. If easy cadence sits below about 155 spm with a heavy heel strike, a metronome set 5% higher for a few minutes of each run is a common drill. Hill running also raises cadence naturally because steps shorten on the climb.

## Common mistakes

- **Counting one foot and forgetting to double.** Many watches show strides per minute (one foot), which reads about 85 instead of 170.
- **Entering stride length as step length.** A stride is two steps, so a 2.2 m stride means a 1.1 m step in this calculator.
- **Comparing cadence across different paces.** Cadence rises with speed, so an easy run at 162 and a 5 km race at 178 can both be normal.
- **Chasing 180 spm in one jump.** Changes above 10% at once usually feel forced and raise effort without any benefit.
- **Trusting treadmill speed to calibrate.** Belt speed and wrist cadence can both drift; check step length on a measured 400 m track lap.
''',
     faq_add=[('How does height affect running cadence?',
               'Taller runners with longer legs usually take longer steps and run at a slightly lower cadence at the same pace. Compare your cadence with your own history rather than a fixed number.'),
              ('What step length do I need for 5:00 per km at 180 spm?',
               f'1,000 m in 5 minutes is 200 m per minute, so each of 180 steps must cover 200 ÷ 180 = {step_5min_180:.2f} m.')])

# ---------------------------------------------------------------- Screen PPI
w, h, d = 2560.0, 1440.0, 27.0
diag_px = math.hypot(w, h)
ppi = diag_px / d
pitch = 25.4 / ppi
assert abs(ppi - 108.786) < 1e-3 and abs(pitch - 0.23349) < 1e-4
ar = math.hypot(16, 9)
win = d * 16 / ar
hin = d * 9 / ar
# 4K at 150% scaling
ppi4k = math.hypot(3840, 2160) / 27
eff = (3840 / 1.5, 2160 / 1.5)
sizes = [24, 27, 32, 43, 55, 65]
srows = ''
for z in sizes:
    ww = z * 16 / ar * 2.54
    hh = z * 9 / ar * 2.54
    srows += f"| {z} in | {ww:.1f} × {hh:.1f} cm | {ww * hh / 10000:.3f} m² | {math.hypot(1920, 1080) / z:.0f} | {math.hypot(3840, 2160) / z:.0f} |\n"
eye = 1 / math.tan(math.radians(1 / 60))  # inches per pixel distance ratio
dist_cm = eye / ppi * 2.54

edit('other/screen-ppi', date=U,
     intro=("Pixel density is the number of pixels packed into each inch of a display, measured along the diagonal. "
            "This screen PPI calculator works it out from the horizontal and vertical resolution and the diagonal size, and adds the dot pitch.\n\n"
            "Buyers use it to compare monitors, laptops and phones of different sizes, and designers use it to judge how sharp text and icons will look at normal viewing distance."),
     phrase='screen PPI calculator',
     body_add=f'''## Worked example: 27 inch 1440p monitor

For the default {w:.0f} × {h:.0f} panel with a 27 inch diagonal:

1. Diagonal in pixels: √({w:.0f}² + {h:.0f}²) = √{w * w + h * h:,.0f} = {diag_px:.2f} px
2. Pixel density: {diag_px:.2f} ÷ 27 = **{ppi:.1f} PPI**
3. Dot pitch: 25.4 mm ÷ {ppi:.2f} = **{pitch:.4f} mm**

Because the panel is 16:9, its visible area is {win:.2f} × {hin:.2f} inches ({win * 2.54:.1f} × {hin * 2.54:.1f} cm). With 20/20 vision resolving about one arcminute, single pixels blend together beyond roughly {dist_cm:.0f} cm, close to a normal desk distance.

A 27 inch 4K panel reaches {ppi4k:.1f} PPI. At 150% scaling it gives the same {eff[0]:.0f} × {eff[1]:.0f} working space as the 1440p screen, with each interface element drawn from 2.25 times as many pixels.

## Screen size, area and density for 16:9 panels

| Diagonal | Width × height | Area | PPI at 1080p | PPI at 4K |
|---|---|---|---|---|
{srows}
Area grows with the square of the diagonal, so a 32 inch panel has {(32 / 27) ** 2:.2f} times the area of a 27 inch one. That is why the same resolution looks visibly softer on the larger screen.

## Measuring a screen yourself

The diagonal is measured across the lit area, corner to corner, not across the bezel. If a manufacturer lists only width and height in millimetres, the diagonal in inches is √(width² + height²) ÷ 25.4. Resolution is the native panel resolution shown in the display settings as recommended.

## Common mistakes

- **Measuring over the bezel.** Adding a 1 cm frame each side makes the diagonal look larger and the PPI lower than it really is.
- **Using the scaled resolution.** A laptop set to "looks like 1440 × 900" still has its native pixels; PPI uses the native count.
- **Assuming every screen is 16:9.** Many laptops are 16:10 or 3:2; enter the real resolution and the formula handles the shape.
- **Confusing PPI with printer DPI.** DPI counts ink dots on paper and is a separate measure from screen pixel density.
- **Rounding the diagonal.** A "27 inch" monitor is often 27.0 but a "24 inch" one can be 23.8, which changes PPI by about 1%.
''',
     faq_add=[('How do I find a screen\'s width and height from its diagonal?',
               f'For a 16:9 screen, width = diagonal × 16 ÷ {ar:.3f} and height = diagonal × 9 ÷ {ar:.3f}. A 27 inch monitor is {win:.1f} × {hin:.1f} inches.'),
              ('Does a curved monitor have a different PPI?',
               'No. The diagonal and pixel count are measured along the panel surface, so the PPI is the same as a flat panel with the same size and resolution.')])

# ---------------------------------------------------------------- Cat age
def cat_h(a):
    return 15 * min(a, 1) + 9 * max(0, min(a, 2) - 1) + 4 * max(0, a - 2)


a = 8.0
hcat = cat_h(a)
assert hcat == 48
half = cat_h(0.5)
rev60 = 2 + (60 - 24) / 4
assert rev60 == 11 and cat_h(rev60) == 60
ages = [1, 2, 4, 6, 8, 10, 12, 15, 18]
crow = ''.join(f"| {x} | {cat_h(x):.0f} | {7 * x} | {7 * x - cat_h(x):+.0f} |\n" for x in ages)

edit('other/cat-age', date=U,
     intro=("Cats mature very fast, reaching adulthood within two years, and then age at a slower steady rate. "
            "This cat age calculator converts your cat's age in years into a human-equivalent age using the 15, 9, then 4 a year guideline.\n\n"
            "Owners use it to understand which life stage their cat is in, and to know when senior check-ups, diet changes and blood tests usually begin."),
     phrase='cat age calculator',
     body_add=f'''## Worked example: an 8 year old cat

With the default age of 8 years the guideline adds three parts:

- First year: 15
- Second year: + 9, giving 24
- Years 3 to 8: 6 × 4 = 24
- Total: 15 + 9 + 24 = **{hcat:.0f} human years**

A 6 month kitten is entered as 0.5 years and gives 15 × 0.5 = {half:.1f}, shown as {half:.0f}. Working backwards, a cat the equivalent of a 60 year old person is 2 + (60 {M} 24) ÷ 4 = **{rev60:.0f} years old**, the usual age for twice-yearly vet visits to start.

## Why the "multiply by 7" rule fails for cats

| Cat age | This guideline | 7 × age | Difference |
|---|---|---|---|
{crow}
The simple rule makes young cats far too young and old cats far too old. A 15 year old cat is not 105 in human terms, and a 1 year old cat is already physically adult.

## Using the human age in practice

The human figure is a way to picture life stage, not a medical age. It helps owners plan care: vaccination and neutering in the first year, weight watching in middle age when many indoor cats gain fat, and from the early teens closer monitoring of kidneys, thyroid and teeth. Breed, body condition and indoor living all shift how a particular cat ages.

## Common mistakes

- **Entering months as years.** A 4 month kitten is 0.33 years, not 4. Divide months by 12.
- **Guessing the age of a rescue cat.** Vets estimate it from teeth wear, eye lens clarity and coat; the estimate can be off by a few years in adults.
- **Treating the result as exact.** Two cats of the same age can be in very different health; the number is a guide.
- **Using the dog chart.** Dog ageing depends strongly on size, while cats of most breeds follow one curve.
''',
     faq_add=[('How do vets estimate the age of a rescue cat?',
               'Kittens are aged from their teeth, which erupt on a known schedule. In adults, vets look at tartar and tooth wear, cloudiness of the eye lens, coat and muscle tone, so the estimate is a range rather than an exact age.'),
              ('Is the 7 years rule right for cats?',
               f'No. It underestimates young cats and overestimates old ones. A 2 year old cat is about 24 in human terms, not 14, and a 15 year old is about {cat_h(15):.0f}, not 105.')])

# ---------------------------------------------------------------- Grade percentage
sc, tot = 42.0, 50.0
p = sc / tot
assert abs(p - 0.84) < 1e-12
need90 = 0.9 * tot - sc
w_hw, w_q, w_t = 0.2, 0.3, 0.5
g_hw, g_q, g_t = 92.0, 78.0, 84.0
weighted = w_hw * g_hw + w_q * g_q + w_t * g_t
assert abs(weighted - 83.8) < 1e-9
# total points vs averaged percentages
t1, t2 = (18, 20), (60, 100)
avg_pct = (t1[0] / t1[1] + t2[0] / t2[1]) / 2 * 100
tot_pct = (t1[0] + t2[0]) / (t1[1] + t2[1]) * 100
totals = [10, 20, 25, 40, 50, 80, 100]
trows = ''.join(f"| {t} | {0.6 * t:g} | {0.7 * t:g} | {0.8 * t:g} | {0.9 * t:g} |\n" for t in totals)

edit('other/grade-percentage', date=U,
     intro=("A test score becomes a percentage when you divide the points earned by the points possible. "
            "This grade percentage calculator does that division, shows the letter grade on the common US 10-point scale, and can solve for the score you need.\n\n"
            "Students use it to check marked papers and set targets, while teachers and tutors use it to convert raw marks quickly when tests have different totals."),
     phrase='grade percentage calculator',
     description='Convert a test score to a percentage and letter grade, or find the points needed for a target grade, with tables for common test totals.',
     body_add=f'''## Worked example: 42 out of 50

1. Percentage: 42 ÷ 50 = {p:.2f}, or **{p * 100:.0f}%**
2. Letter grade on the 10-point scale: 84% falls in 80 to 89, a **B**
3. Points needed for an A (90%): 0.90 × 50 = {0.9 * tot:.0f}, so {need90:.0f} more points

Suppose the course weights homework 20%, quizzes 30% and tests 50%, and the student holds {g_hw:.0f}%, {g_q:.0f}% and {g_t:.0f}%. The course grade is 0.2 × {g_hw:.0f} + 0.3 × {g_q:.0f} + 0.5 × {g_t:.0f} = {w_hw * g_hw:.1f} + {w_q * g_q:.1f} + {w_t * g_t:.0f} = **{weighted:.1f}%**, still a B.

## Points needed for each grade

Minimum points for the 10-point cut-offs at common test totals:

| Total points | D (60%) | C (70%) | B (80%) | A (90%) |
|---|---|---|---|---|
{trows}
If a cut-off lands on a fraction, such as 22.5 out of 25, the student needs 23 points unless half marks are given.

## Averaging tests with different totals

Two ways of combining scores give different answers. With {t1[0]}/{t1[1]} on a quiz and {t2[0]}/{t2[1]} on an exam, averaging the two percentages gives {avg_pct:.1f}%, while adding the points gives {t1[0] + t2[0]}/{t1[1] + t2[1]} = {tot_pct:.1f}%. The points method gives the larger test more weight. Check which one the syllabus uses.

## Common mistakes

- **Averaging percentages when the course uses total points.** As above, the two methods can differ by several percentage points.
- **Assuming 89.5% rounds to an A.** Some teachers round, others do not; the cut-off is set by the course policy.
- **Counting extra credit in the total.** Bonus points add to the score but not to the points possible.
- **Applying the US scale everywhere.** UK, Indian and European systems use different bands, as shown above.
- **Ignoring dropped scores.** If the lowest quiz is dropped, remove both its score and its total before dividing.
''',
     faq_add=[('Should I average percentages or add up total points?',
               f'Use the method in your syllabus. Adding points weights each test by its size; averaging percentages weights every test equally. {t1[0]}/{t1[1]} and {t2[0]}/{t2[1]} give {tot_pct:.1f}% by points and {avg_pct:.1f}% by averaging.'),
              ('Does 89.5% round up to an A?',
               'Only if your teacher or school rounds grades. Many gradebooks round to the nearest whole percent, but others require a full 90.0%, so check the course policy.')])

# ---------------------------------------------------------------- Aspect ratio
rw, rh, nw = 16.0, 9.0, 1280.0
nh = nw * rh / rw
assert nh == 720
g = math.gcd(1080, 1350)
assert (1080 // g, 1350 // g) == (4, 5)
new_h45 = 1600 * 5 / 4
# fit 4000x3000 photo into 1920x1080 frame
sc_fit = min(1920 / 4000, 1080 / 3000)
fw, fh = 4000 * sc_fit, 3000 * sc_fit
bar = (1920 - fw) / 2
assert abs(fw - 1440) < 1e-9 and abs(fh - 1080) < 1e-9 and abs(bar - 240) < 1e-9
targets = [('9:16', 9, 16), ('4:5', 4, 5), ('1:1', 1, 1), ('4:3', 4, 3), ('21:9 (64:27)', 64, 27)]
crop_rows = ''
for name, a1, b1 in targets:
    r = a1 / b1
    if r < 16 / 9:
        cw, chh = 1080 * r, 1080
    else:
        cw, chh = 1920, 1920 / r
    crop_rows += f"| {name} | {cw:.0f} × {chh:.0f} | {cw * chh / (1920 * 1080) * 100:.1f}% |\n"
uw = 2560 / 1080

edit('other/aspect-ratio', date=U,
     intro=("Aspect ratio is the proportion between an image's width and height, written as two numbers such as 16:9. "
            "This aspect ratio calculator keeps that proportion fixed and finds the missing width or height when you resize a picture, video or screen layout.\n\n"
            "Video editors, photographers, web designers and social media managers use it to export at exact pixel sizes without stretching, squashing or unexpected black bars."),
     phrase='aspect ratio calculator',
     description='Find the missing width or height that keeps an aspect ratio such as 16:9 or 4:5, with crop and fit examples for video, photos and social posts.',
     body_add=f'''## Worked example: resizing and fitting

With the default 16:9 ratio and a new width of 1,280 px:

- Height = 1,280 × 9 ÷ 16 = **{nh:.0f} px**

To find the ratio of an Instagram portrait image of 1,080 × 1,350, divide both by their greatest common divisor of {g}: the result is **4:5**. Scaling it to 1,600 px wide keeps the ratio at a height of 1,600 × 5 ÷ 4 = {new_h45:.0f} px.

Fitting a 4,000 × 3,000 (4:3) photo inside a 1,920 × 1,080 video frame uses the smaller of the two scale factors: 1,920 ÷ 4,000 = 0.48 and 1,080 ÷ 3,000 = {1080 / 3000:.2f}. The photo becomes **{fw:.0f} × {fh:.0f}**, leaving pillarbox bars of {bar:.0f} px on each side.

## How much of a 1080p frame survives a crop

Cropping a 1,920 × 1,080 video to other shapes, keeping as much as possible:

| Target ratio | Cropped size | Area kept |
|---|---|---|
{crop_rows}
Cropping landscape video to 9:16 for Shorts or Reels keeps less than a third of the frame, which is why vertical versions are often reframed shot by shot.

## Working with video encoders

Most video codecs store colour at half resolution, so width and height must be even numbers, and many encoders prefer multiples of 8 or 16. If a calculated height is 607.5 px, use 608 and accept a ratio error of under 0.1%.

## Common mistakes

- **Entering the ratio upside down.** A vertical 9:16 frame needs 9 as the width value; 16:9 gives a landscape result.
- **Trusting "21:9" as exact.** Ultrawide 2,560 × 1,080 monitors are 64:27, or {uw:.3f}:1, not 2.333:1.
- **Resizing width and height by different percentages.** Any unequal scaling stretches faces and circles.
- **Leaving odd pixel sizes.** Odd dimensions can make an export fail or add a one pixel green line.
- **Ignoring pixel aspect ratio.** Some anamorphic and older SD video uses non-square pixels, so the stored size differs from the display shape.
''',
     faq_add=[('Why is a 2560 × 1080 monitor called 21:9?',
               f'21:9 is a marketing name. The exact ratio of 2,560 × 1,080 is 64:27, which is {uw:.3f}:1, slightly wider than 21 ÷ 9 = 2.333.'),
              ('Should video dimensions be even numbers?',
               'Yes. Common codecs such as H.264 store colour at half the resolution, so encoders need even widths and heights and some prefer multiples of 16.')])

# ---------------------------------------------------------------- Download time
size_gb, sp, ef = 5.0, 100.0, 0.90
t_s = size_gb * 1e9 * 8 / (sp * 1e6 * ef)
mbs = sp * ef / 8
assert abs(t_s - 444.444) < 1e-3 and abs(mbs - 11.25) < 1e-12
gib = 20.0
gb_from_gib = gib * 1024 ** 3 / 1e9
t2 = gb_from_gib * 1e9 * 8 / (300e6 * 0.9)
plans = [10, 25, 50, 100, 300, 500, 1000]
prow = ''
for p_ in plans:
    m = p_ * 0.9 / 8
    prow += f"| {p_:,} Mbps | {p_ / 8:.2f} MB/s | {m:.2f} MB/s | {m * 3600 / 1000:.1f} GB | {1e9 * 8 / (p_ * 1e6 * 0.9):.0f} s |\n"
gig_mbs = 1000 * 0.9 / 8

edit('other/download-time', date=U,
     intro=("Download time is the file size in bits divided by the speed your connection actually delivers. "
            "This download time calculator converts a file size in bytes and a plan speed in megabits per second into minutes, allowing for real-world efficiency.\n\n"
            "Gamers, video editors and IT staff use it to plan large downloads, uploads and backups, and to check whether a slow transfer is the connection or something else."),
     phrase='download time calculator',
     body_add=f'''## Worked example: a 5 GB update and a 20 GiB folder

With the defaults of 5 GB, 100 Mbps and 90% efficiency:

1. File size in bits: 5 × 10⁹ bytes × 8 = 4.0 × 10¹⁰ bits, or 40,000 megabits
2. Delivered speed: 100 × 0.90 = 90 Mbps
3. Time: 40,000 ÷ 90 = {t_s:.1f} s = **{t_s / 60:.2f} minutes**
4. Effective speed: 90 ÷ 8 = **{mbs:.2f} MB/s**

Windows shows sizes in binary units while labelling them GB. A folder shown as 20 GB is really 20 GiB = 20 × 1,024³ bytes = {gb_from_gib:.2f} GB. On a 300 Mbps plan at 90% it takes {gb_from_gib:.2f} × 8,000 ÷ 270 = {t2:.0f} s, about **{t2 / 60:.1f} minutes**. Choose GiB in the size unit box to enter such figures directly.

## What each plan speed delivers

| Plan | Full rate | At 90% | Per hour at 90% | 1 GB takes |
|---|---|---|---|---|
{prow}
The "per hour" column is useful for overnight jobs such as cloud backups: a 50 Mbps upload moves about {50 * 0.9 / 8 * 3.6:.0f} GB in an hour.

## Finding your real efficiency

Run a speed test on a wired connection, then time a large download from a fast server such as a game store. Divide the observed MB/s by the plan speed in MB/s to get your own efficiency figure. Values of 85 to 95% are normal on cable and fibre; Wi-Fi in another room can fall below 50%.

## Common mistakes

- **Treating Mbps as MB/s.** A 100 Mbps plan moves 12.5 megabytes per second at best, not 100.
- **Ignoring GB versus GiB.** A 100 GiB backup is 107.4 GB, about 7% more data than the label suggests.
- **Reading the Wi-Fi link rate as internet speed.** A "1,200 Mbps" Wi-Fi link says nothing about the plan or the server.
- **Forgetting the disk.** At gigabit speed the download arrives at about {gig_mbs:.1f} MB/s, faster than many microSD cards and USB 2 drives can write.
- **Using the download rate for uploads.** Most cable and DSL plans upload at a fraction of the download speed.
''',
     faq_add=[('Why does Windows show a smaller file size than the download page?',
               'Stores and operating systems may use different units. 1 GB is 10⁹ bytes, while Windows counts 1,024³ bytes and still writes GB, so a 21.47 GB download appears as 20 GB.'),
              ('Can my hard drive slow down a gigabit download?',
               f'Sometimes. Gigabit internet delivers about {gig_mbs:.0f} MB/s in practice. Modern SSDs and most hard drives keep up, but slow USB sticks and memory cards can become the bottleneck.')])

print('done', len(__import__('inplace').DONE))

# ======================================================================= SECTION _expand_c20.py
"""Expand (2026-12-07), section c20: other/dog-age, other/print-size-dpi, other/data-storage-converter,
other/dog-food-calories, other/ovulation, other/password-strength.
Rewrites each intro as 2 short paragraphs, adds worked examples, practice notes, computed reference tables,
Common mistakes and FAQs. Every number is computed here from each page's default inputs and equations.
Fixes the printable ASCII pool row on the password page (94 characters, as the calculator uses) and makes the
day counting note on the ovulation page match the calculator. Run once on the original files."""
import sys, os, math, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-07'


def c(x, d=0):
    return f"{x:,.{d}f}"


# ---------------------------------------------------------------- Dog age
a = 5.0
ln5 = math.log(a)
h = 16 * ln5 + 31
assert round(h) == 57 and round(ln5, 4) == 1.6094 and a * 7 == 35
inv50 = math.exp((50 - 31) / 16)
assert round(inv50, 2) == 3.28
mrows = ''
for H in (31, 40, 50, 60, 65, 70, 75):
    ad = math.exp((H - 31) / 16)
    mrows += f"| {H} | {ad:.1f} years | {ad * 12:.0f} months |\n"
srows = ''
for life in (8, 10, 12, 14, 16):
    srows += f"| {life} years | {0.75 * life:.1f} years | {16 * math.log(0.75 * life) + 31:.0f} |\n"

edit('other/dog-age', date=U, allow_featured=True,
     intro=("Dogs mature very fast in their first two years and then age more slowly, so a single multiplier misleads. "
            "This dog age calculator converts your dog's age into human-equivalent years with the 2020 DNA methylation formula and shows the old seven-times rule beside it.\n\n"
            "Owners use it to understand which life stage their dog is in, and vets and breeders use it to explain why a two-year-old dog is already a young adult."),
     phrase='dog age calculator',
     body_add=f'''## Worked example with the default age

A dog that is 5 years old:

1. Natural log of the age: ln 5 = {ln5:.4f}
2. Multiply by 16: 16 × {ln5:.4f} = {16 * ln5:.2f}
3. Add 31: {16 * ln5:.2f} + 31 = **{h:.2f}**, shown as **{h:.0f} human years**
4. The old rule gives 5 × 7 = **35**, which badly understates a middle-aged dog.

Working backwards, a dog matches a 50-year-old person when 16 ln(age) + 31 = 50, so age = e<sup>(50 − 31) ÷ 16</sup> = **{inv50:.2f} years**, a little over three years old.

## Dog age at each human-equivalent age

Solving the DNA formula for the dog's age shows how quickly it climbs early on and how slowly later.

| Human-equivalent age | Dog's age | In months |
|---|---|---|
{mrows}
A dog reaches the equivalent of a 31-year-old at its first birthday, but needs until about {math.exp((70 - 31) / 16):.1f} years to reach 70.

## When a dog counts as a senior

Veterinary life stage guidance treats the last quarter of a dog's expected lifespan as the senior stage, so the start depends on breed size more than on a fixed birthday.

| Expected lifespan | Senior from about | DNA formula human age at that point |
|---|---|---|
{srows}
Ask your vet for the expected lifespan of your breed, then plan more frequent check-ups, dental care and blood tests from that point.

## Common mistakes

- **Entering months as years.** A 6-month-old puppy is 0.5 years. Typing 6 gives the human age of a six-year-old dog.
- **Trusting the result for very young puppies.** The formula was fitted mostly on dogs past their first months, so results below about 1 year are rough.
- **Ignoring breed size.** The study used Labrador retrievers. Giant breeds age faster in later life and small breeds slower, so treat the number as a guide for a medium to large dog.
- **Reading the output as a precise biological age.** It compares DNA methylation patterns, not health. Two dogs of the same age can be in very different condition.
- **Still using the seven-times rule for young dogs.** At 2 years it says 14, while a 2-year-old dog is already physically adult.
''',
     faq_add=[('At what age is my dog like a 50-year-old person?',
               f'By the DNA formula, at about {inv50:.1f} years. Solve 16 ln(age) + 31 = 50, which gives age = e^(19/16) = {inv50:.2f}.'),
              ('Why does the formula give 31 at one year old?',
               'Because ln 1 = 0, so the result is the constant 31. A one-year-old dog has finished most of its growth and is sexually mature, which matches a young adult rather than a seven-year-old child.')])

# ---------------------------------------------------------------- Print size
px, py, dpi = 6000, 4000, 300
w_m = px / dpi * 0.0254
h_m = py / dpi * 0.0254
mp = px * py / 1e6
assert abs(w_m * 100 - 50.8) < 1e-9 and round(h_m * 100, 2) == 33.87 and mp == 24
w_in, h_in = px / dpi, py / dpi
w150, h150 = px / 150, py / 150
assert w150 == 40 and round(h150, 2) == 26.67
crop_long = 4000 * 10 / 8
assert crop_long == 5000
keep = crop_long / 6000 * 100
k_arc = 1 / math.tan(math.radians(1 / 60))  # inches of distance per required ppi
assert round(k_arc) == 3438
drows = ''
for label, d_cm in [('30 cm (hand held)', 30), ('50 cm (desk)', 50), ('1 m (wall, close)', 100),
                    ('2 m (wall, across a room)', 200), ('5 m (banner)', 500)]:
    d_in = d_cm / 2.54
    need = k_arc / d_in
    drows += f"| {label} | {need:.0f} PPI | {px / need * 2.54:.0f} × {py / need * 2.54:.0f} cm |\n"
a4b_w = round((210 + 6) / 25.4 * 300)
a4b_h = round((297 + 6) / 25.4 * 300)
assert (a4b_w, a4b_h) == (2551, 3579)
dpi60 = px / (60 / 2.54)
assert round(dpi60) == 254

edit('other/print-size-dpi', date=U,
     intro=("The largest sharp print you can make depends on how many pixels the image has and how many of them you place in each inch of paper. "
            "This print size calculator turns pixel width, height and DPI into print dimensions in centimetres or inches, plus megapixels.\n\n"
            "Photographers use it before ordering enlargements, and designers use it to check that artwork has enough resolution for flyers, posters and canvas prints."),
     phrase='print size calculator',
     body_add=f'''## Worked example with the default image

A 6,000 × 4,000 pixel photo printed at 300 DPI:

1. Width: 6,000 ÷ 300 = **{w_in:.0f} in** = {w_in:.0f} × 2.54 = **{w_m * 100:.1f} cm**
2. Height: 4,000 ÷ 300 = **{h_in:.2f} in** = **{h_m * 100:.1f} cm**
3. Megapixels: 6,000 × 4,000 ÷ 1,000,000 = **{mp:.0f} MP**

At 150 DPI, suitable for a poster seen from a few steps away, the same file covers **{w150:.0f} × {h150:.2f} in** ({w150 * 2.54:.1f} × {h150 * 2.54:.1f} cm).

To print 8 × 10 in from this 3:2 image, the 4,000 pixel side becomes the 8 in side, so the other side needs 4,000 × 10 ÷ 8 = {crop_long:.0f} pixels. You crop the 6,000 pixel side to {crop_long:.0f}, keeping {keep:.1f}% of it, and print at 4,000 ÷ 8 = 500 PPI, well above 300.

## Viewing distance and the resolution you need

A person with normal vision resolves about one arcminute. The pixel density needed so that single pixels cannot be seen is roughly 3,438 ÷ viewing distance in inches. The last column shows how large the default 24 MP image can go at that density.

| Viewing distance | Pixels per inch needed | Largest print of 6,000 × 4,000 px |
|---|---|---|
{drows}
This is why billboards look sharp at very low DPI: they are seen from tens of metres away.

## Common mistakes

- **Changing the DPI field and expecting more detail.** Changing the DPI tag without resampling only changes the stated print size. The pixel count, and the detail, stay the same.
- **Ignoring the aspect ratio.** A 3:2 camera file does not fit 8 × 10 or A4 without cropping. Check what will be cut before ordering.
- **Forgetting bleed.** Commercial printers usually want 3 mm extra on each edge. A4 with bleed at 300 DPI needs {a4b_w} × {a4b_h} pixels, not 2,480 × 3,508.
- **Confusing printer DPI with image PPI.** A printer rated at 1,440 or 2,400 DPI uses many ink dots per image pixel. The figure that matters for the file is pixels per inch.
- **Upscaling a small file to reach 300 DPI.** Interpolation adds pixels but not real detail. A sharp 200 PPI print beats a soft upscaled one.
''',
     faq_add=[('How do I work out the DPI for a given print size?',
               f'Divide the pixels by the print length in inches. A 6,000 pixel wide image printed 60 cm wide (23.62 in) gives 6,000 ÷ 23.62 = {dpi60:.0f} DPI.'),
              ('How many pixels does an A4 print with bleed need?',
               f'With 3 mm bleed on each side the sheet is 216 × 303 mm, which at 300 DPI is {a4b_w} × {a4b_h} pixels.')])

# ---------------------------------------------------------------- Data storage
GB = 1e9
mb = GB / 1e6
tb = GB / 1e12
gib = GB / 2 ** 30
mib = GB / 2 ** 20
assert mb == 1000 and tb == 0.001 and round(gib, 6) == 0.931323 and round(mib, 2) == 953.67
phone = 64e9 / 2 ** 30
assert round(phone, 1) == 59.6
photos = (64e9 - 10e9) / 4e6
assert photos == 13500
grows = ''
for i, (d, b) in enumerate([('KB', 'KiB'), ('MB', 'MiB'), ('GB', 'GiB'), ('TB', 'TiB'), ('PB', 'PiB')], start=1):
    gap = (1024 ** i / 1000 ** i - 1) * 100
    grows += f"| 1 {b} vs 1 {d} | {1024 ** i:,} | {1000 ** i:,} | {gap:.2f}% |\n"
ram = 8 * 2 ** 30
assert ram == 8589934592

edit('other/data-storage-converter', date=U, allow_featured=True,
     intro=("Data sizes are counted either in decimal steps of 1,000 (KB, MB, GB, TB) or in binary steps of 1,024 (KiB, MiB, GiB), which is why a 1 TB drive shows as 931 GB. "
            "This data storage converter (GB calculator) turns any value into bytes, MB, GB, TB, MiB and GiB at once.\n\n"
            "Buyers use it to check how much space a drive or phone really offers, and developers and IT staff use it to size backups, cloud quotas and transfers."),
     phrase='data storage converter',
     body_add=f'''## Worked example with the default value

Start from **1 GB**, which is 1,000,000,000 bytes:

1. Megabytes: 1,000,000,000 ÷ 1,000,000 = **{mb:,.0f} MB**
2. Terabytes: 1,000,000,000 ÷ 10<sup>12</sup> = **{tb} TB**
3. Mebibytes: 1,000,000,000 ÷ 1,048,576 = **{mib:,.2f} MiB**
4. Gibibytes: 1,000,000,000 ÷ 1,073,741,824 = **{gib:.4f} GiB**

A phone sold as 64 GB therefore shows about 64 × {gib:.4f} = **{phone:.1f} GB** in a system that counts in binary. If the operating system and apps take 10 GB, the remaining 54 GB holds about {photos:,.0f} photos of 4 MB each.

## How the binary gap grows with each prefix

Each step up multiplies the difference between 1,024 and 1,000, so the gap that is small for kilobytes becomes large for terabytes and petabytes.

| Comparison | Binary bytes | Decimal bytes | Binary unit is larger by |
|---|---|---|---|
{grows}
That growing gap explains why a 4 TB drive loses almost 300 "GB" when shown in binary units, while a 4 KB file barely changes.

## Where each system is used

- **Drive and memory card labels, network speeds, macOS file sizes:** decimal (1 GB = 1,000,000,000 bytes).
- **RAM, Windows Explorer, many Linux tools with default settings:** binary, often still labelled GB.
- **Cloud bills and quotas:** check the provider's definition. Many bill in GiB but write GB.

## Common mistakes

- **Treating Mb and MB as the same.** A lowercase b means bits. 100 Mb is 12.5 MB.
- **Assuming the drive label uses 1,024.** Storage makers use 1,000, so a 500 GB drive holds 500,000,000,000 bytes, about 465.7 GiB.
- **Blaming the missing space only on units.** Formatting, recovery partitions and the operating system also take space, on top of the units difference.
- **Using decimal units for RAM.** Memory comes in powers of two, so an 8 GB module holds 8 GiB.
- **Rounding at every step.** Converting GB to MiB to GiB with rounded figures drifts. Convert from bytes once.
''',
     faq_add=[('Is RAM measured in GB or GiB?',
               f'In binary units, even though it is labelled GB. An 8 GB memory module holds 8 GiB, which is {ram:,} bytes.'),
              ('How many bits are in a gigabyte?',
               'A decimal gigabyte is 1,000,000,000 bytes, so it holds 8,000,000,000 bits. A gibibyte holds 8,589,934,592 bits.')])

# ---------------------------------------------------------------- Dog food calories
m, f, kc = 20.0, 1.6, 350.0
rer = 70 * m ** 0.75
mer = rer * f
cups = mer / kc
assert round(rer) == 662 and round(mer) == 1059 and round(cups, 2) == 3.03
m_pow = m ** 0.75
rer25 = 70 * 25 ** 0.75
assert round(rer25) == 783
cups25 = rer25 / kc
treat = 0.10 * mer
food_after = mer - treat
cups_after = food_after / kc
kcal_kg = 3600
grams = mer / kcal_kg * 1000
assert round(grams) == 294
crows = ''
for wt in (5, 10, 20, 30, 40):
    d = 70 * wt ** 0.75 * 1.6
    crows += f"| {wt} kg | {c(d)} kcal | " + ' | '.join(f"{d / k:.1f}" for k in (300, 350, 400, 450)) + ' |\n'

edit('other/dog-food-calories', date=U,
     intro=("A dog's daily calorie needs scale with its body weight raised to the power 0.75, then with life stage and activity. "
            "This dog food calorie calculator works out the resting energy requirement, daily calories and the number of cups of your food to serve.\n\n"
            "Owners use it to set a starting portion or plan weight loss, and vet nurses use it to explain feeding plans in a way families can measure at home."),
     phrase='dog food calorie calculator',
     body_add=f'''## Worked example with the default inputs

A 20 kg neutered adult dog eating food with 350 kcal per cup:

1. Metabolic weight: 20<sup>0.75</sup> = {m_pow:.3f}
2. RER = 70 × {m_pow:.3f} = **{rer:.0f} kcal per day**
3. Daily calories = {rer:.0f} × 1.6 = **{mer:,.0f} kcal per day**
4. Cups = {mer:,.0f} ÷ 350 = **{cups:.2f} cups per day**, for example about 1.5 cups twice a day

If the dog gets treats, allow up to 10% of the total: {treat:.0f} kcal. The food then drops to {food_after:.0f} kcal, or {cups_after:.2f} cups.

For an overweight 30 kg dog with a target of 25 kg, base the plan on the target: RER = 70 × 25<sup>0.75</sup> = {rer25:.0f} kcal, and at the weight loss factor of 1.0 that is {cups25:.2f} cups a day. Weigh the dog every two weeks and let your vet adjust the amount.

## Cups per day by food energy (neutered adult)

The same daily calories mean very different volumes, because foods range widely in energy density.

| Dog weight | Daily calories | 300 kcal/cup | 350 kcal/cup | 400 kcal/cup | 450 kcal/cup |
|---|---|---|---|---|---|
{crows}
## Measuring portions in practice

A measuring cup is only as good as the scoop. Weighing is more consistent: divide daily calories by the kcal per kg on the bag and multiply by 1,000. For a food with {kcal_kg:,} kcal/kg, the default dog needs {mer:,.0f} ÷ {kcal_kg:,} × 1,000 = **{grams:.0f} g** a day. Split it into two meals and keep the bowl amount the same each day.

## Common mistakes

- **Using the current weight for a weight loss plan.** Calculate from the target weight, otherwise the dog keeps the calories that made it overweight.
- **Scooping heaped cups.** A heaped scoop can hold noticeably more than a level cup, enough to add weight over months.
- **Confusing kcal per kg with kcal per cup.** Labels often give both. Using the per kg figure as per cup cuts the portion to a fraction of what it should be.
- **Keeping puppy factors too long.** Growth slows after about 4 months, and most puppies move to the 2.0 factor and then to an adult factor at adult size.
- **Forgetting chews and table scraps.** They count toward the daily total just like treats.
''',
     faq_add=[('How many grams of dog food should I feed per day?',
               f'Divide daily calories by the kcal per kg on the bag and multiply by 1,000. A 20 kg neutered adult needs about {mer:,.0f} kcal, which is {grams:.0f} g of a {kcal_kg:,} kcal/kg food.'),
              ('Why is weight raised to the power 0.75?',
               'Energy use does not rise in proportion to body weight. Bigger animals use less energy per kilogram, and metabolic body weight (weight to the power 0.75) captures that, so a 40 kg dog needs about 1.7 times, not 2 times, the calories of a 20 kg dog.')])
assert abs((40 / 20) ** 0.75 - 1.68) < 0.01

# ---------------------------------------------------------------- Ovulation
lmp = dt.date(2026, 3, 1)


def ovu(lmp, cyc):
    np_ = lmp + dt.timedelta(days=cyc)
    ov = np_ - dt.timedelta(days=14)
    return np_, ov, ov - dt.timedelta(days=5), ov + dt.timedelta(days=1)


def d(x):
    return f"{x.day} {x.strftime('%B')}"


np28, ov28, fs28, fe28 = ovu(lmp, 28)
assert (np28, ov28, fs28, fe28) == (dt.date(2026, 3, 29), dt.date(2026, 3, 15), dt.date(2026, 3, 10), dt.date(2026, 3, 16))
np32, ov32, fs32, fe32 = ovu(lmp, 32)
assert (np32, ov32, fs32, fe32) == (dt.date(2026, 4, 2), dt.date(2026, 3, 19), dt.date(2026, 3, 14), dt.date(2026, 3, 20))
irows = ''
for s_, l_ in [(26, 30), (27, 31), (25, 32), (28, 35), (24, 38)]:
    e_, la = s_ - 19, l_ - 13
    irows += f"| {s_} to {l_} days | Day {e_} | Day {la} | {la - e_ + 1} days |\n"

edit('other/ovulation', date=U,
     intro=("Ovulation usually happens about 14 days before the next period starts, and the fertile window covers the five days before it plus the day itself. "
            "This ovulation calculator estimates those dates and your next period from the first day of your last period and your average cycle length.\n\n"
            "People trying to conceive use it to see which days matter most, and anyone tracking a cycle uses it to anticipate the next period. It gives estimates only."),
     phrase='ovulation calculator',
     replace=[('Day 1 is the first day of the period.',
               'Day numbers count the days after the first day of the period, the same way the calculator adds days to the date you enter.')],
     body_add=f'''## Worked example with fixed dates

The calculator starts from a date near today by default, so this example uses fixed dates. The first day of the last period was {d(lmp)} 2026 and cycles average 28 days:

1. Next period: {d(lmp)} + 28 days = **{d(np28)}**
2. Ovulation: {d(np28)} − 14 days = **{d(ov28)}**
3. Fertile window: {d(ov28)} − 5 days to {d(ov28)} + 1 day = **{d(fs28)} to {d(fe28)}**

With a 32-day cycle and the same start date, everything after the period moves four days later: next period **{d(np32)}**, ovulation **{d(ov32)}**, fertile window **{d(fs32)} to {d(fe32)}**. Longer cycles shift ovulation later because the phase before ovulation is the part that varies most.

## Planning with irregular cycles

If your cycle length varies, use your shortest and longest recent cycles. The earliest fertile day comes from the shortest cycle (length minus 19) and the latest from the longest (length minus 13), on the same day counting as the table above.

| Cycle range | Earliest likely fertile day | Latest likely fertile day | Days to cover |
|---|---|---|---|
{irows}
The wider the range, the less useful a calendar estimate becomes, and the more an ovulation test kit or temperature charting helps.

## Using the estimate in practice

People trying to conceive often have intercourse every one to two days through the estimated window rather than aiming for one day. Ovulation test kits detect the hormone surge that comes shortly before ovulation, so start testing a few days before the window opens and follow the kit's instructions. Recording at least six cycles gives a much better average than a single month.

## Common mistakes

- **Entering the last day of the period.** The calculator needs the first day of bleeding, which is day 1 of the cycle.
- **Using one cycle as the average.** A single short or long month moves every date. Average several cycles, or use the irregular cycle table.
- **Assuming 14 days applies exactly to everyone.** The time from ovulation to the next period varies between people and from cycle to cycle, so the true day can differ by a few days.
- **Relying on it to avoid pregnancy.** Calendar estimates are not reliable contraception.
- **Trusting it straight after stopping hormonal contraception or after a birth.** Cycles are often irregular for a while, so tests or a doctor's advice are better guides.
''',
     faq_add=[('How do I use the calculator if my cycles are irregular?',
               'Note your shortest and longest recent cycles. The earliest fertile day is about the shortest length minus 19 and the latest about the longest length minus 13, counted from the first day of the period. For cycles of 26 to 32 days that is day 7 to day 19.'),
              ('When should I start using an ovulation test?',
               'A few days before the estimated fertile window opens, testing once a day until it turns positive. Follow the instructions for your kit, as timing advice varies between brands.')])

# ---------------------------------------------------------------- Password strength
L, N, gps = 12, 94, 1e10
bpc = math.log2(N)
bits = L * bpc
yrs = 2 ** (bits - 1) / gps / 31557600
assert round(bits, 1) == 78.7 and round(bpc, 4) == 6.5546 and 750000 < yrs < 760000
guesses = 2 ** (bits - 1)
b8 = 8 * math.log2(94)


def human(sec):
    if sec < 1:
        return 'under a second'
    if sec < 3600:
        return f"{sec / 60:.0f} minutes" if sec >= 60 else f"{sec:.0f} seconds"
    if sec < 86400:
        return f"{sec / 3600:.0f} hours"
    if sec < 31557600:
        return f"{sec / 86400:.0f} days"
    return f"{sec / 31557600:,.0f} years"


arows = ''
for label, g in [('Online, rate limited (10 per second)', 10), ('Slow hash such as bcrypt (10 thousand per second)', 1e4),
                 ('Fast hash on one GPU (10 billion per second)', 1e10), ('Large cracking cluster (1 trillion per second)', 1e12)]:
    arows += f"| {label} | {human(2 ** (b8 - 1) / g)} | {human(2 ** (bits - 1) / g)} |\n"
pin = 4 * math.log2(10)
assert round(pin, 1) == 13.3

edit('other/password-strength', date=U, allow_featured=True,
     intro=("Password strength is measured as entropy in bits, the base 2 logarithm of how many passwords an attacker would have to try. "
            "This password strength calculator works out the entropy of a random password from its length and character set, then the average time to crack it.\n\n"
            "Anyone choosing a password or passphrase uses it to see how much length helps, and IT and security teams use it to set and explain password policies."),
     phrase='password strength calculator',
     replace=[('| All printable ASCII | 95 | 6.57 |',
               '| All printable ASCII (no space, as in the calculator) | 94 | 6.55 |\n| Printable ASCII including space | 95 | 6.57 |')],
     body_add=f'''## Worked example with the default inputs

A random 12-character password drawn from all 94 printable ASCII characters, against an attacker making 10 billion guesses per second:

1. Bits per character: log₂ 94 = {bpc:.4f}
2. Entropy: 12 × {bpc:.4f} = **{bits:.1f} bits**
3. Average guesses: half the space, 2<sup>{bits:.2f} − 1</sup> ≈ {guesses:.2e}
4. Time: {guesses:.2e} ÷ 10<sup>10</sup> per second ÷ 31,557,600 seconds per year = **about {yrs:,.0f} years**

For comparison, a six-word random diceware passphrase gives 6 × 12.92 = 77.5 bits, nearly the same strength and much easier to type and remember.

## How attacker speed changes the picture

The same password can be weak or strong depending on how the site stores it. Rate limited logins allow only a few guesses, while a stolen database of fast hashes can be attacked offline at enormous speed.

| Attack scenario | 8 random printable characters ({b8:.1f} bits) | 12 random printable characters ({bits:.1f} bits) |
|---|---|---|
{arows}
Short passwords only survive when the attacker is slowed down. Long random passwords survive even fast offline attacks.

## Common mistakes

- **Counting a word with substitutions as random.** "P@ssw0rd2024" uses symbols, but attackers try such patterns early, so its real entropy is far below 12 × 6.55 bits.
- **Using the pool you could have used, not the one you did.** A password of only lowercase letters has 26 options per character even if the site allows symbols.
- **Forgetting the average.** The formula uses bits minus 1 because on average the right guess comes halfway through. The worst case is twice as long.
- **Assuming today's guessing speed lasts.** Hardware gets faster every year, so leave a wide margin for passwords that protect long-lived data.
- **Reusing a strong password.** Once one site leaks it, entropy no longer matters: attackers simply try it elsewhere.
''',
     faq_add=[('Why does the calculator use bits minus 1?',
               'Because an attacker searching randomly finds the password, on average, after trying half of all possibilities. Halving the number of guesses is the same as subtracting 1 from the exponent.'),
              ('How strong is a 4-digit PIN?',
               f'It has 10,000 combinations, or {pin:.1f} bits. It is only safe because cards and phones lock after a few wrong attempts.')])

print('done c20')
