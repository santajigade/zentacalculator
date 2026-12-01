"""Part C expansion (2026-12-01): 30 pages. 7 engineering/electrical/electronics pages lacking a Common mistakes section or under 800 words, then 23 chemistry and statistics pages from tools/upgrade-backlog.txt (featured pages skipped). Assembled from six sections; edits applied in place by inplace.edit. Run once on the original files."""

# ======================================================================= SECTION _expand_c1.py
"""Expand (2026-12-01), section c1: rolling-sphere, belt-tension, press-fit, pipe-heat-loss, boiler-efficiency.
Adds a Common mistakes section, rewrites the intro as 2 short paragraphs and adds FAQs.
Every number is computed here from each page's default inputs and equations. Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-01'
MINUS = chr(0x2212)


def c(x, d=0):
    return f"{x:,.{d}f}"


# ---------------------------------------------------------------- Rolling sphere
R, H, h = 45.0, 15.0, 6.0
d0 = math.sqrt(min(H, R) * (2 * R - min(H, R)))
dh = d0 - math.sqrt(h * (2 * R - h))
assert abs(d0 - 33.54) < 0.01 and abs(dh - 11.09) < 0.01
# mast height needed to protect a point 20 m away at 6 m height
need = 20 + math.sqrt(h * (2 * R - h))
Hn = R - math.sqrt(R * R - need ** 2)
assert abs(math.sqrt(Hn * (2 * R - Hn)) - need) < 1e-9
# same 15 m mast at LPL I
d0_1 = math.sqrt(15 * (40 - 15))
dh_1 = d0_1 - math.sqrt(6 * (40 - 6))
# wrong shortcut: using ground radius for the 6 m object
err = d0 - dh

edit('electrical/rolling-sphere', date=U,
     intro=("The rolling sphere method places air terminals so that an imaginary sphere rolled over a structure touches only the lightning protection system. "
            "This rolling sphere calculator gives the protected radius of a vertical rod or mast at ground level and at the object height for LPL I to IV.\n\n"
            "Electrical and lightning protection designers use it to space masts over tanks, substations and roofs, and to check an existing layout. See this note on "
            "[rolling sphere lightning protection](https://www.instrumentationblog.in/lightning-protection-system-rolling-sphere/) for the background."),
     phrase='rolling sphere calculator',
     body_add=f'''## Common mistakes

- **Reading the ground-level radius for a tall object.** The default 15 m mast protects {d0:.2f} m at ground level but only {dh:.2f} m at 6 m height. Using the ground figure for a 6 m skid overstates the zone by {err:.1f} m.
- **Picking the sphere from habit instead of the risk assessment.** The same 15 m mast at LPL I (20 m sphere) protects {d0_1:.1f} m at ground and {dh_1:.1f} m at 6 m, far less than at LPL III. A hazardous-area plant usually ends up at LPL I or II.
- **Assuming a taller mast always helps.** Above the sphere radius the protected radius stops growing, and the mast itself can be struck on its side.
- **Forgetting the sag between rods on a roof.** Two rods 20 m apart at LPL III let the sphere drop 1.13 m between them, so short rods may leave the roof surface exposed.
- **Treating the result as the whole design.** Down conductors, separation distance and earthing decide whether the intercepted current reaches ground safely.
''',
     faq_add=[('What mast height do I need to protect a point 20 m away?',
               f'Add the sphere penetration at the object height to the distance and solve for H. At LPL III a point 20 m from the mast at 6 m height needs a ground radius of 20 + {need - 20:.2f} = {need:.2f} m, which a mast of about {Hn:.1f} m gives. Check it with the calculator by entering the radius and solving for the height.')],
     min_words=800)

# ---------------------------------------------------------------- Belt tension
P, N, D, mu, th, beta, w = 3000.0, 1440.0, 0.150, 0.25, 170.0, 38.0, 0.19
v = math.pi * D * N / 60
Te = P / v
Rr = math.exp(mu * th * math.pi / 180 / math.sin(beta * math.pi / 360))
Tc = w * v * v
T1 = Te * Rr / (Rr - 1) + Tc
T2 = Te / (Rr - 1) + Tc
assert abs(T1 - 319.8) < 0.1 and abs(T2 - 54.6) < 0.1
sf = 1.4
Te_s = Te * sf
T1_s = Te_s * Rr / (Rr - 1) + Tc
T2_s = Te_s / (Rr - 1) + Tc
# two B belts sharing the load: per belt Te halves, Tc per belt unchanged
T1_2 = (Te / 2) * Rr / (Rr - 1) + Tc
# flat belt ratio at same mu, wrap
Rf = math.exp(mu * th * math.pi / 180)

edit('engineering/belt-tension', date=U,
     intro=("A belt carries power through the difference between its tight-side and slack-side tension, and friction around the pulley limits that difference. "
            "This belt tension calculator uses the capstan equation to find the tension ratio, both side tensions, centrifugal tension and shaft load.\n\n"
            "Maintenance and design engineers use it when selecting V-belts or flat belts, setting installation tension and checking bearing and shaft loads on fans, pumps and compressors."),
     phrase='belt tension calculator',
     body_add=f'''## Common mistakes

- **Using the larger pulley.** Slip starts on the pulley with the smaller wrap, which is almost always the small driver. Enter its diameter, speed and wrap angle.
- **Entering the mass of one belt for a multi-belt drive.** The mass field is for all belts together. With two B belts sharing 3 kW, each belt runs at T1 = {T1_2:.1f} N, but the total centrifugal tension doubles to {2 * Tc:.1f} N.
- **Designing at the slip ratio.** The default V-belt reaches a ratio of {Rr:.2f} only at the point of slip. A flat belt with the same μ and wrap reaches just {Rf:.2f}. Belt makers design at a lower effective ratio, so leave margin.
- **Ignoring the service factor.** A fan or crusher with shock loads needs the power multiplied by 1.2 to 1.8 before the tensions are calculated.
- **Tensioning by feel.** Thumb pressure varies from fitter to fitter. Convert the static tension into a span deflection force from the belt maker's table and measure it with a tension gauge or a sonic meter.
''',
     faq_add=[('How does a service factor change the belt tensions?',
               f'Multiply the power by the service factor before calculating. For the default drive with a factor of {sf}, the effective tension rises from {Te:.1f} N to {Te_s:.1f} N, the tight side to {T1_s:.1f} N and the slack side to {T2_s:.1f} N. Centrifugal tension stays at {Tc:.1f} N because it depends only on belt mass and speed.')],
     min_words=800)

# ---------------------------------------------------------------- Press fit
def pf(d, dl, Do, Di, E=200e9, nu=0.3):
    return dl / (d / E * ((Do ** 2 + d ** 2) / (Do ** 2 - d ** 2) + nu) + d / E * ((d ** 2 + Di ** 2) / (d ** 2 - Di ** 2) - nu))


p0 = pf(0.05, 40e-6, 0.10, 0.0)
assert abs(p0 / 1e6 - 60.0) < 0.01
p_hollow = pf(0.05, 40e-6, 0.10, 0.025)
T_hollow = math.pi * 0.15 * p_hollow * 0.05 * 0.05 * 0.025
p_radial = pf(0.05, 20e-6, 0.10, 0.0)
# aluminium hub on steel shaft
pa = 40e-6 / (0.05 / 70e9 * ((0.1 ** 2 + 0.05 ** 2) / (0.1 ** 2 - 0.05 ** 2) + 0.33) + 0.05 / 200e9 * (1 - 0.3))

edit('engineering/press-fit', date=U,
     intro=("An interference fit holds a hub on a shaft by making the shaft slightly larger than the bore, so the two parts squeeze each other. "
            "This press fit calculator applies Lame's thick-cylinder equations to find the contact pressure, hoop stresses, press-in force and slip torque.\n\n"
            "Machine designers and maintenance engineers use it to choose a fit for gears, couplings, pulleys and bearing sleeves, and to size the press or heating needed for assembly."),
     phrase='press fit calculator',
     body_add=f'''## Common mistakes

- **Entering the radial interference.** The equation uses the diametral value, shaft diameter minus bore. Entering 20 µm for a 40 µm fit gives {p_radial / 1e6:.1f} MPa instead of 60.0 MPa and halves the torque.
- **Treating a hollow shaft as solid.** A 25 mm bore in the default 50 mm shaft lowers the pressure to {p_hollow / 1e6:.1f} MPa and the slip torque to {c(T_hollow)} N·m.
- **Using steel modulus for an aluminium hub.** With E = 70 GPa and ν = 0.33 for the hub, the same 40 µm gives only {pa / 1e6:.1f} MPa.
- **Checking torque at the maximum interference.** Torque must be safe at the minimum interference from the tolerance band, while stress and press force are checked at the maximum.
- **Pressing dry and fast.** Without lubricant and a steady press rate the surfaces can gall and seize part way in. Use an assembly paste and a slow, continuous stroke.
''',
     faq_add=[('Does a hollow shaft reduce the press fit pressure?',
               f'Yes. The shaft is less stiff, so it compresses more and the hub expands less. For the default joint with a 25 mm bore in the 50 mm shaft, the pressure drops from 60.0 MPa to {p_hollow / 1e6:.1f} MPa and the torque capacity from 1,767 N·m to {c(T_hollow)} N·m. Increase the interference to recover the grip.')],
     min_words=800)

# ---------------------------------------------------------------- Pipe heat loss
D1, t, k, Tp, Ta, hh, L = 0.1143, 0.050, 0.045, 150.0, 20.0, 10.0, 100.0
D2 = D1 + 2 * t
Ri = math.log(D2 / D1) / (2 * math.pi * k)


def ql(hcoef, kk=k):
    ri = math.log(D2 / D1) / (2 * math.pi * kk)
    rs = 1 / (hcoef * math.pi * D2)
    q = (Tp - Ta) / (ri + rs)
    return q, Ta + q * rs


q0, Ts0 = ql(10)
assert abs(q0 - 54.82) < 0.01
q25, Ts25 = ql(25)
qk, _ = ql(10, 0.060)
# wrong OD: nominal 100 mm instead of 114.3
D1w = 0.100
D2w = D1w + 2 * t
qw = (Tp - Ta) / (math.log(D2w / D1w) / (2 * math.pi * k) + 1 / (hh * math.pi * D2w))

edit('engineering/pipe-heat-loss', date=U,
     intro=("Hot pipes carrying steam, hot water or thermal oil lose heat to the air all the time, and insulation is the cheapest way to cut that loss. "
            "This pipe heat loss calculator gives the loss per metre, the surface temperature and the yearly energy for an insulated or bare pipe.\n\n"
            "Energy auditors, utility engineers and insulation contractors use it to justify insulation, check touch temperatures and size heat tracing. This guide to "
            "[calculating heat loss in piping](https://www.instrumentationblog.in/calculate-heat-loss-in-piping/) walks through the same method."),
     phrase='pipe heat loss calculator',
     body_add=f'''## Common mistakes

- **Using the nominal size as the diameter.** A DN100 pipe is 114.3 mm outside, not 100 mm. Using 100 mm gives {qw:.1f} W/m instead of {q0:.2f} W/m.
- **Taking k at room temperature.** Conductivity rises with the mean insulation temperature. If the mineral wool is really 0.060 W/m·K at its mean temperature, the default line loses {qk:.1f} W/m, not {q0:.1f} W/m.
- **Using an indoor surface coefficient outdoors.** With h = 25 W/m²·K in wind the loss rises only slightly to {q25:.1f} W/m, but the surface drops to {Ts25:.1f} °C, so an indoor h overstates the touch temperature on outdoor lines.
- **Leaving fittings out of the total.** A bare valve or flange pair can lose as much as several metres of bare pipe, so add equivalent lengths for them.
- **Assuming insulation stays dry.** Wet or crushed insulation can lose several times the calculated heat. Inspect the cladding and repair it before trusting the figure.
''',
     faq_add=[('Does wind change the heat loss from an insulated pipe?',
               f'Only a little, because the insulation provides most of the resistance. For the default DN100 line, raising h from 10 to 25 W/m²·K increases the loss from {q0:.2f} to {q25:.2f} W/m, while the surface temperature falls from {Ts0:.1f} to {Ts25:.1f} °C. Wind matters much more for a bare pipe, where the film is the only resistance.')],
     min_words=800)

# ---------------------------------------------------------------- Boiler efficiency
ms, hs, Tfw, mf, gcv = 10000.0, 2781.0, 85.0, 700.0, 42700.0
hfw = 4.19 * Tfw
Qs = ms * (hs - hfw) / 3600
Qf = mf * gcv / 3600
eta = Qs / Qf
assert abs(eta * 100 - 81.13) < 0.01
mf2 = ms * (hs - hfw) / ((eta + 0.01) * gcv)
save_h = mf - mf2
hours = 8000
save_y = save_h * hours / 1000
# kcal mistake: GCV entered as 10,200 treated as kJ/kg
eta_wrong = ms * (hs - hfw) / (mf * 10200)
# abs vs gauge: 10 bar a saturated hg = 2777.1 (IF97)
hs_abs = 2777.1
eta_abs = ms * (hs_abs - hfw) / (mf * gcv)

edit('engineering/boiler-efficiency', date=U,
     intro=("The direct method measures boiler efficiency as the useful heat carried away by the steam divided by the heat released by the fuel. "
            "This boiler efficiency calculator uses steam flow, steam enthalpy, feedwater temperature, fuel flow and GCV to give the efficiency and evaporation ratio.\n\n"
            "Boiler operators, energy auditors and utility managers use it for daily performance checks, efficiency tests and to estimate the fuel a boiler will burn at a given load."),
     phrase='boiler efficiency calculator',
     body_add=f'''## Common mistakes

- **Mixing kcal and kJ.** Entering furnace oil as 10,200 (kcal/kg) in the kJ/kg field gives an impossible {eta_wrong * 100:.0f}%. Multiply kcal/kg by 4.1868 first.
- **Reading steam tables at gauge pressure as absolute.** Saturated steam at 10 bar absolute is about {hs_abs:,.1f} kJ/kg, not 2,781. The error is small here ({eta_abs * 100:.2f}% instead of {eta * 100:.2f}%), but it grows at low pressures and with superheat.
- **Testing over too short a period.** A day-tank level drop of a few centimetres over 15 minutes can carry a 5% error. Run at steady load for at least an hour.
- **Metering wet steam.** Orifice and vortex meters read high on wet steam, which inflates the output. Check the dryness fraction or meter the feedwater instead.
- **Comparing GCV and NCV figures.** A brochure efficiency on the net basis looks several points better than a site test on the gross basis.
''',
     faq_add=[('How much fuel does a 1% efficiency gain save?',
               f'For the default boiler, raising efficiency from {eta * 100:.2f}% to {(eta + 0.01) * 100:.2f}% cuts oil use from 700 to {mf2:.1f} kg/h, a saving of {save_h:.1f} kg/h. Over {hours:,} operating hours a year that is about {save_y:.0f} tonnes of furnace oil.')],
     min_words=800)

# ======================================================================= SECTION _expand_c2.py
"""Expand (2026-12-01), section c2: shunt-resistor, transformer-short-circuit, raoults-law, specific-heat, ph.
Every number is computed here from each page's default inputs and equations. Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-01'
MINUS = chr(0x2212)


