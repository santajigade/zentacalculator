"""Batch daily/2026-12-17 (goes live 2026-12-17 at 07:30 IST): 2 calculators.
Engineering (liquid volume of a horizontal tank with flat, ASME F&D, 2:1 ellipsoidal or hemispherical heads) and
chemistry (water vapor pressure and boiling point from the IAPWS-IF97 saturation equation).
Every table, figure and worked example is computed here from the calculator defaults.
Shapes: data led ending on a checklist (dished end tank), Q and A ending on common mistakes (water vapor pressure).

Sources opened in this run:
- D. R. Crookston and R. B. Crookston, "Calculate Liquid Volumes in Tanks with Dished Heads", Chemical Engineering,
  September 2011 (chemengonline.com/wp-content/uploads/2017/05/sept11_ep_sas2.pdf): the two heads of a true elliptical
  tank together make a complete ellipsoid; a true 2:1 head has Z = R/2; a true 2:1 head holds half the liquid of a
  hemispherical head; most elliptical heads are fabricated with two radii (fd 0.875, fk 0.17, depth 0.2520 D,
  C = 0.1337164); ASME F&D head fd 1.000, fk 0.060, depth 0.1693 D, total head capacity C = 0.0809990 D^3
  (Perry gives about 0.0809); hemispherical C = 0.2617994; dished heads integrated numerically (Simpson's rule).
- P. Lutus, "Storage Container Mathematics" (arachnoid.com): elliptical end cap full volume (2/3) pi R^2 r and the
  partial volume (3 pi R r y^2 - pi r y^3) / (6 R) per cap.
- IAPWS R7-97(2012), IF97 release (iapws.org/documents/release/IF97-Rev.download), section 8: equations 29 and 30,
  coefficients n1 to n10 (table 34), T* = 1 K, p* = 1 MPa, valid 273.15 K to 647.096 K (611.213 Pa to 22.064 MPa),
  reproduces the triple point, normal boiling point and critical point exactly; check values table 35 (300, 500,
  600 K) and table 36; critical point 647.096 K, 22.064 MPa; table 44 deviation from IAPWS-95 at most 0.0069 %.
  Cross-checked against equinor.github.io/neqsim/wiki/steam_tables_if97.
"""
import sys, math, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from page import page
from ib import intro as _intro
from svgchart import line_chart
D = '2026-12-17'
DASH = re.compile('[' + chr(0x2013) + chr(0x2014) + ']')
DONE = []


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
    body = re.sub(r'(?<=[\s(*|;])-(?=\d)', '−', body)
    body = re.sub(r'\]\(ib:([a-z0-9-]+)\)', lambda m: f'](https://www.instrumentationblog.in/{m.group(1)}/)', body)
    n = len(body.split())
    print(slug, 'body words', n)
    assert 500 <= n <= 1150, (slug, n)
    page(cat, slug, fm, body)
    DONE.append(f'{cat}/{slug}')


# ---------------------------------------------------------------- Horizontal tank with dished ends
FD_C = 0.0809990                      # ASME F&D, total capacity of one head / D^3 (Crookston)
K_FD = FD_C / (math.pi / 6)           # depth of the ellipsoid with the same volume, as a share of D
HEADS = [('Flat ends', 0.0), ('ASME F&D (torispherical, approximate)', round(K_FD, 6)),
         ('2:1 ellipsoidal', 0.25), ('Hemispherical', 0.5)]


def shell(Dm, L, h):
    R = Dm / 2
    return L * (R * R * math.acos((R - h) / R) - (R - h) * math.sqrt(max(2 * R * h - h * h, 0)))


def heads(Dm, k, h):
    R = Dm / 2
    a = k * Dm
    return (a / R) * math.pi * h * h * (3 * R - h) / 3


def tank(Dm, L, k, h):
    R = Dm / 2
    vs, vh = shell(Dm, L, h), heads(Dm, k, h)
    vt = math.pi * R * R * L + 4 / 3 * math.pi * R * R * k * Dm
    return dict(vs=vs, vh=vh, v=vs + vh, vt=vt, pct=(vs + vh) / vt, share=vh / (vs + vh) if vs + vh else 0,
                vht=4 / 3 * math.pi * R * R * k * Dm)


