"""Part C expansion (2026-12-04): 30 pages. No priority pages and no engineering/electrical/electronics pages qualified; the physics/chemistry/math/statistics backlog lines are all featured pages and were skipped. 30 pages from the top of the rest of the backlog (7 biology, 12 construction, 11 ecology). Assembled from five sections; edits applied in place by inplace.edit. Run once on the original files."""

# ======================================================================= SECTION _expand_c1.py
"""Expand (2026-12-04), section c1: biology/dna-copy-number, biology/exponential-population-growth,
biology/field-of-view, biology/gc-content, biology/bacterial-growth, biology/serial-dilution.
Rewrites each intro as 2 short paragraphs, adds a second worked scenario, practice notes, computed reference tables,
Common mistakes and FAQs. Every number is computed here from each page's default inputs and equations.
Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-04'
M = chr(0x2212)
NA = 6.02214076e23
SUP = str.maketrans('0123456789-', '⁰¹²³⁴⁵⁶⁷⁸⁹' + chr(0x207B))


def c(x, d=0):
    return f"{x:,.{d}f}"


def sci(x, d=2):
    e = math.floor(math.log10(abs(x)))
    m = x / 10 ** e
    if round(m, d) >= 10:
        m /= 10
        e += 1
    return f"{m:.{d}f} × 10{str(e).translate(SUP)}"


# ---------------------------------------------------------------- DNA copy number
m, bp = 10.0, 5000.0
cp = m * NA / (bp * 650 * 1e9)
pmol = m * 1000 / (bp * 650)
assert abs(cp - 1.853e9) < 1e6 and abs(pmol - 0.00308) < 5e-6
assert abs(pmol * 1e-12 * NA - cp) / cp < 1e-12
# qPCR standard from a 3 kb plasmid stock at 25 ng/uL
s_conc, s_bp = 25.0, 3000.0
s_cp = s_conc * NA / (s_bp * 650 * 1e9)
target = 1e7
dfac = s_cp / target
step2 = dfac / 10
v2 = 10 * step2 - 10
assert abs(s_cp - 7.72e9) < 1e7 and abs(dfac - 772) < 1
# same 10 ng, different nucleic acid types, length 5000
types = [('Double-stranded DNA', 'base pairs', 650), ('Single-stranded DNA', 'nucleotides', 330),
         ('Single-stranded RNA', 'nucleotides', 340)]
trows = ''
for name, u, mw in types:
    trows += f"| {name} | {mw} g/mol per {u[:-1]} | {sci(m * NA / (bp * mw * 1e9))} |\n"
ss_ratio = 650 / 330
# mass of one copy
one_copy_ag = bp * 650 / NA * 1e18
hum_pg = 3.1e9 * 650 / NA * 1e12
assert abs(hum_pg - 3.35) < 0.01
# 660 vs 650 difference
cp660 = m * NA / (bp * 660 * 1e9)

edit('biology/dna-copy-number', date=U,
     intro=("DNA copy number is the count of individual DNA molecules in a sample, worked out from its mass, its length in base pairs and Avogadro's number. "
            "This DNA copy number calculator converts nanograms to copies and to picomoles.\n\n"
            "Molecular biologists use it to set up qPCR and digital PCR standard curves, to dose plasmid for transfection and cloning, "
            "and to check how many genome copies a template input really contains."),
     phrase='DNA copy number calculator',
     body_add=f'''## The picomole result

The calculator also gives the amount in picomoles, pmol = ng × 1,000 ÷ (bp × 650). For the default 10 ng of a 5,000 bp plasmid that is **{pmol:.5f} pmol**. Multiplying by 6.022 × 10¹¹ molecules per pmol gives the same {sci(cp)} copies, so the two outputs are always consistent. Picomoles are the unit used for ligation and Gibson assembly ratios, while copies are the unit for qPCR.

## Worked example: preparing a top qPCR standard

A 3,000 bp plasmid stock measures {s_conc:.0f} ng/µL. Treating 1 µL as {s_conc:.0f} ng:

- Copies per µL = {s_conc:.0f} × 6.022 × 10²³ ÷ ({c(s_bp)} × 650 × 10⁹) = **{sci(s_cp)}**
- To reach a top standard of 10⁷ copies per µL the stock needs a {dfac:.0f}-fold dilution
- A practical route is 1:10 first, then 1:{step2:.1f} (for example 10 µL of the 1:10 dilution into {v2:.0f} µL of buffer)

From there, 10-fold steps give 10⁶, 10⁵ and so on down to about 10 copies per µL. Diluting in buffer that contains carrier, such as 10 ng/µL tRNA or yeast RNA, stops the lowest standards from sticking to the tube walls.

## Same mass, different nucleic acid

Copy number depends on the mass of one unit, so 10 ng of a 5,000 unit molecule gives quite different counts:

| Molecule | Average mass used | Copies in 10 ng (5,000 units) |
|---|---|---|
{trows}
Single strands weigh about half as much per unit, so the same mass holds roughly {ss_ratio:.1f} times as many molecules.

## How the input mass is measured

The calculation is only as good as the mass you enter. UV absorbance (A260 = 1 corresponds to about 50 µg/mL of dsDNA) also counts RNA, free nucleotides and degraded primers, so it tends to overestimate plasmid preps. Fluorescent dye assays specific to dsDNA read lower but closer to the true template amount. One copy of the default 5,000 bp plasmid weighs only about {one_copy_ag:.1f} attograms, and a haploid human genome about {hum_pg:.2f} pg, so small mass errors become large copy errors.

## Common mistakes

- **Using the vector size for an insert assay.** Copies depend on the length of the whole molecule. If a 500 bp insert sits in a 5,000 bp vector, enter 5,500 bp.
- **Entering ng/µL and reading the answer as total copies.** The result is copies in whatever volume the mass came from; 25 ng/µL gives copies per µL, not copies in the tube.
- **Mixing up 650 and 660 g/mol.** Using 660 gives {sci(cp660)} instead of {sci(cp)} for the default, a {(1 - 650 / 660) * 100:.1f}% difference. Pick one value and keep it for every standard in a series.
- **Quantifying with absorbance after an RNA-rich miniprep.** Untreated RNA inflates A260, so the calculated copies can be several times too high. Treat with RNase or use a dsDNA dye assay.
- **Using supercoiled plasmid as a standard.** The copy calculation is right, but supercoiled templates often amplify later in qPCR than linear targets. Linearising the plasmid before dilution gives a fairer curve.
''',
     faq_add=[('How do I convert pmol of DNA to copies?',
               f'Multiply by 6.022 × 10¹¹, the number of molecules in one picomole. The default {pmol:.5f} pmol of a 5,000 bp plasmid is {sci(cp)} copies.'),
              ('Should I linearise a plasmid before using it as a qPCR standard?',
               'It is recommended. The copy number per ng is the same for circular and linear forms, but supercoiled plasmid can amplify less efficiently in early cycles, which shifts the standard curve and overestimates unknowns.')],
     min_words=600)

# ---------------------------------------------------------------- Exponential population growth
N0, r, t = 500.0, 0.05, 10.0
N = N0 * math.exp(r * t)
td = math.log(2) / r
assert round(N) == 824 and abs(td - 13.86) < 0.01
lam = math.exp(r)
# invasive species scenario: 40 founders, r = 0.25 per year, years to reach 10,000
i0, ir, itarget = 40.0, 0.25, 10000.0
it = math.log(itarget / i0) / ir
itd = math.log(2) / ir
assert abs(it - 22.09) < 0.01
# from annual percent increase to r
R = 0.05
r_from_R = math.log(1 + R)
assert abs(r_from_R - 0.04879) < 1e-5
# projection table for the default, chart range 0 to 50
prow = ''
for yy in (0, 10, 20, 30, 40, 50):
    Ny = N0 * math.exp(r * yy)
    prow += f"| {yy} | {c(Ny)} | {Ny / N0:.2f}× |\n"
N50 = N0 * math.exp(r * 50)
# wrong entry: 5 typed as a fraction instead of percent
wrongN = N0 * math.exp(5 * t)
# births minus deaths
b_, d_ = 0.12, 0.07
assert abs((b_ - d_) - r) < 1e-12

edit('biology/exponential-population-growth', date=U,
     intro=("Exponential growth happens when a population increases in proportion to its current size, so it doubles at a steady interval. "
            "This exponential population growth calculator uses N = N₀ × e^(rt) to give the future population and the doubling time.\n\n"
            "Ecologists use it to project early growth of introduced or recovering species, microbiologists to model cultures, "
            "and students to understand why unchecked growth quickly becomes enormous."),
     phrase='exponential population growth calculator',
     body_add=f'''## Projection for the default population

With N₀ = 500 and r = 5% per year the calculator's chart runs from 0 to 50 years:

| Year | Population | Multiple of N₀ |
|---|---|---|
{prow}
Each 13.9 years the population doubles, so after 50 years, about 3.6 doubling times, it has grown to {c(N50)}, more than twelve times the start.

## Worked example: how long until an invasive species reaches 10,000

Forty animals are released on an island with no predators, and counts suggest r = 0.25 per year. Rearranging N = N₀ × e<sup>rt</sup> for time:

- t = ln(N ÷ N₀) ÷ r = ln({c(itarget)} ÷ {i0:.0f}) ÷ {ir} = **{it:.1f} years**
- Doubling time = ln 2 ÷ {ir} = **{itd:.2f} years**

So eight or nine doublings take a small founding group into the thousands within about two decades, which is why early control of invasive species is far cheaper than later control.

## Where r comes from

The intrinsic rate of increase is the per capita birth rate minus the per capita death rate. A population with {b_ * 100:.0f} births and {d_ * 100:.0f} deaths per 100 individuals per year has r = {r * 100:.0f}% per year, the default. Field ecologists estimate r from repeated censuses or mark and recapture surveys by fitting a straight line to ln(N) against time; the slope of that line is r. The finite rate of increase, λ = e<sup>r</sup>, is the multiplier per year: for the default λ = {lam:.4f}, a {(lam - 1) * 100:.2f}% increase each year.

## Common mistakes

- **Treating an annual percentage increase as r.** A population that grows by 5% each year has r = ln(1.05) = {r_from_R * 100:.2f}%, not 5%. Use r only for continuous growth.
- **Typing 5 as a fraction.** With the unit set to fraction, r = 5 means 500% per year, and 10 years gives {sci(wrongN)} animals instead of 824.
- **Mixing time units.** An r measured per month must be used with time in months, or converted (multiply by 12 for a yearly rate) before entering years.
- **Projecting far beyond the data.** A rate fitted over 5 years says little about year 50, when food, space or disease will have slowed growth.
- **Applying it to very small populations.** With only a few individuals, chance births and deaths dominate, so the smooth exponential curve can be badly wrong.
''',
     faq_add=[('How do I convert an annual percentage increase into the growth rate r?',
               f'Use r = ln(1 + annual increase). A population that rises by 5% every year has r = ln 1.05 = {r_from_R:.4f}, or {r_from_R * 100:.2f}% per year in this calculator.'),
              ('What is the finite rate of increase lambda?',
               f'Lambda is the factor by which the population multiplies each time unit, λ = e^r. For r = 5% per year, λ = {lam:.4f}. Lambda above 1 means growth, below 1 means decline.')],
     min_words=600)

# ---------------------------------------------------------------- Field of view
fn, obj, ep = 20.0, 40.0, 10.0
fov_mm = fn / obj
tot = obj * ep
assert fov_mm == 0.5 and tot == 400
area = math.pi * (fov_mm / 2) ** 2
cells_per_field = 30
dens = cells_per_field / area
assert abs(area - 0.19635) < 1e-5
arow = ''
for o in (4, 10, 20, 40, 60, 100):
    d_ = fn / o
    a_ = math.pi * (d_ / 2) ** 2
    arow += f"| {o}× | {d_ * 1000:,.0f} µm | {a_:.4f} mm² | {100 / a_:,.0f} |\n"
# wrong: using total magnification
wrong_fov = fn / tot * 1000
# scaling from low power
low_fov, low_obj = 4.5, 4.0
hi_fov = low_fov * low_obj / obj
assert abs(hi_fov - 0.45) < 1e-12
# auxiliary magnification 1.5x
aux_fov = fn / (obj * 1.5) * 1000
# measured FN from stage micrometer: 1.1 mm at 20x objective
fn_meas = 1.1 * 20
# camera sensor 2/3 inch, 11 mm diagonal, 0.5x adapter
cam_fov = 11 / (obj * 0.5) * 1000

edit('biology/field-of-view', date=U,
     intro=("The field of view is the diameter of the circle of specimen you see through a microscope, set by the eyepiece field number and the objective. "
            "This microscope field of view calculator divides the field number by the objective magnification and also gives total magnification.\n\n"
            "Biology students use it to estimate cell sizes, while lab and clinical staff use field area to turn counts per field into densities per mm²."),
     phrase='microscope field of view calculator',
     body_add=f'''## Worked example: from cells per field to cells per mm²

At the default 400× (field number 20, 40× objective) the field is {fov_mm * 1000:.0f} µm across. Its area is π × (0.25 mm)² = **{area:.4f} mm²**. If an average of {cells_per_field} cells is seen per field over several fields, the density is {cells_per_field} ÷ {area:.4f} = **{dens:.0f} cells per mm²**. The same method is used for pollen counts, sputum and urine sediments, and algae in water samples.

## Field area at each objective (field number 20)

| Objective | Field diameter | Field area | Fields to cover 100 mm² |
|---|---|---|---|
{arow}
Area falls with the square of magnification, so moving from 10× to 40× shows one sixteenth of the specimen area.

## Measuring the field number yourself

If the eyepiece is unmarked, lay a stage micrometer under a low-power objective and read the field diameter. A field of 1.1 mm with a 20× objective means a field number of 1.1 × 20 = {fn_meas:.0f} mm. Once the field is known at one objective, scale it for the others: a {low_fov} mm field at {low_obj:.0f}× becomes {low_fov} × {low_obj:.0f} ÷ {obj:.0f} = {hi_fov:.2f} mm at {obj:.0f}×. Microscopes with an intermediate magnification changer (for example 1.5×) divide the field again: 20 ÷ (40 × 1.5) = {aux_fov:.0f} µm.

## The camera sees a different field

A camera does not use the eyepiece field stop. Its field is the sensor size divided by the objective and the camera adapter magnification. An 11 mm diagonal sensor behind a 0.5× adapter at 40× sees a {cam_fov:.0f} µm diagonal, and because the sensor is rectangular its corners are cut off differently from the round eyepiece view.

## Common mistakes

- **Dividing by total magnification.** 20 ÷ 400 gives {wrong_fov:.0f} µm, ten times too small. The field number is already at the eyepiece's image plane, so divide by the objective only.
- **Assuming a stronger eyepiece narrows the view.** Swapping a 10×/20 eyepiece for a 15×/16 one narrows the field because the field number falls, not because of the 15×.
- **Mixing mm and µm.** The field number is in millimetres; 0.5 mm is 500 µm. Writing 0.5 µm makes every cell size a thousand times too small.
- **Counting cells on the edge twice.** When counting per field, include cells cut by only one half of the circle so that partial cells are not double counted across adjacent fields.
- **Ignoring tube lens or changer factors.** Stereo microscopes and some upright stands add their own magnification, which must go into the divisor.
''',
     faq_add=[('Does changing the eyepiece change the field of view?',
               'Only through its field number. Two eyepieces with the same field number give the same field of view at a given objective even if their magnifications differ; a wide-field eyepiece with a larger field number shows more of the specimen.'),
              ('How do I find the field area at 400×?',
               f'With a field number of 20 and a 40× objective the field diameter is 0.5 mm, so the area is π × 0.25² = {area:.4f} mm². Divide a count per field by this area to get a count per mm².')],
     min_words=600)

# ---------------------------------------------------------------- GC content
g, cC, a, tt = 120, 110, 140, 130
n = g + cC + a + tt
gc = (g + cC) / n
assert n == 500 and abs(gc - 0.46) < 1e-12
skew = (g - cC) / (g + cC)
# primer example
primer = 'AGCGTTACCGATGGCTAACT'
pg, pc, pa, pt = (primer.count(x) for x in 'GCAT')
pn = len(primer)
pgc = (pg + pc) / pn
wallace = 2 * (pa + pt) + 4 * (pg + pc)
assert pn == 20 and pg + pc + pa + pt == pn
assert abs(pgc - 0.5) < 1e-12 and wallace == 60
# Marmur-Doty and buoyant density
md = 69.3 + 0.41 * gc * 100
rho = 1.660 + 0.098 * gc
assert abs(md - 88.16) < 1e-9 and abs(rho - 1.70508) < 1e-9
trow = ''
for p in (30, 40, 46, 50, 60, 70):
    trow += f"| {p}% | {69.3 + 0.41 * p:.1f} °C | {1.660 + 0.098 * p / 100:.3f} g/cm³ |\n"
# N bases mistake: 500 + 20 N counted in total
gc_N = (g + cC) / (n + 20)

edit('biology/gc-content', date=U,
     intro=("GC content is the share of guanine and cytosine bases in a DNA or RNA sequence, expressed as a percentage of all bases. "
            "This GC content calculator adds the G, C, A and T (or U) counts to give the sequence length and the GC percentage.\n\n"
            "Molecular biologists check it when designing primers and probes, predicting melting temperature and sequencing difficulty, "
            "and comparing genomes, which range from under 20% to over 70% GC."),
     phrase='GC content calculator',
     body_add=f'''## Worked example: checking a primer

Take the 20-base primer 5′-{primer}-3′. Counting gives G = {pg}, C = {pc}, A = {pa} and T = {pt}, so GC = ({pg} + {pc}) ÷ {pn} = **{pgc * 100:.0f}%**, inside the usual 40 to 60% window. The quick Wallace rule, Tm = 2 × (A + T) + 4 × (G + C), gives 2 × {pa + pt} + 4 × {pg + pc} = **{wallace} °C**. It ends in T, so it has no 3′ GC clamp; moving the primer one or two bases along to end in G or C is often worth trying.

## GC skew

The counts also show which strand is richer in G. GC skew = (G {M} C) ÷ (G + C). For the default counts it is (120 {M} 110) ÷ 230 = **{skew:.3f}**. In bacterial genomes the skew changes sign at the origin and terminus of replication, so plotting it in windows along a chromosome is a classic way to locate the origin.

## Measuring GC content without a sequence

Before sequencing was routine, GC content was measured physically, and these relationships are still used to check samples:

- **Melting temperature** (Marmur and Doty, in 0.15 M NaCl plus 0.015 M sodium citrate): Tm = 69.3 + 0.41 × GC%. For 46% GC that is **{md:.1f} °C**.
- **Buoyant density in caesium chloride** (Schildkraut): ρ = 1.660 + 0.098 × GC fraction. For 46% GC, ρ = **{rho:.3f} g/cm³**.

| GC content | Tm (Marmur and Doty) | Buoyant density in CsCl |
|---|---|---|
{trow}
These formulas apply to long genomic DNA, not to short primers, whose Tm depends strongly on salt, primer concentration and nearest-neighbour stacking.

## Common mistakes

- **Counting ambiguous bases in the total.** Adding 20 N bases to the default 500 lowers GC to {gc_N * 100:.1f}% although no real base changed. Enter only G, C, A and T counts.
- **Counting both strands of double-stranded DNA.** Every G pairs with a C, so one strand gives the same GC percentage as the duplex. Doubling the counts does not change the answer but wastes effort.
- **Judging a primer by whole-gene GC.** A gene of 50% GC can contain a 20-base stretch at 75%. Check the primer sequence itself.
- **Forgetting local windows.** Overall GC can look normal while a 100 bp island near a promoter reaches 70% or more, which is what causes PCR dropouts and uneven sequencing coverage.
- **Reporting a fraction as a percentage.** 0.46 is 46%, not 0.46%. The calculator's unit menu switches between the two.
''',
     faq_add=[('Does it matter which DNA strand I count for GC content?',
               'No. Because G always pairs with C and A with T, both strands of a double-stranded molecule have the same GC percentage. The individual G and C counts swap between strands, which is what GC skew measures.'),
              ('What is GC skew?',
               f'GC skew is (G {M} C) ÷ (G + C) on one strand. With G = 120 and C = 110 it is {skew:.3f}. Plotted along a bacterial chromosome it switches sign at the replication origin and terminus.')],
     min_words=600)

# ---------------------------------------------------------------- Bacterial growth
B0, btd, bt = 1000.0, 20.0, 4 * 60.0
bg = bt / btd
BN = B0 * 2 ** bg
assert bg == 12 and BN == 4096000
mu = math.log(2) / (btd / 60)
k_ = 1 / (btd / 60)
assert abs(mu - 2.0794) < 1e-4
# time to reach a threshold: 100 cells to 1e6 with 30 min generation time
t0, tN, ttd = 100.0, 1e6, 30.0
tg = math.log2(tN / t0)
tt_h = tg * ttd / 60
assert abs(tg - 13.29) < 0.01 and abs(tt_h - 6.64) < 0.01
# generation time from two counts
c1, c2, dt = 2e4, 3.2e5, 120.0
gen = dt / math.log2(c2 / c1)
assert gen == 30
# table: 4 hours from 1,000 cells, different generation times
grow = ''
for gt in (15, 20, 30, 45, 60, 90):
    gg = bt / gt
    grow += f"| {gt} min | {gg:.1f} | {c(B0 * 2 ** gg)} |\n"
# lag phase mistake: 1 hour lag
lagN = B0 * 2 ** ((bt - 60) / btd)

edit('biology/bacterial-growth', date=U,
     intro=("Bacteria reproduce by binary fission, so during exponential growth the population doubles once every generation time. "
            "This bacterial growth calculator uses N = N₀ × 2^(t ÷ generation time) to give the number of generations and the final cell count.\n\n"
            "Microbiology students, food safety staff and fermentation scientists use it to predict how fast a culture or a contamination will grow "
            "and when it will cross a critical count."),
     phrase='bacterial growth calculator',
     body_add=f'''## Worked example: time to reach a threshold

A chilled food is contaminated with {t0:.0f} cells and then left warm, where the organism has a 30-minute generation time. How long until it reaches 10⁶ cells?

- Generations needed = log₂({c(tN)} ÷ {t0:.0f}) = **{tg:.2f}**
- Time = {tg:.2f} × 30 min = **{tt_h:.2f} hours**

In the calculator, enter the starting and final population and the generation time and leave time blank. In practice a lag phase of an hour or more comes first, so the real time is longer, but the exponential estimate is the cautious one.

## Growth rate constants

Generation time can be expressed as a rate. The growth rate constant k = 1 ÷ generation time is the number of doublings per hour: {k_:.0f} per hour for 20 minutes. The specific growth rate used in bioprocess models is µ = ln 2 ÷ generation time = **{mu:.3f} per hour** for the same culture. Both describe the same curve, so check which one a paper or datasheet quotes before comparing.

## Effect of generation time over 4 hours

Starting from the default 1,000 cells:

| Generation time | Generations in 4 h | Cells after 4 h |
|---|---|---|
{grow}
A change from 30 to 20 minutes, a typical gain from warmer incubation, multiplies the 4-hour count by 16.

## Finding generation time from two counts

Rearranged, generation time = elapsed time ÷ log₂(N ÷ N₀). If a culture rises from {sci(c1, 1)} to {sci(c2, 1)} CFU/mL in 2 hours, that is log₂ 16 = 4 generations, so the generation time is **{gen:.0f} minutes**. Take both samples well inside the log phase, and for optical density stay below about 0.4 to 0.5 at 600 nm, where OD is still roughly proportional to cell number.

## Common mistakes

- **Ignoring the lag phase.** If the default culture needs 1 hour to adapt, only 3 hours of doubling remain and it reaches {c(lagN)} cells, one eighth of the 4,096,000 predicted.
- **Mixing minutes and hours by hand.** 4 hours ÷ 20 minutes is 12 generations, not 0.2. The unit menus handle this, but hand calculations often go wrong here.
- **Confusing generation time with µ.** A specific growth rate of 2.08 per hour is a 20-minute generation time, not 2.08 hours.
- **Reading OD outside its linear range.** Above about OD 0.5 the reading underestimates cell number and the culture appears to slow down early.
- **Counting chains or clumps as single cells.** Streptococci and staphylococci form groups, so a colony count (CFU) can be several times lower than the true cell count.
''',
     faq_add=[('How do I calculate generation time from two plate counts?',
               f'Divide the time between samples by log₂ of the ratio of counts. A rise from 2 × 10⁴ to 3.2 × 10⁵ CFU/mL in 120 minutes is 4 doublings, so the generation time is {gen:.0f} minutes.'),
              ('What is the difference between generation time and specific growth rate?',
               f'Generation time is how long one doubling takes; the specific growth rate µ = ln 2 ÷ generation time is the continuous rate. A 20-minute generation time equals µ = {mu:.3f} per hour.')],
     min_words=600)

# ---------------------------------------------------------------- Serial dilution
S0, f, nstep = 1e8, 10.0, 6
DF = f ** nstep
C = S0 / DF
assert DF == 1e6 and C == 100
# target scenario: 2.5e9 CFU/mL to below 1,000 per mL with 10-fold steps
z0, ztarget = 2.5e9, 1000.0
zn_exact = math.log10(z0 / ztarget)
zn = math.ceil(zn_exact)
zC = z0 / 10 ** zn
assert zn == 7 and zC == 250
# with 1:5 steps
fn5 = math.ceil(math.log(z0 / ztarget) / math.log(5))
zC5 = z0 / 5 ** fn5
# transfer volumes for 1 mL final
vrow = ''
for ff in (2, 3, 4, 5, 10, 20, 100):
    vt = 1000 / ff
    vrow += f"| 1:{ff} | {vt:,.1f} µL | {1000 - vt:,.1f} µL | {c(ff ** 6)} |\n"
# error propagation, 2% systematic per step, 6 steps
sys_err = (1.02 ** nstep - 1) * 100
rnd_err = math.sqrt(nstep) * 2
assert abs(sys_err - 12.6) < 0.05 and abs(rnd_err - 4.9) < 0.05
# 1 part + 10 parts mistake
wrongDF = 11 ** nstep
wrongC = S0 / wrongDF

edit('biology/serial-dilution', date=U,
     intro=("A serial dilution lowers a concentration in equal steps, each one diluting the previous tube by the same factor, such as 1:10. "
            "This serial dilution calculator gives the total dilution factor and the final concentration from the starting concentration, step factor and number of steps.\n\n"
            "Microbiologists use it to bring cultures into a countable range, and lab staff use it to build standard curves for qPCR, ELISA and MIC tests."),
     phrase='serial dilution calculator',
     body_add=f'''## Worked example: how many steps to reach a target

An overnight culture holds about {sci(z0, 1)} CFU/mL and you want a tube below 1,000 per mL for plating. With 10-fold steps:

- Steps needed = log₁₀({sci(z0, 1)} ÷ {c(ztarget)}) = {zn_exact:.2f}, so round up to **{zn} steps**
- Final concentration = {sci(z0, 1)} ÷ 10⁷ = **{zC:.0f} per mL**, giving about {zC * 0.1:.0f} colonies from 0.1 mL

With 1:5 steps the same target needs {fn5} steps and ends at {zC5:.0f} per mL. Larger steps use fewer tubes; smaller steps give finer coverage of a concentration range, which suits standard curves.

## Transfer volumes for a 1 mL final volume

| Step | Sample transferred | Diluent | Total dilution after 6 steps |
|---|---|---|---|
{vrow}
Very large steps such as 1:100 mean pipetting 10 µL, where a small volume error matters more. For those, 20 µL into 1,980 µL is more reliable than 10 µL into 990 µL.

## How accurate is a long series?

Errors compound. If a pipette consistently delivers 2% too much sample at each 1:10 step, the final tube of the default six-step series is {sys_err:.1f}% more concentrated than calculated (1.02⁶). Random errors of 2% per step partly cancel and add to about √6 × 2% = {rnd_err:.1f}%. Plating replicates and using two consecutive dilutions that both fall in the countable range is the usual check.

## Common mistakes

- **Reading 1:10 as 1 part plus 10 parts.** Adding 100 µL to 1,000 µL is a 1:11 step. Over six steps that gives {c(wrongDF)}-fold instead of 10⁶, and a true final concentration of {wrongC:.0f} per mL instead of 100.
- **Forgetting the plated volume.** Colonies from 0.1 mL must be divided by 0.1 as well as by the dilution, or the result is ten times too low.
- **Sign errors in the exponent.** A 10⁻⁶ dilution means the sample is one millionth as concentrated; the original is the count multiplied by 10⁶, not divided.
- **Not mixing before the next transfer.** Cells settle quickly, and an unmixed tube carries forward a sample that is too dilute or too rich.
- **Counting the diluent volume as the step factor.** In a 1:5 step with 200 µL sample and 800 µL diluent, the factor is 1,000 ÷ 200 = 5, not 800 ÷ 200 = 4.
''',
     faq_add=[('How many dilution steps do I need to reach a target concentration?',
               f'Divide the starting concentration by the target, take the logarithm to the base of the step factor and round up. Going from 2.5 × 10⁹ to below 1,000 per mL with 10-fold steps needs log₁₀(2.5 × 10⁶) = {zn_exact:.2f}, so {zn} steps.'),
              ('How accurate is a serial dilution?',
               f'Each step adds its own pipetting error. A consistent 2% over-delivery per step builds to about {sys_err:.1f}% after six steps, while random 2% errors add to roughly {rnd_err:.1f}%. Calibrated pipettes and replicate plates keep this small.')],
     min_words=600)

print('done', len(__import__('inplace').DONE))

# ======================================================================= SECTION _expand_c2.py
"""Expand (2026-12-04), section c2: biology/primer-tm, construction/mortar-mix, construction/drywall,
construction/square-footage, construction/board-feet, construction/gravel.
Rewrites each intro as 2 short paragraphs, adds a second worked scenario, practice notes, computed reference
tables, Common mistakes and FAQs. Every number is computed here from each page's equations; the default-input
results already shown on each page are re-checked with asserts. Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-04'
M = chr(0x2212)


