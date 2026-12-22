"""Batch daily/2026-12-22 (goes live 2026-12-22 at 07:30 IST): 2 calculators.
Engineering (Type K thermocouple mV to temperature with cold junction compensation, NIST ITS-90 polynomials) and
statistics (linear regression with standard errors, confidence and prediction intervals from pasted x, y pairs).
Every table, figure and worked example is computed here from the calculator defaults.
Shapes: data led, ending on field slips with their computed size (thermocouple);
explainer, ending on advice about when a straight line is the wrong tool (regression).

Sources opened in this run:
- NIST ITS-90 Thermocouple Database, inverse functions (its90.nist.gov/InvFunctions): Type K d0..d9 for -200 to 0 C
  (-5.891 to 0 mV), 0 to 500 C (0 to 20.644 mV), 500 to 1372 C (20.644 to 54.886 mV); stated errors -0.02/0.04,
  -0.05/0.04, -0.05/0.06 C. Reference functions page (its90.nist.gov/RefFunctions): Type K forward ranges -270 to 0 and
  0 to 1372 C with the exponential term a0 exp(a1 (t - a2)^2), a2 = 126.9686 (coefficients shown to 3 figures).
- Omega Engineering z198-201 (ITS-90 polynomials, E in microvolts): Type K forward coefficients in full; they agree
  with the NIST figures to the 3 figures NIST's page showed. The resulting E(t) reproduces NIST's inverse range limits
  (-5.891, 20.644 and 54.886 mV) and round trips through the inverse within NIST's stated error.
- TC Direct, thermocouple tolerances to IEC 60584-1: Type K class 1 +-1.5 C (-40 to 375 C), +-0.004|t| (375 to 1000 C);
  class 2 +-2.5 C (-40 to 333 C), +-0.0075|t| (333 to 1200 C). SAB Broeckskes (DIN EN 60584) agrees.
- OpenStax Introductory Statistics 12.3 and 12.5: third exam (x) and final exam (y) data, n = 11; y = -173.51 + 4.83x,
  r = 0.6631, r^2 = 0.4397, calculator s = 16.41237711; prediction 179.08 at x = 73; warning against x = 50 and x = 90
  outside the 65 to 75 range of the data.
- Penn State STAT 501 Lesson 3: CI and PI formulas (PI has the extra 1 +); both narrowest at x-bar; PI depends strongly
  on normal errors; okay when xh is within the scope of the model.
- NIST/SEMATECH e-Handbook 4.5.1.1: confidence level most often 0.95; point estimate alone not enough for decisions.
"""
import sys, math, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from page import page
from ib import intro as _intro
from svgchart import line_chart
D = '2026-12-22'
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


def step(x):
    return 1 if x > 1e-9 else 0


def poly(c, x):
    return sum(a * x ** i for i, a in enumerate(c))


def horner(c, v):
    """Expression string for c0 + c1 v + ... in Horner form."""
    s = f'{c[-1]:.10g}'
    for a in reversed(c[:-1]):
        s = f'{a:.10g} + {v} * ({s})'
    return '(' + s + ')'


# ---------------------------------------------------------------- Type K thermocouple
# forward, microvolts (Omega z198-201, NIST ITS-90)
CN = [0, 39.450128025, 2.3622373598e-2, -3.2858906784e-4, -4.9904828777e-6, -6.7509059173e-8, -5.7410327428e-10,
      -3.1088872894e-12, -1.0451609365e-14, -1.9889266878e-17, -1.6322697486e-20]
CP = [-17.600413686, 38.921204975, 1.8558770032e-2, -9.9457592874e-5, 3.1840945719e-7, -5.6072844889e-10,
      5.6075059059e-13, -3.2020720003e-16, 9.7151147152e-20, -1.2104721275e-23]
A0, A1, A2 = 118.5976, -1.183432e-4, 126.9686
# inverse, E in mV -> deg C (NIST InvFunctions)
D1 = [0, 2.5173462E+01, -1.1662878E+00, -1.0833638E+00, -8.9773540E-01, -3.7342377E-01, -8.6632643E-02,
      -1.0450598E-02, -5.1920577E-04]
D2 = [0, 2.508355E+01, 7.860106E-02, -2.503131E-01, 8.315270E-02, -1.228034E-02, 9.804036E-04, -4.413030E-05,
      1.057734E-06, -1.052755E-08]