tD, tL, tk, th = 2.4, 6.0, 0.25, 0.9
T = tank(tD, tL, tk, th)
R = tD / 2
a = tk * tD
# check: half full is exactly half, full equals total, 2:1 head per head = pi D^3 / 24, hemi pair = sphere
assert abs(tank(tD, tL, tk, R)['pct'] - 0.5) < 1e-12
assert abs(tank(tD, tL, tk, tD)['v'] - T['vt']) < 1e-9
assert abs(heads(tD, 0.25, tD) / 2 - math.pi * tD ** 3 / 24) < 1e-12
assert abs(heads(tD, 0.5, tD) - 4 / 3 * math.pi * R ** 3) < 1e-12
assert abs(heads(tD, K_FD, tD) / 2 - FD_C * tD ** 3) < 1e-12
# per cap formula of Lutus: (3 pi R r y^2 - pi r y^3) / (6 R)
assert abs(heads(tD, tk, th) / 2 - (3 * math.pi * R * a * th ** 2 - math.pi * a * th ** 3) / (6 * R)) < 1e-12
seg = R * R * math.acos((R - th) / R) - (R - th) * math.sqrt(2 * R * th - th * th)
miss = T['vh'] / T['v'] * 100

# table 1: strapping table every 10 % of diameter
tab1 = ''
for i in range(0, 11):
    h = tD * i / 10
    t = tank(tD, tL, tk, h)
    tab1 += f"| {h * 1000:,.0f} | {i * 10}% | {t['v'] * 1000:,.0f} | {t['pct'] * 100:.1f}% | {t['vh'] * 1000:,.0f} |\n"
t10 = tank(tD, tL, tk, 0.24)
t50 = tank(tD, tL, tk, 1.2)

# table 2: head types compared on the same shell
tab2 = ''
for nm, k in HEADS:
    t = tank(tD, tL, k, th)
    lab = nm.replace(' (torispherical, approximate)', '')
    tab2 += f"| {lab} | {k * tD * 1000:,.0f} | {t['vht'] / 2 * 1000:,.0f} | {t['vt'] * 1000:,.0f} | {t['v'] * 1000:,.0f} | {t['share'] * 100:.1f}% |\n"
hemi = tank(tD, tL, 0.5, th)
flat = tank(tD, tL, 0.0, th)

# figure 1: volume against level for the four head types
hs = [tD * i / 240 for i in range(0, 241)]
line_chart('dished-end-tank-volume-vs-level',
           'Liquid volume against level, 2.4 m x 6 m horizontal tank',
           'Liquid level (m)', 'Liquid volume (m³)',
           [(nm.replace(' (torispherical, approximate)', '').replace('&', '&amp;'), [(h, tank(tD, tL, k, h)['v']) for h in hs]) for nm, k in reversed(HEADS)],
           xticks=[0, 0.4, 0.8, 1.2, 1.6, 2.0, 2.4], yticks=[0, 5, 10, 15, 20, 25, 30, 35, 40],
           xlim=(0, 2.4), ylim=(0, 40), notes=[('point', th, T['v'], '')], legend_xy=(86, 70))
assert abs(tank(tD, tL, 0.25, th)['v'] - T['v']) < 1e-12

# figure 2: share of the liquid sitting in the heads against level, for L/D = 2, 2.5 and 4 with 2:1 heads
hs2 = [tD * i / 240 for i in range(1, 241)]
line_chart('dished-end-tank-head-share-vs-level',
           'Share of the liquid held in the two 2:1 heads',
           'Liquid level as a share of diameter (%)', 'Liquid in the heads (%)',
           [(f'L/D = {ld:g}', [(h / tD * 100, tank(tD, ld * tD, 0.25, h)['share'] * 100) for h in hs2]) for ld in (1.5, 2.5, 4)],
           xticks=[0, 20, 40, 60, 80, 100], yticks=[0, 4, 8, 12, 16, 20, 24],
           xlim=(0, 100), ylim=(0, 24), notes=[('point', th / tD * 100, T['share'] * 100, '')], legend_xy=(470, 300))
