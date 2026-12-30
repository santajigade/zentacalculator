"""Batch daily/2026-12-30 (goes live 2026-12-30 at 07:30 IST): 1 calculator.
Molar mass from a formula (chemistry). A second page (steam control valve sizing) was dropped: its sizing equation
could not be read from a source in this run, so the batch publishes one page rather than a weak second one.
Every table, figure and worked example is computed here from the calculator defaults.
Shape: data led. Opens on a computed table of 20 compounds, then the formula, the default worked through slot by slot,
two trend figures (homologous series), a precision section, ending on a checklist.

Sources opened in this run:
- CIAAW, Abridged Standard Atomic Weights 2024 (ciaaw.org/abridged-atomic-weights.htm): values and uncertainties for the
  35 elements below; abridged to five significant figures unless isotopic variability or measurement limits prevent it;
  in 2013 the Commission recommended abridging to five digits; Pb 207.2 +/- 1.1, S 32.06 +/- 0.02, Zn 65.38 +/- 0.02.
"""
import sys, math, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from page import page
from ib import intro as _intro
from svgchart import line_chart
D = '2026-12-30'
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


# ---------------------------------------------------------------- molar mass
# CIAAW abridged standard atomic weights 2024: symbol, name, value, uncertainty
AW = [('H', 'hydrogen', 1.0080, 0.0002), ('He', 'helium', 4.0026, 0.0001), ('Li', 'lithium', 6.94, 0.06),
      ('B', 'boron', 10.81, 0.02), ('C', 'carbon', 12.011, 0.002), ('N', 'nitrogen', 14.007, 0.001),
      ('O', 'oxygen', 15.999, 0.001), ('F', 'fluorine', 18.998, 0.001), ('Na', 'sodium', 22.990, 0.001),
      ('Mg', 'magnesium', 24.305, 0.002), ('Al', 'aluminium', 26.982, 0.001), ('Si', 'silicon', 28.085, 0.001),
      ('P', 'phosphorus', 30.974, 0.001), ('S', 'sulfur', 32.06, 0.02), ('Cl', 'chlorine', 35.45, 0.01),
      ('Ar', 'argon', 39.95, 0.16), ('K', 'potassium', 39.098, 0.001), ('Ca', 'calcium', 40.078, 0.004),
      ('Ti', 'titanium', 47.867, 0.001), ('Cr', 'chromium', 51.996, 0.001), ('Mn', 'manganese', 54.938, 0.001),
      ('Fe', 'iron', 55.845, 0.002), ('Co', 'cobalt', 58.933, 0.001), ('Ni', 'nickel', 58.693, 0.001),
      ('Cu', 'copper', 63.546, 0.003), ('Zn', 'zinc', 65.38, 0.02), ('Br', 'bromine', 79.904, 0.003),
      ('Ag', 'silver', 107.87, 0.01), ('Sn', 'tin', 118.71, 0.01), ('I', 'iodine', 126.90, 0.01),
      ('Ba', 'barium', 137.33, 0.01), ('Pt', 'platinum', 195.08, 0.02), ('Au', 'gold', 196.97, 0.01),
      ('Hg', 'mercury', 200.59, 0.01), ('Pb', 'lead', 207.2, 1.1)]
A = {s: v for s, _, v, _ in AW}
U = {s: u for s, _, _, u in AW}
assert len(set(A.values())) == len(A)


def mm(f):
    return sum(A[s] * k for s, k in f.items())


def unc(f):
    """worst case: uncertainties added linearly, as each element's interval is independent of the count."""
    return sum(U[s] * k for s, k in f.items())