def c(x, d=0):
    return f"{x:,.{d}f}"


# ---------------------------------------------------------------- Primer Tm
def wallace(a, t, g, cc):
    return 2 * (a + t) + 4 * (g + cc)


def basic(a, t, g, cc):
    return 64.9 + 41 * (g + cc - 16.4) / (a + t + g + cc)


# defaults (already worked on the page): 5 of each base
assert wallace(5, 5, 5, 5) == 60 and round(basic(5, 5, 5, 5), 1) == 51.8
# new scenario: a forward and reverse primer pair
fA, fT, fG, fC = 6, 7, 5, 6      # 24-mer forward primer
rA, rT, rG, rC = 4, 5, 6, 5      # 20-mer reverse primer
fN, rN = fA + fT + fG + fC, rA + rT + rG + rC
fW, rW = wallace(fA, fT, fG, fC), wallace(rA, rT, rG, rC)
fB, rB = basic(fA, fT, fG, fC), basic(rA, rT, rG, rC)
fgc, rgc = (fG + fC) / fN, (rG + rC) / rN
assert (fN, rN, fW, rW) == (24, 20, 70, 62)
assert round(fB, 1) == 55.7 and round(rB, 1) == 53.8
# tailed primer: 20 binding bases (the reverse primer above) plus an 8 base tail GAATTCGC (A2 T2 G2 C2)
tW = wallace(rA + 2, rT + 2, rG + 2, rC + 2)
tB = basic(rA + 2, rT + 2, rG + 2, rC + 2)
assert tW == 86
# table: 50% GC primers of increasing length
prow = ''
for n in (14, 16, 18, 20, 22, 24, 26, 30):
    h = n / 2
    w_ = wallace(h / 2, h / 2, h / 2, h / 2)
    b_ = basic(h / 2, h / 2, h / 2, h / 2)
    prow += f"| {n} | {w_:.0f} °C | {b_:.1f} °C | {w_ - b_:.1f} °C |\n"
gap14 = wallace(3.5, 3.5, 3.5, 3.5) - basic(3.5, 3.5, 3.5, 3.5)
gap30 = wallace(7.5, 7.5, 7.5, 7.5) - basic(7.5, 7.5, 7.5, 7.5)
assert gap14 < gap30

edit('biology/primer-tm', date=U,
     intro=("A primer's melting temperature (Tm) is the temperature at which half of the primer is bound to its target DNA. "
            "This primer Tm calculator gives the Wallace rule and basic GC formula estimates from the base counts, plus GC content and a starting annealing temperature.\n\n"
            "Molecular biologists, students and core lab staff use it to check new primers, match forward and reverse pairs and choose the first annealing temperature for a PCR or a gradient run."),
     phrase='primer Tm calculator',
     body_add=f'''## Worked example: matching a primer pair

Suppose the forward primer is a {fN}-mer with {fA} A, {fT} T, {fG} G and {fC} C, and the reverse primer is a {rN}-mer with {rA} A, {rT} T, {rG} G and {rC} C.

| | Forward ({fN} nt) | Reverse ({rN} nt) |
|---|---|---|
| GC content | {fgc * 100:.1f}% | {rgc * 100:.1f}% |
| Wallace rule Tm | {fW} °C | {rW} °C |
| Basic GC formula Tm | {fB:.1f} °C | {rB:.1f} °C |

By the Wallace rule the pair looks badly mismatched, {fW - rW} °C apart, because that rule adds 2 or 4 °C for every base and so rewards the longer primer heavily. The basic GC formula, which divides by length, puts them only {fB - rB:.1f} °C apart. A better match on the Wallace numbers would come from trimming about two bases from the 5′ end of the forward primer, but for a {fN}-mer the length-corrected estimate is the more realistic one. Either way, start the gradient a few degrees below the lower Tm of the pair.

## Why the two formulas drift apart with length

For primers with exactly 50% GC the gap between the two estimates grows steadily with length:

| Length (nt) | Wallace rule | Basic GC formula | Difference |
|---|---|---|---|
{prow}
At {14} bases the two agree within {gap14:.1f} °C, but at 30 bases the Wallace rule is {gap30:.1f} °C higher. The Wallace rule was worked out for short oligonucleotide probes hybridised in high salt (about 0.9 M NaCl), while the basic GC formula assumes roughly 50 mM Na⁺ and 50 nM primer, which is closer to a PCR buffer. Above about 20 bases, trust the basic GC or a nearest-neighbour value more.

## Primers with a 5′ tail

Cloning primers often carry a restriction site or adapter on the 5′ end. Only the template-matching part binds in the first cycles, so calculate Tm from that part alone. Adding an 8-base tail with 2 of each base to the {rN}-mer above raises its Wallace Tm from {rW} °C to {tW} °C and its basic GC Tm from {rB:.1f} °C to {tB:.1f} °C, figures that only apply once the tail has been copied into the product. A common approach is a few cycles at the lower annealing temperature, then the rest at a higher one.

## Common mistakes

- **Adding both primers together.** Enter one primer at a time. Summing the bases of a pair gives a meaningless Tm far above either primer.
- **Counting the tail.** Restriction sites, tags and adapters do not bind the template in cycle one, so including them overstates the useful Tm.
- **Using the Wallace rule on long oligos.** For 30-mers it runs about {gap30:.0f} °C above the basic GC estimate, which can push the annealing step so high that nothing amplifies.
- **Ignoring degenerate bases.** An R, Y or N position is not a fixed base. Count it as the weaker option (A or T) for a cautious estimate.
- **Treating the result as exact.** Mg²⁺, dNTP and primer concentrations, and the polymerase buffer, all shift the real Tm, so confirm with a gradient.
''',
     faq_add=[('Should I include the restriction site tail when calculating primer Tm?',
               'Not for choosing the first annealing temperature. Only the part that matches the template binds in the early cycles, so calculate Tm from that portion. After a few cycles the whole primer matches the product, which is why some protocols raise the annealing temperature after 3 to 5 cycles.'),
              ('Why does my longer primer show a much higher Wallace Tm?',
               f'The Wallace rule adds 2 °C per A or T and 4 °C per G or C with no correction for length, so every extra base raises it. A {fN}-mer and a {rN}-mer can look {fW - rW} °C apart by that rule yet only {fB - rB:.1f} °C apart by the basic GC formula.')],
     min_words=600)