assert abs(tank(tD, 2.5 * tD, 0.25, th)['share'] - T['share']) < 1e-12
sh_lo = tank(tD, tL, 0.25, 0.024)['share'] * 100
sh_hi = tank(tD, tL, 0.25, tD)['share'] * 100
pk = max((tank(tD, tL, 0.25, tD * i / 1000)['share'] * 100, i / 10) for i in range(1, 1001))
two_r = 0.1337164 / (math.pi / 24) * 100 - 100

hopts = ''.join(f"      - {{ label: '{nm}', value: {k} }}\n" for nm, k in HEADS)

P('engineering', 'dished-end-tank-volume-calculator', f'''
title: Dished End Tank Volume Calculator (Horizontal Tank with Heads)
description: Calculate the liquid volume of a horizontal tank with 2:1 ellipsoidal, hemispherical, ASME F&D or flat heads from the level, plus total capacity.
category: engineering
{intro("A horizontal vessel is rarely a plain cylinder: the two heads at the ends can hold a tenth or more of its contents. This dished end tank volume calculator adds the partial volume of both heads to the cylindrical shell at any liquid level.",
       "Instrument and process engineers use it to build level to volume tables for a DCS, to check a gauging system and to estimate how much product is left in a vessel.", 'dished end tank volume calculator')}
keywords: [dished end tank volume calculator, horizontal tank volume with heads, 2:1 ellipsoidal head volume, hemispherical head tank volume, tank volume with dished ends, horizontal vessel partial volume, torispherical head volume]
published: {D}
updated: {D}
variables:
  - {{ id: D, label: Tank inner diameter, family: length, unit: m, imperialUnit: ft, default: {tD:g}, min: 0 }}
  - {{ id: L, label: Straight shell length (tangent to tangent), family: length, unit: m, imperialUnit: ft, default: {tL:g}, min: 0 }}
  - id: k
    label: Head type (head depth ÷ diameter)
    default: {tk}
    options:
{hopts.rstrip()}
  - {{ id: h, label: Liquid level from the bottom, family: length, unit: m, imperialUnit: ft, default: {th:g}, min: 0 }}
  - {{ id: Vs, label: Liquid in the cylindrical shell, family: volume, unit: L, imperialUnit: galUS, decimals: 0 }}
  - {{ id: Vh, label: Liquid in both heads, family: volume, unit: L, imperialUnit: galUS, decimals: 0 }}
  - {{ id: V, label: Total liquid volume, family: volume, unit: L, imperialUnit: galUS, decimals: 0 }}
  - {{ id: Vt, label: Total tank capacity, family: volume, unit: L, imperialUnit: galUS, decimals: 0 }}
  - {{ id: pct, label: Filled, family: percent, unit: '%', decimals: 1 }}
equations:
  - Vs = L * ((D/2)^2 * acos((D/2 - h) / (D/2)) - (D/2 - h) * sqrt(D * h - h^2))
  - Vh = (2 * k) * pi * h^2 * (3 * D/2 - h) / 3
  - V = Vs + Vh
  - Vt = pi * (D/2)^2 * L + 4/3 * pi * (D/2)^2 * k * D
  - pct = V / Vt
chart: {{ x: h, y: V, from: 0, to: {tD:g} }}
faq:
  - q: Is the shell length the overall length of the tank?
    a: "No. Enter the straight cylindrical length between the two tangent lines, where the heads start to curve. The head depth is added on top of it by the head type you choose, so the overall length is the shell length plus two head depths."
  - q: Can I find the level for a given volume?
    a: "Yes. Press × on the liquid level and type the volume you want. The calculator solves the level numerically, which is handy for setting high and low level alarms from a volume."
related: [engineering/horizontal-tank-volume, engineering/vertical-tank-volume, engineering/spherical-tank-volume, engineering/cone-bottom-tank-volume, engineering/dp-level-range, engineering/ultrasonic-level]
''', f'''
## Strapping table for a 2.4 m tank with 2:1 heads

The default vessel is {tD:g} m in diameter with a {tL:g} m straight shell and two 2:1 ellipsoidal heads. Every row below comes from the same equations the calculator uses, at steps of one tenth of the diameter:

| Level (mm) | Level (% of D) | Volume (L) | Filled | Of which in the heads (L) |
|---|---|---|---|---|
{tab1}
Two things stand out. At 10% of the diameter the tank is only {t10['pct'] * 100:.1f}% full, because the bottom is narrow, and at 50% it is exactly half full by symmetry. The heads also fill unevenly: they hold {t10['vh'] * 1000:,.0f} L at 240 mm but {t50['vh'] * 1000:,.0f} L at the centre line, more than ten times as much for five times the level.

![Line chart of liquid volume in cubic metres against level from 0 to 2.4 m for the same shell with hemispherical, 2:1 ellipsoidal, ASME F&D and flat heads, with the 0.9 m worked example marked on the 2:1 curve](/charts/dished-end-tank-volume-vs-level.svg)

The four curves share the S shape of a horizontal cylinder and spread apart as the level rises, since the deeper the head, the more it adds. The marked point is the 0.9 m worked example on the 2:1 curve.

## How the head volume is calculated

The shell is a horizontal cylinder, so its liquid cross section is a circular segment:

<p class="formula">V<sub>shell</sub> = L × [R² acos((R − h) ÷ R) − (R − h) √(2Rh − h²)]</p>

For the heads, Crookston and Crookston (Chemical Engineering, 2011) point out that the two heads of a tank with true elliptical ends together make a complete ellipsoid. An ellipsoid is a sphere stretched along the tank axis by a ÷ R, where a is the head depth, so the liquid in both heads is the spherical cap volume scaled by that ratio:

<p class="formula">V<sub>heads</sub> = (a ÷ R) × π h² (3R − h) ÷ 3</p>

Half of this is the per cap formula given by Paul Lutus in his Storage Container Mathematics notes. A true 2:1 head has a depth of R ÷ 2, which is D ÷ 4, and a hemispherical head has a depth of R. Flat ends have no depth, which leaves the plain cylinder.

ASME flanged and dished heads are torispherical, a knuckle and a crown radius, and have no simple closed form; the Chemical Engineering article integrates them numerically. Its table gives each F&D head a capacity of {FD_C} D³. The calculator models that head as an ellipsoid of the same volume, a depth of {K_FD:.4f} D, so it is exact when empty, half full and full and close in between. Its shape is not the real head, so treat F&D results as approximate.

## How much the heads add to each reading

The same vessel with each head type, read at {th * 1000:.0f} mm:

| Head type | Head depth (mm) | One head, full (L) | Tank capacity (L) | Volume at {th * 1000:.0f} mm (L) | In the heads |
|---|---|---|---|---|---|
{tab2}
![Line chart of the percentage of liquid held in the two 2:1 heads against level as a percentage of diameter, for length to diameter ratios of 1.5, 2.5 and 4](/charts/dished-end-tank-head-share-vs-level.svg)

The share of liquid in the heads rises steeply over the lower third and is larger for short, fat vessels. For the default tank (L ÷ D = 2.5) it climbs from {sh_lo:.1f}% at 1% of the diameter to a peak of {pk[0]:.1f}% at about {pk[1]:.0f}% of the diameter, then eases to {sh_hi:.1f}% when full. In litres the missing volume keeps growing all the way up, so a table built for the shell only errs most at high levels, exactly where overfill alarms sit.

## Working through 900 mm by hand

With D = {tD:g} m, R = {R:g} m, L = {tL:g} m and 2:1 heads (a = {a:g} m):

1. Shell segment area: {R:g}² × acos(({R:g} − {th:g}) ÷ {R:g}) − ({R:g} − {th:g}) × √(2 × {R:g} × {th:g} − {th:g}²) = {seg:.4f} m².
2. Shell volume: {seg:.4f} × {tL:g} = {T['vs']:.4f} m³ = **{T['vs'] * 1000:,.0f} L**.
3. Heads: ({a:g} ÷ {R:g}) × π × {th:g}² × (3 × {R:g} − {th:g}) ÷ 3 = {T['vh']:.4f} m³ = **{T['vh'] * 1000:,.0f} L**.
4. Total: **{T['v'] * 1000:,.0f} L**, which is {T['pct'] * 100:.1f}% of the {T['vt'] * 1000:,.0f} L capacity.

Leaving the heads out would under read by {T['vh'] * 1000:,.0f} L, or {miss:.1f}% of the true contents. With hemispherical heads the same level holds {hemi['v'] * 1000:,.0f} L.

## Checklist before loading the table into a level system

- **Measure the heads, not the drawing title.** The article notes that most "elliptical" heads are fabricated with two radii; that style holds 0.1337164 D³, about {two_r:.0f}% more than a true 2:1 head.
- **Use inside dimensions.** Diameter and shell length are inner, from tangent line to tangent line.
- **Set the zero at the bottom of the shell.** A transmitter mounted on a nozzle above the bottom reads from a different datum.
- **Check volume at 50% and 100%.** Half the capacity at the centre line, and the full capacity at the top, are quick checks of any table.
- **Read more** on converting [tank volume from level measurement](ib:tank-volume-from-level-measurement) and on [automatic tank gauging](ib:automatic-tank-gauging-explained) for custody transfer.
''')


