"""Part C expansion (2026-12-05): 30 pages. No priority pages and no engineering/electrical/electronics pages qualified; the physics/chemistry/math/statistics backlog lines are all featured pages and were skipped. 30 pages from the top of the rest of the backlog (4 ecology, 26 finance). Assembled from five sections; edits applied in place by inplace.edit. Run once on the original files."""

# ======================================================================= SECTION _expand_c1.py
"""Expand (2026-12-05), section c1: ecology/shower-water, ecology/wind-turbine-power, ecology/ev-charging-time,
ecology/flight-emissions, finance/kvp, finance/real-return.
Rewrites each intro as 2 short paragraphs, adds worked examples, practice notes, computed reference tables,
Common mistakes and FAQs. Every number is computed here from each page's default inputs and equations.
Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-05'
M = chr(0x2212)


def c(x, d=0):
    return f"{x:,.{d}f}"


def inr(x):
    """Indian digit grouping, whole rupees."""
    s = str(int(round(x)))
    if len(s) <= 3:
        return '₹' + s
    head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2:
        parts.insert(0, head[-2:])
        head = head[:-2]
    if head:
        parts.insert(0, head)
    return '₹' + ','.join(parts) + ',' + tail


def hm(h):
    m = round(h * 60)
    return f"{m // 60} h {m % 60:02d} min"


# ---------------------------------------------------------------- Shower water
t, f, n = 8.0, 10.0, 21.0
per = f * t                      # litres
yr = per * n * 52 / 1000         # m3
kpm = 1000 * 4.186 * 25 / 3600   # kWh per m3 at 25 C rise
kwh = yr * kpm
assert per == 80 and abs(yr - 87.36) < 1e-9 and abs(kwh - 2539.5) < 0.1
kwh_l = 4.186 * 25 / 3600
# low-flow swap: 10 -> 7 L/min, and 2 minutes shorter
lf = 7.0
yr_lf = lf * t * n * 52 / 1000
save_lf = yr - yr_lf
yr_short = f * (t - 2) * n * 52 / 1000
yr_both = lf * (t - 2) * n * 52 / 1000
save_both = yr - yr_both
pct_both = save_both / yr * 100
assert abs(pct_both - 47.5) < 0.01
# heater type: kWh delivered per year -> bought energy at efficiency
heaters = [('Electric storage or instant heater', 0.95), ('Gas boiler (condensing)', 0.88),
           ('Heat pump water heater (COP 3)', 3.0), ('Solar thermal with electric backup (60% solar)', None)]
hrows = ''
for name, eff in heaters:
    if eff is None:
        bought = kwh * 0.4 / 0.95
    else:
        bought = kwh / eff
    hrows += f"| {name} | {c(bought)} kWh |\n"
# per-shower energy and bucket test
bucket_s = 5 / f * 60
# temperature rise sensitivity
dts = [15, 20, 25, 30, 35]
drows = ''.join(f"| {dt} °C | {per * 4.186 * dt / 3600:.2f} kWh | {c(yr * 1000 * 4.186 * dt / 3600)} kWh |\n" for dt in dts)

edit('ecology/shower-water', date=U,
     intro=("Every shower uses a volume of water set by flow rate and minutes, plus the energy needed to heat it. "
            "This shower water calculator turns shower length, flow rate and showers per week into litres per shower, cubic metres per year and heating kWh.\n\n"
            "Households use it to see what a low-flow head or a shorter shower would save, and sustainability "
            "teams use it to size hot water demand in homes, hostels and gyms."),
     phrase='shower water calculator',
     replace=[('- About **2,530 kWh** a year to heat (25 °C rise)', f'- About **{c(kwh)} kWh** a year to heat (25 °C rise)')],
     body_add=f'''## Worked example: low-flow head plus a shorter shower

Start from the default household: {t:.0f}-minute showers at {f:.0f} L/min, {n:.0f} showers a week.

- Water per shower = {f:.0f} × {t:.0f} = **{per:.0f} L**
- Water per year = {per:.0f} × {n:.0f} × 52 = {c(yr * 1000)} L = **{yr:.2f} m³**
- Heating energy = {yr:.2f} m³ × 1,000 kg × 4.186 kJ/kg°C × 25 °C ÷ 3,600 = **{c(kwh)} kWh**

Fitting a {lf:.0f} L/min head alone saves {save_lf:.2f} m³ a year. Cutting each shower to {t - 2:.0f} minutes as well drops use to {yr_both:.2f} m³, a saving of {save_both:.2f} m³ or **{pct_both:.1f}%**. Because heating energy is proportional to volume, the kWh fall by the same {pct_both:.1f}%, about {c(kwh * pct_both / 100)} kWh a year.

## Temperature rise and energy

The calculator assumes the water is warmed by 25 °C, for example from 15 °C mains to 40 °C at the head. Cold winter mains or a hotter shower raise the figure:

| Temperature rise | Energy per {per:.0f} L shower | Energy per year (default household) |
|---|---|---|
{drows}
## Energy you actually buy

The kWh result is the heat delivered to the water. What you pay for depends on the heater:

| Water heater | Energy bought per year for {c(kwh)} kWh of hot water |
|---|---|
{hrows}
Storage tanks and long pipe runs add standing losses on top of these figures, often 10% to 20% for a cylinder.

## How to measure flow rate at home

Hold a bucket marked at 5 litres under the shower at your normal setting and time it. At {f:.0f} L/min it fills in {bucket_s:.0f} seconds; at {lf:.0f} L/min it takes {5 / lf * 60:.0f} seconds. Measure at the mixer position you really use, because many valves deliver less than the rated flow at a comfortable temperature.

## Common mistakes

- **Using the rated flow on the box.** Rated flow is quoted at a fixed pressure. Low pressure homes often get much less, high pressure homes more, so the bucket test is more reliable.
- **Entering showers per person instead of per household.** The default of {n:.0f} is three people showering daily. A single person showering daily is 7.
- **Counting only the water bill.** For most homes the heating energy costs more than the water itself, so a low-flow head pays back mainly through the energy line.
- **Ignoring the warm-up wait.** Water run while waiting for heat is still used. Several litres per shower can be lost on a long pipe run.
- **Applying the 25 °C rise everywhere.** Winter mains water in cold climates can be 5 °C, which pushes the rise toward 35 °C and the energy up by about 40%.
''',
     faq_add=[('Does a low-flow shower head save energy as well as water?',
               f'Yes, in the same proportion, because the energy is used to heat every litre. Moving from {f:.0f} to {lf:.0f} L/min cuts both water and heating energy by 30%.'),
              ('How much energy does one minute of showering use?',
               f'At {f:.0f} L/min and a 25 °C rise, one minute uses {f:.0f} L and about {f * kwh_l:.2f} kWh of heat, so each minute saved matters.')],
     min_words=600)

# ---------------------------------------------------------------- Wind turbine
D, v, rho, cp = 80.0, 8.0, 1.225, 0.4
A = math.pi * (D / 2) ** 2
P = 0.5 * rho * A * v ** 3 * cp
assert abs(P / 1000 - 630.6) < 0.1
P_avail = 0.5 * rho * A * v ** 3
P_betz = P_avail * 16 / 27
# small turbine example: 3 m rotor, 5.5 m/s mean, Cp 0.35
sd, sv, scp = 3.0, 5.5, 0.35
sA = math.pi * (sd / 2) ** 2
sP = 0.5 * rho * sA * sv ** 3 * scp
# mean of cube vs cube of mean for Rayleigh distribution: factor 6/pi
epf = 6 / math.pi
sP_ray = sP * epf
s_kwh = sP_ray * 8760 / 1000
assert abs(epf - 1.91) < 0.01
# altitude / temperature density table
def dens(alt, T):
    p = 101325 * (1 - 2.25577e-5 * alt) ** 5.25588
    return p / (287.05 * (T + 273.15))
cases = [(0, 15), (0, 35), (500, 15), (1000, 15), (2000, 10)]
drows = ''
for alt, T in cases:
    d = dens(alt, T)
    drows += f"| {c(alt)} m | {T} °C | {d:.3f} kg/m³ | {0.5 * d * A * v ** 3 * cp / 1000:.0f} kW |\n"
# rotor diameter table at 8 m/s
rd = [2, 5, 10, 40, 80, 120, 160]
rrows = ''
for d_ in rd:
    p_ = 0.5 * rho * math.pi * (d_ / 2) ** 2 * v ** 3 * cp
    rrows += f"| {d_} m | {c(math.pi * (d_ / 2) ** 2)} m² | {c(p_ / 1000, 1) if p_ < 1e5 else c(p_ / 1000)} kW |\n"
# hub height shear: power law alpha 0.14, 10 m -> 30 m
alpha = 0.14
v10 = 4.5
v30 = v10 * (30 / 10) ** alpha
gain = (v30 / v10) ** 3

edit('ecology/wind-turbine-power', date=U,
     intro=("A wind turbine turns the kinetic energy of moving air into electricity, and its output rises with the cube of wind speed and the square of rotor diameter. "
            "This wind turbine power calculator applies P = ½ ρ A v³ Cp to any rotor, wind and air density.\n\n"
            "Engineers, students and homeowners use it to compare turbine sizes, check manufacturer claims "
            "and estimate whether a site has enough wind before buying."),
     phrase='wind turbine power calculator',
     body_add=f'''## Worked example: where the 631 kW comes from

For the default {D:.0f} m rotor in {v:.0f} m/s wind:

- Swept area A = π × ({D:.0f} ÷ 2)² = **{c(A)} m²**
- Power in the wind = 0.5 × {rho} × {c(A)} × {v:.0f}³ = {c(P_avail / 1000)} kW
- Betz maximum (59.3%) = {c(P_betz / 1000)} kW
- With Cp = {cp}: P = {c(P_avail / 1000)} × {cp} = **{c(P / 1000)} kW**

The turbine extracts {cp * 100:.0f}% of the kinetic power passing through the rotor disc. The rest stays in the slowed air downstream.

## Worked example: a small farm turbine

A {sd:.0f} m rotor with Cp {scp} at a site with a {sv} m/s mean wind speed:

- Swept area = {sA:.2f} m², power at the mean speed = **{sP:.0f} W**
- Wind speed varies, and because power follows v³ the average of the cube is larger than the cube of the average. For a Rayleigh wind distribution the factor is 6/π = {epf:.2f}.
- Average power ≈ {sP:.0f} × {epf:.2f} = {sP_ray:.0f} W, or about **{c(s_kwh)} kWh a year** before cut-in, rated-power and inverter limits

In practice the turbine produces nothing below its cut-in speed and is capped at rated power, so a manufacturer's power curve combined with measured wind data gives the most reliable annual estimate.

## Swept area and power at 8 m/s (Cp 0.4)

| Rotor diameter | Swept area | Power |
|---|---|---|
{rrows}
## Air density, altitude and temperature

Thinner air carries less energy. For the default {D:.0f} m rotor at {v:.0f} m/s:

| Altitude | Air temperature | Density | Power |
|---|---|---|---|
{drows}
A hill site at 1,000 m loses about a tenth of its output compared with sea level at the same wind speed.

## Hub height matters

Wind speed increases with height above ground. Using a typical shear exponent of {alpha}, a {v10} m/s wind at 10 m becomes {v30:.2f} m/s at 30 m. That is only {(v30 / v10 - 1) * 100:.0f}% faster, but the power is {gain:.2f} times higher because of the cube law.

## Common mistakes

- **Using the average wind speed in the cube.** The calculator gives the power at one speed. Annual energy needs the distribution of speeds, which is why the average of v³ is used rather than the cube of the average.
- **Entering radius as diameter.** The formula halves D internally. Entering a 40 m blade length as the diameter gives a quarter of the true power.
- **Assuming Cp stays constant.** Cp peaks near one tip speed ratio and falls at low and high winds. A Cp of 0.4 is typical at the best point, not across the range.
- **Forgetting rated power.** Above the rated wind speed the turbine pitches its blades to hold output steady, so the cube law stops applying.
- **Using a weather station reading at 10 m for a 100 m hub.** Correct the speed for height first, or the result will be far too low.
''',
     faq_add=[('How do I estimate yearly energy from a wind turbine?',
               f'Multiply the average power by 8,760 hours. Because output follows v³, use the average of the cube of wind speed, about {epf:.2f} times the cube of the mean speed for typical sites, then apply the turbine power curve limits.'),
              ('Does air density really change wind turbine output?',
               f'Yes, power is directly proportional to density. Air at 1,000 m and 15 °C is about {dens(1000, 15):.3f} kg/m³, roughly {(1 - dens(1000, 15) / dens(0, 15)) * 100:.0f}% less than at sea level, so output drops by the same share.')],
     min_words=600)

# ---------------------------------------------------------------- EV charging time
B, st, tg, kw, eff, pr = 60.0, 0.20, 0.80, 7.4, 0.90, 0.15
en = B * (tg - st) / eff
th = en / kw
cost = en * pr
assert abs(en - 40) < 1e-9 and abs(th - 5.405) < 0.001 and abs(cost - 6.0) < 1e-9
# DC fast charge with taper: 10->80 at 150 kW charger, car average 100 kW 10-50, 60 kW 50-80
Bd = 77.0
seg1 = Bd * 0.40 / 0.95 / 100
seg2 = Bd * 0.30 / 0.95 / 60
seg3 = Bd * 0.20 / 0.95 / 20
dc_tot = seg1 + seg2
# AC cap: car accepts 7.4 kW on a 22 kW post
cap_t = B * 0.6 / 0.9 / 7.4
naive_t = B * 0.6 / 0.9 / 22
# km of range per hour at 0.16 kWh/km
cons = 0.16
krows = ''
for name, p in [('2.3 kW socket', 2.3), ('3.3 kW socket', 3.3), ('7.4 kW wallbox', 7.4), ('11 kW wallbox', 11), ('22 kW AC', 22), ('50 kW DC', 50)]:
    krows += f"| {name} | {p * eff / cons:.0f} km |\n"
# cost at different tariffs
trows = ''
for name, price in [('Off-peak home tariff', 0.08), ('Standard home tariff', 0.15), ('Workplace or AC public', 0.30), ('DC rapid charger', 0.55)]:
    trows += f"| {name} | {price:.2f} | {en * price:.2f} | {en * price / (B * (tg - st) / cons) * 100:.2f} |\n"
range_added = B * (tg - st) / cons

edit('ecology/ev-charging-time', date=U,
     intro=("Charging time for an electric car is the energy the battery needs, divided by the charger power after losses. "
            "This EV charging time calculator works out the hours, the kWh drawn from the grid and the cost of a charge from any start and target level.\n\n"
            "EV owners use it to plan overnight charging and road trips, and fleet managers and installers use it to choose between "
            "a 7.4 kW, 11 kW or 22 kW charger for a site."),
     phrase='EV charging time calculator',
     body_add=f'''## Worked example: the default home charge

A {B:.0f} kWh usable battery from {st * 100:.0f}% to {tg * 100:.0f}% on a {kw} kW wallbox at {eff * 100:.0f}% efficiency:

- Energy into the battery = {B:.0f} × ({tg:.2f} {M} {st:.2f}) = {B * (tg - st):.0f} kWh
- Energy from the grid = {B * (tg - st):.0f} ÷ {eff} = **{en:.1f} kWh**
- Time = {en:.1f} ÷ {kw} = {th:.2f} h, or **{hm(th)}**
- Cost at {pr:.2f} per kWh = **{cost:.2f}**

At a consumption of {cons} kWh/km that charge adds about {range_added:.0f} km of range.

## Worked example: a DC fast-charging stop

A car with a {Bd:.0f} kWh battery plugs into a 150 kW charger at 10%. Its charging curve averages about 100 kW from 10% to 50% and 60 kW from 50% to 80% (95% efficiency on DC):

- 10% to 50%: {Bd:.0f} × 0.40 ÷ 0.95 ÷ 100 = {seg1 * 60:.0f} min
- 50% to 80%: {Bd:.0f} × 0.30 ÷ 0.95 ÷ 60 = {seg2 * 60:.0f} min
- Total 10% to 80%: about **{dc_tot * 60:.0f} minutes**

If the driver stays to 100% at an average of 20 kW, the last 20% alone adds {seg3 * 60:.0f} minutes. That is why the calculator gives realistic DC times only when you enter the car's average power over the range, not the charger's label.

## Range added per hour of charging

At {cons} kWh/km and {eff * 100:.0f}% efficiency:

| Charger | Range added per hour |
|---|---|
{krows}
## Cost of the default 20% to 80% charge

| Where you charge | Price per kWh | Cost of {en:.1f} kWh | Cost per km |
|---|---|---|---|
{trows}
## The car's limit sets the speed

On AC, the charger inside the car does the conversion, so a car with a {kw} kW onboard charger takes {hm(cap_t)} on a 22 kW post, not the {hm(naive_t)} the post rating suggests. Enter the lower of the car's AC limit and the charger power. On DC the car's battery management sets the power curve.

## Common mistakes

- **Using gross battery capacity.** Cars keep a hidden buffer. Enter the usable kWh from the specification, which can be 5% to 10% lower than the headline figure.
- **Forgetting charging losses.** Without efficiency, a home charge looks about 10% shorter and cheaper than it really is. Cold weather and low-power sockets have the highest losses.
- **Assuming full power to 100%.** Fast charging tapers sharply above about 80%, so time per percent rises toward the end.
- **Ignoring single-phase supply.** An 11 kW or 22 kW wallbox needs a three-phase supply. On a single-phase home the same unit delivers at most about 7.4 kW.
- **Entering the charge as kWh instead of percent.** Start and target are battery percentages; the calculator multiplies them by the usable capacity.
''',
     faq_add=[('How many km of range does an hour on a 7.4 kW charger add?',
               f'About {kw * eff / cons:.0f} km for a car using {cons} kWh/km, after {eff * 100:.0f}% charging efficiency. A less efficient SUV adds less.'),
              ('Why does my car charge at 7 kW on a 22 kW public charger?',
               'On AC the car converts the power itself, and many onboard chargers are limited to 7.4 kW or 11 kW. The car always charges at the lower of its own limit and the charger rating.')],
     min_words=600)

# ---------------------------------------------------------------- Flight emissions
d, trips, ef = 6000.0, 2, 0.15
co2 = d * trips * ef / 1000
co2_rf = co2 * 1.9
assert abs(co2 - 1.8) < 1e-9 and abs(co2_rf - 3.42) < 1e-9
# business class return
bus = co2 * 2.9
bus_rf = bus * 1.9
# class table for one way 6000 km economy factor
crow = ''
for name, k in [('Economy', 1), ('Premium economy', 1.6), ('Business', 2.9), ('First', 4)]:
    crow += f"| {name} | {d * ef * k / 1000:.2f} t | {d * ef * k * 1.9 / 1000:.2f} t |\n"
# compare: rail at 0.035 kg/pkm for 1,200 km domestic trip vs flight
rd_ = 1200.0
fl = rd_ * ef
rail = rd_ * 0.035
# annual budget: 2 t per person per year 1.5 C compatible estimate
trees = co2 * 1000 / 22   # kg absorbed per mature tree per year approx 22 kg
# great-circle uplift: add 8% for routing as many methods do
gc = 6000 * 1.08 * trips * ef / 1000

edit('ecology/flight-emissions', date=U,
     intro=("A flight's carbon footprint per passenger is distance times an emission factor, scaled for cabin class and, optionally, for warming from contrails. "
            "This flight carbon emissions calculator gives tonnes of CO₂ for a single trip or a year of flying.\n\n"
            "Travellers use it to see the climate cost of a holiday and to buy offsets, and companies use it to report "
            "business travel emissions and set travel policies."),
     phrase='flight carbon emissions calculator',
     body_add=f'''## Worked example: a long-haul return trip

A {c(d)} km flight each way ({trips} one-way flights) at {ef} kg CO₂ per passenger-km:

- Economy, CO₂ only: {c(d)} × {trips} × {ef} = {c(co2 * 1000)} kg = **{co2:.2f} t**
- Economy with the 1.9 non-CO₂ multiplier: {co2:.2f} × 1.9 = **{co2_rf:.2f} t**
- Business (×2.9): {co2:.2f} × 2.9 = {bus:.2f} t, or {bus_rf:.2f} t with non-CO₂ effects

A mature tree absorbs very roughly 22 kg of CO₂ a year, so the economy return trip equals about {trees:.0f} tree-years of uptake.

## One-way {c(d)} km flight by cabin class

| Cabin class | CO₂ only | With ×1.9 multiplier |
|---|---|---|
{crow}
## Distance: great circle or flown

The shortest route between two airports is the great-circle distance. Aircraft rarely fly it exactly because of airways, weather and holding, so many reporting methods add about 8%. For the example trip that turns {co2:.2f} t into {gc:.2f} t. Enter the uplifted distance if you want to match such a method.

## Comparing with rail for a domestic trip

For a {c(rd_)} km journey, economy flying at {ef} kg/pkm gives about {fl:.0f} kg of CO₂ per passenger. An electric train at about 0.035 kg/pkm gives around {rail:.0f} kg, roughly {fl / rail:.0f} times less. On short routes, flying also uses more fuel per km because take-off and climb make up a larger share of the trip.

## Where emission factors come from

Factors are built from fuel burn per flight, divided among passengers and cargo using seat area and load factor. Government conversion factors are published each year and split by short-haul and long-haul. Low-cost carriers with dense seating and high load factors usually emit less per passenger than older aircraft on lightly loaded routes.

## Common mistakes

- **Entering return distance as one way.** The distance box is one way; use the trips box for the return leg, or the result doubles twice.
- **Mixing factors that already include non-CO₂ effects.** Some published factors already include radiative forcing. Applying the ×1.9 option again overstates emissions.
- **Using one factor for every flight length.** Short flights have higher per-km factors than long-haul flights. Use 0.2 or more for short domestic hops.
- **Ignoring cabin class.** A business seat on a long-haul flight can carry nearly three times the footprint of economy.
- **Comparing with a car at full occupancy.** A car's per-passenger figure halves with two people, so compare like with like.
''',
     faq_add=[('Should I add the non-CO₂ multiplier when offsetting a flight?',
               f'Many offset buyers do, because contrails and nitrogen oxides add real warming. For the example return trip it raises the total from {co2:.2f} t to {co2_rf:.2f} t, so check which figure your offset provider expects.'),
              ('Why do some calculators give a higher figure for the same flight?',
               'They may add a routing uplift of about 8%, use a higher short-haul factor, apply a non-CO₂ multiplier or count cargo differently. Check the method before comparing two results.')],
     min_words=600)

# ---------------------------------------------------------------- KVP
P0, r = 100000.0, 0.075
mo = math.log(2) / math.log(1 + r) * 12
assert round(mo) == 115
# effective annual rate implied by doubling in 115 months
eff_r = 2 ** (12 / 115) - 1
# post-tax: interest taxed at 30% at maturity; post-tax gain and CAGR
tax30 = P0 * 0.30
net = 2 * P0 - tax30
cagr_net = (net / P0) ** (12 / 115) - 1
# inflation 5%: real value of maturity in today's money
real_mat = 2 * P0 / 1.05 ** (115 / 12)
# rule of 72 check
r72 = 72 / 7.5 * 12
# rates table history illustrative from formula
rows = ''
for rate in [0.065, 0.07, 0.072, 0.075, 0.078, 0.08]:
    m_ = math.log(2) / math.log(1 + rate) * 12
    rows += f"| {rate * 100:.1f}% | {m_:.1f} | {round(m_)} months ({round(m_) // 12} y {round(m_) % 12} m) |\n"
# value after 30 months premature at 7.5% (approx using compounding)
v30 = P0 * (1 + r) ** 2.5

edit('finance/kvp', date=U,
     intro=("Kisan Vikas Patra is a post office savings certificate that doubles the amount invested over a fixed number of months set by the interest rate. "
            "This KVP calculator shows the months to double and the maturity value for any deposit.\n\n"
            "Conservative savers, retirees and parents use it to compare KVP with NSC, bank FDs and PPF, "
            "and to plan when a lump sum will double for a known future need."),
     phrase='KVP calculator',
     body_add=f'''## Worked example: ₹1,00,000 at 7.5%

- Months to double = ln 2 ÷ ln(1.075) × 12 = {mo:.2f}, rounded to **{round(mo)} months** (9 years 7 months)
- Maturity value = 2 × {inr(P0)} = **{inr(2 * P0)}**
- Interest earned = {inr(P0)}

The rule of 72 gives a quick check: 72 ÷ 7.5 = 9.6 years, or {r72:.0f} months, the same answer.

## What doubling in {round(mo)} months means as a yearly return

Doubling in {round(mo)} months is an effective annual return of 2^(12 ÷ 115) {M} 1 = **{eff_r * 100:.2f}%**, which matches the stated rate. This is the figure to use when comparing KVP with an FD or a debt fund.

## After tax and after inflation

KVP interest is fully taxable. If the {inr(P0)} gain is taxed at 30% at maturity, the investor keeps {inr(net)}, an after-tax yearly return of about **{cagr_net * 100:.2f}%**. With 5% average inflation over the term, the {inr(2 * P0)} maturity is worth about {inr(real_mat)} in today's money. Use the [real rate of return calculator](/finance/real-return/) to check this for your own tax slab.

## Interest rate and doubling period

The government sets the rate each quarter, and the doubling period follows from the formula:

| Rate (compounded yearly) | Exact months | Rounded period |
|---|---|---|
{rows}
## How KVP is bought and held

KVP certificates are bought at any post office or through some banks, in denominations from ₹1,000 with no upper limit. They can be held singly or jointly, transferred between post offices and pledged as security for a loan. The rate locked in on the purchase date applies until maturity, even if later rates change.

## Common mistakes

- **Expecting regular interest payouts.** KVP pays nothing until maturity. For monthly income, the [Post Office MIS calculator](/finance/post-office-mis/) fits better.
- **Comparing the doubling period with a simple interest rate.** Doubling in {round(mo)} months is compounding, not 100% ÷ 9.6 years of simple interest.
- **Claiming 80C on KVP.** KVP gives no deduction under Section 80C. NSC and PPF do, under the old regime.
- **Assuming early encashment returns the full rate.** After 2 years and 6 months the certificate can be encashed, but at a reduced value set by the post office table, not 2 × deposit.
- **Forgetting the rate lock.** A certificate bought at an older rate keeps that rate and period, so its maturity date may differ from one bought today.
''',
     faq_add=[('What annual return does KVP really give?',
               f'At the current 7.5% the money doubles in 115 months, an effective yearly return of {eff_r * 100:.2f}%. After 30% tax at maturity the yearly return is about {cagr_net * 100:.2f}%.'),
              ('Does a new KVP rate change the period for certificates I already hold?',
               'No. The rate and doubling period on the date of purchase stay fixed for that certificate until it matures.')],
     min_words=600)

# ---------------------------------------------------------------- Real return
nn, tx, ii = 0.07, 0.0, 0.05
at = nn * (1 - tx)
rr = (1 + at) / (1 + ii) - 1
assert abs(rr - 0.019048) < 1e-6
approx = nn - ii
# worked example 2: FD 7.25%, 20% slab plus 4% cess = 20.8%, inflation 5.5%
fn, ftx, fi = 0.0725, 0.208, 0.055
fat = fn * (1 - ftx)
frr = (1 + fat) / (1 + fi) - 1
# purchasing power after 10 years of 1 lakh at default
pp10 = 100000 * (1 + rr) ** 10
nom10 = 100000 * (1 + nn) ** 10
# high inflation case where approximation error grows
hn, hi = 0.30, 0.25
h_exact = (1 + hn) / (1 + hi) - 1
h_approx = hn - hi
# real return needed table: goal growth over years
yrs = [5, 10, 20, 30]
grow = ''
for y in yrs:
    grow += f"| {y} years | {inr(100000 * (1 + nn) ** y)} | {inr(100000 * (1 + rr) ** y)} |\n"

edit('finance/real-return', date=U,
     intro=("The real rate of return is what an investment earns after inflation, and after tax if you include it, so it measures the growth in buying power. "
            "This real rate of return calculator uses the exact Fisher equation rather than simple subtraction.\n\n"
            "Savers, retirees and financial planners use it to check whether FDs, bonds or equity are beating "
            "inflation, and to choose a realistic return for long-term goal planning."),
     phrase='real rate of return calculator',
     body_add=f'''## Worked example: the default inputs

A 7% nominal return, no tax and 5% inflation:

- After-tax return = 7% × (1 {M} 0) = 7%
- Real return = 1.07 ÷ 1.05 {M} 1 = **{rr * 100:.2f}%**
- Simple subtraction would give {approx * 100:.0f}%, slightly too high

Over 10 years, {inr(100000)} grows to {inr(nom10)} in rupees, but its buying power grows only to the equivalent of **{inr(pp10)}** in today's prices.

## Worked example: a taxed fixed deposit

An FD pays {fn * 100:.2f}%. The saver is in the 20% slab, which with 4% cess is {ftx * 100:.1f}%. Inflation is {fi * 100:.1f}%.

- After-tax return = {fn * 100:.2f}% × (1 {M} {ftx:.3f}) = **{fat * 100:.2f}%**
- Real return = {1 + fat:.4f} ÷ {1 + fi:.3f} {M} 1 = **{frr * 100:.2f}%**

The deposit grows in rupees but loses buying power every year. Enter your own slab including cess to see the true picture.

## Nominal growth versus real growth of ₹1,00,000

At the default 7% nominal and {rr * 100:.2f}% real:

| Period | Value in rupees | Value in today's money |
|---|---|---|
{grow}
## When the shortcut fails

Subtracting inflation from the return works only when both are small. At a 30% return with 25% inflation the shortcut says 5%, but the exact real return is {h_exact * 100:.2f}%. In high-inflation economies and for long horizons, always use the Fisher form.

## Which inflation rate to use

Consumer price inflation is the usual benchmark, but your own spending may inflate faster. Education and healthcare costs often rise faster than the headline index, so a goal for a child's college fees may need a higher inflation input than retirement living costs. The [inflation calculator](/finance/inflation/) shows how a cost grows at any rate.

## Common mistakes

- **Subtracting tax from the real return instead of the nominal one.** Tax is charged on the full nominal return, so apply it first, then adjust for inflation.
- **Leaving out cess and surcharge.** A 30% slab is 31.2% with cess, which lowers the after-tax return a little more.
- **Comparing a pre-tax FD with a tax-free PPF.** Set the tax box to 0 only for genuinely tax-free returns.
- **Using last year's inflation for a 20-year plan.** Use a long-run average, not one unusual year.
- **Forgetting that equity returns vary.** A 12% long-run average does not mean 12% each year, so the real return in any single year can be negative.
''',
     faq_add=[('What real return should I assume for a long-term plan?',
               'Many planners use about 1% to 2% real for fixed deposits and bonds and 4% to 6% real for a diversified equity portfolio over long periods. Treat these as planning assumptions, not guarantees.'),
              ('Is a negative real return always a bad investment?',
               'Not always. An emergency fund in a savings account often earns a small negative real return, but it buys safety and instant access. A negative real return becomes a problem for long-term money that should be growing.')],
     min_words=600)

print('done', len(__import__('inplace').DONE))

# ======================================================================= SECTION _expand_c2.py
"""Expand (2026-12-05), section c2: finance/nsc, finance/customer-lifetime-value, finance/ad-metrics,
finance/annuity-payout, finance/payback-period, finance/post-office-mis.
Rewrites each intro as 2 short paragraphs, adds worked examples, practice notes, computed reference tables,
Common mistakes and FAQs. Every number is computed here from each page's default inputs and equations.
Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-05'