# ---------------------------------------------------------------- Mortar mix
DRY, RHO, BAG = 1.33, 1440.0, 50.0


def mortar(vw, s):
    vd = vw * DRY
    vc = vd / (1 + s)
    return vd, vc, vc * RHO / BAG, vc * s


# default: 1 m3 at 1:4 (already worked on the page)
d0 = mortar(1, 4)
assert round(d0[2], 1) == 7.7 and round(d0[3], 3) == 1.064
# brickwork geometry: 190 x 90 x 90 mm bricks with 10 mm joints
bl, bw, bh, j = 0.190, 0.090, 0.090, 0.010
nb = 1 / ((bl + j) * (bw + j) * (bh + j))
vb = nb * bl * bw * bh
vm = 1 - vb
assert round(nb) == 500 and abs(vm - 0.2305) < 1e-4
wall = 6.0
wet = round(wall * vm, 2)
assert wet == 1.38
bd, bc, bbags, bs = mortar(wet, 6)
assert round(bbags, 1) == 7.6 and round(bs, 3) == 1.573
bag_l = BAG / RHO * 1000
assert round(bag_l, 1) == 34.7
# bulked sand
bulk = 0.25
lean = 4 / (1 + bulk)
# cement per m3 of wet mortar in kg for each ratio
mrow = ''
for s in (3, 4, 5, 6, 8):
    vd, vc, bg, vs = mortar(1, s)
    mrow += f"| 1 : {s} | {vc * RHO:.0f} kg | {bg:.1f} | {vs * 1000:.0f} L ({vs:.3f} m³) | {s * 1.0:.0f} |\n"
# 1.27 factor comparison
alt = mortar(1, 4)[2] * 1.27 / 1.33

edit('construction/mortar-mix', date=U,
     intro=("Mortar is the cement and sand paste that binds bricks, blocks and plaster, and its mix ratio sets how much of each you need. "
            "This mortar calculator converts a wet mortar volume into dry volume, 50 kg cement bags and sand for any 1:s cement to sand ratio.\n\n"
            "Masons, site engineers and estimators use it to order materials for brickwork and plastering, and homeowners use it to check a quote before buying cement."),
     phrase='mortar calculator',
     body_add=f'''## Worked example: mortar for brickwork

Brickwork quantities are usually given in cubic metres of wall, so first find how much of that is mortar. With 190 × 90 × 90 mm bricks and 10 mm joints, each brick plus its share of joint occupies 200 × 100 × 100 mm, so 1 m³ of wall holds **{nb:.0f} bricks**. The bricks themselves fill {vb:.4f} m³, leaving **{vm:.4f} m³ of mortar** per m³ of wall (solid bricks, no frog).

For {wall:.0f} m³ of wall in 1 : 6 mortar, the wet volume is {wall:.0f} × {vm:.4f} = {wet:.2f} m³. Entering {wet:.2f} m³ and 6 gives:

- Dry volume = {wet:.2f} × 1.33 = **{bd:.4f} m³**
- Cement = {bd:.4f} ÷ 7 = {bc:.4f} m³ = **{bbags:.1f} bags** of 50 kg
- Sand = {bc:.4f} × 6 = **{bs:.3f} m³**

Bricks with a frog, broken bricks and uneven joints use more, so many estimators allow an extra 10 to 15% on top.

## Cement and sand per cubic metre of wet mortar

| Mix | Cement | 50 kg bags | Sand | Sand bag-volumes per bag |
|---|---|---|---|---|
{mrow}
The last column is how the mix is batched on site: one 50 kg bag is about {bag_l:.1f} litres, so a gauge box of that size filled with sand four times for a 1 : 4 mix matches the ratio better than counting shovels.

## Batching in practice

Sand is measured by volume, and damp sand bulks up. If the sand has bulked by {bulk * 100:.0f}%, four boxes of it hold only {lean:.1f} boxes of dry sand, so a nominal 1 : 4 mix becomes about 1 : {lean:.1f} and is richer than intended; the opposite error, measuring dry sand for a mix designed on damp sand, gives a lean mix. Keep the sand covered and use the same box for both materials.

Some textbooks use a dry volume factor of 1.27 instead of 1.33. For 1 m³ of 1 : 4 mortar that gives {alt:.1f} bags instead of {d0[2]:.1f}, so check which factor a bill of quantities assumes before comparing figures.

## Common mistakes

- **Applying the 1.33 factor twice.** Enter the wet volume. If you already have a dry volume, divide it by 1.33 first.
- **Using wall volume as mortar volume.** Only about {vm * 100:.0f}% of solid brickwork is mortar; the rest is brick.
- **Ignoring sand bulking.** Damp sand measured by the box changes the real ratio by a fifth or more.
- **Retempering stiff mortar.** Adding water to mortar that has started to set weakens it; mix smaller batches instead.
- **Forgetting wastage.** Droppings and uneven surfaces typically add 10 to 15%, more for rough plaster backgrounds.
''',
     faq_add=[('How much mortar is needed for 1 m³ of brickwork?',
               f'With 190 × 90 × 90 mm bricks and 10 mm joints, 1 m³ of wall holds about {nb:.0f} bricks and {vm:.2f} m³ of wet mortar. In 1 : 6 that is about {mortar(vm, 6)[2]:.2f} bags of cement. Allow 10 to 15% extra for frogs and wastage.')],
     min_words=600)

# ---------------------------------------------------------------- Drywall
FT2 = 0.09290304


def sheets(area_m2, sa, w=0.10):
    return math.ceil(area_m2 * (1 + w) / sa)


assert sheets(60, 2.88) == 23
# 12 x 14 ft room, 8 ft walls, walls and ceiling
rl, rw, rh = 12, 14, 8
walls = 2 * (rl + rw) * rh
ceil_ = rl * rw
tot = walls + ceil_
assert (walls, ceil_, tot) == (416, 168, 584)
door = 3 * 80 / 12
win = 2 * (3 * 4)
net = tot - door - win
s48 = sheets(tot * FT2, 4.4594)
s32 = sheets(tot * FT2, 2.9729)
s48n = sheets(net * FT2, 4.4594)
assert (s48, s32) == (14, 21)
r48 = tot * 1.1 / 48
r32 = tot * 1.1 / 32
# table of sheets by area and sheet size
drow = ''
for a in (20, 40, 60, 80, 100, 150):
    drow += f"| {a} m² | {sheets(a, 2.88)} | {sheets(a, 1.62)} | {sheets(a, 2.9729)} | {sheets(a, 4.4594)} |\n"
# 9 ft wall hung horizontally with 4 ft sheets
strip = 9 - 2 * 4

edit('construction/drywall', date=U,
     intro=("Drywall, also called plasterboard or gypsum board, is sold in standard sheets that are fixed to studs and joists. "
            "This drywall calculator turns the wall and ceiling area into a sheet count for the chosen sheet size, with a waste allowance, rounded up to whole sheets.\n\n"
            "Builders, renovators and DIYers use it to order board for a room, compare metric and imperial sheet sizes and check a supplier quote before delivery."),
     phrase='drywall calculator',
     body_add=f'''## Worked example: a 12 × 14 ft room in imperial sheets

A {rl} × {rw} ft room with {rh} ft walls has {walls} ft² of wall and {ceil_} ft² of ceiling, **{tot} ft²** in all. With 10% waste:

- 4 × 12 ft sheets: {tot} × 1.1 ÷ 48 = {r48:.2f}, so **{s48} sheets**
- 4 × 8 ft sheets: {tot} × 1.1 ÷ 32 = {r32:.2f}, so **{s32} sheets**

The 4 × 8 result sits just above 20, so it rounds up to {s32}; one less sheet is realistic if the offcuts are used carefully. Taking out a {door:.1f} ft² door and two 3 × 4 ft windows leaves {net:.0f} ft², which needs {s48n} sheets of 4 × 12, so on a room this size the openings save little once waste is allowed for.

## Sheets by area and sheet size (10% waste)

| Area | 2400 × 1200 | 1800 × 900 | 4 × 8 ft | 4 × 12 ft |
|---|---|---|---|---|
{drow}
## Planning the layout, not just the area

Area gives the minimum count, but the sheet length decides how many joints you tape. On walls up to 8 ft (2.4 m) high, two sheets hung horizontally cover the height with one long joint at a comfortable working height. A 9 ft wall hung the same way leaves a {strip} ft strip, which is why 54 in wide board or a 1.2 m by 2.7 m sheet is often used for taller walls. Ceilings are usually boarded first with the longest sheet that can be handled, running across the joists so the ends land on framing.

On ceilings with framing at 600 mm (24 in) centres, standard 12.5 mm (1/2 in) board can sag; use sag-resistant ceiling board or thicker board as the manufacturer specifies.

## Common mistakes

- **Using floor area.** Walls are perimeter × height. A {rl} × {rw} ft floor is {ceil_} ft², but its walls are {walls} ft².
- **Forgetting the ceiling or the closets.** Count every surface that gets board, including closet interiors and soffits.
- **Mixing units.** Enter the area in the same unit system the sheet size is listed in, or let the calculator convert it; 32 ft² is 2.97 m², not 2.88 m².
- **Too little waste on cut-up rooms.** Stairwells, dormers and many windows need 15% or more rather than 10%.
- **Ignoring wall height.** Walls taller than two sheet widths create narrow strips and extra joints, so plan sheet orientation before ordering.
''',
     faq_add=[('Should drywall be hung horizontally or vertically?',
               'On residential walls up to about 8 ft (2.4 m) high, horizontal hanging is common because it gives fewer feet of joint and puts the long seam at a height that is easy to tape. Vertical hanging is often used on commercial steel framing and where fire-rated assemblies call for edges to land on studs.')],
     min_words=600)

# ---------------------------------------------------------------- Square footage
SQM = 0.09290304
L0, W0, P0 = 12, 15, 3.5
A0 = L0 * W0
assert A0 == 180 and round(A0 * P0, 2) == 630.00 and round(A0 * SQM, 1) == 16.7
# L-shaped room: 12 x 15 main + 6 x 8 alcove
aL = 12 * 15 + 6 * 8
waste = 0.10
aLw = aL * (1 + waste)
pr = 4.25
costL = aLw * pr
assert aL == 228 and abs(aLw - 250.8) < 1e-9 and round(costL, 2) == 1065.90
# per m2 price conversion table
qrow = ''
for p in (1, 2.5, 3.5, 5, 10, 25):
    qrow += f"| {p:.2f} | {p / SQM:.2f} |\n"
per_m2 = P0 / SQM
wrong = A0 / 3.28084
# inches mistake: 12 ft 6 in read as 12.6
wrong_in = 12.6 * 10.3
right_in = 12.5 * 10.25

edit('construction/square-footage', date=U,
     intro=("Square footage is the floor area of a room or building in square feet, found by multiplying length by width. "
            "This square footage calculator gives the area in ft² or m² and multiplies it by a price per square foot to show the total cost.\n\n"
            "Homeowners, flooring and painting contractors, landlords and buyers use it to price materials, compare quotes and check listed floor areas against their own tape measurements."),
     phrase='square footage calculator',
     body_add=f'''## Worked example: an L-shaped room with waste

An L-shaped living area is a 12 × 15 ft main space with a 6 × 8 ft alcove. Split it into two rectangles:

- 12 × 15 = 180 ft² and 6 × 8 = 48 ft², so the floor is **{aL} ft²** ({aL * SQM:.1f} m²)
- Add {waste * 100:.0f}% for cutting waste: {aL} × 1.10 = **{aLw:.1f} ft²** to buy
- At {pr:.2f} per ft² the material costs {aLw:.1f} × {pr:.2f} = **{costL:,.2f}**

To check it in the calculator, enter 12 and 19 ft (a 12 × 19 ft rectangle has the same 228 ft²) with the price, then add the waste to the result.

## How floor area is measured

Measure wall to wall at floor level, to the nearest inch, and record each rectangle separately. For flooring include closets and the area under appliances that will sit on the new floor. For a house, the ANSI Z765 standard used by many US appraisers counts finished, heated area measured to the outside of exterior walls; it excludes garages, reports below-grade space separately and only counts sloped-ceiling areas where the ceiling is at least 5 ft high. Listing figures and your tape measure can therefore differ by several percent.

## Price per square foot and per square metre

The default rate of {P0:.2f} per ft² equals {per_m2:.2f} per m², because 1 m² is {1 / SQM:.3f} ft².

| Price per ft² | Price per m² |
|---|---|
{qrow}
## Common mistakes

- **Mixing feet and inches.** 12 ft 6 in is 12.5 ft, not 12.6. A 12 ft 6 in × 10 ft 3 in room entered as 12.6 × 10.3 gives {wrong_in:.1f} ft² instead of {right_in:.1f} ft².
- **Converting area with the length factor.** Divide square feet by 10.764 to get m², not by 3.281. Dividing 180 ft² by 3.281 gives {wrong:.1f}, a meaningless figure.
- **Adding instead of multiplying.** Length plus width gives half the perimeter, which is what you need for baseboard, not flooring.
- **Pricing net area only.** Flooring, tile and carpet need 5 to 15% extra for cuts and pattern matching.
- **Comparing different area definitions.** Carpet, built-up and super built-up areas differ, so a price per square foot is only comparable on the same basis.
''',
     faq_add=[('How do I convert a price per square metre to a price per square foot?',
               f'Divide the price per m² by 10.764, because one square metre is 10.764 square feet. For example, {per_m2:.2f} per m² is {P0:.2f} per ft². To go the other way, multiply by 10.764.')],
     min_words=600)

# ---------------------------------------------------------------- Board feet
def bfeet(t, w, l, q):
    return t * w * l / 12 * q


assert bfeet(2, 6, 8, 10) == 80 and bfeet(2, 6, 8, 10) * 4.5 == 360
# tabletop from 4/4 cherry
ct, cw, cl, cq, cp = 1.0, 7.5, 7, 6, 9.25
cbf = bfeet(ct, cw, cl, cq)
ccost = cbf * cp
assert cbf == 26.25 and round(ccost, 2) == 242.81
yield_ = 0.70
need = cbf / yield_
# 4/4 boards planed to 3/4 in are still charged as 1 in
plan_bf = bfeet(0.75, cw, cl, cq)
# per 8 ft board by quarter thickness and width
brow = ''
for th, lab in ((1.0, '4/4'), (1.25, '5/4'), (1.5, '6/4'), (2.0, '8/4')):
    brow += f"| {lab} ({th:g} in) | " + ' | '.join(f"{bfeet(th, wd, 8, 1):.2f}" for wd in (4, 6, 8, 10)) + ' |\n'
# linear foot comparison for 2x6
lf = 3.00
pbf = lf / (2 * 6 / 12)
# metric
bf_m3 = 0.0254 * 0.3048 * 0.3048
assert abs(1 / bf_m3 - 423.776) < 1e-3

edit('construction/board-feet', date=U,
     intro=("A board foot is a volume of wood 1 inch thick, 12 inches wide and 1 foot long, the standard unit for pricing lumber in the US and Canada. "
            "This board feet calculator multiplies thickness, width, length and piece count, then applies a price per board foot.\n\n"
            "Woodworkers, furniture makers, framers and lumber yard staff use it to price hardwood orders, compare quotes and plan how much stock a project needs."),
     phrase='board feet calculator',
     body_add=f'''## Worked example: hardwood for a tabletop

A tabletop needs six boards of 4/4 cherry, each {cw} in wide and {cl} ft long, at {cp:.2f} per board foot:

- Board feet = {ct:g} × {cw} × {cl} ÷ 12 × {cq} = **{cbf:.2f}**
- Cost = {cbf:.2f} × {cp:.2f} = **{ccost:.2f}**

Rough hardwood is charged on its rough thickness. After planing to 3/4 in the same boards hold only {plan_bf:.2f} board feet of finished wood, but you still pay for {cbf:.2f}. If only about {yield_ * 100:.0f}% of rough stock ends up as clear, usable wood after removing checks, knots and snipe, buy about {need:.1f} board feet for this top.

## Board feet per 8 ft hardwood board

| Thickness | 4 in wide | 6 in wide | 8 in wide | 10 in wide |
|---|---|---|---|---|
{brow}
## How lumber is tallied in practice

Hardwood usually arrives in random widths and lengths, so dealers measure each board and add up the results on a tally sheet rather than counting identical pieces. Width is generally taken to the nearest inch and length in whole feet, so a tally can differ slightly from your own exact measurements. Softwood framing is priced on nominal sizes, so a 2 × 6 counts as 2 × 6 even though it measures about 1½ × 5½ in.

When a yard quotes per linear foot, convert to compare: a 2 × 6 at {lf:.2f} per linear foot is {lf:.2f} ÷ (2 × 6 ÷ 12) = **{pbf:.2f} per board foot**. In metric, one board foot is {bf_m3 * 1000:.3f} litres, so one cubic metre is {1 / bf_m3:.1f} board feet.

## Common mistakes

- **Entering length in inches.** Length goes in feet. A 96 in board entered as 96 gives twelve times too many board feet; enter 8.
- **Using planed thickness for rough stock.** A 4/4 board is billed as 1 in thick even if it is sold surfaced to about 13/16 in.
- **Forgetting the piece count.** The formula gives board feet per board until multiplied by the number of pieces.
- **Comparing linear-foot and board-foot prices directly.** Convert one to the other first, using the nominal thickness and width.
- **Ordering the exact net amount.** Furniture work often loses 30% or more to defects and offcuts; framing typically needs 10 to 15% extra.
''',
     faq_add=[('How do I estimate board feet in a log?',
               'Log volume is estimated with a log rule such as Doyle, Scribner or International 1/4 inch, which use the small-end diameter and length to predict sawn yield. The rules give different answers, and Doyle is known to underestimate small logs, so ask which rule a buyer or sawmill uses.')],
     min_words=600)

