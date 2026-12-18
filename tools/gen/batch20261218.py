"""Batch daily/2026-12-18 (goes live 2026-12-18 at 07:30 IST): 2 calculators.
Engineering (pressure gauge range selection, the 25 to 75 percent of scale rule) and electrical (solar inverter
sizing from the DC to AC ratio, with a clear day clipping estimate).
Every table, figure and worked example is computed here from the calculator defaults.
Shapes: practical story ending on a decision table (pressure gauge range), explainer ending on advice (solar inverter).

Sources opened in this run:
- Ashcroft blog, "How to select the right pressure gauge range" (blog.ashcroft.com/select-pressure-gauge-range,
  2025): "Operating pressure should be 25% to 75% of scale, and the gauge range should be twice the operating
  pressure"; "If pulsation is present, the maximum operating gauge pressure should not exceed 50% of the full-scale
  range"; follows ASME B40.100; gauges can handle 130% to 150% of the range depending on the range; a pressure
  limiting valve is usually set at the full scale range; minor graduations generally do not exceed twice the accuracy.
- Ashcroft, "Pressure gauge ten steps selection guide" (PDF, 2025): "ASME B40.100 pressure range guidelines that
  normal operating pressure be confined to 25%-75% of the scale"; accuracy is a percentage of span; grades 0.25 to
  0.05% test gauges, 0.5% critical processes, 1.0% general industrial, 2.0% less critical commercial.
- U.S. EIA, Today in Energy 35372 (2018): DC capacity typically 10% to 30% higher than AC; capacity weighted average
  ILR 1.25 at end of 2016; individual systems usually between 1.13 and 1.30; 1.17 in 2010, 1.26 in 2016; panels reach
  peak DC output only a few hours a year; modules degrade over time.
- Solar Power World, P. Grana, "Why are solar inverters clipping?" (2016): clipping definition; 1.1 often seen as
  ideal and 1.2 as slightly aggressive; at 1.2 losses usually under 0.25%; Atlanta model at 1.25: 0.6% commercial,
  0.1% residential, zero at 1.15; only 422 hours (9%) above 800 W/m2; after temperature losses 212 hours (4.5%)
  above 80% of rated power; residential flush mounted arrays run hotter.
"""
import sys, math, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from page import page
from ib import intro as _intro
from svgchart import line_chart
D = '2026-12-18'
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


# ---------------------------------------------------------------- Pressure gauge range
def gauge(p, pmax, R, puls=0):
    lim = 0.5 if puls else 0.75
    pn, pm = p / R, pmax / R
    st = 1 - (1 if pm - lim > 1e-9 else 0) + 2 * (1 if 0.25 - pn > 1e-9 else 0)
    return dict(lim=lim, rmin=pmax / lim, rid=2 * p, rmax=4 * p, pn=pn, pm=pm, st=st)


VERD = {0: 'too small: max pressure above the limit', 1: 'fits the window', 2: 'no single range fits', 3: 'too coarse: normal pressure under 25%'}
gP, gM, gR = 6.0, 8.0, 16.0
G = gauge(gP, gM, gR)
assert G['st'] == 1 and abs(G['rmin'] - 32 / 3) < 1e-12 and G['rmax'] == 24 and G['rid'] == 12

CANDS = [10, 16, 25, 40]
tabg = ''
for r in CANDS:
    g = gauge(gP, gM, r)
    tabg += f"| 0 to {r:g} bar | {g['pn'] * 100:.1f}% | {g['pm'] * 100:.1f}% | {VERD[g['st']]} |\n"
g10, g25 = gauge(gP, gM, 10), gauge(gP, gM, 25)
gp16 = gauge(gP, gM, 16, 1)
assert gp16['st'] == 1 and gauge(gP, 8.5, 16, 1)['st'] == 0

