"""Batch 2026-12-09 (goes live 2026-12-10): 2 calculators. Statistics (chi-square test for a 2x2 table) and
chemistry (chlorine dose for water treatment). Every table and worked example is computed here from the calculator defaults."""
import sys, math, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from page import page
from ib import intro as _intro
from scipy import stats
D = '2026-12-10'
DASH = re.compile('[' + chr(0x2013) + chr(0x2014) + ']')
DONE = []


def intro(p1, p2, phrase):
    assert phrase.lower() in p1.lower(), phrase
    t = p1 + '\n\n' + p2
    plain = re.sub(r'\]\(ib:[a-z0-9-]+\)', ']', t)
    n = len(plain.split())
    assert 60 <= n <= 90, (phrase, n)
    return _intro(t)


def P(cat, slug, fm, body):
    d = re.search(r'^description: (.*)$', fm, re.M).group(1).strip()
    assert 120 <= len(d) <= 160, (slug, len(d))
    assert 'featured' not in fm
    assert not DASH.search(fm) and not DASH.search(body), slug
    body = re.sub(r'(?<=[\s(*|;])-(?=\d)', '−', body)
    body = re.sub(r'\]\(ib:([a-z0-9-]+)\)', lambda m: f'](https://www.instrumentationblog.in/{m.group(1)}/)', body)
    n = len(body.split())
    assert n >= 520, (slug, n)
    page(cat, slug, fm, body)
    DONE.append(f'{cat}/{slug}')


# ---------------------------------------------------------------- Chi-square test (2x2)
def chi2x2(a, b, c, d, yates=0):
    n = a + b + c + d
    den = (a + b) * (c + d) * (a + c) * (b + d)
    x2 = n * max(0.0, abs(a * d - b * c) - yates * n / 2) ** 2 / den
    p = 2 * (1 - stats.norm.cdf(math.sqrt(x2)))
    E = [(a + b) * (a + c) / n, (a + b) * (b + d) / n, (c + d) * (a + c) / n, (c + d) * (b + d) / n]
    phi = (a * d - b * c) / math.sqrt(den)
    return dict(n=n, x2=x2, p=p, E=E, phi=phi)

ca, cb, cc, cd = 30, 20, 18, 32
CP = chi2x2(ca, cb, cc, cd)
CY = chi2x2(ca, cb, cc, cd, 1)
# cross-checks against scipy
_sp = stats.chi2_contingency([[ca, cb], [cc, cd]], correction=False)
assert abs(_sp[0] - CP['x2']) < 1e-9 and abs(_sp[1] - CP['p']) < 1e-9
_sy = stats.chi2_contingency([[ca, cb], [cc, cd]], correction=True)
assert abs(_sy[0] - CY['x2']) < 1e-9 and abs(_sy[1] - CY['p']) < 1e-9
fisher_p = stats.fisher_exact([[ca, cb], [cc, cd]])[1]
Ea, Eb, Ec, Ed = CP['E']
Emin = min(CP['E'])
ad_bc = ca * cd - cb * cc
cden = (ca + cb) * (cc + cd) * (ca + cc) * (cb + cd)
contrib = [((o - e) ** 2) / e for o, e in zip((ca, cb, cc, cd), CP['E'])]
assert abs(sum(contrib) - CP['x2']) < 1e-9
crit05 = stats.chi2.ppf(0.95, 1)

# critical values table
ALPHAS = (0.10, 0.05, 0.025, 0.01, 0.001)
crit_rows = ''
for df in (1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 30):
    crit_rows += f"| {df} | " + ' | '.join(f"{stats.chi2.ppf(1 - a, df):.3f}" for a in ALPHAS) + " |\n"

# same proportions (60% against 36%), growing samples
size_rows = ''
for ng in (10, 25, 50, 100, 200):
    a_, c_ = round(0.6 * ng), round(0.36 * ng)
    r1, r2 = chi2x2(a_, ng - a_, c_, ng - c_), chi2x2(a_, ng - a_, c_, ng - c_, 1)
    fp = stats.fisher_exact([[a_, ng - a_], [c_, ng - c_]])[1]
    fmt = lambda v: f"{v:.4f}" if v >= 0.0001 else "< 0.0001"
    size_rows += f"| {ng} per group ({a_} of {ng} against {c_} of {ng}) | {r1['x2']:.3f} | {fmt(r1['p'])} | {fmt(r2['p'])} | {fmt(fp)} |\n"