# ---------------------------------------------------------------- Gravel
YD3 = 0.764554858
FT = 0.3048
# defaults (already worked on the page): 10 x 3 m, 75 mm, 1600 kg/m3
V0 = 10 * 3 * 0.075
assert abs(V0 - 2.25) < 1e-12 and round(V0 / YD3, 2) == 2.94 and abs(V0 * 1600 - 3600) < 1e-9
# imperial driveway 60 x 12 ft, 4 in deep, crushed stone
gl, gw, gd = 60, 12, 4
ft3 = gl * gw * gd / 12
gV = ft3 * FT ** 3
gyd = gV / YD3
gkg = gV * 1600
glb = gkg / 0.45359237
gst = glb / 2000
assert ft3 == 240 and round(gyd, 2) == 8.89 and round(gV, 3) == 6.796
assert round(glb) == 23972 and round(gst, 1) == 12.0
comp = 0.15
gyd_c = gyd * (1 + comp)
gst_c = gst * (1 + comp)
# coverage table, crushed stone 1600 kg/m3
grow = ''
for dmm in (25, 50, 75, 100, 150):
    area_m3 = 1 / (dmm / 1000)
    area_t = 1000 / 1600 / (dmm / 1000)
    grow += f"| {dmm} mm ({dmm / 25.4:.1f} in) | {area_m3:.1f} m² | {area_t:.1f} m² | {area_m3 / FT ** 2 * YD3:.0f} ft² |\n"
# depth mistake: 75 entered as metres
wrong_v = 10 * 3 * 75
ton_diff = 2000 * 0.45359237

edit('construction/gravel', date=U,
     intro=("Gravel, sand, crushed stone, topsoil and mulch are ordered by volume or by weight, and both depend on the area, depth and density of the material. "
            "This gravel calculator works out the volume in cubic metres and cubic yards and the weight in tonnes or pounds.\n\n"
            "Landscapers, driveway contractors and homeowners use it to order the right number of loads or bulk bags for paths, driveways, patios and garden beds."),
     phrase='gravel calculator',
     body_add=f'''## Worked example: a gravel driveway in feet and inches

A driveway {gl} ft long and {gw} ft wide gets a {gd} in layer of crushed stone (about 1,600 kg/m³ loose):

- Volume = {gl} × {gw} × ({gd} ÷ 12) = {ft3:.0f} ft³ = **{gyd:.2f} yd³** ({gV:.3f} m³)
- Weight = {gV:.3f} × 1,600 = {gkg:,.0f} kg = **{glb:,.0f} lb**, about {gst:.1f} short tons

Crushed stone compacts when rolled. Allowing {comp * 100:.0f}% for a compacted {gd} in layer raises the order to about {gyd_c:.1f} yd³ or {gst_c:.1f} short tons.

## Coverage of crushed stone by depth

At 1,600 kg/m³ loose:

| Depth | Area from 1 m³ | Area from 1 tonne | Area from 1 yd³ |
|---|---|---|---|
{grow}
## Ordering in practice

Suppliers sell loose material by the tonne, by the cubic metre or cubic yard, or in bulk bags. Weight is the fairer measure for stone because a scale is used at the yard, but moisture adds weight, so wet sand or gravel delivers less dry material per tonne. Measure irregular areas by splitting them into rectangles and triangles, and take the depth as the finished depth after compaction for sub-base layers. For decorative top layers, the loose depth is what you see, so no compaction allowance is needed.

## Common mistakes

- **Depth in the wrong unit.** Depth is entered in mm (or in). Entering 75 as metres would give {wrong_v:,.0f} m³ instead of {V0:.2f} m³.
- **Confusing tons and tonnes.** A US short ton is {ton_diff:.0f} kg, a metric tonne 1,000 kg, so 10 tons is about 9.1 tonnes.
- **Skipping the compaction allowance.** Sub-base stone rolled to a set depth needs 10 to 20% more loose material than the volume calculated.
- **Using the wrong density.** Mulch is about a quarter of the weight of gravel per cubic metre, and hardcore can be heavier than 2 t/m³ once compacted.
- **Forgetting edges and spread.** Material spills past edging and fills low spots, so add 5 to 10% even for loose decorative layers.
''',
     faq_add=[('What is the difference between a ton and a tonne when ordering gravel?',
               f'A metric tonne is 1,000 kg, while a US short ton is 2,000 lb, about {ton_diff:.0f} kg. Ordering 10 short tons delivers about {10 * ton_diff / 1000:.1f} tonnes, so check which unit the supplier uses before comparing prices.')],
     min_words=600)