def c(x, d=0):
    return f"{x:,.{d}f}"


def inr(x):
    """Indian digit grouping, whole rupees."""
    s = str(int(round(x)))
    if len(s) <= 3:
        return '₹' + s
    head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2:
        parts.insert(0, head[-2:])
        head = head[:-2]
    if head:
        parts.insert(0, head)
    return '₹' + ','.join(parts) + ',' + tail


_inr = inr


# ---------------------------------------------------------------- NSC
P, r, n = 100000.0, 0.077, 5
F = P * (1 + r) ** n
assert round(F) == 144903
bal = P
acc = []
for y in range(1, 6):
    i = bal * r
    acc.append(i)
    bal += i
deemed = sum(acc[:4])
# 80C example: Rs 1.5 lakh in year 1 at 30% slab (old regime, before cess)
inv = 150000.0
save_y1 = inv * 0.30
fy2_int = inv * r
fy2_save = fy2_int * 0.30
F15 = inv * (1 + r) ** 5
int15 = F15 - inv
# effective after tax if no 80C claim (new regime), 30% on full interest at maturity
net = P + (F - P) * 0.7
eff_net = (net / P) ** (1 / 5) - 1
# reference table: maturity of Rs 10,000 at nearby rates
nrows = ''
for rr in (0.068, 0.07, 0.072, 0.075, 0.077, 0.08):
    v = 10000 * (1 + rr) ** 5
    nrows += f"| {rr * 100:.1f}% | {inr(v)} | {inr(v - 10000)} | {((1 + rr) ** 5 - 1) * 100:.1f}% |\n"

edit('finance/nsc', date=U,
     intro=("The National Savings Certificate is a five-year post office savings scheme that compounds interest yearly and pays it all at maturity. "
            "This NSC calculator works out the maturity value and interest for any deposit and rate.\n\n"
            "Salaried taxpayers in the old regime use it to plan Section 80C investments, and conservative savers use it to compare NSC "
            "with tax-saving FDs, KVP and PPF before locking money away."),
     phrase='NSC calculator',
     body_add=f'''## Interest that counts for 80C each year

Under the old regime, the interest that accrues in years 1 to 4 is treated as reinvested, so it can be claimed again under Section 80C. For the default ₹1,00,000 at 7.7%:

| Year | Accrued interest | Claimable under 80C |
|---|---|---|
| 1 | {inr(acc[0])} | Yes |
| 2 | {inr(acc[1])} | Yes |
| 3 | {inr(acc[2])} | Yes |
| 4 | {inr(acc[3])} | Yes |
| 5 | {inr(acc[4])} | No, taxed in the year of maturity |

Over the first four years that is {inr(deemed)} of deemed reinvestment, which also has to be shown as interest income in the same years.

## Worked example: a ₹1.5 lakh 80C purchase

A taxpayer in the 30% slab buys ₹1,50,000 of NSC at 7.7% and has no other 80C investments.

- Tax saved in the year of purchase = ₹1,50,000 × 30% = **{inr(save_y1)}** (before cess)
- Maturity after 5 years = ₹1,50,000 × 1.077⁵ = **{inr(F15)}**
- Total interest = **{inr(int15)}**
- Interest accrued in year 1 = {inr(fy2_int)}. Declared as income and claimed under 80C in the next year, it is tax neutral as long as the 80C limit is not already used up.

In the new regime there is no deduction, and the whole ₹44,903 interest on a ₹1 lakh certificate is taxed. At 30% that leaves {inr(net)} at maturity, an after-tax yearly return of about **{eff_net * 100:.2f}%**.

## Maturity of ₹10,000 at different rates

The rate is fixed on the day of purchase, so certificates bought in different quarters mature at different values:

| Rate | Maturity of ₹10,000 | Interest | Total growth in 5 years |
|---|---|---|---|
{nrows}
## How NSC is bought and held in practice

NSC is bought at a post office or through India Post internet banking, and is now issued in electronic form or as a passbook rather than paper certificates. It can be held singly or jointly by up to three adults, bought for a minor by a guardian, and pledged as security for a bank loan. A nomination can be added at purchase. The certificate matures exactly five years after the purchase date, and the money is credited to the linked post office savings account.

## Common mistakes

- **Treating NSC like a cumulative FD with TDS.** No TDS is deducted, so the yearly accrued interest has to be declared by you. Many people miss it until maturity.
- **Forgetting that only years 1 to 4 get the 80C rollover.** The fifth year's interest is not reinvested and is simply taxable.
- **Using today's rate for an older certificate.** A certificate bought at 6.8% keeps 6.8% for its whole term even if the current rate is 7.7%.
- **Buying NSC for 80C after the limit is already full.** EPF and life insurance premiums often fill the ₹1.5 lakh limit, and extra NSC then gives no tax benefit.
- **Expecting easy early withdrawal.** Apart from death of the holder, a court order or forfeiture by a pledgee, the money stays locked for 5 years.
''',
     faq_add=[('Do I have to show NSC interest every year in my tax return?',
               f'Yes, under accrual. Each year\'s interest is income in that year. Under the old regime the interest for years 1 to 4 can also be claimed under 80C, which cancels the tax as long as the limit is free. For ₹1 lakh at 7.7% the year 1 interest is {inr(acc[0])}.'),
              ('Is NSC worth it in the new tax regime?',
               f'Only as a guaranteed savings product. Without the 80C deduction a ₹1 lakh certificate taxed at 30% returns about {eff_net * 100:.2f}% a year after tax, which is close to a bank FD.')],
     min_words=600)