def c(x, d=0):
    return f"{x:,.{d}f}"


# ---------------------------------------------------------------- Shunt resistor
If, Vf, I = 50.0, 0.075, 30.0
R = Vf / If
Vd = I * R
assert abs(R - 0.0015) < 1e-12 and abs(Vd - 0.045) < 1e-12
srow = ''
for vs in (12, 24, 48):
    srow += f"| {vs} V | {Vd * 1e3:.0f} mV | {Vd / vs * 100:.3f}% | {I * I * R:.2f} W | {I * I * R / (vs * I) * 100:.3f}% |\n"
# burden on a 12 V system at full scale
pf12 = Vf * If / (12 * If) * 100

edit('electronics/shunt-resistor', date=U,
     replace=[('## Example\n', '## Worked example\n')],
     before='## Notes',
     body_add=f'''## Burden on the circuit being measured

A shunt sits in series with the load, so its drop is lost from the supply and its heat is lost from the energy budget. At the default 30 A the 1.5 mΩ shunt drops 45 mV and wastes {I * I * R:.2f} W whatever the system voltage, which matters most on low-voltage battery systems:

| System | Shunt drop | Share of supply | Shunt loss | Share of load power |
|---|---|---|---|---|
{srow}
At full scale on a 12 V bank the loss is still only {pf12:.3f}% of the load power. That is why 50 mV and 75 mV shunts are preferred over higher-drop types for battery monitors: the voltage left for the load barely changes, and the shunt needs no fan.
''',
     faq_add=[('Should a battery monitor shunt go on the negative or positive side?',
               'Most battery monitors use a low-side shunt in the negative lead, with every load and charger negative connected to the far side of the shunt. Anything wired straight to the battery negative bypasses the shunt and is never counted, which makes the state-of-charge reading drift.')],
     min_words=800)

# ---------------------------------------------------------------- Transformer short circuit
S, V, Z = 1000.0, 415.0, 0.05
Ifl = S * 1000 / (math.sqrt(3) * V)
Isc = Ifl / Z
assert abs(Isc / 1000 - 27.82) < 0.01
ill = Isc * math.sqrt(3) / 2
trow = (f"| Three-phase (bolted) | {Isc / 1000:.1f} kA | Highest; used for breaking capacity |\n"
        f"| Line to line | {ill / 1000:.1f} kA | 0.866 × three-phase value |\n"
        f"| Line to earth at the terminals (Dyn11) | about {Isc / 1000:.1f} kA | Zero-sequence impedance close to positive sequence |\n")

edit('electrical/transformer-short-circuit', date=U,
     before='## Peak current and making capacity',
     body_add=f'''## Other fault types at the terminals

The calculator gives the balanced three-phase value. For the default 1,000 kVA, 415 V, 5% transformer, the other common faults compare as follows:

| Fault type | Current | Note |
|---|---|---|
{trow}
A line-to-line fault sees two phase impedances in series against the line voltage, so it is always √3 ÷ 2 of the three-phase current. The earth fault on a delta-star unit can come out slightly above the three-phase figure, which is why earth fault relays and neutral links are checked against it too.
''',
     faq_add=[('Is the line-to-line fault current lower than the three-phase fault current?',
               f'Yes. With equal positive and negative sequence impedance it is √3 ÷ 2, about 0.866 times the three-phase value. For the default 1,000 kVA, 5% transformer that is {ill / 1000:.1f} kA against {Isc / 1000:.1f} kA.')],
     min_words=800)

# ---------------------------------------------------------------- Raoult's law
xA, PA0, PB0 = 0.4, 101.0, 38.8
PA = xA * PA0
PB = (1 - xA) * PB0
P = PA + PB
yA = PA / P
assert abs(P - 63.68) < 1e-9 and abs(yA - 0.6344) < 1e-4
alpha = PA0 / PB0


def antoine(a, b, cc, t):
    return 10 ** (a - b / (cc + t)) * 101.325 / 760


def pb(t):
    return antoine(6.90565, 1211.033, 220.79, t)


def pt(t):
    return antoine(6.95464, 1344.8, 219.482, t)


def bubble(x, ptot=101.325):
    lo, hi = 70.0, 115.0
    for _ in range(80):
        m = (lo + hi) / 2
        if x * pb(m) + (1 - x) * pt(m) > ptot:
            hi = m
        else:
            lo = m
    return m


brow = ''
for x in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0):
    t = bubble(x)
    y = x * pb(t) / 101.325
    brow += f"| {x:.1f} | {t:.1f} °C | {y:.3f} |\n"
tb04 = bubble(0.4)
yb04 = 0.4 * pb(tb04) / 101.325
# vapour pressure lowering: 1 mol sucrose in 1 kg water at 25 C
nw = 1000 / 18.015
xw = nw / (nw + 1)
pw0 = 3.169
pw = xw * pw0
dp = pw0 - pw

edit('chemistry/raoults-law', date=U,
     intro=("Raoult's law says each component of an ideal liquid mixture contributes vapour pressure in proportion to its mole fraction. "
            "This Raoult's law calculator returns both partial pressures, the total vapour pressure and the vapour composition from the liquid mole fraction and the pure-component vapour pressures."
            "\n\n"
            "Chemistry students, distillation engineers and formulators use it to estimate bubble points, predict how much richer the vapour is, and size the vapour pressure lowering caused by a dissolved solute."),
     phrase="Raoult's law calculator",
     replace=[('## Example\n', '## Worked example\n')],
     body_add=f'''## Relative volatility

The ratio of the pure vapour pressures, α = P°<sub>A</sub> ÷ P°<sub>B</sub>, sets how easy the separation is. For benzene and toluene at 80 °C, α = 101 ÷ 38.8 = **{alpha:.2f}**. The vapour composition follows directly from it: y<sub>A</sub> = α x<sub>A</sub> ÷ (1 + (α − 1) x<sub>A</sub>), which gives the same {yA:.4f} at x<sub>A</sub> = 0.4. Mixtures with α below about 1.1 need very tall columns; below 1.05 distillation is rarely economic.

## Bubble points at atmospheric pressure

In a real still the pressure is fixed and the temperature finds itself. Solving x<sub>A</sub>P°<sub>A</sub>(T) + x<sub>B</sub>P°<sub>B</sub>(T) = 101.325 kPa with the Antoine constants above gives the boiling temperature of each liquid and the first vapour it produces:

| x benzene (liquid) | Bubble point | y benzene (first vapour) |
|---|---|---|
{brow}
The default 40% benzene liquid starts boiling at **{tb04:.1f} °C** and its first vapour is {yb04 * 100:.0f}% benzene. Repeating that step on each tray is what a distillation column does.

## Vapour pressure lowering by a solute

Set P°<sub>B</sub> to 0 for a non-volatile solute. Dissolving 1 mol of sucrose in 1 kg of water (55.51 mol) gives x<sub>water</sub> = {xw:.4f}. With pure water at 3.169 kPa (25 °C), the solution's vapour pressure is {pw:.4f} kPa, a drop of only **{dp * 1000:.0f} Pa**. The same mole-fraction effect raises the boiling point and lowers the freezing point.

## Common mistakes

- **Entering mass fractions.** Raoult's law needs mole fractions; 40% benzene by mass is not x = 0.4, because toluene's molar mass is higher.
- **Using vapour pressures at the wrong temperature.** Both P° values must be at the mixture temperature; they roughly double every 20 °C.
- **Reading y<sub>A</sub> as the liquid composition.** y<sub>A</sub> is the vapour in equilibrium with the liquid, always richer in the more volatile component.
- **Applying it to ethanol and water.** Strongly non-ideal pairs need activity coefficients, and the ideal model misses the azeotrope at about 89 mol% ethanol.
- **Counting ions as one particle.** For a dissolved salt, NaCl gives two moles of particles per mole, so the solvent mole fraction falls further.
'''.replace('−', MINUS),
     faq_add=[('What is relative volatility in Raoult\'s law?',
               f'It is the ratio of the pure-component vapour pressures, α = P°A ÷ P°B, for an ideal mixture. Benzene and toluene at 80 °C give α = {alpha:.2f}. The larger α is, the fewer distillation stages are needed.')],
     min_words=520)

# ---------------------------------------------------------------- Specific heat
m, cw, dT = 500.0, 4.186, 80.0
q = m * cw * dT / 1000
assert abs(q - 167.44) < 1e-9
subs = [('Water', 4.186), ('Ice', 2.09), ('Olive oil', 1.97), ('Air', 1.005), ('Aluminium', 0.897),
        ('Glass', 0.84), ('Iron / steel', 0.45), ('Copper', 0.385)]
hrow = ''
for nm, cc in subs:
    e = 1000 * cc * 50 / 1000
    hrow += f"| {nm} | {cc} J/g·K | {c(e, 1)} kJ | {c(e / 3600, 4)} kWh | {50 * cw / cc:.0f} K |\n"
# calorimeter determination of c for a metal sample
mm, Tm, mw, Tw, Tf = 100.0, 99.0, 200.0, 21.0, 24.5
cmetal = mw * cw * (Tf - Tw) / (mm * (Tm - Tf))
# alu pan example
qal = 1200 * 0.897 * 160 / 1000

edit('chemistry/specific-heat', date=U,
     intro=("Specific heat is the energy needed to raise one gram of a substance by one kelvin, and q = m c ΔT turns it into a heat load. "
            "This specific heat calculator gives the energy for a mass and temperature change, or the temperature change from a known amount of heat."
            "\n\n"
            "Students use it for calorimetry problems, while cooks, HVAC designers and process engineers use it to size heaters, estimate warm-up times and compare how quickly materials heat up."),
     phrase='specific heat calculator',
     body_add=f'''## Energy to heat 1 kg by 50 K

The same heat input produces very different temperature rises. Raising 1 kg of each option in the calculator by 50 K:

| Substance | c | Energy | Energy | Rise for the water energy |
|---|---|---|---|---|
{hrow}
The last column shows how far the same {c(1000 * cw * 50 / 1000, 1)} kJ that warms 1 kg of water by 50 K would heat 1 kg of each other material. Copper would climb by over 500 K, which is why metal pans heat quickly and water baths hold temperature.

## Measuring specific heat in practice

The method of mixtures is the classroom route. A {mm:.0f} g metal sample at {Tm:.0f} °C dropped into {mw:.0f} g of water at {Tw:.0f} °C settles at {Tf:.1f} °C. Heat gained by the water equals heat lost by the metal, so c = {mw:.0f} × 4.186 × {Tf - Tw:.1f} ÷ ({mm:.0f} × {Tm - Tf:.1f}) = **{cmetal:.3f} J/g·K**, close to aluminium's 0.897. Laboratories use differential scanning calorimetry, which compares the heat flow into a few milligrams of sample with an empty reference pan while both are ramped at a fixed rate.

## Common mistakes

- **Mixing grams and kilograms.** With c in J/g·K the mass must be in grams; 0.5 entered for 500 g gives an answer 1,000 times too small.
- **Using the wrong phase.** Ice (2.09) and steam (2.01) have about half the specific heat of liquid water.
- **Forgetting the container.** A 1.2 kg aluminium pot heated by 160 K absorbs {qal:.0f} kJ on top of the food in it.
- **Crossing a phase change.** Heating ice from −10 °C to water at 20 °C needs the 334 J/g of melting, which q = m c ΔT does not include.
- **Ignoring losses.** Real heating times are longer than energy ÷ power because the vessel loses heat to the air throughout.
'''.replace('−', MINUS),
     faq_add=[('How do I find the specific heat of an unknown metal?',
               f'Heat a weighed sample in boiling water, drop it into a known mass of cool water and record the final temperature. Then c = m_water × 4.186 × ΔT_water ÷ (m_metal × ΔT_metal). A 100 g sample from 99 °C raising 200 g of water from 21 to 24.5 °C gives about {cmetal:.2f} J/g·K.')],
     min_words=520)

# ---------------------------------------------------------------- pH
ph = 4.5
H = 10 ** -ph
assert abs(H - 3.162e-5) < 1e-8
R_, F_ = 8.314462618, 96485.33212
slope = lambda tc: math.log(10) * R_ * (tc + 273.15) / F_ * 1000
prow = ''
for tc in (0, 25, 50, 75, 100):
    s = slope(tc)
    prow += f"| {tc} °C | {s:.2f} mV/pH | {(7 - ph) * s:.0f} mV |\n"
e25 = (7 - ph) * slope(25)
# dilution of a strong acid
h1 = 10 ** -2.0
ph_dil = -math.log10(h1 / 10)
# temperature compensation error: reading at 50C with 25C slope
err = (7 - ph) * (slope(50) - slope(25)) / slope(25)
# mixing equal volumes pH 3 and pH 5
hm = (1e-3 + 1e-5) / 2
phm = -math.log10(hm)

edit('chemistry/ph', date=U,
     intro=("pH expresses how acidic or alkaline a solution is, where each unit is a tenfold change in hydrogen ion concentration. "
            "This pH calculator converts between pH, [H⁺], pOH and [OH⁻] at 25 °C and labels the result acidic, neutral or basic."
            "\n\n"
            "Students, water treatment operators and laboratory technicians use it to check calculations and meter readings. Learn [what a pH sensor is and how it works](https://www.instrumentationblog.in/what-is-ph-sensor-how-does-it-work/) and how to diagnose one with [pH sensor troubleshooting](https://www.instrumentationblog.in/ph-sensor-troubleshooting/)."),
     phrase='pH calculator',
     before='## pH of everyday substances',
     body_add=f'''## How a pH electrode turns voltage into pH

A glass electrode produces a voltage that follows the Nernst equation: 2.303 RT ÷ F millivolts per pH unit, centred on 0 mV at pH 7. At 25 °C the ideal slope is **{slope(25):.2f} mV/pH**, so the default pH 4.5 sample reads about **+{e25:.0f} mV**. The slope grows with temperature, which is why meters need temperature compensation:

| Temperature | Ideal slope | Signal at pH 4.5 |
|---|---|---|
{prow}
A meter that assumes the 25 °C slope while the sample is at 50 °C misreads pH 4.5 by about {abs(err):.2f} pH. Calibration also checks the slope: a healthy electrode gives 95 to 102% of the ideal value, and one below about 90% is due for cleaning or replacement.

## Common mistakes

- **Averaging pH values.** Mixing equal volumes of pH 3 and pH 5 strong acid does not give pH 4; the [H⁺] values average to give pH {phm:.2f}.
- **Expecting dilution to pass pH 7.** Diluting a strong acid tenfold raises pH by one unit (pH 2 becomes {ph_dil:.0f}), but no amount of water makes an acid basic.
- **Assuming pH + pOH = 14 at every temperature.** It holds at 25 °C only; hot neutral water is below pH 7.
- **Using strong-acid maths for weak acids.** 0.1 M acetic acid is pH 2.87, not pH 1.
- **Letting the electrode dry out.** A dry glass bulb responds slowly and drifts; store it in KCl storage solution, not in pure water.
''',
     faq_add=[('How many millivolts per pH does a pH electrode give?',
               f'About {slope(25):.2f} mV per pH unit at 25 °C, with 0 mV at pH 7 and positive values for acids. The slope rises by about 0.2 mV/pH for every 1 °C, reaching {slope(50):.2f} mV/pH at 50 °C.')],
     min_words=520)