# ======================================================================= SECTION _expand_c3.py
"""Expand (2026-12-04), section c3: construction/stairs, construction/tile-calculator,
construction/concrete-column, construction/excavation, construction/flooring, construction/fence.
Rewrites each intro as 2 short paragraphs, adds a second worked scenario, computed reference tables,
practice notes, Common mistakes and FAQs. Every number is computed here from each page's equations
(the pages already show the default-input example). Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-04'
M = chr(0x2212)


def ceil(x):
    # same tolerance as src/lib/expr.ts
    return math.ceil(x - 1e-9)


# ---------------------------------------------------------------- Stairs
H, tr, td = 2.7, 0.180, 0.270
n = ceil(H / tr)
rh = H / n
run = (n - 1) * td
ang = math.degrees(math.atan(rh / td))
assert n == 15 and abs(rh - 0.18) < 1e-12 and abs(run - 3.78) < 1e-9 and abs(ang - 33.69) < 0.01
# alternative riser counts for the same 2.7 m rise and 270 mm going
srows = ''
for k in (15, 16, 17):
    r = H / k * 1000
    srows += f"| {k} | {r:.1f} mm | {k - 1} | {(k - 1) * td:.2f} m | {math.degrees(math.atan(r / 270)):.1f}° | {2 * r + 270:.0f} mm |\n"
r16 = H / 16 * 1000
assert abs(r16 - 168.75) < 1e-9
# US scenario: 9 ft 1 in rise, IRC max riser 7.75 in, 10 in tread
Hi = 9 * 12 + 1                     # 109 in
ni = ceil(Hi / 7.75)
rhi = Hi / ni
runi = (ni - 1) * 10
angi = math.degrees(math.atan(rhi / 10))
assert ni == 15 and abs(rhi - 7.267) < 1e-3 and runi == 140
# stairwell opening length for 2.0 m headroom plus 250 mm floor build-up
hr, fz = 2.0, 0.25
op = (hr + fz) / (rh / td)
assert abs(op - 3.375) < 1e-9
# finish thickness mistake: 15 mm floor finish added at the bottom only
fin = 15

edit('construction/stairs', date=U,
     intro=("A straight flight is set out from three numbers: the total rise between finished floors, the largest riser you will accept and the tread depth. "
            "This stair calculator divides the rise into equal risers and returns the riser count, actual riser height, total run and pitch angle.\n\n"
            "Carpenters and DIY builders use it to cut stringers, architects use it to size the stairwell opening, and inspectors use it to check risers and pitch against code limits."),
     phrase='stair calculator',
     body_add=f'''## Measuring the total rise

Measure from the **finished** surface of the lower floor to the **finished** surface of the upper floor, not from slab to joist. If the lower floor will get 15 mm of tile later and you ignore it, the bottom riser ends up {fin} mm shorter than the others: {180 - fin} mm instead of 180 mm. Codes typically allow only about 5 to 10 mm of variation between risers in one flight, and an odd step is a known trip hazard.

## Same rise, different riser counts

The calculator picks the fewest risers that stay under your maximum. Adding risers makes the stair gentler but longer. For the default 2.7 m rise and 270 mm going:

| Risers | Riser height | Treads | Total run | Angle | 2R + G |
|---|---|---|---|---|---|
{srows}
Sixteen risers of {r16:.2f} mm give a noticeably easier climb for an extra {td:.2f} m of floor space, which is often worth it on a main stair.

## A second example in inches

A US basement stair with a total rise of 9 ft 1 in ({Hi} in), the IRC maximum riser of 7¾ in and 10 in treads:

- Risers = ⌈{Hi} ÷ 7.75⌉ = **{ni}**, each {Hi} ÷ {ni} = **{rhi:.2f} in**
- Treads = {ni - 1}, total run = {ni - 1} × 10 = **{runi} in** ({runi / 12:.2f} ft)
- Angle = atan({rhi:.2f} ÷ 10) = **{angi:.1f}°**

Enter the same values in feet and inches and the calculator gives the same result.

## Sizing the stairwell opening

The hole in the upper floor must be long enough that a person walking up keeps the required headroom. A good first estimate is (headroom + floor thickness) ÷ (riser ÷ going). For the default stair, with 2.0 m headroom and a 250 mm floor build-up, the opening is about ({hr:.1f} + {fz:.2f}) ÷ ({rh * 1000:.0f} ÷ {td * 1000:.0f}) = **{op:.2f} m** measured back from the top nosing. Check the final figure on a scaled section drawing.

## Common mistakes

- **Counting treads as risers.** A flight with {n} risers has only {n - 1} treads; ordering {n} treads wastes material and making the run {n} × going puts the bottom step in the wrong place.
- **Measuring the rise to structure instead of finished floors.** Floor finishes, screed and carpet change the first and last risers.
- **Ignoring the nosing.** Tread boards are usually wider than the going because the nosing overhangs the riser below by about 20 to 30 mm; the going in the calculator is nosing to nosing.
- **Rounding the riser height before multiplying.** Mark stringers from the exact rise ÷ risers, or the error builds up over every step and the top riser comes out wrong.
- **Forgetting landings.** Codes limit the rise of a single flight; the IRC, for example, requires a landing once the vertical rise reaches 12 ft 7 in (3.84 m).
''',
     faq_add=[('How long does a stairwell opening need to be?',
               f'Roughly (headroom + floor thickness) ÷ (riser ÷ going). For {rh * 1000:.0f} mm risers and {td * 1000:.0f} mm goings with 2.0 m headroom and a 250 mm thick floor, that is about {op:.2f} m.'),
              ('Can I use the calculator for a stair with a landing?',
               'Yes. Treat each flight separately: measure the rise from the lower floor to the landing and from the landing to the upper floor, keeping the same riser height in both flights. The landing depth is added to the total run by hand.')],
     min_words=600)

# ---------------------------------------------------------------- Tile
L, W, tl, tw, g, wst = 4.0, 3.0, 0.600, 0.600, 0.003, 0.10
A = L * W
nt = ceil(A / ((tl + g) * (tw + g)) * (1 + wst))
assert A == 12 and nt == 37
# shower walls: 0.9 + 0.9 + 1.2 m run, 2.1 m high, 300 x 600 tiles, 2 mm joints, 15% waste
sl, sh = 0.9 + 0.9 + 1.2, 2.1
sa = sl * sh
sraw = sa / ((0.600 + 0.002) * (0.300 + 0.002))
sn = ceil(sraw * 1.15)
assert abs(sa - 6.3) < 1e-9 and sn == 40
box = 6
sbox = ceil(sn / box)
# joint width effect for 300 x 300 tiles
jrows = ''
for j in (0, 2, 3, 5, 10):
    per = 1 / ((0.3 + j / 1000) ** 2)
    jrows += f"| {j} mm | {per:.2f} | {ceil(12 * per * 1.1)} |\n"
per0 = 1 / 0.09
per10 = 1 / (0.31 ** 2)
# herringbone waste on the default floor
nh = ceil(A / ((tl + g) * (tw + g)) * 1.15)

edit('construction/tile-calculator', date=U,
     intro=("The tile count for a floor or wall comes from the area, the tile size, the grout joint around each tile and an allowance for cuts and breakage. "
            "This tile calculator combines them and rounds up to whole tiles.\n\n"
            "Homeowners use it before buying tiles for a bathroom or kitchen, tilers use it to quote materials, and shop staff use it to turn a customer's room size into a box count."),
     phrase='tile calculator',
     body_add=f'''## Second example: a shower enclosure

A walk-in shower has walls of 0.9 m, 0.9 m and 1.2 m, tiled to 2.1 m high with 300 × 600 mm wall tiles, 2 mm joints and 15% waste because of the cuts around the valve and niche.

- Wall area = ({sl:.1f} m total length) × {sh} m = **{sa:.1f} m²** (enter length {sl:.1f} m and width {sh} m)
- Tiles = {sa:.1f} ÷ (0.602 × 0.302) × 1.15 = {sraw * 1.15:.1f}, rounded up to **{sn} tiles**
- In boxes of {box}, that is **{sbox} boxes** ({sbox * box} tiles)

Work out each wall from its own width and height and add the areas when walls differ in height.

## How much the joint width matters

The joint is added to each tile edge, so it reduces the count only slightly for large tiles but noticeably for small ones. 300 × 300 mm tiles on the default 12 m² floor with 10% waste:

| Joint | Tiles per m² | Tiles for 12 m² + 10% |
|---|---|---|
{jrows}
A rustic 10 mm joint cuts the count by about {(1 - per10 / per0) * 100:.0f}% compared with butt-jointed tiles, but it uses much more grout.

## Choosing the waste allowance

Straight-lay floors in a plain rectangle lose a few tiles to edge cuts; 10% covers that plus breakage. A diagonal or herringbone pattern cuts more tiles at every wall, so 15% is safer: the default floor then needs **{nh} tiles** instead of {nt}. Large-format tiles over 600 mm also justify extra, because one broken tile is a big part of a box and lippage problems often mean rejecting a few.

## Common mistakes

- **Entering the tile size in metres or centimetres under the mm field.** A 600 mm tile typed as 60 makes the tile ten times smaller and the count a hundred times larger.
- **Leaving the joint at zero.** Even rectified tiles need a joint of at least about 1.5 to 2 mm, and the joint changes the count for small tiles.
- **Not deducting fixed units.** Subtract the area under a bath, shower tray or kitchen units that will not be tiled, but keep the area of small openings such as pipe holes.
- **Buying the exact count.** Round up to whole boxes and keep a few spare tiles from the same batch; matching shade later is often impossible.
- **Using floor area for skirting tiles.** Skirting or upstand tiles are counted from the perimeter length divided by the tile length, not from an area.
''',
     faq_add=[('How many boxes of tiles do I need?',
               f'Divide the tile count by the number of tiles per box and round up. The shower example needs {sn} tiles, which is {sbox} boxes of {box}. Check the box label, because tiles per box depend on the size and maker.'),
              ('Does a wider grout joint mean fewer tiles?',
               f'Yes, slightly. For 300 × 300 mm tiles, a 10 mm joint gives {per10:.2f} tiles per m² against {per0:.2f} with no joint. For 600 mm tiles the difference is very small.')],
     min_words=600)

# ---------------------------------------------------------------- Concrete column
d, h, nc = 0.300, 1.2, 6
V = math.pi * (d / 2) ** 2 * h * nc
bags = ceil(V * 1.05 / 0.018)
assert abs(V - 0.509) < 5e-4 and bags == 30
# deck: 12 sonotubes 250 mm x 0.9 m
d2, h2, n2 = 0.250, 0.9, 12
V2 = math.pi * (d2 / 2) ** 2 * h2 * n2
b2 = ceil(V2 * 1.05 / 0.018)
assert abs(V2 - 0.530) < 5e-4 and b2 == 31
mass2 = b2 * 40
# hole dug 350 mm instead of 300 mm
Vw = math.pi * 0.175 ** 2 * h * nc
bw = ceil(Vw * 1.05 / 0.018)
# imperial sonotube table, volume per foot of height
irows = ''
for di in (8, 10, 12, 16, 18, 24):
    vf = math.pi * (di / 24) ** 2
    irows += f"| {di} in | {vf:.3f} ft³ | {vf / 27:.4f} yd³ | {27 / vf:.1f} ft |\n"
v12 = math.pi * 0.5 ** 2
assert abs(v12 - 0.785) < 1e-3
fresh = V * 2400

edit('construction/concrete-column', date=U,
     intro=("Round columns, piers and post-hole footings are cylinders, so their concrete volume is π × radius² × height for each one. "
            "This concrete column calculator multiplies that by the number of columns and converts the total into 40 kg pre-mix bags with 5% extra.\n\n"
            "Deck and porch builders use it to plan sonotube footings, fencers use it for post holes, and site engineers use it to check a ready-mix order for a row of piers."),
     phrase='concrete column calculator',
     body_add=f'''## Second example: deck footings

A deck sits on 12 sonotubes, each 250 mm in diameter and 0.9 m from the base of the hole to the top of the tube.

- V = π × 0.125² × 0.9 × 12 = **{V2:.3f} m³**
- Bags = {V2:.3f} × 1.05 ÷ 0.018 = {V2 * 1.05 / 0.018:.1f}, rounded up to **{b2} bags**
- That is {mass2:,} kg of dry mix to carry to site

At this size, a small ready-mix load or a site mixer may be easier than {b2} individual bags. Ready-mix suppliers usually add a short-load charge for small orders, so compare both prices.

## Weight of the poured concrete

Normal concrete weighs about 2,400 kg/m³. The default six piers hold {V:.3f} m³, or roughly **{fresh:,.0f} kg** of wet concrete. That load is what the cardboard form and its bracing must resist while the concrete is fluid, so brace tall tubes at two levels.

## Sonotube volume per foot of height

| Tube diameter | Volume per foot | Cubic yards per foot | Height of tube per yd³ |
|---|---|---|---|
{irows}
A 12 in tube holds {v12:.3f} ft³ per foot, so a 4 ft deep 12 in footing is {4 * v12:.2f} ft³.

## Common mistakes

- **Using the diameter as the radius.** Squaring 300 mm instead of 150 mm gives four times too much concrete.
- **Ignoring an oversized hole.** Augered holes are rarely exactly tube size. If the default holes are dug 350 mm wide and filled without a form, the volume rises to {Vw:.3f} m³ and {bw} bags, {bw - bags} more than planned.
- **Mixing units.** Diameter is in mm and height in m on this page; typing 1200 into the height box makes the column a kilometre tall.
- **Forgetting the spread footing.** A bell or square pad at the bottom of a pier is extra volume and must be added separately.
- **Assuming one bag size.** The calculator counts 40 kg bags yielding about 0.018 m³. For 20 kg or 25 kg bags, scale the count up in proportion to the bag weight.
''',
     faq_add=[('Should I use bags or ready-mix for column footings?',
               f'Bags are practical up to roughly half a cubic metre. The default six piers need {V:.3f} m³, or {bags} bags of 40 kg, which is about the point where a small ready-mix load or a mixer becomes worth pricing.')],
     min_words=600)

# ---------------------------------------------------------------- Excavation
Lx, Wx, Dx, sw, cap = 10.0, 8.0, 1.5, 0.25, 10.0
Vb = Lx * Wx * Dx
Vl = Vb * (1 + sw)
yd = Vl / 0.764554858
trk = ceil(Vl / cap)
assert Vb == 120 and Vl == 150 and abs(yd - 196.2) < 0.05 and trk == 15
# strip footing trench
tL, tW, tD, tsw, tcap = 42.0, 0.6, 0.9, 0.35, 6.0
tVb = tL * tW * tD
tVl = tVb * (1 + tsw)
ttrk = ceil(tVl / tcap)
assert abs(tVb - 22.68) < 1e-9 and abs(tVl - 30.618) < 1e-9 and ttrk == 6
# average depth from spot levels
spots = [1.40, 1.60, 1.50, 1.70]
dav = sum(spots) / len(spots)
Vav = Lx * Wx * dav
assert abs(dav - 1.55) < 1e-9 and abs(Vav - 124) < 1e-9
# swell table for the default 120 m3
xrows = ''
for s_ in (0.10, 0.20, 0.25, 0.30, 0.40, 0.50):
    vl = Vb * (1 + s_)
    xrows += f"| {s_ * 100:.0f}% | {vl:.0f} m³ | {vl / 0.764554858:.1f} yd³ | {ceil(vl / cap)} |\n"
# weight check: bank density 1.9 t/m3
rb = 1.9
rl = rb / (1 + sw)
tload = rl * cap

edit('construction/excavation', date=U,
     intro=("Soil is measured in the ground as bank volume, but once dug it loosens and fills more space in a truck. "
            "This excavation calculator takes the length, width and depth of a dig, applies a swell factor and returns the bank volume, loose volume, cubic yards and truckloads.\n\n"
            "Builders and groundworkers use it to price muck-away, plant hire companies use it to plan haulage, and homeowners use it to check quotes for basements, pools and foundation trenches."),
     phrase='excavation calculator',
     body_add=f'''## Second example: foundation trenches

Strip footings for a small extension run {tL:.0f} m in total, dug {tW} m wide and {tD} m deep in clay (35% swell), with {tcap:.0f} m³ tippers:

- Bank volume = {tL:.0f} × {tW} × {tD} = **{tVb:.2f} m³**
- Loose volume = {tVb:.2f} × 1.35 = **{tVl:.2f} m³** ({tVl / 0.764554858:.1f} yd³)
- Truckloads = ⌈{tVl:.2f} ÷ {tcap:.0f}⌉ = **{ttrk}**

Enter the total trench length as the length and the trench width as the width; the calculator treats the trench as one long box.

## Uneven ground: averaging depths

Sites are rarely level. Take the depth at each corner (and on a grid for larger areas) and average them. For the default 10 × 8 m dig with corner depths of {', '.join(f'{x:.2f}' for x in spots)} m, the mean depth is {dav:.2f} m and the bank volume is 10 × 8 × {dav:.2f} = **{Vav:.0f} m³**, {Vav - Vb:.0f} m³ more than assuming 1.5 m throughout. Surveyors refine this with a grid of spot levels before and after the dig.

## How the swell factor changes the haul

The default 120 m³ of bank soil with 10 m³ trucks:

| Swell | Loose volume | Loose yd³ | Truckloads |
|---|---|---|---|
{xrows}
Picking 25% when the ground is really stiff clay at 40% means {ceil(Vb * 1.4 / cap) - trk} extra lorries that were not priced.

## Check the weight as well as the volume

A truck can be full by weight before it is full by volume. If the soil weighs about {rb} t/m³ in the ground and swells 25%, each loose cubic metre weighs {rb} ÷ 1.25 = {rl:.2f} t, so a {cap:.0f} m³ load is about **{tload:.1f} t**. Compare that with the truck's rated payload, and allow more for wet clay or rock.

## Common mistakes

- **Using bank volume to book trucks.** Hauliers carry loose soil; ordering {Vb:.0f} m³ of capacity for the default dig leaves {Vl - Vb:.0f} m³ behind.
- **Forgetting working space.** Basements and footings usually need extra width for formwork, drainage and safe access, often 0.3 to 0.6 m on each side.
- **Ignoring sloped or battered sides.** A deep dig with sloped sides removes far more soil than the plan footprint suggests; use the trapezoid formula above.
- **Using the loose volume for backfill.** Spoil kept on site for backfill is compacted again and can end up smaller than its bank volume, so plan fill quantities from bank volume with a shrinkage allowance, not from the swollen figure.
- **Mixing cubic yards and cubic metres.** One cubic yard is 0.7646 m³; a 10 yd³ truck carries only 7.6 m³.
''',
     faq_add=[('How do I calculate excavation on sloping ground?',
               f'Measure the depth at each corner or on a grid, average the depths and use the mean as the depth. Corner depths of {", ".join(f"{x:.2f}" for x in spots)} m over a 10 × 8 m area average {dav:.2f} m, giving {Vav:.0f} m³ in the ground.')],
     min_words=600)

# ---------------------------------------------------------------- Flooring
Af, wf, bx, pb = 20.0, 0.08, 2.2, 35.0
nf = ceil(Af * (1 + wf) / bx)
cost = nf * pb
assert nf == 10 and cost == 350
# imperial: 14 x 16 ft room, 23.4 ft2 boxes, 10% waste, 52 per box
fa = 14 * 16
fn = ceil(fa * 1.10 / 23.4)
fc = fn * 52
assert fa == 224 and fn == 11 and fc == 572
# L-shaped room: 5 x 4 plus 2.5 x 2
la = 5 * 4 + 2.5 * 2
ln = ceil(la * 1.10 / bx)
# boxes table, 2.2 m2 boxes
frows = ''
for a_ in (10, 15, 20, 30, 40, 50):
    frows += f"| {a_} m² | {ceil(a_ * 1.05 / bx)} | {ceil(a_ * 1.08 / bx)} | {ceil(a_ * 1.15 / bx)} |\n"
spare = nf * bx - Af * (1 + wf)
eff = cost / Af
# perimeter for trim, 5 x 4 m room with one 0.8 m door
per = 2 * (5 + 4) - 0.8

edit('construction/flooring', date=U,
     intro=("Laminate, vinyl plank and engineered wood are sold in boxes that cover a fixed area, so you cannot buy exactly the floor area. "
            "This flooring calculator adds a waste allowance, divides by the coverage per box, rounds up to whole boxes and gives the total cost.\n\n"
            "Homeowners use it before a store visit, fitters use it to quote jobs, and landlords use it to compare products by the real price per square metre rather than the price per box."),
     phrase='flooring calculator',
     body_add=f'''## Second example in square feet

A 14 × 16 ft bedroom ({fa} ft²) is laid with planks sold in 23.4 ft² boxes at 52 per box, with 10% waste for a room with a closet and two doorways:

- Boxes = {fa} × 1.10 ÷ 23.4 = {fa * 1.10 / 23.4:.2f}, rounded up to **{fn} boxes**
- Cost = {fn} × 52 = **{fc}**

Switch the area and coverage fields to ft² and the result is the same; the calculator converts both to the same unit.

## The real price per square metre

Rounding up to whole boxes means you pay for more than the floor area. In the default example 10 boxes cover {nf * bx:.0f} m² against the {Af * (1 + wf):.1f} m² needed, leaving {spare:.1f} m² spare, and the effective price is {cost:.0f} ÷ {Af:.0f} = **{eff:.2f} per m²** of floor. Compare products using this figure rather than the shelf price, and add underlay, trims and door bars.

## Boxes needed for common areas (2.2 m² per box)

| Floor area | 5% waste | 8% waste | 15% waste |
|---|---|---|---|
{frows}
## Measuring an L-shaped room

Split the room into rectangles. A 5 × 4 m living room with a 2.5 × 2 m dining alcove is 20 + 5 = **{la:.0f} m²**. With 10% waste and 2.2 m² boxes that needs {ln} boxes. For skirting or scotia, measure the perimeter and subtract doorways: a 5 × 4 m room with one 0.8 m door needs {per:.1f} m of trim before cutting waste.

## Common mistakes

- **Measuring wall to wall but forgetting door recesses and closets.** Flooring usually runs under the door to the threshold strip, and those small areas add up.
- **Applying waste twice.** If the area you enter already includes a margin, a further 10% overbuys a box or two.
- **Mixing coverage units.** A box labelled 23.4 ft² covers only {23.4 / 10.7639:.2f} m²; entering 23.4 in a m² field makes the count ten times too small.
- **Using too little waste for patterns.** Herringbone and diagonal layouts need 15% or more, because every row starts and ends with an angled cut.
- **Buying boxes from different batches.** Colour and finish can vary between production runs; check the batch code and buy one spare box for repairs.
''',
     faq_add=[('Why does the cost not equal the price per m² times my floor area?',
               f'Because you must buy whole boxes. For 20 m² with 8% waste, 10 boxes of 2.2 m² cover {nf * bx:.0f} m², so the cost of {cost:.0f} works out at {eff:.2f} per m² of floor, including the waste and the part box.')],
     min_words=600)

# ---------------------------------------------------------------- Fence
Lf, sp, rails = 30.0, 1.83, 3
pn = ceil(Lf / sp)
po = pn + 1
rl = pn * rails
assert pn == 17 and po == 18 and rl == 51
full = math.floor(Lf / sp)
last = Lf - full * sp
assert full == 16 and abs(last - 0.72) < 1e-9
# centre spacing including a 100 mm post
sp2 = 1.83 + 0.10
pn2 = ceil(Lf / sp2)
po2 = pn2 + 1
assert pn2 == 16 and po2 == 17
# L-shaped post-and-rail fence: 12 m + 18 m at 2.4 m, 2 rails, shared corner post
a1, a2, sp3 = 12.0, 18.0, 2.4
p1, p2 = ceil(a1 / sp3), ceil(a2 / sp3)
q1, q2 = p1 + 1, p2 + 1
tot_posts = q1 + q2 - 1
tot_rails = (p1 + p2) * 2
assert (p1, p2) == (5, 8) and tot_posts == 14 and tot_rails == 26
# spacing table for 30 m
frows = ''
for s_ in (1.8, 2.0, 2.4, 2.7, 3.0):
    k = ceil(Lf / s_)
    frows += f"| {s_:.1f} m | {k} | {k + 1} | {k * 3} | {k * 2} |\n"

edit('construction/fence', date=U,
     intro=("A straight fence run is a row of equal bays between posts, so its materials follow from the length and the post spacing. "
            "This fence calculator rounds the bays up to whole panels, adds the end post and multiplies out the rails.\n\n"
            "Homeowners use it to plan a garden boundary, fencing contractors use it to load the van and price a job, and farmers use it to estimate posts and rails for paddock fencing."),
     phrase='fence calculator',
     body_add=f'''## The last panel is usually a cut panel

In the default 30 m run, {full} full 1.83 m bays cover {full * sp:.2f} m, so the 17th bay is only **{last:.2f} m** wide. Panels can be cut down, but plan where the short bay goes: at a corner or behind a shed it is less visible than in the middle of the run.

## Spacing should include the post

The post spacing is measured centre to centre. With 1.83 m panels fixed between 100 mm posts, the true spacing is {sp2:.2f} m, and the same 30 m needs **{pn2} panels and {po2} posts**, one fewer of each than entering the panel width alone. Panels fixed to the face of the posts use the panel width directly.

## Second example: an L-shaped post-and-rail fence

A paddock fence runs 12 m along one side and 18 m along the other, with posts at 2.4 m and 2 rails per bay. Work out each straight run separately:

- 12 m side: {p1} bays, {q1} posts, {p1 * 2} rails
- 18 m side: {p2} bays, {q2} posts, {p2 * 2} rails
- The corner post is shared, so the total is {q1} + {q2} {M} 1 = **{tot_posts} posts** and **{tot_rails} rails**

## Effect of post spacing on a 30 m run

| Spacing | Bays | Posts | Rails (3 per bay) | Rails (2 per bay) |
|---|---|---|---|---|
{frows}
Wider spacing saves posts and holes but needs stiffer rails, and close-boarded panels catch more wind, so they rarely go beyond about 1.8 to 2 m.

## Common mistakes

- **Adding corner posts to a single run total.** Each straight run already has a post at both ends; when runs meet, subtract one post per shared corner instead of adding one.
- **Forgetting gate posts.** Gates need heavier posts on both sides; take the gate width out of the run length and add the gate posts separately.
- **Using panel width when posts sit between panels.** Add the post width to get the centre spacing, as shown above.
- **Rounding the bay count down.** A run of 30 m at 1.83 m is 16.4 bays; the fraction still needs a panel and a post.
- **Ignoring slopes.** On sloping ground, panels are stepped, and the length along the ground is longer than the plan length; measure along the ground for rails and in plan for stepped panels.
''',
     faq_add=[('How many posts for an L-shaped fence?',
               f'Calculate each straight side separately and subtract one post for each shared corner. A 12 m and 18 m fence at 2.4 m spacing needs {q1} + {q2} {M} 1 = {tot_posts} posts.')],
     min_words=600)

# ======================================================================= SECTION _expand_c4.py
"""Expand (2026-12-04), section c4: construction/rectangular-tank, ecology/population-density,
ecology/led-savings, ecology/garden-irrigation, ecology/water-leak, ecology/carbon-offset-cost.
Rewrites intros as 2 short paragraphs (the two that already meet the standard are kept), adds new
scenarios, computed reference tables, practice notes, Common mistakes and FAQs.
Every number is computed here from each page's default inputs and equations. Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-04'
M = chr(0x2212)


def c(x, d=0):
    return f"{x:,.{d}f}"


GAL_US = 3.785411784
GAL_UK = 4.54609

# ---------------------------------------------------------------- Rectangular tank
L, W, H = 2.0, 1.5, 1.2
V_m3 = L * W * H
V_L = V_m3 * 1000
Mkg = V_L  # M = V * 1000 with V in m3
assert abs(V_L - 3600) < 1e-9 and abs(Mkg - 3600) < 1e-9
per_cm = L * W * 1000 / 100          # litres per cm of depth
assert abs(per_cm - 30) < 1e-9
# usable capacity: outlet 75 mm above floor, overflow at the 1.2 m water line
outlet = 0.075
usable = L * W * (H - outlet) * 1000
assert abs(usable - 3375) < 1e-6
# household sizing: 5 people x 135 L x 2 days on a 1.5 x 1.2 m footprint
ppl, lpd, days = 5, 135, 2
need = ppl * lpd * days
fl, fw = 1.5, 1.2
depth = need / 1000 / (fl * fw)
assert need == 1350 and abs(depth - 0.75) < 1e-9
fb = 0.2
# floor load
area = L * W
load_kgm2 = Mkg / area
load_kpa = load_kgm2 * 9.81 / 1000
assert abs(load_kgm2 - 1200) < 1e-9 and abs(load_kpa - 11.772) < 1e-3
# outside vs inside dimensions with 150 mm walls
wall = 0.15
outV = (L + 2 * wall) * (W + 2 * wall) * H * 1000
over = (outV / V_L - 1) * 100
assert abs(outV - 4968) < 1e-6
gus, guk = V_L / GAL_US, V_L / GAL_UK
assert round(gus) == 951 and round(guk) == 792
rows = ''
for (a, b) in [(1.0, 1.0), (1.5, 1.0), (2.0, 1.5), (2.0, 2.0), (3.0, 2.0), (4.0, 3.0)]:
    pc = a * b * 1000 / 100
    rows += f"| {a:g} × {b:g} m | {a * b:g} m² | {pc:,.0f} L | {pc / GAL_US:.1f} US gal | {a * b * 1000:,.0f} L |\n"

