"""Batch daily/2026-12-31 (goes live 2026-12-31 at 07:30 IST): 2 calculators.
1. Radar level dielectric constant calculator (engineering, instrumentation). Shape: comparison led, opening on a computed
   table of echo strength by dielectric constant, then the Fresnel formula, a worked example, an oil on water interface
   comparison with a sensitivity table, ending on a selection checklist.
2. Power rule calculator (math, calculus). Shape: Q and A, question headings, formula first, worked example, a limit
   table and figure, ending on common mistakes.
Every table, figure and worked example is computed here from the calculator defaults.

Sources opened in this run:
- Emerson Rosemount technical note 00840-0400-4530 Rev AA (Oct 2014), Guided wave radar interface measurement
  (emerson.com/documents/automation/technical-note-guided-wave-radar-interface-measurement-en-78542.pdf):
  "A high dielectric constant (DC) of the media gives better reflection and a longer measuring range"; for oil with a
  dielectric of 2 "less than 5% of the signal is reflected back"; "The speed of travel of the pulse is impacted by the
  dielectric of the medium"; upper product DC "Must be known and should be constant" and "Must have a lower DC than the
  lower product"; minimum DC difference between the products larger than 6 to 10 depending on the model.
- Emerson, About guided wave radar (emerson.com/en-fi/automation/measurement-instrumentation/level/continuous-level-measurement/about-guided-wave-radar):
  "Oil is approximately 2 and water around 80"; "Vacuum gives no reflection at all and has a dielectric constant of 1";
  "A dielectric constant below 1.5 is often challenging to measure"; "The higher it is, the stronger the reflection".
"""
import sys, math, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from page import page
from ib import intro as _intro
from svgchart import line_chart
D = '2026-12-31'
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


# ---------------------------------------------------------------- radar level dielectric constant
C0 = 299792458.0


def gamma(e1, e2):
    return (math.sqrt(e2) - math.sqrt(e1)) / (math.sqrt(e2) + math.sqrt(e1))


def refl(e1, e2):
    return gamma(e1, e2) ** 2


def loss_db(e1, e2):
    return -10 * math.log10(refl(e1, e2))


E1, E2, DIST = 1.0, 2.0, 5.0
G0 = gamma(E1, E2)
R0 = refl(E1, E2)
L0 = loss_db(E1, E2)
V0 = C0 / math.sqrt(E1)
T0 = 2 * DIST * math.sqrt(E1) / C0
print('radar default', G0, R0, L0, V0, T0 * 1e9)
assert R0 < 0.05  # Emerson: oil DC 2 reflects less than 5%
RW = refl(1, 80)
LW = loss_db(1, 80)

rows_r = ''
for e in [1.4, 1.5, 1.8, 2, 2.5, 3, 4, 6, 10, 20, 40, 80]:
    rows_r += f'| {e:g} | {gamma(1, e):.4f} | {refl(1, e) * 100:.2f}% | {loss_db(1, e):.1f} dB | {loss_db(1, e) - LW:.1f} dB |\n'
ER = [1.05 * 1.03 ** k for k in range(160) if 1.05 * 1.03 ** k <= 100]
pts1 = [(math.log10(e), refl(1, e) * 100) for e in ER] + [(2.0, refl(1, 100) * 100)]
xt = [1, 1.5, 2, 5, 10, 20, 50, 100]
line_chart('radar-reflected-power-vs-dielectric',
           'Share of radar power reflected at a product surface (from air)',
           'Dielectric constant of the product εr (log scale)', 'Reflected power (%)',
           [('Reflected power from air', pts1)],
           xticks=[math.log10(v) for v in xt], yticks=[0, 10, 20, 30, 40, 50, 60, 70],
           xlim=(0, 2), ylim=(0, 70), xlabels={math.log10(v): f'{v:g}' for v in xt},
           notes=[('point', math.log10(2), R0 * 100, f'Oil εr 2: {R0 * 100:.2f}%'),
                  ('point', math.log10(80), RW * 100, ''),
                  ('text', math.log10(80) - 0.03, RW * 100 + 2.5, f'Water εr 80: {RW * 100:.1f}%')],
           legend_xy=(86, 64))

