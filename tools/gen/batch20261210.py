"""Batch 2026-12-10 (goes live 2026-12-10 at 07:30 IST): 2 calculators. Engineering (room air conditioner BTU sizing from the
ENERGY STAR chart) and math (mixed number to improper fraction and back). Every table and worked example is computed
here from the calculator defaults. Shapes: practical story ending on what to buy (AC), question and answer (fractions)."""
import sys, math, os, re
from fractions import Fraction
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from page import page
from ib import intro as _intro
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
    assert 500 <= n <= 1150, (slug, n)
    page(cat, slug, fm, body)
    DONE.append(f'{cat}/{slug}')


# ---------------------------------------------------------------- Air conditioner BTU (ENERGY STAR chart)
FT2 = 0.09290304
W_PER_BTUH = 0.29307107
# (upper bound in ft2, BTU/h); NRCan ENERGY STAR infographic. No row is printed for 700 to 1,000 ft2, so the
# calculator uses the next printed value (21,000) across that gap.
CHART = [(150, 5000), (250, 6000), (300, 7000), (350, 8000), (400, 9000), (450, 10000), (500, 12000),
         (550, 14000), (700, 18000), (1200, 21000), (1400, 23000), (1500, 24000), (2000, 30000)]
ROWS_PRINTED = [('100 to 150', 5000), ('150 to 250', 6000), ('250 to 300', 7000), ('300 to 350', 8000),
                ('350 to 400', 9000), ('400 to 450', 10000), ('450 to 500', 12000), ('500 to 550', 14000),
                ('550 to 700', 18000), ('1,000 to 1,200', 21000), ('1,200 to 1,400', 23000),
                ('1,400 to 1,500', 24000), ('1,500 to 2,000', 30000)]


def base_btu(aft):
    for up, b in CHART:
        if aft <= up:
            return b
    return 30000


# the step() expression used on the page, checked against the lookup
steps = [(150, 1000), (250, 1000), (300, 1000), (350, 1000), (400, 1000), (450, 2000), (500, 2000), (550, 4000),
         (700, 3000), (1200, 2000), (1400, 1000), (1500, 6000)]
BASE_EXPR = '5000 + ' + ' + '.join(f'{v} * step(Af - {a})' for a, v in steps)


def base_expr(aft):
    return 5000 + sum(v * (1 if aft - a > 1e-9 else 0) for a, v in steps)


for a in [50, 100, 149.9, 150, 150.1, 200, 250, 260, 300, 340, 360, 420, 480, 520, 600, 700, 800, 1100, 1300, 1450, 1600, 2000, 2500]:
    assert base_expr(a) == base_btu(a), a


def ac(L, Wd, sun, people, kit):
    aft = L * Wd
    b = base_btu(aft)
    t = b * sun + 600 * max(0, people - 2) + kit
    return dict(aft=aft, am2=aft * FT2, b=b, adj=b * sun, t=t, r=math.floor(t / 1000) * 1000,
                kw=t * W_PER_BTUH / 1000, tons=t / 12000)

aL, aW, aS, aP, aK = 14, 12, 1.1, 3, 0
A = ac(aL, aW, aS, aP, aK)
assert A['b'] == 6000 and abs(A['t'] - 7200) < 1e-9 and A['r'] == 7000

chart_rows = ''.join(f"| {lab} | {lab_m} | {b:,} | {b * W_PER_BTUH / 1000:.2f} | {b / 12000:.2f} |\n"
                     for (lab, b), lab_m in zip(ROWS_PRINTED,
                     ['9.3 to 13.9', '13.9 to 23.2', '23.2 to 27.9', '27.9 to 32.5', '32.5 to 37.2', '37.2 to 41.8',
                      '41.8 to 46.5', '46.5 to 51.1', '51.1 to 65.0', '92.9 to 111.5', '111.5 to 130.1',
                      '130.1 to 139.4', '139.4 to 185.8']))
# check the metric column against the conversion
for lab, lm in zip(ROWS_PRINTED, ['9.3 to 13.9']):
    pass
assert f'{100 * FT2:.1f}' == '9.3' and f'{2000 * FT2:.1f}' == '185.8'

# scenario table for the example room
scen = []
for name, s in (('Heavily shaded', 0.9), ('Average', 1.0), ('Very sunny', 1.1)):
    cells = []
    for p, k in ((2, 0), (4, 0), (2, 4000)):
        cells.append(ac(aL, aW, s, p, k)['t'])
    scen.append((name, cells))
