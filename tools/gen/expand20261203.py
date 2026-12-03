"""Part C expansion (2026-12-03): 30 pages. No priority pages and no engineering/electrical/electronics pages qualified; featured pages skipped. 24 math pages from the physics/chemistry/math/statistics backlog lines, then the first 6 biology pages from the top of the backlog. Assembled from five sections; edits applied in place by inplace.edit. Run once on the original files."""

# ======================================================================= SECTION _expand_c1.py
"""Expand (2026-12-03), section c1: math/law-of-sines, math/rectangle, math/right-triangle-trig,
math/exponent, math/hemisphere, math/capsule.
Rewrites each intro as 2 short paragraphs, adds practice notes, computed reference tables, Common mistakes and FAQs.
Every number is computed here from each page's default inputs and equations. Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-03'
M = chr(0x2212)
sin, cos, tan, rad, deg = math.sin, math.cos, math.tan, math.radians, math.degrees


def c(x, d=0):
    return f"{x:,.{d}f}"


# ---------------------------------------------------------------- Law of sines
a, A, B = 10.0, 30.0, 45.0
C = 180 - A - B
b = a * sin(rad(B)) / sin(rad(A))
cc = a * sin(rad(C)) / sin(rad(A))
K = 0.5 * a * b * sin(rad(C))
assert C == 105 and abs(b - 14.142) < 1e-3 and abs(cc - 19.319) < 1e-3 and abs(K - 68.30) < 1e-2
twoR = a / sin(rad(A))
assert abs(twoR - 20) < 1e-9
# radians mode mistake
sin30rad = math.sin(30)
# triangulation across a river: baseline 120 m, angles 62 and 71 degrees at the ends
base, al, be = 120.0, 62.0, 71.0
ga = 180 - al - be
dA = base * sin(rad(be)) / sin(rad(ga))   # side opposite the 71 degree angle, from end A
dB = base * sin(rad(al)) / sin(rad(ga))
perp = dA * sin(rad(al))
# ambiguous SSA case: a=8, b=10, A=40
sa, sb, sA = 8.0, 10.0, 40.0
sB = sb * sin(rad(sA)) / sa
B1 = deg(math.asin(sB))
B2 = 180 - B1
amb = ''
for Bx in (B1, B2):
    Cx = 180 - sA - Bx
    cx = sa * sin(rad(Cx)) / sin(rad(sA))
    Kx = 0.5 * sa * sb * sin(rad(Cx))
    amb += f"| {Bx:.2f}° | {Cx:.2f}° | {cx:.3f} | {Kx:.2f} |\n"
assert B2 + sA < 180
# effect of a 1 degree error in angle A on side b
b_err = a * sin(rad(B)) / sin(rad(31))

edit('math/law-of-sines', date=U,
     intro=("The law of sines states that every side of a triangle divided by the sine of its opposite angle gives the same number. "
            "This law of sines calculator solves a triangle from one side and two angles, returning the third angle, both missing sides and the area.\n\n"
            "Students use it for AAS and ASA problems, while surveyors, navigators and engineers use it to find distances they cannot tape directly, such as across a river or to a mast."),
     phrase='law of sines calculator',
     body_add=f'''## Checking the answer with the circumscribed circle

The common ratio a ÷ sin A is the diameter of the circle through all three corners. For the default triangle it is 10 ÷ sin 30° = **{twoR:.0f}**, so the circumradius is {twoR / 2:.0f}. A quick check of any solved triangle: b ÷ sin 45° = {b:.3f} ÷ {sin(rad(45)):.4f} = {b / sin(rad(45)):.2f} and c ÷ sin 105° = {cc:.3f} ÷ {sin(rad(105)):.4f} = {cc / sin(rad(105)):.2f}. If the three ratios disagree, a side has been paired with the wrong angle.

## Measuring a distance you cannot tape

Triangulation is the classic field use. Peg out a baseline of {base:.0f} m along one bank and sight a tree on the far bank from each end. If the sight lines make {al:.0f}° and {be:.0f}° with the baseline, the angle at the tree is 180° {M} {al:.0f}° {M} {be:.0f}° = {ga:.0f}°. Then:

- Distance from the first peg = {base:.0f} × sin {be:.0f}° ÷ sin {ga:.0f}° = **{dA:.1f} m**
- Distance from the second peg = {base:.0f} × sin {al:.0f}° ÷ sin {ga:.0f}° = **{dB:.1f} m**
- Width of the river measured square to the baseline = {dA:.1f} × sin {al:.0f}° = **{perp:.1f} m**

The same method fixes a ship from two bearings or locates a radio source from two receiving stations.

## The ambiguous case worked through

Take a = 8, b = 10 and A = 40°. Then sin B = 10 × sin 40° ÷ 8 = {sB:.4f}, which is below 1, so two angles fit:

| Angle B | Angle C | Side c | Area |
|---|---|---|---|
{amb}
Both triangles are valid because 40° + {B2:.2f}° is still below 180°. A drawing or one extra measurement (for example whether the angle at B is obtuse) decides which one is real.

## Common mistakes

- **Calculator in radian mode.** sin 30 in radians is {sin30rad:.4f}, not 0.5, and every side comes out wrong or negative. Check the angle unit before trusting the result.
- **Pairing a side with the wrong angle.** Side a must be opposite angle A. Using the angle next to the side instead of the one across from it breaks the ratio.
- **Dropping the second SSA solution.** Inverse sine only returns angles up to 90°, so the obtuse answer 180° {M} B has to be tested by hand.
- **Angles that add up to 180° or more.** If A + B is 180° or larger there is no triangle; a negative third angle is a sign of a typing error.
- **Small angle errors on long sides.** Reading angle A as 31° instead of 30° changes side b from {b:.3f} to {b_err:.3f}, a {abs(b_err - b) / b * 100:.1f}% error, so measure the angle opposite the known side carefully.
''',
     faq_add=[('Can the law of sines be used on a right triangle?',
               'Yes. With C = 90°, sin C = 1, so c = a ÷ sin A, which is the ordinary definition sin A = a ÷ c. A right triangle calculator is quicker, but the law of sines gives the same answer.'),
              ('How do I find the width of a river with the law of sines?',
               f'Lay out a measured baseline on your bank, sight the same object on the far bank from both ends and record the two angles. With a {base:.0f} m baseline and angles of {al:.0f}° and {be:.0f}°, the object is {dA:.1f} m from the first end and the river is {perp:.1f} m wide.')],
     min_words=600)

# ---------------------------------------------------------------- Rectangle
l, w = 8.0, 5.0
Ar, Pr, dg = l * w, 2 * (l + w), math.hypot(l, w)
assert Ar == 40 and Pr == 26 and abs(dg - 9.434) < 1e-3
ft2 = Ar * 10.7639
# corner 1 degree out of square: diagonals of a parallelogram
th = rad(89)
d1 = math.sqrt(l * l + w * w + 2 * l * w * cos(th))
d2 = math.sqrt(l * l + w * w - 2 * l * w * cos(th))
# screens 16:9
k = math.hypot(16, 9)
srows = ''
for D in (32, 43, 55, 65, 75):
    W = D * 16 / k
    H = D * 9 / k
    srows += f"| {D} in | {W:.1f} in ({W * 2.54:.1f} cm) | {H:.1f} in ({H * 2.54:.1f} cm) | {W * H:,.0f} in² |\n"
W55, H55 = 55 * 16 / k, 55 * 9 / k
# area and perimeter back to sides
s_, p_ = Pr / 2, Ar
disc = math.sqrt(s_ * s_ - 4 * p_)
L1, L2 = (s_ + disc) / 2, (s_ - disc) / 2
assert (L1, L2) == (8, 5)
wrong_ft2 = Ar * 3.28084

edit('math/rectangle', date=U,
     intro=("Length and width are all you need to describe a rectangle: area, perimeter and diagonal follow directly. "
            "This rectangle calculator works them out, and it can also run backwards to find a missing side from the area or the diagonal.\n\n"
            "Homeowners use it for flooring, paint and fencing, builders use the diagonal to check that corners are square, and students use it for basic geometry and unit conversion."),
     phrase='rectangle calculator',
     body_add=f'''## Checking corners with the diagonal

Builders set out a rectangle by measuring both diagonals. The default 8 m × 5 m room should have diagonals of {dg:.3f} m each. If one corner is just 1° out of square, the shape becomes a parallelogram and the diagonals measure **{d1:.3f} m and {d2:.3f} m**, a difference of {(d2 - d1) * 1000:.0f} mm that is easy to see with a tape. Adjust until the two match.

## Screen sizes are rectangle diagonals

A television or monitor is sold by its diagonal. For the 16:9 shape the width is the diagonal × 16 ÷ √(16² + 9²) = diagonal × {16 / k:.4f} and the height is the diagonal × {9 / k:.4f}. A 55 inch screen is therefore {W55:.1f} in wide and {H55:.1f} in tall.

| Diagonal | Width | Height | Screen area |
|---|---|---|---|
{srows}
Going from 55 in to 75 in adds only {75 - 55} in to the diagonal but {((75 / 55) ** 2 - 1) * 100:.0f}% to the screen area, because area grows with the square of the size.

## Finding the sides from area and perimeter

If you know only that a plot has an area of {Ar:.0f} m² and a perimeter of {Pr:.0f} m, the sides are the two roots of x² {M} {s_:.0f}x + {p_:.0f} = 0, which are **{L1:.0f} m and {L2:.0f} m**. When the square of half the perimeter is smaller than four times the area, no rectangle fits.

## Common mistakes

- **Mixing units.** Entering 8 m and 500 cm as 8 × 500 gives 4,000 instead of 40 m². Convert both sides to one unit first, or use the unit menus.
- **Converting area with the length factor.** 40 m² is {ft2:.1f} ft², not 40 × 3.281 = {wrong_ft2:.1f} ft². Area conversion uses the length factor squared, 10.764.
- **Expecting area to double when the sides double.** Doubling both sides of the 8 × 5 room gives 16 × 10 = 160 m², four times the area, while the perimeter only doubles.
- **Measuring to the wrong face.** Floor area uses the inside faces of the walls; an outside measurement on a house with 230 mm walls adds a strip all round.
- **Using the perimeter as wall area.** Paint and wallpaper need the perimeter times the wall height, so the 26 m perimeter becomes 26 × 2.4 = {26 * 2.4:.1f} m² of wall at a 2.4 m ceiling before openings are deducted.
''',
     faq_add=[('Does doubling the length and width double the area?',
               'No, it multiplies the area by four. An 8 m by 5 m rectangle has 40 m², while a 16 m by 10 m rectangle has 160 m². The perimeter does double, from 26 m to 52 m.'),
              ('How do I find the length and width from the area and perimeter?',
               f'Solve x² {M} (P ÷ 2)x + A = 0. With A = 40 m² and P = 26 m this is x² {M} 13x + 40 = 0, whose roots are 8 and 5, so the rectangle is 8 m by 5 m.')],
     min_words=600)

# ---------------------------------------------------------------- Right triangle trig
Aa, hyp = 30.0, 10.0
ra, rb = hyp * sin(rad(Aa)), hyp * cos(rad(Aa))
assert abs(ra - 5) < 1e-9 and abs(rb - 8.660) < 1e-3
# back-solve from two sides
A_back = deg(math.atan(ra / rb))
c_back = math.hypot(ra, rb)
assert abs(A_back - 30) < 1e-9 and abs(c_back - 10) < 1e-9
# height measurement sensitivity at 20 m
d0 = 20.0
erows = ''
for ang in (20, 35, 45, 60, 75):
    h0 = d0 * tan(rad(ang))
    h1 = d0 * tan(rad(ang + 1))
    erows += f"| {ang}° | {h0:.2f} m | {h1:.2f} m | {h1 - h0:.2f} m | {(h1 - h0) / h0 * 100:.1f}% |\n"
# wrong side mistake: opposite and adjacent swapped
a_swap = hyp * cos(rad(Aa))
deg_as_rad = hyp * math.sin(30)

edit('math/right-triangle-trig', date=U,
     intro=("Sine, cosine and tangent tie the two acute angles of a right-angled triangle to the ratios of its sides. "
            "This right triangle calculator solves the whole triangle from one angle and one side, or from two sides, and shows each step.\n\n"
            "Students use it for SOH CAH TOA problems, while carpenters, surveyors and installers use it for ladder angles, ramp slopes, rafter lengths and the height of trees or buildings."),
     phrase='right triangle calculator',
     body_add=f'''## Solving from two sides

The calculator also works backwards. Enter a = {ra:.0f} m and b = {rb:.3f} m and leave the angle blank: A = atan({ra:.0f} ÷ {rb:.3f}) = **{A_back:.0f}°**, B = **{90 - A_back:.0f}°** and the hypotenuse is √({ra:.0f}² + {rb:.3f}²) = **{c_back:.0f} m**, the same triangle as the default example.

## How angle errors affect a measured height

When you find a height as distance × tan(angle), a small error in the angle matters more at steep angles. The table uses a 20 m baseline and shows what a 1° reading error does.

| Measured angle | Height | Height at +1° | Change | Change in % |
|---|---|---|---|---|
{erows}
Between 35° and 45° the error stays below 4%; at 75° the same 1° slip changes the answer by about 7.5%. Step back until the angle to the top is roughly 30° to 45° for the most reliable result.

## Where right triangle trig is used

- **Rafters and stairs.** The rafter length is the run ÷ cos(pitch angle); a stair stringer is the total run ÷ cos(stair angle).
- **Cable and guy wires.** A guy wire anchored 4 m from a mast and fixed 9 m up is √(4² + 9²) = {math.hypot(4, 9):.2f} m long and meets the ground at atan(9 ÷ 4) = {deg(math.atan(9 / 4)):.1f}°.
- **Resolving forces.** A 10 kN pull at 30° to the horizontal has a horizontal part of 10 × cos 30° = {10 * cos(rad(30)):.2f} kN and a vertical part of 5 kN, the same numbers as the default triangle.

## Common mistakes

- **Naming sides from the wrong angle.** Opposite and adjacent depend on which acute angle you start from. Swapping them for the default triangle gives a = {a_swap:.2f} m instead of 5 m.
- **Degree and radian mix-ups.** sin 30 taken in radians makes the opposite side {deg_as_rad:.2f} m, which is impossible for a length. Check the angle unit first.
- **Entering the right angle.** Angle A and angle B are the two acute angles; typing 90° for either one has no triangle.
- **Using the slope length as the horizontal distance.** A tape laid up a hillside measures the hypotenuse, not the adjacent side; multiply by cos of the slope angle to get the plan distance.
- **Rounding the angle before using it.** Rounding 26.57° to 27° on a 6 m rafter run changes the rafter length by about {6 / cos(rad(27)) * 1000 - 6 / cos(rad(26.565)) * 1000:.0f} mm.
''',
     faq_add=[('From which distance should I measure the angle to a treetop?',
               'Stand where the angle to the top is roughly 30° to 45°. At those angles a 1° reading error changes the height by about 3.6 to 4.1%, while at 75° the same error changes it by about 7.5%.'),
              ('How do I find the hypotenuse if I know the two shorter sides?',
               f'Use c = √(a² + b²), or enter both sides here and leave the hypotenuse blank. Sides of 5 m and {rb:.3f} m give a hypotenuse of 10 m and angles of 30° and 60°.')],
     min_words=600)

# ---------------------------------------------------------------- Exponent
x, n = 2.0, 10.0
y = x ** n
assert y == 1024
root = y ** (1 / n)
n_back = math.log(y) / math.log(x)
assert abs(root - 2) < 1e-12 and abs(n_back - 10) < 1e-12
SUP = str.maketrans('0123456789-', '⁰¹²³⁴⁵⁶⁷⁸⁹⁻')


def small(v):
    e = math.floor(math.log10(v))
    if e >= -3:
        return f"{v:.5f}".rstrip('0')
    return f"{v / 10 ** e:.2f} × 10{str(e).translate(SUP)}"


grows = ''
for r_ in (0.5, 1.03, 1.05, 1.08, 2):
    grows += f"| {r_:g} | " + ' | '.join(
        (small(r_ ** k) if r_ < 1 else f"{r_ ** k:,.2f}" if r_ < 2 else f"{r_ ** k:,.0f}") for k in (5, 10, 20, 30)) + ' |\n'
dbl = math.log(1000) / math.log(2)
half_life_left = 0.5 ** (24 / 8)   # 24 h with an 8 h half-life
bad = 10 ** 2

edit('math/exponent', date=U,
     intro=("An exponent says how many times a base is multiplied by itself, so 2 to the power 10 is ten 2s multiplied together. "
            "This exponent calculator raises any number to a power, takes the nth root, or finds the exponent that links a base to a result.\n\n"
            "Students use it for algebra and scientific notation, and engineers, programmers and analysts use it for compound growth, decay, binary sizes and unit prefixes."),
     phrase='exponent calculator',
     body_add=f'''## Worked example with the default values

Base x = 2 and exponent n = 10:

- Power: 2¹⁰ = 2 × 2 × 2 × 2 × 2 × 2 × 2 × 2 × 2 × 2 = **{y:,.0f}**
- Back to the base: the 10th root of {y:,.0f} is {y:,.0f}^(1 ÷ 10) = **{root:.0f}**
- Back to the exponent: n = log({y:,.0f}) ÷ log 2 = {math.log10(y):.4f} ÷ {math.log10(2):.4f} = **{n_back:.0f}**

## Growth and decay factors

Repeated percentage change is an exponent. Each cell is the base raised to the number of periods at the top.

| Base | n = 5 | n = 10 | n = 20 | n = 30 |
|---|---|---|---|---|
{grows}
A base of 1.05 is 5% growth per period, 1.08 is 8% and 0.5 is halving. Over 30 periods 5% growth multiplies a quantity {1.05 ** 30:.2f} times, while doubling 30 times gives more than a billion. Use the [compound interest calculator](/finance/compound-interest/) for money with deposits and the [logarithm calculator](/math/logarithm/) when the exponent is the unknown.

## Where exponents show up in practice

- **Half-life.** A drug or isotope with an 8 hour half-life leaves 0.5^(24 ÷ 8) = {half_life_left:.3f} of the dose after a day, so {half_life_left * 100:.1f}% remains.
- **Binary sizes.** A 10 bit converter has 2¹⁰ = {y:,.0f} steps and a 16 bit one 2¹⁶ = 65,536.
- **Doubling time.** Growing by a factor of 1,000 takes log₂ 1,000 = {dbl:.2f}, so 10 doublings.
''',
     replace=[('- **x<sup>0</sup> = 1** for any non-zero x.',
               f'''- **x<sup>0</sup> = 1** for any non-zero x.
- **Swapping base and exponent.** 2¹⁰ is {y:,.0f} but 10² is {bad}; powers are not interchangeable.
- **Missing brackets on fractional powers.** Typing 16^1/2 is read as 16¹ ÷ 2 = 8. Write 16^(1/2) or 16^0.5 to get the square root 4.
- **Negative bases with fractional exponents.** (−8)^(1/3) is −2 as a real cube root, but many calculators work through logarithms and return an error. Take the root of 8 and apply the sign yourself.''')],
     faq_add=[('Why is 0 to the power 0 usually taken as 1?',
               'Algebra, series and counting formulas work out consistently when 0⁰ = 1, and it matches the rule x⁰ = 1. In calculus it is treated as an indeterminate form when both parts approach zero, so limits are worked out case by case.'),
              ('How many doublings does it take to grow 1,000 times?',
               f'Solve 2ⁿ = 1,000 with logarithms: n = log 1,000 ÷ log 2 = {dbl:.2f}. So 10 doublings, since 2¹⁰ = 1,024 just passes 1,000.')],
     min_words=600)

# ---------------------------------------------------------------- Hemisphere
r = 5.0
Vh = 2 / 3 * math.pi * r ** 3
Ach, Abh, Ath = 2 * math.pi * r ** 2, math.pi * r ** 2, 3 * math.pi * r ** 2
assert abs(Vh - 261.80) < 1e-2 and abs(Ach - 157.08) < 1e-2 and abs(Ath - 235.62) < 1e-2
steel = Vh * 7.85
# hollow shell outer 5, inner 4.5
shell = 2 / 3 * math.pi * (5 ** 3 - 4.5 ** 3)
# partly filled bowl r = 10 cm
R = 10.0
Vfull = 2 / 3 * math.pi * R ** 3
prow = ''
for h in (2, 4, 5, 6, 8, 10):
    v = math.pi * h * h * (3 * R - h) / 3
    prow += f"| {h} cm | {v:,.1f} cm³ | {v / 1000:.3f} L | {v / Vfull * 100:.1f}% |\n"
half = 5 / 16
assert abs(math.pi * 25 * 25 / 3 / Vfull - half) < 1e-12
dia_err = 2 / 3 * math.pi * 10 ** 3
sph_err = 4 / 3 * math.pi * r ** 3
cyl = math.pi * r ** 3

edit('math/hemisphere', date=U,
     intro=("A hemisphere is half of a sphere cut through its centre, the shape of a bowl, a dome or a tank head. "
            "This hemisphere volume calculator finds the volume, curved surface area, flat base area and total surface area from the radius or diameter.\n\n"
            "Students use it for mensuration exercises, while fabricators, potters, cooks and tank designers use it to size domes, bowls, moulds and vessel ends, or to work back from a volume to the radius."),
     phrase='hemisphere volume calculator',
     body_add=f'''## How much a part-filled bowl holds

Liquid in a hemispherical bowl forms a spherical cap of depth h, with volume πh²(3r {M} h) ÷ 3. For a bowl with a 10 cm inner radius (full capacity {Vfull:,.1f} cm³):

| Fill depth | Volume | Litres | Share of full |
|---|---|---|---|
{prow}
Filling to half the depth gives only {half * 100:.2f}% of the capacity, because most of the volume sits in the wide upper part.

## Mass of a solid or hollow hemisphere

Multiply the volume by the material density. A solid steel hemisphere with the default 5 cm radius holds {Vh:.2f} cm³, and at 7.85 g/cm³ it weighs **{steel:,.0f} g**. A hollow dome with a 5 cm outer and 4.5 cm inner radius has a shell volume of ⅔π(5³ {M} 4.5³) = {shell:.2f} cm³, so it weighs {shell * 7.85:.0f} g, about {shell / Vh * 100:.0f}% of the solid piece.

## Comparing with related solids

A hemisphere holds two thirds of a cylinder with the same radius and height r: for r = 5 cm the cylinder holds {cyl:.2f} cm³ against {Vh:.2f} cm³. A cone of the same size holds one third, {cyl / 3:.2f} cm³. Use the [sphere calculator](/math/sphere/) for a full ball and the [spherical tank volume calculator](/engineering/spherical-tank-volume/) for a sphere filled to a level.

## Common mistakes

- **Using the diameter as the radius.** Entering 10 cm for a 10 cm wide bowl gives {dia_err:,.1f} cm³ instead of {Vh:.1f} cm³, eight times too much.
- **Using the sphere formula.** (4/3)πr³ is the whole ball; for r = 5 cm it gives {sph_err:.1f} cm³, twice the hemisphere.
- **Painting the base.** A dome or roof needs only the curved area, {Ach:.2f} cm² here, not the total {Ath:.2f} cm².
- **Outer size for capacity.** Measure the inside radius of a bowl or vessel; the outer radius includes the wall and overstates what it holds.
- **Unit slips.** 1,000 cm³ is one litre, so {Vh:.1f} cm³ is {Vh / 1000:.3f} L, not 261.8 L.
''',
     faq_add=[('How much does a hemispherical bowl hold when filled to half its depth?',
               f'Exactly 5/16 of its full capacity, or {half * 100:.2f}%. The cap volume πh²(3r {M} h) ÷ 3 with h = r ÷ 2 is 5πr³ ÷ 24, against ⅔πr³ when full.'),
              ('How does a hemisphere compare with a cylinder of the same radius and height?',
               f'The hemisphere holds two thirds of the cylinder. With r = 5 cm the cylinder of height 5 cm holds {cyl:.2f} cm³ and the hemisphere {Vh:.2f} cm³.')],
     min_words=600)

# ---------------------------------------------------------------- Capsule
r, a_ = 3.0, 10.0
Vcyl = math.pi * r * r * a_
Vends = 4 / 3 * math.pi * r ** 3
Vc = Vcyl + Vends
Sc = 2 * math.pi * r * (2 * r + a_)
assert abs(Vc - 395.84) < 1e-2 and abs(Sc - 301.59) < 1e-2 and a_ + 2 * r == 16
share = Vends / Vc
# head share table r = 0.5 m
rr = 0.5
hrow = ''
for aa in (0, 0.5, 1, 2, 4, 8):
    vv = math.pi * rr * rr * aa + 4 / 3 * math.pi * rr ** 3
    hrow += f"| {aa:g} m | {aa + 2 * rr:g} m | {vv * 1000:,.0f} L | {4 / 3 * math.pi * rr ** 3 / vv * 100:.1f}% |\n"
# tank example: radius 0.6 m, overall 4 m
tr, tL = 0.6, 4.0
ta = tL - 2 * tr
tV = math.pi * tr * tr * ta + 4 / 3 * math.pi * tr ** 3
# overall length entered as a
V_wrong = math.pi * r * r * 16 + Vends
# end discs added to area
S_wrong = Sc + 2 * math.pi * r * r
# target volume 500 cm3
a_need = (500 - Vends) / (math.pi * r * r)
assert a_need > 0

edit('math/capsule', date=U,
     intro=("A capsule is a cylinder closed by a hemisphere at each end, like a medicine capsule, a gas bullet tank or a pressure vessel with hemispherical heads. "
            "This capsule volume calculator returns the volume, surface area and overall length from the radius and the straight cylinder length.\n\n"
            "Engineers use it to size vessels and storage tanks, packaging and product designers use it for pill and pod shapes, and students use it for composite solid problems."),
     phrase='capsule volume calculator',
     body_add=f'''## How much of the volume sits in the ends

For the default capsule the two hemispherical ends hold {Vends:.2f} cm³ of the {Vc:.2f} cm³ total, which is **{share * 100:.1f}%**. The longer the straight section, the smaller that share. The table keeps the radius at 0.5 m and varies the cylinder length, as on a tank:

| Cylinder length a | Overall length | Volume | Share in the ends |
|---|---|---|---|
{hrow}
## Sizing a tank with hemispherical heads

A horizontal tank 4 m long overall with a 0.6 m radius has a straight shell of 4 {M} 2 × 0.6 = {ta:.1f} m. Its volume is π × 0.6² × {ta:.1f} + ⁴⁄₃ × π × 0.6³ = **{tV:.3f} m³**, or {tV * 1000:,.0f} litres of water capacity. Liquefied gas tanks are filled only to about 80% of that to leave room for expansion, which here is roughly {tV * 800:,.0f} litres.

To reach a target volume, rearrange for the straight length: a = (V {M} ⁴⁄₃πr³) ÷ πr². A 500 cm³ capsule with a 3 cm radius needs a = (500 {M} {Vends:.2f}) ÷ {math.pi * r * r:.2f} = **{a_need:.2f} cm**.

## Common mistakes

- **Entering the overall length as the cylinder length.** Typing 16 cm for a in the default case counts the ends twice and gives {V_wrong:.1f} cm³ instead of {Vc:.1f} cm³.
- **Using the diameter as the radius.** Every term grows by four or eight times; a 6 cm wide capsule has r = 3 cm.
- **Adding the flat end circles to the area.** The cylinder's end discs are hidden inside the joints. Adding them gives {S_wrong:.1f} cm² instead of {Sc:.1f} cm².
- **Treating dished heads as hemispheres.** Torispherical and ellipsoidal heads are much shallower and hold less, so this formula overstates such a tank.
- **Ignoring wall thickness.** Capacity comes from the inside radius and inside length; outside dimensions overstate it.
''',
     faq_add=[('What fraction of a capsule volume is in the rounded ends?',
               f'Divide (4/3)πr³ by the total. For r = 3 cm and a = 10 cm the ends hold {Vends:.2f} of {Vc:.2f} cm³, which is {share * 100:.1f}%. With no straight section the capsule is a sphere and the ends hold everything.'),
              ('How do I find the cylinder length for a required capsule volume?',
               f'Use a = (V {M} (4/3)πr³) ÷ (πr²). For 500 cm³ and a 3 cm radius, a = {a_need:.2f} cm and the overall length is {a_need + 6:.2f} cm.')],
     min_words=600)

if __name__ == '__main__':
    from inplace import DONE
    print('done', DONE)

# ======================================================================= SECTION _expand_c2.py
"""Expand (2026-12-03), section c2: math/box-volume, math/sphere, math/arc-length, math/trapezoid-area,
math/ratio, math/fraction-calculator.
Rewrites each intro as 2 short paragraphs, adds practice notes, computed reference tables, Common mistakes and FAQs.
Every number is computed here from each page's default inputs and equations. Run once on the original files."""
import sys, os, math
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-03'
MINUS = chr(0x2212)