# oil on water interface
EW = 80.0
ES = [1.5 + 0.05 * k for k in range(131)]
surf = [(e, refl(1, e) * 100) for e in ES]
intf = [(e, (1 - refl(1, e)) ** 2 * refl(e, EW) * 100) for e in ES]
R1 = refl(1, 2)
RI = (1 - R1) ** 2 * refl(2, EW)
assert abs(dict(surf)[2.0] - R0 * 100) < 1e-9
print('interface', RI)
line_chart('radar-oil-water-surface-interface-echo',
           'Oil on water: interface echo against surface echo',
           'Dielectric constant of the upper oil layer εr', 'Echo power, % of transmitted',
           [('Surface echo (air to oil)', surf), ('Interface echo (oil to water, εr 80)', intf)],
           xticks=[1.5, 2, 3, 4, 5, 6, 7, 8], yticks=[0, 10, 20, 30, 40, 50, 60], xlim=(1.5, 8), ylim=(0, 60),
           notes=[('point', 2, RI * 100, f'Interface {RI * 100:.1f}%'), ('point', 2, R1 * 100, ''), ('text', 2.95, 1.2, f'Surface {R1 * 100:.2f}%')],
           legend_xy=(300, 66))
SURF8 = refl(1, 8) * 100
INT8 = (1 - refl(1, 8)) ** 2 * refl(8, EW) * 100
H_OIL = 1.0
t_oil = 2 * H_OIL * math.sqrt(2) / C0
rows_s = ''
for ea in [1.8, 1.9, 2.0, 2.2, 2.5]:
    seen = H_OIL * math.sqrt(ea) / math.sqrt(2.0)
    rows_s += f'| {ea:g} | {2 * H_OIL * math.sqrt(ea) / C0 * 1e9:.2f} ns | {seen * 1000:.0f} mm | {(seen - H_OIL) * 1000:+.0f} mm |\n'
rows_s = rows_s.replace('+0 mm', '0 mm')