# ---------------------------------------------------------------- Water vapor pressure (IAPWS-IF97 region 4)
N = [1167.0521452767, -724213.16703206, -17.073846940092, 12020.82470247, -3232555.0322333,
     14.91510861353, -4823.2657361591, 405113.40542057, -0.23855557567849, 650.17534844798]


def psat(T):
    t = T + N[8] / (T - N[9])
    A = t * t + N[0] * t + N[1]
    B = N[2] * t * t + N[3] * t + N[4]
    C = N[5] * t * t + N[6] * t + N[7]
    return 1e6 * (2 * C / (-B + math.sqrt(B * B - 4 * A * C))) ** 4


def tsat(p):
    lo, hi = 273.15, 647.096
    for _ in range(200):
        mid = (lo + hi) / 2
        if psat(mid) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


for T_, ref in ((300, 0.353658941e-2), (500, 0.263889776e1), (600, 0.123443146e2)):
    assert abs(psat(T_) / 1e6 / ref - 1) < 1e-8
for p_, ref in ((0.1e6, 0.372755919e3), (1e6, 0.453035632e3), (10e6, 0.584149488e3)):
    assert abs(tsat(p_) - ref) < 1e-6
MW, RU = 18.01528, 8.314462618
wT = 25.0
wp = psat(wT + 273.15)
wmm = wp / 133.322387415
wy = wp / 101325
wrho = wp * MW / (RU * (wT + 273.15))
b2 = tsat(200000) - 273.15
b1 = tsat(101325) - 273.15
alt = 70000
balt = tsat(alt) - 273.15
d25 = (psat(299.15) / psat(298.15) - 1) * 100
d100 = (psat(374.15) / psat(373.15) - 1) * 100

