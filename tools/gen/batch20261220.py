"""Batch daily/2026-12-20 (goes live 2026-12-20 at 07:30 IST): 2 calculators.
Engineering (MMSCFD natural gas converter: standard cubic feet per day to Sm3/h, Nm3/h, kg/h and MMBtu/d) and
electronics (RS-485 failsafe bias resistor, matching termination and the number of transceivers the bus can carry).
Every table, figure and worked example is computed here from the calculator defaults.
Shapes: explainer that ends on a decision table (MMSCFD), practical story that ends on advice (RS-485).

Sources opened in this run:
- EIA FAQ "How do I convert natural gas prices..." (faq.php?id=45&t=5): 2025 average heat content of natural gas
  delivered to end users about 1,037 Btu per cubic foot; cubic feet at 14.73 psia and 60 F since 1965
  (14.65 psia through 1964).
- EIA Natural Gas Annual glossary: dry natural gas measured in cubic feet at 60 F and 14.73 psia.
- EIA series nga_epg0_vgth_nus_btucfa: heat content of deliveries to consumers 1,036 (2023), 1,037 (2024),
  1,036 (2025) Btu per cubic foot.
- ISO 13443:1996 sample: standard reference conditions 288.15 K and 101.325 kPa for the real dry gas;
  101.325 kPa = 14.6959 psia; 0 C and 15 C at 101.325 kPa commonly called "normal" and "(metric) standard";
  ideal gas conversions between reference conditions, real gas conversions add a small compression factor term.
- Renesas AN1986 "External fail-safe biasing of RS-485 networks": unit load about 12 kOhm common mode resistance,
  32 unit loads = 375 Ohm, Z0 = 120 Ohm, VAB = VIT + VNoise (200 mV + 50 mV), RB >= (VS/VAB + 1)/(1/RCM + 4/Z0),
  RT2 = 2RB Z0/(2RB - Z0), nUL = 12 kOhm (1/RCM - 1/RB); biasing at one end often suffices up to 100 m.
- TI SLYT324 and SLYT514 (Analog Applications Journal): receiver thresholds +/-200 mV, 50 mV noise allowance,
  RFS = (VS/VAB + 1) x 27.8 Ohm, example 4.75 V gives 556 Ohm, RT2 134 Ohm, about 10 unit loads; newer
  transceivers with VIT+ = -10 mV need only 40 mV of bias, example 2.10 kOhm and 210 transceivers of 1/8 UL.
"""
import sys, math, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from page import page
from ib import intro as _intro
from svgchart import line_chart
D = '2026-12-20'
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


# ---------------------------------------------------------------- MMSCFD converter
R = 8.314462618
TB = (60 - 32) / 1.8 + 273.15          # 60 F in K
PSI = 6894.757293168
MAIR = 28.9647                          # g/mol, dry air
BTU = 1055.05585


def gas(Q, pb, SG, HV):
    """Q in MMSCFD, pb in psia, HV in Btu/scf. Returns flows per hour and per day."""
    mol_scf = pb * PSI * 0.028316846592 / (R * TB)
    n = Q * 1e6 * mol_scf / 86400                       # mol/s
    sm3h = n * R * 288.15 / 101325 * 3600
    nm3h = n * R * 273.15 / 101325 * 3600
    kgh = n * SG * MAIR / 1000 * 3600
    return dict(mol_scf=mol_scf, scf_lbmol=453.59237 / mol_scf, kmolh=n * 3.6, sm3h=sm3h, sm3d=sm3h * 24,
                nm3h=nm3h, kgh=kgh, lbh=kgh / 0.45359237, mmbtud=Q * HV, gjd=Q * HV * BTU / 1e3,
                mw=Q * 1e6 * HV * BTU / 86400 / 1e6, M=SG * MAIR)


gQ, gSG, gHV = 25.0, 0.6, 1036.0
G = gas(gQ, 14.73, gSG, gHV)
G6 = gas(gQ, 14.696, gSG, gHV)
U = gas(1, 14.73, gSG, gHV)
U6 = gas(1, 14.696, gSG, gHV)
assert abs(U6['scf_lbmol'] - 379.48) < 0.01
print('gas', G)