edit('construction/rectangular-tank', date=U,
     intro=("A rectangular tank holds length × width × water depth of liquid, and every cubic metre is 1,000 litres. "
            "This rectangular tank calculator returns the capacity in litres or gallons and the weight of the water, or works back to the depth for a target volume.\n\n"
            "Plumbers, builders and homeowners use it to size overhead tanks, sumps and septic pits, to read a dipstick as litres and to check that a slab or roof can carry a full tank."),
     phrase='rectangular tank calculator',
     body_add=f'''## Litres per centimetre of depth

Because the walls are vertical, every centimetre of water in a rectangular tank holds the same volume: length × width × 10 litres. The default 2 × 1.5 m tank holds **{per_cm:.0f} L per cm**, so a dipstick reading of 80 cm means {80 * per_cm:,.0f} L. Mark a stick or calibrate a level sensor with this figure.

| Inside plan (L × W) | Floor area | Per cm of depth | Per cm (US gal) | Per metre of depth |
|---|---|---|---|---|
{rows}
## Sizing a tank for a household

A family of {ppl} using {lpd} L each per day, with {days} days of storage, needs {ppl} × {lpd} × {days} = **{need:,} L**. If the space allows a {fl} × {fw} m footprint, the water depth is {need:,} ÷ 1,000 ÷ ({fl} × {fw}) = **{depth:.2f} m**. Add about {fb * 1000:.0f} mm of freeboard above the overflow and the outlet height below, so the inside height is close to {depth + fb + outlet:.2f} m. Enter the volume and two dimensions in the calculator to get the depth directly.

## Usable capacity of the default tank

If the outlet sits {outlet * 1000:.0f} mm above the floor and the overflow keeps the water at 1.2 m, the water you can actually draw is 2 × 1.5 × ({H} {M} {outlet}) × 1,000 = **{usable:,.0f} L**, not 3,600 L. The bottom {outlet * per_cm * 100:.0f} L stays behind as sediment storage.

## Load on the supporting slab

The full default tank puts {Mkg:,.0f} kg of water on {area:g} m² of floor, which is {load_kgm2:,.0f} kg/m² or about **{load_kpa:.1f} kPa**, before adding the weight of the tank walls. A typical residential floor is designed for 1.5 to 2 kPa of live load, so a tank like this on a roof needs its own beams or a slab checked by an engineer.

## Common mistakes

- **Measuring outside instead of inside.** With 150 mm concrete walls the outside is {L + 2 * wall:.1f} × {W + 2 * wall:.1f} m. Using those figures gives {outV:,.0f} L instead of 3,600 L, overstating capacity by {over:.0f}%.
- **Using the full wall height.** Water stops at the overflow, so measure depth from the floor (or outlet) to the overflow pipe, not to the rim.
- **Mixing centimetres and metres.** 200 × 150 × 120 entered as metres instead of centimetres is a million times too large. In cm, divide the product by 1,000 to get litres.
- **Confusing US and imperial gallons.** 3,600 L is {gus:,.0f} US gallons but {guk:,.0f} imperial gallons.
- **Forgetting the weight.** A full tank weighs about 1 kg per litre, so even a modest 3,600 L tank is {Mkg / 1000:.1f} tonnes.
''',
     faq_replace=[('How much does the water weigh?', 'How much does the water weigh?',
                   'About 1 kg per litre. A 3,600 litre tank holds about 3.6 tonnes, so the base or roof slab must be designed for it.')],
     faq_add=[('How many litres are in each centimetre of a rectangular tank?',
               f'Multiply inside length × width in metres by 10. A 2 × 1.5 m tank holds {per_cm:.0f} litres per centimetre of water depth, so a 50 cm drop in level means {50 * per_cm:,.0f} litres used.'),
              ('What depth do I need for a given tank volume?',
               f'Divide the volume in cubic metres by the floor area. {need:,} litres on a {fl} × {fw} m floor needs {need / 1000:.2f} ÷ {fl * fw:.2f} = {depth:.2f} m of water, plus freeboard.')],
     min_words=600)

# ---------------------------------------------------------------- Population density
n, A_km2 = 1250000, 450.0
dk = n / (A_km2 * 1e6) * 1e6
dm = dk * 2.589988
dh = dk / 100
assert abs(dk - 2777.78) < 0.01 and abs(dm - 7194.41) < 0.01 and abs(dh - 27.78) < 0.01
# line transect: 46 birds within 25 m either side of a 4 km walk
nb, half_w, Lt = 46, 0.025, 4.0
strip = 2 * half_w * Lt
dt = nb / strip
assert abs(strip - 0.2) < 1e-12 and abs(dt - 230) < 1e-9
# wrong conversion direction
wrong = dk / 2.589988
# area in hectares typed as km2
wrong_ha = n / (A_km2 * 100)  # 45000 ha mis-entered as km2 gives
dk_ha_err = n / 45000
# mean of plot densities vs pooled
plots = [(30, 2.0), (2, 0.5)]  # (count, km2)
mean_of_d = sum(cnt / a for cnt, a in plots) / len(plots)
pooled = sum(cnt for cnt, a in plots) / sum(a for cnt, a in plots)
assert abs(mean_of_d - 9.5) < 1e-9 and abs(pooled - 12.8) < 1e-9

edit('ecology/population-density', date=U,
     body_add=f'''## How density is measured in practice

For people, the count comes from a census or a population register and the area from a land survey or GIS map, usually excluding inland water. For wildlife a full count is rarely possible, so ecologists sample:

- **Quadrats** for plants and slow animals: count inside frames of known size and scale up.
- **Line transects** for birds and large mammals: walk a line of known length and count everything seen within a fixed distance on either side.
- **Mark and recapture** for animals that move or hide: estimate the total first, then divide by the area.

Transect example: an observer walks {Lt:g} km and records {nb} birds within {half_w * 1000:.0f} m of the line. The strip surveyed is 2 × {half_w} km × {Lt:g} km = {strip:.1f} km², so density is {nb} ÷ {strip:.1f} = **{dt:.0f} birds per km²** (enter {nb} and {strip:.1f} km² in the calculator). Birds missed further from the line make this a minimum; distance sampling software corrects for that.

## Common mistakes

- **Converting in the wrong direction.** A square mile is bigger than a square kilometre, so density per square mile is the larger number. Dividing 2,777.8 by 2.59 gives {wrong:,.0f}, which is wrong; the correct figure is {dm:,.1f}.
- **Entering hectares as square kilometres.** 450 km² is 45,000 ha. Typing 45,000 in a km² box gives {dk_ha_err:,.1f} per km² instead of {dk:,.1f}, a hundredfold error.
- **Averaging plot densities instead of pooling.** With {plots[0][0]} animals on {plots[0][1]:g} km² and {plots[1][0]} on {plots[1][1]:g} km², the mean of the two densities is {mean_of_d:.1f} per km², but the true density over the whole {plots[0][1] + plots[1][1]:g} km² is {pooled:.1f}. Divide total count by total area unless plots are the same size.
- **Comparing areas with different boundaries.** City proper, urban area and metropolitan region give very different figures for the same city; compare like with like.
- **Treating a single count as the population.** Animals move, hide and breed seasonally, so one survey is a snapshot; repeat counts in the same season before comparing sites.
''',
     faq_add=[('How do I calculate density from a line transect?',
               f'Multiply the transect length by twice the counting width to get the area surveyed, then divide the count by it. {nb} birds seen within {half_w * 1000:.0f} m either side of a {Lt:g} km line is {nb} ÷ {strip:.1f} km² = {dt:.0f} per km².'),
              ('Why is the density per square mile bigger than per km²?',
               f'Because one square mile is 2.59 km², so it holds 2.59 times as many individuals at the same density. The default city has {dk:,.1f} per km² and {dm:,.1f} per square mile.')],
     min_words=600)

# ---------------------------------------------------------------- LED savings
ow, nw, nb_, h, r, ef = 60.0, 9.0, 10, 5.0, 0.15, 0.5
kwh = (ow - nw) * nb_ * h * 365 / 1000
sav = kwh * r
co2 = kwh * ef
assert abs(kwh - 930.75) < 1e-9 and abs(sav - 139.6125) < 1e-9 and abs(co2 - 465.375) < 1e-9
assert f"{sav:.2f}" == '139.61'
# lifetime cost over 25,000 hours for one socket
life = 25000
inc_kwh, led_kwh = ow * life / 1000, nw * life / 1000
inc_bulbs, led_bulbs = life / 1000, 1
inc_bulb_price, led_bulb_price = 1.0, 3.0
inc_total = inc_kwh * r + inc_bulbs * inc_bulb_price
led_total = led_kwh * r + led_bulbs * led_bulb_price
assert inc_kwh == 1500 and led_kwh == 225 and abs(inc_total - 250) < 1e-9 and abs(led_total - 36.75) < 1e-9
# per bulb payback
one_kwh = (ow - nw) * h * 365 / 1000
one_sav = one_kwh * r
payback_m = led_bulb_price / one_sav * 12
# savings by hours per day (10 bulbs, 60 to 9 W, 0.15)
hrows = ''
for hh in (1, 3, 5, 8, 12):
    k = (ow - nw) * nb_ * hh * 365 / 1000
    hrows += f"| {hh} | {k:,.0f} kWh | {k * r:,.2f} | {k * ef:,.0f} kg |\n"
# replacing CFL 14 W instead of incandescent
cfl = 14.0
k_cfl = (cfl - nw) * nb_ * h * 365 / 1000
# halogen 42 W
hal = 42.0
k_hal = (hal - nw) * nb_ * h * 365 / 1000
assert abs(k_cfl - 91.25) < 1e-9

edit('ecology/led-savings', date=U,
     intro=("Swapping old bulbs for LEDs cuts lighting electricity by roughly 80 to 90% for the same brightness. "
            "This LED savings calculator turns the old and new wattage, number of bulbs, daily hours and electricity price into kWh, money and CO₂ saved each year.\n\n"
            "Homeowners use it to decide whether a full relamp is worth it, landlords and facility managers use it to justify upgrades, and students use it for energy and emissions projects."),
     phrase='LED savings calculator',
     replace=[('- Money saved at 0.15/kWh = **139.62**', '- Money saved at 0.15/kWh = **139.61**')],
     body_add=f'''## How the default result is worked out

Each bulb saves {ow:g} {M} {nw:g} = {ow - nw:g} W. Ten bulbs for {h:g} hours a day for 365 days:

- Energy = {ow - nw:g} × {nb_} × {h:g} × 365 ÷ 1,000 = **{kwh:.2f} kWh**, shown as {kwh:,.0f} kWh
- Money = {kwh:.2f} × {r} = **{sav:.2f}** a year
- CO₂ = {kwh:.2f} × {ef} = **{co2:.1f} kg** a year

One bulb on its own saves {one_kwh:.2f} kWh, or {one_sav:.2f} a year, so an LED costing {led_bulb_price:g} pays back in about {payback_m:.1f} months.

## Savings by hours of use

Ten bulbs, {ow:g} W replaced by {nw:g} W, at {r} per kWh and {ef} kg CO₂ per kWh:

| Hours on per day | Energy saved per year | Money saved | CO₂ avoided |
|---|---|---|---|
{hrows}
Savings scale directly with hours, so start with the lights that are on longest: kitchens, living rooms, hallways and outdoor security lights.

## Lifetime cost of one light socket

Over {life:,} hours (one typical LED life), assuming {inc_bulb_price:g} per incandescent bulb, {led_bulb_price:g} per LED and {r} per kWh:

| | {ow:g} W incandescent | {nw:g} W LED |
|---|---|---|
| Electricity used | {inc_kwh:,.0f} kWh | {led_kwh:,.0f} kWh |
| Electricity cost | {inc_kwh * r:,.2f} | {led_kwh * r:,.2f} |
| Bulbs needed | {inc_bulbs:.0f} | {led_bulbs} |
| Bulb cost | {inc_bulbs * inc_bulb_price:,.2f} | {led_bulbs * led_bulb_price:,.2f} |
| **Total** | **{inc_total:,.2f}** | **{led_total:,.2f}** |

Electricity, not the bulb price, is almost all of the cost of lighting.

## Measuring real wattage and hours

The wattage printed on a bulb is close to its real draw for LEDs and incandescents. For fittings with built in drivers or several lamps, a plug in energy meter gives the true figure. For hours, check how long each room is lit on a few typical days and use the average; a smart meter or lighting circuit monitor gives the same answer more accurately.

## Common mistakes

- **Using the wrong old wattage.** Replacing a 14 W CFL with a 9 W LED saves only {k_cfl:.2f} kWh a year for ten bulbs, about a tenth of the incandescent figure. Replacing 42 W halogens saves {k_hal:,.0f} kWh.
- **Choosing by watts instead of lumens.** A 9 W LED that gives 600 lumens will not replace a 60 W bulb; match the lumen output first, then compare watts.
- **Overstating hours.** Lights that are on 5 hours in winter may be on 2 hours in summer; use a year round average.
- **Ignoring dimmer compatibility.** Non dimmable LEDs on a dimmer flicker and fail early, wiping out the lifetime saving.
- **Mixing up per bulb and total figures.** The calculator multiplies by the number of bulbs; enter the count, not the total wattage, in the bulb field.
''',
     faq_add=[('Are LEDs worth it for lights used only an hour a day?',
               f'Usually yes, but more slowly. Ten 60 W bulbs replaced by 9 W LEDs for 1 hour a day save {(ow - nw) * nb_ * 365 / 1000:.2f} kWh, or {(ow - nw) * nb_ * 365 / 1000 * r:.2f} a year at 0.15 per kWh, so each 3 unit LED pays back in about {led_bulb_price / ((ow - nw) * 365 / 1000 * r):.1f} years and still lasts far longer than the incandescent.'),
              ('Does the heat from old bulbs reduce my heating bill?',
               'A little. An incandescent bulb turns about 90% of its power into heat, so in a heated home some of the LED saving is offset in winter. In summer or with air conditioning the LED saves more, because the cooling system no longer removes that heat.')],
     min_words=600)

# ---------------------------------------------------------------- Garden irrigation
A_g, need_mm, rain_mm, f_lpm = 50.0, 25.0, 5.0, 12.0
V_g = A_g * max(0.0, need_mm - rain_mm)        # litres (1 mm on 1 m2 = 1 L)
t_g = V_g / f_lpm
rate_mmh = f_lpm * 60 / A_g
assert V_g == 1000 and abs(t_g - 83.333) < 1e-3 and abs(rate_mmh - 14.4) < 1e-9
# second scenario: vegetable beds on drip
bed, bneed, brain, bflow, eff = 20.0, 35.0, 0.0, 4.0, 0.9
bV = bed * (bneed - brain)
bV_eff = bV / eff
bt = bV / bflow
bt_eff = bV_eff / bflow
assert bV == 700 and abs(bV_eff - 777.78) < 0.01 and abs(bt - 175) < 1e-9
# bucket flow test
bucket, secs = 10.0, 50.0
flow_meas = bucket / secs * 60
assert abs(flow_meas - 12) < 1e-9
# time table: net need vs flow for 50 m2
trows = ''
for net in (5, 10, 15, 20, 30):
    vol = A_g * net
    trows += f"| {net} mm | {vol:,.0f} L | " + ' | '.join(f"{vol / fl_:.0f} min" for fl_ in (6, 12, 20)) + ' |\n'
# overestimated flow mistake: open hose 20 L/min vs sprinkler 12
t_wrong = V_g / 20
# sprinkler efficiency 70%
t_eff70 = V_g / 0.7 / f_lpm

edit('ecology/garden-irrigation', date=U,
     intro=("Lawns and beds need a set depth of water each week, and every millimetre over one square metre is one litre. "
            "This garden watering calculator subtracts the week's rain from that need, multiplies by the area and divides by your hose or sprinkler flow to give litres and minutes.\n\n"
            "Gardeners use it to stop guessing with the hose, allotment holders use it to plan watering rotas, and anyone on a metered supply uses it to keep the water bill down."),
     phrase='garden watering calculator',
     body_add=f'''## How the default result is worked out

The lawn needs {need_mm:g} mm and the rain supplied {rain_mm:g} mm, so {need_mm - rain_mm:g} mm must be added. On {A_g:g} m² that is {A_g:g} × {need_mm - rain_mm:g} = **{V_g:,.0f} L**. At {f_lpm:g} L/min the hose takes {V_g:,.0f} ÷ {f_lpm:g} = **{t_g:.0f} minutes** a week. Spread over the whole lawn, {f_lpm:g} L/min is an application rate of {f_lpm:g} × 60 ÷ {A_g:g} = {rate_mmh:.1f} mm per hour.

## Second scenario: vegetable beds on drip

{bed:g} m² of beds in hot weather need {bneed:g} mm a week and no rain has fallen. The drip system delivers {bflow:g} L/min in total.

- Water needed = {bed:g} × {bneed:g} = **{bV:,.0f} L**, which the calculator returns as {bt:.0f} minutes
- Drip is about {eff * 100:.0f}% efficient, so apply {bV:,.0f} ÷ {eff} = {bV_eff:,.0f} L, or about {bt_eff:.0f} minutes a week
- Split into three runs of about {bt_eff / 3:.0f} minutes so the soil stays evenly moist

## Measuring your flow rate

Time how long the hose or sprinkler takes to fill a bucket of known size. A {bucket:g} litre bucket filled in {secs:g} seconds means {bucket:g} ÷ {secs:g} × 60 = **{flow_meas:.0f} L/min**. Measure with the sprinkler or nozzle attached and the tap at the setting you actually use, because an open hose flows far more than a sprinkler.

## Watering time for a 50 m² lawn

| Water to add (need {M} rain) | Volume | At 6 L/min | At 12 L/min | At 20 L/min |
|---|---|---|---|---|
{trows}
## Matching the soil

Sandy soil takes water quickly but holds little, so it needs more frequent, shorter sessions. Clay holds water well but absorbs it slowly, often only a few millimetres per hour, so water runs off if the application rate is too high. On clay, split the weekly time into two or three sessions with a pause between, so the water soaks in rather than running onto paths.

## Common mistakes

- **Using the open hose flow for a sprinkler.** If an open hose gives 20 L/min but the sprinkler only passes 12, using 20 gives {t_wrong:.0f} minutes instead of {t_g:.0f}, and the lawn is underwatered by 40%.
- **Ignoring sprinkler losses.** Wind, evaporation and overspray waste water. At 70% efficiency the default lawn needs about {t_eff70:.0f} minutes, not {t_g:.0f}.
- **Guessing the rainfall.** Local forecasts can be well off for your garden; a simple rain gauge or a straight sided can gives the real figure.
- **Watering a little every day.** Daily light watering keeps roots near the surface; one or two deep sessions a week grows a more drought tolerant lawn.
- **Counting areas the sprinkler misses.** Use the area actually wetted, not the whole garden, and check corners with a few catch cans.
''',
     faq_add=[('How do I measure my hose flow rate?',
               f'Time how long it takes to fill a bucket of known volume with the nozzle or sprinkler attached. A {bucket:g} litre bucket filled in {secs:g} seconds is {flow_meas:.0f} litres per minute.'),
              ('Should I water clay soil differently?',
               'Yes. Clay absorbs water slowly, so apply the same weekly amount in two or three shorter sessions with time between them to soak in. Watering clay in one long run usually wastes water as runoff.')],
     min_words=600)

# ---------------------------------------------------------------- Water leak
dpm, ml = 30.0, 0.25
day_L = dpm * ml * 1440 / 1000
yr_L = day_L * 365
assert abs(day_L - 10.8) < 1e-9 and abs(yr_L - 3942) < 1e-6
# measuring the drip: 10 minutes in a jug
jug_min = 10
jug_ml = dpm * jug_min * ml
assert abs(jug_ml - 75) < 1e-9
# cost at 3 per m3 combined water and sewer
price = 3.0
cost_yr = yr_L / 1000 * price
assert abs(cost_yr - 11.826) < 1e-9
# hot tap energy: heat by 35 K
dT = 35
kwh_hot = yr_L * 4.186 * dT / 3600
assert abs(kwh_hot - 160.42) < 0.01
# table
lrows = ''
for d in (5, 10, 30, 60, 120):
    dd = d * ml * 1440 / 1000
    yy = dd * 365
    lrows += f"| {d} | {dd:.1f} L | {yy:,.0f} L | {yy / 1000:.2f} m³ | {yy / 150:.0f} |\n"