# table: vapor pressure every so often
tabw = ''
for c in (0, 10, 20, 25, 30, 40, 50, 60, 70, 80, 90, 100, 120, 150, 200, 250, 300, 350, 373.946):
    p = psat(c + 273.15)
    tabw += f"| {c:g} | {p / 1000:,.4g} | {p / 133.322387415:,.4g} | {p / 6894.757293168:,.4g} |\n"

# figure 1: vapor pressure against temperature on a log scale
cs = [i * 0.5 for i in range(0, 748)] + [373.946]
yt = [-1, 0, 1, 2, 3, 4, 5]
line_chart('water-vapor-pressure-vs-temperature',
           'Water vapor pressure from 0 °C to the critical point (IAPWS-IF97)',
           'Temperature (°C)', 'Vapor pressure (kPa, log scale)',
           [('saturation pressure', [(c, math.log10(psat(c + 273.15) / 1000)) for c in cs])],
           xticks=[0, 50, 100, 150, 200, 250, 300, 350, 400], yticks=yt,
           xlim=(0, 400), ylim=(-1, 5), ylabels={-1: '0.1', 0: '1', 1: '10', 2: '100', 3: '1,000', 4: '10,000', 5: '100,000'},
           notes=[('hline', math.log10(101.325), '1 standard atmosphere'), ('point', wT, math.log10(wp / 1000), ''),
                  ('point', 373.946, math.log10(22064), '')], legend_xy=(400, 330))
assert abs(psat(wT + 273.15) - wp) < 1e-9