# figure 1: share of scale against full scale range for the default pump
rs = [8 + i * 0.05 for i in range(0, 641)]
line_chart('pressure-gauge-share-of-scale-vs-range',
           'Where 6 bar normal and 8 bar maximum sit on the dial',
           'Gauge full scale range (bar)', 'Reading as a share of full scale (%)',
           [('8 bar maximum', [(r, gauge(gP, gM, r)['pm'] * 100) for r in rs]),
            ('6 bar normal', [(r, gauge(gP, gM, r)['pn'] * 100) for r in rs])],
           xticks=[8, 12, 16, 20, 24, 28, 32, 36, 40], yticks=[0, 25, 50, 75, 100],
           xlim=(8, 40), ylim=(0, 100),
           notes=[('hline', 75, '75%: steady limit'), ('hline', 25, '25%: lowest normal reading'),
                  ('vline', G['rmin'], '10.7 bar'), ('vline', G['rmax'], '24 bar'),
                  ('point', gR, G['pm'] * 100, ''), ('point', gR, G['pn'] * 100, '')],
           legend_xy=(470, 70))
assert abs(gauge(gP, gM, 16)['pm'] * 100 - 50) < 1e-12

# figure 2: the window as multiples of normal pressure against the ratio max / normal
ks = [1 + i * 0.01 for i in range(0, 251)]
line_chart('pressure-gauge-range-window-vs-pressure-ratio',
           'Allowed full scale range as a multiple of normal pressure',
           'Maximum pressure ÷ normal pressure', 'Full scale ÷ normal pressure',
           [('smallest range, steady', [(k, k / 0.75) for k in ks]),
            ('smallest range, pulsating', [(k, k / 0.5) for k in ks]),
            ('largest range (normal at 25%)', [(k, 4.0) for k in ks])],
           xticks=[1, 1.5, 2, 2.5, 3, 3.5], yticks=[0, 1, 2, 3, 4, 5, 6, 7],
           xlim=(1, 3.5), ylim=(0, 7), notes=[('hline', 2, 'mid-scale ideal'), ('point', gM / gP, G['rmin'] / gP, '')],
           legend_xy=(86, 70))
assert abs(gauge(gP, gM, 16)['rmin'] / gP - (gM / gP) / 0.75) < 1e-12

# decision table: common operating points
CAT = [0.6, 1, 1.6, 2.5, 4, 6, 10, 16, 25, 40, 60, 100, 160, 250, 400]
OPS = [(0.4, 0.5), (1.5, 2), (3, 4), (6, 8), (6, 10), (10, 12), (40, 50), (100, 160)]


def picks(p, pmax, puls):
    ok = [r for r in CAT if gauge(p, pmax, r, puls)['st'] == 1]
    if not ok:
        return 'none'
    best = min(ok, key=lambda r: abs(r - 2 * p))
    return ', '.join(f'**{r:g}**' if r == best else f'{r:g}' for r in ok)


tabd = ''
for p, pm in OPS:
    tabd += f"| {p:g} | {pm:g} | {picks(p, pm, 0)} | {picks(p, pm, 1)} |\n"
assert picks(6, 10, 1) == 'none' and gauge(6, 10, 20, 1)['st'] == 1
print('picks', picks(6, 8, 0), '|', picks(6, 8, 1))
assert '**16**' in picks(6, 8, 0) and picks(6, 8, 1) == '**16**'