D3 = [-1.318058E+02, 4.830222E+01, -1.646031E+00, 5.464731E-02, -9.650715E-04, 8.802193E-06, -3.110810E-08]


def EK(t):
    """mV at t deg C, engine semantics."""
    s = step(t)
    return s * (poly(CP, t) + A0 * math.exp(A1 * (t - A2) ** 2)) / 1000 + (1 - s) * poly(CN, t) / 1000


def TK(e):
    s1, s2 = step(e), step(e - 20.644)
    return (1 - s1) * poly(D1, e) + s1 * (1 - s2) * poly(D2, e) + s2 * poly(D3, e)


for t, e in ((-200, -5.891), (500, 20.644), (1372, 54.886)):
    assert abs(EK(t) - e) < 0.0006, (t, EK(t))
rt = max(abs(TK(EK(t / 10)) - t / 10) for t in range(-2000, 13721))
assert rt < 0.06, rt
sens = lambda t: (EK(t + 0.5) - EK(t - 0.5)) * 1000      # microvolts per deg C

tEm, tTc = 16.0, 25.0
Ecj = EK(tTc)
Et = tEm + Ecj
Th = TK(Et)
T0 = TK(tEm)
print('tc', Ecj, Et, Th, T0)

# engine expressions (inputs in SI: Em in V, Tcj in K)
tc_ = '(Tcj - 273.15)'
e_fwd = (f'step({tc_}) * ({horner(CP, tc_)} + {A0:g} * exp({A1:g} * ({tc_} - {A2:g})^2)) / 1e6'
         f' + (1 - step({tc_})) * {horner(CN, tc_)} / 1e6')
e_ = '(Et * 1000)'
t_inv = (f'273.15 + (1 - step({e_})) * {horner(D1, e_)} + step({e_}) * (1 - step({e_} - 20.644)) * {horner(D2, e_)}'
         f' + step({e_} - 20.644) * {horner(D3, e_)}')
t0_inv = t_inv.replace('Et * 1000', 'Em * 1000')

# table of common temperatures
temps = [-200, -100, -40, 0, 25, 100, 200, 300, 400, 500, 600, 800, 1000, 1200, 1372]
tab1 = ''.join(f'| {t:g} | {EK(t):.3f} | {sens(t):.1f} |\n' for t in temps)
smax = max(range(0, 1373), key=sens)
smin_hi = sens(1372)

# figure 1: linear conversion error, chord 0 to 1000 C
chord = EK(1000) / 1000           # mV per deg C
lin = lambda t: EK(t) / chord
ts = list(range(0, 1201, 5))
errs = [(t, lin(t) - t) for t in ts]
emax = max(errs, key=lambda p: abs(p[1]))
cls2 = lambda t: 2.5 if t <= 333 else 0.0075 * abs(t)
inside = [t for t, e in errs if abs(e) <= cls2(t)]
line_chart('type-k-thermocouple-linear-conversion-error',
           f'One straight line through 0 and 1000 °C misreads a Type K by up to {abs(emax[1]):.0f} °C',
           'True hot junction temperature (°C)', 'Error of the straight line reading (°C)',
           [(f'Straight line, {chord * 1000:.2f} µV/°C', errs),
            ('IEC 60584 class 2 tolerance (±)', [(t, cls2(t)) for t in ts]),
            ('', [(t, -cls2(t)) for t in ts])], colors=['#2563eb', '#16a34a', '#16a34a'],
           xticks=[0, 200, 400, 600, 800, 1000, 1200], yticks=[-15, -10, -5, 0, 5, 10], xlim=(0, 1200), ylim=(-18, 10),
           notes=[('hline', 0, '')], legend_xy=(90, 290))
assert max(e for _, e in errs) < 10 and min(e for _, e in errs) > -18
pk = max(errs, key=lambda p: p[1])
lo = min([p for p in errs if p[0] <= 1000], key=lambda p: p[1])
over = [t for t, e in errs if t <= 1000 and abs(e) > cls2(t)]
print('lin', chord, emax, pk)