P('engineering', 'radar-level-dielectric-constant-calculator', f'''
title: Radar Level Dielectric Constant Calculator (Echo Strength)
description: Find how much radar signal a liquid surface reflects from its dielectric constant, the echo loss in dB and the pulse travel time to the surface.
category: engineering
{intro("Radar level transmitters see a product only because its surface reflects part of the microwave pulse. This radar level dielectric constant calculator gives the reflection coefficient, the share of power reflected, the echo loss in dB and the two way travel time, from the dielectric constants on either side of the surface.",
       "Instrument engineers use it when choosing between [non contact and guided wave radar](ib:radar-level-selection-non-contact-vs-guided-wave) for a low dielectric product, and when checking an oil and water interface.", 'radar level dielectric constant calculator')}
keywords: [radar level dielectric constant calculator, dielectric constant radar level, radar reflection coefficient, guided wave radar dielectric, radar echo strength, minimum dielectric constant radar, radar interface measurement]
published: {D}
updated: {D}
chart: {{ x: e2, y: R, from: 1.2, to: 20 }}
variables:
  - {{ id: e1, label: Dielectric constant above the surface (vapour or upper liquid), default: {E1:g}, min: 1, help: 'Air, vapour and vacuum are close to 1. For an interface, enter the upper liquid.' }}
  - {{ id: e2, label: Dielectric constant of the product below the surface, default: {E2:g}, min: 1 }}
  - {{ id: d, label: Distance from the reference point to the surface, family: length, unit: m, imperialUnit: ft, default: {DIST:g}, min: 0 }}
  - {{ id: G, label: Reflection coefficient (amplitude), decimals: 4 }}
  - {{ id: R, label: Reflected power, family: percent, unit: '%', decimals: 2 }}
  - {{ id: Ld, label: Echo loss at the surface, suffix: dB, decimals: 1 }}
  - {{ id: v, label: Pulse speed in the upper medium, family: velocity, unit: ms, decimals: 0 }}
  - {{ id: t, label: Two way travel time to the surface, family: seconds, unit: ns, decimals: 2 }}
equations:
  - G = (sqrt(e2) - sqrt(e1)) / (sqrt(e2) + sqrt(e1))
  - R = G^2
  - Ld = -10 * log10(R)
  - v = 299792458 / sqrt(e1)
  - t = 2 * d / v
faq:
  - q: Can radar measure a product with a dielectric constant below 1.5?
    a: "Sometimes. Emerson notes that a dielectric constant below 1.5 is often challenging to measure. From air, εr 1.5 reflects only {refl(1, 1.5) * 100:.2f}% of the power, so the echo is about {loss_db(1, 1.5) - LW:.0f} dB weaker than from water. Guided wave radar on a coaxial probe or a high sensitivity transmitter is the usual answer."
  - q: Why does the travel time not depend on the product?
    a: "The pulse runs through the medium above the surface, so only that dielectric constant sets its speed. The product dielectric constant decides how much comes back, not when."
related: [engineering/ultrasonic-level, engineering/interface-level, engineering/capacitance-level-probe-calculator, engineering/dp-level-range, engineering/horizontal-tank-volume, engineering/vertical-tank-volume]
''', f'''
## Water shouts, oil whispers

The table compares surfaces seen from air or vapour (εr 1). The last column is the echo against a water surface, which is the strongest echo a radar normally meets in process plants.

| Product εr | Reflection coefficient | Reflected power | Echo loss | Against water |
|---|---|---|---|---|
{rows_r}
Emerson puts oil at about 2 and water at around 80. Between those two values the reflected power changes from {R0 * 100:.2f}% to {RW * 100:.1f}%, a factor of {RW / R0:.0f}. That gap is why a radar that tracks water easily can lose a light hydrocarbon in foam or turbulence.

![Line chart of reflected radar power in percent against product dielectric constant on a log scale from 1 to 100, rising steeply from zero at 1, through {R0 * 100:.2f}% for oil at 2, to {RW * 100:.1f}% for water at 80](/charts/radar-reflected-power-vs-dielectric.svg)

The curve rises fastest at the low end. Going from εr 1.5 to 3 multiplies the reflected power by {refl(1, 3) / refl(1, 1.5):.1f}, while going from 40 to 80 adds only {(RW - refl(1, 40)) * 100:.1f} percentage points.

## The Fresnel step behind every echo

For a pulse hitting a flat boundary straight on, between two non magnetic, low loss media, the reflected share follows from the square roots of the dielectric constants:

<p class="formula">Γ = (√ε<sub>2</sub> − √ε<sub>1</sub>) ÷ (√ε<sub>2</sub> + √ε<sub>1</sub>) &nbsp;&nbsp;&nbsp; R = Γ² &nbsp;&nbsp;&nbsp; echo loss = −10 log<sub>10</sub> R dB</p>

<p class="formula">v = c ÷ √ε<sub>1</sub> &nbsp;&nbsp;&nbsp; t = 2d ÷ v</p>

ε<sub>1</sub> is the medium the pulse travels through, ε<sub>2</sub> the medium below the surface, c = 299,792,458 m/s and d the distance to the surface. With ε<sub>2</sub> equal to ε<sub>1</sub> there is no step and no echo, which matches Emerson's remark that vacuum, at εr 1, gives no reflection at all. Real echoes are weaker still, because beam spread, foam, waves and probe buildup take their share; this calculator gives the best case at the surface itself.

## Oil 5 m below the flange

The defaults describe a tank of oil with εr {E2:g} under air, 5 m from the reference point.

1. Square roots: √{E2:g} = {math.sqrt(E2):.4f} and √{E1:g} = {math.sqrt(E1):.4f}
2. Reflection coefficient: ({math.sqrt(E2):.4f} − {math.sqrt(E1):.4f}) ÷ ({math.sqrt(E2):.4f} + {math.sqrt(E1):.4f}) = **{G0:.4f}**
3. Reflected power: {G0:.4f}² = **{R0 * 100:.2f}%**, so about {100 - R0 * 100:.0f}% of the pulse goes on into the oil
4. Echo loss: −10 log<sub>10</sub>({R0:.5f}) = **{L0:.1f} dB**
5. Pulse speed in air: 299,792,458 ÷ √{E1:g} = **{V0:,.0f} m/s**
6. Travel time: 2 × {DIST:g} ÷ {V0:,.0f} = **{T0 * 1e9:.2f} ns**

The {R0 * 100:.2f}% agrees with Emerson's interface note, which says that for oil with a dielectric of 2 less than 5% of the signal is reflected. Compared with water the oil echo is {L0 - LW:.1f} dB down.

## Oil on water: the interface echo wins

On a [guided wave radar](ib:guided-wave-radar-level-transmitter) the {100 - R0 * 100:.0f}% that passes the oil surface carries on down the probe and meets the water. Ignoring absorption in the oil, the interface echo is (1 − R<sub>surface</sub>)² × R<sub>oil to water</sub>, because the pulse crosses the oil surface twice.

![Line chart of echo power against the dielectric constant of the upper oil layer from 1.5 to 8; the surface echo rises from about {refl(1, 1.5) * 100:.0f}% to {SURF8:.0f}% while the interface echo with water below falls from about {intf[0][1]:.0f}% to {INT8:.0f}%, with values {R1 * 100:.2f}% and {RI * 100:.1f}% marked at εr 2](/charts/radar-oil-water-surface-interface-echo.svg)

At εr 2 the interface returns {RI * 100:.1f}% against {R1 * 100:.2f}% for the surface, so the lower echo is the stronger one. As the upper liquid gets more polar the two lines move toward each other. That is the reason behind the two rules in Emerson's note: the upper product must have a lower dielectric constant than the lower one, and the difference between them must be large, more than 6 to 10 depending on the transmitter model.

The upper layer also slows the pulse. The transmitter turns time into thickness with the εr you configure, which is why the note says the upper product value must be known and should be constant. For a 1.0 m oil layer configured at εr 2.0:

| Actual oil εr | Time through the layer and back | Thickness reported | Error |
|---|---|---|---|
{rows_s}
A 10% error in εr gives about a 5% error in layer thickness, because thickness scales with the square root.

## Before you pick a radar for a difficult product

- **Get εr at process temperature.** Use a supplier value or a lab test, not a guess from the product name.
- **Run the calculator for the worst case.** Use the lowest εr the product reaches, then add margin for foam, turbulence and buildup.
- **Below about 1.5, plan for guided wave radar** on a coaxial probe or a high sensitivity unit, as covered in our notes on [dielectric constant in level measurement](ib:dielectric-constant-level-measurement).
- **For an interface, check both rules:** upper εr lower than the lower εr, with a wide gap, and a known, steady upper εr.
- **Check the echo curve after start up,** with the vessel at low and high level.
''')