P('engineering', 'pressure-gauge-range-calculator', f'''
title: Pressure Gauge Range Calculator (25 to 75% of Scale Rule)
description: Choose a pressure gauge range from normal and maximum pressure, check a dial against the 25 to 75% rule and the 50% limit for pulsating service.
category: engineering
{intro("A gauge that runs near the top of its dial wears out fast, and one that barely lifts off zero is hard to read. This pressure gauge range calculator turns your normal and maximum operating pressure into the smallest, ideal and largest full scale range, then checks a chosen dial.",
       "Instrument engineers and technicians use it when writing a [gauge specification](ib:pressure-gauge-selection-7-factors) or replacing a failed gauge.", 'pressure gauge range calculator')}
keywords: [pressure gauge range calculator, pressure gauge range selection, how to select pressure gauge range, pressure gauge full scale, operating pressure percent of scale, pressure gauge sizing, asme b40.100 gauge range]
published: {D}
updated: {D}
variables:
  - {{ id: P, label: Normal operating pressure, family: pressure, unit: bar, imperialUnit: psi, default: {gP:g}, min: 0 }}
  - {{ id: Pmax, label: Maximum operating pressure, family: pressure, unit: bar, imperialUnit: psi, default: {gM:g}, min: 0 }}
  - id: pul
    label: Service
    default: 0
    options:
      - {{ label: 'Steady pressure (max up to 75% of scale)', value: 0 }}
      - {{ label: 'Pulsating pressure (max up to 50% of scale)', value: 1 }}
  - {{ id: R, label: Gauge full scale range you are checking, family: pressure, unit: bar, imperialUnit: psi, default: {gR:g}, min: 0 }}
  - {{ id: Rmin, label: Smallest range that keeps the maximum inside the limit, family: pressure, unit: bar, imperialUnit: psi, decimals: 2 }}
  - {{ id: Rid, label: Ideal range (normal pressure at mid-scale), family: pressure, unit: bar, imperialUnit: psi, decimals: 2 }}
  - {{ id: Rmax, label: Largest range (normal pressure at 25% of scale), family: pressure, unit: bar, imperialUnit: psi, decimals: 2 }}
  - {{ id: pn, label: Normal pressure on the chosen dial, family: percent, unit: '%', decimals: 1 }}
  - {{ id: pm, label: Maximum pressure on the chosen dial, family: percent, unit: '%', decimals: 1 }}
  - id: st
    label: Verdict for the chosen range
    decimals: 0
    bands:
      - {{ max: 0.5, label: 'Range too small: the maximum pressure goes past the limit', color: '#dc2626' }}
      - {{ max: 1.5, label: 'Range fits the 25 to 75% window', color: '#16a34a' }}
      - {{ max: 2.5, label: 'No single range fits: maximum is too far above normal', color: '#dc2626' }}
      - {{ max: 1e9, label: 'Range too coarse: normal pressure below 25% of scale', color: '#ea580c' }}
equations:
  - Rmin = Pmax / (0.75 - 0.25 * pul)
  - Rid = 2 * P
  - Rmax = 4 * P
  - pn = P / R
  - pm = Pmax / R
  - st = 1 - step(pm - (0.75 - 0.25 * pul)) + 2 * step(0.25 - pn)
chart: {{ x: R, y: pm, from: 8, to: 40 }}
faq:
  - q: What if the pressure can spike above full scale?
    a: "Ashcroft says gauges can handle 130% to 150% of their range, depending on the range. If spikes can go higher, fit a pressure limiting valve, which is usually set at the full scale range, or another over range protector rather than simply buying a bigger dial."
related: [engineering/pressure-gauge-accuracy-calculator, engineering/absolute-gauge-pressure, engineering/instrument-accuracy, engineering/turndown-ratio, engineering/water-hammer, engineering/4-20ma-scaling]
''', f'''
## Choosing a dial for a 6 bar pump discharge

A centrifugal pump normally discharges at {gP:g} bar and can reach {gM:g} bar against a closed valve. The pressure is steady. The store has 0 to 10, 0 to 16, 0 to 25 and 0 to 40 bar gauges on the shelf. Here is where the two pressures land on each dial:

| Dial | Normal ({gP:g} bar) | Maximum ({gM:g} bar) | Verdict |
|---|---|---|---|
{tabg}
The 10 bar gauge is the tempting choice because it reads the finest, but the closed valve case pushes it to {g10['pm'] * 100:.0f}% of scale. The 25 and 40 bar gauges are safe but coarse: at 25 bar the normal reading sits at only {g25['pn'] * 100:.0f}% of the dial. The **0 to 16 bar** gauge puts the normal reading at {G['pn'] * 100:.1f}% and the maximum at exactly {G['pm'] * 100:.0f}%, which are the calculator defaults.

![Line chart of normal and maximum pressure as a share of full scale against gauge ranges from 8 to 40 bar, with the 25% and 75% limits and the 10.7 to 24 bar window marked](/charts/pressure-gauge-share-of-scale-vs-range.svg)

Read the chart from left to right. The blue maximum curve must stay under the 75% line and the green normal curve above the 25% line. Both hold only between the two dashed verticals at {G['rmin']:.1f} and {G['rmax']:g} bar. The dots mark the 16 bar gauge.

## The rule behind the 25 to 75% window

Ashcroft, following the ASME B40.100 guidelines, recommends that normal operating pressure stay within 25% to 75% of the scale, and that the range be about twice the operating pressure so the needle sits near 12 o'clock. Turned into ranges:

<p class="formula">R<sub>min</sub> = P<sub>max</sub> ÷ 0.75 &nbsp;&nbsp; R<sub>ideal</sub> = 2 × P &nbsp;&nbsp; R<sub>max</sub> = 4 × P</p>

For the pump: R<sub>min</sub> = {gM:g} ÷ 0.75 = **{G['rmin']:.2f} bar**, R<sub>ideal</sub> = 2 × {gP:g} = **{G['rid']:g} bar**, R<sub>max</sub> = 4 × {gP:g} = **{G['rmax']:g} bar**. Any dial from {G['rmin']:.2f} to {G['rmax']:g} bar works, and one close to {G['rid']:g} bar is best.

The window matters for accuracy too. The same guide defines accuracy as a percentage of span, so a 1% gauge on a 0 to 40 bar dial can be 0.4 bar out anywhere on the scale. That is {0.4 / gP * 100:.1f}% of a {gP:g} bar reading, against {0.16 / gP * 100:.1f}% for the same grade on a 16 bar dial. The guide lists 0.5% of span for critical processes and 1.0% for general industrial use. To check a specific gauge in more detail, use the [pressure gauge accuracy calculator](/engineering/pressure-gauge-accuracy-calculator/).

## When the needle shakes

Pulsation from reciprocating pumps and compressors fatigues the movement. Ashcroft says the maximum operating pressure should then not exceed 50% of full scale, so R<sub>min</sub> becomes P<sub>max</sub> ÷ 0.5. For the same pump with a pulsating discharge, R<sub>min</sub> is {gM:g} ÷ 0.5 = {gM / 0.5:g} bar. The 16 bar gauge is now exactly at the limit with no margin: a peak of 8.5 bar would rule it out, and the next dial, 25 bar, would put the normal reading under 25%. Snubbers and liquid filling, covered in [over range and pulsation protection for gauges](ib:pressure-gauge-over-range-protection), help, but they do not change the range rule.

![Line chart of the smallest allowed full scale for steady and pulsating service and the largest allowed full scale, as multiples of normal pressure, against the ratio of maximum to normal pressure from 1 to 3.5](/charts/pressure-gauge-range-window-vs-pressure-ratio.svg)

The chart shows how fast the window closes. The upper limit is always 4 times the normal pressure, while the lower limit grows with the ratio of maximum to normal pressure. For steady service the two meet when the maximum is 3 times the normal pressure; for pulsating service they meet at 2 times. Beyond that no single dial can show the normal reading above 25% and keep the peak under the limit, and the calculator says so. The dot is the pump, at a ratio of {gM / gP:.2f}.

## Quick picks for common operating points

The table checks round full scale values of {', '.join(f'{c:g}' for c in CAT)} bar against the rule. Every listed range fits; the bold one is closest to twice the normal pressure.

| Normal (bar) | Maximum (bar) | Steady service ranges (bar) | Pulsating service ranges (bar) |
|---|---|---|---|
{tabd}
Where a column says none, the window is narrower than the gap between round values. For 6 bar normal and 10 bar peak with pulsation it runs only from {10 / 0.5:g} to {4 * 6:g} bar, so a 0 to 20 bar dial would fit if your supplier stocks one. Otherwise cut the pulsation at the source or with a snubber, or ask whether that reading really needs a local dial.
''')


