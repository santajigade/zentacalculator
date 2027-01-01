"""Batch daily/2027-01-01 (goes live 2027-01-01 at 07:30 IST): 2 calculators.
1. 1oo2 and 2oo3 PFDavg calculator (engineering, functional safety). Shape: data led, opening on a computed table of
   four architectures, then the common cause figure, the simplified equations, a worked example, a proof test interval
   figure and table, ending on a decision table by SIL target.
2. Transmitter turndown accuracy calculator (engineering, instrumentation). Shape: practical story, worked example
   first, then the formula, a turndown table and figure, ending on a checklist of what to do before re-ranging.
Every table, figure and worked example is computed here from the calculator defaults.

Sources opened in this run:
- I. Dolan, SIL calculations and use of IEC 61508-6, 61508 Association slides (2024),
  61508.org/wp-content/uploads/2024/11/10B-SIL-Calculations-and-use-of-IEC-61508-6.pdf: IEC 61508-6:2010 Annex B.3.2
  equations 1oo2 PFD = 2[(1-bD)lDD + (1-b)lDU]^2 tCE tGE + bD lDD MTTR + b lDU (T1/2 + MRT), 2oo3 the same with 6;
  tCE and tGE definitions; SIL bands for low demand mode (SIL 1 1e-2 to 1e-1 ... SIL 4 1e-5 to 1e-4);
  "Typically we see the most conservative beta values used without proper evaluation"; beta for redundancy above 1oo2
  adjusted with multiplication factors in IEC 61508-6 Annex D, Table D.5; example beta values 1% to 15%.
- Lundteigen and Rausand, SIS book chapter 8 slides, PFDavg with IEC 61508 formulas (NTNU): the fractions (1 - beta)
  and (1 - betaD) are extracted from the DU and DD rates; CCF contribution beta lDU (tau/2 + MRT).
  With lDD = 0 and MRT = 0: tCE = tau/2, tGE = tau/3, so 1oo2 = ((1-b) lDU tau)^2 / 3 + b lDU tau / 2 and
  2oo3 = ((1-b) lDU tau)^2 + b lDU tau / 2 (derived here, not quoted).
- Emerson, Rosemount 3051 product data sheet 00813-0100-4001 Rev WE (April 2023),
  d1-live.emerson.com/documents/automation/product-data-sheet-rosemount-3051-pressure-transmitter-en-73134.pdf:
  3051C ranges 2 to 4 reference accuracy +-0.04% of span (a separate equation applies beyond 10:1); total performance
  +-0.14% of span for +-28 C changes from 1:1 to 5:1 rangedown; long term stability +-0.2% of URL for 10 years;
  ambient temperature effect per 28 C +-(0.0125% URL + 0.0625% span) from 1:1 to 5:1 and
  +-(0.025% URL + 0.125% span) from 5:1 to 150:1; range 2 URL 250 inH2O, minimum span 1.67 inH2O.
"""
import sys, math, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from page import page
from ib import intro as _intro
from svgchart import line_chart
D = '2027-01-01'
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


def sci(v, d=2):
    m, e = f'{v:.{d}e}'.split('e')
    e = int(e)
    sup = str(e).translate(str.maketrans('-0123456789', '⁻⁰¹²³⁴⁵⁶⁷⁸⁹'))
    return f'{m} × 10{sup}'


def sil(p):
    rrf = 1 / p
    return max(0, min(4, math.floor(math.log10(rrf))))


# ---------------------------------------------------------------- 1oo2 / 2oo3 PFDavg
HPY = 8760


def pfds(lam_fit, ti, b):
    lt = lam_fit * 1e-9 * ti * HPY
    return {
        '1oo1': lt / 2,
        '1oo2': ((1 - b) * lt) ** 2 / 3 + b * lt / 2,
        '2oo2': lt,
        '2oo3': ((1 - b) * lt) ** 2 + b * lt / 2,
    }


LAM, TI, BETA = 500.0, 1.0, 0.05
LT = LAM * 1e-9 * TI * HPY
P0 = pfds(LAM, TI, BETA)
IND12 = ((1 - BETA) * LT) ** 2 / 3
IND23 = ((1 - BETA) * LT) ** 2
CCF = BETA * LT / 2
SH12 = CCF / P0['1oo2']
print('pfd', P0, SH12)