# ---------------------------------------------------------------- power rule
A0, N0, X0 = 3.0, 4.0, 2.0


def f(x, a=A0, n=N0):
    return a * x ** n


def fp(x, a=A0, n=N0):
    return n * a * x ** (n - 1)


def fpp(x, a=A0, n=N0):
    return n * (n - 1) * a * x ** (n - 2)


F0, D0, DD0 = f(X0), fp(X0), fpp(X0)
B0 = F0 - D0 * X0
K0, M0 = N0 * A0, N0 - 1
print('power rule', F0, D0, DD0, B0)
assert (F0, D0, DD0, B0) == (48, 96, 144, -144)

# rule table at x = 4
XR = 4.0
RULES = [('5 (a constant)', 5, 0, '0'), ('x', 1, 1, '1'), ('x²', 1, 2, '2x'), ('x³', 1, 3, '3x²'),
         ('√x = x<sup>1/2</sup>', 1, 0.5, '(1/2) x<sup>−1/2</sup>'), ('1/x = x<sup>−1</sup>', 1, -1, '−x<sup>−2</sup>'),
         ('1/x² = x<sup>−2</sup>', 1, -2, '−2x<sup>−3</sup>'), ('5x<sup>2.5</sup>', 5, 2.5, '12.5x<sup>1.5</sup>')]
rows_p = ''
for lab, a, n, der in RULES:
    val = a * XR ** n
    sl = 0 if n == 0 else n * a * XR ** (n - 1)
    rows_p += f'| {lab} | {der} | {val:g} | {sl:g} |\n'