# ---------------------------------------------------------------- Solar inverter size
PEAK = 0.85      # assumption: clear day peak DC output as a share of nameplate, after temperature and system losses


def inv(n, wm, r, pinv):
    pdc = n * wm
    return dict(pdc=pdc, pac=pdc / r, lo=pdc / 1.30, hi=pdc / 1.13, ilr=pdc / pinv)


def clip(ilr, peak=PEAK):
    """Share of a clear day's DC energy lost to clipping, half sine day shape with the given peak."""
    c = 1 / (ilr * peak)
    if c >= 1:
        return 0.0
    t0 = math.asin(c)
    return (2 * math.cos(t0) - c * (math.pi - 2 * t0)) / 2


sN, sW, sR, sI = 16, 415, 1.2, 5500
S = inv(sN, sW, sR, sI)
S5 = inv(sN, sW, sR, 5000)
assert abs(S['pdc'] - 6640) < 1e-9 and abs(S['ilr'] - 6640 / 5500) < 1e-12
cl55, cl50 = clip(S['ilr']), clip(S5['ilr'])
kwh_day = S['pdc'] / 1000 * PEAK * 12 * 2 / math.pi
lost55, lost50 = kwh_day * cl55, kwh_day * cl50

# table: array size against inverter rating for the usual ratio window
tabs = ''
for pdc in (3.0, 4.4, 5.0, 6.64, 8.0, 10.0, 12.0, 20.0):
    tabs += f"| {pdc:g} | {pdc / 1.30:.2f} | {pdc / 1.25:.2f} | {pdc / 1.2:.2f} | {pdc / 1.13:.2f} |\n"