# 10 second count error
c10_low, c10_high = 4 * 6, 6 * 6
# drip size error
big = dpm * 0.5 * 1440 / 1000 * 365

edit('ecology/water-leak', date=U,
     intro=("A dripping tap wastes far more water than it looks like it should, often thousands of litres a year from a single worn washer. "
            "This water leak calculator multiplies the drips per minute by the volume of each drip to give the water lost per day and per year.\n\n"
            "Householders use it to decide whether a repair is urgent, landlords and schools use it to prioritise maintenance, and teachers use it for water saving lessons."),
     phrase='water leak calculator',
     body_add=f'''## How the default result is worked out

There are 1,440 minutes in a day. At {dpm:g} drips a minute and {ml} ml a drip:

- Per day = {dpm:g} × {ml} × 1,440 ÷ 1,000 = **{day_L:.1f} L**
- Per year = {day_L:.1f} × 365 = **{yr_L:,.0f} L**, which is {yr_L / 1000:.2f} m³ or about {yr_L / 150:.0f} full baths of 150 L

## Measuring your own drip

The drip volume of 0.25 ml is only an estimate; a tap with a larger spout can produce drips twice that size. To measure it, count drips for a full minute, then put a measuring jug under the tap for {jug_min} minutes. At {dpm:g} drips a minute and {ml} ml a drip, the jug collects {jug_ml:.0f} ml. Divide what you collect by the number of drips ({dpm:g} × {jug_min} = {dpm * jug_min:.0f}) to get the real drip size and enter it in the calculator. For faster leaks, time how long it takes to fill a 100 ml measure.

## Water lost by drip rate

At {ml} ml per drip:

| Drips per minute | Per day | Per year | Per year (m³) | Baths of 150 L |
|---|---|---|---|---|
{lrows}
## What the leak costs

Many water suppliers charge for water in and sewage out by the cubic metre. At a combined {price:g} per m³, the default leak costs {yr_L / 1000:.3f} × {price:g} = **{cost_yr:.2f} a year**. If it is a hot tap, the water has also been heated: raising {yr_L:,.0f} L by {dT} °C takes {yr_L:,.0f} × 4.186 × {dT} ÷ 3,600 = **{kwh_hot:.0f} kWh** a year. At 0.15 per kWh of electricity that is {kwh_hot * 0.15:.2f}, more than the water charge.

## Common mistakes

- **Counting for only ten seconds.** Drips are irregular; 4 to 6 drips in ten seconds scales to anywhere from {c10_low} to {c10_high} a minute. Count for a full minute, or two.
- **Assuming every drip is 0.25 ml.** A 0.5 ml drip doubles the result to {big:,.0f} L a year at 30 drips a minute. Measure with a jug when the number matters.
- **Ignoring the energy in a hot tap.** With an electric water heater, the heating cost of a dripping hot tap is often larger than the water charge.
- **Running the meter test with appliances on.** A dishwasher, washing machine, ice maker or water softener refilling will move the meter and look like a leak.
- **Treating a thin stream as drips.** Once the drips join into a stream the loss jumps to hundreds of litres a day; time how long it takes to fill a jug instead of counting.
''',
     faq_add=[('Does a dripping hot tap cost more than a cold one?',
               f'Yes. As well as the water, you pay to heat it. The default leak of {yr_L:,.0f} litres a year heated by {dT} °C uses about {kwh_hot:.0f} kWh of energy.'),
              ('How do I measure the size of a drip?',
               f'Count the drips in one minute, then catch them in a measuring jug for {jug_min} minutes and divide the volume by the number of drips. {jug_ml:.0f} ml from {dpm * jug_min:.0f} drips is {ml} ml per drip.')],
     min_words=600)

# ---------------------------------------------------------------- Carbon offset cost
t_t, p = 5.0, 15.0
cost = t_t * 1000 / 1000 * p
mon = cost / 12
assert cost == 75 and abs(mon - 6.25) < 1e-9
# blended portfolio: 80% avoidance at 12, 20% removal at 400
share_r, pa, pr_ = 0.2, 12.0, 400.0
blend_cost = t_t * (1 - share_r) * pa + t_t * share_r * pr_
blend_avg = blend_cost / t_t
assert abs(blend_cost - 448) < 1e-9 and abs(blend_avg - 89.6) < 1e-9
# rising price path: removal share growing 10% per year from 20%
prow = ''
for yr_i, sh in enumerate((0.1, 0.2, 0.3, 0.5, 1.0)):
    cst = t_t * (1 - sh) * pa + t_t * sh * pr_
    prow += f"| {sh * 100:.0f}% | {cst:,.2f} | {cst / 12:,.2f} | {cst / t_t:,.2f} |\n"
# price per kg conversions
krows = ''
for pt in (5, 15, 30, 100, 600):
    krows += f"| {pt} | {pt / 1000:.3f} | {pt / 1000 * 0.45359237:.4f} | {pt * 0.90718474:.2f} |\n"
# event: 120 attendees, 0.25 t each for travel
att, per = 120, 0.25
ev_t = att * per
ev_cost = ev_t * p
assert ev_t == 30 and ev_cost == 450

edit('ecology/carbon-offset-cost', date=U,
     body_add=f'''## Blending cheap and removal credits

Many buyers combine low cost avoidance credits with a share of durable removals. Offsetting the default 5 t with 80% avoidance credits at {pa:g} and 20% removal credits at {pr_:g}:

- Avoidance: {t_t * (1 - share_r):g} t × {pa:g} = {t_t * (1 - share_r) * pa:,.2f}
- Removal: {t_t * share_r:g} t × {pr_:g} = {t_t * share_r * pr_:,.2f}
- Total = **{blend_cost:,.2f}**, an average of **{blend_avg:.2f} per tonne**

Enter 5 t and {blend_avg:.2f} in the calculator to get the same total and a monthly budget of {blend_cost / 12:.2f}. The removal share drives the bill:

| Removal share | Per year | Per month | Average per tonne |
|---|---|---|---|
{prow}
## Prices quoted per kilogram or per short ton

Some shops quote per kilogram or, in the US, per short ton (2,000 lb, or 0.907 t). Convert to a price per metric tonne before entering it:

| Price per tonne | Per kg | Per lb | Per short ton |
|---|---|---|---|
{krows}
## Budgeting for an event

For a conference of {att} people whose travel averages {per} t of CO2 each, the total is {att} × {per} = {ev_t:.0f} t. At {p:g} per tonne that is **{ev_cost:,.2f}**, or {ev_cost / att:.2f} per attendee, which some organisers add to the ticket price.
''',
     faq_add=[('What does a mix of avoidance and removal credits cost?',
               f'Work out each part separately and add them. For 5 t with 80% at {pa:g} and 20% at {pr_:g} per tonne, the total is {blend_cost:,.2f}, an average of {blend_avg:.2f} per tonne.'),
              ('How do I convert a price per kg of CO2 to a price per tonne?',
               'Multiply by 1,000. A price of 0.015 per kg is 15 per tonne, and a price per short ton divided by 0.907 gives the price per metric tonne.')],
     min_words=600)

print('done')