rows_a = ''
desc = {'1oo1': 'Single channel', '1oo2': 'Either of two trips', '2oo2': 'Both of two must trip', '2oo3': 'Any two of three trip'}
for k in ['1oo1', '1oo2', '2oo2', '2oo3']:
    p = P0[k]
    rows_a += f'| {k} | {desc[k]} | {sci(p)} | {1 / p:,.0f} | SIL {sil(p)} |\n'

# figure 1: PFDavg vs beta
BS = [i * 0.0025 for i in range(61)]
s12 = [(b * 100, pfds(LAM, TI, b)['1oo2'] * 1e4) for b in BS]
s23 = [(b * 100, pfds(LAM, TI, b)['2oo3'] * 1e4) for b in BS]
assert abs(dict(s12)[5.0] - P0['1oo2'] * 1e4) < 1e-9
P12_0 = pfds(LAM, TI, 0)['1oo2']
P23_0 = pfds(LAM, TI, 0)['2oo3']
P12_10 = pfds(LAM, TI, 0.10)['1oo2']
line_chart('pfdavg-1oo2-2oo3-vs-beta-factor',
           'PFDavg of 1oo2 and 2oo3 against the common cause beta factor',
           'Beta factor β (%), λDU 500 FIT, proof test every year', 'PFDavg (× 10⁻⁴)',
           [('1oo2', s12), ('2oo3', s23)],
           xticks=[0, 2.5, 5, 7.5, 10, 12.5, 15], yticks=[0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4],
           xlim=(0, 15), ylim=(0, 4),
           notes=[('hline', 1, 'SIL 4 / SIL 3 boundary, 1 × 10⁻⁴'),
                  ('point', 5, P0['1oo2'] * 1e4, ''), ('point', 5, P0['2oo3'] * 1e4, ''),
                  ('text', 4.7, 1.55, f'β 5%: 1oo2 {P0["1oo2"] * 1e4:.2f}, 2oo3 {P0["2oo3"] * 1e4:.2f}')],
           legend_xy=(90, 66))

# figure 2: PFDavg vs proof test interval, log scale
TIS = [0.25 + 0.05 * i for i in range(96)]
ser = []
for k in ['1oo1', '2oo2', '2oo3', '1oo2']:
    ser.append((k, [(t, math.log10(pfds(LAM, t, BETA)[k])) for t in TIS]))
assert abs(dict(ser[3][1])[1.0] - math.log10(P0['1oo2'])) < 1e-9 if 1.0 in dict(ser[3][1]) else True
yt = [-5, -4, -3, -2, -1]
line_chart('pfdavg-architectures-vs-proof-test-interval',
           'PFDavg of four voting architectures against proof test interval',
           'Proof test interval (years), λDU 500 FIT, β 5%', 'PFDavg (log scale)',
           ser, xticks=[0, 1, 2, 3, 4, 5], yticks=yt, xlim=(0, 5), ylim=(-5, -1),
           ylabels={v: f'10{str(v).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))}' for v in yt},
           notes=[('hline', -2, ''), ('hline', -3, ''), ('hline', -4, ''),
                  ('text', 1.5, -1.93, 'SIL 1 / SIL 2'), ('text', 2.6, -2.9, 'SIL 2 / SIL 3'), ('text', 4.95, -3.93, 'SIL 3 / SIL 4')],
           legend_xy=(430, 290))
rows_t = ''
for t in [0.5, 1, 2, 3, 5]:
    p = pfds(LAM, t, BETA)
    rows_t += f'| {t:g} | {sci(p["1oo1"])} | {sci(p["1oo2"])} | {sci(p["2oo3"])} | {((1 - BETA) * LAM * 1e-9 * t * HPY) ** 2 / 3 / p["1oo2"] * 100:.1f}% |\n'
P1_5 = pfds(LAM, 5, BETA)