# table: clear day clipping at different ratios
tabc = ''
for r in (1.0, 1.1, 1.15, 1.2, 1.25, 1.3, 1.4, 1.5):
    tabc += f"| {r:.2f} | {S['pdc'] / r / 1000:.2f} | {clip(r) * 100:.2f}% | {kwh_day * clip(r):.2f} |\n"

# figure 1: clear day power curve, 6.64 kWp array, 5.0 kW inverter
hrs = [6 + i * 0.05 for i in range(0, 241)]
dc = lambda t: S['pdc'] / 1000 * PEAK * math.sin(math.pi * (t - 6) / 12)
line_chart('solar-inverter-clipping-clear-day',
           'Clear day output of a 6.64 kWp array (idealized half sine)',
           'Time of day (h)', 'Power (kW)',
           [('array DC output', [(t, dc(t)) for t in hrs]),
            ('AC output, 5.0 kW inverter', [(t, min(dc(t), 5.0)) for t in hrs])],
           xticks=[6, 8, 10, 12, 14, 16, 18], yticks=[0, 1, 2, 3, 4, 5, 6, 7],
           xlim=(6, 18), ylim=(0, 7), notes=[('hline', 5.5, '5.5 kW inverter limit')], legend_xy=(86, 70))
assert abs(dc(12) - 6.64 * PEAK) < 1e-12

# figure 2: clear day clipping share against ratio
rr = [1 + i * 0.005 for i in range(0, 121)]
line_chart('solar-inverter-clipping-vs-dc-ac-ratio',
           'Clear day energy clipped against DC to AC ratio',
           'DC to AC ratio (inverter loading ratio)', 'Energy clipped on a clear day (%)',
           [('85% peak output', [(r, clip(r) * 100) for r in rr]),
            ('75% peak output', [(r, clip(r, 0.75) * 100) for r in rr])],
           xticks=[1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6], yticks=[0, 2, 4, 6, 8, 10],
           xlim=(1, 1.6), ylim=(0, 10),
           notes=[('vline', 1.13, '1.13'), ('vline', 1.30, '1.30'), ('point', S['ilr'], cl55 * 100, ''), ('point', S5['ilr'], cl50 * 100, '')],
           legend_xy=(216, 70))
assert abs(clip(6640 / 5500) - cl55) < 1e-15
zero_at = 1 / PEAK