rates = [1, 5, 10, 25, 50, 100, 250, 500, 1000]
tabg = ''
for q in rates:
    d = gas(q, 14.73, gSG, gHV)
    tabg += f"| {q:,} | {d['sm3d']:,.0f} | {d['sm3h']:,.0f} | {d['nm3h']:,.0f} | {d['kgh']:,.0f} | {d['mmbtud']:,.0f} | {d['mw']:,.1f} |\n"

# figure: mass flow per MMSCFD against specific gravity
sgs = [0.55 + i * 0.0025 for i in range(0, 201)]
line_chart('mmscfd-mass-flow-vs-specific-gravity',
           'Mass flow of 1 MMSCFD rises in step with gas gravity',
           'Gas specific gravity (air = 1)', 'Mass flow of 1 MMSCFD (kg/h)',
           [('1 MMSCFD on the 14.73 psia base', [(s, gas(1, 14.73, s, gHV)['kgh']) for s in sgs])],
           xticks=[0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1.0, 1.05], yticks=[700, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500],
           xlim=(0.55, 1.05), ylim=(700, 1500),
           notes=[('point', gSG, U['kgh'], ''),
                  ('hline', U['kgh'], f"SG {gSG:g}: {U['kgh']:.0f} kg/h"),
                  ('vline', 16.043 / MAIR, 'pure methane')],
           legend_xy=(110, 80))
assert abs(gas(1, 14.73, 0.6, gHV)['kgh'] * gQ - G['kgh']) < 1e-6