P('engineering', '1oo2-2oo3-pfdavg-calculator', f'''
title: 1oo2 and 2oo3 PFDavg Calculator (Redundant SIF Voting)
description: PFDavg, risk reduction and SIL for 1oo1, 1oo2, 2oo2 and 2oo3 voting from the dangerous undetected failure rate, proof test interval and beta factor.
category: engineering
{intro("Redundant sensors or valves only help a safety function as much as their common cause failures allow. This 1oo2 and 2oo3 PFDavg calculator applies the simplified IEC 61508-6 equations to four voting architectures, with the beta factor for common cause failures included.",
       "Safety engineers use it in early [SIL verification](ib:sil-verification) to see which [voting architecture](ib:voting-architectures-safety-systems) reaches the target before a full reliability model is built.", '1oo2 and 2oo3 PFDavg calculator')}
keywords: [1oo2 pfdavg calculator, 2oo3 pfdavg calculator, pfdavg calculation 1oo2, 2oo3 voting pfd, beta factor common cause, sil verification calculator, iec 61508 pfdavg formula]
published: {D}
updated: {D}
chart: {{ x: b, y: P12, from: 0, to: 15 }}
variables:
  - {{ id: lam, label: Dangerous undetected failure rate per channel (λDU), suffix: FIT, default: {LAM:g}, min: 0, help: '1 FIT = 1 failure per 10⁹ hours.' }}
  - {{ id: TI, label: Proof test interval, suffix: years, default: {TI:g}, min: 0 }}
  - {{ id: b, label: Common cause beta factor (β), family: percent, unit: '%', default: {BETA * 100:g}, min: 0, max: 100 }}
  - {{ id: P11, label: PFDavg 1oo1, decimals: 8 }}
  - {{ id: P12, label: PFDavg 1oo2, decimals: 8 }}
  - {{ id: P22, label: PFDavg 2oo2, decimals: 8 }}
  - {{ id: P23, label: PFDavg 2oo3, decimals: 8 }}
  - {{ id: R12, label: Risk reduction factor 1oo2, decimals: 0 }}
  - {{ id: R23, label: Risk reduction factor 2oo3, decimals: 0 }}
  - {{ id: S12, label: SIL by PFDavg 1oo2, decimals: 0 }}
  - {{ id: S23, label: SIL by PFDavg 2oo3, decimals: 0 }}
  - {{ id: c12, label: Common cause share of the 1oo2 PFDavg, family: percent, unit: '%', decimals: 1 }}
equations:
  - P11 = lam * 1e-9 * TI * 8760 / 2
  - P12 = ((1 - b) * lam * 1e-9 * TI * 8760)^2 / 3 + b * lam * 1e-9 * TI * 8760 / 2
  - P22 = lam * 1e-9 * TI * 8760
  - P23 = ((1 - b) * lam * 1e-9 * TI * 8760)^2 + b * lam * 1e-9 * TI * 8760 / 2
  - R12 = 1 / P12
  - R23 = 1 / P23
  - S12 = max(0, min(4, floor(log10(R12))))
  - S23 = max(0, min(4, floor(log10(R23))))
  - c12 = (b * lam * 1e-9 * TI * 8760 / 2) / P12
faq:
  - q: Why is 2oo3 worse than 1oo2 in this calculator?
    a: "For safety alone it is. Two of three channels must fail dangerously before 2oo3 is lost, and there are three pairs that can do it, against one pair in 1oo2. What 2oo3 buys is fewer spurious trips: one false signal cannot shut the plant down, while in 1oo2 it can."
  - q: Does this cover diagnostics, repair time and partial tests?
    a: "No. It assumes dangerous detected failures are zero or repaired instantly, a mean repair time of zero and a perfect proof test. The full IEC 61508-6 equations add terms for λDD, MTTR and MRT; use the [PFDavg calculation formula](https://www.instrumentationblog.in/pfdavg-calculation-formula/) for those."
related: [engineering/pfd-avg, engineering/proof-test-coverage, engineering/safe-failure-fraction, engineering/availability-mtbf, engineering/weibull-reliability]
''', f'''
## Four architectures from the same transmitter

Every row uses the same channel: λDU = {LAM:g} FIT, a proof test each year and a beta factor of {BETA * 100:g}%.

| Architecture | Trips when | PFDavg | Risk reduction | SIL by PFDavg |
|---|---|---|---|---|
{rows_a}
Adding a second transmitter in 1oo2 cuts the PFDavg by a factor of {P0['1oo1'] / P0['1oo2']:.0f}, one whole SIL band. Putting the same two transmitters in 2oo2 doubles it instead, because either failing blocks the trip. The SIL bands are the low demand ones from IEC 61508: SIL 2 needs a PFDavg from 10⁻³ to 10⁻², SIL 3 from 10⁻⁴ to 10⁻³.

## The beta term swallows the redundancy

Without common cause failures the 1oo2 pair would reach {sci(P12_0)}, deep inside SIL 4. With β = {BETA * 100:g}% it reaches only {sci(P0['1oo2'])}, and {SH12 * 100:.1f}% of that comes from the single common cause term.

![Line chart of PFDavg in units of 10⁻⁴ against beta factor from 0 to 15%; both the 1oo2 and 2oo3 lines rise almost straight, 1oo2 from {P12_0 * 1e4:.2f} to {pfds(LAM, TI, 0.15)['1oo2'] * 1e4:.2f} and 2oo3 from {P23_0 * 1e4:.2f} to {pfds(LAM, TI, 0.15)['2oo3'] * 1e4:.2f}, with 1oo2 at β 5% marked at {P0['1oo2'] * 1e4:.2f}](/charts/pfdavg-1oo2-2oo3-vs-beta-factor.svg)

Both lines are nearly straight and nearly on top of each other once β passes a few percent: the PFDavg is then roughly β × λDU × TI ÷ 2, whatever the voting. Moving from β = 5% to 10% takes the 1oo2 result from {sci(P0['1oo2'])} to {sci(P12_10)} and cuts the risk reduction from {1 / P0['1oo2']:,.0f} to {1 / P12_10:,.0f}, almost half. The 61508 Association's training notes warn that the most conservative β values are often used without proper evaluation, so a defensible β from the IEC 61508-6 Annex D checklist is worth more than a third transmitter.

## Simplified IEC 61508-6 equations

IEC 61508-6 Annex B gives PFDavg for each architecture from the channel and group equivalent down times. With no dangerous detected failures, no repair time and a perfect proof test every τ hours, those down times become τ/2 and τ/3, and the equations reduce to:

<p class="formula">1oo1: λ<sub>DU</sub>τ ÷ 2 &nbsp;&nbsp;&nbsp; 2oo2: λ<sub>DU</sub>τ</p>

<p class="formula">1oo2: [(1 − β)λ<sub>DU</sub>τ]² ÷ 3 + βλ<sub>DU</sub>τ ÷ 2 &nbsp;&nbsp;&nbsp; 2oo3: [(1 − β)λ<sub>DU</sub>τ]² + βλ<sub>DU</sub>τ ÷ 2</p>

λ<sub>DU</sub> is the dangerous undetected failure rate of one channel per hour (FIT × 10⁻⁹), τ the proof test interval in hours (years × 8,760) and β the fraction of those failures that hit all channels at once. The first term of each redundant equation is the chance that independent failures pile up between tests; the second is the common cause failure acting like a single channel. For more than two channels, IEC 61508-6 Table D.5 scales β with multiplication factors, which this calculator does not apply.

## 500 FIT, yearly proof tests, β of 5%

1. λ<sub>DU</sub>τ = {LAM:g} × 10⁻⁹ × {TI:g} × 8,760 = **{LT:.5f}**
2. Independent part of 1oo2: ({1 - BETA:.2f} × {LT:.5f})² ÷ 3 = {sci(IND12, 3)}
3. Common cause part: {BETA:.2f} × {LT:.5f} ÷ 2 = {sci(CCF, 3)}
4. PFDavg 1oo2 = **{sci(P0['1oo2'], 3)}**, risk reduction **{1 / P0['1oo2']:,.0f}**, SIL {sil(P0['1oo2'])}
5. PFDavg 2oo3 = {sci(IND23, 3)} + {sci(CCF, 3)} = **{sci(P0['2oo3'], 3)}**, risk reduction **{1 / P0['2oo3']:,.0f}**, SIL {sil(P0['2oo3'])}
6. Common cause share of 1oo2: {sci(CCF, 3)} ÷ {sci(P0['1oo2'], 3)} = **{SH12 * 100:.1f}%**

For comparison the single transmitter gives {sci(P0['1oo1'], 3)} and SIL {sil(P0['1oo1'])}.

## Stretching the proof test interval

The independent terms grow with τ², the common cause term with τ, so longer intervals push the redundant architectures up faster than the single channel on a log scale.

![Line chart of PFDavg on a log scale from 10⁻⁵ to 10⁻¹ against proof test interval from 0.25 to 5 years for 1oo1, 2oo2, 2oo3 and 1oo2, with dashed SIL boundaries; 1oo2 and 2oo3 stay inside the SIL 3 band over the whole 5 year range](/charts/pfdavg-architectures-vs-proof-test-interval.svg)

| Proof test interval (years) | 1oo1 | 1oo2 | 2oo3 | Independent share of 1oo2 |
|---|---|---|---|---|
{rows_t}
At five years the 1oo2 pair sits at {sci(P1_5['1oo2'])}, still SIL {sil(P1_5['1oo2'])}, while the single transmitter has fallen to {sci(P1_5['1oo1'])}. The independent share rises with the interval, so the benefit of redundancy is largest on short intervals and small β.

## Which voting for which SIL target

| Target | Usually enough at these inputs | What to watch |
|---|---|---|
| SIL 1 | 1oo1 | Proof test interval and test coverage |
| SIL 2 | 1oo1 with short intervals, or 1oo2 | Beta factor and SFF limits on hardware fault tolerance |
| SIL 3 | 1oo2 or 2oo3 | β dominates; diverse technology and separate impulse lines pay off |
| SIL 3 with few spurious trips | 2oo3 | Three channels cost more, and β needs Annex D scaling |

PFDavg is one of three SIL checks. The architectural constraints (hardware fault tolerance and [safe failure fraction](/engineering/safe-failure-fraction/)) and systematic capability must also be met before a voting choice is final.
''')