P('electrical', 'solar-inverter-size-calculator', f'''
title: Solar Inverter Size Calculator (DC to AC Ratio)
description: Size a solar inverter from the array's DC power and a DC to AC ratio, and check the loading ratio and clear day clipping of the inverter you picked.
category: electrical
{intro("Most solar arrays are paired with an inverter smaller than their panel rating, because the panels rarely produce their nameplate power. This solar inverter size calculator multiplies modules by watts, divides by your DC to AC ratio and shows the usual range of inverter ratings.",
       "Installers and homeowners use it to compare quotes, to check that a proposed inverter is neither oversized nor clipping too much, and to plan an array extension without having to replace the inverter.", 'solar inverter size calculator')}
keywords: [solar inverter size calculator, inverter sizing for solar, dc to ac ratio calculator, inverter loading ratio, what size inverter for solar panels, solar inverter clipping, pv inverter sizing]
published: {D}
updated: {D}
variables:
  - {{ id: N, label: Number of solar modules, default: {sN}, min: 1 }}
  - {{ id: Wm, label: Module rated power (STC), family: power, unit: W, imperialUnit: W, default: {sW}, min: 0 }}
  - {{ id: r, label: Target DC to AC ratio, default: {sR}, min: 0.5, help: 'Large US plants averaged 1.25 in 2016 (EIA).' }}
  - {{ id: Pinv, label: Inverter AC rating you are considering, family: power, unit: kW, imperialUnit: kW, default: {sI / 1000:g}, min: 0 }}
  - {{ id: Pdc, label: Array DC power (nameplate), family: power, unit: kW, imperialUnit: kW, decimals: 2 }}
  - {{ id: Pac, label: Inverter AC rating for the target ratio, family: power, unit: kW, imperialUnit: kW, decimals: 2 }}
  - {{ id: Plo, label: Smallest inverter in the usual range (ratio 1.30), family: power, unit: kW, imperialUnit: kW, decimals: 2 }}
  - {{ id: Phi, label: Largest inverter in the usual range (ratio 1.13), family: power, unit: kW, imperialUnit: kW, decimals: 2 }}
  - id: ilr
    label: DC to AC ratio of your inverter
    decimals: 3
    bands:
      - {{ max: 0.999, label: 'Inverter larger than the array: no clipping, but it is never fully used', color: '#ea580c' }}
      - {{ max: 1.13, label: 'Lightly loaded: below the usual 1.13 to 1.30 range', color: '#eab308' }}
      - {{ max: 1.30, label: 'Within the 1.13 to 1.30 range usual for individual systems', color: '#16a34a' }}
      - {{ max: 1e9, label: 'Above 1.30: check clipping with a yield model', color: '#dc2626' }}
equations:
  - Pdc = N * Wm
  - Pac = Pdc / r
  - Plo = Pdc / 1.30
  - Phi = Pdc / 1.13
  - ilr = Pdc / Pinv
chart: {{ x: Pinv, y: ilr, from: 4, to: 7 }}
faq:
  - q: Is a DC to AC ratio below 1 wrong?
    a: "It is safe but wasteful. The inverter can never reach its rating from that array, so part of what you paid for sits idle. It can make sense when you plan to add modules later."
related: [electrical/solar-string-sizing, ecology/solar-system-size, ecology/solar-output, ecology/battery-storage, electrical/cable-voltage-drop, electrical/kva-to-kw]
''', f'''
## Why a 6.6 kW array can feed a 5.5 kW inverter

The array rating is measured at standard test conditions, 1,000 W/m² of sunlight on a 25 °C cell. Real roofs seldom see that. In the Atlanta example published by Solar Power World, only 422 hours a year (9% of operating hours) had more than 800 W/m², and once module temperature losses were counted the array exceeded 80% of its rated power for just 212 hours (4.5%). Residential arrays, flush mounted and hotter, lose even more to heat.

So an inverter as large as the array would run below its rating almost all the time. Designers pick a smaller one and accept that it will **clip**: when the DC power is more than the inverter can handle, the excess is lost and the output stays flat at the inverter's maximum. The EIA reports that individual US plants usually sit between a ratio of 1.13 and 1.30, and that the capacity weighted average rose from 1.17 in 2010 to 1.26 in 2016. Modules also degrade, so a slightly undersized inverter stays well loaded for longer.

## Sizing the inverter from the array

<p class="formula">P<sub>DC</sub> = N × P<sub>module</sub> &nbsp;&nbsp; P<sub>AC</sub> = P<sub>DC</sub> ÷ (DC to AC ratio)</p>

With {sN} modules of {sW} W the array is {sN} × {sW} = **{S['pdc']:,.0f} W** ({S['pdc'] / 1000:.2f} kW). At a ratio of {sR} the inverter should be {S['pdc'] / 1000:.2f} ÷ {sR} = **{S['pac'] / 1000:.2f} kW**, and the usual 1.13 to 1.30 range spans **{S['lo'] / 1000:.2f} to {S['hi'] / 1000:.2f} kW**. A 5.5 kW model gives a ratio of {S['pdc'] / 1000:.2f} ÷ 5.5 = **{S['ilr']:.3f}**, inside the range. A 5.0 kW model gives {S5['ilr']:.3f}, just above it.

| Array (kWp) | Inverter at 1.30 (kW) | at 1.25 (kW) | at 1.20 (kW) | at 1.13 (kW) |
|---|---|---|---|---|
{tabs}
The ratio is a power check only. The string voltages still have to suit the inverter's input range, which the [solar string sizing calculator](/electrical/solar-string-sizing/) checks, and the whole system design is walked through in this guide to [solar PV system sizing](ib:solar-pv-system-sizing-calculation).

## What a smaller inverter costs on a sunny day

The worst case for clipping is a cloudless day. As a simple model, treat the day as a 12 hour half sine whose peak is {PEAK * 100:.0f}% of the array rating, an assumption in line with the temperature losses described above. The clipped share of that day's energy then depends only on the ratio:

![Line chart of DC output of a 6.64 kWp array over a clear day from 6 to 18 h against the flat topped AC output of a 5.0 kW inverter, with the 5.5 kW limit shown as a dashed line](/charts/solar-inverter-clipping-clear-day.svg)

The green curve follows the blue one except around noon, where the 5.0 kW inverter flattens it. The 5.5 kW limit barely touches the top of the curve. In this model the array makes {kwh_day:.1f} kWh on a clear day; the 5.5 kW inverter throws away {lost55 * 1000:.0f} Wh ({cl55 * 100:.2f}%) and the 5.0 kW inverter {lost50 * 1000:,.0f} Wh ({cl50 * 100:.2f}%).

| DC to AC ratio | Inverter for 6.64 kWp (kW) | Clipped on a clear day | Lost (kWh per clear day) |
|---|---|---|---|
{tabc}
![Line chart of the percentage of a clear day's energy clipped against DC to AC ratio from 1.0 to 1.6, for peak outputs of 85% and 75% of nameplate, with the usual 1.13 to 1.30 range marked](/charts/solar-inverter-clipping-vs-dc-ac-ratio.svg)

Clipping starts only above a ratio of {zero_at:.3f} (1 ÷ {PEAK}) and then rises steeply. A cooler or brighter site with a higher peak shifts the curve to the left; a hotter roof with a 75% peak pushes it right. Over a year the loss is far smaller than the clear day figure, because cloudy days do not clip at all. Solar Power World's yearly Atlanta model found 0.1% for a residential array at 1.25 and none at 1.15.

## Picking the ratio for your roof

- **Start at 1.2.** Solar Power World notes that 1.2 often gives minimal losses, usually under 0.25%, while 1.25 or 1.3 can improve project economics.
- **Go lower where the array runs cool and the sun is strong.** A higher peak moves the clipping curve above to the left.
- **Go a little higher on hot, flush mounted roofs.** Solar Power World notes that they run hotter, so their peak is lower and a bigger inverter would rarely be used.
- **Plan extensions now.** If you will add modules later, a ratio below 1 today becomes a normal ratio after the extension.
- **Check with a yield model** before going above 1.3, as the clipped energy grows quickly past that point.
''')

print(len(DONE), 'pages:', ' '.join(DONE))
