"""Batch 2026-12-11 (goes live 2026-12-11 at 07:30 IST): 2 calculators. Engineering (SSU to cSt, the ASTM D2161
Saybolt Universal and Saybolt Furol conversion) and chemistry (empirical formula from percent composition, with the
molecular formula from molar mass). Every table and worked example is computed here from the calculator defaults.
Shapes: data led ending on a decision table (SSU), explainer ending on a checklist (empirical formula)."""
import sys, math, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from page import page
from ib import intro as _intro
D = '2026-12-11'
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
    assert 500 <= n <= 1150, (slug, n)
    page(cat, slug, fm, body)
    DONE.append(f'{cat}/{slug}')


def bisect(f, target, lo, hi):
    for _ in range(200):
        m = (lo + hi) / 2
        if (f(m) - target) * (f(lo) - target) <= 0:
            hi = m
        else:
            lo = m
    return (lo + hi) / 2


# ---------------------------------------------------------------- SSU to cSt (ASTM D2161)
def sus100(n):
    return 4.6324 * n + (1.0 + 0.03264 * n) / ((3930.2 + 262.7 * n + 23.97 * n ** 2 + 1.646 * n ** 3) * 1e-5)


def sus_t(n, tF):
    return (1.0 + 0.000061 * (tF - 100)) * sus100(n)


def sfs122(n):
    return 0.4717 * n + 13924 / (n ** 2 - 72.59 * n + 6816)


def sfs210(n):
    return 0.4792 * n + 5610 / (n ** 2 + 2130)


# check against the standard's own reference points
assert abs(sus100(10) - 58.8) < 0.1
assert abs(sus100(745) / 745 - 4.632) < 0.001
assert sfs122(32) < 25.1

nu0, tF0 = 32.0, 100.0
T0K = (tF0 - 32) * 5 / 9 + 273.15
S0 = sus_t(nu0, tF0)
S0_210 = sus_t(nu0, 210)
F0_122, F0_210 = sfs122(nu0), sfs210(nu0)
# back conversion: pump data sheet asks for 150 SUS minimum at 100 F
n150 = bisect(sus100, 150, 1, 100)
# hot example: 300 SUS oil quoted at 210 F
n300_210 = bisect(lambda n: sus_t(n, 210), 300, 1, 200)
# 40 C measurement point (104 F)
f104 = 1 + 0.000061 * (104 - 100)
f210 = 1 + 0.000061 * (210 - 100)

grid = [2, 3, 5, 10, 20, 32, 50, 75, 100, 200, 500, 1000]
ssu_rows = ''
for n in grid:
    s = sus100(n)
    s2 = sus_t(n, 210)
    fur = f'{sfs122(n):.1f}' if n >= 48 else 'below range'
    ssu_rows += f'| {n:g} | {s:.1f} | {s2:.1f} | {s / n:.3f} | {fur} |\n'
low_ratio = sus100(2) / 2
mid_err = (sus100(20) - 4.632 * 20) / sus100(20) * 100
err75 = (4.632 * 75 - sus100(75)) / sus100(75) * 100
# SUS that marks the lower limit of the method
n32 = bisect(sus100, 32.0, 0.5, 10)

# common SUS figures from data sheets, back converted at 100 F
back_rows = ''
for s in [35, 50, 100, 150, 200, 300, 500, 1000]:
    n = bisect(sus100, s, 1, 300)
    back_rows += f'| {s:,} | {n:.2f} | {s / 4.632:.2f} | {(s / 4.632 - n) / n * 100:+.1f}% |\n'

