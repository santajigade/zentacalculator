"""Improve pass (2026-11-30): chemistry/cell-potential, chemistry/henderson-hasselbalch and chemistry/henrys-law
(thin chemistry pages from the backlog, not touched by an earlier improve or expand script).
Formulas and FAQ facts re-checked; keyword-first titles, 120-160 char descriptions, two-paragraph intros with the
"<topic> calculator" phrase, second worked examples, reference tables computed here, practical notes,
common mistakes and new FAQs. The existing worked examples already match the calculators' default inputs.
Slug, category, variables, equations, related and published are unchanged (asserted by inplace.edit).
Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit, drop_backlog, body_words
U = '2026-11-30'
MINUS = chr(0x2212)
R = 8.314462618
F = 96485.33212
LN10 = math.log(10)


def m_(x, d=2):
    s = f"{x:,.{d}f}"
    return s.replace('-', MINUS)


def sci(x, d=3):
    a, b = f"{x:.{d-1}e}".split('e')
    return f"{a} × 10<sup>{int(b)}</sup>".replace('-', MINUS)


# ======================================================================= Cell potential
# default check: Daniell cell
E0 = 0.34 - (-0.76)
dG0 = -2 * F * E0 / 1000
lK0 = 2 * F * E0 / (R * 298.15 * LN10)
assert abs(E0 - 1.10) < 1e-9 and abs(dG0 + 212.27) < 0.01 and abs(lK0 - 37.19) < 0.01

# second example: aluminium / copper, n = 6
Ea2 = 0.34 - (-1.66)
n2 = 6
dG2 = -n2 * F * Ea2 / 1000
lK2 = n2 * F * Ea2 / (R * 298.15 * LN10)

# Nernst correction for the Daniell cell at 25 C: E = E0 - (RT/nF) ln Q, Q = [Zn2+]/[Cu2+]
slope = R * 298.15 / (2 * F) * LN10
nrows = ''
for zn, cu in ((0.001, 1.0), (0.1, 1.0), (1.0, 1.0), (1.0, 0.1), (1.0, 0.01), (1.0, 0.0001)):
    Q = zn / cu
    E = E0 - slope * math.log10(Q)
    nrows += f"| {zn:g} M | {cu:g} M | {Q:g} | {E:.3f} V |\n"
E_low = E0 - slope * math.log10(1 / 0.0001)

# temperature effect on log K for the Daniell cell (E0 held at 1.10 V)
trows = ''
for tc in (0, 25, 50, 75, 100):
    T = tc + 273.15
    lk = 2 * F * E0 / (R * T * LN10)
    trows += f"| {tc} °C | {R*T/F*LN10*1000:.2f} mV | {lk:.2f} |\n"

# reference electrodes: SHE scale to measured value
E_agcl, E_sce = 0.197, 0.241
cu_vs_agcl = 0.34 - E_agcl

edit('chemistry/cell-potential', date=U, phrase='cell potential calculator',
     title='Cell Potential Calculator: E°cell, ΔG° and Equilibrium Constant K',
     description='Cell potential calculator: find E°cell from cathode and anode reduction potentials, with ΔG° = −nFE° and the equilibrium constant K, plus a table.',
     intro=("This cell potential calculator finds the standard voltage of a galvanic cell as the cathode reduction potential "
            "minus the anode reduction potential. It also returns the standard Gibbs energy change and the equilibrium constant K."
            "\n\n"
            "Chemistry students use it to check electrochemistry homework, and lab and corrosion engineers use it to judge "
            "whether a metal pair or redox reaction will run on its own and how far it goes."),
     before='## Standard reduction potentials at 25 °C',
     body_add=f'''## Second example: aluminium and copper (n = 6)

Balancing 2Al + 3Cu²⁺ → 2Al³⁺ + 3Cu moves 6 electrons. The potentials are **not** multiplied by the coefficients:

- E°<sub>cell</sub> = 0.34 − (−1.66) = **{Ea2:.2f} V**
- ΔG° = −6 × 96,485 × {Ea2:.2f} ÷ 1000 = **{m_(dG2, 1)} kJ/mol** (per mole of the reaction as written)
- log₁₀ K = 6 × {Ea2:.2f} ÷ 0.05916 = **{lK2:.1f}**

The voltage is set by the two half-reactions alone, while n scales ΔG° and log K. Doubling every coefficient would double ΔG° and log K but leave E° at {Ea2:.2f} V.

## Real concentrations: Nernst correction for the Daniell cell

Standard values assume 1 M ions. At 25 °C the Daniell cell voltage is E = 1.10 − ({slope*1000:.2f} mV) × log₁₀([Zn²⁺]/[Cu²⁺]):

| [Zn²⁺] | [Cu²⁺] | Q | E |
|---|---|---|---|
{nrows}
Even a 10,000 to 1 swing in concentration only moves the voltage by about 0.12 V, down to {E_low:.3f} V. The [Nernst equation calculator](/chemistry/nernst-equation/) handles any concentrations and temperature.

## Temperature and the equilibrium constant

With E° held at 1.10 V, log K = nFE° ÷ (2.303 RT) falls as the cell warms:

| Temperature | 2.303 RT/F | log₁₀ K (n = 2) |
|---|---|---|
{trows}
Real E° values also drift slightly with temperature, so use tabulated values for the actual temperature when precision matters.

## Measuring a cell potential in practice

A cell potential is read with a high-impedance voltmeter so that almost no current flows; drawing current causes polarisation and the reading falls. The two half-cells are joined by a salt bridge or porous frit to close the circuit without mixing the solutions. Laboratories rarely use the hydrogen electrode itself: a silver/silver chloride reference reads {E_agcl:.3f} V and a saturated calomel electrode {E_sce:.3f} V on the hydrogen scale, so a copper electrode at +0.34 V reads about {cu_vs_agcl:.3f} V against Ag/AgCl. Add the reference potential back before using the table.

## Common mistakes

- **Swapping cathode and anode.** Put the higher reduction potential as the cathode; a negative result means the reaction runs the other way.
- **Flipping the sign of the anode value.** Enter both as reduction potentials and let E°cathode − E°anode do the subtraction.
- **Multiplying E° by stoichiometric coefficients.** Potentials are intensive; only ΔG° and log K scale with n.
- **Using the wrong n.** Count electrons in the balanced overall reaction, which is 6 for aluminium and copper, not 2 or 3.
- **Treating E° as the voltage under load.** Concentration, temperature, internal resistance and overpotential all lower the working voltage.

''',
     faq_add=[('Do I multiply the reduction potential when I balance the half-reactions?',
               f'No. Electrode potentials do not depend on how many moles react, so they are never multiplied. For 2Al + 3Cu²⁺ the cell potential is still {Ea2:.2f} V; only ΔG° = nFE° and log K grow with n = 6.'),
              ('How do I convert a reading against Ag/AgCl to the hydrogen scale?',
               f'Add the reference electrode potential. A saturated Ag/AgCl electrode sits at about +{E_agcl:.3f} V versus the standard hydrogen electrode, so a reading of +{cu_vs_agcl:.3f} V against Ag/AgCl is +0.34 V on the hydrogen scale.')])

# ======================================================================= Henderson-Hasselbalch
pH0 = 4.76 + math.log10(0.15 / 0.10)
assert abs(pH0 - 4.936) < 0.001

# second example: phosphate buffer for pH 7.40 from NaH2PO4 and Na2HPO4, 0.10 M total, 500 mL
pKa_p, pHt, Ct, Vol = 7.21, 7.40, 0.10, 0.500
ratio = 10 ** (pHt - pKa_p)
cb = Ct * ratio / (1 + ratio)
ca = Ct - cb
M_HPO4, M_H2PO4 = 141.96, 119.98
g_b = cb * Vol * M_HPO4
g_a = ca * Vol * M_H2PO4

# adding strong acid: 1 mL of 1 M HCl to 100 mL of the default acetate buffer
nA, nHA = 0.15 * 0.100, 0.10 * 0.100
add = 0.001
pH_after = 4.76 + math.log10((nA - add) / (nHA + add))
# same acid into 100 mL water
pH_water = -math.log10(add / 0.101)

# buffer capacity table for 0.10 M total acetate (beta = 2.303 C Ka H / (Ka + H)^2, ignoring water)
Ka = 10 ** -4.76
crow = ''
for d in (-2, -1, -0.5, 0, 0.5, 1, 2):
    H = 10 ** -(4.76 + d)
    beta = LN10 * 0.10 * Ka * H / (Ka + H) ** 2
    crow += f"| {m_(d, 1) if d else '0'} | {4.76 + d:.2f} | {10**d:g} | {beta*1000:.1f} |\n"
beta_max = LN10 * 0.10 / 4

edit('chemistry/henderson-hasselbalch', date=U, phrase='henderson-hasselbalch calculator',
     title='Henderson-Hasselbalch Calculator: Buffer pH from pKa and Ratio',
     description='Henderson-Hasselbalch calculator for buffer pH from pKa and the base and acid concentrations, or the ratio needed for a target pH, with recipes.',
     intro=("This Henderson-Hasselbalch calculator gives the pH of a buffer from the pKa of its weak acid and the ratio of conjugate "
            "base to acid. Leave any one value blank to solve for it, such as the ratio needed for a target pH."
            "\n\n"
            "Lab staff and students use it to prepare buffer recipes, check solutions before "
            "[pH meter calibration](https://www.instrumentationblog.in/ph-meter-calibration-buffers/), and predict "
            "how far pH will move when acid or base is added."),
     before='## Buffer capacity',
     body_add=f'''## Second example: phosphate buffer at pH 7.40

Make 500 mL of 0.10 M phosphate buffer at pH 7.40 from NaH₂PO₄ (acid) and Na₂HPO₄ (base), pKa 7.21:

- Ratio [A⁻] ÷ [HA] = 10<sup>(7.40 − 7.21)</sup> = **{ratio:.3f}**
- [HPO₄²⁻] = 0.10 × {ratio:.3f} ÷ {1+ratio:.3f} = **{cb:.4f} M**, so [H₂PO₄⁻] = **{ca:.4f} M**
- Na₂HPO₄: {cb:.4f} × 0.500 × {M_HPO4} = **{g_b:.2f} g**; NaH₂PO₄: {ca:.4f} × 0.500 × {M_H2PO4} = **{g_a:.2f} g**

Dissolve both in about 400 mL of water, check the pH with a calibrated meter, trim with a few drops of acid or base and make up to 500 mL.

## How well the buffer resists added acid

Add 1 mL of 1 M HCl (0.001 mol) to 100 mL of the default acetate buffer. The acid converts acetate to acetic acid: {nA:.4f} − 0.001 = {nA-add:.4f} mol of base and {nHA:.4f} + 0.001 = {nHA+add:.4f} mol of acid. The pH moves from {pH0:.2f} to **{pH_after:.2f}**. The same acid in 100 mL of pure water would drop the pH from 7 to **{pH_water:.2f}**. Moles can be used directly in the ratio because both species share the same volume.

## Buffer capacity across the range

Buffer capacity β is the moles of strong base per litre needed to raise the pH by one unit. For 0.10 M total acetate:

| pH − pKa | pH | [A⁻] ÷ [HA] | β (mmol/L per pH) |
|---|---|---|---|
{crow}
The peak at pH = pKa is 2.303 × C ÷ 4 = {beta_max*1000:.1f} mmol/L per pH. One unit away it has fallen to about a third, and two units away the buffer barely works.

## Practical notes

- pKa changes with temperature and ionic strength. Tris drops by about 0.03 pH units per °C, so a Tris buffer set at 25 °C reads noticeably higher in a cold room.
- Use the pKa for the right proton. Phosphoric acid has three (2.15, 7.21 and 12.32), and only the middle one applies near neutral pH.
- Always finish with a meter reading. The equation uses concentrations, while the electrode responds to activity, so real buffers often differ by 0.05 to 0.1 pH.

## Common mistakes

- **Inverting the ratio.** It is base over acid. Writing [HA] ÷ [A⁻] puts the pH on the wrong side of pKa.
- **Using Ka instead of pKa.** Enter pKa = −log₁₀ Ka; 1.8 × 10⁻⁵ for acetic acid becomes 4.74 to 4.76.
- **Forgetting the reaction with added acid or base.** Adding NaOH to acetic acid creates acetate, so recalculate both amounts before using the ratio.
- **Applying it outside pKa ± 1** or to very dilute buffers, where water and activity effects dominate.
- **Mixing up salt hydrates.** Na₂HPO₄·7H₂O weighs 268.07 g/mol, almost twice the anhydrous salt, so the mass must be recalculated.

''',
     faq_add=[('How many grams do I need to make a phosphate buffer at pH 7.4?',
               f'For 500 mL of 0.10 M buffer with pKa 7.21, the base to acid ratio is {ratio:.2f}, giving {cb:.4f} M Na₂HPO₄ and {ca:.4f} M NaH₂PO₄. That is {g_b:.2f} g of anhydrous Na₂HPO₄ and {g_a:.2f} g of anhydrous NaH₂PO₄, before a final pH check with a meter.'),
              ('How much does the pH change when acid is added to a buffer?',
               f'Subtract the added acid from the base moles and add it to the acid moles, then recalculate. Adding 1 mmol of HCl to 100 mL of 0.15 M acetate and 0.10 M acetic acid moves the pH from {pH0:.2f} to {pH_after:.2f}, while the same acid in plain water gives pH {pH_water:.2f}.')])

# ======================================================================= Henry's law
kH, p, M = 0.0013, 0.2095, 31.998
c0 = kH * p * 1000
assert abs(c0 - 0.27235) < 1e-4 and abs(c0 * M - 8.71) < 0.01

# second example: CO2 in a soft drink bottled at 3.5 atm CO2
kC, pC, MC = 0.034, 3.5, 44.01
cC = kC * pC * MC          # g/L
cC_after = kC * 0.00042 * MC * 1000  # mg/L at air
# pure oxygen at 1 atm vs air
c_pure = kH * 1.0 * M * 1000

# oxygen saturation vs temperature (van 't Hoff, C = 1700 K, water vapour removed with Antoine)
def pw_atm(tc):
    return 10 ** (8.07131 - 1730.63 / (233.426 + tc)) / 760

trow = ''
for tc in (0, 5, 10, 15, 20, 25, 30, 35, 40):
    T = tc + 273.15
    k = kH * math.exp(1700 * (1 / T - 1 / 298.15))
    pO2 = 0.2095 * (1 - pw_atm(tc))
    trow += f"| {tc} °C | {k*1000:.3f} × 10⁻³ | {pO2:.4f} atm | {k*pO2*M*1000:.2f} mg/L |\n"
k0 = kH * math.exp(1700 * (1 / 273.15 - 1 / 298.15))
k30 = kH * math.exp(1700 * (1 / 303.15 - 1 / 298.15))

# altitude: barometric pressure p = exp(-h/8434 m) atm (isothermal estimate)
arow = ''
for h in (0, 500, 1000, 1500, 2000, 3000):
    pt = math.exp(-h / 8434.0)
    arow += f"| {h:,} m | {pt:.3f} atm | {kH*0.2095*pt*M*1000:.2f} mg/L |\n"

edit('chemistry/henrys-law', date=U, phrase="henry's law calculator",
     title="Henry's Law Calculator: Gas Solubility in Water (mg/L)",
     description="Henry's law calculator for gas solubility: dissolved concentration c = kH × p in mmol/L and mg/L for oxygen, nitrogen and CO₂ in water.",
     intro=("This Henry's law calculator turns a Henry's constant and the partial pressure of a gas into the concentration "
            "dissolved in a liquid at equilibrium, in mmol/L and mg/L. Dissolved gas is proportional to the partial pressure above it."
            "\n\n"
            "Water treatment staff, aquaculture farmers and process engineers use it to estimate saturation levels, the same value an "
            "[optical dissolved oxygen sensor](https://www.instrumentationblog.in/how-do-optical-dissolved-oxygen-sensors-work/) reads against, "
            "and to size aeration or degassing."),
     replace=[("""- Henry's law holds for dilute solutions of gases that do not react with the solvent. CO₂ partly reacts to carbonic acid, so total dissolved carbon is higher at high pH.""",
               """- Henry's law holds for dilute solutions of gases that do not react with the solvent. CO₂ partly reacts to carbonic acid, so total dissolved carbon is higher at high pH.
- The constants above are for pure water. Seawater holds about 20% less oxygen at the same temperature because dissolved salts reduce gas solubility (the salting-out effect).""")],
     body_add=f'''
## Second example: CO₂ in a sealed soft drink

A bottle is carbonated under {pC} atm of CO₂ at 25 °C, k_H = 0.034 mol/(L·atm), M = 44.01 g/mol:

- c = 0.034 × {pC} = {kC*pC:.3f} mol/L = **{kC*pC*1000:.0f} mmol/L**
- c = {kC*pC:.3f} × 44.01 = **{cC:.2f} g/L**

Once opened and left in air (CO₂ at about 0.00042 atm), the equilibrium value is only {cC_after:.2f} mg/L, so nearly all of that gas will eventually leave. A cold drink stays fizzy longer because k_H is higher and the gas escapes more slowly.

## Oxygen saturation in fresh water by temperature

Estimated with the van 't Hoff form k_H(T) = k_H(25 °C) × e<sup>1700 (1/T − 1/298.15)</sup>, and with the oxygen partial pressure reduced by water vapour at sea level:

| Water temperature | k_H (mol/(L·atm)) | O₂ partial pressure | Saturated O₂ |
|---|---|---|---|
{trow}
These estimates are within about 0.4 mg/L of the standard solubility tables used to calibrate dissolved oxygen meters. Between 0 and 30 °C, k_H falls from {k0*1000:.2f} × 10⁻³ to {k30*1000:.2f} × 10⁻³, a drop of {100*(1-k30/k0):.0f}%.

## Oxygen saturation at altitude (25 °C, dry air)

Lower barometric pressure lowers the O₂ partial pressure and the saturation value in proportion:

| Altitude | Barometric pressure | Saturated O₂ |
|---|---|---|
{arow}
DO meters correct for this with a barometric pressure input; a probe calibrated in air at 2,000 m but set to sea level will read high.

## How dissolved gas is measured

Dissolved oxygen is read with optical (luminescent) or galvanic and polarographic membrane probes, all calibrated against a saturated reference computed from exactly this relationship, temperature and pressure. Dissolved CO₂ is usually found from pH and alkalinity or with a membrane probe, and total dissolved gas pressure in fish hatcheries with a saturometer. Aeration with pure oxygen instead of air raises the ceiling about fivefold: at 1 atm of pure O₂ the saturation value is {c_pure:.1f} mg/L.

## Common mistakes

- **Using total pressure instead of partial pressure.** Multiply by the gas's mole fraction first; oxygen is only 20.95% of dry air.
- **Mixing up constant forms.** A volatility constant such as 769 L·atm/mol for oxygen must be inverted to 0.0013 mol/(L·atm) before use here.
- **Using a 25 °C constant for cold water.** At 5 °C oxygen is about 50% more soluble than the 25 °C value suggests.
- **Applying it to reactive or very soluble gases.** Ammonia, HCl and CO₂ at high pH react with water, so the total dissolved amount exceeds c = k_H × p.
- **Ignoring salinity.** Fresh water constants overestimate dissolved gas in brine and seawater.
''',
     faq_add=[("How much oxygen can water hold at 10 °C?",
               "About 11.3 mg/L in fresh water at sea level when saturated with air. The van 't Hoff estimate on this page gives a similar value; cold water holds more oxygen because the Henry's constant rises as temperature falls."),
              ("Does altitude change dissolved oxygen saturation?",
               f"Yes. Saturation is proportional to the oxygen partial pressure, which falls with barometric pressure. At 25 °C, water in equilibrium with dry air holds about {kH*0.2095*math.exp(-2000/8434)*M*1000:.2f} mg/L at 2,000 m compared with {c0*M:.2f} mg/L at sea level.")])

ids = ['chemistry/cell-potential', 'chemistry/henderson-hasselbalch', 'chemistry/henrys-law']
print('dropped', drop_backlog(ids))
for c in ids:
    print(c, body_words(c))