# difference quotients
HS = [1, 0.5, 0.1, 0.01, 0.001]
rows_h = ''
for h in HS:
    fw = (f(X0 + h) - f(X0)) / h
    ce = (f(X0 + h) - f(X0 - h)) / (2 * h)
    rows_h += f'| {h:g} | {fw:.4f} | {fw - D0:.4f} | {ce:.4f} | {ce - D0:.6f} |\n'
FW1 = (f(X0 + 1) - f(X0)) / 1
HH = [0.02 * k for k in range(1, 51)]
line_chart('power-rule-difference-quotient-limit',
           'Secant slopes of 3x⁴ at x = 2 close in on the derivative 96',
           'Step size h', 'Slope of the secant line',
           [('Forward secant (f(2+h) − f(2)) / h', [(h, (f(X0 + h) - f(X0)) / h) for h in HH]),
            ('Central secant (f(2+h) − f(2−h)) / 2h', [(h, (f(X0 + h) - f(X0 - h)) / (2 * h)) for h in HH])],
           xticks=[0, 0.2, 0.4, 0.6, 0.8, 1], yticks=[80, 100, 120, 140, 160, 180, 200], xlim=(0, 1), ylim=(80, 200),
           notes=[('hline', D0, f"f '(2) = {D0:g}")],
           legend_xy=(86, 64))
assert FW1 == 195
XC = [0.03 * k for k in range(101)]
line_chart('power-rule-tangent-line-3x4',
           'f(x) = 3x⁴ and its tangent line at x = 2',
           'x', 'y',
           [('f(x) = 3x⁴', [(x, f(x)) for x in XC]), ('Tangent y = 96x − 144', [(x, D0 * x + B0) for x in [1.5 + 0.03 * k for k in range(51)]])],
           xticks=[0, 0.5, 1, 1.5, 2, 2.5, 3], yticks=[0, 50, 100, 150, 200, 250], xlim=(0, 3), ylim=(0, 250),
           notes=[('point', X0, F0, ''), ('text', 1.92, 62, '(2, 48)')], legend_xy=(86, 64))