P('engineering', 'ssu-to-cst-converter', f'''
title: SSU to cSt Converter (Saybolt Seconds to Centistokes)
description: Convert Saybolt Universal Seconds (SSU or SUS) to centistokes and back with the ASTM D2161 equations, at any temperature, plus Saybolt Furol seconds.
category: engineering
{intro("Older pump manuals, oil data sheets and burner specifications still quote viscosity in Saybolt Universal Seconds, while modern standards use centistokes (mm²/s). This SSU to cSt converter applies the ASTM D2161 equations in both directions, corrects SUS for temperatures other than 100 °F and also gives Saybolt Furol seconds for heavy oils.",
       "Maintenance, lubrication and process engineers use it to match a legacy SUS requirement to an oil sold by its cSt rating.", 'SSU to cSt converter')}
keywords: [ssu to cst, sus to cst, saybolt universal seconds to centistokes, cst to ssu, saybolt seconds conversion, ssu to cst converter, saybolt furol to cst, astm d2161]
published: {D}
updated: {D}
variables:
  - {{ id: nu, label: Kinematic viscosity (cSt = mm²/s), suffix: cSt, default: {nu0:g}, min: 0 }}
  - {{ id: T, label: Temperature of the Saybolt reading, family: temperature, unit: F, default: {tF0:g}, help: 'The standard Saybolt Universal temperature is 100 °F. Enter the same temperature at which the cSt value applies.' }}
  - {{ id: Su, label: Saybolt Universal viscosity at that temperature, suffix: SUS, min: 0, decimals: 1 }}
  - {{ id: Su1, label: Saybolt Universal viscosity if measured at 100 °F, suffix: SUS, min: 0, decimals: 1 }}
  - {{ id: Sf1, label: Saybolt Furol viscosity at 122 °F (valid from 48 cSt), suffix: SFS, min: 0, decimals: 1 }}
  - {{ id: Sf2, label: Saybolt Furol viscosity at 210 °F (valid from 50 cSt), suffix: SFS, min: 0, decimals: 1 }}
equations:
  - Su = (1 + 0.000061 * ((T - 273.15) * 1.8 + 32 - 100)) * (4.6324 * nu + (1 + 0.03264 * nu) / ((3930.2 + 262.7 * nu + 23.97 * nu^2 + 1.646 * nu^3) * 0.00001))
  - Su1 = 4.6324 * nu + (1 + 0.03264 * nu) / ((3930.2 + 262.7 * nu + 23.97 * nu^2 + 1.646 * nu^3) * 0.00001)
  - Sf1 = 0.4717 * nu + 13924 / (nu^2 - 72.59 * nu + 6816)
  - Sf2 = 0.4792 * nu + 5610 / (nu^2 + 2130)
faq:
  - q: How do I convert SSU to cSt without a calculator?
    a: "Above 75 cSt (about 350 SUS) divide SUS by 4.632 at 100 °F. Below that the relation curves and a simple divisor overstates the cSt, by about {(35 / 4.632 - bisect(sus100, 35, 1, 300)) / bisect(sus100, 35, 1, 300) * 100:.0f}% at 35 SUS, so use the full equation or the ASTM D2161 table."
  - q: Is SSU the same as SUS?
    a: "Yes. SSU (Seconds Saybolt Universal) and SUS (Saybolt Universal Seconds) are two names for the same unit: the time in seconds a fixed volume of oil takes to drain through the Saybolt Universal orifice at the test temperature."
related: [engineering/kinematic-viscosity, engineering/reynolds-number, engineering/darcy-weisbach-head-loss, engineering/pump-power, physics/stokes-law, physics/density]
''', f'''
## SUS against cSt across the whole range

Every figure in this table comes from the ASTM D2161 computer equations used by the calculator. The SUS/cSt column is the one to watch:

| cSt | SUS at 100 °F | SUS at 210 °F | SUS per cSt (100 °F) | SFS at 122 °F |
|---|---|---|---|---|
{ssu_rows}
Three things stand out. Thin fluids carry a large fixed offset: at 2 cSt the ratio is {low_ratio:.1f} SUS per cSt, because the Saybolt instrument measures a drain time that never falls much below about 30 s however thin the oil. By 75 cSt the ratio has settled to almost exactly 4.632, and from there the relation is linear. And Furol seconds are roughly a tenth of Universal seconds, which is why heavy fuel oils were quoted in SFS: the Furol orifice keeps drain times practical. The Furol column starts at 48 cSt because that is where the standard's Furol conversion begins.

## The ASTM D2161 equations

At 100 °F, with ν in cSt:

<p class="formula">SUS₁₀₀ = 4.6324 ν + (1.0 + 0.03264 ν) ÷ [(3930.2 + 262.7 ν + 23.97 ν² + 1.646 ν³) × 10⁻⁵]</p>

At any other temperature t in °F the standard multiplies by a small correction:

<p class="formula">SUSₜ = [1 + 0.000061 (t − 100)] × SUS₁₀₀</p>

The correction is only {(f210 - 1) * 100:.2f}% at 210 °F and {(f104 - 1) * 100:.3f}% at 104 °F (40 °C), so the temperature you enter matters far less than making sure the cSt value belongs to that temperature. For Saybolt Furol seconds the standard gives SFS₁₂₂ = 0.4717 ν + 13924 ÷ (ν² − 72.59 ν + 6816) and SFS₂₁₀ = 0.4792 ν + 5610 ÷ (ν² + 2130). There is no closed form for the reverse direction, so when you type an SUS or SFS value the calculator solves the same equation numerically for ν.

## Worked example: a pump that asks for 150 SUS

A gear pump manual sets a minimum oil viscosity of 150 SUS at 100 °F. Enter 150 in the Saybolt Universal field at 100 °F and the calculator returns **{n150:.2f} cSt**. Dividing by 4.632 would give {150 / 4.632:.2f} cSt, {(150 / 4.632 - n150) / n150 * 100:.1f}% high, which in a borderline case could make a suitable oil look too thin.

The default shows the opposite direction. An oil of **{nu0:g} cSt** at 100 °F is:

1. SUS at 100 °F: 4.6324 × {nu0:g} = {4.6324 * nu0:.2f}, plus the offset term {(sus100(nu0) - 4.6324 * nu0):.2f}, giving **{S0:.1f} SUS**.
2. The same oil would read {S0_210:.1f} SUS if the {nu0:g} cSt applied at 210 °F, a correction factor of {f210:.5f}. A real oil is far thinner when hot, so this only applies when the cSt was measured hot.
3. Saybolt Furol at 122 °F: {F0_122:.1f} SFS, but {nu0:g} cSt is below the 48 cSt start of the Furol range and the result is under the 25.1 s floor, so treat it as out of range and quote SUS instead.

A residual fuel oil specification of 300 SUS at 210 °F works the same way: enter 210 °F and 300 SUS to get {n300_210:.1f} cSt.

## Data sheet values converted back to cSt

Common SUS figures at 100 °F, solved exactly and by the 4.632 shortcut:

| SUS at 100 °F | cSt (ASTM D2161) | cSt by SUS ÷ 4.632 | Shortcut error |
|---|---|---|---|
{back_rows}
The shortcut is fine above about 350 SUS and misleading below 100 SUS. At the bottom of the scale the method itself runs out: D2161 limits the Universal equations to 32.0 SUS and above, which corresponds to about {n32:.2f} cSt at 100 °F. For water like fluids, quote cSt only.

## Which number to use

ASTM itself describes the Saybolt conversion as obsolete in the petroleum industry and recommends reporting kinematic viscosity in mm²/s measured by the capillary method of ASTM D445. In practice:

| Situation | What to do |
|---|---|
| Old equipment manual quotes SUS or SSU | Convert to cSt at the same temperature, then pick the oil by its cSt rating |
| Oil data sheet gives cSt at 40 °C and 100 °C | Use cSt directly; convert to SUS only if a customer asks for it |
| Heavy fuel oil quoted in SFS | Use the Furol output, and check the value is at least 25.1 SFS |
| Below about 32 SUS (under 2 cSt) | Outside the Saybolt method; use cSt |
| Viscosity in cP from a rotational viscometer | Convert cP to cSt with the density first, using the kinematic viscosity calculator |

If the conversion feeds a pipe flow or pump calculation, carry the cSt value forward, because the Reynolds number and friction factor need kinematic viscosity in mm²/s, not seconds. For a refresher on how the different instruments work, see this guide to [viscosity measurement](ib:viscosity-measurement-explained).
''')