print('done')

# ======================================================================= SECTION _expand_c3.py
"""Expand (2026-12-01), section c3: arrhenius-equation, titration, percent-yield, grahams-law, conductivity-cell-constant.
Every number is computed here from each page's default inputs and equations. Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-01'
R = 8.314462618


def c(x, d=0):
    return f"{x:,.{d}f}"


# ---------------------------------------------------------------- Arrhenius equation
def karr(A, Ea, tc):
    return A * math.exp(-Ea * 1000 / (R * (tc + 273.15)))


k25 = karr(1e10, 50, 25)
assert abs(k25 - 17.4) < 0.05
q10 = karr(1e10, 50, 35) / k25
# fit of a measured data set (ln k against 1/T)
data = [(20, 0.00118), (30, 0.00262), (40, 0.00551), (50, 0.0110)]
xs = [1 / (t + 273.15) for t, _ in data]
ys = [math.log(k) for _, k in data]
n = len(xs); mx = sum(xs) / n; my = sum(ys) / n
slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
icpt = my - slope * mx
Ea_fit = -slope * R / 1000
A_fit = math.exp(icpt)
drow = ''.join(f"| {t} °C | {t + 273.15:.2f} K | {1e3 / (t + 273.15):.4f} | {k:.5f} s⁻¹ | {math.log(k):.3f} |\n" for t, k in data)
# acceleration factors
def af(Ea, tu, tt):
    return math.exp(Ea * 1000 / R * (1 / (tu + 273.15) - 1 / (tt + 273.15)))
arow = ''
for Ea in (40, 60, 80, 100):
    arow += f"| {Ea} kJ/mol | {af(Ea, 25, 40):.1f}× | {af(Ea, 25, 50):.1f}× | {af(Ea, 25, 60):.1f}× |\n"
mo40 = 3 * af(80, 25, 40)
k25K = 1e10 * math.exp(-50000 / (R * 25))

edit('chemistry/arrhenius-equation', date=U, phrase='Arrhenius equation calculator',
     intro=("This Arrhenius equation calculator finds the rate constant k of a reaction from the pre-exponential factor A, "
            "the activation energy Ea and the temperature, using k = A × e^(−Ea/RT). The chart shows how steeply k climbs as the temperature rises."
            "\n\nChemistry students use it for kinetics problems, and formulation, food and pharmaceutical scientists use it to "
            "plan accelerated ageing tests and to judge how much a few degrees of heating or cooling will change a process."),
     body_add=f'''## Finding Ea and A from measured rate constants

In the laboratory you rarely know A or Ea in advance. You measure k at several temperatures, plot ln k against 1/T and fit a straight line. A first-order hydrolysis gave these results:

| Temperature | T | 1000/T (K⁻¹) | Measured k | ln k |
|---|---|---|---|---|
{drow}
A least-squares fit gives a slope of {c(slope).replace('-', '−')} K, so Ea = −slope × R = **{Ea_fit:.1f} kJ/mol**, and an intercept of {icpt:.2f}, so A = e^{icpt:.2f} = **{A_fit / 10 ** math.floor(math.log10(A_fit)):.2f} × 10<sup>{math.floor(math.log10(A_fit))}</sup> s⁻¹**. Enter those two values in the calculator and it reproduces each measured k to within a few percent. Use at least four temperatures spread over 20 °C or more, because the slope is very sensitive to scatter when the 1/T values are close together.

## Accelerated shelf-life testing

Stability studies store a product hot and convert the result to room temperature with the acceleration factor AF = exp[Ea/R × (1/T<sub>use</sub> − 1/T<sub>test</sub>)]. Relative to storage at 25 °C:

| Activation energy | Test at 40 °C | Test at 50 °C | Test at 60 °C |
|---|---|---|---|
{arow}
With Ea = 80 kJ/mol, three months at 40 °C stands for about **{mo40:.0f} months** at 25 °C. The same three months mean only {3 * af(40, 25, 40):.0f} months if the true Ea is 40 kJ/mol, which is why the activation energy of the degradation reaction should be measured rather than assumed.

## Common mistakes

- **Entering the temperature in Celsius in a hand calculation.** The equation needs kelvin. Using 25 instead of 298.15 K for the default case gives k ≈ 10<sup>{math.floor(math.log10(k25K))}</sup>, a meaningless number many orders of magnitude too small.
- **Mixing kJ and J.** Ea is usually quoted in kJ/mol while R is in J/(mol·K). Forgetting the factor of 1000 makes every reaction look almost temperature independent.
- **Using log₁₀ in the two-temperature form.** The equation uses the natural log; with log₁₀ you must multiply by 2.303, or Ea comes out 2.3 times too small.
- **Extrapolating far beyond the data.** A fit from 20 to 50 °C says nothing reliable about 150 °C, where a different mechanism, a phase change or (for enzymes) denaturation may take over.
- **Applying the doubling rule to every reaction.** At room temperature a 10 °C rise multiplies k by {af(40, 25, 35):.2f} for Ea = 40 kJ/mol but by {af(100, 25, 35):.2f} for 100 kJ/mol.
''',
     faq_add=[('What is the Q10 temperature coefficient?',
               f'Q10 is the factor by which a rate increases for a 10 °C rise, k(T + 10) ÷ k(T). For the default A = 1 × 10¹⁰ s⁻¹ and Ea = 50 kJ/mol, k rises from {k25:.1f} s⁻¹ at 25 °C to {karr(1e10, 50, 35):.1f} s⁻¹ at 35 °C, so Q10 = {q10:.2f}. Q10 is not constant: it falls slowly as the temperature rises.'),
              ('Why do accelerated ageing tests need the activation energy?',
               f'Because the conversion from test time to shelf life is exponential in Ea. Between 25 °C and 40 °C the acceleration factor is {af(40, 25, 40):.1f} for 40 kJ/mol but {af(100, 25, 40):.1f} for 100 kJ/mol, so a guessed Ea can overstate or understate shelf life several times over.')],
     min_words=520)

# ---------------------------------------------------------------- Titration
Ct, Vt, r, Va = 0.1, 23.4, 1, 25.0
Ca = r * Ct * Vt / Va
assert abs(Ca - 0.0936) < 1e-12
# standardising NaOH with KHP
mK, MK, VK = 0.5105, 204.22, 24.85
C_naoh = mK / MK / (VK / 1000)
# reading uncertainty
rrow = ''
for v in (5, 10, 20, 25, 40):
    e = 2 * 0.05 / v * 100   # two readings, each +-0.05 mL, worst case
    rrow += f"| {v:.2f} mL | ±{e:.2f}% | ±{0.1 * v / 25 * e / 100 * 1e4:.1f} × 10⁻⁴ mol/L |\n"
e234 = 2 * 0.05 / Vt * 100
dC = Ca * e234 / 100
# ratio mistake
Ca_wrong = 2 * Ct * Vt / Va

edit('chemistry/titration', date=U, phrase='titration calculator',
     intro=("This titration calculator works out the unknown concentration of an acid, base or other analyte from the titrant concentration, "
            "the burette volume used at the endpoint, the mole ratio in the balanced equation and the volume of sample pipetted."
            "\n\nStudents use it to check practical results, and quality control laboratories use it for routine assays such as "
            "acidity, alkalinity, chloride and vitamin C, where a fast, error free calculation matters on every replicate."),
     body_add=f'''## Standardising the titrant first

Sodium hydroxide absorbs water and carbon dioxide, so a solution made up to "0.1 M" by weighing pellets is never exactly 0.1 M. It is standardised against a primary standard such as potassium hydrogen phthalate (KHP, 204.22 g/mol, reacts 1 : 1). If {mK:.4f} g of dried KHP needs {VK:.2f} mL of NaOH:

- Moles KHP = {mK:.4f} ÷ 204.22 = {mK / MK * 1000:.4f} mmol
- C<sub>NaOH</sub> = {mK / MK * 1000:.4f} mmol ÷ {VK:.2f} mL = **{C_naoh:.4f} mol/L**

Enter that measured value as the titrant concentration. Using the nominal 0.1 instead would put every later result {abs(0.1 / C_naoh - 1) * 100:.1f}% out.

## How precise is the result?

A burette is read to ±0.05 mL at both the start and the end, so the worst-case reading error on the titre is ±0.10 mL. Its effect shrinks as the titre grows (0.1 M titrant into a 25 mL aliquot):

| Titre | Reading error on the result | Error in C<sub>a</sub> |
|---|---|---|
{rrow}
For the default {Vt} mL titre the reading error is ±{e234:.2f}%, or about ±{dC * 1e4:.1f} × 10⁻⁴ mol/L on {Ca:.4f} mol/L. Aim for titres of 20 to 40 mL in a 50 mL burette by choosing the aliquot size or the titrant strength.

## Common mistakes

- **Inverting the mole ratio.** The ratio is moles of analyte per mole of titrant. For sulfuric acid titrated with NaOH it is 0.5; entering 2 gives {Ca_wrong:.4f} mol/L instead of {Ca / 2:.4f} mol/L, four times too high.
- **Averaging the rough titre.** The first, fast run overshoots the endpoint; only concordant accurate titres belong in the average.
- **An air bubble in the burette tip.** If it escapes during the run, the bubble volume is recorded as titrant delivered.
- **Leaving the funnel in the burette** while reading it, so drops from the funnel change the level after the start reading.
- **Using an indicator that changes colour away from the equivalence pH**, such as methyl orange for a weak acid and strong base titration, which ends the run too early.
''',
     faq_add=[('Why must sodium hydroxide be standardised before a titration?',
               f'Solid NaOH absorbs moisture and CO₂, so its true concentration is always a little lower than the weighed value. Titrating it against dried potassium hydrogen phthalate gives the real concentration, for example {mK:.4f} g of KHP needing {VK:.2f} mL means {C_naoh:.4f} mol/L.'),
              ('How precise is a titration result?',
               f'With a 50 mL burette read to ±0.05 mL at each end, a {Vt} mL titre carries about ±{e234:.2f}% reading error. Pipette, volumetric flask and endpoint errors add a little more, so a good manual titration repeats to about 0.2 to 0.5%.')],
     min_words=520)

# ---------------------------------------------------------------- Percent yield
a, t = 8.5, 10.0
assert abs(a / t - 0.85) < 1e-12
# aspirin synthesis
m_sa, M_sa, M_asp = 2.00, 138.12, 180.16
th_asp = m_sa / M_sa * M_asp
act_asp = 2.10
y_asp = act_asp / th_asp * 100
# purity correction
pur = 0.96
y_pure = a * pur / t * 100
# drying
dry = [(1, 9.12), (2, 8.61), (3, 8.52), (4, 8.50)]
prow = ''.join(f"| Weighing {i} | {m:.2f} g | {m / t * 100:.1f}% |\n" for i, m in dry)
# recovery after recrystallisation
crude, rec = 2.10, 1.68

edit('chemistry/percent-yield', date=U, phrase='percent yield calculator',
     intro=("This percent yield calculator divides the actual mass of product you collected by the theoretical yield from the balanced equation, "
            "or works backwards from an expected yield to the mass you should recover."
            "\n\nChemistry students use it to report practical results, and process chemists use it to track how efficient "
            "each step of a synthesis is, because small losses at every step multiply into a large loss of product and cost."),
     body_add=f'''## Worked example: making aspirin

Salicylic acid (138.12 g/mol) reacts 1 : 1 with excess acetic anhydride to give aspirin (180.16 g/mol). Starting from {m_sa:.2f} g of salicylic acid:

- Moles of salicylic acid = {m_sa:.2f} ÷ 138.12 = {m_sa / M_sa:.5f} mol
- Theoretical yield = {m_sa / M_sa:.5f} × 180.16 = **{th_asp:.3f} g**
- {act_asp:.2f} g of dry crude aspirin collected: % yield = {act_asp:.2f} ÷ {th_asp:.3f} × 100 = **{y_asp:.1f}%**

If recrystallisation then gives {rec:.2f} g of pure crystals, that step has a recovery of {rec / crude * 100:.0f}%, and the overall yield of pure aspirin is {rec / th_asp * 100:.1f}%.

## Dry to constant mass before you weigh

Wet product is the most common cause of a high yield. For the default 10.0 g theoretical yield, successive weighings of the same filter cake after more time in a drying oven gave:

| Weighing | Mass | Apparent yield |
|---|---|---|
{prow}
Only the last two weighings agree within 0.02 g, so 8.50 g ({8.50 / t * 100:.0f}%) is the figure to report, not the {9.12 / t * 100:.1f}% from the first, damp weighing.

## Correcting for purity

If an assay shows the product is not pure, report the yield of the pure compound. For the default 8.5 g at {pur * 100:.0f}% purity, the pure mass is {a * pur:.2f} g and the corrected yield is **{y_pure:.1f}%** rather than 85%.

## Common mistakes

- **Basing the theoretical yield on the reagent in excess.** Only the limiting reagent sets the maximum product.
- **Using a mass ratio instead of the mole ratio.** Convert to moles first, apply the coefficients from the balanced equation, then convert back to grams.
- **Ignoring the coefficients**, for example taking 1 mol of product per mol of reactant in 2H₂ + O₂ → 2H₂O when oxygen is the limiting reagent.
- **Weighing before the product is dry**, or including the filter paper or a drying agent in the mass.
- **Calling a recrystallisation recovery a reaction yield.** Recovery compares pure product with crude product; yield compares product with the theoretical amount.
''',
     faq_add=[('What is the difference between percent yield and percent recovery?',
               f'Percent yield compares the product with the theoretical amount from the limiting reagent. Percent recovery compares what is left after a purification step with what went into it. Recrystallising {crude:.2f} g of crude aspirin to {rec:.2f} g is a {rec / crude * 100:.0f}% recovery, not a yield.'),
              ('Should I correct the actual yield for purity?',
               f'Yes, whenever the purity is known. Multiply the mass by the purity fraction before dividing by the theoretical yield. 8.5 g of product that is {pur * 100:.0f}% pure gives a yield of {y_pure:.1f}%, not 85%.')],
     min_words=520)

# ---------------------------------------------------------------- Graham's law
M1, M2 = 2.016, 32.00
rr = math.sqrt(M2 / M1)
assert abs(rr - 3.9841) < 5e-5
# timed effusion
tx, to = 52.0, 38.4
Mx = 32.00 * (tx / to) ** 2
# temperature effect for H2
fT = math.sqrt(373.15 / 298.15)
# mean speeds at 25 C
srow = ''
for nm, M in (('Hydrogen (H₂)', 2.016), ('Helium (He)', 4.003), ('Nitrogen (N₂)', 28.01), ('Oxygen (O₂)', 32.00), ('Carbon dioxide (CO₂)', 44.01), ('Sulphur hexafluoride (SF₆)', 146.06)):
    v = math.sqrt(8 * R * 298.15 / (math.pi * M / 1000))
    srow += f"| {nm} | {M} | {c(v)} m/s |\n"
wrong_atom = math.sqrt(16.00 / 2.016)

edit('chemistry/grahams-law', date=U, phrase="Graham's law calculator",
     intro=("This Graham's law calculator compares two gases and gives how many times faster the lighter one effuses or diffuses, "
            "and how much less time it takes, from rate₁ ÷ rate₂ = √(M₂ ÷ M₁). It also works backwards to an unknown molar mass."
            "\n\nChemistry students use it for gas law problems, and engineers and technicians use the same relation to understand "
            "leak testing with helium, gas separation and why light gases escape from seals and balloons first."),
     body_add=f'''## Measuring a molar mass by timed effusion

The rate ratio is hard to measure directly, but the time for the same volume of gas to escape through a pinhole is easy to time. Time is inversely proportional to rate, so M<sub>x</sub> = M<sub>ref</sub> × (t<sub>x</sub> ÷ t<sub>ref</sub>)². If a fixed volume of oxygen escapes in {to} s and the same volume of an unknown gas takes {tx} s at the same temperature and pressure:

- Time ratio = {tx} ÷ {to} = {tx / to:.4f}
- M<sub>x</sub> = 32.00 × {tx / to:.4f}² = **{Mx:.1f} g/mol**, which points to carbon dioxide (44.01 g/mol) within the timing error

In the calculator, set gas 2 to 32.00, enter the time ratio and solve for the molar mass of gas 1.

## Mean molecular speeds at 25 °C

Graham's law comes from the mean speed of the molecules, v = √(8RT ÷ πM):

| Gas | Molar mass (g/mol) | Mean speed |
|---|---|---|
{srow}
The ratio of any two speeds in this table equals the rate ratio from the calculator.

## Common mistakes

- **Putting the molar masses the wrong way round.** The lighter gas is faster, so the larger molar mass goes on top inside the square root when you want the rate of the lighter gas.
- **Forgetting the square root.** Hydrogen effuses {rr:.2f} times faster than oxygen, not {M2 / M1:.1f} times.
- **Using atomic instead of molecular mass.** Oxygen gas is O₂ at 32.00 g/mol; using 16.00 gives a hydrogen to oxygen ratio of {wrong_atom:.2f} instead of {rr:.2f}.
- **Comparing gases at different temperatures.** The law assumes both gases are at the same temperature and pressure.
- **Squaring the rate ratio the wrong way when solving for M.** A gas that effuses slower than the reference must come out heavier than it.
''',
     faq_add=[('Does temperature change the rate of effusion?',
               f'Yes. The rate is proportional to √(T ÷ M), so heating a gas from 25 °C to 100 °C makes it effuse {fT:.3f} times faster. Graham\'s law compares two gases at the same temperature, so the temperature cancels out of the ratio.')],
     min_words=520)

# ---------------------------------------------------------------- Conductivity cell constant
ks, Tc, al, Rs, Kn, Rx = 1413, 22, 1.9, 720, 1, 2400
kT = ks * (1 + al / 100 * (Tc - 25))
K = kT * 1e-6 * Rs
kx = K / Rx * 1e6
kx25 = kx / (1 + al / 100 * (Tc - 25))
assert abs(K - 0.9594) < 5e-5 and abs(kx25 - 423.9) < 0.05
K_nocorr = ks * 1e-6 * Rs
err_nc = (K_nocorr / K - 1) * 100
crow = ''
for a2 in (1.5, 1.9, 2.1, 2.5):
    d2 = (kx / (1 + a2 / 100 * (Tc - 25)) / kx25 - 1) * 100
    crow += f"| {a2} %/°C | {kx / (1 + a2 / 100 * (Tc - 25)):.1f} µS/cm | {'0.00' if abs(d2) < 0.005 else format(d2, '+.2f').replace('-', '−')}% |\n"

edit('chemistry/conductivity-cell-constant', date=U, phrase='conductivity cell constant calculator',
     intro=("This conductivity cell constant calculator finds the cell constant K of a conductivity sensor from its resistance in a KCl standard, "
            "corrects the standard for temperature, shows how far K is from the nominal value and converts a sample resistance into conductivity at 25 °C."
            "\n\nInstrument technicians and water laboratories use it for the routine "
            "[cell constant calibration](https://www.instrumentationblog.in/conductivity-sensor-cell-constant-calibration/) of conductivity analysers on boiler water, RO and process lines."),
     body_add=f'''## Effect of the temperature coefficient on the sample result

The sample in the worked example reads {kx:.1f} µS/cm at {Tc} °C. Its value at 25 °C depends on the coefficient used for compensation, and different waters have different coefficients:

| Coefficient used | Compensated to 25 °C | Difference from 1.9 %/°C |
|---|---|---|
{crow}
Because the sample is only 3 °C from 25 °C, even a large error in α moves the result by about 1%. At 10 °C the same spread would be five times larger, so either measure close to 25 °C or determine α for the actual water.

## Common mistakes

- **Using the 25 °C value of the standard at another temperature.** Taking 1413 µS/cm at {Tc} °C gives K = {K_nocorr:.4f} cm⁻¹ instead of {K:.4f}, {err_nc:.1f}% high, and every later reading carries that error.
- **Reusing or leaving open a low conductivity standard.** CO₂ from the air raises a 146.9 µS/cm standard noticeably within hours; pour a fresh portion for each calibration.
- **Calibrating in a standard far from the measuring range.** A K = 0.1 cell in 12,880 µS/cm reads under 10 Ω, where lead resistance and electrode polarisation dominate.
- **Entering conductance as resistance.** A meter showing 1.389 mS means 720 Ω, not 1.389 Ω.
- **Calibrating a fouled cell.** Recalibrating only hides coating or scale; clean the electrodes first, then calibrate.
''',
     faq_add=[('What happens if I do not correct the standard for temperature?',
               f'The cell constant absorbs the temperature error. In the default example at {Tc} °C, using 1413 µS/cm instead of the corrected {kT:.1f} µS/cm gives K = {K_nocorr:.4f} cm⁻¹ rather than {K:.4f} cm⁻¹, about {err_nc:.0f}% high, and all sample readings are then {err_nc:.0f}% high as well.')],
     min_words=520)

# ======================================================================= SECTION _expand_c4.py
"""Expand (2026-12-01), section c4: charles-law, nernst-equation, brix-specific-gravity, excess-air, gas-density.
Every number is computed here from each page's default inputs and equations. Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-01'
MINUS = chr(0x2212)
R, F = 8.314462618, 96485.33212