P('engineering', 'mmscfd-converter', f'''
title: MMSCFD Converter (Natural Gas to Sm3/h, Nm3/h, kg/h)
description: Convert natural gas flow in MMSCFD to Sm3/d, Sm3/h, Nm3/h, kmol/h, kg/h and MMBtu/d, with the 14.73 or 14.696 psia base and gas gravity.
category: engineering
{intro("Gas plant capacities, pipeline nominations and sales contracts quote flow in million standard cubic feet per day. This MMSCFD converter turns that figure into metric standard and normal cubic metres, molar flow, mass flow and daily energy, using the pressure base you choose and the gas gravity.",
       "Process engineers use it when a US style datasheet meets a metric flow meter, a compressor curve or an energy balance, and when they need [the meaning of MMSCFD](ib:what-is-mmscfd-natural-gas-flow-rate) spelled out.", 'mmscfd converter')}
keywords: [mmscfd converter, mmscfd to m3/h, mmscfd to nm3/h, mmscfd to sm3/d, mmscfd to kg/h, mmscfd to mmbtu, million standard cubic feet per day, natural gas flow conversion]
published: {D}
updated: {D}
variables:
  - {{ id: Q, label: Gas flow, suffix: MMSCFD, default: {gQ:g}, min: 0 }}
  - id: pb
    label: Pressure base of the standard cubic foot (at 60 °F)
    default: 14.73
    options:
      - {{ label: '14.73 psia (EIA and US gas sales)', value: 14.73 }}
      - {{ label: '14.696 psia (1 atm, 101.325 kPa)', value: 14.696 }}
  - {{ id: SG, label: Gas specific gravity (air = 1), default: {gSG:g}, min: 0.1, help: 'Molar mass of the gas divided by 28.9647 g/mol for dry air. Pipeline natural gas is usually close to 0.6.' }}
  - {{ id: HV, label: Gross heating value, suffix: Btu/scf, default: {gHV:g}, min: 0, help: 'EIA reports 1,036 Btu per cubic foot as the 2025 US average for gas delivered to consumers. Use the value on your gas analysis.' }}
  - {{ id: scfd, label: Standard cubic feet per day, suffix: scf/d, decimals: 0 }}
  - {{ id: Sh, label: 'Standard flow (15 °C, 101.325 kPa)', family: flow, unit: m3h, decimals: 1 }}
  - {{ id: Sd, label: 'Standard flow per day (15 °C, 101.325 kPa)', suffix: Sm³/d, decimals: 0 }}
  - {{ id: Nh, label: 'Normal flow (0 °C, 101.325 kPa)', family: flow, unit: m3h, decimals: 1 }}
  - {{ id: nk, label: Molar flow, suffix: kmol/h, decimals: 2 }}
  - {{ id: m, label: Mass flow, family: massflow, unit: kgh, imperialUnit: lbh, decimals: 1 }}
  - {{ id: E, label: Energy flow, suffix: MMBtu/d, decimals: 0 }}
  - {{ id: Pth, label: Thermal power (gross heating value), family: power, unit: MW, decimals: 2 }}
equations:
  - scfd = Q * 1e6
  - nk = Q * 1e6 * pb * 6894.757293168 * 0.028316846592 / (8.314462618 * 288.705555556) / 86400 * 3.6
  - Sh = nk / 3.6 * 8.314462618 * 288.15 / 101325
  - Sd = Sh * 86400
  - Nh = nk / 3.6 * 8.314462618 * 273.15 / 101325
  - m = nk / 3.6 * SG * 28.9647 / 1000
  - E = Q * HV
  - Pth = Q * 1e6 * HV * 1055.05585 / 86400
chart: {{ x: SG, y: m, from: 0.55, to: 1.05 }}
faq:
  - q: Is 1 MMSCFD the same as 1 MMcf/d?
    a: "In most US usage, yes: both mean one million cubic feet per day at the standard temperature and pressure base of the contract. The S only makes it explicit that the volume is at standard conditions, not at line conditions. Check which pressure base applies before converting."
  - q: Can I convert MMSCFD to actual cubic metres per hour in the pipe?
    a: "Not from this page alone. Actual volume depends on line pressure, temperature and compressibility. Convert to Sm³/h here, then use the gas flow correction calculator with the line conditions to get actual m³/h."
related: [engineering/gas-flow-correction, chemistry/gas-density, chemistry/molar-flow-rate, engineering/mass-flow-rate, conversion/flow-rate-converter, engineering/pipe-flow-velocity]
''', f'''
## What MMSCFD actually counts

MMSCFD stacks two Roman numeral thousands (M × M = one million) in front of standard cubic feet per day. The word that matters is standard. A standard cubic foot is not a volume you can see in the pipe; it is a fixed amount of gas, the amount that would fill one cubic foot at a reference temperature and pressure. That makes MMSCFD a molar flow in disguise, and any conversion to metric units, mass or energy goes through moles.

The US reference temperature is 60 °F. The pressure base is where confusion starts. The EIA has measured gas at 14.73 psia and 60 °F since 1965, and its glossary defines dry gas volumes on that base. Engineering data books often use 14.696 psia, which is exactly one standard atmosphere (101.325 kPa). Metric practice moves the temperature as well: ISO 13443 sets 15 °C and 101.325 kPa as the standard reference conditions for natural gas, and notes that 0 °C at the same pressure is what is commonly called normal.

## Converting {gQ:g} MMSCFD step by step

The calculator treats the gas as ideal between reference states, which ISO 13443 describes as accurate to about 0.01% for natural gases. Real gas compressibility at these near atmospheric conditions shifts results by a fraction of a percent at most.

<p class="formula">n = Q × 10⁶ × p<sub>b</sub> × 0.0283168 ÷ (R × 288.706 K) &nbsp;&nbsp; V<sub>S</sub> = nR × 288.15 ÷ 101325 &nbsp;&nbsp; ṁ = n × SG × 28.9647 g/mol</p>

Take the defaults: {gQ:g} MMSCFD on the 14.73 psia base, specific gravity {gSG:g} and {gHV:,.0f} Btu/scf.

1. One standard cubic foot holds 14.73 × 6894.76 × 0.0283168 ÷ (8.31446 × 288.706) = **{U['mol_scf']:.4f} mol**, or {U['scf_lbmol']:.1f} scf per lb mol.
2. Molar flow: {gQ:g} × 10⁶ × {U['mol_scf']:.4f} ÷ 24 = {G['kmolh'] * 1000:,.0f} mol/h = **{G['kmolh']:,.1f} kmol/h**.
3. Standard flow at 15 °C: {G['kmolh'] * 1000:,.0f} mol/h × 8.31446 × 288.15 ÷ 101325 = **{G['sm3h']:,.0f} Sm³/h**, or {G['sm3d']:,.0f} Sm³/d.
4. Normal flow at 0 °C scales by 273.15 ÷ 288.15: **{G['nm3h']:,.0f} Nm³/h**.
5. Molar mass is {gSG:g} × 28.9647 = {G['M']:.2f} g/mol, so the mass flow is **{G['kgh']:,.0f} kg/h** ({G['lbh']:,.0f} lb/h).
6. Energy: {gQ:g} × {gHV:,.0f} = **{G['mmbtud']:,.0f} MMBtu/d**, which is {G['gjd']:,.0f} GJ/d or **{G['mw']:.1f} MW** of gross heat input.

On the 14.696 psia base the same {gQ:g} MMSCFD is {G6['sm3h']:,.0f} Sm³/h and {G6['kgh']:,.0f} kg/h. The difference, {(G['sm3h'] / G6['sm3h'] - 1) * 100:.2f}%, is the ratio of the two pressure bases, and on a long sales contract it is real money.

## Conversion table for common plant and pipeline rates

Computed on the 14.73 psia base with specific gravity {gSG:g} and {gHV:,.0f} Btu/scf. Every column scales linearly with flow, so the first row gives the factor per MMSCFD.

| MMSCFD | Sm³/d (15 °C) | Sm³/h (15 °C) | Nm³/h (0 °C) | kg/h | MMBtu/d | MW (gross) |
|---|---|---|---|---|---|---|
{tabg}
Volume columns do not depend on the gas composition; mass and energy do. A lean gas and a rich associated gas at the same MMSCFD carry the same number of molecules but very different kilograms and heat.

## Heavier gas, more kilograms per standard cubic foot

![Line chart of mass flow for 1 MMSCFD on the 14.73 psia base against gas specific gravity from 0.55 to 1.05, with pure methane and the 0.6 default marked](/charts/mmscfd-mass-flow-vs-specific-gravity.svg)

Mass flow is a straight line through the origin in specific gravity, so a gas at 0.9 carries half as much mass again as one at 0.6 for the same MMSCFD. The vertical dashed line marks {16.043 / MAIR:.4f}, pure methane (16.043 ÷ 28.9647). On the 14.696 psia base the line sits only {(U['kgh'] - U6['kgh']):.1f} kg/h lower at SG {gSG:g}, a small gap next to the effect of composition. That is why compressor and flare studies should take specific gravity from the gas analysis, not from a generic 0.6. For gas density at line conditions, use the [gas density calculator](/chemistry/gas-density/).

## Which reference to write on the datasheet

| Situation | Use | Why |
|---|---|---|
| US gas sales, EIA statistics, tariffs | 14.73 psia, 60 °F | The EIA pressure base since 1965 |
| Process simulation, data book tables | 14.696 psia, 60 °F | Equals 101.325 kPa, one atmosphere |
| International trade, ISO metering | 15 °C, 101.325 kPa (Sm³) | ISO 13443 standard reference conditions |
| European and Indian plant specs quoting Nm³ | 0 °C, 101.325 kPa (Nm³) | Called normal conditions in ISO 13443 |
| Sizing a meter or a line | Actual m³/h at line P and T | Velocity and meter range depend on actual volume |

Whatever the column, write the reference conditions next to the number. An unlabelled m³/h can be off by 5.5% between normal and standard, and much more if it was actual. The [different natural gas flow meters](ib:types-of-natural-gas-flow-meters) all report standard volume only after a pressure and temperature correction.
''')