# ---------------------------------------------------------------- Empirical formula
AW = [('H', 1.0080), ('C', 12.011), ('N', 14.007), ('O', 15.999), ('F', 18.998), ('Na', 22.990), ('Mg', 24.305),
      ('Al', 26.982), ('Si', 28.085), ('P', 30.974), ('S', 32.06), ('Cl', 35.45), ('K', 39.098), ('Ca', 40.078),
      ('Mn', 54.938), ('Fe', 55.845), ('Cu', 63.546), ('Zn', 65.38), ('Br', 79.904), ('I', 126.90)]
A = dict(AW)
TOL = 0.1


def rnd(x):  # JavaScript Math.round
    return math.floor(x + 0.5)


def empirical(pairs):
    """pairs: list of (symbol, percent) with percent >= 0. Returns dict."""
    mol = [(s, p / A[s]) for s, p in pairs]
    mn = min(m for s, m in mol if m > 0)
    r = [(s, m / mn) for s, m in mol]
    k = None
    for kk in range(1, 7):
        dev = max(abs(kk * x - rnd(kk * x)) for s, x in r)
        if dev < TOL:
            k = kk
            break
    if k is None:
        k = 1
    sub = [(s, rnd(k * x)) for s, x in r]
    me = sum(A[s] * c for s, c in sub)
    return dict(mol=mol, mn=mn, r=r, k=k, sub=sub, me=me)