def c(x, d=0):
    return f"{x:,.{d}f}"


def sg(x, d=1):
    return (f"{x:+.{d}f}").replace('-', MINUS)


# ---------------------------------------------------------------- Charles's law
V1, T1, T2 = 2.0, 20 + 273.15, 80 + 273.15
V2 = V1 * T2 / T1
assert abs(V2 - 2.4093) < 1e-4
# Rankine check of the same example
T1R, T2R = 68 + 459.67, 176 + 459.67
V2R = 2 * T2R / T1R
assert abs(V2R - V2) < 1e-9
# hot-air balloon: 2,800 m3 envelope, 15 C outside, air density 1.225 kg/m3
Vb, Tout, rho_out = 2800.0, 288.15, 1.225
brow = ''
lifts = {}
for tin in (60, 80, 100, 120):
    rho_in = rho_out * Tout / (tin + 273.15)
    L = Vb * (rho_out - rho_in)
    lifts[tin] = L
    brow += f"| {tin} °C | {tin + 273.15:.2f} K | {rho_in:.3f} kg/m³ | {c(L)} kg |\n"
rho100 = rho_out * Tout / 373.15
# tank breathing: 50 m3 vapour space, 15 C night to 45 C day
Vt = 50.0
Vexp = Vt * (45 + 273.15) / (15 + 273.15) - Vt
# common mistake: Celsius ratio
wrongC = V1 * 80 / 20

edit('chemistry/charles-law', date=U,
     intro="Heating a gas at constant pressure makes it expand in direct proportion to its absolute temperature, and cooling it makes it contract. This Charles's law calculator solves V₁/T₁ = V₂/T₂ for the missing volume or temperature, converts °C and °F to kelvin for you and shows the change in volume.\n\nStudents use it for gas law homework, while engineers use it to size tank vents, predict balloon lift and correct gas volumes measured at different temperatures.",
     phrase="Charles's law calculator",
     before='## Practical notes',
     body_add=f'''## Where Charles's law is used in practice

**Hot-air balloons.** The envelope is open at the bottom, so the air inside stays at outside pressure and its density falls as it is heated. Density scales as 1/T at constant pressure, so air at 100 °C weighs 1.225 × 288.15 ÷ 373.15 = **{rho100:.3f} kg/m³** against 1.225 kg/m³ outside at 15 °C. For a 2,800 m³ envelope the gross lift is:

| Air inside | Absolute temperature | Inside density | Gross lift |
|---|---|---|---|
{brow}
Gross lift has to carry the envelope, basket, burner, fuel and people, which is why pilots run the air near 100 °C and why balloons lift less on hot days.

**Storage tank breathing.** A fixed-roof tank with 50 m³ of vapour space that warms from 15 °C at night to 45 °C in the sun expels 50 × 318.15 ÷ 288.15 − 50 = **{Vexp:.2f} m³** of vapour through its vent, and draws the same volume of air back in as it cools. Vent and flame arrester sizing starts from this thermal breathing volume.

**Gas thermometers and lab demonstrations.** A gas held at constant pressure in a capillary or syringe works as a thermometer, and plotting volume against Celsius temperature and extrapolating to zero volume is the classic classroom estimate of absolute zero.

## Common mistakes

- **Dividing Celsius temperatures.** Warming 2 L from 20 °C to 80 °C does not give 2 × 80 ÷ 20 = {wrongC:.0f} L; with kelvin the answer is {V2:.3f} L.
- **Applying it to a closed rigid vessel.** If the volume cannot change, the pressure rises instead; that is Gay-Lussac's law, not Charles's law.
- **Ignoring a pressure change at the same time.** A balloon rising into thinner air expands because of both temperature and pressure, which needs the combined gas law.
- **Using it near condensation.** Steam, refrigerants or propane close to their boiling point shrink far more than V ∝ T predicts as they start to liquefy.
- **Forgetting that the amount of gas must stay fixed.** A leaking container or a reaction that makes or consumes gas changes n, and the simple ratio no longer applies.
'''.replace(' − ', ' ' + MINUS + ' '),
     faq_add=[("Can I use Charles's law with Fahrenheit temperatures?",
               f"Yes, after converting to an absolute scale. In Rankine, °R = °F + 459.67, so 2 ft³ warmed from 68 °F (527.67 °R) to 176 °F (635.67 °R) becomes 2 × 635.67 ÷ 527.67 = {V2R:.3f} ft³, the same ratio as the 20 °C to 80 °C example in kelvin. The calculator does this conversion for you."),
              ("How much lift does heating air give a hot-air balloon?",
               f"Each cubic metre of air at 100 °C weighs about {rho100:.3f} kg against 1.225 kg outside at 15 °C, so it lifts roughly {1.225 - rho100:.2f} kg. A 2,800 m³ envelope therefore gives about {c(lifts[100])} kg of gross lift, before subtracting the balloon, basket and fuel.")],
     min_words=520)

# ---------------------------------------------------------------- Nernst equation
E0, n, T, Q = 1.1, 2, 298.15, 0.01
E = E0 - R * T / (n * F) * math.log(Q)
assert abs(E - 1.1592) < 1e-4
s25 = math.log(10) * R * 298.15 / F * 1000
# pH electrode calibration: pH 7 buffer reads -3.0 mV, pH 4 buffer reads +165.0 mV at 25 C
m7, m4 = -3.0, 165.0
slope = (m4 - m7) / (7 - 4)
pct = slope / s25 * 100
pH_s = 7 + (m7 - 80.0) / slope  # sample reading +80 mV
assert abs(slope - 56.0) < 1e-9
# pH table: ideal electrode, 0 mV at pH 7
s50 = math.log(10) * R * 323.15 / F * 1000
prow = ''
for pH in (2, 4, 7, 10, 12):
    prow += f"| {pH} | {sg(-(pH - 7) * s25)} mV | {sg(-(pH - 7) * s50)} mV |\n"
err_pH = (s50 - s25) * 3 / s25  # error at pH 4 if slope at 25 C used at 50 C (0 mV at pH 7)
# concentration cell
Ecc = R * T / (2 * F) * math.log(1 / 0.001)