# ---------------------------------------------------------------- Customer lifetime value
aov, fq, m, ch, cac = 60.0, 4.0, 0.40, 0.30, 80.0
yp = aov * fq * m
life = 1 / ch
clv = yp * life
ratio = clv / cac
pbm = cac / yp * 12
assert abs(clv - 320) < 1e-9 and abs(ratio - 4) < 1e-9 and abs(pbm - 10) < 1e-9
# discounted CLV, profit at start of each year, 10% discount rate
d = 0.10
dclv = yp * (1 + d) / (d + ch)
assert abs(dclv - 264) < 1e-9
# year-by-year survivors
yrs = ''
cum = 0.0
for y in range(1, 6):
    alive = (1 - ch) ** (y - 1)
    prof = yp * alive
    cum += prof
    yrs += f"| {y} | {alive * 100:.0f}% | {c(prof, 2)} | {c(cum, 2)} |\n"
# grid of CLV by margin and churn
grid = ''
for mm in (0.2, 0.3, 0.4, 0.6):
    row = f"| {mm * 100:.0f}% |"
    for cc in (0.15, 0.30, 0.50):
        row += f" {c(aov * fq * mm / cc)} |"
    grid += row + '\n'
# max CAC for a 3:1 target
max_cac = clv / 3

edit('finance/customer-lifetime-value', date=U,
     intro=("Customer lifetime value is the gross profit an average customer brings in over the whole time they keep buying from you. "
            "This customer lifetime value calculator also compares it with acquisition cost to give the LTV:CAC ratio and the payback period.\n\n"
            "Founders, marketers and finance teams use it to decide how much they can safely spend to win a customer, and to "
            "see whether retention or acquisition deserves the next budget."),
     phrase='customer lifetime value calculator',
     body_add=f'''## How much of the value arrives each year

With 30% churn, only part of a starting cohort is still buying in later years. Taking 100% as active in year 1:

| Year | Share still active | Gross profit per starting customer | Cumulative |
|---|---|---|---|
{yrs}
The cumulative profit climbs toward the 320 lifetime value but never quite reaches it in a few years, because a small tail of loyal customers keeps buying for a long time. Most of the value (over 80%) arrives in the first five years.

## Worked example: discounting future profit

Money received in year 4 is worth less than money received now. Applying a 10% discount rate with profit received at the start of each year:

- Discounted CLV = 96 × (1 + 0.10) ÷ (0.10 + 0.30) = **{c(dclv, 2)}**
- Discounted LTV:CAC = {c(dclv, 2)} ÷ 80 = **{dclv / cac:.1f} : 1**

The simple calculator figure of 320 is about {(1 - dclv / clv) * 100:.0f}% higher. For a business with long customer lifespans the gap is larger, so investors often ask for the discounted figure.

## CLV for different margins and churn rates

AOV 60 and 4 orders a year, lifetime gross profit per customer:

| Gross margin | 15% churn | 30% churn | 50% churn |
|---|---|---|---|
{grid}
Halving churn doubles CLV, which is why retention work usually pays back faster than squeezing a few points of margin.

## Getting the inputs from real data

Average order value and purchase frequency come from order history, ideally for customers acquired at least a year ago so their buying pattern is complete. Churn is best measured by cohort: take everyone who bought in a given quarter and count how many buy again in the following 12 months. Gross margin should subtract product cost, shipping, payment fees and returns, not just the supplier price. CAC is total sales and marketing spend in a period divided by new customers won in that period.

At the default figures, the most you could pay per customer and still hold a 3:1 ratio is **{c(max_cac, 2)}**.

## Common mistakes

- **Using revenue instead of gross profit.** A 320 profit CLV becomes 800 if revenue is used, which would justify a CAC that loses money.
- **Calculating churn from all customers at once.** New customers churn much faster than old ones, so a blended rate hides the real early drop off. Measure by cohort.
- **Counting only paid media in CAC.** Agency fees, sales salaries, discounts and free trials are part of the cost of winning a customer.
- **Mixing monthly and yearly figures.** Monthly churn of 4% is not 4% a year; it is about {(1 - 0.96 ** 12) * 100:.0f}% a year. Keep every input on the same period.
- **Trusting CLV for a brand new business.** With only a few months of data, lifespan is a guess. Treat the result as a range and update it each quarter.
''',
     faq_add=[('How do I convert monthly churn to annual churn?',
               f'Annual churn = 1 − (1 − monthly churn)^12. A 4% monthly churn keeps 0.96^12 = {0.96 ** 12 * 100:.0f}% of customers after a year, so annual churn is about {(1 - 0.96 ** 12) * 100:.0f}%, not 48%.'),
              ('What is discounted customer lifetime value?',
               f'It values future profit at today\'s money using a discount rate. With 96 profit a year, 30% churn and a 10% discount rate it is 96 × 1.1 ÷ 0.4 = {c(dclv)}, compared with 320 undiscounted.')],
     min_words=600)

# ---------------------------------------------------------------- Ad metrics
sp, im, cl, cv = 500.0, 100000.0, 1500.0, 45.0
cpm = sp / im * 1000
cpc = sp / cl
ctr = cl / im
cvr = cv / cl
cpa = sp / cv
assert abs(cpm - 5) < 1e-9 and round(cpc, 2) == 0.33 and abs(ctr - 0.015) < 1e-12 and abs(cvr - 0.03) < 1e-12
assert round(cpa, 2) == 11.11
# planning: 100 conversions at same rates
goal = 100
need_sp = goal * cpa
need_cl = goal / cvr
need_im = need_cl / ctr
# funnel improvement 20% each
cut = (1 - 1 / (1.2 * 1.2)) * 100
assert round(cut) == 31
# grid of CPC from CPM and CTR
cg = ''
for cm in (2, 5, 10, 20):
    row = f"| {cm} |"
    for ct in (0.005, 0.01, 0.02, 0.04):
        row += f" {cm / (ct * 1000):.2f} |"
    cg += row + '\n'
# break-even CPA: product 40 price, 35% margin
price, mg = 40.0, 0.35
be_cpa = price * mg
max_cpc = be_cpa * cvr

edit('finance/ad-metrics', date=U,
     intro=("CPM, CPC, CTR, conversion rate and CPA are the core measures of paid advertising, linking spend to impressions, clicks and customers. "
            "This CPM CPC CTR calculator works out all five at once from four numbers in any ad report.\n\n"
            "Media buyers, small business owners and agencies use it to compare campaigns across platforms, "
            "plan budgets for a target number of conversions, and see which step of the funnel is costing the most."),
     phrase='CPM CPC CTR calculator',
     body_add=f'''## Worked example: planning a budget for 100 conversions

The default campaign spent 500 for 45 conversions. To get 100 conversions at the same rates:

- Budget = 100 × CPA {cpa:.2f} = **{c(need_sp, 2)}**
- Clicks needed = 100 ÷ 3% = **{c(need_cl)}**
- Impressions needed = {c(need_cl)} ÷ 1.5% = **{c(need_im)}**

If the audience is too small to deliver that many impressions, frequency rises and CTR usually falls, so the real CPA for a scaled campaign is often higher than the test figure.

## What CPC you get from a CPM and CTR

CPC = CPM ÷ (CTR × 1,000). The same CPM can give very different click costs:

| CPM | CTR 0.5% | CTR 1% | CTR 2% | CTR 4% |
|---|---|---|---|---|
{cg}
A creative that doubles CTR halves the cost per click without any change in what the platform charges for impressions.

## Break-even CPA and maximum CPC

A product sells for 40 with a 35% gross margin, so each sale leaves {be_cpa:.2f} before advertising. That is the highest CPA that does not lose money. At a 3% conversion rate the highest CPC you can afford is {be_cpa:.2f} × 0.03 = **{max_cpc:.2f}**. Bidding above that loses money on every first order unless customers come back, which is where the [customer lifetime value calculator](/finance/customer-lifetime-value/) helps.

## Where the numbers come from

Impressions and clicks come from the ad platform. Conversions are better taken from your own analytics or order system, because platforms count conversions with their own attribution windows (for example 7 days after a click or 1 day after a view) and each platform may claim the same sale. When the platform report and the shop report disagree, use the shop figure for CPA and note the difference.

## Common mistakes

- **Comparing CTR across placements.** A 0.4% CTR is normal for a display banner but poor for a search ad. Compare against the same placement and audience.
- **Writing CTR as a decimal and a percentage in the same sheet.** 0.015 and 1.5% are the same; 1.5 entered as a fraction would mean 150%.
- **Reading CPM as cost per million.** The M is the Roman numeral for 1,000, so CPM is the cost of 1,000 impressions.
- **Judging a campaign on CPC alone.** Cheap clicks that never convert give a high CPA. The final test is CPA against profit per sale.
- **Adding up conversions from several platforms.** Overlapping attribution can count one sale two or three times, making blended CPA look better than it is.
''',
     faq_add=[('How do I work out the budget for a target number of conversions?',
               f'Multiply the number of conversions by your CPA. At the default CPA of {cpa:.2f}, 100 conversions need about {c(need_sp)} of spend, and roughly {c(need_im)} impressions at a 1.5% CTR and 3% conversion rate.'),
              ('What is the highest CPC I can afford?',
               f'Profit per sale × conversion rate. If a sale leaves {be_cpa:.2f} of gross profit and 3% of clicks buy, the break-even CPC is {max_cpc:.2f}.')],
     min_words=600)

# ---------------------------------------------------------------- Annuity payout
PV, ra, t = 5000000.0, 0.07, 20
i = ra / 12
N = 12 * t
Mp = PV * i / (1 - (1 + i) ** (-N))
T = Mp * N
Ii = T - PV
assert round(Mp) == 38765
int1 = PV * i
cap1 = Mp - int1


def bal_after(k):
    return PV * (1 + i) ** k - Mp * ((1 + i) ** k - 1) / i


brows = ''
for y in (1, 5, 10, 15, 19):
    b = bal_after(12 * y)
    b0 = bal_after(12 * (y - 1))
    yi = b0 * (1 + i) ** 12 - b0 - (b0 - b) + 0
    interest_y = Mp * 12 - (b0 - b)
    brows += f"| {y} | {inr(b0)} | {inr(interest_y)} | {inr(b0 - b)} | {inr(b)} |\n"
assert abs(bal_after(N)) < 1
# lump sum needed for Rs 10,000 a month
lrows = ''
for rr in (0.06, 0.07, 0.08):
    row = f"| {rr * 100:.0f}% |"
    for yy in (10, 20, 30):
        ii = rr / 12
        row += f" {inr(10000 * (1 - (1 + ii) ** (-12 * yy)) / ii)} |"
    lrows += row + '\n'
# inflation erosion at 5%
real10 = Mp / 1.05 ** 10
real20 = Mp / 1.05 ** 20
# growing withdrawal: start amount that rises 5% a year and lasts 20 years (yearly steps, monthly within)
g = 0.05
# yearly equivalent: PV of 12 monthly payments at start-of-year level
annuity12 = (1 - (1 + i) ** -12) / i
y_eff = (1 + i) ** 12 - 1
pv_factor = sum(((1 + g) / (1 + y_eff)) ** k for k in range(t)) * annuity12
start_g = PV / pv_factor

edit('finance/annuity-payout', date=U,
     intro=("An annuity payout is the level monthly income a lump sum can provide for a fixed number of years before it runs out. "
            "This annuity payout calculator finds that income, or the lump sum needed for a target income.\n\n"
            "Retirees, people taking a pension commutation or selling a property, and financial planners use it to turn "
            "a corpus into a realistic monthly budget and to test how the rate and term change it."),
     phrase='annuity payout calculator',
     body_add=f'''## Worked example: ₹50 lakh over 20 years at 7%

- Monthly rate i = 7% ÷ 12 = {i * 100:.4f}%
- Number of payments n = 20 × 12 = {N}
- Monthly payout = 50,00,000 × {i:.6f} ÷ (1 − (1 + {i:.6f})^−240) = **{inr(Mp)}**
- Total received = **{inr(T)}**, of which **{inr(Ii)}** is interest

In the first month, interest on the full balance is {inr(int1)}, so only {inr(cap1)} of the payout comes from capital. The split reverses over time.

## How the balance runs down

| Year | Balance at start | Interest earned in year | Capital used in year | Balance at end |
|---|---|---|---|---|
{brows}
The balance falls slowly at first and quickly near the end, reaching zero after the last payment of year 20. This matters for tax, because the taxable interest part is largest in the early years.

## Lump sum needed for ₹10,000 a month

| Rate | 10 years | 20 years | 30 years |
|---|---|---|---|
{lrows}
Stretching the term from 20 to 30 years needs much less extra money than going from 10 to 20, because the later payments are heavily discounted.

## Inflation and a rising payout

A flat {inr(Mp)} a month buys less each year. At 5% inflation it is worth about {inr(real10)} in today's money after 10 years and {inr(real20)} after 20 years. If the payout must rise 5% every year instead, the same ₹50 lakh at 7% supports a starting income of about **{inr(start_g)}** a month in year 1, rising each year until the money runs out at year 20.

## Where the payout comes from in practice

A fixed-term payout like this can be built from a debt mutual fund with a systematic withdrawal plan, a ladder of bank FDs, or a bond portfolio. Insurer annuities quote rates differently because they pay for life and use mortality tables, so their quoted rate is not the same as the interest rate entered here.

## Common mistakes

- **Using the yearly rate as the monthly rate.** Entering 7% per month instead of 7% a year gives an absurd payout. The formula divides the yearly rate by 12.
- **Comparing with an insurer's annuity rate directly.** A life annuity quoting 7% returns no capital at the end; this calculation also runs the capital down, but over a fixed term.
- **Assuming the whole payout is taxable.** Only the interest part is income. In year 1 that is about {inr(int1)} of each {inr(Mp)} payment.
- **Ignoring inflation over long terms.** A flat payout loses more than half its buying power in 20 years at 5% inflation.
- **Planning to the last rupee.** Returns can fall short. Leaving a buffer or choosing a slightly longer term protects against running out early.
''',
     faq_add=[('How much of each annuity payment is interest?',
               f'It changes every month. For ₹50 lakh at 7% over 20 years the first payment of {inr(Mp)} contains {inr(int1)} of interest and {inr(cap1)} of capital. By the last year almost all of it is capital.'),
              ('Can the payout rise with inflation?',
               f'Yes, if you start lower. At 7% the same ₹50 lakh can pay about {inr(start_g)} a month in year 1 and increase it 5% every year for 20 years, compared with a flat {inr(Mp)}.')],
     min_words=600)

# ---------------------------------------------------------------- Payback period
def inr(x):
    return _inr(x)[1:]


C, A, rp = 300000.0, 60000.0, 0.08
pb = C / A
dpb = -math.log(1 - C * rp / A) / math.log(1 + rp)
assert pb == 5 and abs(dpb - 6.637) < 0.001
rows = ''
cum = 0.0
for y in range(1, 8):
    dv = A / (1 + rp) ** y
    cum += dv
    rows += f"| {y} | {inr(dv)} | {inr(cum)} | {inr(cum - C)} |\n"
cum6 = sum(A / (1 + rp) ** y for y in range(1, 7))
d7 = A / (1 + rp) ** 7
interp = 6 + (C - cum6) / d7
# uneven example: solar 3 lakh, savings rising
flows = [45000, 52000, 58000, 64000, 70000, 76000]
run = -C
uneven = ''
pay_year = None
for y, f in enumerate(flows, 1):
    prev = run
    run += f
    uneven += f"| {y} | {inr(f)} | {inr(run) if run >= 0 else '−' + inr(-run)} |\n"
    if pay_year is None and run >= 0:
        pay_year = y - 1 + (-prev) / f
assert pay_year is not None
# NPV over 10 years at 8%
npv10 = sum(A / (1 + rp) ** y for y in range(1, 11)) - C

