"""Part B (2026-12-09): improve 4 pages from the first batch (published 2026-10-27), never improved by an
improve*.py, with descriptions under 120 characters:
chemistry/percent-yield, chemistry/titration, biology/hardy-weinberg, biology/gc-content.

Every equation, worked example, table and FAQ figure was re-checked here from the DEFAULT inputs (all correct).
Fixes: percent yield FAQ "a 80% recovery"; titration page had the indicator table twice ("Titration curve shapes"
and "Choosing an indicator"), so the second copy is replaced by a computed back titration worked example;
en and em dashes removed from the lines touched; keyword-first titles without dash characters; descriptions
rewritten to 120-160 characters; one new computed section and one new FAQ per page; related links pointed at the
closest existing calculators. Run once on the original files."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml
from inplace import edit, BASE
U = '2026-12-09'
EN, EM = chr(0x2013), chr(0x2014)


def fm(cid):
    return yaml.safe_load(open(os.path.join(BASE, cid + '.mdx')).read().split('---', 2)[1])


def c(x, n=0):
    return f"{x:,.{n}f}"


for cid, ph in [('chemistry/percent-yield', 'percent yield calculator'),
                ('chemistry/titration', 'titration calculator'),
                ('biology/hardy-weinberg', 'hardy-weinberg equilibrium calculator'),
                ('biology/gc-content', 'gc content calculator')]:
    assert ph in fm(cid)['intro'].split('\n\n')[0].lower(), cid

# ======================================================================= Percent yield
assert round(8.5 / 10 * 100) == 85
mt = 2.00 / 138.12 * 180.16
assert round(mt, 3) == 2.609 and round(2.10 / mt * 100, 1) == 80.5 and round(1.68 / mt * 100, 1) == 64.4
assert round(1.68 / 2.10 * 100) == 80
for n, y, o in [(3, .9, 72.9), (5, .9, 59.0), (5, .8, 32.8), (10, .9, 34.9), (10, .8, 10.7)]:
    assert round(y ** n * 100, 1) == o
assert round(8.5 * 0.96, 2) == 8.16 and round(8.5 * 0.96 / 10 * 100, 1) == 81.6
AM = dict(C=12.011, H=1.008, O=15.999, N=14.007)


def mw(**k):
    return sum(AM[e] * v for e, v in k.items())


reactions = [
    ('Hydrogen + oxygen to water', 2 * mw(H=2) + mw(O=2), 2 * mw(H=2, O=1), '2H₂ + O₂ → 2H₂O'),
    ('Haber process', mw(N=2) + 3 * mw(H=2), 2 * mw(N=1, H=3), 'N₂ + 3H₂ → 2NH₃'),
    ('Aspirin from salicylic acid', mw(C=7, H=6, O=3) + mw(C=4, H=6, O=3), mw(C=9, H=8, O=4),
     'C₇H₆O₃ + C₄H₆O₃ → C₉H₈O₄ + CH₃COOH'),
    ('Ethene from ethanol', mw(C=2, H=6, O=1), mw(C=2, H=4), 'C₂H₅OH → C₂H₄ + H₂O'),
]
arows = ''
for name, rm, pm, eq in reactions:
    arows += f"| {name} | {eq} | {rm:.2f} | {pm:.2f} | {pm / rm * 100:.1f}% |\n"
ae_asp = reactions[2][2] / reactions[2][1]
assert round(ae_asp * 100, 1) == 75.0
comb = ae_asp * 2.10 / mt
assert round(comb * 100, 1) == 60.4

edit('chemistry/percent-yield', date=U,
     title='Percent Yield Calculator (Actual vs Theoretical Yield)',
     description=("Calculate percent yield from actual and theoretical yield, or the mass to expect, with "
                  "aspirin, multi-step and atom economy worked examples."),
     related=['chemistry/theoretical-yield', 'chemistry/limiting-reagent', 'chemistry/moles',
              'chemistry/percent-composition'],
     faq_replace=[
         ('Can yield be over 100%?', 'Can yield be over 100%?',
          'Only through error, usually because the product is still wet or contains impurities.'),
         ('What is a good percent yield?', 'What is a good percent yield?',
          'It depends on the reaction. In teaching labs, 70 to 90% is often good; in industry, optimised processes may exceed 95%.'),
         ('What is the difference between percent yield and percent recovery?',
          'What is the difference between percent yield and percent recovery?',
          'Percent yield compares the product with the theoretical amount from the limiting reagent. Percent recovery compares what is left after a purification step with what went into it. Recrystallising 2.10 g of crude aspirin to 1.68 g is an 80% recovery, not a yield.'),
     ],
     faq_add=[('Can a reaction have a high yield but still waste most of its reactants?',
               f'Yes. Yield only compares product with the theoretical amount, while atom economy shows how much reactant mass can ever end up in the product. Aspirin from salicylic acid has an atom economy of {ae_asp * 100:.1f}%, so an {2.10 / mt * 100:.1f}% yield turns only about {comb * 100:.0f}% of the reactant mass into aspirin.')],
     replace=[
         ('Simple one-step lab reactions often give 70' + EN + '95%.', 'Simple one-step lab reactions often give 70 to 95%.'),
     ],
     before='## Multi-step synthesis',
     body_add=f'''## Atom economy of common reactions

Atom economy depends only on the balanced equation, so it can be worked out before any experiment. Molar masses below use standard atomic weights (C 12.011, H 1.008, O 15.999, N 14.007).

| Reaction | Equation | Reactant mass (g/mol) | Desired product (g/mol) | Atom economy |
|---|---|---|---|---|
{arows}
Addition reactions such as the Haber process reach 100% because every atom ends up in the product. The aspirin route loses a molecule of acetic acid each time, so even a perfect 100% yield converts only {ae_asp * 100:.1f}% of the reactant mass into aspirin. Multiplying atom economy by the {2.10 / mt * 100:.1f}% crude yield from the aspirin example gives about {comb * 100:.1f}%, a quick indicator of how much of what was weighed out became product.
''')

# ======================================================================= Titration
Ca = 0.1 * 23.4 / 25.0
assert round(Ca, 4) == 0.0936 and round(Ca * 0.5, 4) == 0.0468 and round(Ca * 2, 4) == 0.1872
assert round(0.5105 / 204.22 * 1000, 4) == 2.4998 and round(0.5105 / 204.22 * 1000 / 24.85, 4) == 0.1006
assert round(0.10 / 23.4 * 100, 2) == 0.43 and round(0.1 * 0.1 / 25, 6) == 4.0e-4
# back titration of an antacid tablet
m_s, V_acid, C_acid, C_b, V_b, M_caco3 = 0.500, 50.00, 0.200, 0.100, 21.40, 100.09
n_acid = V_acid * C_acid
n_left = V_b * C_b
n_used = n_acid - n_left
n_caco3 = n_used / 2
mg = n_caco3 * M_caco3
pct = mg / (m_s * 1000) * 100
assert round(n_acid, 2) == 10.00 and round(n_left, 3) == 2.140 and round(n_used, 2) == 7.86
assert round(n_caco3, 2) == 3.93 and round(mg, 1) == 393.4 and round(pct, 1) == 78.7

old_ind = '''## Choosing an indicator

| Titration | Indicator |
|---|---|
| Strong acid ''' + EN + ''' strong base | Phenolphthalein or methyl orange |
| Weak acid ''' + EN + ''' strong base | Phenolphthalein |
| Strong acid ''' + EN + ''' weak base | Methyl orange |
'''
new_ind = f'''## Worked example: back titration of an antacid

Calcium carbonate is insoluble in water, so a direct titration has no sharp endpoint. Instead, {m_s:.3f} g of powdered tablet is dissolved in {V_acid:.2f} mL of {C_acid:.3f} mol/L HCl, which is more than enough acid (CaCO₃ + 2HCl → CaCl₂ + H₂O + CO₂). After boiling off the CO₂, the leftover acid needs {V_b:.2f} mL of {C_b:.3f} mol/L NaOH.

- HCl added = {V_acid:.2f} × {C_acid:.3f} = **{n_acid:.2f} mmol**
- HCl left over = {V_b:.2f} × {C_b:.3f} = **{n_left:.3f} mmol**
- HCl used by the carbonate = {n_acid:.2f} {chr(0x2212)} {n_left:.3f} = **{n_used:.2f} mmol**
- CaCO₃ = {n_used:.2f} ÷ 2 = **{n_caco3:.2f} mmol**, or {n_caco3:.2f} × {M_caco3:.2f} = **{mg:.1f} mg**
- Calcium carbonate content = {mg:.1f} ÷ {m_s * 1000:.0f} × 100 = **{pct:.1f}%** of the tablet mass

The calculator handles the NaOH step directly: enter 0.1 mol/L, {V_b:.2f} mL, ratio 1 and the acid volume to check the leftover acid, then do the subtraction by hand.
'''
assert '| Weak acid + strong base | Above 7 (8' + EN + '9) | Phenolphthalein |' in open(os.path.join(BASE, 'chemistry/titration.mdx')).read()

edit('chemistry/titration', date=U,
     title='Titration Calculator (Acid-Base Concentration from Titre)',
     description=("Find the unknown concentration of an acid or base from titre volume, titrant molarity and mole "
                  "ratio, with back titration and burette error tables."),
     related=['chemistry/molarity', 'chemistry/normality', 'chemistry/ph', 'chemistry/dilution',
              'chemistry/weak-acid-ph'],
     faq_replace=[
         ('What is the difference between endpoint and equivalence point?',
          'What is the difference between endpoint and equivalence point?',
          'The equivalence point is where reactants are exactly balanced. The endpoint is where the indicator changes colour, ideally very close to it.'),
     ],
     faq_add=[('When should I use a back titration instead of a direct titration?',
               f'Use it when the analyte is insoluble, reacts slowly or has no sharp endpoint, such as calcium carbonate in antacids or ammonia from a Kjeldahl digest. Add a known excess of reagent and titrate what is left. In the antacid example, {n_used:.2f} mmol of acid was used, giving {pct:.1f}% CaCO₃ in a {m_s:.3f} g sample.')],
     replace=[
         (old_ind, new_ind),
         ('| Weak acid + strong base | Above 7 (8' + EN + '9) | Phenolphthalein |',
          '| Weak acid + strong base | Above 7 (8 to 9) | Phenolphthalein |'),
         ('| Strong acid + weak base | Below 7 (4' + EN + '6) | Methyl orange, methyl red |',
          '| Strong acid + weak base | Below 7 (4 to 6) | Methyl orange, methyl red |'),
     ])

# ======================================================================= Hardy-Weinberg
q = 0.04 ** 0.5
assert round(q, 4) == 0.2 and round((1 - q) ** 2 * 100) == 64 and round(2 * q * (1 - q) * 100) == 32
# chi-square example
p_ = (2 * 290 + 160) / 1000
E = [p_ ** 2 * 500, 2 * p_ * (1 - p_) * 500, (1 - p_) ** 2 * 500]
chi = sum((o - e) ** 2 / e for o, e in zip([290, 160, 50], E))
assert [round(e, 1) for e in E] == [273.8, 192.4, 33.8] and round(chi, 1) == 14.2
for n, carriers in [(100, 6), (1000, 16), (2500, 26), (10000, 51), (40000, 101), (100000, 159)]:
    qq = (1 / n) ** 0.5
    assert round(1 / (2 * qq * (1 - qq))) == carriers, n
# risk for a known carrier with an unaffected partner from the general population
rrows = ''
for label, qsq in [('4% (default)', 0.04), ('1 in 100', 1 / 100), ('1 in 2,500', 1 / 2500),
                   ('1 in 10,000', 1 / 10000), ('1 in 40,000', 1 / 40000)]:
    qq = qsq ** 0.5
    pc = 2 * qq / (1 + qq)
    risk = pc / 4
    rrows += f"| {label} | {qq:.4f} | {pc * 100:.2f}% | {risk * 100:.2f}% | 1 in {round(1 / risk):,} |\n"
q25 = 0.02
pc25 = 2 * q25 / (1 + q25)
assert round(pc25 * 100, 2) == 3.92 and round(pc25 / 4 * 100, 2) == 0.98
assert round(2 * 0.2 / 1.2 / 4 * 100, 2) == 8.33

edit('biology/hardy-weinberg', date=U,
     title='Hardy-Weinberg Equilibrium Calculator (p², 2pq, q²)',
     description=("Calculate allele and genotype frequencies p, q, p², 2pq and q² from the recessive phenotype "
                  "share, with carrier rate, chi-square and risk tables."),
     faq_replace=[
         ('What is Hardy', 'What is Hardy-Weinberg equilibrium?',
          'A model where allele and genotype frequencies stay constant between generations, given random mating and no selection, mutation, migration or genetic drift.'),
         ('Do p² + 2pq + q² always add to 1?', 'Do p² + 2pq + q² always add to 1?',
          'Yes. Together they cover every genotype in the population.'),
         ('If 1 in 2,500 people has a recessive condition', 'If 1 in 2,500 people has a recessive condition, how many are carriers?',
          'q = 0.02, so 2pq = 2 × 0.98 × 0.02 = 3.92%, about 1 in 26 people.'),
     ],
     faq_add=[('What is the chance that a known carrier has an affected child?',
               f'It depends on the partner. An unaffected partner from the general population is a carrier with probability 2q ÷ (1 + q), and two carriers have a 1 in 4 chance per pregnancy. For a condition affecting 1 in 2,500 people that is {pc25 * 100:.2f}% × 1/4, about {pc25 / 4 * 100:.2f}% or 1 in {round(4 / pc25)}.')],
     replace=[
         ('## How to use the Hardy' + EN + 'Weinberg equilibrium calculator',
          '## How to use the Hardy-Weinberg equilibrium calculator'),
         ('Hardy' + EN + 'Weinberg equilibrium holds only when:', 'Hardy-Weinberg equilibrium holds only when:'),
     ],
     before='## Where the calculation is used',
     body_add=f'''## Risk for a known carrier with an unaffected partner

Genetic counselling often starts from one person known to carry the allele. Their partner shows no sign of the condition, so the partner cannot be aa; among unaffected people the carrier share is 2pq ÷ (1 {chr(0x2212)} q²), which simplifies to 2q ÷ (1 + q). Two carriers have a 1 in 4 chance of an affected child in each pregnancy.

| Condition frequency (q²) | q | Partner is a carrier | Risk per pregnancy | About |
|---|---|---|---|---|
{rrows}
The partner risk is a little higher than the population carrier rate 2pq in the table above, because affected people are excluded. A negative carrier test on the partner lowers these figures further, by the detection rate of the test.
''')

# ======================================================================= GC content
g, cc, a, t = 120, 110, 140, 130
assert g + cc + a + t == 500 and (g + cc) / 500 == 0.46
assert round(64.9 + 41 * (230 - 16.4) / 500, 1) == 82.4 and round(69.3 + 0.41 * 46, 1) == 88.2
assert round(1.660 + 0.098 * 0.46, 3) == 1.705 and round(230 / 520 * 100, 1) == 44.2 and round(10 / 230, 3) == 0.043
# anhydrous nucleotide residue masses in DNA (g/mol); minus 61.96 for a 5'-OH, 3'-OH strand
W = dict(A=313.21, C=289.18, G=329.21, T=304.19)
ss = a * W['A'] + t * W['T'] + g * W['G'] + cc * W['C'] - 61.96
comp = t * W['A'] + a * W['T'] + cc * W['G'] + g * W['C'] - 61.96
ds = ss + comp
assert round(ss) == 154647
mrows = ''
for base in 'ACGT':
    mrows += f"| d{base}MP residue ({base}) | {W[base]:.2f} |\n"

edit('biology/gc-content', date=U,
     title='GC Content Calculator (DNA and RNA GC Percentage)',
     description=("Calculate the GC content of a DNA or RNA sequence from G, C, A and T counts, with primer, melting "
                  "temperature, GC skew and organism tables."),
     faq_replace=[
         ('Why does GC content matter?', 'Why does GC content matter?',
          'G-C pairs have three hydrogen bonds versus two for A-T, so GC-rich DNA is more stable and melts at a higher temperature.'),
         ('What is a typical GC content?', 'What is a typical GC content?',
          'About 40 to 42% for the human genome; bacteria range from under 25% to over 70%.'),
         ('What is a good GC content for primers?', 'What is a good GC content for primers?',
          '40 to 60%, with a G or C among the last bases at the 3′ end.'),
     ],
     faq_add=[('Can I get the molecular weight of DNA from the base counts?',
               f'Yes. Multiply each count by its nucleotide residue mass (A 313.21, C 289.18, G 329.21, T 304.19 g/mol), add them and subtract 61.96 for a strand with free 5′ and 3′ hydroxyl ends. The default 500 bases give {c(ss)} g/mol for one strand.')],
     replace=[
         ('- **PCR primers**: aim for 40' + EN + '60% GC,', '- **PCR primers**: aim for 40 to 60% GC,'),
         ('- **Stability**: G' + EN + 'C pairs form three hydrogen bonds and stack more strongly than A' + EN + 'T pairs,',
          '- **Stability**: G-C pairs form three hydrogen bonds and stack more strongly than A-T pairs,'),
     ],
     before='## Common mistakes',
     body_add=f'''## Molecular weight from the same base counts

The four counts also give the mass of the strand, which is needed to turn a DNA concentration in ng/µL into a molar concentration. Each base contributes the mass of its nucleotide residue inside the chain:

| Residue | Mass in the chain (g/mol) |
|---|---|
{mrows}
For the default counts, one strand weighs {a} × 313.21 + {t} × 304.19 + {g} × 329.21 + {cc} × 289.18 {chr(0x2212)} 61.96 = **{c(ss)} g/mol**. The complementary strand swaps A with T and G with C, giving {c(comp)} g/mol, so the double-stranded fragment is about **{c(ds)} g/mol**, close to the common shortcut of 500 × 617.96 + 36.04 = {c(500 * 617.96 + 36.04)} g/mol. GC-rich DNA is not heavier in general: G is the heaviest residue but C is the lightest, so a G-C pair ({W['G'] + W['C']:.2f}) and an A-T pair ({W['A'] + W['T']:.2f}) weigh almost the same.
''')