edit('chemistry/nernst-equation', date=U,
     intro="The Nernst equation gives the voltage of an electrode or electrochemical cell when concentrations are not standard. This Nernst equation calculator returns the cell potential from E°, the electrons transferred, the temperature and the reaction quotient, with the Nernst slope, Gibbs energy and equilibrium constant.\n\nChemistry students use it for cell problems, and analysts use it to understand how a [pH sensor works](https://www.instrumentationblog.in/what-is-ph-sensor-how-does-it-work/) and why its slope matters when [troubleshooting pH sensors](https://www.instrumentationblog.in/ph-sensor-troubleshooting/).",
     phrase="Nernst equation calculator",
     before='## Practical notes',
     body_add=f'''## Checking a pH electrode slope

The Nernst slope is how a pH meter judges electrode health. A two-point calibration at 25 °C reads **{m7:.1f} mV** in pH 7 buffer and **+{m4:.1f} mV** in pH 4 buffer:

- Measured slope = ({m4:.1f} − ({m7:.1f})) ÷ (7 − 4) = **{slope:.1f} mV per pH**
- Theoretical slope at 25 °C (n = 1) = **{s25:.2f} mV per pH**
- Slope efficiency = {slope:.1f} ÷ {s25:.2f} = **{pct:.1f}%**, slightly below the 95% that most labs use as the replacement limit
- A sample reading +80.0 mV then has pH = 7 + ({m7:.1f} − 80.0) ÷ {slope:.1f} = **{pH_s:.2f}**

The offset of {m7:.1f} mV at pH 7 is within the usual ±30 mV, so the low slope, not the offset, is the warning sign: a coated or ageing glass membrane, or a buffer that has absorbed CO₂.

## Ideal pH electrode output at two temperatures

| pH | Output at 25 °C | Output at 50 °C |
|---|---|---|
{prow}
The output is zero at pH 7 at every temperature (the isopotential point of an ideal electrode), and the slope grows with absolute temperature. A meter that kept the 25 °C slope while measuring at 50 °C would read a pH 4 sample about {err_pH:.2f} pH units off, which is why automatic temperature compensation uses the Nernst equation directly.

## Common mistakes

- **Using °C in RT/nF.** The temperature must be in kelvin; 25 instead of 298.15 makes the correction about 12 times too small.
- **Taking n from the half-reaction instead of the balanced cell.** For the Daniell cell both half-reactions transfer 2 electrons; mixing a 1-electron and a 2-electron half-reaction without balancing gives the wrong n.
- **Writing Q upside down.** Q is products over reactants for the cell reaction as written. Inverting it flips the sign of the correction.
- **Including solids and pure liquids in Q.** Zinc and copper metal, and water in dilute solution, count as 1.
- **Expecting concentrations to work at high ionic strength.** In seawater or concentrated acid, activities differ markedly from molarity, so the calculated potential can be off by tens of millivolts.
'''.replace(' − ', ' ' + MINUS + ' ').replace('(− ', '(' + MINUS + ' '),
     faq_add=[("How do I work out a pH electrode's slope from a calibration?",
               f"Divide the change in millivolts by the change in pH between two buffers. Readings of {m7:.1f} mV at pH 7 and +{m4:.1f} mV at pH 4 give {slope:.1f} mV per pH, which is {pct:.1f}% of the theoretical {s25:.2f} mV at 25 °C. Most labs clean or replace the electrode below about 95%."),
              ("What is a concentration cell?",
               f"Two identical electrodes in solutions of the same ion at different concentrations, so E° is zero and all the voltage comes from the Nernst term. Copper electrodes in 1 mol/L and 0.001 mol/L Cu²⁺ at 25 °C give E = (RT ÷ 2F) ln(1000) = {Ecc * 1000:.1f} mV.")],
     min_words=520)

# ---------------------------------------------------------------- Brix to specific gravity
def SGbx(b):
    return 1 + b / (258.6 - b / 258.2 * 227.1)


Bx = 12.0
assert abs(SGbx(Bx) - 1.04838) < 1e-5
# blending 100 kg of 65 Bx concentrate down to single strength
mc, bc = 100.0, 65.0
drow = ''
wat = {}
for bt in (10.0, 11.5, 12.0, 13.0):
    mt = mc * bc / bt
    w = mt - mc
    wat[bt] = (mt, w)
    vol = mt / (SGbx(bt) * 998.2) * 1000
    drow += f"| {bt:g} °Bx | {c(mt, 1)} kg | {c(w, 1)} kg | {c(vol, 0)} L | {SGbx(bt):.4f} |\n"
mt115, w115 = wat[11.5]
sugar12 = Bx / 100 * SGbx(Bx) * 998.2
# temperature error from the page note: 0.06 Bx per C, reading taken at 28 C uncompensated
terr = 0.06 * (28 - 20)

edit('chemistry/brix-specific-gravity', date=U,
     intro="Degrees Brix is the sugar content of a solution as percent sucrose by mass, and it is tied to the solution's density. This Brix to specific gravity calculator converts °Bx to specific gravity, density, degrees Baumé and Twaddell and sugar in g/L, or works backwards from a measured [specific gravity](https://www.instrumentationblog.in/what-is-specific-gravity/).\n\nWinemakers, brewers, juice and sugar plants use it to compare refractometer, hydrometer and inline [Coriolis density meter](https://www.instrumentationblog.in/coriolis-density-measurement/) readings on one scale.",
     phrase="Brix to specific gravity calculator",
     before='## Practical notes',
     body_add=f'''## Worked example: diluting a concentrate

A juice plant reconstitutes **100 kg of 65 °Bx orange concentrate** to single strength at 11.5 °Bx. Sugar is conserved, so mass balance gives:

- Final mass = 100 × 65 ÷ 11.5 = **{mt115:.1f} kg**
- Water to add = {mt115:.1f} − 100 = **{w115:.1f} kg**
- At 11.5 °Bx the SG is {SGbx(11.5):.4f}, so the batch fills {mt115 / (SGbx(11.5) * 998.2) * 1000:,.0f} L

The calculation is done in mass, not volume, because Brix is percent by mass and a litre of concentrate weighs far more than a litre of juice.

| Target | Final mass | Water added | Final volume | SG of product |
|---|---|---|---|---|
{drow}
Each 0.5 °Bx on the target changes the water by about 20 kg per 100 kg of concentrate, so the final Brix is trimmed with a refractometer before filling.

## How Brix is measured

- **Handheld and benchtop refractometers** read the refractive index of a few drops and are the quickest check in vineyards and on production lines. Digital units compensate for temperature automatically.
- **Brix hydrometers** float in a sample and read density directly; they need a deeper sample and a thermometer.
- **Inline density meters and process refractometers** give a continuous reading for blending control in evaporators, syrup rooms and beverage filling.

## Common mistakes

- **Treating Brix as grams per 100 mL.** 12 °Bx means 12 g of sugar per 100 g of solution, which is {sugar12:.1f} g/L, not 120 g/L.
- **Ignoring sample temperature.** An uncompensated refractometer used at 28 °C can read around {terr:.1f} °Bx low, which matters for harvest and blending decisions.
- **Reading a refractometer in fermenting wort or wine without correction.** Alcohol shifts the refractive index, so the raw value overstates the remaining sugar.
- **Diluting by volume.** Mixing litres of concentrate with litres of water using Brix values gives the wrong strength; balance the masses.
- **Using the light-liquid Baumé scale.** Sugar solutions are heavier than water, so they use the 145 scale, not 140 ÷ (130 + °Bé).
'''.replace(' − ', ' ' + MINUS + ' '),
     faq_add=[("How much water do I add to a concentrate to reach a target Brix?",
               f"Use a mass balance: final mass = concentrate mass × concentrate Brix ÷ target Brix, and the water is the difference. Bringing 100 kg of 65 °Bx concentrate to 11.5 °Bx needs {w115:.1f} kg of water for {mt115:.1f} kg of product."),
              ("Is Brix measured by mass or by volume?",
               f"By mass. 12 °Bx is 12 g of sucrose in 100 g of solution. Because the solution is denser than water, that equals {sugar12:.1f} g of sugar per litre, which is what the sugar content output shows.")],
     min_words=520)

# ---------------------------------------------------------------- Excess air
O2, CO2max, afr, mf = 3.0, 11.7, 17.2, 100.0
EA = O2 / (20.9 - O2)
lam = 1 + EA
ma0 = mf * afr
ma = ma0 * lam
assert abs(ma - 2008.27) < 0.1
cp, Tst, Ta, LHV = 1.005, 180.0, 25.0, 47.1  # kJ/kg K, C, C, MJ/kg
Qin = mf * LHV * 1000 / 3600  # kW
erow = ''
loss = {}
for o in (1, 2, 3, 4, 6, 8):
    ea = o / (20.9 - o)
    extra = ma0 * ea
    kw = extra * cp * (Tst - Ta) / 3600
    loss[o] = (extra, kw)
    erow += f"| {o}% | {ea * 100:.1f}% | {c(ma0 * (1 + ea))} kg/h | {c(extra)} kg/h | {kw:.1f} kW | {kw / Qin * 100:.2f}% |\n"
extra3, kw3 = loss[3]
# wet to dry O2
h2o = 0.17
o2wet = 2.5
o2dry = o2wet / (1 - h2o)

edit('chemistry/excess-air', date=U,
     intro="Burners need some air beyond the stoichiometric amount to burn fuel completely, but every extra kilogram of air is heated and lost up the stack. This excess air calculator converts the oxygen in dry flue gas into percent excess air and the air ratio λ, and estimates the flue gas CO₂ and combustion air flow.\n\nBoiler operators, combustion engineers and energy auditors use it to set burner trim, often from a [zirconia oxygen analyzer](https://www.instrumentationblog.in/zirconia-oxygen-analyzer-working-principle/), and to judge how much fuel the extra air wastes.",
     phrase="excess air calculator",
     before='## Practical notes',
     body_add=f'''## What the excess air costs

Excess air carries heat out of the stack without doing any work. For the default boiler (100 kg/h of natural gas, stoichiometric air {c(ma0)} kg/h) with a stack at {Tst:.0f} °C, combustion air at {Ta:.0f} °C, c<sub>p</sub> of air {cp} kJ/(kg·K) and a lower heating value of {LHV} MJ/kg, the fuel input is 100 × {LHV} ÷ 3.6 = **{c(Qin)} kW**. At 3% O₂:

- Extra air = {c(ma0)} × 0.1676 = **{c(extra3)} kg/h**
- Heat carried away by it = {c(extra3)} × {cp} × ({Tst:.0f} − {Ta:.0f}) ÷ 3,600 = **{kw3:.1f} kW**, about {kw3 / Qin * 100:.2f}% of the fuel input

| O₂ (dry) | Excess air | Actual air | Air above stoichiometric | Extra stack loss | Share of fuel input |
|---|---|---|---|---|---|
{erow}
Going from 8% to 2% O₂ on this boiler saves about {loss[8][1] - loss[2][1]:.0f} kW. The saving grows with stack temperature, so it is largest on boilers without an economiser.

## Wet and dry oxygen readings

A portable analyser cools the sample and removes water, so it reads on a dry basis. An in-situ zirconia probe measures the hot, wet gas. If the flue gas holds {h2o * 100:.0f}% water vapour by volume, a wet reading of {o2wet}% O₂ corresponds to {o2wet} ÷ (1 − {h2o}) = **{o2dry:.2f}% dry**. Enter the dry value here, or the excess air will be understated.

## Common mistakes

- **Entering a wet O₂ reading as dry.** On gas-fired plant this understates excess air by roughly a sixth.
- **Sampling downstream of an air leak.** Leaking inspection doors or expansion joints add air after the burner, so the analyser reports excess air the burner never had.
- **Cutting air without watching CO.** Below the optimum, unburnt CO rises steeply and wastes more fuel than the air saved; trim on O₂ and check CO together.
- **Using one O₂ setpoint at every firing rate.** Burners usually need more excess air at low fire, so the trim curve should vary with load.
- **Mixing up excess air and excess oxygen.** 3% O₂ is about 16.8% excess air, not 3%.
'''.replace(' − ', ' ' + MINUS + ' ').replace('(1 − ', '(1 ' + MINUS + ' '),
     faq_add=[("How do I convert a wet O₂ reading to a dry basis?",
               f"Divide by one minus the water vapour fraction of the flue gas: O₂ dry = O₂ wet ÷ (1 − H₂O). With {h2o * 100:.0f}% water vapour, typical of natural gas firing, a wet reading of {o2wet}% becomes {o2dry:.2f}% dry, or about {o2dry / (20.9 - o2dry) * 100:.1f}% excess air.".replace(' − ', ' ' + MINUS + ' ')),
              ("How much fuel does excess air waste?",
               f"It depends on the stack temperature. For a 100 kg/h natural gas boiler with a 180 °C stack, the air above stoichiometric at 3% O₂ carries away about {kw3:.1f} kW, or {kw3 / Qin * 100:.2f}% of the fuel input; at 8% O₂ the loss rises to {loss[8][1]:.1f} kW ({loss[8][1] / Qin * 100:.2f}%).")],
     min_words=520)

# ---------------------------------------------------------------- Gas density
def rho(P_kpa, T_c, M, Z=1.0):
    return P_kpa * 1000 * M / 1000 / (Z * R * (T_c + 273.15))


assert abs(rho(101.325, 20, 28.9647) - 1.2041) < 1e-4
# ISA altitude table
arow = ''
alt = {}
for h in (0, 500, 1000, 1500, 2000, 3000):
    P = 101.325 * (1 - 2.25577e-5 * h) ** 5.25588
    Tc = 15 - 0.0065 * h
    r = rho(P, Tc, 28.9647)
    alt[h] = r
    arow += f"| {c(h)} m | {P:.2f} kPa | {f'{Tc:.2f}'.replace('-', MINUS)} °C | {r:.4f} kg/m³ | {r / alt[0] * 100:.1f}% |\n"
# DP flow meter density correction: designed for air 7 bar(g) 20 C, running at 5 bar(g) 40 C
# atmospheric taken as 101.325 kPa: 7 bar(g) = 801.325 kPa abs
rd = rho(801.325, 20, 28.9647)
ra = rho(601.325, 40, 28.9647)
kq = math.sqrt(rd / ra)
km = math.sqrt(ra / rd)
# natural gas with Z
Mng, Png, Tng, Zng = 17.4, 5101.325, 15.0, 0.89
r_id = rho(Png, Tng, Mng)
r_re = rho(Png, Tng, Mng, Zng)

edit('chemistry/gas-density', date=U,
     intro="Gas density changes with pressure and temperature, so it has to be worked out at the actual operating conditions. This gas density calculator uses the ideal gas law with an optional compressibility factor Z to give the density from absolute pressure, temperature and molar mass, plus specific gravity, specific volume and molar volume.\n\nInstrument, process and HVAC engineers use it for compressor and vessel sizing, buoyancy checks and the [pressure and temperature compensation](https://www.instrumentationblog.in/temperature-and-pressure-compensation/) of gas flow meters.",
     phrase="gas density calculator",
     before='## Practical notes',
     body_add=f'''## Correcting a flow meter for density

A differential pressure flow meter on compressed air was sized for 7 bar(g) and 20 °C but runs at 5 bar(g) and 40 °C. With atmospheric pressure at 101.325 kPa:

- Design density = 801.325 × 28.9647 ÷ (8.314462618 × 293.15) = **{rd:.3f} kg/m³**
- Actual density = 601.325 × 28.9647 ÷ (8.314462618 × 313.15) = **{ra:.3f} kg/m³**
- Actual volume flow = indicated × √({rd:.3f} ÷ {ra:.3f}) = indicated × **{kq:.4f}**
- Actual mass flow = indicated × √({ra:.3f} ÷ {rd:.3f}) = indicated × **{km:.4f}**

Left uncorrected, the meter would report about {(1 / km - 1) * 100:.0f}% more mass flow than is really passing, which is why flow computers read pressure and temperature continuously.

## Real gas example with Z

Natural gas with M = {Mng} g/mol at 50 bar(g) ({Png / 1000:.3f} MPa absolute) and 15 °C has an ideal density of **{r_id:.2f} kg/m³**. With a compressibility factor of {Zng}, a typical value for a lean natural gas at these conditions, the real density is {r_id:.2f} ÷ {Zng} = **{r_re:.2f} kg/m³**, {(r_re / r_id - 1) * 100:.0f}% higher. Custody transfer metering uses Z from AGA-8 or ISO 12213 for this reason.

## Air density with altitude (standard atmosphere)

| Altitude | Pressure | Temperature | Air density | Share of sea level |
|---|---|---|---|---|
{arow}
Fans, engines and burners move a fixed volume, so at 2,000 m they handle about {(1 - alt[2000] / alt[0]) * 100:.0f}% less mass of air than at sea level.

## Common mistakes

- **Plugging in gauge pressure.** 6 bar(g) is 7.013 bar absolute; using 6 bar understates density by about 14%.
- **Using an air molar mass for a different gas.** Nitrogen purge, biogas and flue gas each need their own M; for mixtures, weight each component by mole fraction.
- **Assuming Z = 1 at pipeline pressure.** Above roughly 10 bar the ideal gas law can be several percent off for natural gas and much worse for CO₂.
- **Mixing standard and actual volumes.** A flow in Nm³/h already refers to 0 °C and 1 atm; multiplying it by the density at operating conditions double counts the correction.
- **Ignoring water vapour in wet gas.** Saturated biogas or humid air is lighter than the dry gas the molar mass describes.
''',
     faq_add=[("How do I correct a gas flow meter reading for density?",
               f"For a differential pressure meter, the actual volume flow is the indicated flow × √(design density ÷ actual density), and the mass flow is the indicated mass flow × √(actual density ÷ design density). Compressed air designed for 7 bar(g) and 20 °C but running at 5 bar(g) and 40 °C gives factors of {kq:.4f} and {km:.4f}."),
              ("Why is air less dense at high altitude?",
               f"Atmospheric pressure falls with height faster than temperature does, and density is proportional to absolute pressure over absolute temperature. In the standard atmosphere air density drops from {alt[0]:.4f} kg/m³ at sea level to {alt[2000]:.4f} kg/m³ at 2,000 m.")],
     min_words=520)