edit('finance/payback-period', date=U,
     intro=("The payback period is the time an investment takes to earn back its cost from the savings or cash it produces. "
            "This payback period calculator gives both the simple payback and the discounted payback at your chosen rate.\n\n"
            "Business owners, plant engineers and homeowners use it to screen equipment upgrades, solar panels and "
            "energy-saving projects quickly, and to rank several options before a fuller return analysis."),
     phrase='payback period calculator',
     body_add=f'''## Worked example: year by year discounting

An investment of 3,00,000 saves 60,000 a year and the discount rate is 8%. Simple payback is 3,00,000 ÷ 60,000 = **{pb:.0f} years**. Discounting each year's saving to today:

| Year | Saving in today's money | Cumulative | Still to recover |
|---|---|---|---|
{rows}
The cumulative discounted saving passes 3,00,000 during year 7. Interpolating inside that year gives {interp:.2f} years. The calculator solves the annuity formula for a fractional number of years and gives **{dpb:.2f} years**. The small gap comes from straight line interpolation inside year 7; either figure is fine for ranking projects.

## Worked example: uneven savings

A 3,00,000 rooftop solar system saves more each year as tariffs rise:

| Year | Saving | Running balance |
|---|---|---|
{uneven}
The balance turns positive during year {math.ceil(pay_year)}, at about **{pay_year:.1f} years**. The calculator's single yearly figure would need an average of {inr(C / pay_year)} a year to give the same result.

## Payback and what comes after

Payback does not say how much the project earns once it has paid back. Over a 10 year life, the default project has a net present value at 8% of **{inr(npv10)}**, so it creates value even though the discounted payback is {dpb:.1f} years. A project with a 3 year payback but only a 4 year life could have a lower NPV. Check longer-lived projects with the [present value calculator](/finance/present-value/) or [ROI calculator](/finance/roi/).

## How the savings figure is measured

For energy projects, yearly savings come from metered consumption before and after the change, multiplied by the tariff, minus any extra maintenance. For a machine purchase they come from labour saved, scrap reduced or extra output sold, less running costs. Using a vendor's best case figure instead of a measured baseline is the most common reason real payback turns out longer than planned.

## Common mistakes

- **Using gross savings instead of net cash flow.** Maintenance, insurance, financing cost and tax on extra profit all reduce the yearly figure.
- **Ignoring subsidies and salvage value.** A capital subsidy cuts the investment entered; resale value at the end shortens effective payback.
- **Choosing a discount rate below the cost of borrowing.** If the project is funded by a 10% loan, an 8% discount rate makes it look better than it is.
- **Comparing payback across projects with very different lives.** Rank them with NPV or ROI as well, not payback alone.
- **Assuming flat savings when prices change.** Rising electricity tariffs shorten solar payback; falling product prices lengthen machine payback.
''',
     faq_add=[('Why is discounted payback longer than simple payback?',
               f'Each future saving is worth less today, so it takes more years of savings to recover the cost. At 8%, 60,000 a year recovers 3,00,000 in {dpb:.2f} years instead of {pb:.0f}.'),
              ('How do I find payback when savings change every year?',
               f'Subtract each year\'s saving from the investment until the balance turns positive, then interpolate inside that year. Savings of 45,000 rising to 76,000 a year pay back a 3,00,000 system in about {pay_year:.1f} years.')],
     min_words=600)

# ---------------------------------------------------------------- Post Office MIS
inr = _inr

Pm, rm = 900000.0, 0.074
Mi = Pm * rm / 12
Yi = Pm * rm
Ti = Pm * rm * 5
assert Mi == 5550 and round(Yi) == 66600 and round(Ti) == 333000
joint = 1500000 * rm / 12
# premature closure after 2 years: 2% penalty
pen2 = Pm * 0.02
got2 = Mi * 24
net2 = got2 - pen2
# after 3.5 years: 1%
pen35 = Pm * 0.01
# reinvesting payouts monthly at the same rate (compound) vs simple
comp = Pm * ((1 + rm / 12) ** 60 - 1)
eff = (1 + rm / 12) ** 12 - 1
# deposit needed for target income
trows = ''
for target in (2000, 3000, 5000, 9250):
    dep = target * 12 / rm
    trows += f"| {inr(target)} | {inr(dep)} | {'Single' if dep <= 900000 else 'Joint'} |\n"
# after-tax income
taxrows = ''
for slab in (0.0, 0.05, 0.20, 0.30):
    taxrows += f"| {slab * 100:.0f}% | {inr(Mi * (1 - slab))} | {inr(Yi * slab)} |\n"

edit('finance/post-office-mis', date=U,
     intro=("The Post Office Monthly Income Scheme pays fixed simple interest every month on a lump sum deposit for five years, then returns the deposit. "
            "This Post Office Monthly Income Scheme calculator shows the monthly, yearly and total interest for any amount.\n\n"
            "Retirees, families wanting a steady top up to household income, and people parking a lump sum safely use it "
            "to decide how much to deposit and whether a single or joint account is needed."),
     phrase='Post Office Monthly Income Scheme calculator',
     body_add=f'''## Worked example: ₹9 lakh single account

- Monthly income = 9,00,000 × 7.4% ÷ 12 = **{inr(Mi)}**
- Yearly income = **{inr(Yi)}**
- Total interest over 5 years = **{inr(Ti)}**, and the ₹9,00,000 deposit is repaid at maturity

A joint account with the ₹15 lakh maximum pays {inr(joint)} a month.

## Deposit needed for a target monthly income

| Monthly income wanted | Deposit at 7.4% | Account type needed |
|---|---|---|
{trows}
## Income after tax

POMIS interest is added to your income and taxed at your slab. For the ₹9 lakh default:

| Tax slab | Monthly income after tax | Yearly tax |
|---|---|---|
{taxrows}
## Closing early

The account can be closed after one year. Closing before 3 years deducts 2% of the deposit, and closing between 3 and 5 years deducts 1%. For ₹9 lakh closed after 2 years, the investor has received {inr(got2)} of interest but loses {inr(pen2)} as penalty, so the net gain is {inr(net2)}. Closing after 3 years and 6 months costs {inr(pen35)}.

## Reinvesting the monthly payout

POMIS itself pays simple interest. If every payout were reinvested at the same 7.4% compounded monthly, total interest over 5 years would grow to about {inr(comp)} instead of {inr(Ti)}, an effective yearly rate of {eff * 100:.2f}%. In practice the reinvestment rate depends on where the money goes, such as a recurring deposit, so the gain is usually somewhat smaller.

## Opening and running the account

The account is opened at a post office that holds your savings account, with KYC documents, a photograph and the deposit by cheque or transfer. Interest is credited to the linked savings account on the same date each month starting one month after opening. A person can hold more than one POMIS account, but the combined balance across accounts must stay within ₹9 lakh single or ₹15 lakh joint.

## Common mistakes

- **Expecting interest to compound inside the scheme.** It does not. Unclaimed monthly interest earns nothing extra.
- **Assuming no tax because there is no TDS.** No TDS is deducted, but the interest is still taxable and must be shown in the return.
- **Splitting a big deposit into many single accounts.** The ₹9 lakh limit applies across all your POMIS accounts, not per account.
- **Treating the payout as inflation proof.** The {inr(Mi)} a month stays the same for all 5 years.
- **Closing in the first three years to chase a better rate.** The 2% penalty usually wipes out most of the gain from switching.
''',
     faq_add=[('How much do I need to deposit to get ₹5,000 a month?',
               f'At 7.4% the deposit is 5,000 × 12 ÷ 0.074 = {inr(5000 * 12 / rm)}, which fits in a single account.'),
              ('What happens if I close POMIS after 2 years?',
               f'You keep the interest already paid but 2% of the deposit is deducted. On ₹9 lakh that is {inr(pen2)}, against {inr(got2)} of interest received, leaving a net gain of {inr(net2)}.')],
     min_words=600)

print('done', len(__import__('inplace').DONE))