SUB = str.maketrans('0123456789', '₀₁₂₃₄₅₆₇₈₉')
CPD = [('Water', 'H2O', {'H': 2, 'O': 1}), ('Carbon dioxide', 'CO2', {'C': 1, 'O': 2}),
       ('Ammonia', 'NH3', {'N': 1, 'H': 3}), ('Methane', 'CH4', {'C': 1, 'H': 4}),
       ('Sodium chloride', 'NaCl', {'Na': 1, 'Cl': 1}), ('Hydrochloric acid (HCl)', 'HCl', {'H': 1, 'Cl': 1}),
       ('Sodium hydroxide', 'NaOH', {'Na': 1, 'O': 1, 'H': 1}), ('Ethanol', 'C2H5OH', {'C': 2, 'H': 6, 'O': 1}),
       ('Nitric acid', 'HNO3', {'H': 1, 'N': 1, 'O': 3}), ('Sodium bicarbonate', 'NaHCO3', {'Na': 1, 'H': 1, 'C': 1, 'O': 3}),
       ('Potassium chloride', 'KCl', {'K': 1, 'Cl': 1}), ('Sulfuric acid', 'H2SO4', {'H': 2, 'S': 1, 'O': 4}),
       ('Phosphoric acid', 'H3PO4', {'H': 3, 'P': 1, 'O': 4}), ('Calcium carbonate', 'CaCO3', {'Ca': 1, 'C': 1, 'O': 3}),
       ('Potassium permanganate', 'KMnO4', {'K': 1, 'Mn': 1, 'O': 4}), ('Iron(III) oxide', 'Fe2O3', {'Fe': 2, 'O': 3}),
       ('Silver nitrate', 'AgNO3', {'Ag': 1, 'N': 1, 'O': 3}), ('Glucose', 'C6H12O6', {'C': 6, 'H': 12, 'O': 6}),
       ('Copper(II) sulfate pentahydrate', 'CuSO4·5H2O', {'Cu': 1, 'S': 1, 'O': 9, 'H': 10}),
       ('Sucrose', 'C12H22O11', {'C': 12, 'H': 22, 'O': 11})]
CPD.sort(key=lambda c: mm(c[2]))
rows_c = ''
for name, f, comp in CPD:
    M = mm(comp)
    top = max(comp, key=lambda s: A[s] * comp[s])
    rows_c += f'| {name} | {f.translate(SUB)} | {M:.3f} | {top} {A[top] * comp[top] / M * 100:.1f}% |\n'
mw = mm({'H': 2, 'O': 1})
assert abs(mw - 18.015) < 1e-9

# default: glucose in five slots, 0.5 mol
E = [('C', 6), ('H', 12), ('O', 6), (None, 0), (None, 0)]
NMOL = 0.5
parts = [(s, k, A[s] * k) for s, k in E if s]
GM = sum(p[2] for p in parts)
gm_mass = GM * NMOL
gp1 = parts[0][2] / GM
print('glucose', GM, gm_mass, gp1)
assert abs(GM - mm({'C': 6, 'H': 12, 'O': 6})) < 1e-12
hy_atoms = 12 / 24
hy_mass = A['H'] * 12 / GM

# homologous series
NS = list(range(1, 21))
alk = [(n, mm({'C': n, 'H': 2 * n + 2})) for n in NS]
alc = [(n, mm({'C': n, 'H': 2 * n + 2, 'O': 1})) for n in NS]
assert abs(dict(alc)[2] - mm({'C': 2, 'H': 6, 'O': 1})) < 1e-12
ch2 = A['C'] + 2 * A['H']
line_chart('molar-mass-homologous-series',
           'Molar mass climbs by one CH2 step per carbon atom',
           'Number of carbon atoms n', 'Molar mass (g/mol)',
           [('Alkanes CnH2n+2', alk), ('Alcohols CnH2n+1OH', alc)],
           xticks=[1, 4, 8, 12, 16, 20], yticks=[0, 50, 100, 150, 200, 250, 300], xlim=(1, 20), ylim=(0, 300),
           notes=[('point', 2, dict(alc)[2], ''), ('text', 6.2, 30, f'Ethanol {dict(alc)[2]:.3f} g/mol')],
           legend_xy=(86, 60))
hp = [(n, 2 * (n + 1) * A['H'] / mm({'C': n, 'H': 2 * n + 2}) * 100) for n in NS]
h_lim = 2 * A['H'] / ch2 * 100
assert abs(hp[0][1] - 4 * A['H'] / mm({'C': 1, 'H': 4}) * 100) < 1e-12
line_chart('alkane-hydrogen-mass-percent',
           'Hydrogen share of alkane mass falls toward the CH2 limit',
           'Number of carbon atoms n', 'Hydrogen share of mass (%)',
           [('Alkanes CnH2n+2', hp)],
           xticks=[1, 4, 8, 12, 16, 20], yticks=[12, 14, 16, 18, 20, 22, 24, 26], xlim=(1, 20), ylim=(12, 26),
           notes=[('hline', h_lim, ''), ('text', 10.5, 13.5, f'Limit for (CH2)n: {h_lim:.2f}%'), ('point', 1, hp[0][1], ''),
                  ('text', 4.6, 24.6, f'Methane {hp[0][1]:.2f}%')],
           legend_xy=(430, 70))