# figure 2: sensitivity
st = list(range(-200, 1373, 4))
line_chart('type-k-thermocouple-sensitivity',
           'Type K sensitivity: microvolts per degree across its range',
           'Hot junction temperature (°C)', 'Seebeck coefficient dE/dt (µV/°C)',
           [('Type K, NIST ITS-90 reference function', [(t, sens(t)) for t in st])],
           xticks=[-200, 0, 200, 400, 600, 800, 1000, 1200, 1372], yticks=[10, 20, 30, 40, 50], xlim=(-200, 1372), ylim=(10, 50),
           notes=[('vline', 25, f'25 °C: {sens(25):.1f} µV/°C')], legend_xy=(330, 300))
assert abs(sens(25) - 40.5) < 0.1

# field slips at the example
# 1 cold junction ignored
s1 = T0 - Th
# 2 copper wire from a 40 C junction box: instrument compensates 25 C but the cold junction is really at 40 C
Ebox = EK(Th) - EK(40.0)
s2 = TK(Ebox + EK(25.0)) - Th
# 3 cold junction sensor reads 3 C high
s3 = TK(tEm + EK(28.0)) - Th
# 4 straight line 40.5 uV/C conversion with CJC added in degrees
s4 = tTc + tEm / (sens(25) / 1000) - Th
slips = [('Cold junction ignored (reading the 16.000 mV alone)', f'{T0:.1f}', s1),
         ('Copper wire from a junction box at 40 °C, CJC at 25 °C', f'{Th + s2:.1f}', s2),
         ('Cold junction sensor reading 3 °C high', f'{Th + s3:.1f}', s3),
         (f'Fixed {sens(25):.1f} µV/°C slope instead of the NIST curve', f'{Th + s4:.1f}', s4)]
tab2 = ''.join(f'| {a} | {b} °C | {c:+.1f} °C |\n' for a, b, c in slips)
print('slips', [round(x[2], 2) for x in slips])
cl2 = 0.0075 * Th