# ---------------------------------------------------------------- RS-485 bias resistor
RUL = 12000.0
RCM = 375.0


def rs(Vs, Vit, Vn, Z0, ul, N, Rb):
    Vreq = Vit + Vn
    Rbd = (Vs / Vreq + 1) / (1 / RCM + 4 / Z0)
    RT2 = 2 * Rb * Z0 / (2 * Rb - Z0)
    nul = RUL * (1 / RCM - 1 / Rb)
    nmax = max(0, math.floor(nul / ul + 1e-9))
    Rd = 1 / (1 / Z0 + 1 / RT2)
    Vidle = Vs / (1 + Rb * N * ul / RUL + 2 * Rb / Rd)
    ok = Vidle >= Vreq - 1e-12 and N <= nmax
    return dict(Vreq=Vreq, Rbd=Rbd, RT2=RT2, nul=nul, nmax=nmax, Rd=Rd, Vidle=Vidle, ok=ok)


rVs, rVit, rVn, rZ0, rul, rN, rRb = 4.75, 0.2, 0.05, 120.0, 1.0, 8, 549.0
S = rs(rVs, rVit, rVn, rZ0, rul, rN, rRb)
assert abs(S['Rbd'] - 555.6) < 0.1          # TI SLYT324: 556 Ohm
assert abs(rs(4.75, 0.25, 0.05, 120, 1, 0, 467.6)['Rbd'] - 467.6) < 0.1   # Renesas AN1986: 467.6 Ohm
# the design equation is exact at the common mode limit
lim = rs(rVs, rVit, rVn, rZ0, 1, RUL * (1 / RCM - 1 / S['Rbd']), S['Rbd'])
assert abs(lim['Vidle'] - S['Vreq']) < 1e-9
print('rs485', S)