# ======================================================================= SECTION _expand_c5.py
"""Expand (2026-12-01), section c5: integrated-rate-law, daltons-law, molality, enthalpy-of-reaction, expected-value.
Every number is computed here from each page's default inputs and equations. Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-01'
M_ = chr(0x2212)


def sg(x, d):
    return f"{x:,.{d}f}".replace('-', M_)


# ---------------------------------------------------------------- Integrated rate law
A0, k = 0.5, 0.001
# times for conversion targets, first order with the default k
crow = ''
for X in (0.5, 0.75, 0.9, 0.95, 0.99, 0.999):
    t = math.log(1 / (1 - X)) / k
    crow += f"| {X * 100:g}% | {A0 * (1 - X):.4g} mol/L | {t:,.0f} s | {t / 60:.1f} min | {t / (math.log(2) / k):.2f} |\n"
t99 = math.log(100) / k
# finding the order from data: synthetic first-order run sampled every 5 min
drow = ''
pts = []
for tm in (0, 5, 10, 15, 20):
    a = A0 * math.exp(-k * tm * 60)
    pts.append((tm * 60, a))
    drow += f"| {tm} min | {a:.4f} | {math.log(a):.4f} | {1 / a:.3f} |\n".replace('-', M_)
# slopes between first and last point
s_lin = (pts[-1][1] - pts[0][1]) / (pts[-1][0] - pts[0][0])
s_ln = (math.log(pts[-1][1]) - math.log(pts[0][1])) / (pts[-1][0] - pts[0][0])
s_inv = (1 / pts[-1][1] - 1 / pts[0][1]) / (pts[-1][0] - pts[0][0])
assert abs(s_ln + k) < 1e-12
# first and second interval slopes of the 1/[A] and [A] plots to show curvature
inv_a = (1 / pts[1][1] - 1 / pts[0][1]) / 300
inv_b = (1 / pts[4][1] - 1 / pts[3][1]) / 300
# per minute constant mistake
k_min = 0.06
wrong = A0 * math.exp(-k_min * 600)
right = A0 * math.exp(-k_min / 60 * 600)

edit('chemistry/integrated-rate-law', date=U,
     intro=("The integrated rate law describes how a reactant's concentration falls with time: linearly for zero order, exponentially for first order and hyperbolically for second order. This integrated rate law calculator gives the remaining concentration, conversion, half-life and rate at any time, or solves for the time, rate constant or starting concentration.\n\n"
            "Chemistry students use it to check kinetics problems, and process and lab chemists use it to size batch times, plan sampling and estimate how long a reaction must run to reach a target conversion."),
     phrase='integrated rate law calculator',
     before='## Practical notes',
     body_add=f'''## Time to reach a target conversion

For the default first-order reaction (k = 0.001 s⁻¹, [A]₀ = 0.5 mol/L) the time to a given conversion is t = ln(1 ÷ (1 − X)) ÷ k, whatever the starting concentration:

| Conversion | [A] left | Time | In minutes | Half-lives |
|---|---|---|---|---|
{crow}
Going from 90% to 99% takes as long as going from 0 to 90%. This is why batch reactors are rarely run to full completion: the last few percent cost as much time as the first nine tenths.

## Finding the order from measured data

In the lab the rate constant is not given; you measure [A] at intervals (by titration, UV absorbance, conductivity or gas chromatography) and test which plot is straight. Sampling the default reaction every 5 minutes:

| Time | [A] (mol/L) | ln[A] | 1/[A] (L/mol) |
|---|---|---|---|
{drow}
The ln[A] column falls by exactly the same 0.3 every 5 minutes, so the reaction is first order, and the slope is {sg(s_ln, 4)} s⁻¹, giving k = 0.001 s⁻¹. The 1/[A] column is not straight: its slope rises from {inv_a * 1000:.2f} × 10⁻³ to {inv_b * 1000:.2f} × 10⁻³ L mol⁻¹ s⁻¹ between the first and last interval. Use at least five points spread over two or more half-lives, because over a short stretch all three plots look nearly straight.

## Common mistakes

- **Entering k per minute.** The field expects seconds. A first-order k of 0.06 min⁻¹ entered as 0.06 gives [A] = {wrong:.5f} mol/L after 10 min instead of the correct {right:.5f} mol/L. Divide per-minute constants by 60 and per-hour constants by 3,600.
- **Using the wrong order for the units of k.** If k is quoted in L mol⁻¹ s⁻¹ the reaction is second order; choosing first order with that number gives a meaningless answer.
- **Treating a second-order A + B reaction with unequal starting amounts** as 2A → products. The simple 1/[A] form only applies when [A]₀ = [B]₀; otherwise use the mixed second-order expression or a large excess of B (pseudo-first-order).
- **Assuming the half-life is constant for every order.** Only first order has a fixed half-life. A zero-order reaction is finished after two "half-lives", and a second-order one takes 1, 2, 4, 8 times as long for each successive halving.
- **Forgetting temperature.** A rate constant measured at 25 °C does not hold at 60 °C; correct it first.
''',
     faq_add=[('How long does a first order reaction take to reach 99% completion?',
               f't = ln(100) ÷ k = 4.605 ÷ k, which is 6.64 half-lives. With k = 0.001 s⁻¹ that is {t99:,.0f} s, or {t99 / 60:.1f} minutes, regardless of the starting concentration.'),
              ('Can a reaction order be a fraction?',
               'Yes. Orders are found by experiment and need not match the coefficients in the equation. Chain reactions and many catalytic reactions show orders such as 0.5 or 1.5; this calculator covers only the zero, first and second order cases.')])

# ---------------------------------------------------------------- Dalton's law
x = 21 / 100
pA = x * 1
# gas collected over water at 25 C
Patm, pw = 101.325, 3.17
pH2 = Patm - pw
xH2 = pH2 / Patm
# heliox by mass: 20 g O2 + 80 g He
mO2, mHe = 20.0, 80.0
nO2, nHe = mO2 / 31.998, mHe / 4.0026
xO2m = nO2 / (nO2 + nHe)
P_hx = 11.0
pO2_hx = xO2m * P_hx
# altitude example: oxygen at 3,000 m
p3000 = 70.1 * 0.2095
# mixture table: partial pressures of a 3-gas mix at 5 bar
mix = [('Methane', 60), ('Ethane', 25), ('Propane', 15)]
mrow = ''
for nm, pct in mix:
    mrow += f"| {nm} | {pct}% | {pct / 100:.2f} | {pct / 100 * 5:.2f} bar |\n"

edit('chemistry/daltons-law', date=U,
     intro=("Dalton's law says that each gas in a mixture exerts its own partial pressure, and the partial pressures add up to the total. This Dalton's law calculator gives the mole fraction and partial pressure of one gas from its moles or volume percent and the total pressure, plus the pressure of all the other gases.\n\n"
            "Divers use it to check oxygen limits, anaesthetists and respiratory therapists to set gas mixtures, and engineers and lab staff to turn analyser readings into the partial pressures that drive solubility and reaction."),
     phrase="Dalton's law calculator",
     before='## Practical notes',
     body_add=f'''## Gas collected over water

Hydrogen collected over water at 25 °C with a barometer reading of 101.325 kPa is mixed with water vapour at 3.17 kPa. Enter 101.325 kPa as the total pressure and solve for the dry gas:

- Partial pressure of hydrogen = 101.325 − 3.17 = **{pH2:.2f} kPa**
- Mole fraction of hydrogen in the collected gas = {pH2:.2f} ÷ 101.325 = **{xH2:.4f}**, so {(1 - xH2) * 100:.1f}% of the gas is water vapour

Use the dry partial pressure, not the barometer reading, in the ideal gas law to find the moles of hydrogen produced.

## Mixtures given by mass

Percentages by mass must be turned into moles first. A heliox blend of 20 g O₂ and 80 g He looks like 20% oxygen, but:

- n(O₂) = 20 ÷ 31.998 = {nO2:.4f} mol; n(He) = 80 ÷ 4.0026 = {nHe:.3f} mol
- Mole fraction of oxygen = {xO2m:.4f}, only **{xO2m * 100:.2f}%** by volume
- At 100 m (11 atm absolute) the oxygen partial pressure is {xO2m:.4f} × 11 = **{pO2_hx:.3f} atm**

Because helium is so light, a mass basis would overstate the oxygen eight times over.

## A fuel gas mixture at 5 bar

| Component | Volume % | Mole fraction | Partial pressure |
|---|---|---|---|
{mrow}
The three partial pressures add back to 5.00 bar. Partial pressure, not the total, decides when propane starts to condense in a cold line.

## Common mistakes

- **Using gauge pressure.** Dalton's law needs absolute pressure. A cylinder at 4 bar(g) is at about 5 bar absolute, so a 21% oxygen fraction gives 1.05 bar of oxygen, not 0.84 bar.
- **Treating mass percent as mole percent**, as the heliox example shows.
- **Ignoring water vapour** in humid or wet gas. Breathing gas in the lungs is saturated at 37 °C (6.3 kPa), which lowers the oxygen partial pressure below the dry-air value.
- **Applying it to gases that react.** Nitric oxide and oxygen, or ammonia and hydrogen chloride, combine on mixing, so the partial pressures before mixing do not add up afterwards.
- **Forgetting that the fraction stays the same with altitude.** Air at 3,000 m is still 20.95% oxygen; only the total pressure falls, giving about {p3000:.1f} kPa of oxygen instead of 21.2 kPa.
''',
     faq_add=[('How do you find the partial pressure of a gas collected over water?',
               f'Subtract the water vapour pressure at the water temperature from the barometric pressure. At 25 °C and 101.325 kPa the dry gas is at 101.325 − 3.17 = {pH2:.2f} kPa.'),
              ('How do I convert a mass percentage to a mole fraction for a gas mixture?',
               'Divide the mass of each gas by its molar mass to get moles, then divide each by the total moles. For 20 g O₂ and 80 g He the oxygen mole fraction is 0.0589, far below the 20% mass fraction.')])

# ---------------------------------------------------------------- Molality
ms, M, mw, i = 11.69, 58.44, 0.5, 2
n = ms / M
b = n / mw
# glucose for 0.25 mol/kg in 250 g water
g_mass = 0.25 * 0.25 * 180.16
# mass percent to molality for NaCl: b = w / (M (1 - w)) * 1000
wrow = ''
for w in (0.01, 0.02, 0.05, 0.10, 0.15, 0.20, 0.26):
    bb = w * 1000 / (M * (1 - w))
    wrow += f"| {w * 100:g}% | {w * 1000:.0f} g | {(1 - w):.2f} kg | {bb:.3f} mol/kg | {2 * 1.86 * bb:.2f} °C |\n"
b26 = 0.26 * 1000 / (M * 0.74)
# mistake: dividing by solution mass
b_wrong = n / (mw + ms / 1000)
# mistake: grams instead of kg
assert abs(b - 0.4001) < 1e-4

edit('chemistry/molality', date=U,
     intro=("Molality is the moles of solute per kilogram of solvent, so unlike molarity it does not change as a solution warms or cools. This molality calculator works out the moles and molality from the masses you weigh, gives the mass percent, and estimates the freezing point drop and boiling point rise of a water solution.\n\n"
            "Students use it for colligative property problems, and lab and process chemists use it to prepare standards by weight and to predict how far a brine or coolant will lower the freezing point."),
     phrase='molality calculator',
     before='## Practical notes',
     body_add=f'''## Making a solution of a target molality

Molal solutions are made on a balance alone, which is why they are preferred for accurate physical chemistry work. To make 0.25 mol/kg glucose in 250 g of water:

- Moles needed = 0.25 mol/kg × 0.250 kg = 0.0625 mol
- Mass of glucose = 0.0625 × 180.16 = **{g_mass:.2f} g**

Weigh the water into a beaker (not a volumetric flask), add the solute and stir. Unlike a molar solution, there is no need to make up to a mark, so temperature during preparation does not matter.

## Sodium chloride: mass percent to molality

Per kilogram of solution, b = w × 1000 ÷ (M × (1 − w)):

| NaCl mass % | NaCl per kg of solution | Water | Molality | Ideal freezing drop |
|---|---|---|---|---|
{wrow}
A saturated brine (about 26% at room temperature) is {b26:.2f} mol/kg. The ideal freezing drop in the last rows is too large because the dilute formula fails; real brine bottoms out at about −21 °C.

## Common mistakes

- **Dividing by the mass of solution.** For the default example, 0.2000 mol ÷ 0.51169 kg gives {b_wrong:.4f} mol/kg instead of 0.4001 mol/kg. Only the solvent counts.
- **Entering the solvent in grams in a kg field.** 500 entered as kilograms gives a molality 1,000 times too small. Use the unit selector.
- **Using a hydrate's anhydrous molar mass.** CaCl₂·2H₂O is 147.01 g/mol, not 110.98, and its water of crystallisation adds to the solvent mass.
- **Assuming i is exact.** The ideal factor of 2 for NaCl overstates the freezing drop by 5 to 10% in real solutions.
- **Using K_f of water for another solvent.** Each solvent has its own constant; see the table above.
''',
     faq_add=[('How much solute do I need for a given molality?',
               f'Multiply the molality by the kilograms of solvent and by the molar mass. For 0.25 mol/kg glucose in 0.25 kg of water: 0.25 × 0.25 × 180.16 = {g_mass:.2f} g.'),
              ('What is the molality of saturated salt water?',
               f'Saturated sodium chloride brine is about 26% NaCl by mass at room temperature, which is 260 ÷ 58.44 ÷ 0.74 = {b26:.2f} mol/kg.')])

# ---------------------------------------------------------------- Enthalpy of reaction
Hf = {'CO2': -393.5, 'H2Ol': -285.8, 'H2Og': -241.8, 'CH4': -74.8, 'C3H8': -103.8, 'C2H5OH': -277.6}
dH = (Hf['CO2'] + 2 * Hf['H2Ol']) - Hf['CH4']
assert abs(dH + 890.3) < 1e-9
dHl = (Hf['CO2'] + 2 * Hf['H2Og']) - Hf['CH4']
fuels = [
    ('Methane', 16.04, dH, dHl),
    ('Propane', 44.10, 3 * Hf['CO2'] + 4 * Hf['H2Ol'] - Hf['C3H8'], 3 * Hf['CO2'] + 4 * Hf['H2Og'] - Hf['C3H8']),
    ('Ethanol', 46.07, 2 * Hf['CO2'] + 3 * Hf['H2Ol'] - Hf['C2H5OH'], 2 * Hf['CO2'] + 3 * Hf['H2Og'] - Hf['C2H5OH']),
    ('Hydrogen', 2.016, Hf['H2Ol'], Hf['H2Og']),
]
frow = ''
for nm, mm, hh, hl in fuels:
    frow += f"| {nm} | {sg(hh, 1)} kJ/mol | {sg(hl, 1)} kJ/mol | {-hh / mm:.1f} MJ/kg | {-hl / mm:.1f} MJ/kg | {hl / hh * 100:.1f}% |\n"
# heat from burning 1 kg of methane, and gas needed to heat water
q1kg = dH * 1000 / 16.04
q_water = 100 * 4.186 * 60  # kJ to heat 100 L water by 60 K
m_ch4 = q_water / (-dHl / 16.04)  # g, using LHV, 100% efficient

edit('chemistry/enthalpy-of-reaction', date=U,
     intro=("By Hess's law, the heat of a reaction equals the total enthalpy of formation of the products minus that of the reactants. This enthalpy of reaction calculator takes up to two reactants and two products with their coefficients and ΔHf° values and gives ΔH°rxn, whether it is exothermic or endothermic, and the heat per mole and per gram.\n\n"
            "Students use it for thermochemistry problems, and engineers use it for fuel heating values, reactor heat balances and estimating the cooling or heating a process needs."),
     phrase='enthalpy of reaction calculator',
     before='## Practical notes',
     body_add=f'''## Heat for a real quantity

The default methane reaction releases 890.3 kJ per mole, so burning 1 kg of methane (1000 ÷ 16.04 = {1000 / 16.04:.2f} mol) releases {sg(q1kg / 1000, 1)} MJ, with the water condensed.

In a water heater the water leaves as vapour, so the useful figure is the lower value. Heating 100 L of water by 60 °C needs 100 × 4.186 × 60 = {q_water:,.0f} kJ, which at the lower heating value of methane means at least **{m_ch4:.0f} g** of gas before any burner losses. Enter the vapour value −241.8 kJ/mol for product 2 to get the lower value directly.

## Higher and lower heating values

| Fuel | ΔH, liquid water | ΔH, water vapour | HHV | LHV | LHV ÷ HHV |
|---|---|---|---|---|---|
{frow}
Per mole of fuel, calculated from the formation enthalpies on this page. Hydrogen has the largest gap because water is its only product.

## Where these numbers are used

Boiler and furnace efficiency calculations need the fuel heating value; European practice quotes efficiency on the lower value and North American practice on the higher one, so the same boiler can be listed at 90% or 81%. Reactor designers use ΔH°rxn to size cooling jackets: the heat removal duty is ΔH times the molar reaction rate. Safety studies use it to estimate the adiabatic temperature rise if cooling fails.

## Common mistakes

- **Unbalanced equation.** Coefficients must come from the balanced equation; leaving out the 2 on water changes the methane result from −890.3 to {sg((Hf['CO2'] + Hf['H2Ol']) - Hf['CH4'], 1)} kJ.
- **Wrong sign convention.** Products minus reactants, never the other way round; swapping them turns an exothermic reaction endothermic.
- **Mixing up water states.** Liquid and vapour differ by 44 kJ/mol, which is the whole HHV to LHV gap.
- **Forgetting the coefficient when scaling.** For 2 H₂ + O₂ → 2 H₂O, −571.6 kJ is for 2 mol of hydrogen; per mole it is −285.8 kJ.
- **Giving elements a non-zero value.** O₂, N₂ and H₂ in their standard states are 0, but O₃, atomic H and diamond are not.
''',
     faq_add=[('What is the difference between the higher and lower heating value of a fuel?',
               f'The higher heating value assumes the water formed is condensed to liquid; the lower value leaves it as vapour. For methane they are {sg(dH, 1)} and {sg(dHl, 1)} kJ/mol, or {-dH / 16.04:.1f} and {-dHl / 16.04:.1f} MJ/kg.')])

# ---------------------------------------------------------------- Expected value
xs = [100, 20, 0, -10]
ps = [0.05, 0.15, 0.50, 0.30]
E = sum(a * p for a, p in zip(xs, ps))
V = sum(a * a * p for a, p in zip(xs, ps)) - E ** 2
sd = math.sqrt(V)
assert abs(E - 5) < 1e-9 and abs(V - 565) < 1e-9
prow = ''
for N in (1, 10, 100, 1000):
    m, s = N * E, math.sqrt(N) * sd
    prow += f"| {N:,} | {m:,.0f} | {s:,.1f} | {sg(m - 2 * s, 0)} to {sg(m + 2 * s, 0)} |\n"
# games table
die = 3.5
two = 7.0
am = (35 - 37) / 38
eu = (35 - 36) / 37
coin = 0.0
# warranty example
w_cost, p_fail, repair = 60, 0.10, 400
ew = p_fail * repair

edit('statistics/expected-value', date=U,
     intro=("The expected value is the long-run average result of a random event, with each outcome weighted by its probability. This expected value calculator takes up to four outcomes and their probabilities and returns E(X), the variance and the standard deviation, and checks that the probabilities add up to 100%.\n\n"
            "Students use it for probability homework, and analysts, gamblers and managers use it to compare bets, insurance, warranties and projects on their average payoff and their risk."),
     phrase='expected value calculator',
     replace=[('## Example\n', '## Worked example\n'),
              ('## Notes\n', '## Practical notes\n')],
     body_add=f'''## Repeating the game many times

The expected value is a long-run average, and the spread of the total grows more slowly than the total. For n independent plays the total has mean n × E and standard deviation √n × σ:

| Plays | Expected total | Standard deviation | Rough 95% range |
|---|---|---|---|
{prow}
After one play the result is almost a coin toss between a loss and a gain; after 1,000 plays a total below zero is very unlikely. This is how a casino with a small edge earns steadily while individual players win or lose.

## Expected value of common games

| Game or bet (stake 1) | E(X) per play |
|---|---|
| Fair six-sided die (score) | {die} |
| Sum of two dice | {two:.0f} |
| Fair coin, win 1 or lose 1 | {coin:.0f} |
| Roulette, single number, European (pays 35 to 1) | {sg(eu, 4)} |
| Roulette, single number, American (pays 35 to 1) | {sg(am, 4)} |

A European wheel returns {(1 + eu) * 100:.1f}% of stakes and an American one {(1 + am) * 100:.1f}%, because the extra green 00 pocket adds a losing outcome.

## Using it for a decision

An extended warranty costs {w_cost} and covers a {repair} repair that has a {p_fail * 100:.0f}% chance of being needed. Without the warranty the expected repair cost is {p_fail:.2f} × {repair} = **{ew:.0f}**, less than the {w_cost} price, so on average the warranty loses {w_cost - ew:.0f}. It can still be worth buying if a {repair} bill would be hard to pay at once: expected value measures the average, and the standard deviation measures how much a single outcome can hurt.

Businesses use the same arithmetic for project choices (probability of each sales scenario times its profit), quality costs (defect rate times the cost per failure) and insurance pricing, where the premium is the expected claim plus costs and margin.

## Common mistakes

- **Probabilities that do not total 100%.** Check the last output; if it shows 95%, an outcome is missing and E(X) is wrong.
- **Mixing gross payouts and net gains.** If a ticket costs 10 and pays 100, the win outcome is +90 and the loss is −10. Either subtract the stake from every outcome or subtract it once from E(X), never both.
- **Reading E(X) as the most likely result.** In the default game the most likely result is 0 (50%), and 5 is not a possible outcome at all.
- **Ignoring the spread.** Two bets with the same E(X) can carry very different risk; compare the standard deviations too.
- **Using it for events that are not independent repeats.** A one-off decision only gets the average if the bet can be spread over many similar cases.
''',
     faq_add=[('Should I include the cost of a ticket in the outcomes?',
               'Yes, if you want the net expected gain. Enter each outcome as the amount won minus the stake, and the losing outcome as minus the stake. A ticket costing 10 that pays 100 has outcomes +90 and −10.'),
              ('How does the spread change if I play many times?',
               f'The expected total grows in proportion to the number of plays, but its standard deviation grows only with the square root. For the default game, 100 plays give an expected total of 500 with a standard deviation of {math.sqrt(100) * sd:.1f}.')])

print('c5 done')

# ======================================================================= SECTION _expand_c6.py
"""Expand (2026-12-01), section c6: six-sigma, uniform-distribution, hypergeometric-distribution, process-capability, odds-probability.
Every number is computed here from each page's default inputs and equations. Run once on the original files."""
import sys, os, math
from statistics import NormalDist
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-01'
MINUS = chr(0x2212)
Z = NormalDist()