P('engineering', 'thermocouple-mv-to-temperature-calculator', f'''
title: Thermocouple mV to Temperature Calculator (Type K)
description: Convert a Type K thermocouple millivolt reading to temperature with the NIST ITS-90 polynomials, including cold junction compensation.
category: engineering
{intro("A thermocouple only reports the temperature difference between its two junctions, as a few millivolts. This thermocouple mV to temperature calculator adds the voltage of the cold junction, then converts the total with the NIST ITS-90 Type K polynomials, the same ones behind the printed tables.",
       "Instrument technicians use it to check a transmitter or PLC reading against a millivolt measurement at the terminals, and students use it to see why [cold junction compensation](ib:cold-junction-compensation-in-thermocouple) matters.", 'thermocouple mv to temperature calculator')}
keywords: [thermocouple mv to temperature calculator, type k thermocouple mv to temperature, thermocouple millivolt to temperature, type k thermocouple table, cold junction compensation calculator, nist its-90 thermocouple polynomial, thermocouple voltage to temperature]
published: {D}
updated: {D}
variables:
  - {{ id: Em, label: Measured thermocouple voltage, family: voltage, unit: mV, default: {tEm:g}, help: 'The voltage at the instrument terminals, where the thermocouple or its extension wire meets copper. It can be negative if the hot junction is colder than the terminals.' }}
  - {{ id: Tcj, label: Cold junction (terminal) temperature, family: temperature, unit: C, imperialUnit: F, default: {tTc:g}, help: 'The temperature of the terminals where the thermocouple wires end. 0 °C means an ice bath reference.' }}
  - {{ id: Ecj, label: Voltage the cold junction would add (from 0 °C), family: voltage, unit: mV, decimals: 4 }}
  - {{ id: Et, label: Total voltage referred to 0 °C, family: voltage, unit: mV, decimals: 4 }}
  - {{ id: T, label: Hot junction temperature, family: temperature, unit: C, imperialUnit: F, decimals: 2 }}
  - {{ id: T0, label: Reading without cold junction compensation, family: temperature, unit: C, imperialUnit: F, decimals: 2 }}
  - {{ id: dT, label: Error if the cold junction is ignored, family: tempdiff, unit: K, imperialUnit: F, decimals: 2 }}
equations:
  - Ecj = {e_fwd}
  - Et = Em + Ecj
  - T = {t_inv}
  - T0 = {t0_inv}
  - dT = T - T0
chart: {{ x: Em, y: T, from: -5, to: 54 }}
faq:
  - q: Does it work for Type J, T or other thermocouples?
    a: "No. Each type has its own alloy pair and its own NIST polynomials, so a Type K conversion applied to a Type J voltage gives the wrong temperature. Use this page only for Type K (chromel and alumel)."
  - q: My meter already compensates the cold junction. What should I enter?
    a: "If the meter shows a temperature, it has done the whole job. If you measured raw millivolts with an ordinary multimeter, there is no compensation in that number, so enter the terminal temperature as the cold junction."
related: [electronics/thermocouple-amplifier-gain-calculator, engineering/pt100-resistance, engineering/rtd-lead-wire-error, engineering/4-20ma-scaling, engineering/sensor-response-time, math/linear-interpolation]
''', f'''
## Type K millivolts at common temperatures

Every number below comes from the NIST ITS-90 reference function for Type K, with the cold junction at 0 °C. The third column is the slope of the curve, the Seebeck coefficient, in microvolts per degree.

| Temperature (°C) | EMF (mV) | Sensitivity (µV/°C) |
|---|---|---|
{tab1}
These values match the range limits NIST prints with its inverse polynomials: −5.891 mV at −200 °C, 20.644 mV at 500 °C and 54.886 mV at 1372 °C. If your reading falls outside −5.891 to 54.886 mV, it is outside what the Type K functions cover and the result is not valid.

![Line chart of the Type K Seebeck coefficient from −200 to 1372 °C, rising from about 15 µV/°C at −200 °C to about 42 µV/°C between 400 and 600 °C, then falling to about 34 µV/°C at 1372 °C](/charts/type-k-thermocouple-sensitivity.svg)

The sensitivity is anything but constant. It peaks near {smax} °C at {sens(smax):.1f} µV/°C, has a small dip around 200 °C, and drops to {smin_hi:.1f} µV/°C at the top of the range. Below zero it falls away steeply, which is why a millivolt of error costs far more degrees at −200 °C than at 500 °C.

## A straight line is not good enough

A tempting shortcut is to divide the millivolts by one fixed slope. The chart uses the chord from 0 to 1000 °C, {chord * 1000:.2f} µV/°C, which is exact at both ends.

![Line chart of the error made by converting Type K millivolts with one fixed slope of {chord * 1000:.2f} µV/°C, from 0 to 1200 °C, with the error swinging from about {lo[1]:.0f} °C near {lo[0]} °C to about +{pk[1]:.0f} °C near {pk[0]} °C and growing fast above 1000 °C, with the IEC 60584 class 2 tolerance band drawn for comparison](/charts/type-k-thermocouple-linear-conversion-error.svg)

Between the two exact points the shortcut reads {abs(lo[1]):.1f} °C low near {lo[0]} °C and {pk[1]:.1f} °C high near {pk[0]} °C, and past 1000 °C it falls away, to {errs[-1][1]:.1f} °C at 1200 °C. Compare that with the sensor itself: TC Direct's table for IEC 60584-1 gives a class 2 Type K tolerance of ±2.5 °C up to 333 °C and ±0.0075 × |t| above it, and class 1 is ±1.5 °C up to 375 °C. The straight line breaks the class 2 limit at {len(over)} of the {len([1 for t, _ in errs if t <= 1000])} points we checked between 0 and 1000 °C, so the arithmetic alone could be the largest error in the loop. Removing that error is the job of the polynomials.

## Reading 16.000 mV with the terminals at 25 °C

The defaults describe a common bench check: a multimeter across the thermocouple terminals shows 16.000 mV, and the terminal block sits at 25 °C.

1. Voltage the cold junction hides: E(25 °C) = **{Ecj:.4f} mV**, from the forward reference function.
2. Total voltage as if the cold junction were at 0 °C: 16.000 + {Ecj:.4f} = **{Et:.4f} mV**.
3. That total falls in NIST's 0 to 20.644 mV band, so the second inverse polynomial applies and gives **{Th:.2f} °C**.

Reading the 16.000 mV directly would give {T0:.2f} °C, which is {Th - T0:.2f} °C low. The error is close to the terminal temperature itself, a little less because the curve is steeper at {Th:.0f} °C than at 25 °C. Note that you add voltages, not degrees.

## The two polynomials behind the result

<p class="formula">E = Σ c<sub>i</sub> t<sup>i</sup> + a<sub>0</sub> e<sup>a<sub>1</sub>(t − 126.9686)²</sup> &nbsp;&nbsp; t = Σ d<sub>i</sub> E<sup>i</sup></p>

The first, the reference function, turns a temperature into millivolts. For Type K above 0 °C it carries an extra exponential term. NIST lists coefficients c<sub>0</sub> to c<sub>10</sub> for −270 to 0 °C and c<sub>0</sub> to c<sub>9</sub> for 0 to 1372 °C. The calculator uses it only for the cold junction.

The second, the inverse function, turns the total millivolts back into temperature. NIST gives it in three bands, −5.891 to 0 mV, 0 to 20.644 mV and 20.644 to 54.886 mV, each a polynomial of order 8 or 9. It is an approximation of the reference function, accurate to within −0.05 to +0.06 °C by NIST's own figures. We fed every tenth of a degree from −200 to 1372 °C through both functions and the largest round trip error was {rt:.3f} °C.

## Small slips, large errors at {Th:.0f} °C

Each row changes one thing in the worked example and shows what the instrument would then report against the true {Th:.2f} °C.

| What went wrong | Reported | Error |
|---|---|---|
{tab2}
For scale, the class 2 tolerance at this temperature is ±{cl2:.1f} °C. The junction box case is the one that hides best: the cold junction is wherever the thermocouple alloy ends, so plain copper run from a warm box moves it away from the compensating sensor. Run [thermocouple extension wire](ib:thermocouple-extension-wire) of the matching type all the way to the instrument, and [check the polarity](ib:thermocouple-polarity-identification) at each joint, because a reversed pair of extension leads at a warm box adds its own error.
''')