P('statistics', 'chi-square-test', f'''
title: Chi-Square Test Calculator (2x2 Contingency Table)
description: Run a chi-square test of independence on a 2x2 table: expected counts, chi-square statistic, p-value, Yates correction and the phi effect size.
category: statistics
{intro("A chi-square test checks whether two yes or no variables are related, for example treatment and recovery or supplier and defect rate. This chi-square test calculator takes the four observed counts of a 2x2 contingency table and returns the expected counts, the chi-square statistic, the p-value and the phi coefficient.",
       "Students, researchers, quality engineers and marketers use it to compare two proportions, check A/B test results and confirm software output without tables.", 'chi-square test calculator')}
keywords: [chi square test calculator, chi square calculator, 2x2 contingency table calculator, chi square test of independence, chi square p value, yates continuity correction, phi coefficient]
published: {D}
updated: {D}
variables:
  - id: yc
    label: Test
    default: 0
    options:
      - {{ label: "Pearson chi-square (no correction)", value: 0 }}
      - {{ label: "With Yates continuity correction", value: 1 }}
  - {{ id: a, label: "Group 1, outcome yes (count a)", default: {ca}, min: 0, decimals: 0 }}
  - {{ id: b, label: "Group 1, outcome no (count b)", default: {cb}, min: 0, decimals: 0 }}
  - {{ id: c, label: "Group 2, outcome yes (count c)", default: {cc}, min: 0, decimals: 0 }}
  - {{ id: d, label: "Group 2, outcome no (count d)", default: {cd}, min: 0, decimals: 0 }}
  - {{ id: n, label: Total count N, decimals: 0 }}
  - {{ id: Ea, label: Expected count for a, decimals: 3 }}
  - {{ id: Eb, label: Expected count for b, decimals: 3 }}
  - {{ id: Ec, label: Expected count for c, decimals: 3 }}
  - {{ id: Ed, label: Expected count for d, decimals: 3 }}
  - {{ id: Emin, label: Smallest expected count, decimals: 3, help: 'If any expected count is below 5 the chi-square approximation is unreliable; use Fisher''s exact test instead.' }}
  - {{ id: x2, label: Chi-square statistic (1 degree of freedom), decimals: 4 }}
  - {{ id: p, label: p-value, decimals: 4 }}
  - {{ id: phi, label: Phi coefficient (effect size), decimals: 4 }}
equations:
  - n = a + b + c + d
  - Ea = (a + b) * (a + c) / n
  - Eb = (a + b) * (b + d) / n
  - Ec = (c + d) * (a + c) / n
  - Ed = (c + d) * (b + d) / n
  - Emin = min(min(Ea, Eb), min(Ec, Ed))
  - x2 = n * max(0, abs(a * d - b * c) - yc * n / 2)^2 / ((a + b) * (c + d) * (a + c) * (b + d))
  - p = 2 * (1 - normcdf(sqrt(x2)))
  - phi = (a * d - b * c) / sqrt((a + b) * (c + d) * (a + c) * (b + d))
faq:
  - q: How do I calculate a chi-square test by hand?
    a: "Find each expected count as row total × column total ÷ grand total, then add (observed − expected)² ÷ expected over all four cells. For a 2x2 table the shortcut is χ² = N (ad − bc)² ÷ [(a + b)(c + d)(a + c)(b + d)]. Compare the result with the critical value for 1 degree of freedom, 3.841 at the 5% level."
  - q: What does the p-value of a chi-square test mean?
    a: "It is the probability of a chi-square value at least as large as the one observed if the two variables were really independent. A p-value below your chosen significance level, usually 0.05, means the difference in proportions between the groups is unlikely to be chance alone. It does not tell you how large or important the difference is; use phi or the two proportions for that."
  - q: When should I use the Yates continuity correction?
    a: "Yates subtracts N ÷ 2 from |ad − bc| to make the continuous chi-square curve fit the discrete counts better. It makes the test conservative, so its p-value is larger. Many statisticians prefer the uncorrected Pearson test with large samples and Fisher's exact test with small ones, but some journals and software (R's chisq.test) apply Yates to 2x2 tables by default."
  - q: What is the minimum expected count for a chi-square test?
    a: "The usual rule is that every expected count should be at least 5. With smaller expected counts the chi-square distribution approximates the test statistic poorly and the p-value can be misleading, so use Fisher's exact test, which computes the probability directly from the counts."
  - q: How many degrees of freedom does a chi-square test have?
    a: "For a test of independence on a table with r rows and c columns, df = (r − 1)(c − 1), so a 2x2 table always has 1. For a goodness of fit test with k categories, df = k − 1 minus one more for each parameter estimated from the data."
related: [statistics/p-value, statistics/relative-risk, statistics/two-sample-t-test, statistics/sample-size, statistics/hypergeometric-distribution, statistics/odds-probability]
''', f'''
## How to use the chi-square test calculator

Arrange your data as a 2x2 table: two groups in the rows and an outcome that is either yes or no in the columns. Enter the four **observed counts** (whole numbers of people, parts or events, never percentages). Choose the plain **Pearson** test or the version **with the Yates continuity correction**. The calculator returns the total, the four **expected counts**, the **chi-square statistic**, the **p-value** for 1 degree of freedom and the **phi coefficient**. Check the smallest expected count first: if it is below 5, the p-value is only approximate.

|  | Outcome yes | Outcome no | Row total |
|---|---|---|---|
| Group 1 | a | b | a + b |
| Group 2 | c | d | c + d |
| Column total | a + c | b + d | N |

## Chi-square test formula

The expected count in each cell is what you would see if the outcome did not depend on the group:

<p class="formula">E = (row total × column total) ÷ N &nbsp;·&nbsp; χ² = Σ (O − E)² ÷ E</p>

For a 2x2 table this sum reduces to a shortcut, with the Yates version beside it:

<p class="formula">χ² = N (ad − bc)² ÷ [(a + b)(c + d)(a + c)(b + d)] &nbsp;·&nbsp; χ²<sub>Yates</sub> = N (|ad − bc| − N/2)² ÷ [(a + b)(c + d)(a + c)(b + d)]</p>

With 1 degree of freedom, χ² is the square of a standard normal z, so the p-value is p = 2 [1 − Φ(√χ²)]. The phi coefficient φ = (ad − bc) ÷ √[(a + b)(c + d)(a + c)(b + d)] measures the strength of the association on a scale from −1 to 1.

## Worked example

A trial gives a new treatment to {ca + cb} patients and a placebo to {cc + cd}. With the treatment **{ca}** improve and **{cb}** do not; with the placebo **{cc}** improve and **{cd}** do not ({ca/(ca+cb)*100:.0f}% against {cc/(cc+cd)*100:.0f}%).

- N = {ca} + {cb} + {cc} + {cd} = **{CP['n']}**
- Expected counts: E<sub>a</sub> = {ca+cb} × {ca+cc} ÷ {CP['n']} = **{Ea:g}**, E<sub>b</sub> = {ca+cb} × {cb+cd} ÷ {CP['n']} = **{Eb:g}**, E<sub>c</sub> = **{Ec:g}**, E<sub>d</sub> = **{Ed:g}**. All are well above 5.
- ad − bc = {ca} × {cd} − {cb} × {cc} = {ad_bc}
- χ² = {CP['n']} × {ad_bc}² ÷ ({ca+cb} × {cc+cd} × {ca+cc} × {cb+cd}) = {CP['n']*ad_bc**2:,} ÷ {cden:,} = **{CP['x2']:.4f}**
- p = 2 × [1 − Φ(√{CP['x2']:.4f})] = **{CP['p']:.4f}**, below 0.05, so the improvement rates differ significantly
- φ = {ad_bc} ÷ √{cden:,} = **{CP['phi']:.4f}**, a small to medium association

The cell contributions (O − E)² ÷ E are {contrib[0]:.4f}, {contrib[1]:.4f}, {contrib[2]:.4f} and {contrib[3]:.4f}, which add up to the same {CP['x2']:.4f}. With the Yates correction, χ² = {CY['x2']:.4f} and p = **{CY['p']:.4f}**. Fisher's exact test on the same table gives p = {fisher_p:.4f}. All three agree that the result is significant at the 5% level, since {CP['x2']:.3f} exceeds the critical value of {crit05:.3f}.

## Chi-square critical values

The test is significant at level α when χ² exceeds the value in the table for its degrees of freedom. Computed from the chi-square distribution:

| df | α = 0.10 | α = 0.05 | α = 0.025 | α = 0.01 | α = 0.001 |
|---|---|---|---|---|---|
{crit_rows}
A 2x2 table uses the df = 1 row. A larger r × c table of independence uses df = (r − 1)(c − 1); for example a 3 × 4 table has 6.

## How sample size changes the result

The same improvement rates of 60% against 36% at different group sizes. Pearson, Yates and Fisher p-values:

| Groups | χ² (Pearson) | p (Pearson) | p (Yates) | p (Fisher exact) |
|---|---|---|---|---|
{size_rows}
With 10 or 25 per group the difference is not significant; with 50 or more it is. Statistical significance depends on the sample size as much as on the size of the effect, which is why the phi coefficient (the same {abs(CP['phi']):.2f} in every row) should be reported alongside the p-value.

## How the chi-square test is used in practice

In medicine and public health, the 2x2 chi-square test compares the rate of an outcome between exposed and unexposed people or between a treatment and a control group. In manufacturing, quality engineers use it to ask whether the defect rate differs between two machines, shifts or suppliers. In marketing it is the standard test for an A/B test on conversions, where the rows are the two page versions and the columns are converted and not converted. Survey analysts use larger tables to check whether answers depend on age group or region. The test only says whether an association exists; report the two proportions, their difference or the [relative risk](/statistics/relative-risk/) to say how big it is.

## Common mistakes

- **Entering percentages or means.** The test needs raw counts. 60% of 50 is 30 people, and the result changes completely if 60 is entered instead.
- **Counting a person twice.** Each observation must fall in exactly one cell, and observations must be independent. Before and after measurements on the same people need McNemar's test, not this one.
- **Ignoring small expected counts.** If any expected count is below 5, use Fisher's exact test. The rule applies to expected, not observed, counts.
- **Treating significance as importance.** With thousands of observations a trivial difference gives a tiny p-value. Look at the proportions and at phi.
- **Mixing up the correction.** Yates and Pearson give different p-values near the 0.05 line; state which one you used, and do not switch after seeing the result.
''')