P('math', 'power-rule-calculator', f'''
title: Power Rule Calculator (Derivative of a x^n)
description: Differentiate a x^n with the power rule, then get the slope, the second derivative and the tangent line at any point, with every step shown.
category: math
{intro("The power rule says the derivative of a xⁿ is n a xⁿ⁻¹. This power rule calculator applies it to any coefficient and exponent, then evaluates the function, the slope, the second derivative and the tangent line at the point you choose.",
       "Students use it to check calculus homework, roots and negative powers included. Engineers use it for a quick slope of a power law fit without opening a full algebra package.", 'power rule calculator')}
keywords: [power rule calculator, power rule derivative, derivative of x^n, derivative calculator, power rule for derivatives, tangent line calculator, slope of a curve at a point]
published: {D}
updated: {D}
chart: {{ x: x, y: d, from: 0, to: 3 }}
variables:
  - {{ id: a, label: Coefficient a, default: {A0:g} }}
  - {{ id: n, label: Exponent n, default: {N0:g}, help: 'Any real number. Roots are fractional powers (√x is n = 0.5) and 1/x² is n = −2.' }}
  - {{ id: x, label: Point x, default: {X0:g}, help: 'For a fractional exponent use x greater than 0; for a negative exponent x must not be 0.' }}
  - {{ id: k, label: Coefficient of the derivative (n × a), decimals: 6 }}
  - {{ id: m, label: Exponent of the derivative (n − 1), decimals: 6 }}
  - {{ id: y, label: Function value f(x), decimals: 6 }}
  - {{ id: d, label: Slope f '(x), decimals: 6 }}
  - {{ id: d2, label: Second derivative f ''(x), decimals: 6 }}
  - {{ id: b, label: Tangent line intercept, decimals: 6 }}
equations:
  - k = n * a
  - m = n - 1
  - y = a * x^n
  - d = n * a * x^(n - 1)
  - d2 = n * (n - 1) * a * x^(n - 2)
  - b = y - d * x
faq:
  - q: Does the power rule work for negative and fractional exponents?
    a: "Yes, for any real exponent, as long as xⁿ is defined at the point. A fractional power of a negative x is not a real number, and a negative power is undefined at x = 0."
  - q: How do I differentiate a polynomial with this?
    a: "Take one term at a time and add the results, because the derivative of a sum is the sum of the derivatives. For 3x⁴ + 2x² at x = 2 that is 96 + 8 = 104."
related: [math/slope, math/exponent, math/quadratic-equation, math/cubic-equation, math/logarithm, math/square-root]
''', f'''
## What does the power rule say?

<p class="formula">d/dx (a xⁿ) = n a xⁿ⁻¹ &nbsp;&nbsp;&nbsp; second derivative: n (n − 1) a xⁿ⁻² &nbsp;&nbsp;&nbsp; tangent: y = f '(x₀) x + [f(x₀) − f '(x₀) x₀]</p>

Bring the exponent down as a multiplier, then lower the exponent by one. The coefficient a just rides along. The rule covers far more than whole powers once roots and reciprocals are rewritten as powers. Each line of the table is evaluated at x = {XR:g}:

| Function | Derivative | Value at x = {XR:g} | Slope at x = {XR:g} |
|---|---|---|---|
{rows_p}
The constant line shows the special case n = 0: x⁰ is 1, and n × a = 0, so a flat function has zero slope. The reciprocals have negative slopes, which is right, since 1/x falls as x grows.

## What is the slope of 3x⁴ at x = 2?

These are the calculator defaults.

1. Derivative: 4 × 3 x⁴⁻¹ = **{K0:g}x³**
2. Function value: 3 × 2⁴ = 3 × 16 = **{F0:g}**
3. Slope: {K0:g} × 2³ = {K0:g} × 8 = **{D0:g}**
4. Second derivative: 4 × 3 × 3 × 2² = **{DD0:g}**, positive, so the curve bends upward here
5. Tangent intercept: {F0:g} − {D0:g} × 2 = **{B0:g}**, giving the tangent line y = {D0:g}x − {abs(B0):g}

![Line chart of f(x) = 3x⁴ from x = 0 to 3 with its tangent line y = 96x − 144 drawn from x = 1.5 to 3, touching the curve at the point (2, 48)](/charts/power-rule-tangent-line-3x4.svg)

The tangent touches the curve at (2, 48) and lies below it on both sides. That is what the positive second derivative means: the curve is convex, so a straight line through one point underestimates it everywhere else nearby. Near x = 2 the tangent is a good shortcut; at x = 2.1 it gives {D0 * 2.1 + B0:.1f} against the true {f(2.1):.4f}.

## Why does the answer have to be {D0:g}?

The derivative is the limit of secant slopes as the step h shrinks. Computing them for 3x⁴ at x = 2:

| Step h | Forward secant | Error | Central secant | Error |
|---|---|---|---|---|
{rows_h}
![Line chart of secant slope against step size h from 0 to 1 for 3x⁴ at x = 2; the forward secant falls from {FW1:g} at h = 1 toward 96 and the central secant stays much closer, both meeting the dashed line at 96 as h goes to 0](/charts/power-rule-difference-quotient-limit.svg)

Both columns home in on {D0:g}, the value the power rule gives in one line. The forward secant error shrinks in proportion to h, while the central secant error shrinks with h², so at h = 0.01 it is already off by only {(f(X0 + 0.01) - f(X0 - 0.01)) / 0.02 - D0:.4f}. That is why numerical software prefers central differences when a formula is not available.

## Where people go wrong with the power rule

- **Leaving roots as roots.** Write √x as x<sup>1/2</sup> and 1/x³ as x<sup>−3</sup> before differentiating.
- **Lowering the exponent the wrong way.** x<sup>−2</sup> becomes −2x<sup>−3</sup>, not −2x<sup>−1</sup>: one less than −2 is −3.
- **Using it on eˣ or 2ˣ.** The variable is in the exponent there, so the exponential rule applies instead.
- **Using it on a product or quotient directly.** Expand first, or use the product or quotient rule; x² × x³ is x⁵, whose derivative is 5x⁴, not 2x × 3x².
- **Forgetting the chain rule.** (3x + 1)⁴ is not 4(3x + 1)³ but 12(3x + 1)³, because the inside has slope 3.
''')

print(len(DONE), 'pages:', ' '.join(DONE))