def c(x, d=0):
    return f"{x:,.{d}f}"


def sigma_from_dpmo(d):
    return Z.inv_cdf(1 - d / 1e6) + 1.5


# ---------------------------------------------------------------- Six sigma
D, Un, O = 27, 1500, 5
dpmo = D / (Un * O) * 1e6
assert abs(dpmo - 3600) < 1e-9
s0 = sigma_from_dpmo(dpmo)
assert abs(s0 - 4.19) < 0.005
# effect of the opportunity definition on the same 27 defects
orow = ''
for o in (1, 2, 5, 10, 20):
    d = D / (Un * o) * 1e6
    orow += f"| {o} | {c(Un * o)} | {c(d, 1)} | {sigma_from_dpmo(d):.2f}σ |\n"
s1 = sigma_from_dpmo(D / Un * 1e6)
s20 = sigma_from_dpmo(D / (Un * 20) * 1e6)
# rolled throughput yield of a four step line
steps = [('Cutting', 0.995), ('Welding', 0.982), ('Painting', 0.990), ('Assembly', 0.975)]
rty = 1.0
rrow = ''
for nm, y in steps:
    rty *= y
    rrow += f"| {nm} | {y * 100:.1f}% | {rty * 100:.2f}% |\n"
lost = (1 - rty) * 1000
# units needed to see a 3.4 DPMO process produce one defect at 5 opportunities
units_34 = 1e6 / 3.4 / 5

edit('statistics/six-sigma', date=U,
     intro=("This six sigma calculator turns a defect count into defects per unit, defects per million opportunities (DPMO), "
            "yield and a process sigma level, using the standard 1.5σ long-term shift. A 6σ process produces only 3.4 defects per million opportunities.\n\n"
            "Quality engineers, Black Belts and production supervisors use it to report where a line stands today, "
            "compare processes measured in different ways and show the gain after an improvement project."),
     phrase='six sigma calculator',
     body_add=f'''## How the opportunity count changes the answer

The same 27 defects in 1,500 units give very different sigma levels depending on how many opportunities you declare per unit:

| Opportunities per unit | Total opportunities | DPMO | Sigma level |
|---|---|---|---|
{orow}
Counting every unit as one opportunity gives {s1:.2f}σ; declaring 20 opportunities pushes the same results to {s20:.2f}σ. Nothing about the product changed. Fix the opportunity list in writing (for example "each of 5 critical dimensions") before the first measurement, and keep it fixed when you compare before and after.

## Rolled throughput yield across several steps

A line is only as good as the product of its step yields. Rolled throughput yield (RTY) is the chance a unit passes every step first time without rework:

| Step | First pass yield | Cumulative RTY |
|---|---|---|
{rrow}
Each step looks respectable on its own, yet only {rty * 100:.2f}% of units pass all four untouched, so about {lost:.0f} of every 1,000 units need rework or scrap somewhere. Attack the lowest yield step first, here assembly.

## Collecting the data

Count defects from inspection records, not from customer complaints alone, and include defects that were reworked. Use a sample large enough to see defects at the level you claim: a true 6σ process with 5 opportunities per unit produces one defect in about {c(units_34)} units, so a few hundred clean units prove very little.

## Common mistakes

- Counting defective units instead of defects. A unit with three defects counts three times in DPMO but once in a defective rate.
- Adding easy opportunities nobody checks, which inflates the denominator and the sigma level.
- Mixing short-term and long-term sigma. A sigma level quoted with the 1.5σ shift is not the same number as Cpk × 3.
- Reporting a sigma level from a sample with zero defects. Zero found does not mean 3.4 DPMO; it means the sample was too small to tell.
- Comparing sigma levels of processes whose opportunities were defined differently.
'''.replace('−', MINUS),
     faq_add=[('What is rolled throughput yield?',
               f'The probability that a unit passes every process step first time, found by multiplying the first pass yields. Four steps at 99.5%, 98.2%, 99.0% and 97.5% give an RTY of {rty * 100:.2f}%, even though no single step is below 97.5%.'),
              ('How many units must I inspect to claim a high sigma level?',
               f'Enough to expect several defects at the claimed rate. At 3.4 DPMO with 5 opportunities per unit, one defect is expected every {c(units_34)} units, so a claim of 6σ needs inspection data in the hundreds of thousands of units or a capability study on measured data instead.')],
     min_words=520)

# ---------------------------------------------------------------- Uniform distribution
a, b, x1, x2 = 2, 10, 4, 7
P = (x2 - x1) / (b - a)
assert abs(P - 0.375) < 1e-12
sd = (b - a) / math.sqrt(12)
# percentiles
prow = ''
for q in (0.05, 0.25, 0.5, 0.75, 0.95):
    prow += f"| {q * 100:.0f}% | {a + q * (b - a):.2f} min |\n"
# rectangular uncertainty: thermometer tolerance +/- 0.5 C
hw = 0.5
u_rect = hw / math.sqrt(3)
# ADC quantisation: 12 bit over 10 V
lsb = 10 / 2 ** 12
u_q = lsb / math.sqrt(12)
trow = ''
for nm, half in (('Resistor ±1% on 10 kΩ', 100.0), ('Gauge block ±0.5 µm', 0.5), ('Thermometer ±0.5 °C', 0.5), ('Digital display, last digit 0.1', 0.05)):
    unit = {'Resistor ±1% on 10 kΩ': 'Ω', 'Gauge block ±0.5 µm': 'µm', 'Thermometer ±0.5 °C': '°C', 'Digital display, last digit 0.1': 'units'}[nm]
    trow += f"| {nm} | ±{half:g} {unit} | {half / math.sqrt(3):.4g} {unit} |\n"