# ---------------------------------------------------------------- linear regression
X = [65, 67, 71, 71, 66, 75, 67, 70, 71, 69, 69]
Y = [175, 133, 185, 163, 126, 198, 153, 163, 159, 151, 159]


def tcdf(t, v, N=4000):
    c = math.exp(math.lgamma((v + 1) / 2) - math.lgamma(v / 2)) / math.sqrt(math.pi)
    b = math.atan(abs(t) / math.sqrt(v))
    h = b / N
    f = lambda a: math.cos(a) ** (v - 1)
    s = f(0) + f(b) + sum((4 if i % 2 else 2) * f(i * h) for i in range(1, N))
    a = c * s * h / 3
    return 0.5 + a if t >= 0 else 0.5 - a


def tinv(p, v):
    lo, hi = -1e3, 1e3
    for _ in range(200):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if tcdf(m, v) < p else (lo, m)
    return (lo + hi) / 2


def fit(x, y, cl=0.95):
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    m = sxy / sxx
    c = my - m * mx
    sse = syy - m * sxy
    se = math.sqrt(sse / (n - 2))
    tc = tinv(1 - (1 - cl) / 2, n - 2)
    return dict(n=n, mx=mx, my=my, sxx=sxx, syy=syy, sxy=sxy, m=m, c=c, sse=sse, se=se, sm=se / math.sqrt(sxx),
                sc=se * math.sqrt(1 / n + mx ** 2 / sxx), r2=sxy ** 2 / (sxx * syy), tc=tc)


F = fit(X, Y)
assert abs(F['c'] + 173.513363) < 1e-5 and abs(F['m'] - 4.827394209) < 1e-8
assert abs(F['se'] - 16.41237711) < 1e-7 and abs(F['r2'] - 0.4396931104) < 1e-9
assert abs(tinv(0.975, 9) - 2.262) < 0.0005


def band(x0, f=F):
    yh = f['c'] + f['m'] * x0
    k = 1 / f['n'] + (x0 - f['mx']) ** 2 / f['sxx']
    return yh, f['tc'] * f['se'] * math.sqrt(k), f['tc'] * f['se'] * math.sqrt(1 + k)


rx0 = 73
yh, hc, hp = band(rx0)
print('reg', F, yh, hc, hp)
rnd = -173.51 + 4.83 * 73
assert abs(rnd - 179.08) < 0.005
mlo, mhi = F['m'] - F['tc'] * F['sm'], F['m'] + F['tc'] * F['sm']

# interval table
rows = ''
for x0 in (60, 65, F['mx'], 73, 75, 80, 90):
    a, b, c = band(x0)
    where = 'outside the data' if not 65 <= x0 <= 75 else ('mean of x' if x0 == F['mx'] else 'inside the data')
    rows += f"| {x0:.2f} ({where}) | {a:.1f} | {a - b:.1f} to {a + b:.1f} | {a - c:.1f} to {a + c:.1f} |\n" if x0 == F['mx'] else \
        f"| {x0:g} ({where}) | {a:.1f} | {a - b:.1f} to {a + b:.1f} | {a - c:.1f} to {a + c:.1f} |\n"