# ======================================================================= SECTION _expand_c5.py
"""Expand (2026-12-04), section c5: ecology/compost-ratio, ecology/solar-system-size, ecology/electricity-co2,
ecology/bike-vs-car, ecology/tree-offset, ecology/battery-storage.
Rewrites each intro as 2 short paragraphs, adds a second worked scenario, practice notes, computed tables,
Common mistakes and FAQs. Every number is computed here from each page's inputs and equations.
Each page already had a worked example for its defaults, so the new examples use different inputs.
Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-04'
M = chr(0x2212)


def c(x, d=0):
    return f"{x:,.{d}f}"


# ---------------------------------------------------------------- Compost C:N ratio
def cn(m1, c1, n1, m2, c2, n2):
    return (m1 * c1 + m2 * c2) / (m1 * n1 + m2 * n2)


m1, c1, n1, m2, c2, n2 = 10.0, 0.50, 0.008, 15.0, 0.40, 0.025
cn0 = cn(m1, c1, n1, m2, c2, n2)
assert round(cn0, 1) == 24.2
rb, rg = c1 / n1, c2 / n2
assert rb == 62.5 and abs(rg - 16) < 1e-9
avg_simple = (rb + rg) / 2
avg_w = (m1 * rb + m2 * rg) / (m1 + m2)
# browns needed for 30:1 with 15 kg greens
R = 30.0
need = m2 * (c2 - R * n2) / (R * n1 - c1)
assert abs(cn(need, c1, n1, m2, c2, n2) - 30) < 1e-9 and abs(need - 20.19) < 0.01
# cardboard scenario: cardboard 45% C, 0.13% N (about 350:1) mixed with grass 45% C, 2.5% N (18:1)
cbC, cbN, grC, grN, grM = 0.45, 0.0013, 0.45, 0.025, 20.0
cb_need = grM * (grC - R * grN) / (R * cbN - cbC)
assert cb_need > 0
assert abs(cn(cb_need, cbC, cbN, grM, grC, grN) - 30) < 1e-9
crows = ''
for mb in (0, 5, 10, 15, 20, 25, 30):
    crows += f"| {mb} kg | 15 kg | {cn(mb, c1, n1, m2, c2, n2):.1f} : 1 |\n"
# wet weight mistake: food scraps 80% water, percentages on dry basis
dry_g = m2 * 0.2
cn_wet_err = cn(m1, c1, n1, dry_g, c2, n2)

edit('ecology/compost-ratio', date=U,
     intro=("The carbon to nitrogen (C:N) ratio tells you whether a compost pile has enough carbon-rich browns to balance its nitrogen-rich greens. "
            "This compost C:N ratio calculator combines the weight, carbon content and nitrogen content of two materials into the ratio of the whole mix.\n\n"
            "Home gardeners, allotment holders and community composting sites use it to plan a pile that heats up quickly, breaks down evenly and does not smell of ammonia."),
     phrase='compost C:N ratio calculator',
     body_add=f'''## Working out how many browns to add

The calculator gives the ratio of a mix, but it can also be turned around to find the brown weight that hits a target ratio R:

<p class="formula">m₁ = m₂ (C₂ {M} R·N₂) ÷ (R·N₁ {M} C₁)</p>

With the same 15 kg of food scraps (40% C, 2.5% N) and dry leaves at 50% C and 0.8% N, a target of 30 : 1 needs 15 × (0.40 {M} 0.75) ÷ (0.24 {M} 0.50) = **{need:.1f} kg of leaves**, about double the default 10 kg.

Effect of the brown weight on the default mix:

| Dry leaves | Food scraps | Mix C:N |
|---|---|---|
{crows}
A second scenario: {grM:.0f} kg of fresh grass clippings (45% C, 2.5% N, about 18 : 1) balanced with shredded cardboard (45% C, 0.13% N, about 350 : 1). Reaching 30 : 1 takes only **{cb_need:.1f} kg of cardboard**, because cardboard is so carbon-rich that a small amount shifts the ratio a long way.

## Where the carbon and nitrogen figures come from

Laboratory figures come from drying a sample and analysing it by combustion, so published carbon and nitrogen percentages are almost always on a **dry-weight basis**. Most tables quote only the C:N ratio of each material. If that is all you have, assume about 45 to 50% carbon for plant material and set nitrogen to carbon ÷ ratio, for example 50% ÷ 62.5 = 0.8% for the default leaves.

## Common mistakes

- **Mixing wet weights with dry-basis percentages.** Food scraps are often around 80% water. If the 15 kg of scraps is really only {dry_g:.0f} kg of dry matter, the true ratio is {cn_wet_err:.1f} : 1, not {cn0:.1f} : 1. Use dry weights, or make the same moisture allowance for both materials.
- **Averaging the two ratios.** The leaves are 62.5 : 1 and the scraps 16 : 1, but the mix is not their average of {avg_simple:.1f}, nor the weight-averaged {avg_w:.1f}. Carbon and nitrogen must be totalled separately, which is what the formula does, giving {cn0:.1f} : 1.
- **Measuring by volume.** A bucket of dry leaves weighs a fraction of a bucket of food scraps, so equal volumes are very different masses. Weigh a typical bucket of each once and convert.
- **Treating all carbon as equal.** Wood chips and sawdust hold much of their carbon in lignin, which breaks down slowly, so a mix with woody browns behaves as if its ratio were lower than the calculated figure.
- **Ignoring moisture and air.** A pile at the ideal ratio still stalls if it is dry or packed solid. The ratio sets the food supply; water and turning keep the microbes working.
''',
     faq_add=[('How much brown material do I need for my kitchen scraps?',
               f'Use m₁ = m₂ (C₂ {M} R·N₂) ÷ (R·N₁ {M} C₁). For 15 kg of food scraps and dry leaves at 50% C and 0.8% N, a 30 : 1 pile needs about {need:.0f} kg of leaves.'),
              ('Should I enter wet or dry weights?',
               'Carbon and nitrogen percentages in published tables are normally on a dry-weight basis, so dry weights give the most accurate ratio. If you only know wet weights, estimate the water content of each material and remove it first.')],
     min_words=600)

# ---------------------------------------------------------------- Solar system size
def size(use, psh, pr, pw):
    kw = use / 30 / (psh * pr)
    n = math.ceil(kw * 1000 / pw)
    return kw, n, n * 2.2


kw0, n0, a0 = size(400, 5, 0.75, 450)
assert round(kw0, 2) == 3.56 and n0 == 8 and abs(a0 - 17.6) < 1e-9
inst0 = n0 * 450 / 1000
gen0 = inst0 * 5 * 0.75 * 30
assert inst0 == 3.6 and abs(gen0 - 405) < 1e-9
# second scenario: 650 kWh, 4 peak sun hours, PR 80%, 550 W panels
u2, p2, r2, w2 = 650, 4.0, 0.80, 550
kw2, n2s, a2 = size(u2, p2, r2, w2)
inst2 = n2s * w2 / 1000
assert n2s == math.ceil(kw2 * 1000 / w2)
srows = ''
for h in (3, 3.5, 4, 4.5, 5, 5.5, 6):
    k, n, a = size(400, h, 0.75, 450)
    srows += f"| {h:g} h | {k:.2f} kWp | {n} | {a:.1f} m² |\n"
# daylight hours mistake: 12 h
kw_dl, n_dl, _ = size(400, 12, 0.75, 450)
# winter sizing: 3 h instead of 5
kw_w, n_w, _ = size(400, 3, 0.75, 450)

edit('ecology/solar-system-size', date=U,
     intro=("A rooftop solar array has to be big enough to make the energy you use, after allowing for local sunshine and real-world losses. "
            "This solar system size calculator turns monthly kWh into the kWp of panels, the panel count and the roof area needed.\n\n"
            "Homeowners use it before asking installers for quotes, and installers use it for quick first estimates. See this detailed [solar PV system sizing calculation](https://www.instrumentationblog.in/solar-pv-system-sizing-calculation/) for the full method."),
     phrase='solar system size calculator',
     body_add=f'''## What the rounded panel count really delivers

The panel count is rounded up, so the installed array is a little larger than the calculated size. For the default inputs, 8 panels × 450 W = **{inst0:.1f} kWp**, which at 5 peak sun hours and a 75% performance ratio makes about {inst0:.1f} × 5 × 0.75 × 30 = **{gen0:.0f} kWh a month**, just above the 400 kWh target.

## Second example: a bigger home in a less sunny place

A household using {u2} kWh a month, in a location with {p2:g} peak sun hours and a well-ventilated system with an {r2 * 100:.0f}% performance ratio, choosing {w2} W panels:

- Daily use = {u2} ÷ 30 = {u2 / 30:.2f} kWh
- System size = {u2 / 30:.2f} ÷ ({p2:g} × {r2:.2f}) = **{kw2:.2f} kWp**
- Panels = {kw2 * 1000:,.0f} ÷ {w2} rounded up = **{n2s}** (installed {inst2:.2f} kWp)
- Panel area ≈ {n2s} × 2.2 = **{a2:.1f} m²**

## Effect of peak sun hours

400 kWh a month, performance ratio 75%, 450 W panels:

| Peak sun hours | System size | Panels | Panel area |
|---|---|---|---|
{srows}
## Finding peak sun hours and performance ratio

Peak sun hours are the daily solar irradiation on the panel plane in kWh/m², because 1 kWh/m² equals one hour of the 1,000 W/m² test-condition sunlight. Free tools such as PVGIS and NREL PVWatts give the yearly average for any location, tilt and orientation. The performance ratio bundles every loss between the panel label and the meter: heat, inverter conversion, wiring, dust and mismatch. Most well-built rooftop systems fall between about 75% and 85%; hot climates and shaded or dusty roofs sit at the low end.

## Common mistakes

- **Using daylight hours.** Entering 12 hours of daylight instead of 5 peak sun hours gives only {kw_dl:.2f} kWp ({n_dl} panels), less than half the array actually needed.
- **Sizing from summer sunshine.** Use the yearly average unless the system must cover winter on its own. Sizing for 3 winter sun hours instead of a 5 hour average needs {kw_w:.2f} kWp ({n_w} panels).
- **Thinking a bigger panel rating means a smaller system.** The kWp needed depends only on use, sunshine and losses; higher-wattage panels just reduce the panel count.
- **Taking 2.2 m² per panel as the roof needed.** That is panel area only. Edge setbacks, walkways and row spacing on flat roofs add a lot, as the shadow-free guide above shows.
- **Using one month's bill.** Air conditioning or heating makes use swing by season. Average twelve months of bills before entering the monthly figure.
''',
     faq_add=[('What performance ratio should I use?',
               'About 75% is a safe default. Well-ventilated systems in mild climates with a modern inverter can reach 80% to 85%, while hot, dusty or partly shaded roofs may be closer to 70%.'),
              ('Does a higher panel wattage reduce the system size?',
               f'No. The kWp needed stays the same; only the panel count changes. For 400 kWh a month at 5 sun hours and 75% PR you need {kw0:.2f} kWp either way, which is 8 panels of 450 W or {math.ceil(kw0 * 1000 / 550)} panels of 550 W.')],
     min_words=600)

# ---------------------------------------------------------------- Electricity CO2
kwh0, ef0 = 300, 0.7
mm = kwh0 * ef0
yy = mm * 12
assert mm == 210 and yy == 2520
# EV charging scenario
evkm, evcons, chg_loss = 1200, 0.18, 0.10
ev_kwh = evkm * evcons * (1 + chg_loss)
ev_m = ev_kwh * ef0
ice_m = evkm * 160 / 1000
assert abs(ev_kwh - 237.6) < 1e-9 and abs(ev_m - 166.32) < 1e-9 and ice_m == 192
grows = ''
for name, f in (('0.9 (very coal-heavy)', 0.9), ('0.7 (default)', 0.7), ('0.45', 0.45), ('0.35', 0.35), ('0.2', 0.2), ('0.05', 0.05)):
    grows += f"| {name} | {kwh0 * f:.0f} kg | {kwh0 * f * 12 / 1000:.2f} t | {ev_kwh * f:.0f} kg |\n"
# grams mistake
g_err = kwh0 * 700
# losses: generation factor 0.62 + 12% losses
gen_f, loss = 0.62, 0.12
cons_f = gen_f / (1 - loss)

edit('ecology/electricity-co2', date=U,
     intro=("Every kWh you use carries a carbon footprint that depends on how your grid generates power, from coal to wind and nuclear. "
            "This electricity CO₂ emissions calculator multiplies your monthly use by the grid emission factor to give monthly and yearly CO₂.\n\n"
            "Households use it to understand their footprint, small businesses use it for Scope 2 reporting, and anyone weighing solar panels, an electric car or a heat pump can use it to compare options."),
     phrase='electricity CO₂ emissions calculator',
     body_add=f'''## Second example: charging an electric car

An electric car driven {evkm:,} km a month at {evcons} kWh/km, with about {chg_loss * 100:.0f}% lost in charging, draws {evkm:,} × {evcons} × {1 + chg_loss:.2f} = **{ev_kwh:.1f} kWh** from the grid. On a 0.7 kg/kWh grid that is **{ev_m:.0f} kg of CO₂ a month**. A petrol car emitting 160 g/km at the tailpipe over the same distance releases {ice_m:.0f} kg, so even on a coal-heavy grid the electric car is lower, and the gap widens quickly as the grid gets cleaner.

## Same use on different grids

| Grid factor (kg/kWh) | 300 kWh home, per month | Same home, per year | EV above, per month |
|---|---|---|---|
{grows}
## Choosing the right factor

National energy agencies and utilities publish an average factor every year. Corporate reporting under the GHG Protocol uses two methods: **location-based** (the average factor of the local grid) and **market-based** (the factor of the electricity actually contracted, such as a green tariff backed by certificates). Some published figures are per kWh generated and some per kWh consumed. The consumed figure is higher because of transmission and distribution losses: a generation factor of {gen_f} with {loss * 100:.0f}% losses becomes {gen_f} ÷ {1 - loss:.2f} = {cons_f:.2f} kg per kWh delivered.

Your monthly kWh is on your bill or meter. Smart meters can also show hourly use, which matters if your grid publishes hourly factors.

## Common mistakes

- **Mixing grams and kilograms.** Factors are often quoted in g/kWh. Entering 700 instead of 0.7 gives {c(g_err)} kg a month, a thousand times too high.
- **Using an out-of-date factor.** Many grids have cut their factor sharply in a decade. Use the latest year available.
- **Confusing average and marginal factors.** The average factor suits a footprint. The marginal factor, often gas or coal, is the better guide to the effect of adding or removing a load.
- **Comparing CO₂ with CO₂e.** Some factors include methane and nitrous oxide as CO₂ equivalent; others are CO₂ only. Use the same basis for everything you compare.
- **Counting rooftop solar twice.** Enter only the kWh bought from the grid. Solar you use yourself is already missing from that figure.
''',
     faq_add=[('What is the difference between location-based and market-based emissions?',
               'Location-based uses the average emission factor of the grid you are connected to. Market-based uses the factor of the electricity you buy under contract, such as a renewable tariff backed by certificates. Corporate reports under the GHG Protocol usually show both.'),
              ('Is charging an electric car on a coal-heavy grid still lower in CO₂?',
               f'Usually yes for running emissions. {evkm:,} km at {evcons} kWh/km plus 10% charging losses is {ev_kwh:.0f} kWh, or {ev_m:.0f} kg of CO₂ at 0.7 kg/kWh, against {ice_m:.0f} kg from a petrol car emitting 160 g/km.')],
     min_words=600)

# ---------------------------------------------------------------- Bike vs car
def bike(d_km, n, ck, g):
    km = d_km * 1000 * 2 * n * 46   # metres
    return km / 1000, km / 1000 * ck, km / 1000 * g / 1000, km / 1000 * 30


k0, s0, co0, kc0 = bike(8, 3, 0.25, 160)
assert k0 == 2208 and abs(s0 - 552) < 1e-9 and abs(co0 - 353.28) < 1e-9 and kc0 == 66240
# second scenario: 12 km each way, 5 days, 0.30 per km, 120 g/km
k2, s2, co2_2, kc2 = bike(12, 5, 0.30, 120)
assert k2 == 5520 and abs(s2 - 1656) < 1e-9 and abs(co2_2 - 662.4) < 1e-9
# bike purchase break-even
bike_cost, upkeep = 800, 100
be_yr = bike_cost / (s0 - upkeep)
# fuel only vs full cost: 6.5 L/100 km at 1.60 per litre
fuel_km = 6.5 / 100 * 1.60
k_fuel = bike(8, 3, fuel_km, 160)[1]
# real-world vs lab CO2: 20% higher
co_rw = bike(8, 3, 0.25, 160 * 1.2)[2]
# one way mistake
k_ow = 8 * 3 * 46
drows = ''
for days in (1, 2, 3, 4, 5):
    kk, ss, cc, kc = bike(8, days, 0.25, 160)
    drows += f"| {days} | {c(kk)} km | {ss:.0f} | {cc:.0f} kg | {c(kc)} kcal |\n"

edit('ecology/bike-vs-car', date=U,
     intro=("Swapping car trips to work for a bicycle saves running costs, cuts exhaust emissions and adds daily exercise. "
            "This bike vs car commute savings calculator turns your one-way distance and cycling days into yearly kilometres, money saved, CO₂ avoided and calories burned.\n\n"
            "Commuters use it to decide whether a bike or e-bike pays for itself, and employers use it to show the benefit of cycle-to-work schemes, bike parking and showers."),
     phrase='bike vs car commute savings calculator',
     body_add=f'''## Second example: a daily 12 km commute

Someone cycling 12 km each way five days a week, replacing a car that costs 0.30 per km and emits 120 g CO₂/km:

- Distance = 12 × 2 × 5 × 46 = **{c(k2)} km** a year
- Money saved = {c(k2)} × 0.30 = **{c(s2)}**
- CO₂ avoided = {c(k2)} × 120 g = **{co2_2:.0f} kg**
- Energy = {c(k2)} × 30 = about **{c(kc2)} kcal**

## Days per week for the default 8 km commute

Car at 0.25 per km and 160 g/km, 46 weeks:

| Days a week | Distance | Saved | CO₂ avoided | Calories |
|---|---|---|---|---|
{drows}
## Does the bike pay for itself?

At the default saving of {s0:.0f} a year, an {bike_cost} commuting bike with about {upkeep} a year of tyres, chains and servicing pays back in {bike_cost} ÷ ({s0:.0f} {M} {upkeep}) = **{be_yr:.1f} years**. Add lights, a lock and rain gear to the purchase price if you do not already own them.

## Choosing the car cost per km

The right figure is the cost that actually stops when you leave the car at home. Fuel, tyres, servicing wear and parking stop. Insurance, road tax and most depreciation continue if the household keeps the car. Fuel alone at 6.5 L/100 km and 1.60 per litre is {fuel_km:.3f} per km, which would show a saving of only {k_fuel:.0f} for the default commute. If cycling lets you sell a car altogether, use the full cost of ownership per km instead.

## Common mistakes

- **Entering the round trip as the distance.** The field is one way; the calculator doubles it. Entering 16 km for an 8 km commute doubles every result.
- **Counting fixed car costs you still pay.** If the car stays in the drive, savings from insurance and depreciation are not real.
- **Trusting the lab CO₂ figure.** Real-world emissions are often 20% or more above the official test value, which would raise the default {co0:.0f} kg to about {co_rw:.0f} kg.
- **Treating the calories as exact.** 30 kcal/km is a moderate-pace average; heavier riders, hills and headwinds burn more, while an e-bike burns noticeably less.
- **Forgetting the weeks off.** The calculator assumes 46 cycling weeks. If you cycle only in the warmer months, cut the days per week to match the yearly average.
''',
     faq_add=[('Should the car cost per km include insurance and depreciation?',
               'Only if cycling removes them. If the household keeps the car, use the costs that stop when it stays parked: fuel, tyres, wear and parking. If cycling lets you sell the car, use the full cost of ownership per km.'),
              ('How long does a commuting bike take to pay for itself?',
               f'Divide the bike price by the yearly saving minus upkeep. With the default 8 km commute three days a week saving {s0:.0f} a year, an {bike_cost} bike with {upkeep} of yearly upkeep pays back in about {be_yr:.1f} years.')],
     min_words=600)

# ---------------------------------------------------------------- Trees to offset
co2_0, per0 = 2.0, 21.0
n_0 = math.ceil(co2_0 * 1000 / per0)
assert n_0 == 96
# second scenario: electricity footprint 2.52 t with young trees at 7.5 kg and 80% survival
e2 = 2.52
young = 7.5
n_young = math.ceil(e2 * 1000 / young)
surv = 0.8
n_plant = math.ceil(n_young / surv)
n_mat = math.ceil(e2 * 1000 / per0)
assert n_mat == 120 and n_young == 336 and n_plant == 420
dens = 1000
ha = n_plant / dens
# biomass behind 21 kg CO2
CF = 44 / 12
cpart = per0 / CF
biom = cpart / 0.5
trows = ''
for p in (5, 10, 15, 21, 30, 50):
    nn = math.ceil(co2_0 * 1000 / p)
    trows += f"| {p} kg | {nn} | {nn / 1000:.2f} ha at 1,000 trees/ha |\n"
# carbon vs CO2 mistake
n_c = math.ceil(co2_0 * 1000 / cpart)

edit('ecology/tree-offset', date=U,
     intro=("Growing trees pull carbon dioxide from the air and store the carbon in wood, roots and soil. "
            "This trees to offset CO₂ calculator divides a yearly amount of CO₂ by the CO₂ each tree absorbs per year to give the number of trees needed.\n\n"
            "Households and small businesses use it to put a carbon footprint into perspective, and schools and community groups use it when planning tree-planting projects and the land they need."),
     phrase='trees to offset CO₂ calculator',
     body_add=f'''## Second example: young trees and survival losses

Suppose you want to offset the {e2} t a year from 300 kWh a month of electricity on a 0.7 kg/kWh grid. At the mature-tree average of 21 kg the answer is {n_mat} trees. Newly planted saplings absorb far less, so at {young} kg each it becomes {e2 * 1000:,.0f} ÷ {young} = **{n_young} trees**. If about {surv * 100:.0f}% survive, you need to plant {n_young} ÷ {surv} = **{n_plant} trees**, roughly {ha:.2f} ha at {dens:,} trees per hectare.

## Trees needed for 2 tonnes a year

| CO₂ per tree per year | Trees needed | Land at typical planting density |
|---|---|---|
{trows}
## How tree uptake is measured

Foresters measure trunk diameter at breast height (1.3 m) and tree height, then use species-specific allometric equations to estimate the dry biomass of trunk, branches and roots. Roughly half of dry wood is carbon, and each kilogram of carbon corresponds to 44 ÷ 12 = {CF:.2f} kg of CO₂. Working backwards, the 21 kg default means a tree storing {per0:.0f} ÷ {CF:.2f} = {cpart:.2f} kg of carbon a year, which is about {biom:.1f} kg of new dry wood. Repeating the measurement after several years gives the growth rate for a given site.

## Common mistakes

- **Mixing up carbon and CO₂.** A figure of {cpart:.2f} kg of carbon per tree entered as CO₂ would suggest {n_c} trees instead of {n_0}. Multiply carbon by {CF:.2f} first.
- **Using the mature rate for new plantings.** Saplings can take 10 to 20 years to reach mature uptake rates, so early-year offsets are much smaller.
- **Treating yearly uptake as a one-off.** The result is trees that absorb the amount every year. A single year's emissions spread over a tree's life needs far fewer trees but takes decades.
- **Ignoring losses.** Trees die from drought, pests, fire and felling. Plant extra to allow for survival, and remember that a burned tree returns its carbon.
- **Forgetting permanence.** The carbon is only stored while the forest stands, so a planting that is cleared later cancels the offset.
''',
     faq_add=[('Why is the number of trees to plant higher than the number calculated?',
               f'The calculator assumes every tree survives and grows at the rate you enter. Saplings absorb less and some die, so for {e2} t a year at {young} kg per young tree with {surv * 100:.0f}% survival you would plant about {n_plant} trees rather than {n_mat} mature ones.'),
              ('How is the CO₂ absorbed by a tree worked out?',
               f'From the growth in dry biomass, estimated from trunk diameter and height. About half of dry wood is carbon, and each kg of carbon equals {CF:.2f} kg of CO₂, so 21 kg of CO₂ a year corresponds to about {biom:.1f} kg of new dry wood.')],
     min_words=600)

# ---------------------------------------------------------------- Battery storage
def batt(load, days, dod, eff, V):
    k = load * days / (dod * eff)
    return k, k * 1000 / V


b0, ah0 = batt(6, 1, 0.9, 0.9, 48)
assert round(b0, 1) == 7.4 and round(ah0) == 154
# off-grid lead-acid cabin
lb, ah_l = batt(3, 3, 0.5, 0.8, 24)
assert abs(lb - 22.5) < 1e-9 and abs(ah_l - 937.5) < 1e-9
brows = ''
for days in (0.5, 1, 2, 3):
    lfp = batt(6, days, 0.9, 0.9, 48)[0]
    la = batt(6, days, 0.5, 0.8, 48)[0]
    brows += f"| {days:g} | {lfp:.1f} kWh | {la:.1f} kWh |\n"
# 12 V mistake
ah12 = b0 * 1000 / 12
# inverter idle draw
idle_w = 30
idle_kwh = idle_w * 24 / 1000
b_idle = batt(6 + idle_kwh, 1, 0.9, 0.9, 48)[0]
# current at 3 kW
I12, I48 = 3000 / 12, 3000 / 48

edit('ecology/battery-storage', date=U,
     intro=("A home battery stores solar or grid energy so it can be used at night or during a power cut. "
            "This solar battery storage size calculator finds the capacity in kWh and amp-hours from your daily load, days of backup, usable depth of discharge and round-trip efficiency.\n\n"
            "Homeowners use it to compare battery quotes, while installers and off-grid builders use it to size LFP or lead-acid banks at 12, 24 or 48 V."),
     phrase='solar battery storage size calculator',
     body_add=f'''## Second example: an off-grid cabin on lead-acid

A cabin using 3 kWh a day that must ride through 3 cloudy days, on a 24 V lead-acid bank kept to 50% depth of discharge with 80% round-trip efficiency:

- Capacity = 3 × 3 ÷ (0.50 × 0.80) = **{lb:.1f} kWh**
- At 24 V = {lb:.1f} × 1,000 ÷ 24 = **{ah_l:.1f} Ah**, so about {math.ceil(ah_l / 100) * 100:,} Ah of cells in practice

That is three times the default home battery even though the daily load is half, because of the extra days and the shallow lead-acid discharge.

## Days of autonomy and chemistry

6 kWh a day, 48 V bank. LFP at 90% DoD and 90% efficiency; lead-acid at 50% DoD and 80% efficiency:

| Days of autonomy | LFP capacity | Lead-acid capacity |
|---|---|---|
{brows}
## Measuring your daily load

The easiest source is a smart meter or monitoring app showing kWh used overnight or on an average day. Without one, list each appliance's power in watts and its hours of use, multiply, add the products and divide by 1,000. For backup sizing, include only the circuits the battery will actually feed. Check the inverter's own idle consumption too: it runs all day whether or not anything is switched on.

## Power as well as energy

Capacity in kWh says how long the battery lasts; its continuous power rating in kW says what it can run at once. A battery can have enough kWh and still trip when a pump, kettle and air conditioner start together, so check the battery and inverter kW ratings against your peak load.

## Common mistakes

- **Confusing kW and kWh.** A 5 kW inverter says nothing about storage, and a 10 kWh battery says nothing about how much it can power at once.
- **Using nominal capacity as usable.** A 10 kWh lead-acid bank delivers about 5 kWh if you respect its 50% DoD limit.
- **Quoting Ah at the wrong voltage.** The default {b0:.1f} kWh is {ah0:.0f} Ah at 48 V but {ah12:.0f} Ah at 12 V. Always state the voltage with an Ah figure.
- **Forgetting inverter standby.** A {idle_w} W idle draw adds {idle_kwh:.2f} kWh a day, raising the default requirement from {b0:.1f} to {b_idle:.1f} kWh.
- **Ignoring cold and ageing.** Lead-acid loses noticeable capacity in the cold, and every battery fades over its life. Many designers add 10% to 20% margin.
''',
     faq_add=[('Why are larger battery banks usually 48 V?',
               f'Higher voltage means lower current for the same power. Delivering 3 kW takes {I12:.0f} A at 12 V but only {I48:.1f} A at 48 V, so cables can be thinner, losses are lower and fuses and connectors are easier to size.')],
     min_words=600)

print('done', len(__import__('inplace').DONE))