# ======================================================================= SECTION _expand_c3.py
"""Expand (2026-12-05), section c3: finance/pe-ratio, finance/doubling-time, finance/sukanya-samriddhi,
finance/salary-increase, finance/lumpsum, finance/swp.
Rewrites each intro as 2 short paragraphs, adds worked examples, practice notes, computed reference tables,
Common mistakes and FAQs. Every number is computed here from each page's default inputs and equations.
Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-05'


def c(x, d=0):
    return f"{x:,.{d}f}"


def inr(x):
    """Indian digit grouping, whole rupees."""
    s = str(int(round(x)))
    neg = s.startswith('-')
    s = s.lstrip('-')
    if len(s) <= 3:
        return ('-' if neg else '') + '₹' + s
    head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2:
        parts.insert(0, head[-2:])
        head = head[:-2]
    if head:
        parts.insert(0, head)
    return ('-' if neg else '') + '₹' + ','.join(parts) + ',' + tail


# ---------------------------------------------------------------- P/E ratio
P, eps, g = 1500.0, 60.0, 0.15
pe = P / eps
ey = eps / P
peg = pe / (g * 100)
assert pe == 25 and abs(ey - 0.04) < 1e-12 and abs(peg - 1.6667) < 1e-3
feps = eps * (1 + g)
fpe = P / feps
# years of (growing) earnings needed to add up to the price
cum, yrs = 0.0, 0
e = eps
while cum < P:
    yrs += 1
    e_y = eps * (1 + g) ** yrs
    cum += e_y
cum_flat_yrs = P / eps
# price at target P/E
tgt_pe = 20
tgt_price = tgt_pe * eps
# one-off gain example: EPS 60 includes a one-off gain of 12 per share
core_eps = 48.0
core_pe = P / core_eps
# table: P/E vs earnings yield and PEG at 15% growth
pe_rows = ''
for x in (8, 10, 15, 20, 25, 30, 40, 60):
    pe_rows += f"| {x}× | {100 / x:.2f}% | {x / 15:.2f} | {c(x * eps)} |\n"

edit('finance/pe-ratio', date=U,
     intro=("The price-to-earnings ratio divides a company's share price by its earnings per share, so it shows how much the market pays for one unit of yearly profit. "
            "This P/E ratio calculator also gives the earnings yield and the PEG ratio.\n\n"
            "Retail investors, analysts and students use it to compare a stock with its own history and its sector, "
            "and to judge whether the price already assumes fast growth."),
     phrase='P/E ratio calculator',
     body_add=f'''## Worked example: trailing, forward and growth-adjusted P/E

Take the calculator's default stock: price 1,500, trailing EPS 60 and expected EPS growth of 15%.

- Trailing P/E = 1,500 ÷ 60 = **{pe:.0f}×**
- Earnings yield = 60 ÷ 1,500 = **{ey * 100:.1f}%**
- PEG = {pe:.0f} ÷ 15 = **{peg:.2f}**
- If EPS grows 15% next year to {feps:.0f}, the forward P/E at today's price is 1,500 ÷ {feps:.0f} = **{fpe:.2f}×**

Another way to read the same numbers: if earnings stayed flat, the company would need {cum_flat_yrs:.0f} years of profit to equal the share price. With 15% yearly growth, the cumulative earnings pass 1,500 in year {yrs}.

## Cleaning up EPS before you trust the ratio

Suppose 12 of the 60 EPS came from selling a building. Core EPS is then {core_eps:.0f}, and the P/E on core earnings is 1,500 ÷ {core_eps:.0f} = **{core_pe:.2f}×**, not 25×. Annual reports list exceptional items separately, so subtract them before calculating. Use consolidated EPS (which includes subsidiaries) when the group earns most of its profit outside the parent company, and use diluted EPS when the company has large stock option or convertible bond programmes.

## P/E, earnings yield and PEG at a glance

The table uses the default EPS of 60 and 15% growth to show what each P/E level implies:

| P/E | Earnings yield | PEG at 15% growth | Price at EPS 60 |
|---|---|---|---|
{pe_rows}
A stock on 40× earns a yield of only 2.5% on its current profit, so most of the expected return has to come from growth.

## Where to find the inputs

Stock exchange filings and company results give quarterly EPS; add the last four quarters to get trailing twelve month EPS. Forward EPS comes from analyst consensus estimates, which are forecasts and change often. Growth rates for the PEG should cover several years, such as a 3 to 5 year expected EPS CAGR, not a single quarter's jump.

## Common mistakes

- **Comparing P/E across unrelated sectors.** Banks, utilities and software companies trade on very different multiples because their growth and risk differ. Compare a stock with its peers and its own 5 to 10 year range.
- **Using a single quarter's EPS.** One quarter's EPS gives a P/E four times too high. Annualise by adding four quarters.
- **Entering growth as a decimal in the PEG.** The PEG divides P/E by growth in percent: 25 ÷ 15, not 25 ÷ 0.15.
- **Ignoring cyclical peaks.** A steel or cement company often looks cheapest on P/E at the top of its cycle, when earnings are at a peak and about to fall.
- **Treating a low P/E as a bargain without checking debt.** P/E ignores borrowing. Two companies with the same P/E can carry very different debt; EV/EBITDA captures this.
''',
     faq_add=[('How do I find the share price at a target P/E?',
               f'Multiply the target P/E by EPS. At a P/E of {tgt_pe} and EPS of 60 the price is {c(tgt_price)}. In the calculator, type the P/E and press × on Share price.'),
              ('What is the difference between trailing and forward P/E?',
               f'Trailing P/E uses the last 12 months of reported EPS; forward P/E uses estimated EPS for the next 12 months. With 15% growth, the default stock moves from {pe:.0f}× trailing to {fpe:.2f}× forward at the same price.')],
     min_words=600)

# ---------------------------------------------------------------- Doubling time
r = 0.08
t = math.log(2) / math.log(1 + r)
t72 = 0.72 / r
assert abs(t - 9.006) < 0.001 and abs(t72 - 9) < 1e-12
t_month = math.log(2) / (12 * math.log(1 + r / 12))
t_cont = math.log(2) / r
# real doubling: 8% nominal, 5% inflation
real = 1.08 / 1.05 - 1
t_real = math.log(2) / math.log(1 + real)
# required rate for 5 years
req5 = 2 ** (1 / 5) - 1
# error table
err_rows = ''
for pct in (2, 4, 6, 8, 10, 12, 15, 20, 25):
    rr = pct / 100
    ex = math.log(2) / math.log(1 + rr)
    r72 = 72 / pct
    r70 = 70 / pct
    err_rows += f"| {pct}% | {ex:.2f} | {r72:.2f} | {r70:.2f} | {(r72 - ex) / ex * 100:+.1f}% |\n"
# debt: 36% credit card
cc = math.log(2) / math.log(1 + 0.36)
cc_m = math.log(2) / (12 * math.log(1 + 0.36 / 12))
# fees: 8% gross minus 1.5% fees
t_fee = math.log(2) / math.log(1 + 0.065)

edit('finance/doubling-time', date=U,
     intro=("Doubling time is how long an investment, a debt or a price level takes to grow to twice its size at a steady yearly rate. "
            "This doubling time calculator gives the exact figure from logarithms next to the quick rule of 72 estimate.\n\n"
            "Savers, students and planners use it to compare returns, to see how fast a loan balance or inflation grows, "
            "and to check rough mental maths before a decision."),
     phrase='doubling time calculator',
     body_add=f'''## Worked example at the default 8%

- Exact: t = ln 2 ÷ ln(1.08) = 0.6931 ÷ 0.07696 = **{t:.2f} years**
- Rule of 72: 72 ÷ 8 = **{t72:.2f} years**
- The estimate is off by only {(t - t72) * 12:.2f} months

Compounding frequency changes the answer a little. At 8% compounded monthly the money doubles in {t_month:.2f} years, and with continuous compounding in {t_cont:.2f} years (69.3 ÷ 8). The calculator assumes yearly compounding, which matches how most fund returns and CAGR figures are quoted.

## How accurate are the rules of 72 and 70?

Computed with yearly compounding:

| Rate | Exact years | Rule of 72 | Rule of 70 | Rule of 72 error |
|---|---|---|---|---|
{err_rows}
The rule of 72 is almost exact near 8%. Below about 4% the rule of 70 is closer, and at 20% or more both rules underestimate, so use the exact figure.

## Doubling after fees, tax and inflation

What matters is the rate you actually keep. A fund earning 8% before a 1.5% yearly cost compounds at about 6.5%, which stretches the doubling time from {t:.1f} to {t_fee:.1f} years. In buying power terms, an 8% return with 5% inflation is a real return of 1.08 ÷ 1.05 minus 1 = {real * 100:.2f}%, so purchasing power doubles only after **{t_real:.1f} years**.

## Debt doubles too

An unpaid credit card balance at 36% a year compounded yearly doubles in {cc:.2f} years; charged monthly at 3% a month it doubles in {cc_m:.2f} years. The rule of 72 (72 ÷ 36 = 2) gives the right order of magnitude, but the exact formula shows how quickly a balance runs away when only minimum payments are made.

## Common mistakes

- **Applying the rule of 72 at very high rates.** At 25% the rule gives 2.88 years against an exact 3.11 years, an error of more than 7%.
- **Mixing up percentage and decimal.** In the rule, divide 72 by 8, not by 0.08. The calculator's percent field takes 8 for 8%.
- **Using a gross return.** Fund expenses, brokerage and tax all lower the compounding rate, and the doubling time grows faster than you might expect.
- **Treating a nominal doubling as doubled wealth.** If prices also rise, the money buys much less than twice as much. Use the real return to judge buying power.
- **Assuming a volatile asset doubles on schedule.** The formula assumes a steady rate. Shares that average 12% can take far longer to double if a crash comes early.
''',
     faq_add=[('Does monthly compounding make money double faster?',
               f'Slightly. At 8% a year, yearly compounding doubles money in {t:.2f} years, monthly compounding in {t_month:.2f} years and continuous compounding in {t_cont:.2f} years.'),
              ('How long does it take for buying power to double?',
               f'Use the real return, (1 + return) ÷ (1 + inflation) minus 1. An 8% return with 5% inflation is a {real * 100:.2f}% real return, so buying power doubles in about {t_real:.1f} years.')],
     min_words=600)

# ---------------------------------------------------------------- Sukanya Samriddhi
def ssy(Pm, rr, end=False):
    fv15 = Pm * ((1 + rr) ** 15 - 1) / rr * (1 if end else (1 + rr))
    return fv15, fv15 * (1 + rr) ** 6


Ps, rs = 150000.0, 0.082
b15, Fs = ssy(Ps, rs)
assert round(Fs) == 7182119 and round(b15) == 4475989
inv_s = 15 * Ps
Is = Fs - inv_s
b15_end, Fs_end = ssy(Ps, rs, end=True)
lost = Fs - Fs_end
# balance path at start-of-year deposits
bal = 0.0
path = {}
for y in range(1, 22):
    if y <= 15:
        bal += Ps
    bal *= (1 + rs)
    path[y] = bal
assert abs(path[21] - Fs) < 1
# 50% withdrawal at 18 (account opened at age 0): balance at end of year 18
# second example: ₹50,000 a year opened at age 4
P2 = 50000.0
_, F2 = ssy(P2, rs)
rate_rows = ''
for rate in (0.076, 0.08, 0.082, 0.085, 0.09):
    _, f = ssy(Ps, rate)
    rate_rows += f"| {rate * 100:.1f}% | {inr(f)} | {inr(f - inv_s)} | {f / inv_s:.2f}× |\n"
path_rows = ''
for y in (1, 5, 10, 15, 18, 21):
    dep = min(y, 15) * Ps
    path_rows += f"| {y} | {inr(dep)} | {inr(path[y])} |\n"
# PPF comparison at 7.1% for 15 years, same deposits
ppf15 = Ps * ((1.071) ** 15 - 1) / 0.071 * 1.071

edit('finance/sukanya-samriddhi', date=U,
     intro=("Sukanya Samriddhi Yojana is a government small savings scheme for a girl child, with deposits for 15 years, tax-free interest and maturity 21 years after opening. "
            "This Sukanya Samriddhi Yojana calculator shows the maturity value, total deposits and interest.\n\n"
            "Parents and guardians use it to decide how much to deposit each year and to see what will be available for a daughter's higher education or marriage."),
     phrase='Sukanya Samriddhi Yojana calculator',
     body_add=f'''## How the balance builds year by year

With ₹1,50,000 deposited at the start of every financial year at 8.2%, the deposits stop after year 15 but interest keeps compounding:

| End of year | Total deposited | Balance |
|---|---|---|
{path_rows}
More than a third of the final value is added in the last six years, when no money is going in at all. That is why closing the account early for marriage at 18 costs a lot of interest.

## Second example: smaller deposits, later start

A parent opens the account when the daughter is 4 and deposits ₹50,000 every April at 8.2%:

- Total deposited = 50,000 × 15 = **{inr(15 * P2)}**
- Maturity at age 25 = **{inr(F2)}**
- Tax-free interest = **{inr(F2 - 15 * P2)}**

The maturity scales directly with the yearly deposit, so a third of the default deposit gives a third of the default maturity.

## Effect of the interest rate

The rate is announced every quarter and applies to the whole balance, so the real outcome will drift. Maturity for ₹1,50,000 a year at different average rates:

| Average rate | Maturity | Interest | Maturity ÷ deposits |
|---|---|---|---|
{rate_rows}
## Deposit timing matters

Interest for each month is paid on the lowest balance between the 5th and the end of the month. The calculator assumes each deposit is made by 5 April. If the same ₹1,50,000 is paid at the end of each financial year instead, maturity falls to {inr(Fs_end)}, about **{inr(lost)} less**. Paying in early April, or as early in the year as possible, is the simplest way to earn more.

## SSY next to PPF

Depositing the same ₹1,50,000 a year in PPF at 7.1% gives about {inr(ppf15)} after 15 years, against {inr(b15)} in SSY at the same point, and SSY then keeps compounding for six more years without further deposits.

## Common mistakes

- **Depositing after the 5th of the month.** Money paid on the 6th earns no interest for that month. Repeated late deposits add up over 15 years.
- **Assuming deposits run for 21 years.** Deposits are needed only for the first 15 years. The last six years are pure compounding.
- **Missing the yearly minimum.** If less than ₹250 goes in during a financial year, the account becomes irregular and a ₹50 penalty per missed year applies to revive it.
- **Treating today's rate as locked.** Unlike a KVP or NSC certificate, the SSY rate is reset each quarter for the whole balance, so the maturity is an estimate.
- **Exceeding ₹1,50,000 in a year.** Anything above the limit earns no interest and must be refunded, so plan top ups across financial years.
''',
     faq_add=[('Is the SSY interest rate fixed when I open the account?',
               'No. The government reviews the rate every quarter and the new rate applies to the entire balance, not only to new deposits. The calculator result is an estimate based on the rate you enter.'),
              ('How much less do I get if I deposit at the end of the year instead of in April?',
               f'For ₹1,50,000 a year at 8.2%, depositing at the end of each financial year gives about {inr(Fs_end)} instead of {inr(Fs)}, roughly {inr(lost)} less, because each deposit loses one year of compounding.')],
     min_words=600)

# ---------------------------------------------------------------- Salary increase
S0, p = 60000.0, 0.08
S1 = S0 * (1 + p)
inc = S1 - S0
m1 = S1 / 12
assert round(S1, 2) == 64800 and round(inc, 2) == 4800 and round(m1, 2) == 5400
S_new2 = 66600.0
p2 = (S_new2 - S0) / S0
real_exact = 1.08 / 1.06 - 1
cut_back = 1 / 0.9 - 1
# compounding table over 10 years
comp_rows = ''
for pct in (3, 5, 8, 10, 12):
    v5 = S0 * (1 + pct / 100) ** 5
    v10 = S0 * (1 + pct / 100) ** 10
    comp_rows += f"| {pct}% | {c(v5)} | {c(v10)} | {(v10 / S0 - 1) * 100:.1f}% |\n"
# mid-year raise: 8% from month 7
mid_year = S0 / 12 * 6 + S1 / 12 * 6
# percentage points vs percent: raise from 5% to 8% budget
pp_rel = (8 - 5) / 5 * 100

edit('finance/salary-increase', date=U,
     intro=("A salary increase is the change from your current pay to your new pay, expressed as an amount and as a percentage. "
            "This salary increase calculator gives the new annual and monthly salary for a raise, or the raise percentage between two salaries.\n\n"
            "Employees use it to check an appraisal letter or a job offer, and managers and HR teams use it to plan increments across a team."),
     phrase='salary increase calculator',
     body_add=f'''## Worked example: from two salaries to a percentage

Your salary moves from 60,000 to 66,600. Press × on Raise and type the new salary:

- Raise = (66,600 minus 60,000) ÷ 60,000 = **{p2 * 100:.0f}%**
- Increase = **{c(S_new2 - S0)}** a year, or {c((S_new2 - S0) / 12)} a month

With the default 8% raise, the exact real increase after 6% inflation is 1.08 ÷ 1.06 minus 1 = **{real_exact * 100:.2f}%**, a little under the 2% you get by simple subtraction.

## Raises compound over a career

Starting from 60,000 and getting the same raise every year:

| Yearly raise | After 5 years | After 10 years | Total increase |
|---|---|---|---|
{comp_rows}
Over ten years, the gap between 5% and 10% raises is more than 50,000 a year in salary terms. This is why the size of the first offer and the early increments matters so much.

## Raises in the middle of the year

An increment that starts in month 7 does not add the full amount in that year. For the default 8% raise from the seventh month, the year's pay is {c(mid_year)}, not 64,800. The full annual figure applies from the following year. Check the effective date on an appraisal letter before planning a budget around the new number.

## Gross raise and take-home pay

The calculator works on whatever figure you enter. A raise on total cost to company (CTC) can include bonus, retirement contributions and insurance, while take-home pay is what remains after tax and deductions. Because income tax is progressive, an 8% gross raise often lifts monthly take-home pay by a smaller percentage once part of it falls into a higher slab.

## Common mistakes

- **Confusing percent with percentage points.** Moving from a 5% raise last year to 8% this year is 3 percentage points more, but {pp_rel:.0f}% larger as a raise.
- **Expecting a raise to undo a pay cut of the same size.** After a 10% cut, it takes a raise of {cut_back * 100:.2f}% to get back to the old salary.
- **Adding raises instead of compounding them.** Five 8% raises lift pay by 46.9%, not 40%.
- **Comparing offers on CTC alone.** Variable pay and benefits inflate the headline number; compare fixed pay and expected take-home.
- **Ignoring the effective date.** A raise backdated or delayed by a few months changes what you receive this year, even if the percentage is the same.
''',
     faq_add=[('What raise do I need to recover from a 10% pay cut?',
               f'{cut_back * 100:.2f}%. A 10% cut takes 60,000 down to 54,000, and 54,000 × 1.1111 brings it back to 60,000, because the raise is calculated on the lower salary.'),
              ('Will my take-home pay rise by the same percentage as my raise?',
               'Usually not. Income tax and some deductions rise faster than pay when part of the increase falls in a higher tax slab, so take-home pay often grows by a slightly smaller percentage than the gross raise.')],
     min_words=600)

# ---------------------------------------------------------------- Lumpsum
Pl, rl, tl = 100000.0, 0.12, 10.0
Fl = Pl * (1 + rl) ** tl
assert round(Fl) == 310585
Gl = Fl - Pl
Xl = Fl / Pl
# goal: ₹10 lakh in 15 years at 11%
goal, gr, gt = 1000000.0, 0.11, 15
need = goal / (1 + gr) ** gt
# expense ratio: 20 years at 12% vs 11%
e12 = Pl * 1.12 ** 20
e11 = Pl * 1.11 ** 20
# inflation-adjusted value of default result at 6%
real_val = Fl / 1.06 ** tl
# absolute return vs CAGR: 3.11x over 10 years = 210.6% absolute
abs_ret = (Xl - 1) * 100
# required lump sum table for ₹10 lakh
req_rows = ''
for yrs in (5, 10, 15, 20):
    req_rows += f"| {yrs} years | " + ' | '.join(inr(goal / (1 + rr) ** yrs) for rr in (0.08, 0.10, 0.12)) + ' |\n'
# sequence: -20% in year 1 then 15.5% for 9 years vs steady 12%
seq = Pl * 0.8 * 1.155 ** 9

edit('finance/lumpsum', date=U,
     intro=("A lumpsum investment puts the whole amount into a mutual fund or other asset at once and leaves it to compound at the expected yearly return. "
            "This lumpsum calculator gives the estimated value, the gain and the growth multiple.\n\n"
            "Investors use it when placing a bonus, an inheritance or maturity proceeds, and to work out how much to invest today to reach a future goal."),
     phrase='lumpsum calculator',
     body_add=f'''## Worked example: working back from a goal

You want ₹10,00,000 in 15 years and expect 11% a year. Press × on Investment amount and type 10,00,000 as the estimated value:

- Lump sum needed = 10,00,000 ÷ 1.11¹⁵ = **{inr(need)}**
- Gain over 15 years = **{inr(goal - need)}**

For the default ₹1,00,000 at 12% for 10 years, the value of {inr(Fl)} is worth about **{inr(real_val)}** in today's money if inflation averages 6%, which is the figure to compare with a real goal.

## Lump sum needed for ₹10 lakh

| Time to goal | At 8% | At 10% | At 12% |
|---|---|---|---|
{req_rows}
## Costs and timing change the result

A 1% higher expense ratio looks small, but over 20 years ₹1,00,000 grows to {inr(e12)} at 12% and only {inr(e11)} at 11%, a difference of **{inr(e12 - e11)}**. Direct plans of the same fund usually cost less than regular plans.

The formula assumes a smooth yearly return. Real markets are uneven: if the first year falls 20% and the next nine years return 15.5% each, ₹1,00,000 ends at about {inr(seq)} rather than {inr(Fl)}. A lump sum is most exposed to a fall soon after investing, which is why some investors stagger large amounts through a few months of transfers.

## Absolute return and CAGR

Fund apps often show absolute return, the total gain as a percentage of what you put in. The default case is a {abs_ret:.1f}% absolute return, which is the same as a 12% CAGR over 10 years. Enter CAGR in the calculator, never the absolute figure.

## Common mistakes

- **Entering an absolute return as the yearly rate.** A 210% gain over 10 years is 12% a year, not 21%.
- **Planning with past top-fund returns.** The best fund of the last five years is rarely the best of the next five. Use a conservative category average.
- **Ignoring inflation for long goals.** A ₹10 lakh education cost today will be much larger in 15 years; inflate the target first, then solve for the lump sum.
- **Forgetting tax on gains.** Capital gains tax is due when units are sold, so the amount you can spend is lower than the estimated value.
- **Using the result as a guaranteed value.** It is an estimate at a steady rate. Check the plan each year and adjust if returns fall short.
''',
     faq_add=[('How much should I invest today to get ₹10 lakh in 15 years?',
               f'At 11% a year, about {inr(need)}. Press × on Investment amount, set the estimated value to 10,00,000, the return to 11% and the time to 15 years.'),
              ('How much does a 1% higher expense ratio cost on a lump sum?',
               f'On ₹1,00,000 over 20 years it is the difference between 12% and 11% net returns: {inr(e12)} against {inr(e11)}, about {inr(e12 - e11)} less.')],
     min_words=600)

# ---------------------------------------------------------------- SWP
Pw, Ww, rw, tw = 5000000.0, 30000.0, 0.08, 15.0
i = rw / 12
n = 12 * tw
Bw = Pw * (1 + i) ** n - Ww * ((1 + i) ** n - 1) / i
Tw = Ww * 12 * tw
assert round(Bw) == 6153461 and Tw == 5400000
mret = Pw * i
# how long 45,000 lasts
W2 = 45000.0
n2 = -math.log(1 - Pw * i / W2) / math.log(1 + i)
assert abs(n2 / 12 - 16.9) < 0.05
# withdrawal that exhausts the corpus in N years
ex_rows = ''
for yrs in (10, 15, 20, 25, 30):
    nn = 12 * yrs
    w = Pw * i / (1 - (1 + i) ** -nn)
    ex_rows += f"| {yrs} years | {inr(w)} | {inr(w * nn)} | {w * 12 / Pw * 100:.2f}% |\n"
w20 = Pw * i / (1 - (1 + i) ** -240)
# start of month withdrawals (annuity due) balance
Bw_due = Pw * (1 + i) ** n - Ww * ((1 + i) ** n - 1) / i * (1 + i)
# inflation: real value of 30,000 after 15 years at 6%
w_real = Ww / 1.06 ** 15

edit('finance/swp', date=U,
     intro=("A systematic withdrawal plan pays a fixed amount from a mutual fund corpus every month while the remaining units stay invested and keep earning. "
            "This SWP calculator shows the balance left at the end and the total withdrawn.\n\n"
            "Retirees and people living on savings use it to test whether a corpus can fund a monthly income, and to find how long the money lasts at a given return."),
     phrase='SWP calculator',
     body_add=f'''## Worked example step by step

With the defaults, ₹50,00,000 at 8% a year and ₹30,000 withdrawn at the end of each month for 15 years:

- Monthly rate i = 0.08 ÷ 12 = {i * 100:.4f}%, and n = 180 months
- Corpus with no withdrawals = 50,00,000 × (1.006667)¹⁸⁰ = {inr(Pw * (1 + i) ** n)}
- Future value of the withdrawals = {inr(Ww * ((1 + i) ** n - 1) / i)}
- Balance at the end = **{inr(Bw)}**, after withdrawing **{inr(Tw)}** in total

The corpus earns about {inr(mret)} in the first month, more than the ₹30,000 taken out, so the balance keeps rising.

## Second example: when does the money run out?

Raise the withdrawal to ₹45,000. Set Balance at the end to 0 and press × on Time period:

n = minus ln(1 minus P × i ÷ W) ÷ ln(1 + i) = {n2:.0f} months, or **{n2 / 12:.1f} years**.

## Withdrawal that uses up ₹50 lakh exactly

Monthly amounts that bring the balance to zero at 8%:

| Lasts for | Monthly withdrawal | Total withdrawn | Yearly withdrawal rate |
|---|---|---|---|
{ex_rows}
Stretching the plan from 20 to 30 years cuts the monthly income by only a modest amount, because the later years are funded mostly by returns.

## Practical points for running an SWP

Withdrawals are made by redeeming units at that day's NAV, so the number of units falls a little faster when markets are down. Many retirees keep one to two years of withdrawals in a liquid or short duration debt fund and run the SWP from there, refilling it from the equity fund after good years. The calculator assumes withdrawals at the end of each month; withdrawing at the start of each month instead leaves {inr(Bw_due)} after 15 years.

## Common mistakes

- **Ignoring inflation.** A fixed ₹30,000 buys only about {inr(w_real)} worth of today's goods after 15 years at 6% inflation. Plan to raise withdrawals over time.
- **Using an equity return for the whole corpus.** If half the money sits in debt funds, the blended return is lower than the equity figure.
- **Forgetting sequence risk.** A market fall in the first years of withdrawals does far more damage than the same fall later.
- **Starting an SWP inside the exit load period.** Redemptions within the first year often carry a 1% exit load.
- **Treating the full withdrawal as taxable income.** Only the gain part of each redemption is taxed as capital gains; the rest is your own capital coming back.
''',
     faq_add=[('What monthly withdrawal makes ₹50 lakh last exactly 20 years?',
               f'At 8% a year, about {inr(w20)} a month. Set Balance at the end to 0, the period to 20 years and press × on Monthly withdrawal.'),
              ('Does the SWP calculator assume withdrawals at the start or end of the month?',
               f'At the end of each month. Withdrawing at the start instead loses one month of growth on every payment, so the default case would leave about {inr(Bw_due)} rather than {inr(Bw)}.')],
     min_words=600)

print('done', len(__import__('inplace').DONE))

# ======================================================================= SECTION _expand_c4.py
"""Expand (2026-12-05), section c4: finance/profit-margin, finance/simple-interest, finance/step-up-sip,
finance/discount, finance/gratuity, finance/present-value.
Rewrites each intro as 2 short paragraphs, adds worked examples, practice notes, computed reference tables,
Common mistakes and FAQs. Every number is computed here from each page's default inputs and equations.
Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-05'


def c(x, d=0):
    return f"{x:,.{d}f}"


def inr(x):
    """Indian digit grouping, whole rupees."""
    s = str(int(round(x)))
    if len(s) <= 3:
        return '₹' + s
    head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2:
        parts.insert(0, head[-2:])
        head = head[:-2]
    if head:
        parts.insert(0, head)
    return '₹' + ','.join(parts) + ',' + tail


def pct(x, d=1):
    return f"{x * 100:.{d}f}%"