def c(x, d=0):
    return f"{x:,.{d}f}"


# ---------------------------------------------------------------- Box volume
l, w, h = 60.0, 40.0, 30.0
V = l * w * h
S = 2 * (l * w + l * h + w * h)
dg = math.sqrt(l * l + w * w + h * h)
assert V == 72000 and S == 10800 and abs(dg - 78.102) < 1e-3
base_d = math.hypot(l, w)
# 5 mm corrugated walls: inside dimensions are 1 cm smaller each way
li, wi, hi = l - 1, w - 1, h - 1
Vi = li * wi * hi
loss = (1 - Vi / V) * 100
# Euro pallet 120 x 80 cm, load height limit 150 cm above the deck
per_layer = (120 // 60) * (80 // 40)
layers = int(150 // 30)
nbox = per_layer * layers
load_m3 = nbox * V / 1e6
assert (per_layer, layers, nbox) == (4, 5, 20)
vw5, vw6 = V / 5000, V / 6000
# board for one regular slotted carton (flaps of half the width top and bottom): blank = (2l + 2w) x (h + w)
blank = (2 * l + 2 * w) * (h + w) / 1e4
rows = ''
for (a, b, cc) in ((30, 20, 15), (40, 30, 30), (60, 40, 30), (60, 40, 40), (80, 60, 50)):
    v = a * b * cc
    rows += f"| {a} × {b} × {cc} | {v / 1000:,.1f} L | {math.sqrt(a*a + b*b + cc*cc):.1f} cm | {2 * (a*b + a*cc + b*cc) / 1e4:.3f} m² | {v / 5000:.1f} kg |\n"

edit('math/box-volume', date=U,
     intro=("A box, or rectangular prism, holds length × width × height of space, and its six faces and longest internal diagonal follow from the same three measurements. "
            "This box volume calculator returns the volume, surface area and space diagonal in metric or imperial units.\n\n"
            "Packers, couriers, warehouse planners and students use it to check carton capacity, price parcels by volumetric weight and see whether a long item will fit."),
     phrase='box volume calculator',
     body_add=f'''## Inside versus outside size

The calculator gives the volume of whatever dimensions you type. A 60 × 40 × 30 cm carton measured outside with 5 mm board walls is only {li:.0f} × {wi:.0f} × {hi:.0f} cm inside, which holds {Vi / 1000:.2f} L instead of 72 L, a loss of {loss:.1f}%. Couriers price the outside size; what fits inside depends on the inside size.

## Sizes, diagonals and board area

| Box (cm) | Volume | Space diagonal | Surface area | Volumetric weight (÷ 5,000) |
|---|---|---|---|---|
{rows}
The surface area is the board needed for six flat faces. A regular slotted carton with full-overlap flaps uses more: for the default box the flat blank is about (2 × 60 + 2 × 40) × (30 + 40) cm = {blank:.2f} m² before the glue tab.

## Loading a pallet

A Euro pallet deck is 120 × 80 cm. Default boxes laid flat fit {per_layer} to a layer, and with a 150 cm load height you get {layers} layers, so **{nbox} boxes** holding {load_m3:.2f} m³ in total. Turning the boxes on their side changes the count, so try each orientation before booking space.

## Common mistakes

- **Dividing by 1,000 to get cubic metres.** 72,000 cm³ is 72 L but only {V / 1e6:.3f} m³; cubic centimetres go to cubic metres by dividing by 1,000,000.
- **Using the wrong courier divisor.** At ÷ 5,000 the default box is charged as {vw5:.1f} kg; a road carrier using ÷ 6,000 charges {vw6:.1f} kg. Check which one your quote uses.
- **Checking only the floor diagonal.** A 75 cm rod does not fit flat, because the base diagonal is {base_d:.2f} cm, but it fits tilted corner to corner, up to {dg:.2f} cm.
- **Rounding each side before multiplying.** Measuring 59.6 cm as 60 cm on all three sides adds about 2% to the volume, enough to reject a carton that is close to a size limit.
- **Treating surface area as the cardboard to buy.** Flaps, overlaps and the glue tab make the blank larger than the six faces, as shown above.
''',
     faq_add=[('How much space do the box walls take up?',
               f'Subtract twice the wall thickness from each outside dimension. With 5 mm board a 60 × 40 × 30 cm carton is {li:.0f} × {wi:.0f} × {hi:.0f} cm inside, which holds {Vi / 1000:.2f} L rather than 72 L.'),
              ('How many 60 × 40 × 30 cm boxes fit on a pallet?',
               f'On a 120 × 80 cm Euro pallet, {per_layer} boxes fit in each flat layer. With a 150 cm load height that is {layers} layers, or {nbox} boxes totalling {load_m3:.2f} m³.')],
     min_words=600)

# ---------------------------------------------------------------- Sphere
r = 6.0
Vs = 4 / 3 * math.pi * r ** 3
Ss = 4 * math.pi * r ** 2
assert abs(Vs - 904.779) < 1e-3 and abs(Ss - 452.389) < 1e-3
steel = Vs * 7.85 / 1000          # kg, density 7.85 g/cm3
V_dia = 4 / 3 * math.pi * 12 ** 3  # diameter typed as radius
C_tape = 69.0
r_tape = C_tape / (2 * math.pi)
V_tape = 4 / 3 * math.pi * r_tape ** 3
V_314 = 4 / 3 * 3.14 * r ** 3
srows = ''
for rr in (1, 2, 3, 6, 12, 24):
    v = 4 / 3 * math.pi * rr ** 3
    s = 4 * math.pi * rr ** 2
    srows += f"| {rr} cm | {c(v, 1)} cm³ | {c(s, 1)} cm² | {s / v:.3f} per cm |\n"
# spherical tank: 10 m diameter
Rt = 5.0
Vt = 4 / 3 * math.pi * Rt ** 3
St = 4 * math.pi * Rt ** 2
# cylinder with height = diameter holding the same volume
rc = (Vt / (2 * math.pi)) ** (1 / 3)
Sc = 2 * math.pi * rc ** 2 + 2 * math.pi * rc * (2 * rc)
extra = (Sc / St - 1) * 100

edit('math/sphere', date=U,
     intro=("A sphere is fixed by one length: its radius sets the diameter, the volume and the surface area. "
            "This sphere calculator works from the radius, diameter, volume or surface area and returns the other three.\n\n"
            "Students use it for solid geometry, while engineers and makers use it to size spherical tanks and floats, find the mass of balls and bearings, and estimate paint or plating for domes."),
     phrase='sphere calculator',
     body_add=f'''## Measuring a real sphere

Few round objects come with a known radius. Two practical ways to get one:

- **Tape round the widest part.** The circumference gives the radius directly, r = C ÷ 2π. A ball measuring {C_tape:.0f} cm round has r = {r_tape:.2f} cm and a volume of {c(V_tape, 0)} cm³.
- **Displacement.** Sink the object in a measuring jug and read the rise in volume, then type that volume to get the radius. This also works for slightly irregular shapes such as fruit.

Calipers across the diameter are best for small parts like bearing balls; take two readings at right angles and average them.

## Mass of a solid ball

Multiply the volume by the density. The default 6 cm radius ball in steel (7.85 g/cm³) weighs {Vs:.1f} × 7.85 = **{steel:.2f} kg**. The same size in aluminium (2.70 g/cm³) is {Vs * 2.70 / 1000:.2f} kg.

## Size and the area to volume ratio

| Radius | Volume | Surface area | Area ÷ volume |
|---|---|---|---|
{srows}
Area ÷ volume equals 3 ÷ r, so it halves every time the radius doubles. Small droplets dry and cool quickly for this reason, and large tanks lose little heat for what they hold.

## Why tanks are spherical

A spherical tank 10 m across holds {c(Vt, 1)} m³ with {c(St, 1)} m² of shell. A cylinder with height equal to its diameter holding the same volume needs {c(Sc, 1)} m², about {extra:.1f}% more steel. The sphere also spreads pressure evenly, which is why it is used for LPG and other pressurised gases.

## Common mistakes

- **Typing the diameter as the radius.** A 12 cm value in the radius box gives {c(V_dia, 1)} cm³, eight times the correct {Vs:.1f} cm³ for a 12 cm ball.
- **Using 3.14 for π.** The default volume becomes {V_314:.1f} cm³ instead of {Vs:.1f} cm³; the error is small here but grows with the radius cubed in large tanks.
- **Converting cubic units like lengths.** 904.8 cm³ is 0.9048 L or 0.000905 m³; dividing by 100 because 1 m = 100 cm gives the wrong answer by a factor of 10,000.
- **Measuring circumference off the widest line.** A tape that sits slightly off the equator reads short, and the volume error is about three times the percentage error in the tape reading.
- **Applying the full sphere formula to a dome.** A dome or part-filled tank is a cap or hemisphere; use the cap formula above or the [hemisphere calculator](/math/hemisphere/).
''',
     faq_add=[('How do I find the size of a ball from its circumference?',
               f'Divide the circumference by 2π to get the radius. A {C_tape:.0f} cm circumference gives r = {r_tape:.2f} cm, so the volume is about {c(V_tape, 0)} cm³ and the surface area {c(4 * math.pi * r_tape ** 2, 0)} cm².'),
              ('How heavy is a solid steel ball with a 6 cm radius?',
               f'Its volume is {Vs:.1f} cm³. At 7.85 g/cm³ for steel that is {steel * 1000:,.0f} g, or about {steel:.2f} kg.')],
     min_words=600)

# ---------------------------------------------------------------- Arc length
R, deg = 10.0, 60.0
th = math.radians(deg)
L = R * th
A = R * R * th / 2
ch = 2 * R * math.sin(th / 2)
assert abs(L - 10.472) < 1e-3 and abs(A - 52.360) < 1e-3 and abs(ch - 10.0) < 1e-9
seg = R * R / 2 * (th - math.sin(th))
sag = R * (1 - math.cos(th / 2))
L_bad = R * deg
# field measurement
c_f, s_f = 4.0, 0.5
r_f = (c_f ** 2 / 4 + s_f ** 2) / (2 * s_f)
th_f = 2 * math.asin(c_f / 2 / r_f)
L_f = r_f * th_f
assert abs(r_f - 4.25) < 1e-9
# major arc for 300 deg
L_major = R * math.radians(300)
erows = ''
for dd in (5, 10, 20, 30, 45, 60, 90):
    t = math.radians(dd)
    arc = R * t
    cho = 2 * R * math.sin(t / 2)
    erows += f"| {dd}° | {arc:.4f} | {cho:.4f} | {(arc - cho) / arc * 100:.3f}% | {R * (1 - math.cos(t / 2)):.4f} |\n"

edit('math/arc-length', date=U,
     intro=("An arc is a piece of a circle's edge, and a sector is the slice between two radii and that arc. "
            "This arc length calculator finds the arc, sector area and chord from the radius and central angle, or works backwards to the angle.\n\n"
            "Fabricators bending pipe and plate, surveyors setting out curves, designers drawing pie charts and students studying radians all use it to turn an angle into a length or area."),
     phrase='arc length calculator',
     body_add=f'''## Measuring a curve on site

When the centre cannot be reached, stretch a line across the curve as a chord and measure the rise from its middle to the arc, the sagitta. For a 4 m chord with a 0.5 m sagitta:

- r = (c² ÷ 4 + s²) ÷ 2s = (4 + 0.25) ÷ 1 = **{r_f:.2f} m**
- θ = 2 asin(c ÷ 2r) = {th_f:.4f} rad = {math.degrees(th_f):.2f}°
- Arc length = r θ = **{L_f:.3f} m**, the length of edging or handrail to cut

For the default 10 cm radius and 60° the sagitta is {sag:.3f} cm, so a 10 cm chord stands {sag:.2f} cm off the curve.

## How close is the chord to the arc?

| Angle | Arc (r = 10) | Chord | Chord shorter by | Sagitta |
|---|---|---|---|---|
{erows}
Below about 10° the chord is within 0.13% of the arc, which is why setting out a curve with short straight chords works well. Above 45° the gap grows quickly.

## Common mistakes

- **Putting degrees into L = r θ.** Using 60 instead of 1.0472 rad gives {L_bad:.0f} cm for an arc that is really {L:.2f} cm.
- **Using the diameter as r.** Arc length doubles and sector area quadruples. Measure from the centre to the edge.
- **Mixing up sector and segment.** The default sector is {A:.2f} cm², but the area between the chord and arc is only {seg:.2f} cm². A part-filled round channel or a window head is a segment.
- **Forgetting the major arc.** The arc on the far side of a 60° chord spans 300° and is {L_major:.2f} cm long. Enter 300° if that is the arc you need.
- **Cutting bent material to the outside radius.** For pipe or bar, use the radius to the centreline; the outer edge stretches and the inner edge compresses during bending.
''',
     faq_add=[('How accurate is it to measure a curve with short straight chords?',
               f'Very accurate for small angles. At 10° the chord is only {(math.radians(10) * R - 2 * R * math.sin(math.radians(5))) / (math.radians(10) * R) * 100:.3f}% shorter than the arc, but at 60° the default chord of 10 cm is {(L - ch) / L * 100:.2f}% shorter than the {L:.2f} cm arc.')],
     min_words=600)

# ---------------------------------------------------------------- Trapezoid
a, b, ht = 6.0, 10.0, 4.0
At = (a + b) / 2 * ht
assert At == 32
mid = (a + b) / 2
leg = math.sqrt(ht ** 2 + ((b - a) / 2) ** 2)
per = a + b + 2 * leg
rect = a * ht
tri = 2 * (0.5 * ((b - a) / 2) * ht)
assert rect + tri == At
A_leg = (a + b) / 2 * leg
# channel table: bottom 2 m, depth 1 m, side slope z horizontal : 1 vertical
crow = ''
for z in (0, 0.5, 1, 1.5, 2):
    B0, y = 2.0, 1.0
    T = B0 + 2 * z * y
    Ar = (B0 + z * y) * y
    P = B0 + 2 * y * math.sqrt(1 + z * z)
    crow += f"| {z:g} : 1 | {T:.1f} m | {Ar:.2f} m² | {P:.3f} m | {Ar / P:.3f} m |\n"
# surveyed plot by offsets (trapezoidal rule), 10 m spacing
off = [12.0, 15.5, 17.0, 16.0, 13.5]
area_plot = 10 / 2 * (off[0] + 2 * sum(off[1:-1]) + off[-1])
assert area_plot == 10 / 2 * (12 + 2 * 48.5 + 13.5)

edit('math/trapezoid-area', date=U,
     intro=("A trapezoid, called a trapezium outside North America, has exactly one pair of parallel sides, and its area is their average times the perpendicular height. "
            "This trapezoid area calculator returns the area or solves for a missing side or height.\n\n"
            "Surveyors, civil engineers, builders and students use it for irregular plots, ditch and canal cross sections, embankments, wall panels and roof faces."),
     phrase='trapezoid area calculator',
     body_add=f'''## Checking the default answer

Two ways to confirm the 32 m² for sides 6 m and 10 m with a 4 m height:

- **Midsegment.** The line halfway between the parallel sides is (6 + 10) ÷ 2 = {mid:.0f} m long, and area = midsegment × height = {mid:.0f} × 4 = 32 m².
- **Split it up.** A 6 × 4 rectangle ({rect:.0f} m²) plus two right triangles with 2 m bases and 4 m heights ({tri:.0f} m² together) gives 32 m².

If the shape is isosceles, each sloping side is √(4² + 2²) = {leg:.3f} m and the perimeter is {per:.3f} m.

## Channel and ditch sections

Drains and canals are dug with a flat bed and sloping sides. The table is for a 2 m bed and 1 m water depth with side slopes given as horizontal : vertical. The hydraulic radius (area ÷ wetted perimeter) is what flow formulas such as Manning's use.

| Side slope | Top width | Area | Wetted perimeter | Hydraulic radius |
|---|---|---|---|---|
{crow}
Flatter sides hold more water at the same depth but take more land and excavation.

## Plots measured by offsets

A surveyor walks a straight baseline and measures the distance to the boundary every 10 m: {', '.join(f'{x:g}' for x in off)} m. Each strip is a trapezoid, so the area is 10 ÷ 2 × ({off[0]:g} + 2 × ({' + '.join(f'{x:g}' for x in off[1:-1])}) + {off[-1]:g}) = **{area_plot:.0f} m²**.

## Common mistakes

- **Using the sloping side as the height.** With the 4.472 m leg instead of the 4 m height the area comes out as {A_leg:.2f} m², about {(A_leg / At - 1) * 100:.0f}% too big.
- **Leaving out the half.** (6 + 10) × 4 = 64 m² is the area of two trapezoids joined into a parallelogram.
- **Adding two sides that are not parallel.** Only the parallel pair is averaged; the sloping sides only matter for the perimeter.
- **Mixing feet and metres.** Enter all three lengths in the same unit, or pick the unit for each box so the calculator converts them.
- **Applying one trapezoid to a curved boundary.** Split the plot into strips of equal width as shown above; the narrower the strips, the closer the estimate.
''',
     faq_add=[('What is the midsegment of a trapezoid?',
               f'It is the line joining the midpoints of the two sloping sides. Its length is the average of the parallel sides, (6 + 10) ÷ 2 = {mid:.0f} m for the default shape, and the area is simply midsegment × height.'),
              ('How do I find the area if I know the sloping side but not the height?',
               f'For an isosceles trapezoid, h = √(leg² {MINUS} ((b {MINUS} a) ÷ 2)²). A {leg:.3f} m leg with parallel sides of 6 m and 10 m gives h = √({leg ** 2:.0f} {MINUS} 4) = 4 m, so the area is 32 m².')],
     min_words=600)

# ---------------------------------------------------------------- Ratio
ra, rb, rd = 3, 4, 20
rc = ra * rd / rb
assert rc == 15
d_rev = rb * rd / ra
rrows = ''
for p, q in ((1, 1), (1, 2), (1, 4), (2, 3), (3, 4), (3, 5), (16, 9)):
    g = math.gcd(p, q)
    rrows += f"| {p} : {q} | {p / q:.4f} | {q / p:.4f} | {p}/{p + q} = {p / (p + q) * 100:.1f}% | 1 : {q / p:.3f} |\n"
# part-to-whole squash 1:4 in 10 L
sq_conc = 10 * 1 / 5
# adding to both parts
add_r = (ra + 1) / (rb + 1)

edit('math/ratio', date=U,
     intro=("A ratio compares two quantities, and a proportion states that two ratios are equal, such as A : B = C : D. "
            "This ratio calculator solves that proportion when you know any three of the four values.\n\n"
            "Cooks scaling recipes, builders batching concrete, map readers, designers resizing images and students learning the rule of three use it to keep quantities in the same proportion."),
     phrase='ratio calculator',
     body_add=f'''## Checking the default answer

With A = 3, B = 4 and D = 20 the calculator returns C = 3 × 20 ÷ 4 = **{rc:.0f}**. Check it by simplifying: 15 : 20 divides by 5 to give 3 : 4, the same ratio. The cross products also match, 3 × 20 = 4 × 15 = 60.

## Ratio as a fraction, share and unit ratio

| Ratio A : B | A ÷ B | B ÷ A | A as a share of the total | Unit form |
|---|---|---|---|---|
{rrows}
The share column matters whenever a ratio describes a mixture: in a 1 : 4 mix the first part is one fifth of the total, not one quarter.

## Where proportions turn up

- **Mixing and dilution.** Cordial at 1 : 4 in a 10 L jug needs {sq_conc:.0f} L of concentrate and {10 - sq_conc:.0f} L of water. For lab solutions use the [dilution calculator](/chemistry/dilution/).
- **Gears and pulleys.** A 20-tooth gear driving a 60-tooth gear is 1 : 3, so the output turns at one third of the speed; see the [gear ratio calculator](/engineering/gear-ratio/).
- **Best buy.** Comparing 400 g for 3.20 with 750 g for 5.70 is a proportion problem; the [unit price calculator](/everyday-life/unit-price/) does it directly.
- **Screens and photos.** Resizing while keeping 16 : 9 or 3 : 2 is covered by the [aspect ratio calculator](/other/aspect-ratio/).

## Common mistakes

- **Swapping the order on one side.** Writing 3 : 4 = 20 : D instead of 3 : 4 = C : 20 gives D = {d_rev:.2f}, a different question. Keep the same quantity first on both sides.
- **Treating part to part as part to whole.** 1 : 4 means 1 part in 5, or 20%, not 25%.
- **Adding the same amount to both parts.** 3 : 4 is 0.75, but 4 : 5 is {add_r:.2f}; ratios scale by multiplying, never by adding.
- **Using direct proportion for inverse problems.** More workers or a higher speed means less time, so the product stays constant rather than the quotient.
- **Mixing units.** A 1 : 3 cement to sand mix by volume is not 1 : 3 by weight, because the materials have different densities.
''',
     faq_add=[('What is the difference between a part to part and a part to whole ratio?',
               f'Part to part compares two pieces with each other, such as 3 : 4. Part to whole compares one piece with the total, so the same mix is 3 : 7 and 4 : 7, or {3 / 7 * 100:.1f}% and {4 / 7 * 100:.1f}%.'),
              ('How do I write a ratio in the form 1 : n?',
               f'Divide both parts by the first one. 3 : 4 becomes 1 : {4 / 3:.3f}, and 16 : 9 becomes 1 : {9 / 16:.4f}. This form makes ratios easy to compare.')],
     min_words=600)

# ---------------------------------------------------------------- Fraction calculator
f1, f2 = F(3, 4), F(5, 6)
s_, d_, p_, q_ = f1 + f2, f1 - f2, f1 * f2, f1 / f2
assert (s_, d_, p_, q_) == (F(19, 12), F(-1, 12), F(5, 8), F(9, 10))
lcd = math.lcm(4, 6)
wrong_add = F(3 + 5, 4 + 6)
wrong_div = F(4, 3) * f2
mixed_wrong = F(1 * 2) + F(1, 2) * F(1, 2)    # 1 1/2 x 2 1/2 done part by part
mixed_right = F(3, 2) * F(5, 2)
assert wrong_add == F(4, 5) and wrong_div == F(10, 9) and mixed_right == F(15, 4) and mixed_wrong == F(9, 4)
inch = ''
for n_, d0 in ((1, 16), (1, 8), (3, 16), (1, 4), (5, 16), (3, 8), (1, 2), (5, 8), (3, 4), (7, 8)):
    inch += f"| {n_}/{d0} in | {n_ / d0:.4f} | {n_ / d0 * 25.4:.4f} mm |\n"
# board example 3/4 in plus 5/16 in
tot = F(3, 4) + F(5, 16)
# three fractions
three = F(1, 2) + F(1, 3) + F(1, 4)
assert three == F(13, 12)

edit('math/fraction-calculator', date=U,
     intro=("Adding, subtracting, multiplying and dividing fractions needs common denominators, reciprocals and a final simplification. "
            "This fraction calculator takes two fractions and returns all four results at once, each in lowest terms and as a decimal.\n\n"
            "Students use it to check homework, and cooks, carpenters and machinists use it for recipe amounts and inch measurements such as 3/4 in plus 5/16 in."),
     phrase='fraction calculator',
     body_add=f'''## Lowest common denominator in practice

For 3/4 and 5/6 the lowest common denominator is the least common multiple of 4 and 6, which is {lcd}. Rewriting gives 9/12 and 10/12, so the sum is 19/12 straight away. Multiplying the denominators (24) also works but leaves 38/24 to simplify. For large denominators the [GCF and LCM calculator](/math/gcf-lcm/) finds the LCD.

## Inch fractions in the workshop

Imperial rules and drill sets are marked in halves, quarters, eighths and sixteenths. A 3/4 in board on a 5/16 in shim stands {tot.numerator}/{tot.denominator} in = {float(tot):.4f} in = {float(tot) * 25.4:.2f} mm tall. Enter 3, 4, 5 and 16 to check.

| Fraction | Decimal inch | Millimetres |
|---|---|---|
{inch}
## Common mistakes

- **Adding tops and bottoms.** 3/4 + 5/6 is not (3 + 5)/(4 + 6) = 4/5. The correct sum, 19/12, is more than 1, as two fractions near 1 must be.
- **Flipping the wrong fraction when dividing.** Only the second fraction is inverted. 4/3 × 5/6 = 10/9 is wrong; 3/4 × 6/5 = 9/10 is right.
- **Multiplying mixed numbers part by part.** 1 1/2 × 2 1/2 is not 1 × 2 + 1/2 × 1/2 = 2 1/4. Convert to 3/2 × 5/2 = 15/4 = 3 3/4 first.
- **Losing the minus sign.** 3/4 {MINUS} 5/6 is {MINUS}1/12, a small negative number, because 5/6 is the larger fraction.
- **Stopping before lowest terms.** 15/24 and 5/8 are the same value, but most answer keys and drawings expect 5/8.
''',
     faq_add=[('How do I add three or more fractions?',
               f'Add two at a time, or put them all over one common denominator. For 1/2 + 1/3 + 1/4 the LCD is 12, giving 6/12 + 4/12 + 3/12 = 13/12, or 1 1/12. With this calculator, add the first two, then enter that result with the third fraction.'),
              ('Why does dividing by a fraction give a bigger number?',
               'Dividing asks how many of the second fraction fit into the first. Since 5/6 is less than 1, it fits into 3/4 almost once, 9/10 of a time, and dividing by 1/2 doubles a number because two halves fit into every whole.')],
     min_words=600)

print('done')

# ======================================================================= SECTION _expand_c3.py
"""Expand (2026-12-03), section c3: math/percentage-change, math/percent-error, math/cone, math/logarithm,
math/circle-three-points, math/quadratic-equation.
Rewrites each intro as 2 short paragraphs, adds computed tables, practice notes, Common mistakes and FAQs.
Every number is computed here from each page's default inputs and equations. Run once on the original files."""
import sys, os, math, statistics as st
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-03'
MINUS = chr(0x2212)


def sg(x, d=2):
    """signed number with a real minus sign"""
    s = f"{x:+,.{d}f}"
    return s.replace('-', MINUS)


def neg(x, d=2):
    return f"{x:,.{d}f}".replace('-', MINUS)


# ---------------------------------------------------------------- Percentage change
a0, b0 = 80, 92
pc = (b0 - a0) / a0
assert abs(pc - 0.15) < 1e-12
back = (a0 - b0) / b0
wrong_base = (b0 - a0) / b0
chain_rows = ''
for p1, p2 in ((10, -10), (20, 20), (50, -50), (-20, 25), (15, -13.04), (5, 5)):
    tot = (1 + p1 / 100) * (1 + p2 / 100) - 1
    chain_rows += f"| {sg(p1, 2 if p1 % 1 else 0)}% | {sg(p2, 2 if p2 % 1 else 0)}% | {sg(p1 + p2, 2 if (p1 + p2) % 1 else 0)}% | {sg(tot * 100)}% |\n".replace('| +0% |', '| 0% |')
# sales month example
months = [('January', 1250), ('February', 1180), ('March', 1416), ('April', 1487)]
mrows = ''
for i in range(1, len(months)):
    p, v0 = months[i - 1]
    m, v1 = months[i]
    mrows += f"| {p} to {m} | {v0:,} | {v1:,} | {v1 - v0:+,} | {sg((v1 - v0) / v0 * 100)}% |\n".replace('-', MINUS) if v1 < v0 else f"| {p} to {m} | {v0:,} | {v1:,} | +{v1 - v0:,} | {sg((v1 - v0) / v0 * 100)}% |\n"
q1 = (months[3][1] - months[0][1]) / months[0][1]
avg_m = sum((months[i][1] - months[i - 1][1]) / months[i - 1][1] for i in range(1, 4)) / 3
# negative base example: loss from -40 to -10
neg_naive = (-10 - (-40)) / (-40)
neg_abs = (-10 - (-40)) / abs(-40)
# two years +50%, -50%
two = 1.5 * 0.5 - 1
assert abs(two + 0.25) < 1e-12

edit('math/percentage-change', date=U,
     intro=("Percentage change measures how far a value has moved relative to where it started, as a rise or a fall in percent. "
            "This percentage change calculator gives the change and the difference from an original and a new value, or finds the new value from a percentage.\n\n"
            "Shoppers, analysts, students and managers use it to compare prices, salaries, sales, test scores and readings over time on a fair, size-independent basis."),
     phrase='percentage change calculator',
     body_add=f'''## Worked example with the default values

The calculator opens with an original value of 80 and a new value of 92:

- Difference d = 92 {MINUS} 80 = **12**
- Percentage change = 12 ÷ 80 × 100 = **15%** (an increase)
- Working backwards, 80 × (1 + 0.15) = 92, which is how the calculator finds a new value when you enter a percentage instead.

## Successive changes multiply, they do not add

Two changes in a row combine as (1 + p₁) × (1 + p₂) {MINUS} 1. Simply adding the two percentages is close only when both are small.

| First change | Second change | Naive sum | Actual total |
|---|---|---|---|
{chain_rows}
The +15% then {MINUS}13.04% row is the default example reversed: the fall from 92 back to 80 cancels the rise exactly.

## Tracking month-on-month figures

A shop records unit sales for four months. Each row is measured against the month before it:

| Period | Start | End | Difference | Change |
|---|---|---|---|---|
{mrows}
Over the whole quarter, January to April is ({months[3][1]:,} {MINUS} {months[0][1]:,}) ÷ {months[0][1]:,} = **{q1 * 100:.2f}%**. The average of the three monthly changes is {avg_m * 100:.2f}%, which is not the same thing, because each month uses a different base.

## Common mistakes

- **Dividing by the new value.** (92 {MINUS} 80) ÷ 92 = {wrong_base * 100:.2f}%, not 15%. The divisor is always the starting value.
- **Calling a move in a rate a percentage.** A loan rate going from 4% to 5% is a rise of 1 percentage point, but a 25% increase in the rate. State which one you mean.
- **Undoing a change with the same percentage.** After +50% and then {MINUS}50%, a value ends {abs(two) * 100:.0f}% below where it started, not back at the start.
- **Using a negative starting value as the base.** A loss shrinking from {MINUS}40 to {MINUS}10 gives {neg(neg_naive * 100, 0)}% with the plain formula even though the result improved. Divide by the absolute value of the start ({sg(neg_abs * 100, 0)}%) and say so, or report the difference instead.
- **Starting from zero.** Any change from 0 is an infinite percentage. Quote the new value or the absolute difference.
''',
     faq_add=[('How do I calculate percentage change when the original value is negative?',
               f'Divide the difference by the absolute value of the original: from {MINUS}40 to {MINUS}10 is 30 ÷ 40 = +75%, an improvement. The plain formula gives {MINUS}75%, which reads as a fall, so always say which convention you used.'),
              ('What is the total change after two percentage changes in a row?',
               f'Multiply the growth factors: a 20% rise followed by another 20% rise is 1.2 × 1.2 = 1.44, a total of +44%, not +40%. A 10% rise then a 10% fall gives 1.1 × 0.9 = 0.99, a net {MINUS}1%.')],
     min_words=600)

# ---------------------------------------------------------------- Percent error
m, t = 9.6, 9.81
diff = m - t
pe = abs(diff) / abs(t)
assert abs(pe * 100 - 2.14) < 0.005 and abs(diff + 0.21) < 1e-9
pe_wrong = abs(diff) / m
trials = [9.62, 9.75, 9.71, 9.88, 9.69]
tm = st.mean(trials)
ts = st.stdev(trials)
pe_mean = abs(tm - t) / t
indiv = [abs(x - t) / t * 100 for x in trials]
# gauge calibration 0 to 10 bar, accuracy 0.5% of span
span = 10.0
cal = [(0.0, 0.03), (2.5, 2.55), (5.0, 5.04), (7.5, 7.46), (10.0, 9.97)]
crow = ''
for ref, found in cal:
    e = found - ref
    of_span = e / span * 100
    of_read = (f"{sg(e / ref * 100)}%" if ref else 'undefined')
    ok = 'pass' if abs(of_span) <= 0.5 + 1e-9 else 'fail'
    crow += f"| {ref:.1f} | {found:.2f} | {sg(e)} | {of_read} | {sg(of_span)}% | {ok} |\n"

edit('math/percent-error', date=U,
     intro=("Percent error tells you how far a measured value lies from the true or accepted value, as a share of that true value. "
            "This percent error calculator gives the signed absolute error and the percent error; in instrumentation it is the core of [calibration error calculation](https://www.instrumentationblog.in/calibration-error-calculation/).\n\n"
            "Students use it to grade lab results, and technicians use it to judge [instrument accuracy and error](https://www.instrumentationblog.in/instrument-accuracy-and-error/) during calibration checks."),
     phrase='percent error calculator',
     body_add=f'''## Percent error from several trials

A single reading can be lucky or unlucky. Five pendulum runs gave g = {', '.join(f'{x:.2f}' for x in trials)} m/s².

- Mean = **{tm:.3f} m/s²**, sample standard deviation = {ts:.3f} m/s²
- Percent error of the mean = |{tm:.3f} {MINUS} 9.81| ÷ 9.81 × 100 = **{pe_mean * 100:.2f}%**
- The individual trials range from {min(indiv):.2f}% to {max(indiv):.2f}% error, so quoting only the best trial would overstate the accuracy.

Report the percent error of the mean together with the spread from the [standard deviation calculator](/statistics/standard-deviation/): a small percent error with a large spread means the agreement may be partly luck.

## Calibration check: percent of reading or percent of span

A 0 to 10 bar pressure transmitter rated at ±0.5% of span is checked at five points against a reference gauge. The allowed error is ±0.05 bar at every point.

| Reference (bar) | As found (bar) | Error (bar) | % of reading | % of span | Result |
|---|---|---|---|---|---|
{crow}
At 2.5 bar the error is {0.05 / 2.5 * 100:.0f}% of reading, which looks poor, yet the instrument passes because its specification is written against span. At zero the percent-of-reading figure does not exist at all.

## Common mistakes

- **Dividing by the measured value.** 0.21 ÷ 9.6 gives {pe_wrong * 100:.2f}% instead of {pe * 100:.2f}%. The accepted value is always the denominator.
- **Dropping the sign of the error too early.** The percent error is positive by definition, but the signed error ({neg(diff)} m/s² here) shows the result was low, which points to drag or a timing bias.
- **Comparing a percent-of-reading result with a percent-of-span specification.** Convert one to the other before deciding pass or fail, as the table above shows.
- **Rounding before dividing.** Rounding 9.6 and 9.81 to 10 and 10 gives 0% error; keep full precision until the final step.
- **Using percent error when the true value is near zero.** A zero offset of 0.03 bar has no meaningful percent error; quote the absolute error or a percentage of span.
''',
     faq_add=[('Should I divide by the measured value or the true value?',
               f'By the true (accepted) value. For 9.6 against 9.81 that gives {pe * 100:.2f}%; dividing by the measurement gives {pe_wrong * 100:.2f}%, a different number that no lab marking scheme expects.'),
              ('How do I find percent error when I have several trials?',
               f'Average the trials first, then compare the mean with the accepted value. Five trials averaging {tm:.3f} m/s² give a percent error of {pe_mean * 100:.2f}% against 9.81 m/s². Quote the standard deviation alongside it.')],
     min_words=600)

# ---------------------------------------------------------------- Cone
r, h = 3.0, 4.0
s = math.hypot(r, h)
V = math.pi * r * r * h / 3
Lat = math.pi * r * s
T = Lat + math.pi * r * r
assert s == 5 and abs(V - 37.699) < 1e-3 and abs(Lat - 47.124) < 1e-3 and abs(T - 75.398) < 1e-3
half = math.degrees(math.atan(r / h))
apex = 2 * half
Vd = math.pi * (2 * r) ** 2 * h / 3      # diameter used as radius
Vs = math.pi * r * r * s / 3            # slant height used as height
frow = ''
for f in (0.25, 0.5, 0.75, 0.9):
    frow += f"| {f * 100:.0f}% | {f ** 3 * 100:.1f}% | {V * f ** 3:.2f} cm³ |\n"
# stockpile 2 m high at various angles of repose
hp = 2.0
prow = ''
for ang, mat, dens in ((30, 'Dry sand', 1.6), (34, 'Crushed stone', 1.6), (37, 'Gravel', 1.7), (40, 'Coarse aggregate', 1.55)):
    rp = hp / math.tan(math.radians(ang))
    vp = math.pi * rp * rp * hp / 3
    prow += f"| {mat} | {ang}° | {rp:.2f} m | {vp:.2f} m³ | {vp * dens:.1f} t |\n"
# hopper example
Rh, Hh = 1.5, 2.0
Vh = math.pi * Rh * Rh * Hh / 3

edit('math/cone', date=U,
     intro=("A right circular cone holds exactly one third of the cylinder that shares its base and height. "
            "This cone calculator finds the slant height, volume, side area and total surface area from the base radius and height, and can work backwards from a known volume.\n\n"
            "Students use it for solid geometry, while engineers, builders and plant staff use it for hoppers, funnels, tank bottoms and heaps of sand or gravel."),
     phrase='cone calculator',
     body_add=f'''## Apex angle

The default cone (r = 3 cm, h = 4 cm) has a half-angle of atan(3 ÷ 4) = **{half:.2f}°**, so the full apex angle is **{apex:.2f}°**. Hopper designers quote the half-angle measured from the vertical, because it decides whether powder slides out or arches over the outlet.

## Partly filled cone (point down)

When a cone stands on its point and is filled to a fraction of its height, the liquid forms a smaller similar cone, so the volume scales with the cube of the depth ratio:

| Depth filled | Share of full volume | Volume in the default cone |
|---|---|---|
{frow}
Half the depth holds only one eighth of the volume. A conical hopper with a 1.5 m radius and 2 m depth holds {Vh:.3f} m³ when full, but just {Vh / 8:.3f} m³ when the level gauge shows 1 m. For a tank with a cone below a cylinder, see the [cone bottom tank volume calculator](/engineering/cone-bottom-tank-volume/).

## Stockpiles and the angle of repose

A free-standing pile settles at its angle of repose, so for a pile height h the base radius is h ÷ tan(angle). For a 2 m high pile:

| Material | Angle of repose | Base radius | Volume | Approximate mass |
|---|---|---|---|---|
{prow}
Masses use typical loose bulk densities between 1.55 and 1.7 t/m³; check the supplier's figure for real orders, or use the [gravel calculator](/construction/gravel/) for a spread layer.

## Common mistakes

- **Entering the diameter as the radius.** A 6 cm wide cone entered as r = 6 gives {Vd:.1f} cm³, four times the true {V:.1f} cm³.
- **Using the slant height as the height.** With h = 5 instead of 4 the volume becomes {Vs:.1f} cm³. Measure height square to the base.
- **Forgetting the one third.** πr²h alone is the cylinder, {3 * V:.1f} cm³ for the default cone.
- **Using the total surface area for an open funnel or cup.** These have no base, so only the lateral area ({Lat:.1f} cm² here) needs material.
- **Treating a truncated hopper as a full cone.** If the outlet is not a point, use the [frustum volume calculator](/math/frustum-volume/).
''',
     faq_add=[('What fraction of a cone is full at half its depth?',
               'One eighth, or 12.5%, when the cone stands point down. Volume grows with the cube of the depth, so at 75% of the depth it holds 42.2% and at 90% it holds 72.9%.'),
              ('How do I find the apex angle of a cone?',
               f'The half-angle is atan(r ÷ h) and the apex angle is twice that. For r = 3 and h = 4 the half-angle is {half:.2f}° and the apex angle {apex:.2f}°.')],
     min_words=600)

# ---------------------------------------------------------------- Logarithm
b, x = 10, 1000
y = math.log(x) / math.log(b)
assert abs(y - 3) < 1e-12
l1000, l10 = math.log(1000), math.log(10)
l45 = math.log10(4500)
drow = ''
for ratio in (0.5, 2, 4, 10, 100, 1000):
    drow += f"| {ratio:g} | {neg(10 * math.log10(ratio))} dB | {neg(20 * math.log10(ratio))} dB |\n"
ph_rows = ''
for hconc in (1e-2, 3.2e-4, 1e-7, 2.5e-9):
    ex = math.floor(math.log10(hconc)); mant = hconc / 10 ** ex
    ph_rows += f"| {mant:.1f} × 10<sup>{MINUS}{-ex}</sup> mol/L | {-math.log10(hconc):.2f} |\n"
yrs = math.log(2) / math.log(1.07)

edit('math/logarithm', date=U,
     intro=("A logarithm answers the question of what power a base must be raised to in order to reach a number. "
            "This logarithm calculator works in any base, including the common log (base 10), the natural log (base e) and the binary log (base 2), and also returns antilogs.\n\n"
            "Students, engineers and scientists use it for pH, decibels, earthquake magnitudes, doubling times and solving exponential equations."),
     phrase='logarithm calculator',
     body_add=f'''## Worked example with the default values

The calculator opens with base 10 and number 1000. It uses the change of base rule:

- ln 1000 = {l1000:.6f}
- ln 10 = {l10:.6f}
- log₁₀ 1000 = {l1000:.6f} ÷ {l10:.6f} = **{y:.0f}**

Check: 10³ = 1000. For a number that is not a neat power, split it into a power of ten and a mantissa: log₁₀ 4500 = log₁₀ 1000 + log₁₀ 4.5 = 3 + {math.log10(4.5):.4f} = **{l45:.4f}**.

## Logarithms in signal and power measurement

Engineers express ratios in decibels: 10 log₁₀ for power ratios and 20 log₁₀ for voltage or pressure ratios, because power goes with the square of the amplitude.

| Ratio | As a power ratio | As a voltage ratio |
|---|---|---|
{drow}
Halving the power is about {MINUS}3 dB, a figure that appears on every filter cut-off. The [decibel calculator](/physics/decibel/) does these conversions with reference levels.

## pH from hydrogen ion concentration

pH = {MINUS}log₁₀[H⁺], so each tenfold change in concentration moves pH by one unit:

| [H⁺] | pH |
|---|---|
{ph_rows}
For buffers and weak acids, use the [pH calculator](/chemistry/ph/).
''',
     replace=[('''## Common mistakes

- log(a + b) is **not** log a + log b. The rule is log(a × b) = log a + log b.
- Logs of zero and negative numbers are undefined for real numbers.
- “log” means base 10 on most calculators but base e in many programming languages.
''', f'''## Common mistakes

- **Splitting the log of a sum.** log(a + b) is not log a + log b. The rule is log(a × b) = log a + log b, so log 2 + log 50 = log 100 = 2.
- **Taking the log of zero or a negative number.** Neither has a real logarithm; check for a sign error before the log step.
- **Mixing up the default base.** "log" means base 10 on most handheld calculators, but log() in Python, Excel's LN and most programming languages means base e. Excel's LOG with one argument is base 10.
- **Using 10 log₁₀ for a voltage ratio.** Doubling a voltage is 20 log₁₀ 2 = {20 * math.log10(2):.2f} dB, not {10 * math.log10(2):.2f} dB.
- **Dividing the logs the wrong way round.** log_b x = ln x ÷ ln b. Swapping them gives ln 10 ÷ ln 1000 = {l10 / l1000:.4f}, the reciprocal of the right answer.
''')],
     faq_add=[('Why is the logarithm of a number between 0 and 1 negative?',
               f'Because the base must be raised to a negative power to make a fraction: 10 to the power {MINUS}2 is 0.01, so log₁₀ 0.01 = {MINUS}2. Any number below 1 has a negative log in a base greater than 1.'),
              ('How do I convert between ln and log₁₀?',
               f'ln x = {l10:.6f} × log₁₀ x, and log₁₀ x = 0.434294 × ln x. For 1000, ln 1000 = {l10:.6f} × 3 = {l1000:.6f}.')],
     min_words=600)

# ---------------------------------------------------------------- Circle through 3 points
x1, y1, x2, y2, x3, y3 = 1, 1, 2, 4, 5, 3
Dd = 2 * (x1 * (y2 - y3) + x2 * (y3 - y1) + x3 * (y1 - y2))
s1, s2, s3 = x1 ** 2 + y1 ** 2, x2 ** 2 + y2 ** 2, x3 ** 2 + y3 ** 2
hc = (s1 * (y2 - y3) + s2 * (y3 - y1) + s3 * (y1 - y2)) / Dd
kc = (s1 * (x3 - x2) + s2 * (x1 - x3) + s3 * (x2 - x1)) / Dd
rc = math.hypot(x1 - hc, y1 - kc)
assert (Dd, hc, kc) == (-20, 3, 2) and abs(rc - 2.236068) < 1e-6


def circ(p, q, w):
    (a1, b1), (a2, b2), (a3, b3) = p, q, w
    d = 2 * (a1 * (b2 - b3) + a2 * (b3 - b1) + a3 * (b1 - b2))
    t1, t2, t3 = a1 * a1 + b1 * b1, a2 * a2 + b2 * b2, a3 * a3 + b3 * b3
    hh = (t1 * (b2 - b3) + t2 * (b3 - b1) + t3 * (b1 - b2)) / d
    kk = (t1 * (a3 - a2) + t2 * (a1 - a3) + t3 * (a2 - a1)) / d
    return hh, kk, math.hypot(a1 - hh, b1 - kk)


# sensitivity: true radius 100 mm, three points symmetric about the top spanning angle A, middle point read 0.1 mm high
R = 100.0
srow = ''
for A in (10, 30, 60, 120, 180):
    th = math.radians(A / 2)
    p1 = (-R * math.sin(th), R * math.cos(th))
    p3 = (R * math.sin(th), R * math.cos(th))
    p2 = (0.0, R + 0.1)
    _, _, rr = circ(p1, p2, p3)
    sag = R - R * math.cos(th)
    srow += f"| {A}° | {2 * R * math.sin(th):.1f} mm | {sag:.2f} mm | {rr:.2f} mm | {sg((rr - R) / R * 100)}% |\n"
# fourth point check
p4 = (5, 1)
dist4 = math.hypot(p4[0] - hc, p4[1] - kc)
p5 = (4, 4)
dist5 = math.hypot(p5[0] - hc, p5[1] - kc)
# swapped coordinates mistake
hs, ks, rs = circ((1, 1), (4, 2), (3, 5))

edit('math/circle-three-points', date=U,
     intro=("Any three points that are not on one straight line lie on exactly one circle, the circumcircle of their triangle. "
            "This circle through 3 points calculator finds the centre (h, k), the radius, the standard and general equations, the circumference and the area.\n\n"
            "Machinists, surveyors and students use it to fit an arc to three measured points, find the radius of a bend or curve, and check coordinate geometry homework."),
     phrase='circle through 3 points calculator',
     body_add=f'''## How point spacing affects the radius

Three points bunched together leave the radius poorly defined. The table takes a true arc of radius 100 mm, places three points symmetrically over the stated arc angle, and reads the middle point just 0.1 mm too high, a typical caliper or ruler error.

| Arc angle covered | Chord | Sagitta | Fitted radius | Radius error |
|---|---|---|---|---|
{srow}
Over a 10° arc the 0.1 mm slip changes the radius by about a fifth; over a half circle it barely matters. Spread the points as widely as the part allows.

## Checking a fourth point

Once the centre is known, any other point lies on the same circle only if its distance from the centre equals r. For the default circle, centre (3, 2) and r = {rc:.6f}:

- (5, 1) is √[(5 {MINUS} 3)² + (1 {MINUS} 2)²] = {dist4:.6f} from the centre, so it **is** on the circle.
- (4, 4) is {dist5:.6f} from the centre, so it is **not** on the circle.

In the general form, a point on the circle makes x² + y² {MINUS} 6x {MINUS} 4y + 8 equal to zero: for (5, 1), 25 + 1 {MINUS} 30 {MINUS} 4 + 8 = 0.

## Common mistakes

- **Entering nearly collinear points.** When d is close to zero the centre flies off to a huge distance and small rounding errors swing the result. A d of {neg(Dd, 0)} for the default points is comfortably clear of zero.
- **Swapping x and y for one point.** Typing (4, 2) and (3, 5) instead of (2, 4) and (5, 3) gives a centre of ({hs:.3f}, {ks:.3f}) and r = {rs:.3f}, a different circle.
- **Mixing units between points.** All six coordinates must be in the same unit; one reading in inches among millimetres ruins the fit.
- **Misreading the sign of F in the general form.** F = h² + k² {MINUS} r² = 9 + 4 {MINUS} 5 = 8 here; it is negative only when the origin lies inside the circle.
- **Taking points from one end of an arc.** As the table shows, points spanning only a few degrees give a radius that can be badly wrong.
''',
     faq_add=[('How do I check whether a fourth point lies on the same circle?',
               f'Measure its distance from the centre and compare it with r. For the default circle with centre (3, 2) and r = {rc:.6f}, the point (5, 1) is exactly {dist4:.6f} away, so it lies on the circle, while (4, 4) is {dist5:.6f} away and does not.'),
              ('How far apart should three measured points be?',
               'As far apart as the arc allows. Over a 10 degree arc a 0.1 mm error on the middle point of a 100 mm radius shifts the fitted radius by about a fifth; over 120 degrees or more the same error changes it by about 0.1% or less.')],
     min_words=600)

# ---------------------------------------------------------------- Quadratic equation
qa, qb, qc = 2, -7, 3
D = qb * qb - 4 * qa * qc
r1 = (-qb + math.sqrt(D)) / (2 * qa)
r2 = (-qb - math.sqrt(D)) / (2 * qa)
assert (D, r1, r2) == (25, 3, 0.5)
# projectile: thrown up at 12 m/s from 1.5 m, g = 9.81
A_, B_, C_ = -9.81 / 2, 12.0, 1.5
Dp = B_ * B_ - 4 * A_ * C_
t_land = (-B_ - math.sqrt(Dp)) / (2 * A_)
t_neg = (-B_ + math.sqrt(Dp)) / (2 * A_)
t_top = -B_ / (2 * A_)
h_top = C_ - B_ * B_ / (4 * A_)
# cancellation
ca, cb, cc = 1.0, -1e8, 1.0
big = (-cb + math.sqrt(cb * cb - 4 * ca * cc)) / (2 * ca)
small_naive = (-cb - math.sqrt(cb * cb - 4 * ca * cc)) / (2 * ca)
small_good = cc / (ca * big)
# reference table
rows = ''
for (ea, eb, ec) in ((1, -5, 6), (1, 2, 1), (1, 0, -2), (3, 4, -4), (1, 2, 5), (1, -3, -10)):
    dd = eb * eb - 4 * ea * ec
    eq = f"{'' if ea == 1 else ea}x² {'+' if eb >= 0 else MINUS} {'' if abs(eb) == 1 else abs(eb)}x {'+' if ec >= 0 else MINUS} {abs(ec)} = 0".replace(' + 0x', '')
    if dd > 0:
        u, v = (-eb + math.sqrt(dd)) / (2 * ea), (-eb - math.sqrt(dd)) / (2 * ea)
        roots = f"{neg(u, 4).rstrip('0').rstrip('.')} and {neg(v, 4).rstrip('0').rstrip('.')}"
    elif dd == 0:
        roots = f"{neg(-eb / (2 * ea), 4).rstrip('0').rstrip('.')} (repeated)"
    else:
        re_, im = -eb / (2 * ea), math.sqrt(-dd) / (2 * ea)
        roots = f"{neg(re_, 4).rstrip('0').rstrip('.')} ± {im:g}i"
    rows += f"| {eq} | {neg(dd, 0)} | {roots} |\n"
wrong_b = ((7 + math.sqrt(25)) / 4, (7 - math.sqrt(25)) / 4)  # not used directly
bad_b_r1 = (-7 + math.sqrt(25)) / 4
bad_b_r2 = (-7 - math.sqrt(25)) / 4
half_div = 7 + 5 / 4

edit('math/quadratic-equation', date=U,
     intro=("A quadratic equation has the form ax² + bx + c = 0, and the quadratic formula gives its two roots. "
            "This quadratic equation calculator returns both roots and the discriminant, which shows whether the roots are real and different, repeated or complex.\n\n"
            "Students use it to check algebra homework, and engineers and scientists use it for projectile times, areas, break-even points and any model with a squared term."),
     phrase='quadratic equation calculator',
     body_add=f'''## Reference table of solved quadratics

| Equation | Discriminant | Roots |
|---|---|---|
{rows}
## Projectile example

A ball is thrown upward at 12 m/s from a hand 1.5 m above the ground. With g = 9.81 m/s² its height is h = {MINUS}4.905t² + 12t + 1.5. Setting h = 0 gives a = {MINUS}4.905, b = 12, c = 1.5:

- Discriminant = 12² {MINUS} 4 × ({MINUS}4.905) × 1.5 = **{Dp:.3f}**
- Roots: t = **{t_land:.3f} s** and t = {neg(t_neg, 3)} s
- The negative root is before the throw, so the ball lands after {t_land:.3f} s.
- The vertex gives the top of the flight: t = 12 ÷ 9.81 = {t_top:.3f} s at a height of **{h_top:.3f} m**.

The [projectile motion calculator](/physics/projectile-motion/) handles angled launches.

## When the formula loses precision

If b² is much larger than 4ac, the {MINUS}b and √D terms nearly cancel for one root and a computer loses most of its digits. For x² {MINUS} 100,000,000x + 1 = 0 in double precision the textbook formula gives the small root as {small_naive:.4g}, while the true value is {small_good:.4g}. The cure is to compute the larger root first and then use x₂ = c ÷ (a × x₁), which follows from the product of the roots.

## Common mistakes

- **Dropping the sign of b.** For 2x² {MINUS} 7x + 3, b is {MINUS}7. Entering b = 7 gives roots {neg(bad_b_r1)} and {neg(bad_b_r2, 1)}, the mirror images of the correct 0.5 and 3.
- **Squaring a negative b on a calculator without brackets.** Typing {MINUS}7² gives {MINUS}49; you need ({MINUS}7)² = 49.
- **Dividing only the square root by 2a.** 7 + 5 ÷ 4 = {half_div:.2f}, not 3. The whole numerator, {MINUS}b ± √D, is divided by 2a.
- **Not moving every term to one side first.** 2x² {MINUS} 7x = {MINUS}3 must become 2x² {MINUS} 7x + 3 = 0 before reading off c = 3.
- **Entering a = 0.** The equation is then linear, bx + c = 0, and the quadratic formula divides by zero.
''',
     faq_add=[('How do I solve a quadratic that is not set equal to zero?',
               f'Move every term to one side first. For 2x² = 7x {MINUS} 3, subtract 7x and add 3 to get 2x² {MINUS} 7x + 3 = 0, so a = 2, b = {MINUS}7 and c = 3, giving x = 3 and x = 0.5.'),
              ('Why can the quadratic formula give an inaccurate small root?',
               'When b² is much larger than 4ac, subtracting two almost equal numbers wipes out significant digits. Calculate the larger root with the formula and the smaller one from x₂ = c ÷ (a × x₁).')],
     min_words=600)

print('done')

# ======================================================================= SECTION _expand_c4.py
"""Expand (2026-12-03), section c4: math/cylinder-volume, math/triangle-area, math/pythagorean-theorem,
math/cubic-equation, math/sss-triangle, math/matrix-determinant.
Rewrites each intro as 2 short paragraphs, adds default worked examples, practice notes, computed tables,
Common mistakes and FAQs. Every number is computed here. Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
import numpy as np
U = '2026-12-03'
M = chr(0x2212)


def c(x, d=0):
    return f"{x:,.{d}f}"


SUP = str.maketrans('-0123456789', chr(0x207B) + '\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079')


def sci(x, d=4):
    m, e = f"{x:.{d}e}".split('e')
    return (m.replace('-', chr(0x2212))) + ' × 10' + str(int(e)).translate(SUP)


def neg(x, d):
    s = f"{x:.{d}f}"
    return s.replace('-', M)


# ---------------------------------------------------------------- Cylinder volume
r, h = 10.0, 30.0
V = math.pi * r * r * h          # cm3
S = 2 * math.pi * r * (r + h)    # cm2
assert abs(V / 1000 - 9.4248) < 1e-4 and abs(S - 2513.27) < 0.01
base = math.pi * r * r
side = 2 * math.pi * r * h
ends = 2 * base
# 2x radius and 2x height
V2r = math.pi * (2 * r) ** 2 * h
V2h = math.pi * r * r * 2 * h
# diameter entered as radius
Vbad = math.pi * (2 * r) ** 2 * h
# litres per cm of depth table
lrow = ''
for D in (30, 50, 60, 80, 100, 120, 150, 200, 250):
    lpcm = math.pi * (D / 2) ** 2 / 1000
    lrow += f"| {D} cm | {lpcm:.3f} L | {lpcm * 100:,.1f} L |\n"
# circumference method
circ = 377.0
d_from_c = circ / math.pi
# 1200 mm tank depth 85 cm
D_t = 120
dep = 85
lt = math.pi * (D_t / 2) ** 2 * dep / 1000
assert abs(lt - 961.33) < 0.01
wall = 0.5  # cm wall thickness
V_in = math.pi * (r - wall) ** 2 * (h - wall) / 1000

edit('math/cylinder-volume', date=U,
     intro=("A cylinder holds the area of its circular base multiplied by its height, so doubling the radius gives four times the volume. "
            "This cylinder volume calculator returns the volume and total surface area from the radius and height, or solves either dimension backwards.\n\n"
            "Plant operators, plumbers, brewers and students use it to size round tanks, drums, pipes and moulds and to convert dip readings into litres or gallons."),
     phrase='cylinder volume calculator',
     body_add=f'''## Worked example: the default cylinder

With the default radius of 10 cm and height of 30 cm:

- Base area = π × 10² = {base:.2f} cm²
- Volume = {base:.2f} × 30 = **{c(V, 1)} cm³**, which is **{V / 1000:.4f} litres**
- Curved side = 2π × 10 × 30 = {side:.2f} cm² and the two ends = 2 × {base:.2f} = {ends:.2f} cm²
- Total surface area = **{c(S, 2)} cm²**

## Litres per centimetre of depth

For an upright round tank, each centimetre of liquid holds π × (D ÷ 2)² ÷ 1,000 litres. Multiply by the dip reading to get the contents.

| Inside diameter | Litres per cm | Litres per metre |
|---|---|---|
{lrow}
A {D_t} cm tank dipped at {dep} cm holds {D_t // 2}² × π × {dep} ÷ 1,000 = **{lt:.1f} L**.

## Measuring a real tank or drum

- **Use the inside diameter.** A tape round the outside of a tank gives the circumference; {circ:.0f} cm divided by π is {d_from_c:.1f} cm outside diameter. Subtract twice the wall thickness before calculating capacity.
- **Allow for wall and base thickness on small vessels.** A 10 cm × 30 cm container with 5 mm walls and a 5 mm base holds π × 9.5² × 29.5 = {V_in:.3f} L inside, not 9.425 L.
- **Check the working volume.** Tanks are rarely filled to the brim. Overflow pipes and freeboard usually leave the top 5% to 10% empty.
- **Lying tanks are different.** A cylinder on its side does not fill linearly with depth; use the [horizontal tank volume calculator](/engineering/horizontal-tank-volume/) for dip readings on it.

## Common mistakes

- **Entering the diameter as the radius.** Typing 20 cm for the default cylinder gives {Vbad / 1000:.2f} L, four times the true {V / 1000:.3f} L.
- **Mixing units between fields.** A radius in metres and a height in centimetres is fine only when each field shows its own unit. Typing both numbers into cm fields when one was measured in metres is off by a factor of 100.
- **Using the total surface area for a tank lining.** An open tank has one end, so the area to coat is 2πrh + πr² = {side + base:.2f} cm² for the default size, not {S:.2f} cm².
- **Forgetting that volume grows with the square of the radius.** Doubling the radius takes the default cylinder from {V / 1000:.2f} L to {V2r / 1000:.2f} L, while doubling the height only takes it to {V2h / 1000:.2f} L.
- **Confusing US and imperial gallons.** 1 US gallon is 3.785 L but 1 UK gallon is 4.546 L, so the same tank reads about 20% more in US gallons.
''',
     faq_add=[('How much more does a cylinder hold if I double the radius?',
               f'Four times as much, because the volume depends on r². The default 10 cm by 30 cm cylinder holds {V / 1000:.2f} L; with a 20 cm radius and the same height it holds {V2r / 1000:.2f} L.'),
              ('How many litres does each centimetre of depth add in a round tank?',
               'Each centimetre adds π × r² ÷ 1,000 litres with r in cm. A tank 120 cm across gains 11.31 L per cm, so a dip of 85 cm means about 961 L.')],
     min_words=600)

# ---------------------------------------------------------------- Triangle area
b, h = 12.0, 8.0
A = b * h / 2
assert A == 48
# area in m2
A_m2 = A / 10000
# gable end table: span 8 m, pitch angles
span = 8.0
grow = ''
for ang in (15, 22.5, 30, 35, 40, 45):
    hh = span / 2 * math.tan(math.radians(ang))
    grow += f"| {ang:g}° | {hh:.3f} m | {span * hh / 2:.2f} m² |\n"
g30h = 4 * math.tan(math.radians(30))
g30A = span * g30h / 2
# slanted side mistake: isosceles base 12, height 8, slant side 10
sl = math.hypot(6, 8)
assert sl == 10
A_bad = b * sl / 2
# obtuse: base 5, apex offset beyond base, height 4
# shear: same base and height
# sail: right triangle 3.2 m by 2.4 m
sail = 3.2 * 2.4 / 2

edit('math/triangle-area', date=U,
     intro=("Any triangle covers exactly half the area of the rectangle drawn around its base and height. "
            "This triangle area calculator finds the area from the base and perpendicular height, or works backwards to the base or height when the area is known.\n\n"
            "Students use it for geometry homework, while builders, surveyors, sailmakers and gardeners use it for gable walls, plots, sails and beds with sloping edges."),
     phrase='triangle area calculator',
     body_add=f'''## Worked example: the default triangle

The default base is 12 cm and the perpendicular height is 8 cm:

- Area = ½ × 12 × 8 = **{A:.0f} cm²**
- In square metres: {A:.0f} ÷ 10,000 = {A_m2:.4f} m²
- Backwards: with an area of 48 cm² and a base of 12 cm, the height is 2 × 48 ÷ 12 = 8 cm

If the triangle is isosceles, each sloping side is √(6² + 8²) = {sl:.0f} cm. That 10 cm is not the height.

## Gable end areas

The triangular wall under a pitched roof is a common real case. For a span of 8 m, the ridge height is 4 × tan(pitch) and the area is ½ × 8 × height.

| Roof pitch | Ridge height above wall plate | Gable area |
|---|---|---|
{grow}
At a 30° pitch the gable is {g30h:.3f} m high and needs {g30A:.2f} m² of cladding, before allowing for laps and offcuts. The [roof pitch calculator](/construction/roof-pitch/) converts between angles and rise per run.

## Measuring a triangle in the field

- **Use a square or a string line for the height.** Measure from the base to the opposite corner at 90°, not along a sloping edge.
- **For an obtuse triangle, extend the base.** The height of a triangle with a corner hanging past the base falls outside it; stretch a line along the base and measure square to it.
- **When a right angle is hard to set out, measure all three sides.** The [SSS triangle calculator](/math/sss-triangle/) gives the area from Heron's formula without any height.
- **Split awkward plots.** Any straight-sided area can be divided into triangles by diagonals; add up the triangles for the total.

## Common mistakes

- **Using a sloping side as the height.** For the default isosceles triangle, ½ × 12 × {sl:.0f} = {A_bad:.0f} cm², which overstates the true 48 cm² by {(A_bad / A - 1) * 100:.0f}%.
- **Dropping the half.** 12 × 8 = 96 cm² is the area of the surrounding rectangle, twice the triangle.
- **Converting area units like lengths.** 1 m² is 10,000 cm², not 100 cm², so 48 cm² is 0.0048 m².
- **Pairing a height with the wrong side.** Each height belongs to one base. Using the height to one side with the length of another gives a wrong answer unless the triangle is equilateral.
- **Expecting a different area for a leaning triangle.** Sliding the top corner sideways keeps the base and height, so the area stays the same even though the triangle looks larger.
''',
     faq_add=[('Why do triangles with the same base and height have the same area?',
               'Moving the top corner parallel to the base keeps its height above the base unchanged, so ½ × base × height does not change. A 12 cm base with an 8 cm height always gives 48 cm², whether the triangle is right, acute or leaning.'),
              ('How do I find the area of a gable wall?',
               f'Multiply half the span by the ridge height above the wall plate. An 8 m span with a 30° roof pitch has a ridge {g30h:.2f} m high and a gable area of {g30A:.2f} m².')],
     min_words=600)

# ---------------------------------------------------------------- Pythagorean theorem
a, bb = 3.0, 4.0
cc = math.hypot(a, bb)
assert cc == 5
# ladder 4:1 rule table
lrow = ''
for L in (3, 4, 5, 6, 7, 9):
    foot = L / math.sqrt(17)
    up = 4 * foot
    lrow += f"| {L} m | {foot:.2f} m | {up:.2f} m |\n"
ang41 = math.degrees(math.atan(4))
# box diagonal 3D
bx, by, bz = 60, 40, 30
bd = math.sqrt(bx * bx + by * by + bz * bz)
# mistake: adding sides
# mistake: rounding sqrt
# room diagonal check
rx, ry = 4.8, 3.6
rd = math.hypot(rx, ry)
assert abs(rd - 6.0) < 1e-12

edit('math/pythagorean-theorem', date=U,
     intro=("In a right-angled triangle the square on the hypotenuse equals the sum of the squares on the two shorter sides, a² + b² = c². "
            "This Pythagorean theorem calculator finds the hypotenuse from the two legs, or a missing leg from the hypotenuse and the other leg.\n\n"
            "Carpenters, surveyors, electricians and students use it to square corners, size ladders, braces and cable runs, and measure straight-line distances."),
     phrase='Pythagorean theorem calculator',
     body_add=f'''## Worked example: the default 3-4-5 triangle

With side a = 3 cm and side b = 4 cm:

- a² + b² = 9 + 16 = 25
- c = √25 = **{cc:.0f} cm**
- Backwards: with c = 5 and b = 4, a = √(25 − 16) = √9 = 3 cm

## Ladder placement by the 4 to 1 rule

Ladder safety guidance asks for one unit out at the foot for every four units up, an angle of {ang41:.1f}° to the ground. The ladder is the hypotenuse, so the foot distance is L ÷ √17 and the height reached is 4 × L ÷ √17.

| Ladder length | Foot from wall | Height reached |
|---|---|---|
{lrow}
The height reached is the point where the ladder touches the wall. To step off at a landing, the ladder should extend about 1 m above it.

## Diagonals in three dimensions

Apply the theorem twice for a box. A carton {bx} × {by} × {bz} cm has a floor diagonal of √({bx}² + {by}²) = {math.hypot(bx, by):.2f} cm and a space diagonal of √({bx}² + {by}² + {bz}²) = **{bd:.2f} cm**, the longest rod that fits inside it.

## Checking a room for square

Measure the two walls from the same corner and the diagonal between their ends. A room {rx} m by {ry} m should have a diagonal of exactly {rd:.1f} m. A diagonal longer than that means the corner is wider than 90°; shorter means it is tighter.

## Common mistakes

- **Adding the sides instead of their squares.** 3 + 4 = 7 is not the hypotenuse. Only the squares add: 9 + 16 = 25, then take the root.
- **Putting the longest side in a leg field.** When solving for a leg, c must be the longest side. Entering c = 4 and b = 5 asks for √(16 − 25), which has no real answer.
- **Using it on a triangle without a right angle.** For any other triangle, use the [law of cosines calculator](/math/law-of-cosines/), which reduces to a² + b² = c² when the angle is 90°.
- **Rounding the square before the root.** Rounding 42.25 to 42 in the ladder example gives 6.48 m instead of 6.5 m. Keep full precision until the last step.
- **Mixing units.** A 2 m leg and a 150 cm leg must be in the same unit before squaring, or each field must carry its own unit.
''',
     faq_add=[('How do I find the diagonal of a box?',
               f'Use d = √(l² + w² + h²). A box {bx} cm long, {by} cm wide and {bz} cm high has a space diagonal of {bd:.2f} cm.'),
              ('How far from the wall should a ladder stand?',
               f'About a quarter of the height it reaches, which puts it at {ang41:.1f}° to the ground. A 6 m ladder then stands {6 / math.sqrt(17):.2f} m out and reaches {24 / math.sqrt(17):.2f} m up the wall.')],
     min_words=600)

# ---------------------------------------------------------------- Cubic equation
ca, cb, cc_, cd = 1, -6, 11, -6
p = (3 * ca * cc_ - cb ** 2) / (3 * ca ** 2)
q = (2 * cb ** 3 - 9 * ca * cb * cc_ + 27 * ca ** 2 * cd) / (27 * ca ** 3)
Dc = (q / 2) ** 2 + (p / 3) ** 3
Dl = 18 * ca * cb * cc_ * cd - 4 * cb ** 3 * cd + cb ** 2 * cc_ ** 2 - 4 * ca * cc_ ** 3 - 27 * ca ** 2 * cd ** 2
assert p == -1 and q == 0 and Dl == 4 and abs(Dc + 0.037037) < 1e-6
# box from 30 x 20 sheet, volume 1000 cm3: x(30-2x)(20-2x) = 1000 -> 4x^3 - 100x^2 + 600x - 1000 = 0
br = sorted(np.roots([4, -100, 600, -1000]).real)
assert abs(br[1] - 5) < 1e-9 and abs(br[2] - (10 + 5 * math.sqrt(2))) < 1e-9
b0 = br[0]
assert abs(b0 * (30 - 2 * b0) * (20 - 2 * b0) - 1000) < 1e-6
# van der Waals CO2 at 300 K and 5 MPa
R = 8.314462618
T, P = 300.0, 5e6
va, vb = 0.3640, 4.267e-5
vr = np.roots([P, -(P * vb + R * T), va, -va * vb])
vreal = [x.real for x in vr if abs(x.imag) < 1e-12]
assert len(vreal) == 1
Vm = vreal[0]
Vid = R * T / P
Z = P * Vm / (R * T)
# coefficients of vdW cubic (divide by P)
k2 = -(P * vb + R * T) / P
k1 = va / P
k0 = -va * vb / P

edit('math/cubic-equation', date=U,
     intro=("A cubic equation ax³ + bx² + cx + d = 0 always has three roots, either all real or one real root plus a complex conjugate pair. "
            "This cubic equation calculator finds all three from the four coefficients and shows the discriminant that decides which case applies.\n\n"
            "Students check algebra homework with it, and engineers and chemists use it for equations of state, box and tank sizing, beam deflection and rate problems."),
     phrase='cubic equation calculator',
     body_add=f'''## Practical example: a box from a flat sheet

Squares of side x are cut from the corners of a 30 cm × 20 cm sheet and the sides folded up. For a volume of 1,000 cm³, x(30 − 2x)(20 − 2x) = 1,000, which expands to

<p class="formula">4x³ − 100x² + 600x − 1,000 = 0</p>

Enter a = 4, b = {M}100, c = 600, d = {M}1000. The roots are **{br[2]:.4f}**, **{br[1]:.4f}** and **{b0:.4f}** cm. The first is impossible because 2x would be wider than the 20 cm side, so two box shapes work: 5 cm deep (20 × 10 cm base) or {b0:.3f} cm deep ({30 - 2 * b0:.3f} × {20 - 2 * b0:.3f} cm base).

## Engineering example: van der Waals gas volume

The van der Waals equation for one mole, (P + a ÷ V²)(V − b) = RT, rearranges to a cubic in the molar volume V:

<p class="formula">PV³ − (Pb + RT)V² + aV − ab = 0</p>

For carbon dioxide (a = 0.3640 Pa·m⁶/mol², b = 4.267 × 10⁻⁵ m³/mol) at 300 K and 5 MPa, dividing through by P gives the calculator inputs 1, {sci(k2)}, {sci(k1)} and {sci(k0)} in SI units. There is one real root, V = **{Vm * 1e3:.4f} L/mol** ({sci(Vm)} m³/mol), against {Vid * 1e3:.4f} L/mol for an ideal gas. The compressibility factor is Z = PV ÷ RT = **{Z:.3f}**, so the real gas takes up about {(1 - Z) * 100:.0f}% less volume than the ideal gas law predicts.

When an equation of state gives three real roots, the largest is the vapour volume, the smallest the liquid volume, and the middle one has no physical meaning.

## Common mistakes

- **Skipping a missing term.** For x³ − 2x − 5 = 0 the x² term is absent, so b = 0 must be entered. Leaving the old value in that field solves a different equation.
- **Losing a sign when moving terms.** Write the whole equation as ... = 0 first. x³ = 6x² − 11x + 6 becomes x³ − 6x² + 11x − 6 = 0, which is the default.
- **Reading x₂ and x₃ as real roots when the imaginary part is not zero.** If the last result is not 0, x₂ and x₃ are the real part of a complex pair and do not solve the equation on their own.
- **Accepting every real root in a physical problem.** Check each root against the limits of the problem, as with the 17.07 cm cut in the box example above.
- **Expecting exact repeated roots.** For x³ − 3x + 2 = 0 the double root 1 can show as 0.999999 and 1.000001 because of rounding; treat values that close as equal.
''',
     faq_add=[('Which root of a cubic should I use in a physical problem?',
               'Keep only roots that are real and inside the limits of the problem, such as a positive length smaller than the material available. In equations of state with three real roots, the largest root is the vapour volume and the smallest the liquid volume.'),
              ('How do I solve a cubic with no constant term?',
               'If d = 0, x is a common factor: ax³ + bx² + cx = x(ax² + bx + c). One root is 0 and the other two come from the quadratic, which you can also solve with the quadratic equation calculator.')],
     min_words=600)

# ---------------------------------------------------------------- SSS triangle
sa, sb, sc = 7.0, 8.0, 9.0


def heron(a, b, c):
    s = (a + b + c) / 2
    return math.sqrt(s * (s - a) * (s - b) * (s - c))


def angC(a, b, c):
    return math.degrees(math.acos((a * a + b * b - c * c) / (2 * a * b)))


K = heron(sa, sb, sc)
assert abs(K - 26.8328) < 1e-4 and abs(angC(sa, sb, sc) - 73.40) < 0.01
# survey: quadrilateral plot split by diagonal 62 m
t1 = heron(40, 55, 62)
t2 = heron(62, 48, 35)
tot = t1 + t2
# sensitivity: +0.1 cm on c
dC = angC(sa, sb, sc + 0.1) - angC(sa, sb, sc)
dK = heron(sa, sb, sc + 0.1) - K
# flat triangle sensitivity table: sides 10, 10, c
frow = ''
for cc in (10, 14, 17, 19, 19.8):
    C0 = angC(10, 10, cc)
    C1 = angC(10, 10, cc + 0.1)
    A0 = heron(10, 10, cc)
    A1 = heron(10, 10, cc + 0.1)
    frow += f"| 10, 10, {cc:g} | {C0:.2f}° | {C1 - C0:+.2f}° | {A0:.2f} | {(A1 - A0) / A0 * 100:+.2f}% |\n"
frow = frow.replace('+', '+').replace('-', M)
# right-angle check mistake: 7,8,9 largest angle opposite 9
edit('math/sss-triangle', date=U,
     intro=("Three side lengths fix a triangle completely: the law of cosines gives each angle and Heron's formula gives the area. "
            "This SSS triangle calculator solves the whole triangle from three sides, including the angles, area, perimeter, heights, medians, inradius and circumradius.\n\n"
            "Surveyors, builders and students use it when sides can be taped but angles are hard to measure, such as plots, roof trusses and set-out triangles."),
     phrase='SSS triangle calculator',
     body_add=f'''## Field example: area of a four-sided plot

A plot with sides of 40 m, 55 m, 48 m and 35 m has a measured diagonal of 62 m that splits it into two triangles:

- Triangle 1, sides 40, 55 and 62 m: area **{t1:,.1f} m²**
- Triangle 2, sides 62, 48 and 35 m: area **{t2:,.1f} m²**
- Plot area = {tot:,.1f} m², which is {tot / 10000:.4f} ha or {tot / 4046.8564:.3f} acres

Four sides alone do not fix a quadrilateral, because it can flex like a hinged frame. Taping one diagonal makes it rigid and solvable.

## How measurement errors affect the answer

Angles from three sides are reliable for well-shaped triangles but become sensitive as the triangle flattens. The table adds 0.1 to the third side of a 10, 10, c triangle and shows the change.

| Sides | Angle C | Change in C | Area | Change in area |
|---|---|---|---|---|
{frow}
For the default 7, 8, 9 cm triangle, measuring c as 9.1 cm instead of 9 cm moves angle C by {dC:.2f}° and the area by {dK:.3f} cm². On site, keep triangles close to equilateral where you can and avoid angles under about 20°.

## Common mistakes

- **Matching angles to the wrong sides.** Angle A is opposite side a. In the default triangle the largest angle, {angC(sa, sb, sc):.2f}°, is opposite the longest side of 9 cm.
- **Mixing units across sides.** All three sides must be in the same unit, or each field must show its own unit. One side in metres among two in centimetres gives a triangle that cannot exist.
- **Using sides that break the triangle inequality.** 3, 4 and 7 make a flat line with zero area, not a triangle. Recheck the measurements before trusting any output.
- **Rounding angles before checking the sum.** 48.19° + 58.41° + 73.40° = 180.00°. If rounded angles add to 179.99° or 180.01°, that is rounding, not an error.
- **Confusing a median with a height.** The median runs to the middle of a side; the height meets it at 90°. They match only in an isosceles triangle on its base.
''',
     faq_add=[('How do I find the area of a four-sided plot from its sides?',
               f'Measure one diagonal as well and treat the plot as two triangles, each solved from three sides. For sides 40, 55, 48 and 35 m with a 62 m diagonal, the areas are {t1:,.1f} m² and {t2:,.1f} m², a total of {tot:,.1f} m².'),
              ('How accurate are angles worked out from measured sides?',
               f'For a well-shaped triangle the error is small: lengthening side c of the default 7, 8, 9 triangle by 0.1 cm changes angle C by {dC:.2f}°. For very flat triangles the same 0.1 error can change the largest angle by several degrees.')],
     min_words=600)

# ---------------------------------------------------------------- Matrix determinant
Am = np.array([[2, 1, 1], [1, 3, 2], [1, 0, 0]], dtype=float)
dA = np.linalg.det(Am)
assert abs(dA + 1) < 1e-9
inv = np.linalg.inv(Am)
assert np.allclose(inv, [[0, 0, 1], [-2, 1, 3], [3, -1, -5]])
# mesh analysis
Rm = np.array([[15, -5, 0], [-5, 20, -10], [0, -10, 25]], dtype=float)
Vv = np.array([10, 0, -5], dtype=float)
dR = round(np.linalg.det(Rm))
assert dR == 15 * (500 - 100) + 5 * (-125)
Icur = np.linalg.solve(Rm, Vv)
dets = []
for k in range(3):
    Mk = Rm.copy(); Mk[:, k] = Vv
    dets.append(round(np.linalg.det(Mk)))
assert all(abs(dets[k] / dR - Icur[k]) < 1e-12 for k in range(3))
# scaling
d2A = np.linalg.det(2 * Am)
assert abs(d2A + 8) < 1e-9
# transposed entry mistake: column-wise entry gives same det but inverse transposed
# missed sign mistake: + on a12 term
wrong = 2 * (3 * 0 - 2 * 0) + 1 * (1 * 0 - 2 * 1) + 1 * (1 * 0 - 3 * 1)
# forgot transpose: C / det
Cof = np.array([[0, 2, -3], [0, -1, 1], [-1, -3, 5]], dtype=float)
assert np.allclose(Cof.T / dA, inv)
# volume of parallelepiped
vol = abs(dA)


def m(v):
    return neg(v, 4) if abs(v - round(v)) > 1e-9 else neg(round(v), 0)


edit('math/matrix-determinant', date=U,
     intro=("The determinant of a square matrix is one number that shows whether the matrix can be inverted and how much it scales volume. "
            "This matrix determinant calculator expands a 3×3 matrix by cofactors and returns the determinant, the trace and, when the determinant is not zero, the inverse.\n\n"
            "Students use it to check linear algebra by hand, and engineers use it for mesh and nodal circuit equations, coordinate rotations and stiffness matrices."),
     phrase='matrix determinant calculator',
     body_add=f'''## Practical example: three-loop circuit

Mesh analysis of a circuit with three loops gives a resistance matrix and a voltage vector. With loop resistances of 15, 20 and 25 Ω, 5 Ω shared between loops 1 and 2, 10 Ω shared between loops 2 and 3, and sources of 10 V in loop 1 and 5 V opposing in loop 3:

<p class="formula">[15 {M}5 0 ; {M}5 20 {M}10 ; 0 {M}10 25] × [I₁ ; I₂ ; I₃] = [10 ; 0 ; {M}5]</p>

- det R = 15 × (20 × 25 − 10 × 10) + 5 × ({M}5 × 25 − 0) = 6,000 − 625 = **{dR:,}**
- Cramer's rule replaces one column at a time with the voltages: the three determinants are {', '.join(neg(x, 0) for x in dets)}
- I₁ = {neg(dets[0], 0)} ÷ {dR:,} = **{neg(Icur[0], 4)} A**, I₂ = {neg(dets[1], 0)} ÷ {dR:,} = **{neg(Icur[1], 4)} A**, I₃ = {neg(dets[2], 0)} ÷ {dR:,} = **{neg(Icur[2], 4)} A**

A resistance matrix from a real circuit is symmetric and its determinant is always positive, so a zero or negative result points to an error in the loop equations.

## What the default result means geometrically

The rows of the default matrix span a parallelepiped of volume |det A| = {vol:.0f}. The negative sign means the three rows form a left-handed set, like a mirror image of the x, y and z axes. Doubling every element multiplies the determinant by 2³, giving {neg(d2A, 0)}.

## Common mistakes

- **Missing the alternating sign.** The middle term of the first-row expansion is subtracted. Adding it for the default matrix gives {neg(wrong, 0)} instead of {M}1.
- **Forgetting to transpose the cofactors.** Dividing the cofactor matrix C by det A without transposing gives the transpose of the inverse; for the default matrix the first row would read 0, {M}2, 3 instead of 0, 0, 1.
- **Entering the matrix by columns.** The determinant is unchanged because det Aᵀ = det A, but the inverse comes out transposed. Fill the fields row by row.
- **Judging singularity by the size of the determinant.** Scaling a matrix by 10 multiplies a 3×3 determinant by 1,000 without changing whether it is invertible. Compare the determinant with the product of the row sizes, not with 1.
- **Rounding inputs such as 1/3 to 0.33.** Near-singular matrices are sensitive to this. Enter at least six significant figures for fractions.
''',
     faq_add=[('How does multiplying a matrix by a number change its determinant?',
               f'For an n×n matrix, det(kA) = kⁿ det A. A 3×3 matrix multiplied by 2 has a determinant 8 times larger, so the default determinant of {M}1 becomes {M}8.'),
              ('How are determinants used to solve circuit equations?',
               f'Mesh or nodal analysis gives a matrix equation such as R × I = V. By Cramer\'s rule each current is the determinant with one column replaced by V, divided by det R. For the three-loop example on this page, det R = {dR:,} and I₁ = {Icur[0]:.4f} A.')],
     min_words=600)

print('done')

# ======================================================================= SECTION _expand_c5.py
"""Expand (2026-12-03), section c5: biology/logistic-growth, biology/magnification, biology/pcr-amplification,
biology/water-potential, biology/specific-growth-rate, biology/hardy-weinberg.
Every number is computed here from each page's default inputs and equations. Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-03'
M = chr(0x2212)


def c(x, d=0):
    return f"{x:,.{d}f}"


def neg(x, d=3):
    s = f"{x:.{d}f}"
    return s.replace('-', M)


# ---------------------------------------------------------------- Logistic growth
N0, K, r, t = 50.0, 1000.0, 0.4, 10.0
A = (K - N0) / N0
ex = math.exp(-r * t)
N = K / (1 + A * ex)
assert A == 19 and abs(N - 741.8) < 0.05
t_half = math.log(A) / r
rmax = r * K / 4
dNdt = r * N * (1 - N / K)
# above carrying capacity
N0b = 1500.0
Nb = K / (1 + (K - N0b) / N0b * ex)


def t_to(frac, rr, n0=N0):
    return math.log((K - n0) * frac / (n0 * (1 - frac))) / rr


lrows = ''
for rr in (0.1, 0.2, 0.4, 0.8, 1.2):
    lrows += f"| {rr} | {t_to(0.5, rr):.1f} | {t_to(0.9, rr):.1f} | {t_to(0.99, rr):.1f} | {rr * K / 4:.0f} |\n"
assert abs(t_to(0.5, 0.4) - t_half) < 1e-9

edit('biology/logistic-growth', date=U,
     intro=("Real populations cannot grow forever: as food, space or nutrients run short, growth slows and levels off at the carrying capacity K. "
            "This logistic growth calculator applies the Verhulst model to give the population at any time on the S-shaped curve.\n\n"
            "Ecology students, wildlife and fisheries managers and microbiologists use it to predict when a population will approach its limit and where harvesting or sampling has the most effect."),
     phrase='logistic growth calculator',
     body_add=f'''## Worked example step by step

With the default values N₀ = 50, K = 1,000, r = 0.4 per year and t = 10 years:

1. (K {M} N₀) ÷ N₀ = 950 ÷ 50 = **{A:.0f}**
2. e<sup>{M}rt</sup> = e<sup>{M}4</sup> = {ex:.5f}
3. 1 + 19 × {ex:.5f} = {1 + A * ex:.4f}
4. N = 1,000 ÷ {1 + A * ex:.4f} = **{N:.1f}**

At that moment the population is still adding r × N × (1 {M} N ÷ K) = 0.4 × {N:.1f} × {1 - N / K:.4f} = **{dNdt:.1f} individuals per year**. It passed the steepest point, K ÷ 2 = 500, at t = ln 19 ÷ 0.4 = {t_half:.2f} years, when growth peaked at r × K ÷ 4 = {rmax:.0f} per year.

## How fast different populations approach K

Starting from 50 with K = 1,000, the time to reach half, 90% and 99% of the carrying capacity depends only on r:

| r (per time unit) | Time to K ÷ 2 | Time to 90% of K | Time to 99% of K | Peak growth r × K ÷ 4 |
|---|---|---|---|---|
{lrows}
Doubling r halves every time in the table, because time enters the model only as the product r × t.

## Where the model is applied

- **Laboratory cultures.** Yeast and Paramecium grown in a fixed volume of medium follow a logistic curve closely; G. F. Gause used such cultures in the 1930s to test the model.
- **Fisheries and game harvests.** Taking r × K ÷ 4 per year from a stock held near K ÷ 2 is the classic maximum sustainable yield. For the default stock that is {rmax:.0f} animals a year.
- **Reintroduced species.** Managers track counts after a release and fit K and r to judge how much habitat the population is using.
- **Market and technology adoption.** The same S curve describes how a new product spreads until most potential users have it.

## Common mistakes

- **Mixing time units.** r per year with t in months gives a population twelve times too far along the curve. Convert one so both use the same unit.
- **Using the observed growth rate as r.** r is the per capita rate when the population is tiny. A count that rose 20% in a year while already near K implies a much larger r.
- **Assuming K never changes.** A dry year, a new predator or habitat loss moves K, so a fit from one decade may not hold in the next.
- **Expecting a smooth approach in every species.** Animals that breed once a year or respond to crowding after a delay often overshoot K and oscillate, which the continuous model cannot show.
- **Entering a starting population of zero.** The model needs N₀ greater than 0; a population of zero stays at zero.
''',
     faq_add=[('What happens if the starting population is above the carrying capacity?',
               f'The model predicts a decline toward K instead of growth. Starting at 1,500 with K = 1,000 and r = 0.4, the population after 10 time units is {Nb:.1f}, already very close to the carrying capacity.'),
              ('How can I estimate r and K from my own counts?',
               'Calculate the per capita growth rate, (change in N ÷ time) ÷ N, for each interval and plot it against the average N. For logistic growth the points fall on a straight line: the intercept on the vertical axis is r and the point where the line crosses zero is K.')],
     min_words=600)

# ---------------------------------------------------------------- Magnification
I_mm, A_um = 40.0, 100.0
Mg = I_mm * 1000 / A_um
assert Mg == 400
bad = I_mm / A_um
bar_mm, bar_um = 20.0, 50.0
Mbar = bar_mm * 1000 / bar_um
cell_mm = 32.0
cell_um = cell_mm * 1000 / Mbar
assert Mbar == 400 and cell_um == 80
# graticule calibration
epu_um = 25.0 / 10
# resolution
lam, NA = 550e-9, 1.25
d_nm = 0.61 * lam / NA * 1e9
FN = 18.0
mrows = ''
for obj in (4, 10, 40, 100):
    tot = 10 * obj
    fov_um = FN / obj * 1000
    mrows += f"| {obj}× | {tot}× | {fov_um / 1000:.2f} mm ({c(fov_um)} µm) | {fov_um / 20:.0f} |\n"

edit('biology/magnification', date=U,
     intro=("Magnification is how many times larger an image is than the real object, found by dividing image size by actual size in the same unit. "
            "This magnification calculator also works backwards to give the real size of a specimen or the size its image should be.\n\n"
            "Biology students use it for micrograph and drawing questions, and lab technicians, histologists and microscopists use it to size cells, check scale bars and label images for reports."),
     phrase='magnification calculator',
     body_add=f'''## Worked example with the default values

The default image is 40 mm wide and the real cell is 100 µm across. Converting the image size to micrometres first gives 40 mm × 1,000 = 40,000 µm, so M = 40,000 ÷ 100 = **{Mg:.0f}×**. Dividing the raw numbers without converting, 40 ÷ 100, gives {bad}, which is meaningless.

**From a scale bar.** A micrograph has a bar 20 mm long labelled 50 µm. The magnification is 20,000 µm ÷ 50 µm = **{Mbar:.0f}×**. A cell on the same image measures 32 mm, so its real width is 32,000 µm ÷ {Mbar:.0f} = **{cell_um:.0f} µm**.

## Objective lenses and field of view

With a 10× eyepiece of field number 18 mm, the diameter of the circle you see is 18 mm ÷ objective magnification. The last column shows how many 20 µm cells would fit across it.

| Objective | Total magnification | Field of view | 20 µm cells across |
|---|---|---|---|
{mrows}
Use the [field of view calculator](/biology/field-of-view/) to work out a field for your own eyepiece.

## Measuring cells with an eyepiece graticule

An eyepiece graticule is a scale in the eyepiece with arbitrary divisions. Calibrate it against a stage micrometer, a slide ruled in steps of 10 µm. If 10 eyepiece units line up with 25 µm on the stage micrometer at 400×, one eyepiece unit is {epu_um} µm at that objective. A cell spanning 12 units is then 12 × {epu_um} = {12 * epu_um:.0f} µm wide. The calibration must be repeated for each objective.

## Common mistakes

- **Leaving the units mixed.** Image sizes are usually in mm and specimens in µm or nm. Convert both to the same unit before dividing.
- **Using the microscope magnification for a drawing.** A drawing or printed photo has its own magnification set by how large it was drawn, so measure the drawing and use its size.
- **Measuring the scale bar label instead of the bar.** Measure the printed length of the bar with a ruler; the label only tells you what that length represents.
- **Confusing magnification with resolution.** Beyond roughly 1,000 times the numerical aperture, extra magnification shows no new detail and the image just gets larger and blurrier.
- **Rounding too early.** Measuring a 32 mm cell as 30 mm changes the answer by over 6%. Measure to the nearest 0.5 mm and round only the final size.
''',
     faq_add=[('What is the difference between magnification and resolution?',
               f'Magnification is how much bigger the image is; resolution is the smallest separation at which two points still look separate. A light microscope resolves about d = 0.61λ ÷ NA, which for green light of 550 nm and an oil objective with NA 1.25 is about {d_nm:.0f} nm, however much the image is enlarged.'),
              ('How do I calibrate an eyepiece graticule?',
               f'Line up the eyepiece scale with a stage micrometer and count how many eyepiece units match a known distance. If 10 units cover 25 µm, each unit is {epu_um} µm at that objective. Repeat the calibration for each objective lens.')],
     min_words=600)

# ---------------------------------------------------------------- PCR amplification
N0p, n, E = 1000, 30, 0.9
fold = (1 + E) ** n
Np = N0p * fold
assert abs(fold - 2.305e8) / 2.305e8 < 1e-3
bp = 500
mass_ng = Np * bp * 650 / 6.02214076e23 * 1e9
gen_copies = 10e-9 / 3.3e-12
contam = 10 * fold
bad_fold = (1 + 1.9) ** n

edit('biology/pcr-amplification', date=U,
     body_add=f'''## Common mistakes

- **Typing the efficiency as an amplification factor.** An efficiency of 90% is a factor of 1.9 per cycle. Entering 190% would mean a factor of 2.9, giving {bad_fold:.2e} fold after 30 cycles instead of {fold:.3e}.
- **Guessing the starting copy number.** Work it out from template mass. A human diploid cell holds about 6.6 pg of DNA, so one haploid genome is about 3.3 pg and 10 ng of genomic DNA contains roughly {gen_copies:,.0f} copies of a single-copy gene.
- **Trusting the theoretical yield after 25 cycles.** The default reaction predicts {Np:.2e} copies, which is at the level where real reactions plateau. Gel band intensity will not keep rising with extra cycles.
- **Ignoring tiny contamination.** Ten stray copies of an earlier product amplified for 30 cycles at 90% efficiency become {contam:.1e} copies, enough for a clear band in a no-template control.
- **Reading qPCR efficiency above 110% as a better assay.** Values that high usually come from inhibition in the concentrated standards or from primer dimers adding signal, not from more than perfect copying.
''',
     faq_add=[('How much DNA mass does the default reaction produce?',
               f'At about 650 g/mol per base pair, {Np:.3e} copies of a 500 bp product weigh {Np:.3e} × 500 × 650 ÷ 6.022 × 10²³ = about {mass_ng:.0f} ng. Real yields are often lower because the reaction plateaus.')],
     min_words=600)

# ---------------------------------------------------------------- Water potential
R = 0.0083145
Tk = 22 + 273.15
ps = -1 * 0.3 * R * Tk
assert abs(ps + 0.736) < 0.001
pp_t = 0.4
psi_t = ps + pp_t
sol = -1 * 0.2 * R * Tk
assert psi_t > sol
bad_C = -0.3 * R * 22
w_v = 0.3 * 342.3
wrows = ''
for name, i in (('Sucrose', 1), ('Glucose', 1), ('NaCl', 2), ('KCl', 2), ('CaCl₂', 3)):
    wrows += f"| {name} | {i} | {neg(-i * 0.1 * R * Tk)} MPa | {neg(-i * 0.3 * R * Tk)} MPa |\n"
trows = ''
for tc in (5, 15, 22, 30, 37):
    trows += f"| {tc} °C | {tc + 273.15:.2f} K | {neg(-0.3 * R * (tc + 273.15))} MPa |\n"

edit('biology/water-potential', date=U,
     intro=("Water potential (Ψ) measures how strongly water tends to move, from soil into roots, from cell to cell and out through leaves into the air. "
            "This water potential calculator finds the solute potential from concentration and temperature and adds the pressure potential to give the total.\n\n"
            "A level and university biology students use it for osmosis practicals, and plant physiologists and agronomists use it to explain wilting, turgor and drought stress in crops."),
     phrase='water potential calculator',
     body_add=f'''## Worked example: a turgid cell in a sucrose solution

The default 0.3 M sucrose at 22 °C gives Ψs = {M}1 × 0.3 × 0.0083145 × 295.15 = **{neg(ps)} MPa**. Suppose a plant cell has this solute potential and its wall pushes back with a pressure potential of +0.4 MPa. Its total water potential is {neg(ps)} + 0.4 = **{neg(psi_t)} MPa**.

Placed in 0.2 M sucrose, which has Ψ = {neg(sol)} MPa, the cell is at the higher (less negative) potential, so water leaves it until the turgor pressure falls and the two potentials match.

## Solute potential at 22 °C for common solutes

The ionisation constant counts the particles each formula unit gives in solution. Values use ideal i; real salt solutions behave as slightly smaller i.

| Solute | i | Ψs at 0.1 M | Ψs at 0.3 M |
|---|---|---|---|
{wrows}
## Effect of temperature on 0.3 M sucrose

| Temperature | Kelvin | Ψs |
|---|---|---|
{trows}
Temperature changes Ψs only slowly because it enters in kelvin; going from 5 °C to 37 °C changes the value by about 11%.

## How water potential is measured

- **Pressure chamber.** A cut leaf is sealed in a chamber with the stem poking out, and gas pressure is raised until sap appears at the cut. That pressure is the negative of the leaf water potential, and growers use it to schedule irrigation.
- **Psychrometers.** These read the humidity in equilibrium with a tissue or soil sample, which is set by its water potential.
- **Mass change of tissue.** The potato core method finds the sucrose concentration where tissue neither gains nor loses mass.

## Common mistakes

- **Using °C in the formula.** Working by hand with T = 22 instead of 295.15 K gives {neg(bad_C, 4)} MPa, more than 13 times too small. The calculator converts to kelvin for you.
- **Dropping the minus sign.** Solute potential is always zero or negative; a positive Ψs means a sign was lost.
- **Using i = 1 for salts.** NaCl gives about two particles per formula unit, so its solute potential is close to double that of sucrose at the same molarity.
- **Forgetting pressure potential in turgid cells.** Ψp is zero only for an open solution or a flaccid cell; a turgid cell can have +0.3 to +1 MPa.
- **Confusing percent with molarity.** 0.3 M sucrose is {w_v:.1f} g per litre, about 10.3% w/v. Entering 10.3 as the molarity gives a wildly wrong answer.
''',
     faq_add=[('How do I convert water potential from MPa to kPa or bar?',
               f'1 MPa = 1,000 kPa = 10 bar. The default solute potential of {neg(ps)} MPa is {neg(ps * 1000, 0)} kPa or {neg(ps * 10, 2)} bar.'),
              ('What is the water potential of a cell at incipient plasmolysis?',
               'At incipient plasmolysis the membrane is just pulling away from the wall, so the pressure potential is zero and the total water potential equals the solute potential of the cell sap.')],
     min_words=600)

# ---------------------------------------------------------------- Specific growth rate
X1, X2, dt = 0.1, 0.8, 6.0
mu = math.log(X2 / X1) / dt
td = math.log(2) / mu
assert abs(mu - 0.3466) < 1e-4 and abs(td - 2.0) < 1e-9
gens = math.log(X2 / X1) / math.log(2)
od_next = X2 * math.exp(mu * 2)
mu_log10 = math.log10(X2 / X1) / dt
mu_min = mu / 60
k_gen = mu / math.log(2)
blank = 0.04
mu_blank = math.log((X2 - blank) / (X1 - blank)) / dt
D = 0.5 / 2.0
srows = ''
for m_ in (0.1, 0.2, 0.3466, 0.5, 0.693, 1.0):
    srows += f"| {m_} | {math.exp(m_ * 4):.2f}× | {math.exp(m_ * 8):,.1f}× | {m_ * 24 / math.log(2):.1f} |\n"

edit('biology/specific-growth-rate', date=U,
     intro=("The specific growth rate µ is the increase in biomass per unit of biomass per hour, found from the natural log of two readings taken during exponential growth. "
            "This specific growth rate calculator turns two OD600 or biomass values and the time between them into µ and the doubling time.\n\n"
            "Microbiologists, fermentation scientists and bioprocess engineers use it to compare strains and media, check culture health and set dilution rates for chemostats."),
     phrase='specific growth rate calculator',
     body_add=f'''## Worked example step by step

With the default readings, OD600 rises from 0.1 to 0.8 in 6 hours:

- Ratio X₂ ÷ X₁ = 8, and ln 8 = {math.log(8):.4f}
- µ = {math.log(8):.4f} ÷ 6 = **{mu:.4f} per hour**
- Doubling time = 0.6931 ÷ {mu:.4f} = **{td:.2f} h**
- Number of doublings in the interval = ln 8 ÷ ln 2 = {gens:.0f}

If the culture stays exponential, two hours later the OD will be 0.8 × e<sup>{mu:.4f} × 2</sup> = **{od_next:.2f}**.

## Growth over a working day

The table shows the fold increase in biomass after 4 and 8 hours of steady exponential growth, and the doublings per 24 hours, for a range of µ values.

| µ (per hour) | Fold increase in 4 h | Fold increase in 8 h | Doublings per day |
|---|---|---|---|
{srows}
A fast bacterial culture can outgrow a flask overnight, while mammalian cells with µ near 0.03 per hour double only about once a day.

## Using µ in practice

- **Strain and media screening.** Growing several strains side by side and comparing µ shows which grows fastest on a given medium.
- **Planning harvest time.** Knowing µ lets you work out when a culture will reach a target OD for induction or harvest.
- **Chemostats.** At steady state µ equals the dilution rate D. Pumping 0.5 L/h through a 2 L vessel gives D = {D} per hour, so the cells grow at µ = {D} per hour with a doubling time of {math.log(2) / D:.2f} h.

## Common mistakes

- **Using log base 10.** log₁₀ 8 ÷ 6 = {mu_log10:.4f} per hour, which is {mu / mu_log10:.3f} times too small. µ is defined with the natural log.
- **Not subtracting the blank.** If both readings include a medium blank of 0.04, the true values are 0.06 and 0.76 and µ = {mu_blank:.4f} per hour, not {mu:.4f}.
- **Taking points outside the exponential phase.** Readings in the lag phase or as the culture enters stationary phase both give a µ that is too low.
- **Mixing up µ and the generation rate.** The number of generations per hour is µ ÷ ln 2 = {k_gen:.2f}, not µ itself.
- **Reporting the wrong time unit.** {mu:.4f} per hour is {mu_min:.6f} per minute; state the unit every time you quote µ.
''',
     faq_add=[('Why does the formula use the natural log rather than log base 10?',
               'Exponential growth follows X = X₀e^(µt), so taking the natural log gives a straight line with slope µ. With base 10 logs the slope is µ ÷ 2.303, so it must be multiplied by 2.303 to give µ.'),
              ('How many generations does the default culture go through?',
               f'The OD rises eightfold, which is ln 8 ÷ ln 2 = {gens:.0f} doublings in 6 hours, matching the 2 hour doubling time.')],
     min_words=600)

# ---------------------------------------------------------------- Hardy-Weinberg
qq = 0.04
q = math.sqrt(qq)
p = 1 - q
assert abs(q - 0.2) < 1e-12 and abs(p * p - 0.64) < 1e-12 and abs(2 * p * q - 0.32) < 1e-12
AA, Aa, aa = 290, 160, 50
Nn = AA + Aa + aa
pe = (2 * AA + Aa) / (2 * Nn)
qe = 1 - pe
eAA, eAa, eaa = pe * pe * Nn, 2 * pe * qe * Nn, qe * qe * Nn
chi = (AA - eAA) ** 2 / eAA + (Aa - eAa) ** 2 / eAa + (aa - eaa) ** 2 / eaa
assert chi > 3.84
hidden = 2 * p * q / (2 * p * q + 2 * qq)  # share of recessive alleles carried by heterozygotes
hrows = ''
for q0 in (0.5, 0.2, 0.1, 0.05, 0.01):
    hrows += f"| {q0} | {q0 * q0 * 100:.2f}% | {2 * (1 - q0) * q0 * 100:.1f}% | {(1 - q0) * 100:.0f}% | {1 / q0:.0f} |\n"
# check the halving rule: q_n = q0/(1+n q0)
qq0 = 0.2
qn = qq0
for _ in range(5):
    qn = qn / (1 + qn)
assert abs(qn - 0.1) < 1e-12

edit('biology/hardy-weinberg', date=U,
     intro=("The Hardy-Weinberg principle predicts the genotype frequencies in a population that is not evolving, from the frequencies of the two alleles. "
            "This Hardy-Weinberg equilibrium calculator starts from the share of people showing the recessive trait and returns p, q, p², 2pq and q².\n\n"
            "Genetics students, genetic counsellors and conservation biologists use it to estimate carrier rates, plan screening programmes and test whether real populations depart from equilibrium."),
     phrase='Hardy-Weinberg equilibrium calculator',
     body_add=f'''## Worked example: chi-square test with real counts

A sample of {Nn} people contains {AA} AA, {Aa} Aa and {aa} aa individuals. Counting alleles, p = (2 × {AA} + {Aa}) ÷ {2 * Nn} = **{pe:.2f}** and q = **{qe:.2f}**.

| Genotype | Observed | Expected | (O {M} E)² ÷ E |
|---|---|---|---|
| AA | {AA} | {eAA:.1f} | {(AA - eAA) ** 2 / eAA:.2f} |
| Aa | {Aa} | {eAa:.1f} | {(Aa - eAa) ** 2 / eAa:.2f} |
| aa | {aa} | {eaa:.1f} | {(aa - eaa) ** 2 / eaa:.2f} |

The total is χ² = **{chi:.1f}**, far above the 3.84 critical value for 1 degree of freedom, so this population is not in equilibrium. The shortage of heterozygotes points to inbreeding or to a sample that mixes two populations with different allele frequencies.

## Why selection against a recessive allele is slow

When an allele is rare, almost all copies of it sit in healthy carriers where selection cannot see them. The table also shows how many generations complete selection against aa individuals takes to halve q, which works out to 1 ÷ q.

| q | Affected (q²) | Carriers (2pq) | Share of a alleles in carriers | Generations to halve q |
|---|---|---|---|---|
{hrows}
With the default q = 0.2, {hidden * 100:.0f}% of recessive alleles are in carriers.

## Where the calculation is used

- **Genetic screening.** Carrier frequencies for recessive conditions guide which tests to offer to couples planning a family.
- **Forensic DNA.** Genotype frequencies at each marker are combined assuming equilibrium to estimate how rare a DNA profile is.
- **Genotyping quality checks.** Large departures from equilibrium at a single marker often flag genotyping errors rather than biology.

## Common mistakes

- **Treating the affected share as q.** The 4% showing the trait is q², so q = √0.04 = 0.2, not 0.04.
- **Starting from the dominant phenotype as p².** People showing the dominant trait include carriers, so their share is p² + 2pq. Always start from the recessive class.
- **Using 2 degrees of freedom.** Three genotype classes minus one, minus one more for the estimated allele frequency, leaves 1 degree of freedom.
- **Applying autosomal formulas to X-linked traits.** For X-linked recessive traits the male frequency is q itself.
- **Assuming equilibrium in a small or isolated group.** Drift and inbreeding change genotype frequencies quickly in small populations.
''',
     faq_add=[('Why does the chi-square test for Hardy-Weinberg have only 1 degree of freedom?',
               'There are three genotype classes, which would give 2 degrees of freedom, but one more is lost because the allele frequency p is estimated from the same data. That leaves 1, so the 5% critical value is 3.84.'),
              ('How fast does selection remove a harmful recessive allele?',
               'If every aa individual fails to reproduce, q falls as q ÷ (1 + q) each generation, so halving q takes about 1 ÷ q generations. From q = 0.2 that is 5 generations, but from q = 0.01 it takes 100.')],
     min_words=600)

print('done', len(__import__('inplace').DONE))