# figure 2: boiling point against absolute pressure
ps_ = [0.05e5 + i * 0.025e5 for i in range(0, 399)]
line_chart('water-boiling-point-vs-pressure',
           'Boiling point of water against absolute pressure',
           'Absolute pressure (bar)', 'Boiling point (°C)',
           [('saturation temperature', [(p / 1e5, tsat(p) - 273.15) for p in ps_])],
           xticks=[0, 2, 4, 6, 8, 10], yticks=[20, 60, 100, 140, 180],
           xlim=(0, 10), ylim=(20, 190), notes=[('point', 1.01325, b1, ''), ('point', 2, b2, '')], legend_xy=(420, 330))
assert abs(tsat(200000) - 273.15 - b2) < 1e-12

nn = [f'{v:.14g}' for v in N]
th_ = f'(T + ({nn[8]}) / (T - {nn[9]}))'
A_ = f'({th_}^2 + {nn[0]} * {th_} + ({nn[1]}))'
B_ = f'(({nn[2]}) * {th_}^2 + {nn[3]} * {th_} + ({nn[4]}))'
C_ = f'({nn[5]} * {th_}^2 + ({nn[6]}) * {th_} + {nn[7]})'
pexpr = f'1000000 * (2 * {C_} / (-{B_} + sqrt({B_}^2 - 4 * {A_} * {C_})))^4'