def comp(formula):
    tot = sum(A[s] * c for s, c in formula)
    return [(s, A[s] * c / tot * 100) for s, c in formula], tot


def fstr(sub):
    return ''.join(s + ('' if c == 1 else str(c).translate(str.maketrans('0123456789', '₀₁₂₃₄₅₆₇₈₉'))) for s, c in sub if c)


# worked example: vitamin C, C6H8O6, percentages rounded to 2 decimals as a lab report would give them
vc_formula = [('C', 6), ('H', 8), ('O', 6)]
vc_pct, vc_M = comp(vc_formula)
vc_pct = [(s, round(p, 2)) for s, p in vc_pct]
vM = round(vc_M, 2)
E = empirical(vc_pct)
assert E['k'] == 3 and fstr(E['sub']) == 'C₃H₄O₃'
vn = rnd(vM / E['me'])
assert vn == 2
p1, p2, p3 = (p for s, p in vc_pct)

# multiplier table for decimal parts
dec_rows = ''
for frac_txt, x in (('.5', 1.5), ('.33 or .67', 4 / 3), ('.25 or .75', 1.25), ('.2, .4, .6 or .8', 1.2), ('.17 or .83', 7 / 6)):
    for kk in range(1, 7):
        if abs(kk * x - rnd(kk * x)) < 1e-9:
            break
    dec_rows += f'| {frac_txt} | {x:.3f} | × {kk} | {kk * x:.0f} |\n'

# test compounds: composition computed from the formula, then recovered by the method
tests = [('Glucose', [('C', 6), ('H', 12), ('O', 6)]), ('Hematite', [('Fe', 2), ('O', 3)]),
         ('Caffeine', [('C', 8), ('H', 10), ('N', 4), ('O', 2)]), ('Nicotine', [('C', 10), ('H', 14), ('N', 2)]),
         ('Benzene', [('C', 6), ('H', 6)]), ('Phosphorus pentoxide', [('P', 4), ('O', 10)]),
         ('Ethyl acetate', [('C', 4), ('H', 8), ('O', 2)])]
test_rows = ''
for name, f in tests:
    pc, M = comp(f)
    pc2 = [(s, round(p, 2)) for s, p in pc]
    e = empirical(pc2)
    n = rnd(M / e['me'])
    assert [c * n for s, c in e['sub']] == [c for s, c in f], name
    ratios = ' : '.join(f'{x:.2f}' for s, x in e['r'])
    test_rows += (f"| {name} | {', '.join(f'{s} {p:.2f}' for s, p in pc2)} | {ratios} | × {e['k']} | {fstr(e['sub'])} | "
                  f"{M:.2f} | {fstr([(s, c * n) for s, c in e['sub']])} |\n")