# precision
pb = {'Pb': 1, 'N': 2, 'O': 6}
pbM, pbU = mm(pb), unc(pb)
zs = {'Zn': 1, 'S': 1, 'O': 4}
zsM, zsU = mm(zs), unc(zs)
gU = unc({'C': 6, 'H': 12, 'O': 6})
cu_anh = mm({'Cu': 1, 'S': 1, 'O': 4})
cu_hyd = mm({'Cu': 1, 'S': 1, 'O': 9, 'H': 10})

opts = "      - { label: '(none)', value: 0 }\n" + ''.join(
    f"      - {{ label: '{s}, {nm} ({v:g})', value: {v:g} }}\n" for s, nm, v, _ in AW)
vars_e = ''
for i, (s, k) in enumerate(E, 1):
    dv = A[s] if s else 0
    vars_e += f"  - id: E{i}\n    label: Element {i}\n    default: {dv:g}\n    options:\n{opts}"
    vars_e += f"  - {{ id: n{i}, label: Atoms of element {i} in the formula, default: {k}, min: 0 }}\n"

P('chemistry', 'molar-mass-calculator', f'''
title: Molar Mass Calculator (From a Chemical Formula)
description: Find the molar mass of a compound in g/mol from its formula, using 2024 IUPAC standard atomic weights, plus the mass of any number of moles.
category: chemistry
{intro("Molar mass is the mass of one mole of a substance, found by adding up the atomic weights of every atom in its formula. This molar mass calculator takes up to five elements with their atom counts and returns the molar mass in g/mol, the mass of the amount you need and the mass share of the first element.",
       "Students check homework with it, and lab staff use it before weighing out a reagent or turning grams into moles.", 'molar mass calculator')}
keywords: [molar mass calculator, molar mass of a compound, molecular weight calculator, g/mol calculator, formula mass, how to calculate molar mass, molar mass of glucose]
published: {D}
updated: {D}
variables:
{vars_e.rstrip()}
  - {{ id: N, label: Amount of substance, suffix: mol, default: {NMOL:g}, min: 0 }}
  - {{ id: M, label: Molar mass, suffix: g/mol, decimals: 3 }}
  - {{ id: m, label: Mass of that amount, suffix: g, decimals: 3 }}
  - {{ id: p1, label: Mass share of element 1, family: percent, unit: '%', decimals: 2 }}
equations:
  - M = n1 * E1 + n2 * E2 + n3 * E3 + n4 * E4 + n5 * E5
  - m = M * N
  - p1 = n1 * E1 / M
faq:
  - q: Is molar mass the same as molecular weight?
    a: "The numbers are the same. Molecular weight (relative molecular mass) is a pure ratio to one twelfth of a carbon-12 atom, while molar mass carries the unit g/mol. Water is 18.015 either way."
  - q: My formula has more than five elements. What now?
    a: "Work it out in two parts. Enter the first five elements, note the molar mass, then enter the rest with element 1 set to none and add the two results."
related: [chemistry/moles, chemistry/molarity, chemistry/percent-composition, chemistry/empirical-formula-calculator, chemistry/solution-preparation, chemistry/mass-percent]
''', f'''
## Molar masses of 20 common compounds

Every value below is computed from the same atomic weights the calculator uses. The last column names the element that carries the most mass and its share, which is often not the element with the most atoms.

| Compound | Formula | Molar mass (g/mol) | Heaviest share |
|---|---|---|---|
{rows_c}
Water and ammonia are mostly oxygen and nitrogen by mass, even though hydrogen supplies two thirds or more of their atoms. In the copper sulfate hydrate, the five waters of crystallisation lift the molar mass from {cu_anh:.3f} g/mol for the anhydrous salt to {cu_hyd:.3f} g/mol, so weighing the wrong form is a {(cu_hyd / cu_anh - 1) * 100:.0f}% error.

## Add up the atomic weights

<p class="formula">M = Σ (n<sub>i</sub> × A<sub>r,i</sub>) g/mol &nbsp;&nbsp;&nbsp; m = M × n &nbsp;&nbsp;&nbsp; share of element i = n<sub>i</sub> A<sub>r,i</sub> ÷ M</p>

n<sub>i</sub> is the number of atoms of element i in the formula and A<sub>r,i</sub> its standard atomic weight. The calculator uses the 2024 abridged standard atomic weights published by CIAAW, the IUPAC commission responsible for them. For a group in brackets multiply its atoms by the subscript first: Ca(OH)₂ has 1 Ca, 2 O and 2 H. For a hydrate add the water atoms to the totals.

## Glucose, C₆H₁₂O₆, slot by slot

The calculator opens on glucose and asks for {NMOL:g} mol.

1. Carbon: 6 × {A['C']:g} = **{parts[0][2]:.3f} g/mol**
2. Hydrogen: 12 × {A['H']:g} = **{parts[1][2]:.3f} g/mol**
3. Oxygen: 6 × {A['O']:g} = **{parts[2][2]:.3f} g/mol**
4. Molar mass: {parts[0][2]:.3f} + {parts[1][2]:.3f} + {parts[2][2]:.3f} = **{GM:.3f} g/mol**
5. Mass of {NMOL:g} mol: {GM:.3f} × {NMOL:g} = **{gm_mass:.3f} g**
6. Carbon share: {parts[0][2]:.3f} ÷ {GM:.3f} = **{gp1 * 100:.2f}%**

Hydrogen is {hy_atoms * 100:.0f}% of the atoms in glucose but only {hy_mass * 100:.2f}% of its mass. To get 1 mol of glucose into a flask you weigh {GM:.2f} g; for a 0.1 mol/L solution in 250 mL you need 0.025 mol, or {GM * 0.025:.2f} g.

## Each CH₂ adds {ch2:.3f} g/mol

![Line chart of molar mass in g/mol against carbon number from 1 to 20 for alkanes and alcohols; both are straight parallel lines rising by {ch2:.3f} g/mol per carbon, the alcohol line {A['O']:g} g/mol above the alkane line, with ethanol marked at {dict(alc)[2]:.3f} g/mol](/charts/molar-mass-homologous-series.svg)

In a homologous series each extra carbon brings two hydrogens, so the molar mass grows in equal steps of {A['C']:g} + 2 × {A['H']:g} = {ch2:.3f} g/mol. The chart shows the alkanes C<sub>n</sub>H<sub>2n+2</sub> and the alcohols C<sub>n</sub>H<sub>2n+1</sub>OH as parallel lines; the gap between them is one oxygen atom. A quick check follows from it: eicosane, C₂₀H₄₂, should be methane plus 19 steps, {dict(alk)[1]:.3f} + 19 × {ch2:.3f} = {dict(alk)[20]:.3f} g/mol.

![Line chart of hydrogen as a percent of alkane molar mass against carbon number from 1 to 20, falling from {hp[0][1]:.2f}% for methane toward a horizontal limit of {h_lim:.2f}%](/charts/alkane-hydrogen-mass-percent.svg)

The second chart turns the same numbers into a mass share. Hydrogen is {hp[0][1]:.2f}% of methane but drops quickly as the chain grows, settling toward {h_lim:.2f}%, the share in a pure CH₂ chain. That is why the hydrogen content of a long hydrocarbon fuel barely changes from one chain length to the next.

## How precise is the answer?

CIAAW abridges standard atomic weights to five significant figures unless natural isotope variation or measurement limits prevent it, so most values carry an uncertainty in the last digit. Adding the stated uncertainties of every atom gives a worst-case spread on the result:

| Compound | Molar mass (g/mol) | Worst-case uncertainty | Main contributor |
|---|---|---|---|
| Glucose, C₆H₁₂O₆ | {GM:.3f} | ± {gU:.4f} | C ± 0.002 per atom |
| Zinc sulfate, ZnSO₄ | {zsM:.3f} | ± {zsU:.3f} | Zn and S ± 0.02 each |
| Lead(II) nitrate, Pb(NO₃)₂ | {pbM:.3f} | ± {pbU:.3f} | Pb ± 1.1 |

Lead stands out: its isotope mix varies so much between ore bodies that its abridged value is 207.2 ± 1.1, so any lead compound is known to only about four figures. For everyday lab work three decimals in g/mol are more than the balance can use; for lead, report one decimal at most.

## Before you weigh anything

- **Count bracketed groups and hydrate waters.** Mg(NO₃)₂ has 6 oxygens, and the ·5H₂O of a hydrate belongs in the total.
- **Use the form on the bottle.** Anhydrous and hydrated salts differ, as the copper sulfate row above shows.
- **Keep the charge out of it.** An ion such as SO₄²⁻ has the molar mass of its atoms; the missing or extra electrons are negligible.
- **Round at the end.** Carry the full molar mass through a calculation and round the final mass to what your balance reads.
- **Need moles from grams?** Divide the mass by the molar mass, or use the moles calculator linked below.
''')

print(len(DONE), 'pages:', ' '.join(DONE))