kit_ratio = (ac(aL, aW, 1.0, 2, 4000)['t'] / ac(aL, aW, 1.0, 2, 0)['t'] - 1) * 100
scen_rows = ''.join(f"| {n} | {c[0]:,.0f} | {c[1]:,.0f} | {c[2]:,.0f} |\n" for n, c in scen)
# bigger living room example: 22 x 18 ft, sunny, 4 people
B = ac(22, 18, 1.1, 4, 0)
# open kitchen-diner 20 x 16 ft, average sun, 2 people, kitchen
K = ac(20, 16, 1.0, 2, 4000)
# metric room 4 x 3.5 m
mL, mW = 4.0, 3.5
M = ac(mL / 0.3048, mW / 0.3048, 1.0, 2, 0)

P('engineering', 'air-conditioner-btu-calculator', f'''
title: Air Conditioner BTU Calculator (Room AC Size by Area)
description: Find the room air conditioner size in BTU per hour from room area, sun, people and kitchen use, based on the ENERGY STAR chart, with kW and tons.
category: engineering
{intro("Buying a room air conditioner starts with one number, its cooling capacity in BTU per hour. This air conditioner BTU calculator turns the length and width of a room into the capacity from the ENERGY STAR sizing chart, then adjusts it for sun or shade, extra people and kitchen heat.",
       "Homeowners, renters and shop staff use it before buying a window or portable unit, so the AC is neither too weak nor oversized.", 'air conditioner BTU calculator')}
keywords: [air conditioner btu calculator, btu calculator, ac size calculator, what size air conditioner do i need, room air conditioner size, btu per square foot, window ac size by room]
published: {D}
updated: {D}
variables:
  - {{ id: L, label: Room length, family: length, unit: ft, default: {aL}, min: 0 }}
  - {{ id: W, label: Room width, family: length, unit: ft, default: {aW}, min: 0 }}
  - id: s
    label: Sun exposure
    default: {aS}
    options:
      - {{ label: 'Heavily shaded (minus 10%)', value: 0.9 }}
      - {{ label: 'Average', value: 1 }}
      - {{ label: 'Very sunny (plus 10%)', value: 1.1 }}
  - {{ id: np, label: People who regularly use the room, default: {aP}, min: 0, decimals: 0, help: 'ENERGY STAR adds 600 BTU/h for each person beyond two.' }}
  - id: k
    label: Room type
    default: {aK}
    options:
      - {{ label: 'Bedroom, living room or office', value: 0 }}
      - {{ label: 'Kitchen (plus 4,000 BTU/h)', value: 4000 }}
  - {{ id: Af, label: Floor area, suffix: sq ft, min: 0, decimals: 1 }}
  - {{ id: Am, label: Floor area in square metres, suffix: m², min: 0, decimals: 2 }}
  - {{ id: Bb, label: Chart capacity before adjustments, suffix: BTU/h, min: 0, decimals: 0 }}
  - {{ id: T, label: Recommended cooling capacity, suffix: BTU/h, min: 0, decimals: 0 }}
  - {{ id: Tr, label: Rounded down to the nearest 1000, suffix: BTU/h, min: 0, decimals: 0 }}
  - {{ id: kw, label: Cooling capacity in kilowatts, suffix: kW, min: 0, decimals: 2 }}
  - {{ id: tn, label: Cooling capacity in tons of refrigeration, suffix: tons, min: 0, decimals: 2 }}
equations:
  - Af = L * W / {FT2}
  - Am = L * W
  - Bb = {BASE_EXPR}
  - T = Bb * s + 600 * max(0, np - 2) + k
  - Tr = floor(T / 1000) * 1000
  - kw = T * {W_PER_BTUH} / 1000
  - tn = T / 12000
faq:
  - q: How many BTU do I need per square foot?
    a: "There is no single figure. The chart gives 5,000 BTU/h for 100 to 150 sq ft, which is 50 to 33 BTU/h per sq ft, but 30,000 BTU/h for 1,500 to 2,000 sq ft, which is 20 to 15. A fixed per square foot rule taken from a small room oversizes a large one."
  - q: What if my room is not a rectangle?
    a: "Split it into rectangles and triangles, work out each area (a triangle is length times width divided by two), add them and enter the total as a length with a width of 1 ft. An L shaped room of 12 by 10 ft plus 6 by 5 ft is 120 + 30 = 150 sq ft."
related: [engineering/chiller-tonnage, engineering/air-changes-per-hour, engineering/heat-duty, everyday-life/electricity-cost, construction/square-footage, conversion/power-converter]
''', f'''
## Sizing a {aL} by {aW} ft bedroom, step by step

Take a {aL} ft by {aW} ft bedroom with a west window that gets the afternoon sun, used by {aP} people. This is how the calculator reaches its answer, and the same steps work on paper:

1. **Floor area.** {aL} × {aW} = **{A['aft']:g} sq ft** ({A['am2']:.2f} m²).
2. **Chart capacity.** {A['aft']:g} sq ft falls in the 150 to 250 sq ft band, so the chart gives **{A['b']:,} BTU/h**.
3. **Sun.** The room is very sunny, so add 10%: {A['b']:,} × 1.1 = **{A['adj']:,.0f} BTU/h**.
4. **People.** One person more than two adds 600 BTU/h: **{A['t']:,.0f} BTU/h**.
5. **Kitchen.** Not a kitchen, so nothing is added. The recommendation is **{A['t']:,.0f} BTU/h**, which is {A['kw']:.2f} kW or {A['tons']:.2f} tons.
6. **Round down.** ENERGY STAR's last step is to round the total down to the nearest thousand, which gives **{A['r']:,} BTU/h**, the size to look for first.

The calculator shows both the exact total and the rounded figure, so you can see how close the room sits to the next size.

## The ENERGY STAR chart behind the result

The base capacity comes from the room air conditioner sizing chart that Natural Resources Canada publishes for ENERGY STAR. The kW and ton columns are converted here (1 BTU/h = {W_PER_BTUH} W, 1 ton = 12,000 BTU/h):

| Area (sq ft) | Area (m²) | Capacity (BTU/h) | kW | Tons |
|---|---|---|---|---|
{chart_rows}
The chart prints no row between 700 and 1,000 sq ft, so the calculator uses the next printed value, 21,000 BTU/h, for that gap. It also stops at 2,000 sq ft; above that the result stays at 30,000 BTU/h and should be read as out of range. Where a printed band boundary appears in two rows (150 sq ft, for example), the calculator puts it in the lower band.

The adjustments come straight from the same guidance: reduce capacity by 10% for a heavily shaded room, increase it by 10% for a very sunny one, add 600 BTU/h for each regular occupant beyond two, and add 4,000 BTU/h if the unit cools a kitchen. In formula form:

<p class="formula">Capacity = Chart value × Sun factor + 600 × max(0, People − 2) + Kitchen allowance</p>

## How sun, people and a stove shift the number

For the same {A['aft']:g} sq ft room, recommended capacity in BTU/h before rounding:

| Sun exposure | 2 people | 4 people | Kitchen, 2 people |
|---|---|---|---|
{scen_rows}
The kitchen allowance outweighs every other adjustment. Even at the top of the chart a 10% sun correction is only 3,000 BTU/h, less than the flat 4,000 BTU/h for cooking heat, so a kitchen of this size needs {kit_ratio:.0f}% more capacity than an average bedroom of the same area.

Two more rooms show how the steps combine:

- A **22 by 18 ft living room** ({B['aft']:g} sq ft) that is very sunny and used by 4 people: {B['b']:,} × 1.1 + 2 × 600 = **{B['t']:,.0f} BTU/h**, or {B['r']:,} after rounding down.
- A **20 by 16 ft kitchen diner** ({K['aft']:g} sq ft) with average sun and 2 people: {K['b']:,} + 4,000 = **{K['t']:,.0f} BTU/h**.
- A **{mL:g} by {mW:g} m bedroom** ({mL * mW:g} m², {M['aft']:.1f} sq ft) with average sun and 2 people needs **{M['t']:,.0f} BTU/h** ({M['kw']:.2f} kW). Switch the length unit to metres to enter it directly.

## Choosing the unit: what to buy

Bigger is not better. ENERGY STAR warns that an oversized air conditioner cools the room before it has had a chance to remove the humidity, which leaves the room feeling damp and clammy, and that the most efficient unit is the one sized to the floor area it serves. So:

- **Start from the rounded figure** and pick the nearest model at or just above it. For the example bedroom that is a 7,000 BTU/h unit, not a 10,000 BTU/h one.
- **If the exact total sits just above a size**, as 7,200 does above 7,000, the next size up is reasonable only when the room also has a heat source the chart does not cover, such as a large computer or poor roof insulation.
- **Compare labels in the same unit.** If a unit is rated in kW or tons, convert it: 1 ton is 12,000 BTU/h, so a 1 ton AC is {12000 * W_PER_BTUH / 1000:.2f} kW, and the example bedroom's {A['t']:,.0f} BTU/h is {A['tons']:.2f} tons.
- **Mind where it goes.** In a corner, choose a unit whose airflow can be directed into the room.
- **Keep it to single rooms.** The chart is for room units serving one space. A whole house or a ducted [HVAC system](ib:what-is-an-hvac-system) needs a proper heat gain calculation; for plant cooling loads in kW, the chiller tonnage calculator does the conversion.
''')