# effect of rounding the data: vitamin C percentages to 1 decimal
vc1 = [(s, round(p, 1)) for s, p in vc_pct]
E1 = empirical(vc1)
dev_k3 = max(abs(3 * x - rnd(3 * x)) for s, x in E1['r'])

opts = ''.join(f"      - {{ label: '{s} ({w:g})', value: {w:g} }}\n" for s, w in AW)


def elem(i, sym, pct):
    return (f"  - id: A{i}\n    label: Element {i}\n    default: {A[sym]:g}\n    options:\n{opts}"
            f"  - {{ id: p{i}, label: Element {i} mass percent (or grams), default: {pct:g}, min: 0 }}\n")


R = [f'abs(K * r{i} - round(K * r{i}))' for i in range(1, 5)]


def dev(k):
    return 'max(' + ', '.join(f'abs({k} * r{i} - round({k} * r{i}))' for i in range(1, 5)) + ')'


c = [f'step({TOL} - {dev(k)})' for k in range(1, 7)]
K_EXPR = f'{c[0]} + (1 - {c[0]}) * (2 * {c[1]} + (1 - {c[1]}) * (3 * {c[2]} + (1 - {c[2]}) * (4 * {c[3]} + (1 - {c[3]}) * (5 * {c[4]} + (1 - {c[4]}) * (6 * {c[5]} + (1 - {c[5]}))))))'


# check the K expression logic in Python against the loop
def k_expr(r):
    cc = [1 if (TOL - max(abs(k * x - rnd(k * x)) for x in r)) > 1e-9 else 0 for k in range(1, 7)]
    return cc[0] + (1 - cc[0]) * (2 * cc[1] + (1 - cc[1]) * (3 * cc[2] + (1 - cc[2]) * (4 * cc[3] + (1 - cc[3]) * (5 * cc[4] + (1 - cc[4]) * (6 * cc[5] + (1 - cc[5]))))))


assert k_expr([x for s, x in E['r']] + [0]) == 3
assert k_expr([1, 1.5, 0, 0]) == 2 and k_expr([1, 1.333, 0, 0]) == 3 and k_expr([1, 1.25, 0, 0]) == 4
assert k_expr([1, 1.42, 0, 0]) == 1  # no small multiplier fits: falls back to 1