w_mean = 2 * band(F['mx'])[1]
w_90 = 2 * band(90)[1]

xs = [55 + i * 0.25 for i in range(0, 121)]
line_chart('linear-regression-confidence-prediction-bands',
           'The prediction band stays wide; the confidence band pinches at the mean',
           'Third exam score x (out of 80)', 'Final exam score y (out of 200)',
           [('Fitted line', [(x, band(x)[0]) for x in xs]),
            ('95% confidence band (mean y)', [(x, band(x)[0] + band(x)[1]) for x in xs]),
            ('', [(x, band(x)[0] - band(x)[1]) for x in xs]),
            ('95% prediction band (one new y)', [(x, band(x)[0] + band(x)[2]) for x in xs]),
            ('', [(x, band(x)[0] - band(x)[2]) for x in xs])],
           xticks=[55, 60, 65, 70, 75, 80, 85], yticks=[50, 100, 150, 200, 250, 300], xlim=(55, 85), ylim=(40, 300),
           notes=[('vline', 65, 'data from 65'), ('vline', 75, 'to 75')], legend_xy=(86, 64), dots=list(zip(X, Y)),
           colors=['#2563eb', '#16a34a', '#16a34a', '#9333ea', '#9333ea'])
assert abs(band(73)[0] - yh) < 1e-12

res = [(a, b - (F['c'] + F['m'] * a)) for a, b in zip(X, Y)]
big = max(res, key=lambda p: abs(p[1]))
line_chart('linear-regression-residual-plot',
           'Residuals of the exam score fit: one point stands apart',
           'Third exam score x', 'Residual y − ŷ (final exam points)',
           [], xticks=[64, 66, 68, 70, 72, 74, 76], yticks=[-40, -20, 0, 20, 40], xlim=(64, 76), ylim=(-45, 45),
           notes=[('hline', 2 * F['se'], f"+2s = {2 * F['se']:.1f}"), ('hline', -2 * F['se'], f"−2s = {-2 * F['se']:.1f}"),
                  ('hline', 0, ''), ('point', big[0], big[1], f'({big[0]}, {Y[X.index(big[0])]}): {big[1]:+.1f}')],
           dots=res)
assert abs(big[1]) > 2 * F['se']
FN = fit([a for a in X if a != big[0]], [b for a, b in zip(X, Y) if a != big[0]])
default = ', '.join(f'{x:g} {y:g}' for x, y in zip(X, Y))