# cases table
cases = [('5 V, ±200 mV receivers, 1 UL', 4.75, 0.2, 1.0, 549),
         ('5 V, ±200 mV receivers, 1/8 UL', 4.75, 0.2, 0.125, 549),
         ('3.3 V, ±200 mV receivers, 1 UL', 3.05, 0.2, 1.0, 365),
         ('3.3 V, failsafe receivers (minus 10 mV), 1/8 UL', 3.05, -0.01, 0.125, 2100),
         ('5 V, ±200 mV receivers, 1 kΩ bias', 4.75, 0.2, 1.0, 1000)]
tabr = ''
CR = []
for name, vs, vit, ul, rb in cases:
    d = rs(vs, vit, rVn, rZ0, ul, rN, rb)
    d['Vreq_'] = vit + rVn
    CR.append(d)
    vtxt = f"{d['Vidle'] * 1000:.0f} mV" if d['nmax'] >= rN else 'not allowed, over the load limit'
    tabr += (f"| {name} | {d['Rbd']:.0f} Ω | {rb:g} Ω | {d['RT2']:.0f} Ω | {d['nmax']} | {vtxt} |\n")

# figure 1: idle voltage against number of 1 UL transceivers for three bias resistors
fig1 = []
for rb in (470, 549, 1000):
    nm = rs(rVs, rVit, rVn, rZ0, 1, 0, rb)['nmax']
    fig1.append((f'{rb:g} Ω bias (up to {nm} UL)', [(k * 0.1, rs(rVs, rVit, rVn, rZ0, 1, k * 0.1, rb)['Vidle'] * 1000) for k in range(0, int(nm * 10) + 1)]))
line_chart('rs485-idle-voltage-vs-transceivers',
           'Idle bus voltage falls as transceivers are added (4.75 V supply)',
           'Transceivers on the bus (1 unit load each)', 'Idle differential voltage VAB (mV)',
           fig1,
           xticks=[0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22], yticks=[100, 150, 200, 250, 300, 350],
           xlim=(0, 22), ylim=(100, 350),
           notes=[('hline', S['Vreq'] * 1000, '250 mV needed (200 mV threshold + 50 mV noise)'),
                  ('point', rN, S['Vidle'] * 1000, '')],
           legend_xy=(380, 70))
assert abs(rs(rVs, rVit, rVn, rZ0, 1, rN, 549)['Vidle'] - S['Vidle']) < 1e-12
assert S['ok'] and S['nmax'] == 10 and CR[2]['nmax'] == 0 and CR[3]['nmax'] == 210 and not CR[4]['ok']