P('chemistry', 'empirical-formula-calculator', f'''
title: Empirical Formula Calculator (from Percent Composition)
description: Find the empirical formula from mass percent or grams of up to four elements, see the mole ratios and multiplier, then the molecular formula from molar mass.
category: chemistry
{intro("Combustion analysis and lab reports give a compound's composition as mass percentages, but chemistry is done with formulas. This empirical formula calculator converts the percentage or grams of up to four elements into moles, divides by the smallest amount, finds the whole number multiplier and returns the subscripts of the simplest formula.",
       "Chemistry students check homework and lab results with it, and the optional molar mass input gives the molecular formula as well.", 'empirical formula calculator')}
keywords: [empirical formula calculator, empirical formula from percent composition, how to find empirical formula, molecular formula calculator, empirical and molecular formula, mole ratio calculator]
published: {D}
updated: {D}
variables:
{elem(1, 'C', p1)}{elem(2, 'H', p2)}{elem(3, 'O', p3)}{elem(4, 'N', 0)}  - {{ id: M, label: Molar mass of the compound (optional), suffix: g/mol, default: {vM:g}, min: 0, help: 'Leave it as it is or clear it if you only need the empirical formula.' }}
  - {{ id: n1, label: Moles of element 1 per 100 g, suffix: mol, decimals: 4 }}
  - {{ id: n2, label: Moles of element 2 per 100 g, suffix: mol, decimals: 4 }}
  - {{ id: n3, label: Moles of element 3 per 100 g, suffix: mol, decimals: 4 }}
  - {{ id: n4, label: Moles of element 4 per 100 g, suffix: mol, decimals: 4 }}
  - {{ id: r1, label: Mole ratio of element 1, decimals: 3 }}
  - {{ id: r2, label: Mole ratio of element 2, decimals: 3 }}
  - {{ id: r3, label: Mole ratio of element 3, decimals: 3 }}
  - {{ id: r4, label: Mole ratio of element 4, decimals: 3 }}
  - {{ id: K, label: Whole number multiplier applied to the ratios, decimals: 0 }}
  - {{ id: dv, label: Largest gap from a whole number after multiplying, decimals: 3, help: 'Above 0.1 means no multiplier up to 6 fits; check the data.' }}
  - {{ id: s1, label: Subscript of element 1, decimals: 0 }}
  - {{ id: s2, label: Subscript of element 2, decimals: 0 }}
  - {{ id: s3, label: Subscript of element 3, decimals: 0 }}
  - {{ id: s4, label: Subscript of element 4, decimals: 0 }}
  - {{ id: Me, label: Empirical formula mass, suffix: g/mol, decimals: 3 }}
  - {{ id: nf, label: Molecular formula multiplier (molar mass ÷ empirical mass), decimals: 0 }}
equations:
  - n1 = p1 / A1
  - n2 = p2 / A2
  - n3 = p3 / A3
  - n4 = p4 / A4
  - r1 = n1 / min(n1 + 1e9 * (1 - step(p1)), n2 + 1e9 * (1 - step(p2)), n3 + 1e9 * (1 - step(p3)), n4 + 1e9 * (1 - step(p4)))
  - r2 = n2 / min(n1 + 1e9 * (1 - step(p1)), n2 + 1e9 * (1 - step(p2)), n3 + 1e9 * (1 - step(p3)), n4 + 1e9 * (1 - step(p4)))
  - r3 = n3 / min(n1 + 1e9 * (1 - step(p1)), n2 + 1e9 * (1 - step(p2)), n3 + 1e9 * (1 - step(p3)), n4 + 1e9 * (1 - step(p4)))
  - r4 = n4 / min(n1 + 1e9 * (1 - step(p1)), n2 + 1e9 * (1 - step(p2)), n3 + 1e9 * (1 - step(p3)), n4 + 1e9 * (1 - step(p4)))
  - K = {K_EXPR}
  - dv = max({', '.join(R)})
  - s1 = round(K * r1)
  - s2 = round(K * r2)
  - s3 = round(K * r3)
  - s4 = round(K * r4)
  - Me = s1 * A1 + s2 * A2 + s3 * A3 + s4 * A4
  - nf = round(M / Me)
faq:
  - q: Can I enter grams instead of percentages?
    a: "Yes. Only the ratios matter, so 2.40 g C, 0.403 g H and 3.20 g O give the same answer as their percentages. The moles shown are then the moles in your sample rather than per 100 g."
  - q: What if the calculator multiplies by 6 or the gap stays above 0.1?
    a: "Ratios that need a large multiplier usually mean the percentages were rounded too hard or one element is missing, often oxygen found by difference. Recheck the data, and make sure the percentages add up to about 100."
related: [chemistry/percent-composition, chemistry/moles, chemistry/mass-percent, chemistry/limiting-reagent, chemistry/theoretical-yield, chemistry/molarity]
''', f'''
## What an empirical formula tells you

An empirical formula gives the simplest whole number ratio of atoms in a compound, not the actual number of atoms in one molecule. Glucose (C₆H₁₂O₆) and formaldehyde (CH₂O) share the empirical formula CH₂O, because 6 : 12 : 6 reduces to 1 : 2 : 1. Composition data can only ever reveal this ratio, since every multiple of a formula has the same mass percentages. To get from the ratio to the real molecule you need one more measurement, the molar mass.

The method has three steps, and the calculator shows the result of each:

1. **Convert mass to moles.** Assume a 100 g sample, so each percentage becomes grams, and divide by the atomic mass: n = mass ÷ A.
2. **Divide by the smallest number of moles.** The element with the fewest moles becomes 1, and the others become ratios such as 1.333 or 2.
3. **Multiply to whole numbers.** If any ratio is not close to a whole number, multiply all of them by the smallest integer that makes them whole.

<p class="formula">subscriptᵢ = round(K × nᵢ ÷ n_min) &nbsp;·&nbsp; molecular multiplier = M ÷ M_empirical</p>

Atomic masses in the element lists are the 2024 abridged standard atomic weights published by IUPAC's Commission on Isotopic Abundances and Atomic Weights.

## Vitamin C from its composition

Ascorbic acid analyses as {p1:.2f}% carbon, {p2:.2f}% hydrogen and {p3:.2f}% oxygen, and its molar mass is {vM:.2f} g/mol. These are the calculator defaults.

1. **Moles in 100 g:** C {p1:.2f} ÷ 12.011 = {E['mol'][0][1]:.4f} mol, H {p2:.2f} ÷ 1.0080 = {E['mol'][1][1]:.4f} mol, O {p3:.2f} ÷ 15.999 = {E['mol'][2][1]:.4f} mol.
2. **Divide by the smallest ({E['mn']:.4f}):** C {E['r'][0][1]:.3f}, H {E['r'][1][1]:.3f}, O {E['r'][2][1]:.3f}.
3. **Multiply:** H sits a third away from a whole number, so doubling is not enough ({2 * E['r'][1][1]:.3f}) and the calculator uses × 3: C {3 * E['r'][0][1]:.3f}, H {3 * E['r'][1][1]:.3f}, O {3 * E['r'][2][1]:.3f}. The empirical formula is **C₃H₄O₃**.
4. **Molecular formula:** the empirical mass is 3 × 12.011 + 4 × 1.0080 + 3 × 15.999 = {E['me']:.3f} g/mol, and {vM:.2f} ÷ {E['me']:.3f} = {vM / E['me']:.3f}, which rounds to {vn}. Doubling every subscript gives **C₆H₈O₆**.

## Why ratios like 1.333 need a multiplier

Rounding 1.333 down to 1 would give CHO for vitamin C, a different compound. The decimal part of a ratio points to the multiplier:

| Decimal part of the ratio | Example ratio | Multiply by | Result |
|---|---|---|---|
{dec_rows}
The calculator tries multipliers from 1 to 6 in turn and keeps the first one that brings every ratio within {TOL} of a whole number. The "largest gap" output shows how close the fit is. Real data rarely lands exactly: rounding the vitamin C percentages to one decimal place leaves a gap of {dev_k3:.3f} after multiplying by 3, still well inside the tolerance, but a gap near 0.1 is a sign to look at the data again.

## The method on real compounds

To test the calculator end to end, each composition below was computed from the known formula, rounded to two decimals, and fed back through the method:

| Compound | Mass percent | Mole ratios | Multiplier | Empirical | Molar mass (g/mol) | Molecular |
|---|---|---|---|---|---|---|
{test_rows}
Hematite and phosphorus pentoxide show the × 2 case, caffeine and nicotine show four and three element compounds where the empirical formula is half the molecule, and benzene shows how far apart the two formulas can be: CH has a mass of {A['C'] + A['H']:.3f} g/mol, and the molecule is six of those.

## Before you trust the answer

- The percentages should add up to about 100. If they do not, an element is missing; in combustion analysis oxygen is usually found by difference.
- Use enough significant figures. Two decimals in the percentages is comfortable; whole number percentages can push hydrogen ratios off.
- Enter each element only once and leave unused rows at 0.
- A molecular multiplier that is not close to a whole number (check M ÷ empirical mass in the steps) means the molar mass or the composition is off.
- For the reverse job, turning a formula into mass percentages, use the percent composition calculator.
''')

print(len(DONE), 'pages:', ' '.join(DONE))