P('chemistry', 'water-vapor-pressure-calculator', f'''
title: Water Vapor Pressure Calculator (IAPWS-IF97, 0 to 374 °C)
description: Calculate the vapor pressure of water at any temperature from 0 °C to 374 °C, or the boiling point at a pressure, with the IAPWS-IF97 equation.
category: chemistry
{intro("The pressure at which water and its vapor sit in balance climbs steeply with temperature, from 0.6 kPa at the freezing point to more than 22 MPa at the critical point. This water vapor pressure calculator uses the IAPWS-IF97 saturation equation, the industrial standard behind steam tables.",
       "Chemists, HVAC designers and process engineers use it for humidity, NPSH, distillation and boiling point checks.", 'water vapor pressure calculator')}
keywords: [water vapor pressure calculator, vapor pressure of water, saturation pressure of water, boiling point at pressure calculator, saturated steam pressure, water vapour pressure table, iapws if97]
published: {D}
updated: {D}
variables:
  - {{ id: T, label: Water temperature, family: temperature, unit: C, imperialUnit: F, default: {wT:g} }}
  - {{ id: p, label: Vapor pressure (saturation pressure), family: pressure, unit: kPa, imperialUnit: psi, decimals: 4 }}
  - {{ id: y, label: Vapor share of moist air at 1 standard atmosphere, family: percent, unit: '%', decimals: 3 }}
  - {{ id: rv, label: Saturated vapor density (ideal gas) in g/m³, decimals: 3 }}
  - id: st
    label: Range check
    decimals: 0
    bands:
      - {{ max: 0.5, label: 'Below 0 °C: outside the IAPWS-IF97 range (over ice, use a frost point method)', color: '#dc2626' }}
      - {{ max: 1.5, label: 'Within the IAPWS-IF97 saturation range', color: '#16a34a' }}
      - {{ max: 1e9, label: 'Above the critical point (373.946 °C): no liquid and vapor balance exists', color: '#dc2626' }}
equations:
  - p = {pexpr}
  - y = p / 101325
  - rv = p * {MW} / ({RU} * T)
  - st = step(T - 273.15) + step(T - 647.096)
chart: {{ x: T, y: p, from: 0, to: 150 }}
faq:
  - q: Does dissolved salt or another liquid change the result?
    a: "Yes. The equation is for pure water. Dissolved substances lower the vapor pressure, which you can estimate with the Raoult's law calculator, and a mixture with another volatile liquid needs both components."
  - q: Why does the result differ slightly from my old steam table?
    a: "Older tables may come from earlier formulations, and many round to three or four figures. IAPWS-IF97 is the current industrial standard and matches the scientific IAPWS-95 formulation to within a few thousandths of a percent along the saturation line."
related: [chemistry/raoults-law, chemistry/boiling-point-elevation, engineering/npsh-available, engineering/dew-point, physics/latent-heat, engineering/steam-consumption]
''', f'''
## What is the vapor pressure of water at 25 °C?

At {wT:g} °C the IAPWS-IF97 equation gives **{wp / 1000:.4f} kPa**, which is {wmm:.2f} mmHg or {wp / 100:.2f} hPa. That is the pressure of water vapor above liquid water in a closed container once nothing more evaporates. The calculator adds two numbers that follow from it:

- **Vapor share of moist air at 1 atm:** {wp:,.1f} ÷ 101,325 = {wy * 100:.3f}%. Saturated air at room temperature is about 3% water vapor by volume, from a simple ideal gas estimate.
- **Saturated vapor density:** treating the vapor as an ideal gas, ρ = p M ÷ (R T) = {wp:,.1f} × {MW} ÷ ({RU} × {wT + 273.15:.2f}) = **{wrho:.2f} g/m³**, the most water a cubic metre of air can hold at that temperature.

## Where does the equation come from?

IAPWS-IF97, the industrial formulation of the International Association for the Properties of Water and Steam, defines the saturation line with one quadratic in a transformed temperature ϑ:

<p class="formula">ϑ = T + n<sub>9</sub> ÷ (T − n<sub>10</sub>)<br/>A = ϑ² + n<sub>1</sub>ϑ + n<sub>2</sub>, B = n<sub>3</sub>ϑ² + n<sub>4</sub>ϑ + n<sub>5</sub>, C = n<sub>6</sub>ϑ² + n<sub>7</sub>ϑ + n<sub>8</sub><br/>p<sub>s</sub> = [2C ÷ (−B + √(B² − 4AC))]⁴ MPa</p>

T is in kelvin and the ten coefficients come from table 34 of the release, from n<sub>1</sub> = 1167.0521452767 to n<sub>10</sub> = 650.17534844798. The release states the equation covers 273.15 K to the critical temperature of 647.096 K, which is 611.213 Pa to 22.064 MPa. It reproduces the triple point, the normal boiling point and the critical point exactly. The release also tabulates check values such as 3.53658941 kPa at 300 K and 12.3443146 MPa at 600 K; the calculator's equation matches them to every printed figure.

Because the same quadratic can be solved for temperature, the release also gives a backward equation for the boiling point. The calculator does the same job numerically: press × on the temperature and type a pressure.

## How fast does it climb with temperature?

| Temperature (°C) | Vapor pressure (kPa) | (mmHg) | (psia) |
|---|---|---|---|
{tabw}
![Line chart of water vapor pressure on a log scale against temperature from 0 to 374 °C, crossing one standard atmosphere at 100 °C and ending at the critical point, with 25 °C marked](/charts/water-vapor-pressure-vs-temperature.svg)

The two dots mark 25 °C and the critical point at 373.946 °C and 22.064 MPa, where the curve ends. On the log scale the curve is close to a straight line at low temperature and then flattens. Near room temperature one extra degree raises the vapor pressure by {d25:.1f}%; near 100 °C the same degree adds {d100:.1f}%. That is why a few degrees of error in a humidity or NPSH calculation matter more on a cool day than you might expect.

## At what temperature does water boil under pressure?

Water boils when its vapor pressure equals the pressure above it. At 101.325 kPa that is {b1:.2f} °C, the normal boiling point that the release says the equation reproduces exactly. In a vessel at 2 bar absolute the boiling point rises to **{b2:.2f} °C**, and at {alt / 1000:g} kPa absolute, a low pressure you might meet in a vacuum evaporator or high in the mountains, it drops to {balt:.1f} °C.

![Line chart of the boiling point of water in degrees Celsius against absolute pressure from 0.05 to 10 bar, with 1 atm and 2 bar marked](/charts/water-boiling-point-vs-pressure.svg)

The dots mark 1 standard atmosphere and 2 bar. The chart shows the boiling point rising quickly below 2 bar and then more slowly. Each extra bar near 9 bar buys only a few degrees.

## What trips people up?

- **Gauge pressure.** The saturation curve uses absolute pressure. A boiler at 2 barg is at about 3 bar absolute, not 2.
- **Ice.** Below 0 °C water vapor over ice has a different, lower pressure, and IAPWS-IF97 does not cover it.
- **The critical point.** Above 373.946 °C there is no boiling at all; the calculator flags it.
- **Ideal gas density at high pressure.** The g/m³ figure assumes an ideal gas, which is fine near room temperature and poor near the critical point.
''')

print(len(DONE), 'pages:', ' '.join(DONE))