# ---------------------------------------------------------------- Profit margin
cost, price = 60.0, 100.0
prof = price - cost
marg = prof / price
mk = prof / cost
assert prof == 40 and abs(marg - 0.4) < 1e-12 and abs(mk - 0.6667) < 1e-4
drows = ''
for d in (0.05, 0.10, 0.15, 0.20, 0.25):
    sp = price * (1 - d)
    pm = (sp - cost) / sp
    units = prof / (sp - cost)
    drows += f"| {d * 100:.0f}% | {sp:.2f} | {sp - cost:.2f} | {pct(pm)} | {units:.2f}× |\n"
# cafe example: cup, milk, coffee, lid, card fee
parts_cafe = [('Coffee beans (18 g)', 0.27), ('Milk (200 mL)', 0.22), ('Cup, lid and sleeve', 0.18)]
cafe_cost = sum(v for _, v in parts_cafe)
cafe_price = 3.80
fee = 0.0175 * cafe_price
cafe_cost_all = cafe_cost + fee
cafe_m = (cafe_price - cafe_cost_all) / cafe_price
cafe_k = (cafe_price - cafe_cost_all) / cafe_cost_all
assert abs(cafe_cost - 0.67) < 1e-9
# price for target margin with the full cost
tgt = 0.85
cafe_tp = cafe_cost_all / (1 - tgt)

edit('finance/profit-margin', date=U,
     intro=("Profit margin is the share of the selling price that a business keeps as profit once the cost of the item is paid. "
            "This profit margin calculator works out profit, margin and markup from cost and price, or the price needed for a target margin.\n\n"
            "Shop owners, resellers, freelancers and students use it to set prices, to check that a sale or coupon does not wipe out profit, "
            "and to stop margin and markup being confused when quoting."),
     phrase='profit margin calculator',
     replace=[('- **Leaving out shipping and payment fees** from cost, which can quietly erase thin margins.\n',
               '- **Leaving out shipping and payment fees** from cost, which can quietly erase thin margins.\n'
               '- **Taking margin on the price including GST or VAT.** Tax is not revenue, so the margin looks higher than it is.\n'
               '- **Averaging percentages across products.** A 50% margin on a 10 item and a 20% margin on a 200 item do not average to 35%; add the profits and divide by total revenue instead.\n')],
     body_add=f'''## How much a discount costs in margin

Starting from the default cost of 60 and price of 100, each discount comes straight out of profit, so the margin falls faster than the discount suggests. The last column is how many units you must sell at the sale price to earn the same profit as one unit at full price.

| Discount | Sale price | Profit per unit | Margin | Units to match full price profit |
|---|---|---|---|---|
{drows}
A 25% discount cuts profit per unit from 40 to 15, so unit sales must rise by {(prof / (price * 0.75 - cost) - 1) * 100:.0f}% just to stand still.

## Worked example: pricing a cup of coffee

A café counts the direct cost of one milk coffee:

| Item | Cost |
|---|---|
''' + ''.join(f"| {n} | {v:.2f} |\n" for n, v in parts_cafe) + f'''| Card fee (1.75% of {cafe_price:.2f}) | {fee:.3f} |
| **Total direct cost** | **{cafe_cost_all:.3f}** |

Selling at {cafe_price:.2f}, the gross margin is ({cafe_price:.2f} − {cafe_cost_all:.3f}) ÷ {cafe_price:.2f} = **{pct(cafe_m)}** and the markup is **{pct(cafe_k, 0)}**. Gross margins this high are normal in cafés because rent, wages and equipment are not in the cost; they still have to be paid from that margin. For an 85% target margin the price would be {cafe_cost_all:.3f} ÷ 0.15 = {cafe_tp:.2f}.

## Where margin figures come from in practice

In accounts, gross margin is revenue minus cost of goods sold, divided by revenue, taken from the profit and loss statement for a month or year. Cost of goods sold includes purchase price, inward freight and direct packaging, but not rent or salaries. Retailers usually track margin per product line, while service businesses track it per job, counting the hours worked at the cost of the staff who did them. Checking margin per line shows which products carry the business and which only add volume.
''',
     faq_add=[('How much extra must I sell to cover a discount?',
               f'Divide the normal profit per unit by the profit per unit at the sale price. With a cost of 60 and price of 100, a 20% discount leaves 20 profit instead of 40, so you need {prof / (80 - cost):.0f} times the sales to earn the same.'),
              ('Is contribution margin the same as gross margin?',
               'Not quite. Gross margin subtracts the cost of goods sold. Contribution margin subtracts all variable costs, such as card fees, commissions and delivery, so it is usually a little lower and is the better figure for break-even work.')],
     min_words=600)

# ---------------------------------------------------------------- Simple interest
P, r, t = 50000.0, 0.06, 3.0
I = P * r * t
A = P + I
assert I == 9000 and A == 59000
# 9 month loan
lp, lr, lm = 120000.0, 0.12, 9
li = lp * lr * lm / 12
# rate needed: 9,000 on 50,000 in 2 years
need_r = 9000 / (50000 * 2)
# 360 vs 365 day count, 90 days
d365 = P * r * 90 / 365
d360 = P * r * 90 / 360
# flat rate loan: 1,00,000 at 10% flat for 3 years
fp, fr, fy = 100000.0, 0.10, 3
fint = fp * fr * fy
emi = (fp + fint) / (12 * fy)


def emi_at(rate):
    i = rate / 12
    n = 12 * fy
    return fp * i / (1 - (1 + i) ** -n)


lo, hi = 0.0001, 1.0
for _ in range(200):
    mid = (lo + hi) / 2
    if emi_at(mid) < emi:
        lo = mid
    else:
        hi = mid
eff = (lo + hi) / 2
assert abs(emi - 3611.11) < 0.01 and 0.17 < eff < 0.19
# doubling table
dbl = ''
for rr in (0.04, 0.06, 0.08, 0.10, 0.12):
    dbl += f"| {rr * 100:.0f}% | {1 / rr:.1f} years | {math.log(2) / math.log(1 + rr):.1f} years |\n"

edit('finance/simple-interest', date=U,
     intro=("Simple interest is interest worked out only on the original principal, never on interest already earned. "
            "This simple interest calculator finds the interest and total amount from principal, rate and time, or solves for the rate, time or principal.\n\n"
            "Students use it for exam problems, and borrowers and savers use it to check gold loans, short deposits, "
            "invoice late fees and flat-rate loan quotes before signing."),
     phrase='simple interest calculator',
     body_add=f'''## Worked example: a 9 month gold loan

A lender charges 12% a year simple interest on {inr(lp)} for 9 months. Time must be in years, so 9 months is 0.75 years:

- I = {c(lp)} × 0.12 × 0.75 = **{c(li)}**
- Amount to repay = {c(lp)} + {c(li)} = **{c(lp + li)}**

In the calculator, set the Time unit to months and type 9; the conversion is done for you.

## Worked example: the rate you need

To earn 9,000 on 50,000 in 2 years instead of 3, the rate must be 9,000 ÷ (50,000 × 2) = **{pct(need_r, 0)}**. Press × on the rate, fill in principal, time and interest, and the calculator returns the same figure.

## Flat rate loans are not cheap simple interest

Some personal and vehicle loans quote a flat rate: interest is simple interest on the full amount for the whole term, even though you repay part of it every month. On {inr(fp)} at 10% flat for 3 years the interest is {inr(fint)} and the EMI is {c(emi, 2)}. The same EMI on a normal reducing balance loan corresponds to about **{pct(eff)}** a year. Compare flat quotes with the [loan payment calculator](/finance/loan-payment/) before accepting.

## Time to double: simple vs compound

| Rate | Simple interest (1 ÷ r) | Compound yearly |
|---|---|---|
{dbl}
## Day count conventions

For 90 days at 6% on 50,000, the actual/365 convention gives {c(d365, 2)} while actual/360 gives {c(d360, 2)}. Indian banks generally use 365 days, while many money market and US commercial loans use 360, which raises the effective cost slightly. Check which basis your agreement uses before comparing quotes.

## Common mistakes

- **Typing months into a years field.** 9 months entered as 9 years gives twelve times the interest. Change the unit or use 0.75.
- **Treating a monthly rate as yearly.** A gold loan at 1% a month is 12% a year; entering 1% understates the interest twelve times.
- **Reading a flat rate as the true cost.** As shown above, 10% flat is close to {pct(eff, 0)} on a reducing balance.
- **Confusing interest with total amount.** I is only the interest; A adds back the principal you get or pay back.
- **Using simple interest for long deposits that compound.** Cumulative deposits add interest every quarter, so use the [compound interest calculator](/finance/compound-interest/) for them.
''',
     faq_add=[('Is a flat interest rate the same as simple interest?',
               f'The arithmetic is the same, but because you repay the loan in instalments the effective cost is much higher. 10% flat over 3 years equals about {pct(eff)} on a reducing balance.'),
              ('Do banks use 360 or 365 days for simple interest?',
               f'Most Indian and UK banks use 365 days. Many US and money market loans use 360, which makes 90 days of interest on 50,000 at 6% equal {c(d360, 2)} instead of {c(d365, 2)}.')],
     min_words=600)

# ---------------------------------------------------------------- Step-up SIP
M0, s, rr, Y = 10000.0, 0.10, 0.12, 20
i = rr / 12
A1 = ((1 + i) ** 12 - 1) / i * (1 + i)


def corpus(M, s, Y):
    return M * A1 * ((1 + i) ** (12 * Y) - (1 + s) ** Y) / ((1 + i) ** 12 - (1 + s))


def invested(M, s, Y):
    return 12 * M * ((1 + s) ** Y - 1) / s


F = corpus(M0, s, Y)
inv = invested(M0, s, Y)
G = F - inv
last = M0 * (1 + s) ** (Y - 1)
flat = M0 * ((1 + i) ** (12 * Y) - 1) / i * (1 + i)
# brute-force check of the closed form
bal = 0.0
for yr in range(Y):
    for _ in range(12):
        bal = (bal + M0 * (1 + s) ** yr) * (1 + i)
assert abs(bal - F) < 1 and round(F) == 19888715 and round(inv) == 6873000 and round(last) == 61159
assert round(flat) == 9991479
flat_needed = F / (flat / M0)
real6 = F / 1.06 ** Y
yrows = ''
for yy in (10, 15, 20, 25):
    fs = M0 * ((1 + i) ** (12 * yy) - 1) / i * (1 + i)
    yrows += f"| {yy} | {inr(invested(M0, s, yy))} | {inr(corpus(M0, s, yy))} | {inr(fs)} |\n"

edit('finance/step-up-sip', date=U,
     intro=("A step-up SIP raises the monthly mutual fund instalment by a fixed percentage every year. "
            "This step-up SIP calculator shows the final corpus, the total invested, the estimated returns and the monthly amount you will be paying in the last year.\n\n"
            "Salaried investors use it to tie their SIP to expected pay rises, and planners use it to see how much a yearly top-up adds over a flat SIP for retirement or a child's education goal."),
     phrase='step-up SIP calculator',
     replace=[('| 0% | ₹24,02,281 | ₹99,97,340 |', f'| 0% (flat SIP) | {inr(12 * M0 * Y)} | {inr(flat)} |'),
              ('- Corpus = **₹1,98,88,715**\n', f'- Corpus = **₹1,98,88,715**\n- Estimated returns = corpus minus the ₹68,73,000 invested = **{inr(G)}** (before rounding the total invested is ₹68,72,999.94, which is why this is 1 rupee more than the difference of the rounded figures)\n')],
     body_add=f'''## Corpus by investment period

₹10,000 starting SIP, 10% yearly step-up, 12% expected return:

| Years | Total invested (step-up) | Corpus (step-up) | Corpus (flat ₹10,000) |
|---|---|---|---|
{yrows}
The gap widens with time because the larger later instalments still have years left to compound.

## Worked example: the flat SIP that would match

To reach the same {inr(F)} with a flat SIP over 20 years at 12%, you would need about **{inr(flat_needed)} a month from the very first month**. The step-up route starts at half that and grows with income. In today's money, with 6% yearly inflation, the step-up corpus is worth about {inr(real6)}, which is the figure to compare with a goal priced at today's costs.

## How top-ups are set up in practice

Most fund houses and platforms let you add a top-up when you register the SIP, as a fixed rupee amount or a percentage, applied once a year from the SIP anniversary. Some also allow half-yearly top-ups and a cap after which the instalment stops rising. If your platform only supports a fixed rupee top-up, a ₹1,000 yearly increase on ₹10,000 matches 10% only in the first year; after that it falls behind a percentage step-up.

## Common mistakes

- **Choosing a step-up faster than your income grows.** By year 20 the default plan needs {inr(last)} a month. If that is not affordable, the SIP gets cut and the projection never happens.
- **Comparing corpus without comparing money put in.** The step-up plan invests {inr(inv)} against {inr(12 * M0 * Y)} for the flat SIP. Its corpus is {F / inv:.2f} times what went in, against {flat / (12 * M0 * Y):.2f} times for the flat SIP.
- **Using an optimistic return.** At 10% instead of 12% the default corpus drops noticeably; test a lower rate before setting a goal.
- **Ignoring tax and exit loads.** The corpus shown is before tax on capital gains, so the amount you actually receive will be lower.
- **Forgetting inflation.** A corpus of nearly ₹2 crore in 20 years buys roughly what {inr(real6)} buys today at 6% inflation.
''',
     faq_add=[('Is a step-up SIP better than starting with a bigger flat SIP?',
               f'Not in return per rupee, since earlier money compounds longer. A flat SIP of about {inr(flat_needed)} a month reaches the same 20 year corpus as the default step-up plan, but the step-up plan starts at ₹10,000 and is easier to afford early on.'),
              ('What is the step-up corpus worth in today\'s money?',
               f'Divide by (1 + inflation) to the power of the years. The default {inr(F)} after 20 years at 6% inflation is worth about {inr(real6)} today.')],
     min_words=600)

# ---------------------------------------------------------------- Discount
p, d = 80.0, 0.25
f = p * (1 - d)
sv = p - f
assert f == 60 and sv == 20
# reverse: was 65, now 52
o2, s2 = 65.0, 52.0
d2 = (o2 - s2) / o2
# stacked: 25% then extra 10%
st = p * 0.75 * 0.90
st_tot = 1 - st / p
# cashback capped
cb_price, cb_rate, cb_cap = 2000.0, 0.10, 150.0
cb_eff = min(cb_price * cb_rate, cb_cap) / cb_price
# coupon break-even table
crows = ''
for C in (100, 200, 500):
    crows += f"| {C} | " + ' | '.join(c(C / dd, 0) for dd in (0.10, 0.15, 0.20, 0.25)) + ' |\n'
# rise needed to undo a fall
urows = ''
for dd in (0.10, 0.20, 0.25, 0.40, 0.50):
    urows += f"| {dd * 100:.0f}% | {pct(dd / (1 - dd))} |\n"

edit('finance/discount', date=U,
     intro=("A discount is a reduction from the original price, usually given as a percentage off. "
            "This discount calculator shows the sale price and how much you save, and works backwards to the real percentage off or the original price.\n\n"
            "Shoppers use it to compare offers and stacked coupons, while shop owners use it to set sale prices and check what a promotion "
            "costs before it goes live."),
     phrase='discount calculator',
     body_add=f'''## Worked example: finding the real percentage off

A pair of shoes was {o2:.0f} and is now {s2:.0f}. The discount is ({o2:.0f} − {s2:.0f}) ÷ {o2:.0f} = **{pct(d2, 0)}**. In the calculator, enter 65 as the original price, press × on Discount and type 52 as the price after discount.

## Worked example: an extra discount at the till

The default jacket is 80 with 25% off, so 60. An extra 10% at checkout applies to 60, not 80: 60 × 0.90 = **{st:.2f}**. The total saving is {p - st:.2f}, which is {pct(st_tot)} off the original, not 35%.

## Percentage off or a fixed coupon?

A fixed coupon beats a percentage only on cheaper items. The table gives the price above which the percentage saves more:

| Coupon value | vs 10% off | vs 15% off | vs 20% off | vs 25% off |
|---|---|---|---|---|
{crows}
## A price fall needs a bigger rise to recover

| Price cut | Rise needed to get back to the original |
|---|---|
{urows}
This is why a shop that cuts a price by 25% and later raises it by 25% ends up below where it started.

## Discounts in Indian retail

Printed MRP already includes GST, so a percentage off MRP is the final saving; no tax is added at the till. Bank card offers often appear as instant discounts with a maximum amount, while cashback arrives later and is capped. On a {c(cb_price)} purchase, 10% cashback up to {c(cb_cap)} is only {pct(cb_eff)} in effect.

## Common mistakes

- **Adding stacked discounts.** 25% plus an extra 10% is {pct(st_tot)}, not 35%.
- **Ignoring caps on offers.** "10% off up to 150" stops growing once the saving reaches 150.
- **Trusting the struck-out price.** The original price may never have been charged; compare final prices across shops.
- **Assuming a rise of the same percentage reverses a discount.** A 25% rise on the sale price of 60 gives 75, not the original 80.
- **Counting cashback as an instant saving.** It is paid later, may come as wallet credit and can expire.
''',
     faq_add=[('How do I compare a percentage discount with a cashback offer?',
               f'Work out the cashback actually received after its cap and divide by the price. On {c(cb_price)}, 10% cashback capped at {c(cb_cap)} is {pct(cb_eff)}, so a flat 10% instant discount is better.'),
              ('If a price drops 25%, what increase brings it back?',
               f'{pct(0.25 / 0.75)}. The rise is measured on the lower price, so it must be bigger than the cut. In general, rise = discount ÷ (1 − discount).')],
     min_words=600)