# ---------------------------------------------------------------- Chlorine dose
lQ, lCd, lCr, lw, lrho, ltc = 100.0, 1.5, 0.5, 10.0, 1.16, 30.0
lD = lCd + lCr                                # mg/L = g/m3
lmc = lQ * lD / 1000                          # kg/h of available chlorine
lmd = lmc * 24
lmp = lmc / (lw / 100)                        # kg/h of product
lgL = lw / 100 * lrho * 1000                  # g/L of available chlorine in the product
lVh = lmp / lrho                              # L/h (kg / (kg/L))
lVd = lVh * 24
lCT = lCr * ltc
# product needed per 1,000 m3 of water
PRODS = [('Chlorine gas', 1.00), ('Calcium hypochlorite granules', 0.65), ('Sodium hypochlorite, 12.5% available chlorine', 0.125),
         ('Sodium hypochlorite, 10%', 0.10), ('Household bleach, 5%', 0.05)]
DOSES = (0.5, 1, 2, 5, 10, 50)
prod_rows = ''
for nm, f in PRODS:
    prod_rows += f"| {nm} | " + ' | '.join(f"{dd / f:,.1f} kg" if dd / f < 100 else f"{dd / f:,.0f} kg" for dd in DOSES) + " |\n"
# HOCl fraction against pH, pKa 7.54 at 25 C
pKa = 7.54
hocl_rows = ''
for ph in (6.0, 6.5, 7.0, 7.5, 8.0, 8.5, 9.0):
    f = 1 / (1 + 10 ** (ph - pKa))
    hocl_rows += f"| {ph:.1f} | {f*100:.1f}% | {(1-f)*100:.1f}% |\n"