P('statistics', 'linear-regression-calculator', f'''
title: Linear Regression Calculator (Least Squares Line)
description: Paste x and y pairs to fit a least squares line. Get slope, intercept, r squared, standard errors, and confidence and prediction intervals.
category: statistics
{intro("Linear regression fits the straight line that keeps the squared vertical gaps from the points as small as possible. This linear regression calculator takes x and y pairs pasted from a spreadsheet and returns the slope, intercept and r squared, their standard errors, and a predicted y with its confidence and prediction intervals.",
       "Students check homework with it, and engineers and analysts use it to build calibration lines and to see how far they can trust a prediction.", 'linear regression calculator')}
keywords: [linear regression calculator, least squares regression line calculator, line of best fit calculator, regression equation calculator, prediction interval calculator, standard error of slope, confidence interval regression, simple linear regression]
published: {D}
updated: {D}
dataset:
  label: Your data as x y pairs (x first, then its y)
  default: '{default}'
  placeholder: 'e.g. 1 2.1, 2 3.9, 3 6.2'
  help: 'Copy two columns from a spreadsheet and paste them here, x in the left column and y in the right. At least 3 pairs are needed, and the count of numbers must be even.'
variables:
  - {{ id: x0, label: x value to predict y at, default: {rx0:g} }}
  - id: cl
    label: Confidence level
    default: 0.95
    options:
      - {{ label: '90%', value: 0.9 }}
      - {{ label: '95%', value: 0.95 }}
      - {{ label: '99%', value: 0.99 }}
  - {{ id: m, label: Slope b, decimals: 6 }}
  - {{ id: c, label: Intercept a, decimals: 6 }}
  - {{ id: r2, label: Coefficient of determination r², decimals: 4 }}
  - {{ id: n, label: Number of pairs n }}
  - {{ id: se, label: Residual standard error s, decimals: 4 }}
  - {{ id: sm, label: Standard error of the slope, decimals: 4 }}
  - {{ id: sc, label: Standard error of the intercept, decimals: 4 }}
  - {{ id: tc, label: Critical t value (n − 2 degrees of freedom), decimals: 4 }}
  - {{ id: mlo, label: Slope, lower confidence limit, decimals: 4 }}
  - {{ id: mhi, label: Slope, upper confidence limit, decimals: 4 }}
  - {{ id: yh, label: Predicted y at x, decimals: 4 }}
  - {{ id: cil, label: Mean y at x, lower confidence limit, decimals: 3 }}
  - {{ id: cih, label: Mean y at x, upper confidence limit, decimals: 3 }}
  - {{ id: pil, label: One new y at x, lower prediction limit, decimals: 3 }}
  - {{ id: pih, label: One new y at x, upper prediction limit, decimals: 3 }}
  - id: ext
    label: x inside the range of your data (0) or outside (1)
    decimals: 0
    bands:
      - {{ max: 0.5, label: 'Inside the data: interpolation', color: '#16a34a' }}
      - {{ max: 1e12, label: 'Outside the data: extrapolation, treat with care', color: '#ea580c' }}
equations:
  - m = data_slope
  - c = data_icept
  - r2 = data_sxy^2 / (data_sxx * data_syy)
  - n = data_pairs
  - se = sqrt((data_syy - m * data_sxy) / (n - 2))
  - sm = se / sqrt(data_sxx)
  - sc = se * sqrt(1 / n + data_xbar^2 / data_sxx)
  - tc = tinv(1 - (1 - cl) / 2, n - 2)
  - mlo = m - tc * sm
  - mhi = m + tc * sm
  - yh = c + m * x0
  - cil = yh - tc * se * sqrt(1 / n + (x0 - data_xbar)^2 / data_sxx)
  - cih = yh + tc * se * sqrt(1 / n + (x0 - data_xbar)^2 / data_sxx)
  - pil = yh - tc * se * sqrt(1 + 1 / n + (x0 - data_xbar)^2 / data_sxx)
  - pih = yh + tc * se * sqrt(1 + 1 / n + (x0 - data_xbar)^2 / data_sxx)
  - ext = step(data_xmin - x0) + step(x0 - data_xmax)
faq:
  - q: Can I force the line through the origin?
    a: "Not here. This calculator always fits an intercept. Forcing a = 0 is only sensible when theory says y must be zero at x = 0, and then the slope, r² and intervals follow different formulas."
related: [statistics/correlation-coefficient-calculator, statistics/sum-of-squares, statistics/standard-deviation, statistics/p-value, math/slope, math/linear-interpolation]
''', f'''
## The least squares line in three sums

Everything comes from three sums of deviations from the means x̄ and ȳ: S<sub>xx</sub> = Σ(x − x̄)², S<sub>yy</sub> = Σ(y − ȳ)² and S<sub>xy</sub> = Σ(x − x̄)(y − ȳ).

<p class="formula">b = S<sub>xy</sub> ÷ S<sub>xx</sub> &nbsp;&nbsp; a = ȳ − b x̄ &nbsp;&nbsp; s = √((S<sub>yy</sub> − b S<sub>xy</sub>) ÷ (n − 2)) &nbsp;&nbsp; SE(b) = s ÷ √S<sub>xx</sub></p>

The default data are the 11 students in OpenStax Introductory Statistics (Example 12.6): third exam score out of 80 as x, final exam score out of 200 as y.

- x̄ = {F['mx']:.4f}, ȳ = {F['my']:.4f}, S<sub>xx</sub> = {F['sxx']:.4f}, S<sub>yy</sub> = {F['syy']:.4f}, S<sub>xy</sub> = {F['sxy']:.4f}
- Slope b = {F['sxy']:.4f} ÷ {F['sxx']:.4f} = **{F['m']:.6f}**
- Intercept a = {F['my']:.4f} − {F['m']:.6f} × {F['mx']:.4f} = **{F['c']:.6f}**
- r² = {F['sxy']:.4f}² ÷ ({F['sxx']:.4f} × {F['syy']:.4f}) = **{F['r2']:.4f}**
- Residual sum of squares = {F['syy']:.4f} − {F['m']:.6f} × {F['sxy']:.4f} = {F['sse']:.2f}, so s = √({F['sse']:.2f} ÷ 9) = **{F['se']:.4f}**
- SE(b) = {F['se']:.4f} ÷ √{F['sxx']:.4f} = **{F['sm']:.4f}**. With t = {F['tc']:.4f} for 9 degrees of freedom, the 95% interval for the slope is **{mlo:.2f} to {mhi:.2f}**.

These match OpenStax, which reports y = −173.51 + 4.83x, r² = 0.4397 and s = 16.41237711. Each extra point on the third exam goes with {F['m']:.2f} more final exam points on average, but the slope interval is wide because 11 students is a small sample.

## Why the prediction band is wider than the confidence band

At x = 73 the line gives {yh:.2f}. OpenStax gets 179.08 because it plugs in the rounded coefficients, −173.51 + 4.83 × 73. Rounding the slope to two decimals moves the answer by {rnd - yh:.2f} points here, so keep the full precision when you predict.

A predicted value needs a range. Penn State's STAT 501 gives two, which differ only by a "1 +" under the square root:

<p class="formula">ŷ ± t s √(1/n + (x<sub>0</sub> − x̄)² ÷ S<sub>xx</sub>) for the mean y &nbsp;&nbsp; ŷ ± t s √(1 + 1/n + (x<sub>0</sub> − x̄)² ÷ S<sub>xx</sub>) for one new y</p>

The confidence interval answers "where is the average final score of all students who scored x<sub>0</sub>?" The prediction interval answers "where will one more student's score fall?" The second adds the scatter of individuals, s², so it can never shrink below about ±t × s however much data you collect.

![Scatter plot of the 11 exam score pairs with the fitted line, a narrow 95% confidence band that pinches at the mean of x and widens outward, and a much wider 95% prediction band, drawn from x = 55 to 85 with the data range from 65 to 75 marked](/charts/linear-regression-confidence-prediction-bands.svg)

Both bands are narrowest at x̄ = {F['mx']:.2f} and flare outward, slowly inside the data and quickly beyond it. The 95% limits at a few x values:

| x | Predicted y | 95% confidence interval (mean y) | 95% prediction interval (one y) |
|---|---|---|---|
{rows}
The confidence interval is {w_mean:.1f} points wide at the mean of x and {w_90:.1f} points wide at x = 90. OpenStax warns against predicting at 50 or 90 here, since the data only run from 65 to 75; at x = 90 the line even predicts more than the 200 points the exam allows. The calculator flags any x outside your data for that reason.

## Residuals show what the summary numbers hide

A residual is a point's vertical distance from the line, y − ŷ. Plot them against x before you trust s, r² or any interval.

![Residual plot of the 11 exam score points against x with the zero line and dashed lines at plus and minus two residual standard errors, showing one point at x = {big[0]} well above +2s](/charts/linear-regression-residual-plot.svg)

The student who scored {big[0]} on the third exam and {Y[X.index(big[0])]} on the final sits {big[1]:.1f} points above the line, {big[1] / F['se']:.1f} times s. Refit without that point and the slope rises from {F['m']:.2f} to {FN['m']:.2f}, r² from {F['r2']:.2f} to {FN['r2']:.2f}, and s falls from {F['se']:.1f} to {FN['se']:.1f}. One student out of eleven shifts every number, which is a reason to check that point, not a licence to delete it.

## When a straight line fit is the wrong tool

- **Curved residuals.** A U shape or an arch in the residual plot means the relationship bends. Transform a variable or fit a curve instead.
- **A fan shape.** If residuals spread wider as x grows, s is not one number and the intervals are too narrow at one end. STAT 501 notes that the prediction interval depends strongly on normally distributed errors.
- **x measured with large error.** Least squares assumes the error sits in y. For a calibration, put the reference standard on x and the instrument under test on y.
- **Prediction beyond the data.** Inside the range of x you interpolate; outside it you are assuming the line keeps going.

If the residuals look like random scatter of even width, report the line with its standard errors and the interval that matches your question, usually at 95%, the level the NIST/SEMATECH e-Handbook says is most often chosen.
''')
print(len(DONE), 'pages:', ' '.join(DONE))