# ---------------------------------------------------------------- transmitter turndown accuracy
INH2O = 249.08891
URL, SPAN = 250.0, 50.0  # inH2O
REF, TA, TB, DT, STAB = 0.0004, 0.000125, 0.000625, 28.0, 0.002


def tda(url, span, ref=REF, ta=TA, tb=TB, dt=DT, stab=STAB):
    td = url / span
    et = (ta * td + tb) * dt / 28
    es = stab * td
    rss = math.sqrt(ref ** 2 + et ** 2 + es ** 2)
    ws = ref + et + es
    return td, et, es, rss, ws


TD0, ET0, ES0, RSS0, WS0 = tda(URL, SPAN)
RSS0_in = RSS0 * SPAN
print('tda', TD0, ET0, ES0, RSS0, WS0, RSS0_in)
RT_only = math.sqrt(REF ** 2 + ET0 ** 2)


def coef(td):  # Rosemount 3051C ranges 2 to 5 ambient temperature coefficients (per 28 C)
    return (0.000125, 0.000625) if td <= 5 else (0.00025, 0.00125)


def tda_sheet(td, stab=STAB):
    a, b = coef(td)
    return tda(URL, URL / td, ta=a, tb=b, stab=stab)


rows_td = ''
for td in [1, 2, 5, 10, 20, 50, 100, 150]:
    _, et, es, rss, ws = tda_sheet(td)
    rows_td += f'| {td:g}:1 | {URL / td:.2f} | {et * 100:.3f}% | {es * 100:.2f}% | {rss * 100:.2f}% | {rss * URL / td:.2f} |\n'