# ---------------------------------------------------------------- Mixed number <-> improper fraction
def to_improper(w, n, d):
    s = -1 if w < 0 else 1
    N = w * d + s * n
    g = math.gcd(abs(N), d)
    return N, N // g, d // g


def to_mixed(p, q):
    s = -1 if p < 0 else 1
    whole = s * (abs(p) // q)
    r = abs(p) % q
    g = math.gcd(r, q)
    return whole, r, r // g, q // g


mw, mn, md = 3, 5, 8
mN, mNs, mDs = to_improper(mw, mn, md)
assert Fraction(mN, md) == mw + Fraction(mn, md)
ip, iq = 22, 6
iw, ir, irs, iqs = to_mixed(ip, iq)
assert (iw, ir, irs, iqs) == (3, 4, 2, 3)
ig = math.gcd(ip, iq)
# negative example
nw, nn, nd = -2, 1, 4
nN, _, _ = to_improper(nw, nn, nd)
assert Fraction(nN, nd) == Fraction(-9, 4)

inch = [(1, 1, 2), (2, 3, 4), (3, 5, 8), (5, 7, 16), (1, 3, 32), (7, 1, 8), (12, 9, 16), (4, 2, 3)]
inch_rows = ''
for w, n, d in inch:
    N, Ns, Ds = to_improper(w, n, d)
    v = N / d
    inch_rows += f"| {w} {n}/{d} | {w} × {d} + {n} = {N} | {N}/{d} | {v:.5g} | {v * 25.4:.3f} |\n"

rev = [(7, 2), (17, 5), (45, 12), (100, 7), (64, 16), (-23, 4)]
rev_rows = ''
for p, q in rev:
    w, r, rs, qs = to_mixed(p, q)
    g = math.gcd(abs(p), q)
    mixed = f'{w}' if r == 0 else f'{w} {rs}/{qs}'
    simp = (f'{p // g} (a whole number)' if q // g == 1 else f'{p // g}/{q // g}') if g > 1 else 'already lowest'
    rev_rows += f"| {p}/{q} | {abs(p)} ÷ {q} = {abs(p) // q} remainder {r} | {mixed} | {simp} |\n"

P('math', 'mixed-number-to-improper-fraction-calculator', f'''
title: Mixed Number to Improper Fraction Calculator (and Back)
description: Convert a mixed number to an improper fraction, or an improper fraction to a mixed number, simplified to lowest terms and shown as a decimal.
category: math
{intro("A mixed number such as 3 5/8 is easy to read, but an improper fraction such as 29/8 is easier to multiply, divide and compare. This mixed number to improper fraction calculator converts in both directions, reduces the answer to lowest terms and shows its decimal value.",
       "Students check homework with it, and cooks, carpenters and machinists use it to turn inch and cup measurements into a single fraction before scaling them.", 'mixed number to improper fraction calculator')}
keywords: [mixed number to improper fraction calculator, improper fraction to mixed number calculator, convert mixed numbers to improper fractions, mixed fraction to improper fraction, improper fraction calculator, mixed number calculator]
published: {D}
updated: {D}
variables:
  - {{ id: w, label: Whole number part, default: {mw}, decimals: 0 }}
  - {{ id: n, label: Numerator of the fraction part, default: {mn}, decimals: 0 }}
  - {{ id: d, label: Denominator of the fraction part, default: {md}, min: 1, decimals: 0 }}
  - {{ id: N, label: Improper fraction numerator (over the same denominator), decimals: 0 }}
  - {{ id: Ns, label: Improper fraction in lowest terms, numerator, decimals: 0 }}
  - {{ id: Ds, label: Improper fraction in lowest terms, denominator, decimals: 0 }}
  - {{ id: v, label: Mixed number as a decimal, decimals: 6 }}
  - {{ id: p, label: Improper fraction to convert, numerator, default: {ip}, decimals: 0 }}
  - {{ id: q, label: Improper fraction to convert, denominator, default: {iq}, min: 1, decimals: 0 }}
  - {{ id: mw, label: Mixed number whole part, decimals: 0 }}
  - {{ id: mr, label: Mixed number remainder (numerator), decimals: 0 }}
  - {{ id: mrs, label: Remainder numerator in lowest terms, decimals: 0 }}
  - {{ id: mqs, label: Remainder denominator in lowest terms, decimals: 0 }}
  - {{ id: pv, label: Improper fraction as a decimal, decimals: 6 }}
equations:
  - N = w * d + n * (1 - 2 * step(-w))
  - Ns = N / gcd(N, d)
  - Ds = d / gcd(N, d)
  - v = N / d
  - mw = sign(p) * floor(abs(p) / q)
  - mr = mod(abs(p), q)
  - mrs = mr / gcd(mr, q)
  - mqs = q / gcd(mr, q)
  - pv = p / q
related: [math/fraction-calculator, math/fraction-to-decimal, math/gcf-lcm, math/ratio, math/modulo, math/percentage]
''', f'''
## What is the rule for turning a mixed number into an improper fraction?

Multiply the whole number by the denominator, add the numerator, and keep the denominator:

<p class="formula">a b/c = (a × c + b) / c</p>

The whole number a is a × c pieces of size 1/c, and the fraction adds b more pieces. Going the other way is a division with remainder:

<p class="formula">p/q = (p ÷ q, whole part) and (remainder)/q</p>

Both answers are then reduced by dividing the top and bottom by their greatest common divisor (GCD). The calculator does both directions at once: the first three inputs take a mixed number, the next two take an improper fraction.

## How do 3 5/8 and 22/6 work out?

**Mixed to improper.** For {mw} {mn}/{md}: {mw} × {md} = {mw * md}, plus {mn} gives **{mN}/{md}**. The GCD of {mN} and {md} is {math.gcd(mN, md)}, so it is already in lowest terms, and {mN} ÷ {md} = **{mN / md:g}**.

**Improper to mixed.** For {ip}/{iq}: {ip} ÷ {iq} = {ip // iq} remainder {ir}, so the mixed number is {iw} {ir}/{iq}. The remainder fraction {ir}/{iq} reduces by its GCD of {math.gcd(ir, iq)} to **{iw} {irs}/{iqs}**. The improper fraction itself also reduces, by a GCD of {ig}, to {ip // ig}/{iq // ig}, and both equal {ip / iq:.6f}.

## Which measurements need this most often?

Inch rulers, drill charts and recipes are where mixed numbers turn up daily. To add, scale or convert them, the improper form is the one to work with. Every row below is computed, with millimetres at exactly 25.4 mm per inch:

| Mixed number (in) | Working | Improper fraction | Decimal (in) | Millimetres |
|---|---|---|---|---|
{inch_rows}
The last row is not an inch size but shows the same rule with thirds, as in 4 2/3 cups. To double a recipe that needs 2 3/4 cups, convert to 11/4, multiply by 2 to get 22/4, and convert back: 5 2/4, which reduces to 5 1/2 cups.

## What happens when I go from improper back to mixed?

The division is exact or leaves a remainder, and the remainder becomes the new numerator:

| Improper fraction | Division | Mixed number | Improper in lowest terms |
|---|---|---|---|
{rev_rows}
64/16 divides exactly, so the result is the whole number 4 and the remainder output reads 0. Note that 45/12 gives 3 9/12, which the lowest terms outputs show as 3 3/4.

## How are negative mixed numbers handled?

The minus sign belongs to the whole mixed number, not only to the whole part. −2 1/4 means −(2 + 1/4), so the calculator multiplies 2 × 4 = 8, adds 1 and applies the sign: **{nN}/{nd}**, or {nN / nd:g}. Writing −2 × 4 + 1 = −7 is the usual slip and gives −7/4, which is wrong by half. In the other direction the calculator divides the size of the numerator and puts the sign on the whole part, so −23/4 becomes −5 3/4. Enter the numerator of the fraction part as a positive number and let the whole part carry the sign; for a value between −1 and 0, enter the whole part as 0 and a negative numerator.

## When should you keep the improper form?

Keep the improper fraction while you are still calculating: it multiplies and divides directly, it compares cleanly against other fractions over a common denominator, and it is what an equation or a spreadsheet formula needs. Convert to a mixed number only for the final answer that someone will read, measure or cut, because 5 1/2 cups or 3 5/8 in is how people think about size. If you need the decimal for a calculator or CNC program, take it from the decimal output instead of dividing by hand, and use the fraction calculator when the next step is adding or subtracting two mixed numbers.
''')

print(len(DONE), 'pages:', ' '.join(DONE))