# ---------------------------------------------------------------- Gratuity
S, y = 50000.0, 10.67
Gr = 15 / 26 * S * round(y)
assert round(Gr) == 317308
Gnc = 15 / 30 * S * math.floor(y)
# high earner: 2,00,000 basic+DA, 30 years
hS, hy = 200000.0, 30
hG = 15 / 26 * hS * hy
hEx = min(hG, 2000000)
hTx = hG - hEx
# per year of service
per_year = 15 / 26 * S
srows = ''
for yrs, mos in ((4, 11), (5, 0), (7, 5), (7, 7), (12, 6), (19, 9)):
    counted = yrs + (1 if mos > 6 else 0)
    srows += f"| {yrs} years {mos} months | {counted} | {inr(15 / 26 * S * counted)} |\n"

edit('finance/gratuity', date=U,
     intro=("Gratuity is a lump sum an employer in India pays when you leave after at least five years of continuous service, under the Payment of Gratuity Act. "
            "This gratuity calculator applies the 15/26 or 15/30 formula and shows the tax-free and taxable parts.\n\n"
            "Employees use it before resigning or retiring to check the payout, and HR and payroll teams use it for full and final settlements."),
     phrase='gratuity calculator',
     body_add=f'''## How service is counted

With ₹50,000 of basic plus DA, each counted year adds 15 × 50,000 ÷ 26 = {inr(per_year)}. A final part-year counts only if it is more than 6 months:

| Service | Years counted | Gratuity (covered employer) |
|---|---|---|
{srows}
The 4 years 11 months row shows the formula value, but no gratuity is payable on resignation before 5 years of continuous service except on death or disability.

## Worked example: employer not covered by the Act

The same ₹50,000 and 10 years 8 months with an employer outside the Act: only completed years count and the divisor is 30, so gratuity = 15 × 50,000 × 10 ÷ 30 = **{inr(Gnc)}**, against {inr(Gr)} under the Act.

## Worked example: when part becomes taxable

A senior employee with ₹2,00,000 basic plus DA retires after 30 years. Gratuity = 15 × 2,00,000 × 30 ÷ 26 = **{inr(hG)}**. The first {inr(hEx)} is exempt and **{inr(hTx)}** is added to taxable income for the year.

## What counts as salary for gratuity

Only basic pay and dearness allowance count, as the last drawn monthly figure. HRA, conveyance, special allowance, bonus, overtime and employer PF contributions are left out. That is why gratuity on a ₹1 lakh CTC with a ₹40,000 basic is far smaller than many people expect. Commission that is a fixed percentage of turnover can count as wages in some cases, so check your salary slip and the employer's policy.

## Common mistakes

- **Using gross salary or CTC.** Enter basic plus DA only.
- **Rounding exactly 6 months up.** The final part-year must be more than 6 months; 12 years 6 months counts as 12.
- **Treating the ₹20 lakh exemption as per employer.** It is a lifetime limit across all the gratuity you receive as a private sector employee.
- **Using 26 for a non-covered employer.** Employers outside the Act use 30 and completed years only.
- **Assuming the 5 year rule applies on death or disability.** Gratuity is payable to the employee or nominee with no minimum service in those cases.
''',
     faq_add=[('Do HRA, bonus or special allowance count in gratuity salary?',
               'No. Only the last drawn basic pay plus dearness allowance is used. Allowances, bonus, overtime and reimbursements are left out of the formula.'),
              ('Can an employer pay more gratuity than the formula gives?',
               'Yes. An employer can pay more under its own scheme or your contract, but the tax exemption is still capped at ₹20 lakh for private sector employees, and anything above is taxed at your slab rate.')],
     min_words=600)

# ---------------------------------------------------------------- Present value
FV, rate, n = 10000.0, 0.08, 10
PV = FV / (1 + rate) ** n
assert abs(PV - 4631.93) < 0.005
# settlement choice: 25,000 in 3 years vs 20,000 now at 7%
sv_fv, sv_r, sv_n, sv_now = 25000.0, 0.07, 3, 20000.0
sv_pv = sv_fv / (1 + sv_r) ** sv_n
# monthly compounding of the default
pv_m = FV / (1 + rate / 12) ** (12 * n)
# negative rate
pv_neg = FV / (1 - 0.01) ** n
# discount factor table
dfrows = ''
for rr in (0.04, 0.06, 0.08, 0.10, 0.12):
    dfrows += f"| {rr * 100:.0f}% | " + ' | '.join(f"{1 / (1 + rr) ** k:.4f}" for k in (1, 3, 5, 10, 15)) + f" | {math.log(2) / math.log(1 + rr):.1f} |\n"

edit('finance/present-value', date=U,
     intro=("Present value is what an amount due in the future is worth today, once it is discounted at a chosen rate for the years you wait. "
            "This present value calculator discounts a single future sum, or grows today's money forward to a future value.\n\n"
            "Investors, students, lawyers comparing settlements and anyone weighing a lump sum against a later payment use it "
            "to put future money in today's terms."),
     phrase='present value calculator',
     body_add=f'''## Worked example: take the money now or later?

A settlement offers {c(sv_now)} today or {c(sv_fv)} in 3 years. With a safe 7% return available elsewhere:

- PV of the later payment = {c(sv_fv)} ÷ 1.07³ = **{c(sv_pv, 2)}**
- That is {c(sv_pv - sv_now, 2)} more than the cash offered today, so waiting is worth it at 7%.

At a higher rate the answer flips; press × on the rate to find the break-even rate where both choices are equal.

## Discount factors

Multiply any future amount by the factor to get its present value. The last column is the number of years for the value to halve.

| Rate | 1 year | 3 years | 5 years | 10 years | 15 years | Years to halve |
|---|---|---|---|---|---|---|
{dfrows}
For the default, 10,000 × {1 / 1.08 ** 10:.4f} = {c(PV, 2)}.

## Compounding frequency

The calculator discounts once a year. If the rate is a nominal 8% compounded monthly, PV = 10,000 ÷ (1 + 0.08 ÷ 12)¹²⁰ = **{c(pv_m, 2)}**, about {c(PV - pv_m, 2)} less than the yearly figure. To use the calculator for monthly compounding, enter the effective annual rate, (1 + 0.08 ÷ 12)¹² − 1 = {pct((1 + 0.08 / 12) ** 12 - 1, 2)}.

## How analysts choose the rate in practice

For a guaranteed payment, analysts use the yield on a government bond of the same term. For corporate cash flows they use the weighted average cost of capital, and for a single risky project they add a premium on top. Small changes matter: over 10 years, moving from 8% to 10% cuts the present value of 10,000 from {c(PV, 2)} to {c(FV / 1.1 ** 10, 2)}.

## Common mistakes

- **Mixing periods.** A monthly payment needs a monthly rate and the number of months, not a yearly rate with months.
- **Mixing real and nominal figures.** Discount future amounts that include inflation with a nominal rate, and amounts in today's prices with a real rate.
- **Ignoring compounding frequency.** Quoted rates that compound monthly or quarterly give a lower present value than the same rate compounded yearly.
- **Using the loan rate for an investment choice.** The right rate is the return you give up, which is often different from what you borrow at.
- **Forgetting that a negative rate raises the value.** At −1% a year, 10,000 in 10 years is worth {c(pv_neg, 2)} today.
''',
     faq_add=[('How does compounding frequency change present value?',
               f'More frequent compounding means stronger discounting. 10,000 in 10 years at 8% is worth {c(PV, 2)} with yearly compounding but {c(pv_m, 2)} with monthly compounding.'),
              ('Can the discount rate be negative?',
               f'Yes. With a negative rate the present value is higher than the future amount. At −1% a year, 10,000 in 10 years is worth {c(pv_neg, 2)} today. The calculator accepts rates down to −50%.')],
     min_words=600)

print('done', len(__import__('inplace').DONE))