TDS = [1 + 0.5 * i for i in range(199)]
curve_all = [(t, tda_sheet(t)[3] * 100) for t in TDS]
curve_nost = [(t, tda_sheet(t, stab=0)[3] * 100) for t in TDS]
assert abs(dict(curve_all)[5.0] - RSS0 * 100) < 1e-9
line_chart('transmitter-error-percent-span-vs-turndown',
           'Probable error of a 250 inH₂O transmitter against turndown',
           'Turndown (URL ÷ calibrated span)', 'Error, % of calibrated span (RSS)',
           [('Reference + temperature + 10 year stability', curve_all), ('Reference + temperature only', curve_nost)],
           xticks=[0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100], yticks=[0, 4, 8, 12, 16, 20, 24],
           xlim=(0, 100), ylim=(0, 24),
           notes=[('point', 5, RSS0 * 100, ''), ('text', 45, 2.9, f'Default 5:1 (50 inH₂O): {RSS0 * 100:.2f}%')],
           legend_xy=(90, 66))
TD10 = tda_sheet(10)
TD100 = tda_sheet(100)

P('engineering', 'transmitter-turndown-accuracy-calculator', f'''
title: Transmitter Turndown Accuracy Calculator (Re-ranging Error)
description: See how re-ranging a pressure transmitter to a smaller span inflates its error: turndown, temperature effect, stability drift and total error in % of span.
category: engineering
{intro("A pressure transmitter ranged well below its upper range limit keeps its reference accuracy but not its other specifications. This transmitter turndown accuracy calculator scales the URL based temperature and stability terms to the calibrated span and combines them into one probable error.",
       "Instrument engineers use it before re-ranging a spare transmitter, choosing a sensor range or explaining why a low range DP reading drifts. The defaults follow a published coplanar DP transmitter [accuracy specification](ib:pressure-transmitter-accuracy-specifications).", 'transmitter turndown accuracy calculator')}
keywords: [transmitter turndown accuracy calculator, pressure transmitter turndown, transmitter re-ranging accuracy, total probable error transmitter, rangedown accuracy, percent of URL to percent of span, dp transmitter accuracy]
published: {D}
updated: {D}
chart: {{ x: span, y: rss, from: 5, to: 250 }}
variables:
  - {{ id: url, label: Upper range limit (URL) of the sensor, family: pressure, unit: inH2O, imperialUnit: inH2O, default: {URL:g}, min: 0 }}
  - {{ id: span, label: Calibrated span, family: pressure, unit: inH2O, imperialUnit: inH2O, default: {SPAN:g}, min: 0 }}
  - {{ id: ref, label: Reference accuracy, family: percent, unit: '%', default: {REF * 100:g}, min: 0, help: 'In % of span at this turndown, from the data sheet.' }}
  - {{ id: ta, label: Temperature effect URL part (% of URL), family: percent, unit: '%', default: {TA * 100:g}, min: 0 }}
  - {{ id: tb, label: Temperature effect span part (% of span), family: percent, unit: '%', default: {TB * 100:g}, min: 0 }}
  - {{ id: dt, label: Ambient temperature change, suffix: °C, default: {DT:g}, min: 0, help: 'The data sheet states the temperature effect per 28 °C (50 °F); it is scaled linearly here.' }}
  - {{ id: st, label: Long term stability (% of URL), family: percent, unit: '%', default: {STAB * 100:g}, min: 0 }}
  - {{ id: td, label: Turndown (URL ÷ span), decimals: 2 }}
  - {{ id: et, label: Temperature effect in % of span, family: percent, unit: '%', decimals: 3 }}
  - {{ id: es, label: Stability in % of span, family: percent, unit: '%', decimals: 3 }}
  - {{ id: rss, label: Probable error (root sum square), family: percent, unit: '%', decimals: 3 }}
  - {{ id: ws, label: Worst case error (straight sum), family: percent, unit: '%', decimals: 3 }}
  - {{ id: eu, label: Probable error in pressure units, family: pressure, unit: inH2O, imperialUnit: inH2O, decimals: 3 }}
equations:
  - td = url / span
  - et = (ta * td + tb) * dt / 28
  - es = st * td
  - rss = sqrt(ref^2 + et^2 + es^2)
  - ws = ref + et + es
  - eu = rss * span
faq:
  - q: Why does reference accuracy not grow with turndown in the defaults?
    a: "Because the data sheet holds it at ±0.04% of span up to a stated turndown; beyond that a separate equation applies. Enter the reference accuracy your data sheet gives at the turndown you plan, and the rest scales automatically."
  - q: Is the root sum square result the guaranteed accuracy?
    a: "No. It is a probable error that assumes the three terms are independent and random. The straight sum is the worst case. Manufacturers' own total performance figures also include static pressure effects, which this calculator leaves out."
related: [engineering/instrument-accuracy, engineering/turndown-ratio, engineering/calibration-error, engineering/dp-level-range, engineering/dp-flow-square-root, engineering/4-20ma-scaling]
''', f'''
## A 250 inH₂O cell ranged to 50 inH₂O

A DP transmitter with a range 2 sensor (URL 250 inH₂O) is pulled from stores and calibrated 0 to 50 inH₂O for a low flow orifice. The data sheet used here, for the Rosemount 3051C ranges 2 to 4, gives reference accuracy ±0.04% of span, a temperature effect of ±(0.0125% URL + 0.0625% span) per 28 °C up to 5:1 rangedown and long term stability of ±0.2% of URL for 10 years.

1. Turndown: {URL:g} ÷ {SPAN:g} = **{TD0:g}:1**
2. Temperature effect for a {DT:g} °C swing: 0.0125% × {TD0:g} + 0.0625% = **{ET0 * 100:.3f}% of span**
3. Stability over 10 years: 0.2% × {TD0:g} = **{ES0 * 100:.2f}% of span**
4. Probable error: √(0.04² + {ET0 * 100:.3f}² + {ES0 * 100:.2f}²) = **{RSS0 * 100:.3f}% of span**
5. Worst case: 0.04 + {ET0 * 100:.3f} + {ES0 * 100:.2f} = **{WS0 * 100:.3f}%**
6. In pressure: {RSS0 * 100:.3f}% × {SPAN:g} inH₂O = **{RSS0_in:.3f} inH₂O**

Without the stability term, reference and temperature alone combine to {RT_only * 100:.3f}% of span, close to the ±0.14% total performance Emerson quotes for ±28 °C changes from 1:1 to 5:1 rangedown, which also includes static pressure effect. The ten year drift is what turns a 0.13% instrument into a 1% one, and it is there only because the drift is a fixed slice of the URL.

## Percent of URL becomes percent of span times turndown

Any specification written as a share of the URL grows in proportion to turndown when it is expressed against the calibrated span. Terms written as a share of span do not.

<p class="formula">TD = URL ÷ span &nbsp;&nbsp;&nbsp; E<sub>T</sub> = (a × TD + b) × ΔT ÷ 28 &nbsp;&nbsp;&nbsp; E<sub>S</sub> = s × TD</p>

<p class="formula">E<sub>probable</sub> = √(E<sub>ref</sub>² + E<sub>T</sub>² + E<sub>S</sub>²) &nbsp;&nbsp;&nbsp; E<sub>worst</sub> = E<sub>ref</sub> + E<sub>T</sub> + E<sub>S</sub></p>

a is the URL part and b the span part of the temperature effect, ΔT the ambient change in °C and s the stability in % of URL. All errors come out in % of calibrated span; multiply by the span for engineering units. The pressures are stored in pascals, so any pressure unit works as long as URL and span use the same one. The root sum square assumes independent, random errors, which is the usual way to combine data sheet terms into a total probable error.

## What each step of turndown costs

The table holds the sensor at 250 inH₂O and the same coefficients, switching the temperature coefficients to the published 5:1 to 150:1 set (0.025% URL + 0.125% span) above 5:1. Reference accuracy is held at 0.04% for simplicity; above 10:1 the real figure is larger, so these rows are optimistic.

| Turndown | Span (inH₂O) | Temperature effect | 10 year stability | Probable error | Error (inH₂O) |
|---|---|---|---|---|---|
{rows_td}
![Line chart of probable error in percent of span against turndown from 1 to 100 for a 250 inH₂O transmitter; with 10 year stability the error climbs almost in a straight line to about {TD100[3] * 100:.0f}% at 100:1, without stability it stays below {tda_sheet(100, stab=0)[3] * 100:.1f}%; the 5:1 default is marked at {RSS0 * 100:.2f}%](/charts/transmitter-error-percent-span-vs-turndown.svg)

Look at the last column as well as the percentages. The absolute error in inH₂O falls only slowly as the span shrinks, because the URL terms stay the same size in pressure. At 150:1, the maximum the data sheet's 1.67 inH₂O minimum span allows, the probable error is larger than a quarter of the span when ten years of drift are counted. At 10:1 it is already {TD10[3] * 100:.2f}%.

## Before you re-range a transmitter

- **Pick the sensor range from the process, not from stores.** A sensor whose URL is two to five times the span keeps URL based terms small.
- **Shorten the calibration interval at high turndown.** The stability term scales with time as well as with turndown, so a yearly check at 20:1 sees far less drift than the ten year figure.
- **Use the reference accuracy equation for your turndown.** Past the data sheet limit, accuracy is no longer a flat percent of span.
- **Check the temperature swing at the installation.** An outdoor transmitter may see more than 28 °C; enter the real range.
- **Recompute after re-ranging.** A span change of 2:1 doubles every URL based term in % of span, even though the instrument is unchanged.
''')

print(len(DONE), 'pages:', ' '.join(DONE))