# probability at least 5 min wait (both inside)
p_ge5 = (b - 5) / (b - a)

edit('statistics/uniform-distribution', date=U,
     intro=("This uniform distribution calculator finds the probability that a continuous uniform variable lands between two values, "
            "plus its density, mean, variance and standard deviation. Every value between the minimum a and maximum b is equally likely, so a probability is just a length ratio.\n\n"
            "Students use it for probability homework, while metrologists and engineers use it to model tolerances, rounding and quantisation error when only the limits of a quantity are known."),
     phrase='uniform distribution calculator',
     body_add=f'''## Percentiles of the default distribution

Because the cumulative probability rises in a straight line, the value at percentile q is simply x = a + q (b − a). For the bus that arrives between 2 and 10 minutes:

| Percentile | Waiting time |
|---|---|
{prow}
There is a 95% chance you wait no more than {a + 0.95 * (b - a):.1f} minutes, and P(wait ≥ 5 min) = (10 − 5) ÷ 8 = {p_ge5 * 100:.1f}%.

## Uniform distributions in measurement uncertainty

When a datasheet gives only a tolerance ±h and nothing about its shape, the GUM treats the error as rectangular, with every value inside the band equally likely. Its standard uncertainty is the standard deviation of that uniform distribution, (2h) ÷ √12 = h ÷ √3:

| Source | Stated limit | Standard uncertainty |
|---|---|---|
{trow}
Quantisation in an analog to digital converter is the same idea. A 12 bit converter on a 10 V range has a step of {lsb * 1000:.4f} mV; the rounding error is uniform over one step, so its standard deviation is {lsb * 1000:.4f} ÷ √12 = **{u_q * 1000:.4f} mV**. These values feed straight into the [measurement uncertainty calculator](/statistics/measurement-uncertainty/).

## Common mistakes

- Using x₂ − x₁ without clipping the interval to [a, b]. P(0 ≤ X ≤ 4) with a = 2 is 2 ÷ 8, not 4 ÷ 8.
- Reading the density 0.125 as a probability. For a continuous variable P(X = 5 exactly) is zero; only intervals carry probability.
- Dividing a tolerance half-width by √12 instead of √3. √12 applies to the full width (b − a).
- Treating a discrete uniform case, such as a die, with the continuous variance formula; a die uses (n² − 1) ÷ 12 = 35 ÷ 12, not 25 ÷ 12.
- Assuming a measured quantity is uniform when its readings bunch near the centre; a triangular or normal model then fits better.
'''.replace('−', MINUS),
     faq_add=[('How do I find the value at a given percentile of a uniform distribution?',
               f'Use x = a + q (b − a). With a = 2 and b = 10, the median is 6, the 25th percentile is 4 and the 95th percentile is {a + 0.95 * (b - a):.1f}.'),
              ('Why is the uncertainty of a ±h tolerance h divided by √3?',
               f'A rectangular distribution of width 2h has standard deviation 2h ÷ √12, which simplifies to h ÷ √3. A thermometer specified to ±0.5 °C therefore contributes a standard uncertainty of {u_rect:.3f} °C.')],
     min_words=520)

# ---------------------------------------------------------------- Hypergeometric
C = math.comb
N, K, n, k = 52, 4, 5, 1
P = C(K, k) * C(N - K, n - k) / C(N, n)
assert abs(P - 0.29947) < 1e-5
# acceptance sampling: lot 500 with 10 defectives
Nl, Kl = 500, 10
srow = ''
pd = {}
for ns in (10, 20, 50, 80, 125):
    p0 = C(Nl - Kl, ns) / C(Nl, ns)
    pb0 = (1 - Kl / Nl) ** ns
    pd[ns] = 1 - p0
    srow += f"| {ns} | {p0 * 100:.2f}% | {(1 - p0) * 100:.2f}% | {(1 - pb0) * 100:.2f}% |\n"
need = next(ns for ns in range(1, Nl) if 1 - C(Nl - Kl, ns) / C(Nl, ns) >= 0.95)
# accept on c=1 with n=50
pa1 = sum(C(Kl, j) * C(Nl - Kl, 50 - j) for j in (0, 1)) / C(Nl, 50)
# small lot where binomial fails: N=20, K=4, n=10, P(X=0)
ph = C(16, 10) / C(20, 10)
pbin = (16 / 20) ** 10

edit('statistics/hypergeometric-distribution', date=U,
     intro=("This hypergeometric distribution calculator gives the probability of exactly k successes in n draws taken without replacement, "
            "the chance of at least one success and the expected count. Each draw changes the odds for the next, which is why the binomial model no longer fits.\n\n"
            "Card players, lottery analysts and quality inspectors use it, the last group to judge how likely a lot sample is to catch defective parts before shipping."),
     phrase='hypergeometric distribution calculator',
     body_add=f'''## Worked example: inspecting a production lot

A lot of 500 parts contains 10 defectives (2%). How likely is a random sample to contain at least one of them? With N = 500, K = 10 and k = 0, the calculator gives P(X = 0); the chance of catching a defect is 1 − P(X = 0):

| Sample size n | P(no defective found) | P(at least one) | Binomial estimate |
|---|---|---|---|
{srow}
A sample of 50 finds at least one defective only {pd[50] * 100:.1f}% of the time, and you need **{need} parts** to reach 95%. The binomial column, which assumes replacement, always understates detection slightly because each good part removed raises the share of defectives left.

## When the population is small

The gap from the binomial grows as the sample becomes a large share of the population. Drawing 10 of 20 items with 4 defectives, the hypergeometric chance of seeing none is {ph * 100:.2f}%, while the binomial with p = 0.2 gives {pbin * 100:.2f}%, about {pbin / ph:.1f} times too high.

## Using it for an acceptance plan

A plan "inspect 50, accept the lot if at most 1 is defective" is evaluated by summing P(X = 0) and P(X = 1). For the lot above that probability of acceptance is **{pa1 * 100:.1f}%**, so a 2% defective lot would usually pass. Repeating the sum for several values of K draws the plan's operating characteristic curve.

## Common mistakes

- Using the binomial for small lots or large samples. Above about 5% of the population sampled, the binomial misstates the risk.
- Swapping K and n. K is the number of successes in the whole population; n is how many you draw.
- Asking for k larger than K or n, or n − k larger than N − K; such outcomes are impossible and return zero.
- Adding P(X = k) for "at least k" without including every higher k up to min(n, K).
- Sampling the top layer of a box. The formula assumes every set of n items is equally likely to be chosen.
'''.replace('−', MINUS),
     faq_add=[('How large a sample do I need to detect a defective in a lot?',
               f'Increase n until 1 − C(N − K, n) ÷ C(N, n) reaches the confidence you want. For a lot of 500 with 10 defectives, {need} parts give at least a 95% chance of finding one or more.'),
              ('What is the probability of accepting a lot with a c = 1 sampling plan?',
               f'Add P(X = 0) and P(X = 1). Inspecting 50 parts from a lot of 500 containing 10 defectives, the lot is accepted {pa1 * 100:.1f}% of the time.')],
     min_words=520)

# ---------------------------------------------------------------- Process capability
USL, LSL, mu, s = 10.05, 9.95, 10.01, 0.012


def cap(m, sg):
    cpu = (USL - m) / (3 * sg)
    cpl = (m - LSL) / (3 * sg)
    ppm = (Z.cdf(-3 * cpu) + Z.cdf(-3 * cpl)) * 1e6
    return min(cpu, cpl), ppm


ck, pp = cap(mu, s)
assert abs(ck - 1.111) < 0.001 and abs(pp - 429.3) < 0.1
mrow = ''
for m in (10.00, 10.005, 10.01, 10.015, 10.02, 10.03):
    k_, p_ = cap(m, s)
    mrow += f"| {m:.3f} mm | {k_:.3f} | {c(p_, 1)} |\n"
# sigma needed for Cpk 1.33 at current mean
s_need = (USL - mu) / (3 * 1.33)
# R-bar/d2 example: subgroups of 5, Rbar = 0.028 mm, d2 = 2.326
rbar, d2 = 0.028, 2.326
s_within = rbar / d2
ck_w, pp_w = cap(mu, s_within)

edit('statistics/process-capability', date=U,
     intro=("This process capability calculator compares the spread of a process with its tolerance and returns Cp, Cpu, Cpl, Cpk and the expected parts per million outside the specification limits, "
            "assuming the measurements follow a normal distribution.\n\n"
            "Quality and manufacturing engineers use it in PPAP submissions, supplier audits and machine acceptance to show whether a stable process can meet a drawing tolerance, and whether centring or reducing variation will help more."),
     phrase='process capability calculator',
     body_add=f'''## Effect of the mean position (σ = 0.012 mm)

Keeping the default limits and standard deviation, moving the mean shows how quickly Cpk and the reject rate change:

| Process mean | Cpk | Out of spec (ppm) |
|---|---|---|
{mrow}
Cp stays at 1.389 in every row because the spread has not changed. A further drift of 0.01 mm toward the upper limit, from 10.01 to 10.02 mm, cuts Cpk by a quarter and multiplies the reject rate about {cap(10.02, s)[1] / pp:.0f} times, which is why tool wear compensation matters on turned parts.

## Getting σ from control chart data

Cp and Cpk use the within-subgroup standard deviation. From an X̄ and R chart with subgroups of 5, divide the average range by the constant d₂ = 2.326. With R̄ = 0.028 mm, σ = 0.028 ÷ 2.326 = **{s_within:.4f} mm**, which with the default mean gives Cpk = {ck_w:.3f} and {c(pp_w, 1)} ppm. To reach Cpk 1.33 without moving the mean, σ must fall to (10.05 − 10.01) ÷ (3 × 1.33) = **{s_need:.4f} mm**.

## Common mistakes

- Calculating Cpk from an unstable process. Points outside control limits mean the next batch may look nothing like the data.
- Using the overall standard deviation and calling the result Cpk; that is Ppk, and it is usually lower.
- Quoting capability for a one-sided tolerance with Cp. With only a maximum, such as runout, report Cpu alone.
- Measuring with a gauge whose repeatability is a large share of the tolerance. Gauge variation inflates σ and lowers Cpk; check the gauge R&R first.
- Trusting the ppm figure for skewed data. A flatness or roundness characteristic bounded at zero is not normal.
'''.replace('−', MINUS),
     faq_add=[('How do I calculate σ for Cpk from an X-bar and R chart?',
               f'Divide the average subgroup range by d₂ for your subgroup size (2.326 for n = 5). An R̄ of 0.028 mm gives σ = {s_within:.4f} mm.'),
              ('Should I centre the process or reduce variation first?',
               f'Compare Cp with Cpk. In the default case Cp is 1.389 but Cpk is {ck:.3f}, so centring at 10.00 mm alone raises Cpk to 1.389. Reducing variation is needed only when Cp itself is below target.')],
     min_words=520)

# ---------------------------------------------------------------- Odds and probability
w, l = 1, 4
p = w / (w + l)
dec = 1 / p
assert abs(p - 0.2) < 1e-12 and abs(dec - 5) < 1e-12
# a three way football market, decimal odds
mk = [('Home win', 2.10), ('Draw', 3.40), ('Away win', 3.60)]
imp = [1 / o for _, o in mk]
book = sum(imp)
krow = ''
for (nm, o), q in zip(mk, imp):
    fair = q / book
    krow += f"| {nm} | {o:.2f} | {q * 100:.2f}% | {fair * 100:.2f}% | {1 / fair:.2f} |\n"
# expected value of a 100 stake at decimal 5.0 if true chance 22%
ev = 0.22 * (5.0 * 100 - 100) - 0.78 * 100
odds_fav_04 = 0.4 / 0.6

edit('statistics/odds-probability', date=U,
     intro=("This odds to probability converter turns odds in favour, written as for:against, into a percentage chance and bookmaker decimal odds, "
            "and works the other way when you enter a probability. Odds of 1:4 mean one success for every four failures, a 20% chance.\n\n"
            "Bettors use it to compare a price with their own estimate, and students and researchers use it to read odds and odds ratios reported in medical and social studies."),
     phrase='odds to probability converter',
     before='## Examples',
     body_add=f'''## Worked example

The default odds of 1:4 in favour mean one success for every four failures, five outcomes in all:

- Probability = 1 ÷ (1 + 4) = **{p * 100:.0f}%**
- Decimal odds = 1 ÷ 0.20 = **{dec:.2f}**, so a winning 100 stake returns 500 including the stake
- The same chance written as fractional odds against is 4/1

If you believe the true chance is 22% rather than 20%, the expected value of a 100 stake at 5.00 is 0.22 × 400 − 0.78 × 100 = **{ev:+.0f}**, a small positive edge.
''',
     replace=[('a 20% implied chance.', 'a 20% implied chance.' + f'''

## Removing the bookmaker's margin

To find fair probabilities, divide each implied probability by their total. A football match priced 2.10, 3.40 and 3.60:

| Outcome | Decimal odds | Implied | Fair | Fair odds |
|---|---|---|---|---|
{krow}
The implied probabilities add to {book * 100:.2f}%, a margin of {(book - 1) * 100:.2f}%. Proportional scaling is the simplest method; it spreads the margin evenly, while bookmakers often load more of it on the longer prices.

## Common mistakes

- Reading odds against as odds in favour. 4/1 against is a 20% chance; 4:1 in favour is 80%.
- Treating odds as a probability. Odds of 1:4 are 0.25, but the probability is 0.20; the two only converge for rare events.
- Comparing a decimal price with your own probability without removing the margin first.
- Quoting an odds ratio from a study as if it were a relative risk. When the outcome is common, an odds ratio of 2 can mean a much smaller increase in risk.
- Converting negative American odds with the positive formula; −150 is 60%, not 40%.
'''.replace('−', MINUS))],
     faq_add=[('How do I remove the bookmaker margin to get fair odds?',
               f'Convert each price to an implied probability (1 ÷ decimal odds), add them, and divide each by the total. For prices of 2.10, 3.40 and 3.60 the implied probabilities sum to {book * 100:.2f}%, and the home win falls from {imp[0] * 100:.2f}% to a fair {imp[0] / book * 100:.2f}%.'),
              ('What odds correspond to a 40% probability?',
               f'Odds in favour are p ÷ (1 − p) = 0.4 ÷ 0.6 = {odds_fav_04:.3f}, which is 2:3 in favour or 3/2 against, and the decimal odds are 2.50.')],
     min_words=520)

import inplace
print({cid: inplace.body_words(cid) for cid in inplace.DONE})