# figure 2: maximum transceivers against bias resistor for unit load ratings
rbs = [400 + i * 5 for i in range(0, 321)]
fig2 = []
for ul, lab in ((1, '1 UL'), (0.5, '1/2 UL'), (0.25, '1/4 UL'), (0.125, '1/8 UL')):
    fig2.append((lab, [(r, RUL * (1 / RCM - 1 / r) / ul) for r in rbs]))
line_chart('rs485-max-transceivers-vs-bias-resistor',
           'How many transceivers fit next to the bias resistors',
           'Bias resistor RB (Ω)', 'Maximum transceivers on the bus',
           fig2,
           xticks=[400, 600, 800, 1000, 1200, 1400, 1600, 1800, 2000], yticks=[0, 40, 80, 120, 160, 200, 240],
           xlim=(400, 2000), ylim=(0, 240),
           notes=[('vline', S['Rbd'], f"{S['Rbd']:.0f} Ω for 4.75 V"),
                  ('point', rRb, S['nul'], '')],
           legend_xy=(270, 68), legend_row=True)
assert abs(RUL * (1 / RCM - 1 / rRb) - S['nul']) < 1e-12

P('electronics', 'rs485-bias-resistor-calculator', f'''
title: RS-485 Bias Resistor Calculator (Failsafe and Termination)
description: Size RS-485 failsafe bias resistors, the matching termination resistor and the number of transceivers allowed, and check the idle bus voltage.
category: electronics
{intro("When no driver is talking, an RS-485 line terminated at both ends sits at almost 0 V, right inside the receivers' undefined zone. This RS-485 bias resistor calculator sizes the pull-up and pull-down pair, the termination that keeps the line matched, and the idle differential voltage left for your node count.",
       "Embedded and automation engineers use it when a Modbus RTU network throws framing errors between messages, or when [termination and biasing resistors](ib:rs485-termination-biasing-resistors) are added to an existing bus.", 'rs-485 bias resistor calculator')}
keywords: [rs485 bias resistor calculator, rs-485 failsafe biasing, rs485 termination resistor, rs485 pull up pull down resistor, modbus bias resistor, rs485 unit load, rs485 idle bus voltage]
published: {D}
updated: {D}
variables:
  - {{ id: Vs, label: Minimum supply voltage of the bias network, family: voltage, unit: V, default: {rVs:g}, min: 0, help: 'Use the low end of the supply tolerance: 4.75 V for a 5 V rail at minus 5%.' }}
  - {{ id: Vit, label: Receiver input threshold (worst case), family: voltage, unit: mV, default: {rVit * 1000:g}, help: 'Standard RS-485 receivers switch anywhere within ±200 mV. Full failsafe parts state a much smaller positive threshold in their datasheet.' }}
  - {{ id: Vn, label: Differential noise allowance, family: voltage, unit: mV, default: {rVn * 1000:g}, min: 0 }}
  - {{ id: Z0, label: Cable characteristic impedance, family: resistance, unit: ohm, default: {rZ0:g}, min: 1 }}
  - id: ul
    label: Load of each transceiver
    default: 1
    options:
      - {{ label: '1 unit load (12 kΩ)', value: 1 }}
      - {{ label: '1/2 unit load', value: 0.5 }}
      - {{ label: '1/4 unit load', value: 0.25 }}
      - {{ label: '1/8 unit load', value: 0.125 }}
  - {{ id: N, label: Transceivers on the bus, default: {rN}, min: 0, decimals: 0 }}
  - {{ id: Rb, label: Bias resistor you fit (each of the pair), family: resistance, unit: ohm, default: {rRb:g}, min: 1 }}
  - {{ id: Vreq, label: Idle voltage needed, family: voltage, unit: mV, decimals: 0 }}
  - {{ id: Rbd, label: Calculated bias resistor (at the loading limit), family: resistance, unit: ohm, decimals: 1 }}
  - {{ id: RT2, label: Termination at the biased end, family: resistance, unit: ohm, decimals: 1 }}
  - {{ id: nmax, label: Maximum transceivers with this bias resistor, decimals: 0 }}
  - {{ id: Vab, label: Idle differential voltage with your node count, family: voltage, unit: mV, decimals: 0 }}
  - id: st
    label: Result
    decimals: 0
    bands:
      - {{ max: 0.5, label: 'Fails: idle voltage below the need, or more transceivers than the bias network allows', color: '#dc2626' }}
      - {{ max: 1e9, label: 'Passes: enough idle voltage within the common mode load limit', color: '#16a34a' }}
equations:
  - Vreq = Vit + Vn
  - Rbd = (Vs / Vreq + 1) / (1 / 375 + 4 / Z0)
  - RT2 = 2 * Rb * Z0 / (2 * Rb - Z0)
  - nmax = max(0, floor(12000 * (1 / 375 - 1 / Rb) / ul))
  - Vab = Vs / (1 + Rb * N * ul / 12000 + 2 * Rb * (1 / Z0 + 1 / RT2))
  - st = step(Vab - Vreq + 1e-9) * step(nmax - N + 0.5)
chart: {{ x: N, y: Vab, from: 0, to: 10 }}
faq:
  - q: Where do the bias resistors go?
    a: "At one point on the bus, normally at one of the two ends: a pull-up from A to the supply and a pull-down from B to ground, next to that end's termination. Renesas notes that for runs up to about 100 m, biasing at one end is often enough. Biasing several nodes in parallel lowers the effective resistance and eats into the transceiver count."
  - q: Why is my calculated resistor so much smaller than the 4.7 kOhm or 10 kOhm on many boards?
    a: "With two 120 Ω terminations the line looks like 60 Ω between A and B, so large pull-ups only produce a few millivolts of idle voltage. Those values work only on short unterminated buses or with receivers that are failsafe by design."
related: [electronics/i2c-pull-up-resistor, electronics/uart-baud-rate-error, electronics/voltage-divider, electronics/microstrip-impedance, engineering/loop-resistance]
''', f'''
## Eight Modbus nodes and an idle line that chatters

A panel builder wires eight Modbus RTU slaves on a twisted pair with a 120 Ω resistor at each end, as every guide says. The master polls fine, yet the receivers log garbage bytes between frames. The cause is the idle line. With both drivers off, the two terminations pull A and B together, the differential voltage is close to zero, and the standard receivers are free to flip anywhere within ±200 mV. TI's notes on failsafe biasing describe exactly this: a noise free bus would need a threshold of 200 mV, and allowing 50 mV of noise sets the bias target at 250 mV.

The fix is a pull-up on A and a pull-down on B at one end. With the defaults (4.75 V worst case supply, {rN} transceivers of 1 unit load, a {rRb:g} Ω pair) the bus idles at **{S['Vidle'] * 1000:.0f} mV**, above the {S['Vreq'] * 1000:.0f} mV needed, and the biased end needs a **{S['RT2']:.1f} Ω** termination instead of 120 Ω.

## Two limits that fix the resistor value

The bias resistors have to satisfy two things at once. They must hold A above B by V<sub>AB</sub> across a line loaded by two terminations, and the driver still has to see no more than its rated common mode load, 32 unit loads of 12 kΩ each, or 375 Ω. Solving both together gives the equation in Renesas AN1986 and TI SLYT324:

<p class="formula">R<sub>B</sub> = (V<sub>S</sub> ÷ V<sub>AB</sub> + 1) ÷ (1/375 Ω + 4/Z<sub>0</sub>) &nbsp;&nbsp; R<sub>T2</sub> = 2R<sub>B</sub>Z<sub>0</sub> ÷ (2R<sub>B</sub> − Z<sub>0</sub>) &nbsp;&nbsp; n<sub>UL</sub> = 12 kΩ × (1/375 Ω − 1/R<sub>B</sub>)</p>

For 120 Ω cable the denominator is 1/375 + 4/120 = 0.036, which is where TI's shorthand R<sub>B</sub> = (V<sub>S</sub>/V<sub>AB</sub> + 1) × 27.8 Ω comes from.

Worked through with the defaults:

- V<sub>AB</sub> = 200 + 50 = {S['Vreq'] * 1000:.0f} mV.
- R<sub>B</sub> = ({rVs:g} ÷ {S['Vreq']:g} + 1) ÷ 0.036 = **{S['Rbd']:.1f} Ω**, matching TI's 556 Ω example. Fit {rRb:g} Ω, the E96 value just below, as TI does: going above the calculated value would leave the bus short of voltage at full load.
- R<sub>T2</sub> = 2 × {rRb:g} × 120 ÷ (2 × {rRb:g} − 120) = **{S['RT2']:.1f} Ω**, so that R<sub>T2</sub> in parallel with the two bias resistors in series still looks like 120 Ω.
- Unit loads left for transceivers: 12000 × (1/375 − 1/{rRb:g}) = {S['nul']:.2f}, so **{S['nmax']} transceivers** of 1 UL.
- Idle voltage with {rN} nodes: the line between A and B is 120 Ω in parallel with {S['RT2']:.1f} Ω = {S['Rd']:.1f} Ω, the transceivers add a common mode path of 12000 ÷ {rN} = {RUL / rN:.0f} Ω on each wire, and solving the divider gives V<sub>AB</sub> = {rVs:g} ÷ (1 + {rRb:g} × {rN} ÷ 12000 + 2 × {rRb:g} ÷ {S['Rd']:.1f}) = **{S['Vidle'] * 1000:.0f} mV**.

The divider equation is exact for this circuit. At the loading limit it gives back exactly the V<sub>AB</sub> the design equation started from, which the generator checks.

## Bigger resistors, more nodes, less margin

![Line chart of idle differential voltage against the number of 1 unit load transceivers for 470, 549 and 1000 Ohm bias resistors, with the 250 mV requirement as a dashed line and the default of 8 nodes on 549 Ohm marked at 254 mV](/charts/rs485-idle-voltage-vs-transceivers.svg)

Each line stops at the node count its bias resistor allows. A 470 Ω pair gives the most idle voltage but runs out of common mode budget after six nodes; 1 kΩ leaves room for twenty but its line sits under the 250 mV target from the start. Every node pulls the voltage down a little more, because its 12 kΩ input adds load to both wires. The {rRb:g} Ω line ends just above 250 mV at its limit, which is the balance the design equation is built around.

| Network | Calculated R<sub>B</sub> | R<sub>B</sub> fitted | R<sub>T2</sub> | Max transceivers | Idle V<sub>AB</sub> with {rN} nodes |
|---|---|---|---|---|---|
{tabr}
The fifth row shows why bias values are not swapped freely. Raising the pair to 1 kΩ lets more nodes in but drops the idle voltage to {CR[4]['Vidle'] * 1000:.0f} mV, under the 250 mV a ±200 mV receiver needs. The third row is worse: at 3.05 V the equation asks for {CR[2]['Rbd']:.0f} Ω, which is already below the 375 Ω common mode limit by itself, so no bias pair leaves room for even one transceiver.

![Line chart of maximum transceiver count against bias resistor value from 400 to 2000 Ohm for 1, 1/2, 1/4 and 1/8 unit load transceivers](/charts/rs485-max-transceivers-vs-bias-resistor.svg)

The second chart shows the other side. Fractional unit load transceivers multiply the count: at {rRb:g} Ω the bias network leaves about {S['nul']:.0f} unit loads, which is {math.floor(S['nul'] / 0.125 + 1e-9)} transceivers of 1/8 UL.

## When the bias resistors can be smaller, or go

On a 3.3 V bus with ±200 mV receivers, external biasing simply runs out of room, as the table shows. The answer there is a receiver that is failsafe by design. TI's 2013 note lists a newer transceiver whose positive threshold is minus 10 mV; with 50 mV of noise it needs only 40 mV of bias, and the same equation then allows 2.10 kΩ resistors and 210 transceivers of 1/8 UL from a 3.05 V minimum supply (the fourth row). Enter its threshold as minus 10 mV to see the effect. On a 5 V bus with older receivers, keep the bias pair at or just below the calculated value, put it at one end, and recheck the count whenever nodes are added. For the wider picture of where RS-485 fits against point to point links, see this comparison of [RS-232 and RS-485 in industrial automation](ib:rs232-vs-rs485-in-industrial-automation).
''')
print(len(DONE), 'pages:', ' '.join(DONE))
