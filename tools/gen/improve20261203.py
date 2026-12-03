"""Part B (2026-12-03): improve 3 of the oldest engineering pages (published 2026-10-28, last improved 2026-11-15):
engineering/vertical-tank-volume, engineering/water-hammer, engineering/instrument-accuracy.
Formulas and FAQ figures re-verified below; descriptions rewritten keyword-first at 120-160 chars without dashes;
old en/em dashes in FAQs and body replaced; one new computed practical section and one new FAQ per page.
Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit, BASE
U = '2026-12-03'
EN, EM = chr(0x2013), chr(0x2014)
g0 = 9.80665


def faq_fix(cid, pairs):
    """Replace old dashed text inside FAQ answers (front matter) with plain wording."""
    p = os.path.join(BASE, cid + '.mdx')
    s = open(p).read()
    for a, b in pairs:
        assert s.count(a) == 1, (cid, a)
        s = s.replace(a, b)
    open(p, 'w').write(s)


# ---------------------------------------------------------------- Vertical tank volume
D, H, h = 3.0, 5.0, 3.2
A = math.pi * D ** 2 / 4
assert abs(A * 1000 - 7068.6) < 0.1 and round(A * h * 1000) == 22619 and round(A * H * 1000) == 35343
# shell expansion of a carbon steel tank: area grows by (1 + alpha dT)^2
alpha = 12e-6
rows = ''
for T in (0, 20, 40, 60, 80):
    f = (1 + alpha * (T - 20)) ** 2
    dV = A * h * 1000 * (f - 1)
    rows += f"| {T} °C | {f:.5f} | {dV:+,.1f} L |\n".replace('+-', chr(0x2212)).replace('-', chr(0x2212))
f60 = (1 + alpha * 40) ** 2
dV60 = A * h * 1000 * (f60 - 1)
assert abs(dV60 - 21.7) < 0.1
# bias from a 10 mm level error
e10 = A * 10  # litres for 10 mm (A in m2 -> L per mm = A)
faq_fix('engineering/vertical-tank-volume', [
    ('No ' + EM + ' it covers the cylindrical part.', 'No, it covers the cylindrical part.'),
    ('the 4' + EN + '20 mA signal', 'the 4-20 mA signal'),
    ('strapping factor ' + EM + ' multiply any', 'strapping factor. Multiply any'),
])
edit('engineering/vertical-tank-volume', date=U,
     description='Vertical tank volume calculator: turn the liquid level in a cylindrical tank into litres, with total capacity, percent full and litres per mm.',
     replace=[('needs liquid density ' + EM + ' see the', 'needs liquid density; see the'),
              ('affected by vapour and foam ' + EM + ' see the', 'affected by vapour and foam; see the')],
     body_add=f'''## Hot product and shell expansion

A steel shell grows with temperature, so a tank strapped at 20 °C holds a little more when it is hot. The cross-section scales with (1 + α ΔT)², where α is about 12 × 10⁻⁶ per °C for carbon steel. For the default 3 m tank at 3.2 m level:

| Shell temperature | Area factor | Change in the 22,619 L reading |
|---|---|---|
{rows}
At 60 °C the true volume is about {dV60:.0f} L more than the cold table shows, roughly 2 mm of level. Custody transfer tanks apply this shell correction; for process inventory it is usually smaller than the gauge error, since a 10 mm level error is already {e10:.0f} L in this tank.
''',
     faq_add=[('How much does a 10 mm level error matter in a vertical tank?',
               f'It equals the litres per mm times 10. In a 3 m diameter tank that is {e10:.0f} L, so a radar gauge good to ±2 mm reads the inventory to about ±{A * 2:.0f} L.')],
     min_words=600)

# ---------------------------------------------------------------- Water hammer
rho, a, dv, L = 1000.0, 1200.0, 2.0, 500.0
dP = rho * a * dv / 1e5
dH = a * dv / g0
tc = 2 * L / a
assert abs(dP - 24) < 1e-9 and abs(dH - 244.7) < 0.1 and abs(tc - 0.8333) < 1e-3
# Korteweg check of the FAQ figures (E steel 207 GPa, PVC 3 GPa, D/e = 50)
K = 2.19e9
a_st = math.sqrt((K / rho) / (1 + K / 207e9 * 50))
a_pvc = math.sqrt((K / rho) / (1 + K / 3e9 * 50))
assert abs(a_st - 1197) < 1 and abs(a_pvc - 242) < 1
assert abs(2 * L * dv / (g0 * 5) - 40.8) < 0.1
# pump trip: velocity of 1.5 m/s in a 2 km rising main, steel vs HDPE
trip = ''
for name, aw in (('Steel', 1200), ('Ductile iron', 1100), ('PVC', 400), ('HDPE', 300)):
    trip += f"| {name} | {aw:,} m/s | {aw * 1.5 / g0:.0f} m | {aw * 1.5 * 1000 / 1e5:.1f} bar | {2 * 2000 / aw:.1f} s |\n"
faq_fix('engineering/water-hammer', [
    ('ΔP = ρ × a × Δv ' + EM + ' the pressure rise', 'ΔP = ρ × a × Δv, the pressure rise'),
    ('a surge of about 24 bar ' + EM + ' often more', 'a surge of about 24 bar, often more'),
])
edit('engineering/water-hammer', date=U,
     description='Water hammer calculator using the Joukowsky equation: surge pressure and head from a fast valve closure or pump trip, plus critical closure time.',
     replace=[('| Steel | 1,000' + EN + '1,400 m/s |', '| Steel | 1,000 to 1,400 m/s |'),
              ('| Ductile iron | 1,000' + EN + '1,300 m/s |', '| Ductile iron | 1,000 to 1,300 m/s |'),
              ('| Concrete | 900' + EN + '1,200 m/s |', '| Concrete | 900 to 1,200 m/s |'),
              ('| PVC | 300' + EN + '500 m/s |', '| PVC | 300 to 500 m/s |'),
              ('| HDPE | 200' + EN + '400 m/s |', '| HDPE | 200 to 400 m/s |')],
     body_add=f'''## Pump trip on a rising main

When a pump trips, the column of water in the discharge line decelerates almost at once, giving a down-surge first and an up-surge when the column returns. The table shows the Joukowsky head for a 1.5 m/s flow stopping in a 2 km rising main, with the return time 2L/a for each pipe material:

| Pipe | Wave speed | Head change | Pressure change | 2L/a |
|---|---|---|---|---|
{trip}
A pump with a low inertia stops in well under 2L/a, so the full value applies. If the down-surge takes the pressure below vapour pressure at a high point, the column separates; that is why rising mains with a high point near the pump often need an air vessel or a surge tank rather than a slow-closing valve.
''',
     faq_add=[('Why does plastic pipe give a smaller water hammer surge?',
               f'The pressure wave travels more slowly in a flexible wall. With D/e = 50, water in PVC has a wave speed near {a_pvc:.0f} m/s against about {a_st:,.0f} m/s in steel, so the same 2 m/s stop gives roughly {rho * a_pvc * 2 / 1e5:.1f} bar instead of {rho * a_st * 2 / 1e5:.1f} bar. The surge also takes longer to return, so the critical closure time is longer.')],
     min_words=600)

# ---------------------------------------------------------------- Instrument accuracy
lo, hi, rd, acc = 0.0, 100.0, 25.0, 0.005
err = acc * (hi - lo)
ar = err / rd
assert err == 0.5 and abs(ar - 0.02) < 1e-12
# re-ranging: 0.065% of span + 0.01% of URL on a 250 mbar URL sensor
url = 250.0
rr = ''
for span in (250, 100, 50, 25, 10):
    e = 0.065 / 100 * span + 0.01 / 100 * url
    rr += f"| 0 to {span} mbar | {url / span:.0f}:1 | ±{e:.4f} mbar | ±{e / span * 100:.3f}% |\n"
e10 = 0.065 / 100 * 10 + 0.01 / 100 * url
faq_fix('engineering/instrument-accuracy', [
    ('±0.5% of a 0' + EN + '100 span', '±0.5% of a 0 to 100 span'),
    ('% of the new span ' + EM + ' check the turndown', '% of the new span, so check the turndown'),
])
edit('engineering/instrument-accuracy', date=U,
     description='Instrument accuracy calculator: convert % of span, % of full scale and % of reading, and find the real error band at any reading in the range.',
     replace=[('(0' + EN + '100 range)', '(0 to 100 range)'),
              ('| ±0.04' + EN + '0.1% of span |', '| ±0.04 to 0.1% of span |'),
              ('| ±0.2' + EN + '0.5% of reading |', '| ±0.2 to 0.5% of reading |'),
              ('| ±0.75' + EN + '1% of reading |', '| ±0.75 to 1% of reading |'),
              ('| ±1' + EN + '2% of full scale |', '| ±1 to 2% of full scale |'),
              ('sum of squares ' + EM + ' not a simple sum.', 'sum of squares, not a simple sum.')],
     body_add=f'''## Turndown and the URL term

Many smart DP transmitters quote accuracy as a % of the calibrated span plus a small % of the sensor's upper range limit (URL). The table uses ±0.065% of span + 0.01% of URL for a 250 mbar sensor:

| Calibrated range | Turndown | Error band | As % of span |
|---|---|---|---|
{rr}
At 25:1 the URL term dominates and the error is ±{e10 / 10 * 100:.3f}% of span, about four times the headline figure. If a small span is needed for most of the life of the loop, a sensor with a lower URL gives better accuracy than a heavily turned-down one.
''',
     faq_add=[('Why does accuracy get worse when a transmitter is turned down?',
               f'Part of the specification is tied to the sensor upper range limit, which does not shrink with the span. With ±0.065% of span plus 0.01% of a 250 mbar URL, a 0 to 10 mbar range has an error of ±{e10:.4f} mbar, or ±{e10 / 10 * 100:.3f}% of span.')],
     min_words=600)

print('improved', 3)