# NaOCl to available chlorine
fac = 70.906 / 74.442
naocl_rows = ''.join(f"| {x:g}% | {x*fac:.2f}% |\n" for x in (5, 10, 12.5, 15))
# example extras: doubling the residual, and a well shock dose
lD2 = lCd + 1.0
lVh2 = lQ * lD2 / 1000 / (lw / 100) / lrho
# breakpoint: 7.6 mg Cl2 per mg NH3-N theoretical
bp_nh3 = 0.3
bp = 7.6 * bp_nh3

P('chemistry', 'chlorine-dose', f'''
title: Chlorine Dose Calculator (Dosing Rate and Hypochlorite Feed)
description: Calculate the chlorine dose in mg/L from demand and residual, the chlorine feed in kg/day and the hypochlorite pump rate in L/h for any water flow.
category: chemistry
{intro("Chlorine added to water is first used up by its chlorine demand, and only what is left stays as a disinfecting residual. This chlorine dose calculator adds the demand and the target residual to give the dose, then converts it into kg of chlorine per day and litres per hour of hypochlorite.",
       "Water and wastewater operators, plant engineers and pool technicians use it to set dosing pumps, order chemicals and check the CT value that proves disinfection.", 'chlorine dose calculator')}
keywords: [chlorine dose calculator, chlorine dosage calculation, chlorine dosing calculation, sodium hypochlorite dosing calculator, chlorine demand and residual, kg of chlorine per day, chlorine feed rate formula]
published: {D}
updated: {D}
variables:
  - {{ id: Q, label: Water flow rate, family: flow, unit: m3h, imperialUnit: gpm, default: {lQ:g}, min: 0 }}
  - {{ id: Cd, label: Chlorine demand of the water, suffix: mg/L, default: {lCd:g}, min: 0, help: 'Chlorine consumed by organics, iron, manganese, ammonia and sulphide during the contact time. Measure it as dose applied minus residual found in a jar test.' }}
  - {{ id: Cr, label: Target free chlorine residual, suffix: mg/L, default: {lCr:g}, min: 0, help: 'Drinking water typically 0.2 to 1 mg/L at the consumer, at least 0.5 mg/L after 30 min contact (WHO).' }}
  - {{ id: w, label: Available chlorine in the product (by weight), family: percent, unit: '%', default: {lw:g}, min: 0.000001, max: 1, help: 'Chlorine gas 100% · Calcium hypochlorite 65 to 70% · Sodium hypochlorite 5 to 15%. NaOCl % × 0.952 = available chlorine %.' }}
  - {{ id: rho, label: Product density (for liquids), family: density, unit: gcm3, imperialUnit: lbft3, default: {lrho:g}, min: 0.000001, help: 'Sodium hypochlorite is about 1.1 to 1.25 g/cm³ (kg/L) depending on strength and excess caustic; take it from the supplier data sheet.' }}
  - {{ id: tc, label: Contact time at the residual, family: seconds, unit: min, default: {ltc:g}, min: 0 }}
  - {{ id: Dz, label: Chlorine dose, suffix: mg/L, min: 0, decimals: 3 }}
  - {{ id: mc, label: Chlorine feed (as available chlorine), family: massflow, unit: kgh, imperialUnit: lbh, min: 0 }}
  - {{ id: md, label: Chlorine feed per day, suffix: kg/day, min: 0, decimals: 2 }}
  - {{ id: mp, label: Product feed by mass, family: massflow, unit: kgh, imperialUnit: lbh, min: 0 }}
  - {{ id: gL, label: Available chlorine per litre of product, suffix: g/L, min: 0, decimals: 1 }}
  - {{ id: Vh, label: Product dosing pump rate, suffix: L/h, min: 0, decimals: 3 }}
  - {{ id: Vd, label: Product used per day, suffix: L/day, min: 0, decimals: 1 }}
  - {{ id: CT, label: CT value (residual × contact time), suffix: mg·min/L, min: 0, decimals: 1 }}
equations:
  - Dz = Cd + Cr
  - mc = Q * Dz / 1000
  - md = mc * 86400
  - mp = mc / w
  - gL = w * rho
  - Vh = mp / rho * 3600000
  - Vd = Vh * 24
  - CT = Cr * tc / 60
faq:
  - q: How do I calculate chlorine dosage?
    a: "Dose (mg/L) = chlorine demand + target residual. Multiply by the flow: mg/L is the same as g/m³, so kg/h of chlorine = flow in m³/h × dose ÷ 1,000. Divide by the product strength as a fraction to get kg/h of product, and by its density for L/h. For {lQ:g} m³/h and a {lD:g} mg/L dose that is {lmc:g} kg/h of chlorine, or {lVh:.2f} L/h of {lw:g}% hypochlorite."
  - q: What is the difference between chlorine dose, demand and residual?
    a: "The dose is what you add. The demand is what reacts with organics, iron, manganese, ammonia and other substances and is lost. The residual is what remains after the contact time and keeps disinfecting in the network. Dose = demand + residual, so if the demand rises after rain the residual falls unless the dose is increased."
  - q: How much bleach do I need to chlorinate 1,000 litres of water?
    a: "1,000 L is 1 m³, so each mg/L needs 1 g of available chlorine. For 2 mg/L you need 2 g, which is 40 g (about 37 mL) of 5% household bleach. Use only plain, unscented bleach without additives, and check the residual with a test kit after 30 minutes."
  - q: What is a CT value in chlorination?
    a: "CT is the free chlorine residual in mg/L multiplied by the contact time in minutes before the first consumer. Regulators set the CT needed to inactivate Giardia, viruses and bacteria at a given pH and temperature. With {lCr:g} mg/L held for {ltc:g} minutes, CT = {lCT:g} mg·min/L."
  - q: Why does the residual disappear even though I dose more chlorine?
    a: "Water containing ammonia forms chloramines first. Adding chlorine raises the combined residual, then destroys the chloramines so the total residual dips, and only past this breakpoint (about 7.6 mg of chlorine per mg of ammonia nitrogen in theory, 8 to 10 in practice) does free chlorine build up."
related: [chemistry/ppm, chemistry/dilution, chemistry/ph, chemistry/water-hardness, engineering/residence-time, chemistry/tds-conductivity]
''', f'''
## How to use the chlorine dose calculator

Enter the **water flow**, the **chlorine demand** found in a jar test or from plant records, the **free chlorine residual** you want to hold, the **available chlorine** in your product and, for a liquid, its **density**. The calculator gives the dose in mg/L, the chlorine feed in kg/h and kg/day, the product feed by mass and volume and the **CT value** for the contact time you enter. To find the flow a pump can treat, or the residual a given pump setting gives, enter the known result and press × on the input you want to solve for.

## Chlorine dose formula

<p class="formula">Dose = Demand + Residual &nbsp;·&nbsp; Chlorine feed (kg/h) = Q (m³/h) × Dose (mg/L) ÷ 1,000</p>

<p class="formula">Product feed (kg/h) = Chlorine feed ÷ w &nbsp;·&nbsp; Pump rate (L/h) = Product feed ÷ ρ &nbsp;·&nbsp; CT = Residual × t</p>

w is the available chlorine as a fraction by weight and ρ the product density in kg/L. The conversion works because 1 mg/L equals 1 g/m³. In US units the classic form is lb/day = flow (MGD) × dose (mg/L) × 8.34.

## Worked example

A treatment plant chlorinates **{lQ:g} m³/h** of filtered water. A jar test shows a chlorine demand of **{lCd:g} mg/L** and the target free residual is **{lCr:g} mg/L** after a **{ltc:g} minute** contact tank. The plant doses sodium hypochlorite with **{lw:g}%** available chlorine by weight and a density of **{lrho:g} kg/L**:

- Dose = {lCd:g} + {lCr:g} = **{lD:g} mg/L**
- Chlorine feed = {lQ:g} × {lD:g} ÷ 1,000 = **{lmc:g} kg/h**, or **{lmd:g} kg/day**
- Product feed = {lmc:g} ÷ {lw/100:g} = **{lmp:g} kg/h**
- Available chlorine per litre = {lw/100:g} × {lrho*1000:,.0f} kg/m³ = **{lgL:g} g/L**
- Dosing pump rate = {lmp:g} ÷ {lrho:g} = **{lVh:.3f} L/h**, or **{lVd:.1f} L/day**
- CT = {lCr:g} × {ltc:g} = **{lCT:g} mg·min/L**

Raising the residual target to 1 mg/L lifts the dose to {lD2:g} mg/L and the pump rate to {lVh2:.3f} L/h. If the raw water also carried {bp_nh3:g} mg/L of ammonia nitrogen, about {bp:.2f} mg/L more chlorine would be needed to pass the breakpoint before any free residual appeared.

## Product needed per 1,000 m³ of water

Mass of product to give each dose to 1,000 m³ (1 million litres), computed as dose ÷ available chlorine fraction:

| Product | 0.5 mg/L | 1 mg/L | 2 mg/L | 5 mg/L | 10 mg/L | 50 mg/L |
|---|---|---|---|---|---|---|
{prod_rows}
Divide a liquid's mass by its density for litres. 50 mg/L is a typical shock dose for disinfecting a well or tank, far above any drinking water dose.

## Sodium hypochlorite strength and available chlorine

Suppliers quote either the NaOCl content or the available chlorine. One mole of NaOCl (74.44 g) has the oxidising power of one mole of Cl<sub>2</sub> (70.91 g), so available chlorine = NaOCl × {fac:.4f}:

| NaOCl by weight | Available chlorine by weight |
|---|---|
{naocl_rows}
If the strength is given as trade percent or g/L (weight per volume), divide g/L by 10 and by the density to get the percent by weight this calculator uses.

## pH and the disinfecting form of chlorine

Free chlorine is a mixture of hypochlorous acid (HOCl), the strong disinfectant, and hypochlorite ion (OCl⁻), which is about 80 to 100 times weaker. The split depends on pH, with a pK<sub>a</sub> of about {pKa:g} at 25 °C:

| pH | HOCl | OCl⁻ |
|---|---|---|
{hocl_rows}
This is why chlorination is controlled between pH 6.5 and 8 and why CT tables require a higher CT at high pH. An online [pH sensor](ib:what-is-ph-sensor-how-does-it-work) next to the chlorine analyser lets the operator see how much of the residual is really HOCl.

## How chlorine dosing is controlled in practice

Small systems run a dosing pump at a fixed rate set from this calculation. Larger plants use **flow-paced** dosing, where a 4 to 20 mA signal from the flow meter sets the pump speed so the dose stays constant, and **compound loop** control, where an online [residual chlorine analyzer](ib:residual-chlorine-analyzer-working) trims the dose to hold the residual. Operators confirm the analyser with a DPD test kit, record the daily chlorine use against the calculated figure, and keep at least 0.2 mg/L of free chlorine at the far ends of the network, the minimum set by IS 10500 in India. The WHO guideline value for chlorine in drinking water is 5 mg/L, and the US EPA limits the residual to 4 mg/L as an annual average.

## Common mistakes

- **Using the NaOCl percentage as available chlorine.** A 12.5% NaOCl solution has only {12.5*fac:.1f}% available chlorine, so a feed rate worked out from 12.5% delivers about 5% less chlorine than intended.
- **Confusing % by weight with % by volume.** Trade strength in g/L already includes the density. Convert it before entering, or the feed is off by the density factor of 15 to 25%.
- **Forgetting that hypochlorite decays.** Sodium hypochlorite loses strength in storage, faster when warm and in sunlight. A drum that was 12.5% can be well below that after a few weeks, so check the strength and raise the pump rate.
- **Dosing to a fixed rate when the flow varies.** A pump set for the average flow underdoses at peak flow. Pace the pump from the flow meter.
- **Measuring total instead of free chlorine.** In water with ammonia the total residual can look fine while almost none of it is free chlorine.
''')

print(len(DONE), 'pages:', ' '.join(DONE))