# ======================================================================= SECTION _expand_c5.py
"""Expand (2026-12-05), section c5: finance/dividend-yield, finance/roi, finance/savings-goal,
finance/inflation, finance/credit-card-payoff, finance/break-even.
Rewrites each intro as 2 short paragraphs, adds worked examples, practice notes, computed reference tables,
Common mistakes and FAQs. Every number is computed here from each page's default inputs and equations.
Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-05'
M = chr(0x2212)


def c(x, d=0):
    return f"{x:,.{d}f}"


# ---------------------------------------------------------------- Dividend yield
D, P, inv = 2.4, 60.0, 10000.0
y = D / P
inc = inv * y
assert abs(y - 0.04) < 1e-12 and abs(inc - 400) < 1e-9
# capital needed for a target income
target_inc = 30000.0
cap_needed = target_inc / y
# price versus yield for the same 2.40 dividend
prices = [30, 40, 48, 60, 80, 120]
prow = ''.join(f"| {p} | {D / p * 100:.1f}% | {c(inv / p, 1)} | {c(inv * D / p, 2)} |\n" for p in prices)
# payout ratio check
eps = 4.0
payout = D / eps
# withholding tax on the default income
wh = [0.0, 0.10, 0.15, 0.25]
whrow = ''.join(f"| {w * 100:.0f}% | {c(inc * (1 - w), 2)} | {y * (1 - w) * 100:.2f}% |\n" for w in wh)
# growth vs flat
g = 0.10
cross = math.log(2) / math.log(1 + g)
cum_flat = sum(4.0 for _ in range(15))
cum_grow = sum(2.0 * (1 + g) ** k for k in range(15))
# ex-dividend price drop for a quarterly payment
qdiv = D / 4

edit('finance/dividend-yield', date=U,
     intro=("Dividend yield is the yearly dividend a company pays per share, expressed as a percentage of the current share price. "
            "This dividend yield calculator also turns the yield into the yearly income an investment would pay.\n\n"
            "Income investors, retirees and anyone building a dividend portfolio use it to compare shares, funds and REITs, "
            "and to estimate how much capital is needed for a target passive income."),
     phrase='dividend yield calculator',
     body_add=f'''## Worked example: income from the default inputs

A share pays {D:.2f} a year and trades at {P:.0f}. With {c(inv)} invested:

- Yield = {D:.2f} ÷ {P:.0f} = **{y * 100:.0f}%**
- Shares bought = {c(inv)} ÷ {P:.0f} = {inv / P:.1f}
- Annual dividend income = {c(inv)} × {y:.2f} = **{c(inc)}**, or {c(inc / 12, 2)} a month

## Worked example: capital for a target income

To receive {c(target_inc)} a year from shares yielding {y * 100:.0f}%, divide the income by the yield: {c(target_inc)} ÷ {y:.2f} = **{c(cap_needed)}**. In the calculator, press × on Amount invested and type the income you want. At a 3% yield the same income would need {c(target_inc / 0.03)}, which shows how sensitive income planning is to the yield you assume.

## Same dividend, different prices

The dividend stays at {D:.2f}, but the yield moves with the share price. Here is what {c(inv)} buys at each price:

| Share price | Yield | Shares bought | Yearly income |
|---|---|---|---|
{prow}
Buying when the price is low locks in a higher income for the same money, provided the dividend itself holds up.

## Income after withholding tax

Dividends from foreign shares often have tax withheld at source before they reach you. On the default {c(inc)} of income:

| Withholding rate | Income received | Effective yield |
|---|---|---|
{whrow}
Some of this can often be credited against tax at home under a tax treaty, but the cash you actually receive is the lower figure.

## Checking whether the dividend is safe

If the company earns {eps:.2f} per share, the payout ratio is {D:.2f} ÷ {eps:.2f} = {payout * 100:.0f}%, which leaves room to keep paying in a weaker year. Also look at free cash flow, debt levels and whether the dividend has been held or raised through past downturns. A dividend paid out of borrowing is a warning sign even when the yield looks attractive.

## Growth versus a higher starting yield

A 2% yield growing {g * 100:.0f}% a year overtakes a flat 4% yield in year {math.ceil(cross)} (2 × 1.1ⁿ = 4 gives n = {cross:.1f}). Over 15 years the flat payer delivers {c(cum_flat)} per 100 invested, against {c(cum_grow, 1)} from the grower, so the cumulative total takes longer to catch up than the yearly payment does.

## Common mistakes

- **Annualising a one-off special dividend.** A special payout inflates the trailing yield for a year. Use only the regular dividend.
- **Buying just before the ex-dividend date for the payment.** The price usually drops by about the dividend on the ex-date, so a {qdiv:.2f} quarterly payment is offset by a similar price fall, and it may be taxed.
- **Comparing a trailing yield with a forward yield.** Use the same basis for every share you compare.
- **Ignoring the payout ratio.** A yield of 8% with a payout ratio above 100% is often cut within a year or two.
- **Forgetting fund expenses.** A dividend fund showing a 4% portfolio yield pays less to you after its expense ratio.
''',
     faq_add=[('How much do I need to invest to earn a set dividend income?',
               f'Divide the yearly income you want by the dividend yield. At a {y * 100:.0f}% yield, {c(target_inc)} a year needs {c(cap_needed)} invested.'),
              ('Does the share price fall when a dividend is paid?',
               'Usually yes. On the ex-dividend date the price tends to drop by roughly the dividend amount, because new buyers no longer receive that payment. Market moves on the day can hide the effect.')],
     min_words=600)

# ---------------------------------------------------------------- ROI
I0, F0, t0 = 10000.0, 15000.0, 3.0
G = F0 - I0
roi = G / I0
ann = (F0 / I0) ** (1 / t0) - 1
assert G == 5000 and abs(roi - 0.5) < 1e-12 and abs(ann - 0.14471) < 1e-5
# costs and tax
fee = 0.01
cost = I0 * (1 + fee)
proceeds = F0 * (1 - fee)
g_net = proceeds - cost
roi_net = g_net / cost
tax = 0.10 * g_net
g_after = g_net - tax
roi_after = g_after / cost
ann_after = ((cost + g_after) / cost) ** (1 / t0) - 1
infl = 0.06
real_ann = (1 + ann) / (1 + infl) - 1
# reference table: annualised ROI for total ROI over years
tots = [0.25, 0.5, 1.0, 2.0]
yrs = [1, 3, 5, 10]
rrow = ''
for tr in tots:
    rrow += f"| {tr * 100:.0f}% | " + ' | '.join(f"{((1 + tr) ** (1 / n) - 1) * 100:.2f}%" for n in yrs) + ' |\n'
# income received along the way
div_inc = 1200.0
roi_inc = (F0 + div_inc - I0) / I0
ann_inc = ((F0 + div_inc) / I0) ** (1 / t0) - 1

edit('finance/roi', date=U,
     intro=("Return on investment compares the gain from an investment with what it cost, as a percentage of the amount put in. "
            "This ROI calculator gives the net gain, the total ROI and the annualized ROI from the cost, final value and holding period.\n\n"
            "Investors, business owners and marketers use it to judge whether a share, property, campaign or equipment purchase "
            "paid off, and to compare options that lasted different lengths of time."),
     phrase='ROI calculator',
     body_add=f'''## Worked example: costs and tax included

The default example ignores costs. Suppose buying and selling each cost {fee * 100:.0f}% and gains are taxed at 10%:

- Total cost = {c(I0)} + {c(I0 * fee)} fee = {c(cost)}
- Net proceeds = {c(F0)} {M} {c(F0 * fee)} fee = {c(proceeds)}
- Gain before tax = {c(g_net)}, an ROI of **{roi_net * 100:.2f}%**
- Tax at 10% = {c(tax, 0)}, leaving {c(g_after, 0)}, an ROI of **{roi_after * 100:.2f}%**
- Annualized over {t0:.0f} years = **{ann_after * 100:.2f}%** a year instead of {ann * 100:.2f}%

To check it in the calculator, enter {c(cost)} as the amount invested and {c(cost + g_after)} as the final value.

## Worked example: income received during the holding period

If the same investment also paid {c(div_inc)} of dividends or rent over the {t0:.0f} years, add it to the final value: ({c(F0)} + {c(div_inc)} {M} {c(I0)}) ÷ {c(I0)} = **{roi_inc * 100:.0f}%** total, or {ann_inc * 100:.2f}% a year. This treats the income as if it were received at the end, which slightly understates the true return because earlier income could have been reinvested.

## Total ROI to annualized ROI

The same total ROI means very different yearly returns depending on how long it took:

| Total ROI | 1 year | 3 years | 5 years | 10 years |
|---|---|---|---|---|
{rrow}
## Adjusting for inflation

At {infl * 100:.0f}% inflation, the default {ann * 100:.2f}% a year is a real return of {1 + ann:.4f} ÷ 1.06 {M} 1 = **{real_ann * 100:.2f}%**. The [real rate of return calculator](/finance/real-return/) handles tax and inflation together.
''',
     replace=[('- Counting **revenue instead of profit** for business decisions.',
               '- Counting **revenue instead of profit** for business decisions.\n'
               '- **Leaving out income received during the period**, such as dividends, interest or rent, which understates the return.\n'
               '- **Averaging yearly returns instead of compounding.** Returns of +50% and then '
               + M + '50% average 0%, but 100 becomes 150 and then 75, a 25% loss.')],
     faq_add=[('Is annualized ROI the same as CAGR?',
               'Yes, when there is one amount invested at the start and one value at the end. Both are (final ÷ invested)^(1/years) ' + M + ' 1. With several deposits or withdrawals, use XIRR instead.'),
              ('How do I include dividends or rent in ROI?',
               f'Add the income received to the final value before calculating. {c(I0)} that grows to {c(F0)} and also pays {c(div_inc)} has a total ROI of {roi_inc * 100:.0f}%.')],
     min_words=600)

# ---------------------------------------------------------------- Savings goal
FV, P0, r, t = 50000.0, 5000.0, 0.07, 5.0
i = r / 12
n = 12 * t
grow0 = P0 * (1 + i) ** n
need = FV - grow0
Mreq = need * i / ((1 + i) ** n - 1)
assert abs(Mreq - 599.39) < 0.005 and abs(grow0 - 7088) < 1
deposits = Mreq * n
interest_total = FV - P0 - deposits
# months to goal with a set saving of 800
Ms = 800.0
n_months = math.log((FV * i + Ms) / (P0 * i + Ms)) / math.log(1 + i)
# start-of-month deposits
Mdue = Mreq / (1 + i)
# goal in today's money at 6% inflation
FVi = FV * 1.06 ** t
Mi = (FVi - grow0) * i / ((1 + i) ** n - 1)
# rate sensitivity
rates = [0.0, 0.04, 0.07, 0.10]
srow = ''
for rr in rates:
    if rr == 0:
        m = (FV - P0) / n
        tot_int = 0.0
    else:
        ii = rr / 12
        m = (FV - P0 * (1 + ii) ** n) * ii / ((1 + ii) ** n - 1)
        tot_int = FV - P0 - m * n
    srow += f"| {rr * 100:.0f}% | {c(m, 2)} | {c(m * n, 0)} | {c(tot_int, 0)} |\n"
# tax on interest at 30%
r_tax = 0.07 * 0.7
it_ = r_tax / 12
M_tax = (FV - P0 * (1 + it_) ** n) * it_ / ((1 + it_) ** n - 1)

edit('finance/savings-goal', date=U,
     intro=("A savings goal is a target amount you want by a set date, such as a deposit for a home, a car or an emergency fund. "
            "This savings goal calculator works out the monthly saving needed after counting what you already have and the interest it earns.\n\n"
            "Households, young earners and parents use it to turn a vague wish into a monthly number, "
            "and to see how much a longer timeline or a better rate reduces the effort."),
     phrase='savings goal calculator',
     body_add=f'''## Where the default answer comes from

For a goal of {c(FV)} in {t:.0f} years with {c(P0)} already saved at {r * 100:.0f}%:

- Monthly rate i = 0.07 ÷ 12 = {i:.6f}, and n = {n:.0f} months
- Current savings grow to {c(P0)} × (1 + i)^{n:.0f} = {c(grow0, 2)}
- The gap of {c(need, 2)} is met by monthly deposits of {c(need, 2)} × i ÷ ((1 + i)^{n:.0f} {M} 1) = **{c(Mreq, 2)}**
- You pay in {c(deposits, 0)} in total, and interest supplies the other {c(interest_total, 0)}

## Worked example: how long at a fixed saving?

If you can save {c(Ms)} a month instead, the months needed are ln((Goal × i + M) ÷ (P₀ × i + M)) ÷ ln(1 + i) = **{n_months:.1f} months**, about {n_months / 12:.1f} years. Press × on Time to goal and type {c(Ms)} as the monthly saving to see the same result.

## How the interest rate changes the monthly amount

Same goal, same {c(P0)} start and {t:.0f} years:

| Annual rate | Monthly saving | Total deposits | Interest earned |
|---|---|---|---|
{srow}
Over a 5 year horizon the rate matters less than the amount saved. The gap widens on longer goals.

## Goals set in today's money

Prices rise while you save. A goal that costs {c(FV)} today costs {c(FVi, 0)} in {t:.0f} years at 6% inflation. Saving for that figure needs **{c(Mi, 2)}** a month, not {c(Mreq, 2)}. The [inflation calculator](/finance/inflation/) gives the future cost to enter as the goal.

## Interest after tax

If the interest is taxed at 30% each year, the effective rate falls to {r_tax * 100:.1f}% and the monthly saving rises to {c(M_tax, 2)}. Use your after-tax rate for savings accounts and deposits.

## Common mistakes

- **Entering the monthly rate as the annual rate.** Type the yearly rate; the calculator divides by 12.
- **Planning for the price today.** Long goals need the inflated future cost, as shown above.
- **Assuming equity returns for a goal two years away.** A market fall just before the date cannot be recovered in time, so use a deposit rate for short goals.
- **Forgetting the timing of deposits.** The formula assumes deposits at the end of each month. Saving on payday at the start of the month needs slightly less: {c(Mdue, 2)} instead of {c(Mreq, 2)}.
- **Counting the emergency fund toward the goal.** Money that must stay available for emergencies should not be spent on the car or holiday.
''',
     faq_add=[('Does saving at the start of each month change the amount needed?',
               f'A little. Deposits at the start earn one extra month of interest, so the default goal needs {c(Mdue, 2)} a month instead of {c(Mreq, 2)}.'),
              ('Should I enter my goal in today\'s prices or future prices?',
               f'Use the future price for goals more than a year or two away. {c(FV)} today becomes {c(FVi, 0)} after {t:.0f} years of 6% inflation.')],
     min_words=600)

# ---------------------------------------------------------------- Inflation
C0, inf, tt = 100.0, 0.06, 10.0
F = C0 * (1 + inf) ** tt
pp = C0 / (1 + inf) ** tt
assert abs(F - 179.08) < 0.005 and abs(pp - 55.84) < 0.005
simple_wrong = C0 * (1 + inf * tt)
wrong_pp = C0 * (1 - inf) ** tt
# education goal
ed0, edr, edt = 20000.0, 0.08, 15
ed_f = ed0 * (1 + edr) ** edt
# average inflation between index values
cpi1, cpi2, yrs_i = 100.0, 150.0, 8
avg_inf = (cpi2 / cpi1) ** (1 / yrs_i) - 1
# doubling time table
drow = ''
for rr in [0.02, 0.03, 0.04, 0.05, 0.06, 0.08, 0.10]:
    exact = math.log(2) / math.log(1 + rr)
    drow += f"| {rr * 100:.0f}% | {exact:.1f} years | {70 / (rr * 100):.1f} years | {100 * (1 - 1 / (1 + rr) ** 10):.1f}% |\n"
assert abs(avg_inf - 0.0520) < 1e-4

edit('finance/inflation', date=U,
     intro=("Inflation is the general rise in prices over time, which means the same amount of money buys less each year. "
            "This inflation calculator shows what something will cost in future and what today's money will be worth in today's terms.\n\n"
            "Savers, retirees and financial planners use it to set realistic targets for goals such as education and retirement, "
            "and to check whether a salary rise or an investment return is really keeping up with prices."),
     phrase='inflation calculator',
     body_add=f'''## Why the rates compound

Inflation of {inf * 100:.0f}% a year for {tt:.0f} years is not a 60% rise. Each year's increase applies to the already higher price, so 100 becomes 100 × 1.06¹⁰ = **{F:.2f}**, a {F - 100:.2f}% rise. Simple addition would give only {simple_wrong:.0f}, which underestimates the future cost by {F - simple_wrong:.2f}.

## Worked example: a future education cost

A course costs {c(ed0)} today and education costs rise about {edr * 100:.0f}% a year. In {edt} years it will cost {c(ed0)} × 1.08¹⁵ = **{c(ed_f, 0)}**, more than three times today's price. That is the figure to plan for, and the [savings goal calculator](/finance/savings-goal/) turns it into a monthly saving.

## Worked example: average inflation between two years

If a price index stood at {cpi1:.0f} and {yrs_i} years later at {cpi2:.0f}, the average yearly inflation is ({cpi2:.0f} ÷ {cpi1:.0f})^(1/{yrs_i}) {M} 1 = **{avg_inf * 100:.2f}%**. Enter that rate here to project the same trend forward.

## How fast prices double

The exact doubling time is ln 2 ÷ ln(1 + rate). The rule of 70 is a quick mental shortcut:

| Inflation | Prices double in | Rule of 70 | Buying power lost in 10 years |
|---|---|---|---|
{drow}
## How inflation is measured

National statistics offices price a fixed basket of goods and services each month, weight each item by how much households spend on it and compare the total with a base year. The year-on-year change in that consumer price index is the headline inflation rate. Because the basket is an average, your own rate depends on what you buy: a renter with school fees may face a higher rate than a homeowner whose spending is mostly food.

## Common mistakes

- **Multiplying the rate by the years.** {inf * 100:.0f}% for {tt:.0f} years is {F - 100:.2f}%, not 60%.
- **Finding purchasing power with (1 {M} rate)ⁿ.** The correct division gives {pp:.2f}; using 0.94¹⁰ gives {wrong_pp:.2f}, which overstates the loss.
- **Using one high month as a long-run rate.** A single year-on-year figure can spike. For 10 to 30 year plans, use a multi-year average.
- **Comparing nominal returns with prices.** A 7% deposit at 6% inflation grows buying power by under 1% a year before tax.
- **Applying one country's inflation to costs in another currency.** Overseas education should use inflation in that country plus currency movements.
''',
     faq_add=[('How do I find the average inflation rate between two years?',
               f'Divide the later index or price by the earlier one, raise it to 1 ÷ years and subtract 1. An index going from {cpi1:.0f} to {cpi2:.0f} in {yrs_i} years averages {avg_inf * 100:.2f}% a year.'),
              ('What is the rule of 70 for inflation?',
               'Divide 70 by the inflation rate in percent to estimate the years for prices to double. At 6% it gives about 11.7 years, close to the exact 11.9 years.')],
     min_words=600)

# ---------------------------------------------------------------- Credit card payoff
B, apr, Mp = 5000.0, 0.20, 200.0
ic = apr / 12
nm = -math.log(1 - B * ic / Mp) / math.log(1 + ic)
I_tot = Mp * nm - B
assert abs(nm - 32.6) < 0.05 and abs(I_tot - 1522) < 1
first_int = B * ic
first_prin = Mp - first_int
eff = (1 + ic) ** 12 - 1


def sim_min(bal, a, pct=0.01, floor=25.0):
    m = 0
    paid = 0.0
    while bal > 0.005 and m < 2000:
        intr = bal * a / 12
        pay = min(max(intr + pct * bal, floor), bal + intr)
        bal = bal + intr - pay
        paid += pay
        m += 1
    return m, paid - 5000


mm, mint = sim_min(B, apr)
# payment needed to clear by a deadline
dlrow = ''
for mo in [12, 18, 24, 36, 48]:
    pay = B * ic / (1 - (1 + ic) ** (-mo))
    dlrow += f"| {mo} months | {c(pay, 2)} | {c(pay * mo - B, 0)} |\n"
# balance transfer 3% fee, 0% for 12 months
bt_fee = 0.03 * B
bt_pay = (B + bt_fee) / 12
n_same = -math.log(1 - B * ic / bt_pay) / math.log(1 + ic)
i_same = bt_pay * n_same - B
# high APR cards (monthly rate 3.5%)
hi = 0.42
nh = -math.log(1 - B * (hi / 12) / Mp) / math.log(1 + hi / 12)
ih = Mp * nh - B

edit('finance/credit-card-payoff', date=U,
     intro=("Credit card debt carries a high interest rate, so a balance paid off slowly can cost far more than the original purchases. "
            "This credit card payoff calculator shows how many months a fixed payment takes to clear the balance and the total interest.\n\n"
            "Anyone carrying a card balance, and people comparing a balance transfer or a debt plan, use it "
            "to choose a monthly payment and a realistic debt-free date."),
     phrase='credit card payoff calculator',
     body_add=f'''## What happens in the first month

At {apr * 100:.0f}% APR the monthly rate is {ic * 100:.3f}%. On the default {c(B)} balance:

- Interest in month one = {c(B)} × {ic:.5f} = **{c(first_int, 2)}**
- Of the {c(Mp)} payment, only **{c(first_prin, 2)}** reduces the balance
- Over {nm:.1f} months the payments total {c(Mp * nm, 0)}, of which {c(I_tot, 0)} is interest

As the balance falls, less of each payment goes to interest, which is why the last months clear the debt faster than the first.

## Worked example: the minimum payment trap

Suppose the minimum is the monthly interest plus 1% of the balance, with a floor of 25. On the same {c(B)} at {apr * 100:.0f}%, paying only that minimum takes **{mm} months** (about {mm / 12:.1f} years) and costs **{c(mint, 0)}** in interest. The fixed {c(Mp)} payment clears it in {nm:.1f} months for {c(I_tot, 0)}.

## Payment needed for a debt-free date

For {c(B)} at {apr * 100:.0f}% APR:

| Pay off within | Monthly payment | Total interest |
|---|---|---|
{dlrow}
## Worked example: a balance transfer

Moving the {c(B)} to a card with 0% for 12 months and a 3% fee adds {c(bt_fee)}. Clearing {c(B + bt_fee)} in 12 months needs {c(bt_pay, 2)} a month, so the total cost is the {c(bt_fee)} fee. Paying the same {c(bt_pay, 2)} on the original card takes {n_same:.1f} months and costs {c(i_same, 0)} in interest, so the transfer saves about {c(i_same - bt_fee, 0)}, but only if the balance is cleared before the offer ends.

## When the APR is much higher

Many cards, including most Indian cards that charge around 3.5% a month, have an APR near {hi * 100:.0f}%. At that rate the same {c(B)} balance with {c(Mp)} payments takes {nh:.1f} months and costs {c(ih, 0)} in interest, more than double the 20% case.

## Common mistakes

- **Still using the card for new purchases.** New spending is added to the balance, and the payoff date moves further away.
- **Reading APR as the yearly cost.** Interest is charged monthly, so {apr * 100:.0f}% APR is an effective {eff * 100:.2f}% a year.
- **Paying off the card with the emergency fund, then using the card again.** Keep a small cash buffer so the next surprise bill does not go back on the card.
- **Ignoring the balance transfer fee and the rate after the offer.** Any balance left when the 0% period ends goes back to the full rate.
- **Missing a payment date.** A late fee and, on many cards, a penalty rate can wipe out months of progress.
''',
     faq_add=[('How much of my first payment goes to interest?',
               f'Multiply the balance by APR ÷ 12. On {c(B)} at {apr * 100:.0f}% APR, {c(first_int, 2)} of the first payment is interest, so a {c(Mp)} payment reduces the balance by only {c(first_prin, 2)}.'),
              ('What is the effective annual rate of a 20% APR card?',
               f'Because interest compounds monthly, 20% APR works out to about {eff * 100:.2f}% a year if the balance is not paid down.')],
     min_words=600)

# ---------------------------------------------------------------- Break-even
FC, p, vc = 50000.0, 40.0, 15.0
cm = p - vc
q = FC / cm
R = q * p
assert q == 2000 and R == 80000
cmr = cm / p
# margin of safety and operating leverage at 2,600 units
qs = 2600
profit = (qs - q) * cm
dol = qs * cm / profit
# multi product
prods = [('A', 40, 15, 0.6), ('B', 70, 40, 0.3), ('C', 20, 12, 0.1)]
wcm = sum((pp_ - v) * s for _, pp_, v, s in prods)
q_mix = FC / wcm
q_mix_up = math.ceil(q_mix)
mrow = ''.join(f"| {nm_} | {pp_} | {v} | {pp_ - v} | {s * 100:.0f}% | {math.ceil(q_mix * s):,} |\n" for nm_, pp_, v, s in prods)
# variable cost sensitivity grid
vcs = [10, 15, 20, 25]
fcs = [40000, 50000, 60000]
grow_ = ''
for v in vcs:
    grow_ += f"| {v} | " + ' | '.join(f"{math.ceil(f_ / (p - v)):,}" for f_ in fcs) + ' |\n'

edit('finance/break-even', date=U,
     intro=("The break-even point is the level of sales at which total revenue equals total costs, so the business makes neither a profit nor a loss. "
            "This break-even calculator finds it in units and in revenue from fixed costs, price and variable cost.\n\n"
            "Founders, small business owners and finance students use it to test prices, plan sales targets "
            "and judge whether a new product or location can cover its costs."),
     phrase='break-even calculator',
     body_add=f'''## Contribution margin ratio

Each unit contributes {cm:.0f} out of a {p:.0f} price, a contribution margin ratio of {cm:.0f} ÷ {p:.0f} = {cmr * 100:.1f}%. Dividing fixed costs by that ratio gives the break-even revenue directly: {c(FC)} ÷ {cmr:.3f} = {c(FC / cmr)}, the same as {c(q)} units × {p:.0f}.

## Worked example: margin of safety and operating leverage

At expected sales of {c(qs)} units:

- Profit = ({c(qs)} {M} {c(q)}) × {cm:.0f} = **{c(profit)}**
- Margin of safety = {c(qs - q)} ÷ {c(qs)} = {(qs - q) / qs * 100:.0f}%
- Degree of operating leverage = total contribution ÷ profit = {c(qs * cm)} ÷ {c(profit)} = **{dol:.2f}**

An operating leverage of {dol:.2f} means a 10% rise in sales lifts profit by about {dol * 10:.1f}%, and a 10% fall cuts it by the same share. Businesses close to break-even have high leverage, so small swings in sales move profit a lot.

## Worked example: several products

Fixed costs of {c(FC)} are shared by three products sold in a steady mix:

| Product | Price | Variable cost | Contribution | Share of units | Units at break-even |
|---|---|---|---|---|---|
{mrow}
The weighted contribution is {wcm:.1f} per unit, so break-even is {c(FC)} ÷ {wcm:.1f} = {q_mix:,.1f}, rounded up to {c(q_mix_up)} units in total, split by the mix. If the mix shifts toward the low-margin product C, the break-even volume rises.

## Break-even units as costs change

Price fixed at {p:.0f}; units are rounded up because a part unit cannot be sold:

| Variable cost per unit | Fixed costs 40,000 | Fixed costs 50,000 | Fixed costs 60,000 |
|---|---|---|---|
{grow_}
Raising the variable cost from 15 to 25 increases break-even far more than adding 10,000 of fixed costs, because it shrinks the contribution on every unit.
''',
     replace=[('- **Assuming one product.** With several products, use a weighted average contribution margin.',
               '- **Assuming one product.** With several products, use a weighted average contribution margin, as in the several-products example below.\n'
               '- **Rounding break-even units down.** A result of 3,333.3 units means 3,334 must be sold to avoid a loss.')],
     faq_add=[('How do I find break-even for several products?',
               f'Work out a weighted average contribution per unit from the sales mix and divide fixed costs by it. With the three-product mix on this page the weighted contribution is {wcm:.1f}, so {c(FC)} of fixed costs needs {c(q_mix_up)} units in total.'),
              ('What is operating leverage?',
               f'It is total contribution divided by profit, and shows how strongly profit reacts to a change in sales. At {c(qs)} units in the default example it is {dol:.2f}, so a 10% change in sales moves profit by about {dol * 10:.1f}%.')],
     min_words=600)

print('done', len(__import__('inplace').DONE))
