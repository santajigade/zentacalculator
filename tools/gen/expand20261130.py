"""Part C expansion (2026-11-30): 30 engineering, electrical and electronics pages with a body under 800 words (priority list empty; featured, recently updated and the model page skipped). Assembled from six sections; edits applied in place by inplace.edit. Run once on the original files."""

# ======================================================================= SECTION _expand_c1.py
"""Expand (2026-11-30), section c1: mosfet-power-loss, battery-charge-time, strain-gauge, adc-resolution, rc-filter.
Every number is computed here from each page's default inputs and equations. Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-11-30'
MINUS = chr(0x2212)


def c(x, d=0):
    return f"{x:,.{d}f}"


def db(x, d=1):
    return f"{x:.{d}f}".replace('-', MINUS)


# ---------------------------------------------------------------- MOSFET power loss
I, V, Rth, Ta = 10.0, 24.0, 40.0, 40.0


def loss(rds_mohm, tsw_ns, f_khz, v=V):
    pc = I ** 2 * rds_mohm / 1000
    ps = 0.5 * v * I * tsw_ns * 1e-9 * f_khz * 1000
    return pc, ps, pc + ps


pa = loss(20, 100, 50)
assert abs(pa[2] - 2.6) < 1e-9
devs = [('A: 20 mΩ, 100 ns', 20, 100), ('B: 8 mΩ, 180 ns', 8, 180)]
mrow = ''
res = {}
for nm, r, t in devs:
    for fk in (50, 200):
        pc, ps, p = loss(r, t, fk)
        res[(nm[0], fk)] = p
        mrow += f"| {nm} | {fk} kHz | {pc:.2f} W | {ps:.2f} W | {p:.2f} W | {Ta + p * Rth:.0f} °C |\n"
assert res[('B', 50)] < res[('A', 50)] and res[('B', 200)] > res[('A', 200)]
# crossover frequency where both devices lose the same
# 2.0 + 0.5*24*10*100e-9*f = 0.8 + 0.5*24*10*180e-9*f
fx = (2.0 - 0.8) / (0.5 * 24 * 10 * (180e-9 - 100e-9))
ps12 = loss(20, 100, 50, 12)[1]

edit('electronics/mosfet-power-loss', date=U,
     before='## Measuring the real loss',
     body_add=f'''## Choosing between two MOSFETs

A lower R<sub>DS(on)</sub> part is usually a bigger die with more gate charge, so it switches more slowly from the same driver. Compare the default device with a larger one at 10 A, 24 V and 40 °C/W:

| Device | Frequency | Conduction | Switching | Total | T<sub>j</sub> |
|---|---|---|---|---|---|
{mrow}
At 50 kHz the 8 mΩ part runs {res[('A', 50)] - res[('B', 50)]:.2f} W cooler, but at 200 kHz it loses {res[('B', 200)] - res[('A', 200)]:.2f} W more than the default device. The two break even where the extra switching loss equals the conduction saving: (2.00 − 0.80) W ÷ (½ × 24 × 10 × 80 ns) = **{fx / 1000:.0f} kHz**. Below that the lower R<sub>DS(on)</sub> wins; above it the faster device does. Run both parts through the calculator at your real frequency before choosing on R<sub>DS(on)</sub> alone.
'''.replace('−', MINUS),
     faq_add=[('Does a lower supply voltage reduce MOSFET switching loss?',
               f'Yes, in proportion. Switching loss is ½ × V × I × t × f, so halving the bus from 24 V to 12 V with the same 10 A, 100 ns and 50 kHz cuts it from 0.60 W to {ps12:.2f} W. Conduction loss does not change, because it depends only on current and R<sub>DS(on)</sub>.')],
     min_words=800)

# ---------------------------------------------------------------- Battery charging time
# solar recharge of the default battery
C, s0, eta = 150.0, 0.5, 0.8
need = C * (1 - s0)
Ich, psh = 20.0, 5.0
day_ah = Ich * psh * eta
assert abs(need - 75) < 1e-9 and abs(day_ah - 80) < 1e-9
# series and parallel banks
t_ser = C * 0.8 / (15 * 0.8)
t_par_same = 2 * C * 0.8 / (15 * 0.8)
I_par = 2 * C * 0.8 / (10 * 0.8)
assert abs(t_ser - 10) < 1e-9 and abs(t_par_same - 20) < 1e-9 and abs(I_par - 30) < 1e-9
brow = ''
for nm, volt, cap, cur in (('One 12 V battery', 12, 150, 15), ('Two in series (24 V)', 24, 150, 15),
                           ('Two in parallel (12 V)', 12, 300, 15), ('Two in parallel (12 V)', 12, 300, 30)):
    t = cap * 0.8 / (cur * 0.8)
    brow += f"| {nm} | {volt} V | {cap} Ah | {cur} A | {t:.1f} h |\n"

edit('electronics/battery-charge-time', date=U,
     before='## Estimating the starting charge',
     body_add=f'''## Recharging from solar panels

A solar charge controller does not deliver its rated current all day. Take the default 150 Ah tubular battery discharged to 50% overnight and a controller that gives 20 A at midday. Using 5 peak sun hours as the equivalent full current period:

- Charge needed = 150 × (100% − 50%) = **{need:.0f} Ah**
- Charge stored in one day = 20 A × {psh:.0f} h × 0.8 = **{day_ah:.0f} Ah**

The bank just recovers in a clear day, with nothing to spare for cloudy weather or the absorption stage. A 30 A controller would store 120 Ah on the same day, enough margin to finish absorption before the sun drops.

## Series and parallel banks

Wiring batteries in series raises voltage but not Ah, so the charge time at a given current is unchanged. Wiring them in parallel doubles the Ah, so the same current takes twice as long. From 20% to 100% on flooded lead-acid:

| Bank | Voltage | Capacity | Charger current | Time |
|---|---|---|---|---|
{brow}
A 24 V bank needs a 24 V charger, not a bigger current; a parallel bank needs twice the current for the same time.
'''.replace('−', MINUS),
     faq_add=[('Does a parallel battery bank take longer to charge?',
               f'Yes, at the same charger current. Two 150 Ah batteries in parallel hold 300 Ah, so 15 A takes {t_par_same:.0f} h to go from 20% to 100% instead of {t_ser:.0f} h. You need about {I_par:.0f} A for the same 10 h. Two batteries in series charge in the same {t_ser:.0f} h, but at 24 V.')],
     min_words=800)

# ---------------------------------------------------------------- Strain gauge
Vex, GF = 10.0, 2.0
vq = Vex * 1 * GF * 1000e-6 / 4            # 5 mV at 1000 ue, quarter bridge
assert abs(vq - 0.005) < 1e-12
uv_per_ue = vq / 1000 * 1e6                # 5 uV per microstrain
# signal for 0 to 2000 ue into a 0 to 5 V ADC (bipolar needs offset; use 2000 ue full scale)
vfs = Vex * GF * 2000e-6 / 4
G = 5.0 / vfs
Rg = 50e3 / (G - 1)
assert abs(G - 500) < 1e-9
arow = ''
for bits in (12, 16, 24):
    lsb_in = 5.0 / 2 ** bits / G
    arow += f"| {bits} bit | {5.0 / 2 ** bits * 1e3:.4g} mV | {lsb_in * 1e6:.4g} µV | {lsb_in / (uv_per_ue * 1e-6):.4g} µε |\n"
# noise: 10 nV/rtHz amplifier over 10 Hz bandwidth, 1/f ignored
en = 10e-9 * math.sqrt(10 * 1.57)
ue_noise = en / (uv_per_ue * 1e-6)

edit('electronics/strain-gauge', date=U,
     before='## Lead wires and temperature',
     body_add=f'''## Sizing the amplifier and converter

The bridge output is far too small to feed an ADC directly. The default quarter bridge gives {uv_per_ue:.0f} µV per microstrain. To map 0 to 2,000 µε onto a 0 to 5 V converter input:

- Bridge output at 2,000 µε = 10 × 2 × 0.002 ÷ 4 = **{vfs * 1000:.0f} mV**
- Gain needed = 5 V ÷ {vfs * 1000:.0f} mV = **{G:.0f}**
- On an instrumentation amplifier with G = 1 + 50 kΩ ÷ R<sub>G</sub>, the gain resistor is 50,000 ÷ {G - 1:.0f} = **{Rg:.1f} Ω**

What one converter count then represents:

| ADC | LSB at 5 V | LSB referred to the bridge | Strain per count |
|---|---|---|---|
{arow}
A 16 bit converter already resolves far finer than the gauge can be trusted. Amplifier noise sets the real floor: 10 nV/√Hz over a 10 Hz bandwidth is about {en * 1e9:.0f} nV RMS, or {ue_noise:.3f} µε, while thermal drift and bonding quality usually limit practical accuracy to a few microstrain. Real systems also need to read compression, so the output is offset to mid scale and the usable range per polarity is half of the figures above.
''',
     faq_add=[('How much amplifier gain does a strain gauge bridge need?',
               f'Divide the ADC input range by the bridge output at maximum strain. A quarter bridge with GF 2 and 10 V excitation gives {vfs * 1000:.0f} mV at 2,000 µε, so a 5 V converter needs a gain of {G:.0f}; on an amplifier with G = 1 + 50 kΩ ÷ R<sub>G</sub> that is a {Rg:.1f} Ω gain resistor.')],
     min_words=800)

# ---------------------------------------------------------------- ADC resolution
# 4-20 mA pressure transmitter, 0 to 10 bar, read across 250 ohm into a 0 to 5 V ADC
Rb, span_bar = 250.0, 10.0
v_lo, v_hi = 0.004 * Rb, 0.020 * Rb
assert abs(v_lo - 1.0) < 1e-12 and abs(v_hi - 5.0) < 1e-12
prow = ''
for bits in (10, 12, 16):
    lsb = 5.0 / 2 ** bits
    used = (v_hi - v_lo) / lsb
    prow += f"| {bits} bit | {lsb * 1000:.4g} mV | {c(used)} | {span_bar / used * 1000:.3g} mbar |\n"
used12 = 4.0 / (5.0 / 4096)
# bits needed for a target resolution of 0.01 bar over 10 bar span using 80% of range
need_ratio = span_bar / 0.01 / 0.8
nbits = math.ceil(math.log2(need_ratio))
assert nbits == 11
# a 1 mbar requirement
nbits2 = math.ceil(math.log2(span_bar / 0.001 / 0.8))

edit('electronics/adc-resolution', date=U,
     before='## Oversampling for extra bits',
     body_add=f'''## Reading a 4 to 20 mA transmitter

A 0 to 10 bar pressure transmitter read across a 250 Ω resistor gives {v_lo:.0f} V at 4 mA and {v_hi:.0f} V at 20 mA. On a 0 to 5 V converter the bottom fifth of the range is never used, so only 80% of the codes carry the measurement:

| ADC | LSB | Counts across 4 to 20 mA | Pressure per count |
|---|---|---|---|
{prow}
On a 12 bit input one count is {span_bar / used12 * 1000:.2f} mbar, fine for a tank or line pressure. A leak test that has to see 1 mbar changes needs the 16 bit input.

## How many bits do you need?

Work backwards from the smallest change you must see: n = log₂(span ÷ resolution ÷ fraction of range used), rounded up. For 0.01 bar on the 10 bar transmitter above, 10 ÷ 0.01 ÷ 0.8 = 1,250 levels, so **{nbits} bits** is the minimum; for 1 mbar it is 12,500 levels and **{nbits2} bits**. Then add two or three bits for noise and ENOB loss, which is why 16 bit analog cards are the norm for precise process work.
''',
     faq_add=[('How many ADC bits do I need for a given resolution?',
               f'Use n = log₂(span ÷ required resolution ÷ fraction of range used), rounded up, then add 2 to 3 bits for noise. Seeing 0.01 bar on a 10 bar, 4 to 20 mA transmitter that uses 80% of a 0 to 5 V input needs 1,250 levels, so {nbits} bits minimum and 12 to 14 bits in practice.')],
     min_words=800)

# ---------------------------------------------------------------- RC filter
fs, fc_t, Cx = 10000.0, 1000.0, 10e-9
R_exact = 1 / (2 * math.pi * fc_t * Cx)
assert abs(R_exact - 15915.49) < 0.01
erow = ''
for nm, r in (('Exact', R_exact), ('E24: 16 kΩ', 16000.0), ('E12: 15 kΩ', 15000.0), ('E12: 18 kΩ', 18000.0)):
    fcx = 1 / (2 * math.pi * r * Cx)
    e = round((fcx / fc_t - 1) * 100, 1)
    es = '0.0%' if e == 0 else f"{e:+.1f}%".replace('-', MINUS)
    erow += f"| {nm} | {c(r)} Ω | {fcx:.1f} Hz | {es} |\n"
fc16 = 1 / (2 * math.pi * 16000 * Cx)
lo5, hi5 = 1 / (2 * math.pi * 16000 * 1.05 * Cx * 1.05), 1 / (2 * math.pi * 16000 * 0.95 * Cx * 0.95)
att_nyq = -10 * math.log10(1 + (fs / 2 / fc16) ** 2)
att_fs = -10 * math.log10(1 + ((fs - 100) / fc16) ** 2)
snr12 = 6.02 * 12 + 1.76
assert -15 < att_nyq < -13

edit('electronics/rc-filter', date=U,
     before='## Common mistakes',
     body_add=f'''## Designing with standard part values

Pick the capacitor first, because capacitors come in fewer values than resistors, then solve for R. For a 1 kHz anti-aliasing filter ahead of an ADC sampling at 10 kHz with a 10 nF C0G capacitor, R = 1 ÷ (2π × 1,000 × 10 nF) = {R_exact:,.0f} Ω. Rounding to a stock resistor:

| Choice | R | Cutoff | Error |
|---|---|---|---|
{erow}
The 16 kΩ E24 value is within 0.5%. With 5% tolerance on both parts, the cutoff can still land anywhere from {lo5:.0f} Hz to {hi5:.0f} Hz, so the rounding error is the smaller of the two problems.

## Is one RC enough for anti-aliasing?

At the 5 kHz Nyquist frequency this filter attenuates by only {db(att_nyq)} dB, and an interferer at 9.9 kHz, which aliases to 100 Hz, is cut by just {db(att_fs)} dB. A 12 bit converter has an ideal SNR of {snr12:.0f} dB, so a single pole leaves strong out of band signals far above the noise floor. Either sample much faster than the signal bandwidth and filter digitally, or use a higher order active filter such as a Sallen-Key stage.
'''.replace('−', MINUS),
     faq_add=[('How do I choose standard R and C values for a target cutoff?',
               f'Choose a stable capacitor value first, then calculate R = 1 ÷ (2π × f<sub>c</sub> × C) and round to the nearest stock resistor. For 1 kHz with 10 nF the exact value is {R_exact:,.0f} Ω; a 16 kΩ E24 resistor gives {fc16:.1f} Hz, an error of 0.5%.'),
              ('Is a single RC filter enough to stop ADC aliasing?',
               f'Usually not on its own. A 1 kHz RC ahead of a 10 kHz sampler attenuates only {abs(att_nyq):.1f} dB at the 5 kHz Nyquist frequency, far less than the {snr12:.0f} dB dynamic range of a 12 bit ADC. Oversample and filter digitally, or use a second or higher order active filter.')],
     min_words=800)

if __name__ == '__main__':
    from inplace import DONE
    print('done', DONE)

# ======================================================================= SECTION _expand_c2.py
"""Expand (2026-11-30), section c2: rc-phase-shift-oscillator, dbm-to-watts, air-core-inductor,
differential-amplifier, earthing-resistance. Every number is computed here. Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-11-30'
MINUS = chr(0x2212)
E24 = [1.0, 1.1, 1.2, 1.3, 1.5, 1.6, 1.8, 2.0, 2.2, 2.4, 2.7, 3.0, 3.3, 3.6, 3.9, 4.3, 4.7, 5.1, 5.6, 6.2, 6.8, 7.5, 8.2, 9.1]


def c(x, d=0):
    return f"{x:,.{d}f}"


def m_(x, d=1):
    return f"{x:,.{d}f}".replace('-', MINUS)


def e24(x):
    dec = 10 ** math.floor(math.log10(x))
    cands = [v * dec for v in E24] + [10 * dec]
    return min(cands, key=lambda v: abs(math.log(v / x)))


def rk(r):
    return f"{r/1e3:g} kΩ" if r < 1e6 else f"{r/1e6:g} MΩ"


# ---------------------------------------------------------------- RC phase shift oscillator
k6 = 2 * math.pi * math.sqrt(6)
f0 = 1 / (k6 * 10e3 * 10e-9)
assert abs(f0 - 649.747) < 0.01
rows = ''
for ft, C, cl in ((100, 100e-9, '100 nF'), (1000, 10e-9, '10 nF'), (5000, 4.7e-9, '4.7 nF'), (20000, 1e-9, '1 nF'), (50000, 470e-12, '470 pF')):
    R = 1 / (k6 * ft * C)
    Re = e24(R)
    fa = 1 / (k6 * Re * C)
    rows += f"| {c(ft)} Hz | {cl} | {c(R)} Ω | {rk(Re)} | {c(fa,1)} Hz | {rk(29*Re)} | {c(290*fa/1e3,0)} kHz |\n"
# adjustable version: fixed 1k + 10k pot per leg
fmax = 1 / (k6 * 1e3 * 10e-9)
fmin = 1 / (k6 * 11e3 * 10e-9)
edit('electronics/rc-phase-shift-oscillator', date=U, before='## Common mistakes', body_add=f'''## Component choices across the frequency range

Start from a capacitor that keeps R between roughly 1 kΩ and 100 kΩ, compute R, then round to E24. The last column is ten times the 29 f minimum gain bandwidth, the comfortable figure for the op-amp.

| Target | C per stage | Exact R | E24 R | Actual frequency | Minimum R<sub>f</sub> | Suggested GBW |
|---|---|---|---|---|---|---|
{rows}
Above about 20 kHz the GBW requirement climbs past what slow general purpose parts offer, and the op-amp phase lag pulls the frequency below the formula, so a phase shift oscillator is mostly an audio frequency circuit.

## Making the frequency adjustable

Frequency is inversely proportional to R, so a triple ganged potentiometer in the three legs tunes it. With a 1 kΩ fixed resistor plus a 10 kΩ pot per leg and 10 nF capacitors, the range runs from {c(fmin,1)} Hz to {c(fmax,1)} Hz, about 11 to 1. Because the third R is also the amplifier input resistor, the gain changes as the pot turns; buffer the ladder output with a follower and use a separate inverting stage of fixed gain 29 or more, so the amplitude stays steady across the range. Gang tracking error between the three tracks shifts the frequency and the required gain, which is why ganged versions usually need a little extra gain and firm amplitude limiting.

''', faq_add=[('Can I make an RC phase shift oscillator with adjustable frequency?',
               f'Yes, tune all three resistors together with a triple ganged pot. A 1 kΩ fixed resistor plus a 10 kΩ pot in each leg with 10 nF capacitors covers about {c(fmin,0)} Hz to {c(fmax,0)} Hz. Buffer the ladder so the amplifier gain does not change as the pot turns.')],
     min_words=800)

# ---------------------------------------------------------------- dBm to watts
k = 1.380649e-23
T = 290.0
kT_dbm = 10 * math.log10(k * T * 1000)
assert abs(kT_dbm - (-173.98)) < 0.01
nrows = ''
for lbl, B in (('1 Hz', 1), ('10 kHz (narrowband FM)', 1e4), ('200 kHz (FM broadcast)', 2e5), ('1 MHz', 1e6), ('20 MHz (Wi-Fi channel)', 20e6), ('100 MHz', 100e6)):
    nrows += f"| {lbl} | {m_(kT_dbm + 10*math.log10(B),1)} dBm |\n"
uv50 = 20 * math.log10(math.sqrt(1e-3 * 50) / 1e-6)
mv75 = 20 * math.log10(math.sqrt(1e-3 * 75) / 1e-3)
assert abs(uv50 - 106.99) < 0.01 and abs(mv75 - 48.75) < 0.01
vrows = ''
for d in (-100, -60, -30, 0, 20):
    vrows += f"| {m_(d,0)} dBm | {m_(d+uv50,1)} dBµV | {m_(d+mv75,1)} dBmV |\n"
nf, bw = 6.0, 20e6
floor = kT_dbm + 10 * math.log10(bw) + nf
sens = floor + 10.0
edit('electronics/dbm-to-watts', date=U, before='## Common mistakes', body_add=f'''## Thermal noise floor in dBm

Every receiver sees thermal noise of kTB, which at 290 K is {m_(kT_dbm,2)} dBm in each hertz of bandwidth. Adding 10 log₁₀(B) gives the floor for a real channel:

| Bandwidth | Noise floor at 290 K |
|---|---|
{nrows}
A receiver with a {nf:g} dB noise figure on a 20 MHz channel therefore has a floor of {m_(floor,1)} dBm, and if the demodulator needs 10 dB of signal to noise, the sensitivity is about {m_(sens,1)} dBm. This is why sensitivity figures always depend on the channel width and data rate quoted with them.

## dBm, dBµV and dBmV

EMC receivers report levels in dBµV and cable TV meters in dBmV, both voltage units. For a sine wave in a matched load, dBµV = dBm + {uv50:.2f} in 50 Ω and dBmV = dBm + {mv75:.2f} in 75 Ω:

| Power | 50 Ω level | 75 Ω level |
|---|---|---|
{vrows}
''', faq_add=[('How do I convert dBm to dBµV?',
               f'In a 50 Ω system add {uv50:.2f} dB: 0 dBm is {uv50:.1f} dBµV and {m_(-60,0)} dBm is {m_(-60+uv50,1)} dBµV. In 75 Ω, 0 dBm is {mv75:.2f} dBmV. The offset only holds for the impedance it was derived for.')],
     min_words=800)

# ---------------------------------------------------------------- Air core inductor
def wheeler(Dmm, lmm, N):
    d, l = Dmm / 25.4, lmm / 25.4
    return d * d * N * N / (18 * d + 40 * l)


L0 = wheeler(20, 30, 25)
assert abs(L0 - 6.309) < 0.001
brows = ''
for band, f in (('80 m amateur band', 3.6e6), ('40 m amateur band', 7.1e6), ('30 m amateur band', 10.12e6), ('20 m amateur band', 14.2e6), ('10 m amateur band', 28.5e6)):
    w = 2 * math.pi * f
    xl = w * L0 * 1e-6
    C = 1 / (w * w * L0 * 1e-6)
    brows += f"| {band} | {f/1e6:g} MHz | {c(xl,1)} Ω | {C*1e12:.1f} pF |\n"
C7 = 1 / ((2 * math.pi * 7.1e6) ** 2 * L0 * 1e-6) * 1e12
wrows = ''
for wd in (0.5, 0.71, 1.0, 1.5):
    N = math.floor(30 / (wd * 1.05))
    wrows += f"| {wd:g} mm | {N} | {wheeler(20, 30, N):.2f} µH | {N*math.pi*20/1000:.2f} m |\n"
edit('electronics/air-core-inductor', date=U, before='## Checking a wound coil', body_add=f'''## Using the default coil in a tuned circuit

The table gives the reactance of the default 6.309 µH coil and the capacitance that resonates with it at the centre of several HF bands, from X<sub>L</sub> = 2πfL and C = 1 ÷ ((2πf)² L):

| Band | Frequency | Reactance | Capacitance for resonance |
|---|---|---|---|
{brows}
The capacitance figure includes the coil's own self-capacitance and the strays of the layout, typically a few picofarads, so on the higher bands the tuning capacitor must be noticeably smaller than the value shown. At 28.5 MHz the required total is only a few picofarads, a sign that this coil has too many turns for that band.

## How many turns fit in 30 mm

Close winding leaves the turn count set by the wire size. Allowing about 5% for enamel and winding gaps on the 20 mm former:

| Wire diameter | Turns in 30 mm | Inductance | Wire length |
|---|---|---|---|
{wrows}
Thicker wire lowers the resistance and raises Q at RF, but it caps the inductance a given former can reach, so choose the former size and wire together.

''', faq_add=[('What capacitor resonates the default coil on the 40 m band?',
               f'For 6.309 µH at 7.1 MHz the total capacitance is 1 ÷ ((2πf)² L) = {C7:.1f} pF. Subtract a few picofarads for the coil self-capacitance and wiring when choosing the tuning capacitor.')],
     min_words=800)

# ---------------------------------------------------------------- Differential amplifier
kB = 1.380649e-23
Tk = 298.15
vn = lambda R: math.sqrt(4 * kB * Tk * R) * 1e9
Vin_p = 1.2 * 100 / 110
i_fb = (2.0 - Vin_p) / 100e3
assert abs(i_fb - 9.0909e-6) < 1e-9
srows = ''
for r1, r2 in ((1e3, 10e3), (10e3, 100e3), (100e3, 1e6)):
    Ios = 10e-9
    srows += f"| {rk(r1)} / {rk(r2)} | {rk(r1)} | {rk(r1+r2)} | {(2.0-Vin_p)/r2*1e6:.2f} µA | {vn(r1):.1f} nV/√Hz | {Ios*r2*1e3:.2f} mV |\n"
# loading example: 1k source on V2 side
Rs = 1e3
Vout_load = (100 / (11 + 100)) * 11 * 1.2 - 10 * 1.0  # R3 becomes 11k
Vout_load = 100 / (11 + 100) * (1 + 10) * 1.2 - 10 * 1.0
edit('electronics/differential-amplifier', date=U, before='## Common mistakes', body_add=f'''## Choosing the resistor scale

The same gain of 10 can be built from 1 kΩ and 10 kΩ or from 100 kΩ and 1 MΩ. The ratio fixes the gain; the scale decides loading, noise and offset. The table uses the default inputs, an op-amp input offset current of 10 nA and 25 °C.

| R₁ / R₂ | Load on V₁ | Load on V₂ | Feedback current | Noise of R₁ | Offset from 10 nA × R₂ |
|---|---|---|---|---|---|
{srows}
Low values load the sources and make the op-amp drive more current, while high values add Johnson noise and turn bias and offset currents into output error. The 10 kΩ and 100 kΩ pairing of the default circuit sits in the middle, which is why it appears in so many reference designs. Whatever scale is chosen, keep R₃ equal to R₁ and R₄ equal to R₂, because the balance between the two sides also cancels the bias current error.

## A source resistance on the V₂ side

A 1 kΩ source driving V₂ adds to R₃, making it 11 kΩ. The output becomes 100/111 × 11 × 1.2 − 10 = **{Vout_load:.4f} V**, an error of {abs(Vout_load-2)*1e3:.1f} mV, and the common-mode gain moves to {100/111*11-10:.4f}. The cure is either a source resistance far below R₃, or buffering both inputs, which is what an instrumentation amplifier does internally.

''', faq_add=[('What resistor values should I use for a gain of 10 differential amplifier?',
               'The ratio sets the gain, so 1 kΩ and 10 kΩ, 10 kΩ and 100 kΩ or 100 kΩ and 1 MΩ all give 10. The 10 kΩ and 100 kΩ pair is a common compromise: it loads the sources lightly while keeping resistor noise and offset current error small.')],
     min_words=800)

# ---------------------------------------------------------------- Earthing resistance
def rod(rho, L, d=0.016):
    return rho / (2 * math.pi * L) * (math.log(8 * L / d) - 1)


assert abs(rod(100, 3) - 33.5) < 0.05


def length_for(rho, Rt, d=0.016):
    lo, hi = 0.1, 2000.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if rod(rho, mid, d) > Rt:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


assert abs(length_for(100, 10) - 12.3) < 0.05
lrows = ''
for rho in (30, 50, 100, 300):
    cells = []
    for Rt in (10, 5, 1):
        Lr = length_for(rho, Rt)
        cells.append(f"{Lr:.1f} m" if Lr <= 60 else 'not practical')
    lrows += f"| {rho} Ω·m | " + ' | '.join(cells) + ' |\n'
Rdom = rod(30, 1.2)
Imax = 50 / 0.03
edit('electrical/earthing-resistance', date=U, before='## Common mistakes', body_add=f'''## Rod length needed for a target resistance

Solving the Dwight formula for length gives the depth a single 16 mm rod must reach. Anything beyond about 60 m is marked not practical, because that target needs a grid or many rods instead:

| Soil resistivity | 10 Ω | 5 Ω | 1 Ω |
|---|---|---|---|
{lrows}
Resistance falls only slightly faster than 1 ÷ L, so halving the target roughly doubles the depth. A 1 Ω substation target is reached with a mesh of buried conductors and many rods, never with one electrode.

## Second example: a domestic TT installation

A house supplied without a supplier earth uses a 1.2 m rod driven into moist clay of 30 Ω·m. The Dwight formula gives **{Rdom:.1f} Ω**. Under the IEC 60364 rule R<sub>A</sub> × I<sub>Δn</sub> ≤ 50 V, a 30 mA RCD tolerates up to {c(Imax)} Ω, so the rod passes with a wide margin, while a fuse alone could never clear a fault through it. Readings above about 200 Ω are usually treated as unstable in practice, because drying or frost can multiply them.

''', faq_add=[('What earth resistance does a TT installation with a 30 mA RCD need?',
               f'IEC 60364 requires R × IΔn ≤ 50 V, which allows up to {c(Imax)} Ω with a 30 mA RCD. Electricians usually aim for under 200 Ω, because higher readings can change a lot with the seasons.')],
     min_words=800)

# ======================================================================= SECTION _expand_c3.py
"""Expand (2026-11-30), section c3: thd, dp-level-range, sallen-key-low-pass, op-amp-integrator, uart-baud-rate-error.
Every number is computed here. Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-11-30'
MINUS = chr(0x2212)


def c(x, d=0):
    return f"{x:,.{d}f}"


def m(x, d=0):
    return c(x, d).replace('-', MINUS)


# ---------------------------------------------------------------- THD
# six-pulse drive with a 3% line reactor, harmonic currents in % of fundamental
I1 = 120.0
spec = [(5, 32.0), (7, 11.0), (11, 6.5), (13, 4.0), (17, 2.5), (19, 2.0)]
thd_d = math.sqrt(sum(p * p for _, p in spec))
irms = I1 * math.sqrt(1 + (thd_d / 100) ** 2)
IL = 200.0
tdd = thd_d * I1 / IL
thd4 = math.sqrt(sum(p * p for h, p in spec if h <= 13))
srow = ''
for h, p in spec:
    srow += f"| {h}th | {p:g}% | {I1*p/100:.1f} A | {p*p/thd_d**2*100:.1f}% |\n"
assert 34 < thd_d < 35
# IEEE 519-2014 table 2 (120 V to 69 kV): Isc/IL ratio, h<11 limit, TDD limit
lim = [('Under 20', 4.0, 5.0), ('20 to 50', 7.0, 8.0), ('50 to 100', 10.0, 12.0), ('100 to 1,000', 12.0, 15.0), ('Over 1,000', 15.0, 20.0)]
lrow = ''.join(f"| {r} | {a:g}% | {b:g}% |\n" for r, a, b in lim)
# triplen neutral current: LED lighting, 3rd harmonic 60% on each phase of 40 A fundamental
ph1, p3 = 40.0, 0.60
iphase = ph1 * math.sqrt(1 + p3 ** 2)
ineu = 3 * ph1 * p3
assert abs(ineu / iphase - 1.543) < 0.001

edit('electrical/thd', date=U, before='## Common mistakes',
     body_add=f'''## Second example: drive current and the IEEE 519 check

A 6-pulse drive with a 3% line reactor draws a {I1:g} A fundamental with this current spectrum, read from an analyser:

| Harmonic | % of fundamental | Current | Share of the squared sum |
|---|---|---|---|
{srow}
- Current THD = √(sum of the squares) = **{thd_d:.1f}%**
- True RMS current = {I1:g} × √(1 + {thd_d/100:.3f}²) = **{irms:.1f} A**
- With a maximum demand current of {IL:g} A, TDD = {thd_d:.1f}% × {I1:g} ÷ {IL:g} = **{tdd:.1f}%**

The calculator has no 17th or 19th input, but a quick check shows why they matter less here: the 5th to 13th alone give {thd4:.1f}%, so the two higher orders add only {thd_d-thd4:.1f} points. Check the result against the current limits of IEEE 519-2014 for 120 V to 69 kV systems:

| I<sub>SC</sub> ÷ I<sub>L</sub> at the PCC | Individual odd harmonic below the 11th | TDD |
|---|---|---|
{lrow}
On a stiff bus with a ratio of 50 to 100 the {tdd:.1f}% TDD passes, but the 5th harmonic at {32*I1/IL:.1f}% of demand current exceeds the 10% individual limit, so a 5th harmonic trap or an active filter would still be needed.

## Triplen harmonics in the neutral

The 3rd, 9th and 15th harmonics of the three phases are in phase with each other, so they add in the neutral instead of cancelling. An LED lighting panel drawing {ph1:g} A fundamental per phase with a 3rd harmonic of {p3*100:g}% has a phase RMS of {iphase:.1f} A, but a neutral current of 3 × {ph1*p3:g} = **{ineu:.0f} A**, {ineu/iphase*100:.0f}% of the phase current. This is why lighting and IT feeders often use a neutral sized at 1.5 to 2 times the phase conductor.

''', faq_add=[('How much current flows in the neutral when loads produce 3rd harmonics?',
               f'On a balanced three-phase feeder the triplen harmonic currents add arithmetically, so the neutral carries three times the 3rd harmonic phase current. With {ph1:g} A fundamental and a {p3*100:g}% 3rd harmonic on each phase, the phase current is {iphase:.1f} A and the neutral carries {ineu:.0f} A.')],
     min_words=800)

# ---------------------------------------------------------------- DP level range
sgp, Hm, h0, sgf, dseal = 0.80, 3000.0, 500.0, 0.93, 3500.0
LRV = sgp * h0 - sgf * dseal
URV = sgp * (h0 + Hm) - sgf * dseal
assert abs(LRV - (-2855)) < 1e-9 and abs(URV - (-455)) < 1e-9
span = URV - LRV
# defaults: open tank SG1, H 3000, h0 500; transmitter 800 mm below the HP tap
drop = 800.0
L2, U2 = 1.0 * (h0 + drop), 1.0 * (h0 + drop + Hm)
# mA table for the defaults
trow = ''
for pct in (0, 25, 50, 75, 100):
    lev = Hm * pct / 100
    dp = 1.0 * (h0 + lev)
    ma = 4 + 16 * (dp - 500) / 3000
    trow += f"| {pct}% | {c(lev)} mm | {c(dp)} mmH₂O | {dp*0.0980665:.1f} mbar | {ma:.2f} mA |\n"

edit('engineering/dp-level-range', date=U, before='## Common mistakes',
     body_add=f'''## Second example: remote diaphragm seals on a closed tank

A closed solvent tank (SG {sgp:.2f}) has two remote diaphragm seals filled with silicone oil of SG {sgf:.2f}. The seals are {c(dseal)} mm apart vertically, the minimum level is {c(h0)} mm above the lower seal and the measuring span is {c(Hm)} mm. The upper capillary is full of fill fluid, so it acts exactly like a wet leg of {c(dseal)} mm at SG {sgf:.2f}:

- LRV = {sgp:.2f} × {c(h0)} − {sgf:.2f} × {c(dseal)} = **{m(LRV)} mmH₂O**
- URV = {sgp:.2f} × {c(h0+Hm)} − {sgf:.2f} × {c(dseal)} = **{m(URV)} mmH₂O**
- Span = {sgp:.2f} × {c(Hm)} = **{c(span)} mmH₂O**

Enter the fill fluid SG and the seal separation as the wet-leg values. The capillary length does not matter, only the vertical distance between the two diaphragms; the transmitter's own mounting height cancels because both capillaries drop to it.

## Transmitter mounted below the HP tap

Transmitters are often mounted at grade, below the tap, so the HP impulse line fills with process liquid. That liquid adds a constant head. With the default open tank and the transmitter {c(drop)} mm below the tap, measure h₀ from the transmitter instead: LRV = {c(L2)} mmH₂O and URV = {c(U2)} mmH₂O, while the span stays {c(Hm)} mmH₂O. Forgetting the drop makes the indicated level {c(drop)} mm too high at every point.

## Output at each level for the default range

| Level above minimum | Level | DP at transmitter | DP | Output |
|---|---|---|---|---|
{trow}
Use these points for a five-point check of the loop from transmitter to DCS display.

''', faq_add=[('What if the DP transmitter is mounted below the HP tap?',
               f'The liquid in the HP impulse line adds SG × drop to both LRV and URV, so measure h₀ from the transmitter diaphragm instead of the tap. For water and a transmitter {c(drop)} mm below the tap, the default range becomes {c(L2)} to {c(U2)} mmH₂O with the same {c(Hm)} mmH₂O span.')],
     min_words=800)

# ---------------------------------------------------------------- Sallen-Key low-pass
# 4th order Butterworth at 1 kHz from two equal-resistor stages, C2 = 10 nF
f0 = 1000.0
qs = [1 / (2 * math.cos(math.pi / 8)), 1 / (2 * math.cos(3 * math.pi / 8))]
assert abs(qs[0] - 0.5412) < 1e-4 and abs(qs[1] - 1.3066) < 1e-4
E12 = [1.0, 1.2, 1.5, 1.8, 2.2, 2.7, 3.3, 3.9, 4.7, 5.6, 6.8, 8.2]
C2 = 10e-9
srow = ''
for i, q in enumerate(qs, 1):
    ratio = 4 * q * q
    c1 = ratio * C2
    dec = 10 ** math.floor(math.log10(c1))
    c1e = min((v * dec for v in E12 + [10.0]), key=lambda v: abs(math.log(v / c1)))
    qa = 0.5 * math.sqrt(c1e / C2)
    R = 1 / (2 * math.pi * f0 * math.sqrt(c1e * C2))
    srow += f"| Stage {i} | {q:.4f} | {ratio:.4f} | {c1*1e9:.2f} nF | {c1e*1e9:g} nF | {qa:.4f} | {R/1000:.2f} kΩ |\n"
grow = ''
for k in (0.5, 1, 2, 4, 10):
    H = 1 / math.sqrt(1 + k ** 8)
    H2 = 1 / math.sqrt(1 + k ** 4)
    grow += f"| {k:g} f₀ | {c(k*f0)} Hz | {20*math.log10(H2):.2f} dB | {20*math.log10(H):.2f} dB |\n"

edit('electronics/sallen-key-low-pass', date=U, before='## Common mistakes',
     body_add=f'''## Designing a fourth-order Butterworth filter

When 40 dB per decade is not steep enough, cascade two unity-gain stages with the same f₀ but different Q values. A fourth-order Butterworth needs Q = {qs[0]:.4f} and Q = {qs[1]:.4f}. For f₀ = 1 kHz with C₂ = 10 nF in both stages and equal resistors, pick C₁ = 4Q² × C₂, round it to an E12 value and then solve R for the exact frequency:

| Stage | Target Q | C₁ ÷ C₂ | Ideal C₁ | E12 C₁ | Actual Q | R₁ = R₂ |
|---|---|---|---|---|---|---|
{srow}
Run each stage through the calculator with its own parts to confirm f₀ and Q. Rounding the capacitor moves Q by a few percent, which changes the knee far less than the resistor tolerance does.

| Frequency | Value | Second order Butterworth | Fourth order Butterworth |
|---|---|---|---|
{grow}
The fourth-order filter gives the same −3 dB point but twice the attenuation in dB above it, at the cost of one more op-amp and four more parts.

''', faq_add=[('In which order should I cascade the stages of a higher-order Sallen-Key filter?',
               f'Put the low-Q stage first and the high-Q stage last. The Q = {qs[1]:.4f} stage has gain peaking near f₀, so placing it first can clip large signals in the following stage, while placing it last also filters out less of its own noise. The overall response is the same either way for small signals.')],
     min_words=800)

# ---------------------------------------------------------------- Op-amp integrator
# dual-slope ADC
Ri, Ci = 100e3, 100e-9
RC = Ri * Ci
T1, Vx, Vref = 0.020, 0.75, 2.0
Vpk = Vx * T1 / RC
T2 = T1 * Vx / Vref
assert abs(Vpk - 1.5) < 1e-12 and abs(T2 - 0.0075) < 1e-12
fclk = 1e6
counts = T2 * fclk
# Rf choice
R0, C0 = 10e3, 100e-9
rf_rows = ''
for Rf in (100e3, 1e6, 10e6):
    fl = 1 / (2 * math.pi * Rf * C0)
    rf_rows += f"| {Rf/1e3:,.0f} kΩ | {Rf/R0:,.0f} | {fl:.3f} Hz | {1+Rf/R0:,.0f} mV |\n"

edit('electronics/op-amp-integrator', date=U, before='## Common mistakes',
     body_add=f'''## Second example: the integrator in a dual-slope ADC

Bench multimeters convert with an integrator. With R = 100 kΩ and C = 100 nF (RC = {RC*1000:g} ms), the unknown input of {Vx} V is integrated for a fixed T₁ = {T1*1000:g} ms, exactly one 50 Hz mains cycle, so hum averages to zero:

- Output after T₁ = {Vx} × {T1*1000:g} ms ÷ {RC*1000:g} ms = **{Vpk:.2f} V**
- The input is then switched to a {Vref:g} V reference of opposite polarity, which ramps the output back to zero in T₂ = T₁ × V<sub>in</sub> ÷ V<sub>ref</sub> = **{T2*1000:.1f} ms**
- A 1 MHz counter records {counts:,.0f} counts, which reads directly as {Vx} V on a 2 V scale

R and C cancel out of the result, because the same integrator makes both slopes. Only the reference and the clock need to be accurate, which is why the method suits low-cost precision meters.

## Choosing the resistor across the capacitor

For the default R = 10 kΩ and C = 100 nF, a feedback resistor R<sub>f</sub> sets a DC gain and a low corner below which the circuit stops integrating. The last column is the output error from a 1 mV input offset:

| R<sub>f</sub> | DC gain | Integrating above | Output error from 1 mV offset |
|---|---|---|---|
{rf_rows}
Choose R<sub>f</sub> so the corner sits at least ten times below the lowest signal frequency, then accept the offset error that results, or trim it out.

''', faq_add=[('Why does a dual-slope ADC integrate for 20 ms?',
               'Integrating for a whole number of mains cycles averages any 50 Hz hum to zero, so 20 ms rejects 50 Hz pickup and 100 ms rejects both 50 Hz and 60 Hz. The conversion is slow, but noise rejection at mains frequency is very high.'),
              ('What value of feedback resistor should I put across the integrator capacitor?',
               f'Pick R<sub>f</sub> so that 1/(2πR<sub>f</sub>C) is at least ten times below the lowest frequency you need to integrate. With C = 100 nF, R<sub>f</sub> = 1 MΩ gives a corner of {1/(2*math.pi*1e6*100e-9):.2f} Hz and a DC gain of 100 when R is 10 kΩ.')],
     min_words=800)

# ---------------------------------------------------------------- UART baud rate error
bits = 10  # 8-N-1
brow = ''
for b in (9600, 19200, 57600, 115200, 460800, 921600):
    bt = 1e6 / b
    brow += f"| {c(b)} | {bt:.2f} µs | {bt*bits:.1f} µs | {c(b/bits)} |\n"
assert abs(1e6 / 115200 - 8.68) < 0.01
hrow = ''
for b in (250000, 500000, 921600, 1000000, 2000000):
    cells = []
    for fc_ in (16e6, 48e6):
        N = max(1, round(fc_ / (16 * b)))
        e = (fc_ / (16 * N) - b) / b * 100
        cells.append(f"N = {N}, {e:+.2f}%")
    hrow += f"| {c(b)} | {cells[0]} | {cells[1]} |\n"
t1k = 1024 * bits / 115200 * 1000

edit('electronics/uart-baud-rate-error', date=U, before='## Common mistakes',
     body_add=f'''## Throughput and timing at common baud rates

An 8-N-1 frame carries 8 data bits in 10 bit times (start, 8 data, stop), so only 80% of the baud rate is payload:

| Baud rate | Bit time | Character time | Bytes per second |
|---|---|---|---|
{brow}
Sending a 1,024 byte block at 115,200 baud therefore takes {t1k:.1f} ms even with no gaps between characters. Adding parity or a second stop bit makes the frame 11 bits and cuts throughput by another 9%.

## High baud rates need a whole-number divisor

Above about 230,400 baud the divisor becomes small, so each step changes the rate a lot. With 16× oversampling:

| Baud rate | 16 MHz clock | 48 MHz clock |
|---|---|---|
{hrow}
Rates such as 250,000, 500,000 and 1,000,000 suit binary clocks, which is why DMX512 uses 250,000 baud. For 921,600 baud a fractional divider or a crystal that is a multiple of 1.8432 MHz is the practical answer.

''', faq_add=[('How many bytes per second does 115,200 baud carry?',
               f'With 8-N-1 framing each byte takes 10 bit times, so 115,200 baud carries at most {c(115200/bits)} bytes per second. A 1,024 byte block needs {t1k:.1f} ms, and parity or two stop bits reduce the rate by a further 9%.')],
     min_words=800)

# ======================================================================= SECTION _expand_c4.py
"""Expand (2026-11-30), section c4: antenna-length, generator-power-angle, inductor-al-value, pcb-trace-width, mass-flow-rate.
Every number is computed here from each page's default inputs and equations. Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-11-30'
C0 = 299792458.0


def c(x, d=0):
    return f"{x:,.{d}f}"


# ---------------------------------------------------------------- Antenna length: ground plane sizing
grow = ''
for nm, f in (('ISM 433 MHz', 433.92e6), ('LoRa 868 MHz', 868e6), ('ISM 915 MHz', 915e6), ('2.4 GHz', 2440e6)):
    lam = C0 / f
    grow += f"| {nm} | {lam*0.25*0.95*100:.2f} cm | {lam*0.25*100:.2f} cm | {lam*0.5*100:.1f} cm |\n"
lam868 = C0 / 868e6
whip868 = 0.25 * lam868 * 0.95
rad868 = 0.25 * lam868
assert abs(whip868 * 100 - 8.20) < 0.01
# 45 degree drooping radials, same length
edit('electronics/antenna-length', date=U, before='## Practical placement',
     body_add=f'''## Sizing the ground plane for a whip

A quarter-wave whip only works as well as the ground under it. As a rule, each radial or the ground plane radius should be at least a quarter of a free-space wavelength, so the plane spans about half a wavelength:

| Band | Whip (k = 0.95) | Minimum radial or plane radius | Minimum plane diameter |
|---|---|---|---|
{grow}
For an 868 MHz LoRa node the whip is {whip868*100:.2f} cm and four radials of {rad868*100:.2f} cm complete it. On a small gateway box where a full plane will not fit, the metal lid of the enclosure or a copper pour on the PCB of that size does the same job. A plane much smaller than this raises the resonant frequency and lets the coax shield radiate, which shows up as SWR that changes when you touch the cable.

''', faq_add=[('How big should the ground plane be for a quarter-wave whip?',
               f'Each radial, or the radius of a solid plane, should be at least a quarter of a free-space wavelength. At 868 MHz that is about {rad868*100:.1f} cm, so a plane roughly {lam868*50:.0f} cm across.')],
     min_words=800)

# ---------------------------------------------------------------- Generator power angle: synchronising power
E, V, X = 12e3, 11e3, 10.0
Pm = E * V / X
d0 = math.radians(20)
Ps = Pm * math.cos(d0)
assert abs(Ps / 1e6 - 12.404) < 0.001
Psd = Ps * math.pi / 180
srow = ''
for dg in (10, 20, 30, 45, 60, 75, 90):
    p = Pm * math.cos(math.radians(dg))
    srow += f"| {dg}° | {p/1e6:.2f} MW/rad | {p*math.pi/180/1e6:.3f} MW/deg |\n"
edit('electrical/generator-power-angle', date=U, before='## In practice',
     body_add=f'''## Synchronising power: how stiff the machine is

The slope of the power angle curve, P<sub>s</sub> = dP/dδ = P<sub>max</sub> × cos δ, tells you how strongly the generator pulls back into step after a small disturbance. At the default 20°:

- P<sub>s</sub> = 13.2 × cos 20° = **{Ps/1e6:.2f} MW per radian**
- In degrees, {Ps/1e6:.2f} × π ÷ 180 = **{Psd/1e6:.3f} MW per degree**

So if a load swing advances the rotor by 1°, an extra {Psd/1e6*1000:.0f} kW of electrical power appears to oppose it.

| δ | Synchronising power | Per degree |
|---|---|---|
{srow}
The restoring force fades as the angle grows and reaches zero at 90°, which is exactly why the pull-out point is unstable. Operating at 30° keeps about 87% of the stiffness available at 0°; at 60° only half is left.

''', faq_add=[('What is the synchronising power coefficient?',
               f'It is the slope dP/dδ = P_max × cos δ, the extra power per unit of extra load angle. For the default machine at 20° it is {Ps/1e6:.2f} MW per radian, about {Psd/1e6:.3f} MW per degree, and it falls to zero at 90°.')],
     min_words=800)

# ---------------------------------------------------------------- Inductor AL: stacking cores
AL, L = 250e-9, 150e-6
AL2 = 2 * AL
N2 = math.sqrt(L / AL2)
N2r = math.ceil(N2)
L2 = AL2 * N2r ** 2
N1 = math.ceil(math.sqrt(L / AL))
assert N1 == 25 and N2r == 18
assert abs(L2 * 1e6 - 162.0) < 0.01
saving = 1 - N2r / N1
# same 1 A peak flux on doubled area: B = L I / (N Ae)
Ae = 25e-6
B1 = AL * N1 ** 2 * 1.0 / (N1 * Ae)
B2 = L2 * 1.0 / (N2r * 2 * Ae)
edit('electronics/inductor-al-value', date=U, before='## Common mistakes',
     body_add=f'''## Stacking two cores

When one toroid needs too many turns to fit its window, stack two identical cores and wind them as one. The effective area doubles while the magnetic path length stays the same, so A<sub>L</sub> roughly doubles to **{AL2*1e9:.0f} nH/N²**.

- N = √(150 µH ÷ {AL2*1e9:.0f} nH) = **{N2:.2f}**, so wind **{N2r} turns**
- L = {AL2*1e9:.0f} nH × {N2r}² = **{L2*1e6:.1f} µH**

That is {saving*100:.0f}% fewer turns than the 25 needed on one core, with a shorter, lower resistance winding. Flux density falls too: at 1 A peak, B drops from {B1:.3f} T on one core to {B2:.3f} T on the pair, so with a 0.3 T limit the winding carries about {0.3/B2:.2f} A peak instead of {0.3/B1:.2f} A before saturating. Tape the cores together so they cannot shift, because an accidental gap between them lowers A<sub>L</sub>.

''', faq_add=[('What happens to the AL value if I stack two cores?',
               f'It roughly doubles, because the core area doubles while the path length does not change. Two 250 nH/N² toroids act like one {AL2*1e9:.0f} nH/N² core, so 150 µH needs {N2r} turns instead of 25.')],
     min_words=800)

# ---------------------------------------------------------------- PCB trace width: peak vs RMS


def width_mm(I, dT=10.0, oz=1.0, k=0.048):
    A = (I / (k * dT ** 0.44)) ** (1 / 0.725)
    return A / (1.378 * oz) * 0.0254


assert abs(width_mm(3) - 1.37) < 0.005
Ipk = 6.0
trow = ''
for D in (1.0, 0.75, 0.5, 0.25, 0.1):
    irms = Ipk * math.sqrt(D)
    trow += f"| {D*100:.0f}% | {irms:.2f} A | {width_mm(irms):.2f} mm |\n"
w_pk = width_mm(Ipk)
w_q = width_mm(Ipk * math.sqrt(0.25))
edit('electronics/pcb-trace-width', date=U, before='## Checking a built board',
     body_add=f'''## Pulsed loads: size on RMS current

Heating depends on I²R averaged over time, so a trace carrying pulses should be sized on the RMS current, not the peak. For a rectangular pulse of peak I<sub>pk</sub> and duty cycle D, I<sub>rms</sub> = I<sub>pk</sub> × √D. A 6 A solenoid or motor drive pulse on an outer 1 oz layer with a 10 °C rise:

| Duty cycle | RMS current | Width needed |
|---|---|---|
{trow}
At 25% duty the trace needs {w_q:.2f} mm instead of the {w_pk:.2f} mm a continuous 6 A would demand. This only holds when the pulses are short compared with the trace's thermal time constant, a few seconds for typical copper; a pulse lasting tens of seconds heats the trace as if it were continuous. Voltage drop is still set by the peak, so a narrow trace can starve a load during each pulse even when it runs cool.

''', faq_add=[('Should I size a PCB trace for peak or RMS current?',
               f'For heating, size it for the RMS current, as long as pulses are short. A 6 A pulse at 25% duty is 3 A RMS and needs about {w_q:.2f} mm on an outer 1 oz layer for a 10 °C rise. Check voltage drop at the peak current.'),
              ('Can a short trace be narrower than the calculator says?',
               'A very short neck of a few millimetres runs cooler than the formula predicts because the pads and planes at each end pull heat away. The width from IPC-2221 assumes a long trace, so treat short necks as a small, local exception and keep the rest at full width.')],
     min_words=800)

# ---------------------------------------------------------------- Mass flow rate: slurry
Qs, rho_m, rho_s, rho_w = 80.0, 1350.0, 2650.0, 998.0
Cv = (rho_m - rho_w) / (rho_s - rho_w)
m_tot = rho_m * Qs
m_sol = Cv * rho_s * Qs
m_w = (1 - Cv) * rho_w * Qs
assert abs(m_tot - (m_sol + m_w)) < 1e-6
Cw = m_sol / m_tot
assert abs(Cv - 0.21308) < 1e-4
# two streams at different temperatures
m_a, m_b = 30.0 * 998.0, 20.0 * 965.3
edit('engineering/mass-flow-rate', date=U, before='## How mass flow is measured',
     body_add=f'''## Slurry example: solids mass flow

Mining and dredging lines measure a slurry's volume flow with a magnetic meter and its density with a nuclear or Coriolis densitometer, then work out how much solid is being moved. For {Qs:.0f} m³/h of sand slurry at {rho_m:,.0f} kg/m³, with sand at {rho_s:,.0f} kg/m³ in water at {rho_w:.0f} kg/m³:

- Total mass flow = {rho_m:,.0f} × {Qs:.0f} = **{m_tot/1000:.1f} t/h**
- Volume fraction of solids = ({rho_m:,.0f} − {rho_w:.0f}) ÷ ({rho_s:,.0f} − {rho_w:.0f}) = **{Cv:.4f}**
- Solids mass flow = {Cv:.4f} × {rho_s:,.0f} × {Qs:.0f} = **{m_sol/1000:.2f} t/h**, or {Cw*100:.1f}% of the total by mass

A 1% error in the density reading ({rho_m*0.01:.1f} kg/m³) shifts the solids figure by about {rho_m*0.01/(rho_s-rho_w)*rho_s*Qs/m_sol*100:.1f}%, because the solids are found from a small difference between two densities.

''', faq_add=[('How do I get the solids mass flow of a slurry?',
               f'Find the solids volume fraction from densities, (ρ_slurry − ρ_liquid) ÷ (ρ_solid − ρ_liquid), then multiply by the solid density and the volume flow. 80 m³/h at 1,350 kg/m³ of sand in water carries about {m_sol/1000:.1f} t/h of sand.'),
              ('Can I add mass flows from lines at different temperatures?',
               f'Yes. Mass is conserved, so 30 m³/h of water at 20 °C ({m_a:,.0f} kg/h) and 20 m³/h at 90 °C ({m_b:,.0f} kg/h) give {m_a+m_b:,.0f} kg/h combined. Adding the volumes would be wrong because the mixture density is neither of the two.')],
     min_words=800)

print('c4 done')

# ======================================================================= SECTION _expand_c5.py
"""Expand (2026-11-30), section c5: generator-frequency, voltage-divider, line-phase-voltage, gas-flow-correction, energy-meter-constant.
Every number is computed here. Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-11-30'
S3 = math.sqrt(3)


def c(x, d=0):
    return f"{x:,.{d}f}"


# ---------------------------------------------------------------- Generator frequency
rows = ''
for p, typ in ((2, 'Turbo generator'), (4, 'Diesel genset'), (6, 'Medium speed engine'), (12, 'Gas engine, hydro'), (48, 'Low head hydro')):
    df = p / 120
    n50 = 120 * 50 / p
    dn = 0.5 / df  # rpm change for 0.5 Hz
    rows += f"| {p} | {df:.4f} Hz | {c(n50, 1)} rpm | {dn:.2f} rpm |\n"
assert abs(4 / 120 - 0.0333) < 1e-3
V60, kva60 = 480.0, 500.0
V50 = V60 * 50 / 60
kva50 = kva60 * V50 / V60
I_rated = kva60 * 1000 / (S3 * V60)
assert abs(V50 - 400) < 1e-9 and abs(kva50 - 416.67) < 0.01
edit('electrical/generator-frequency', date=U, before='## Common mistakes', body_add=f'''## How much one rpm moves the frequency

Rearranging the formula, each rpm of speed changes the frequency by P ÷ 120 Hz. A slow machine with many poles is therefore far more sensitive to small speed errors than a two pole turbo set:

| Poles | Frequency change per rpm | Speed for 50 Hz | Speed change for a 0.5 Hz shift |
|---|---|---|---|
{rows}
A governor that holds a 4 pole genset within ±7.5 rpm keeps it inside ±0.25 Hz, while a 48 pole hydro unit at 125 rpm must be held within about ±0.6 rpm for the same band.

## Second example: a 60 Hz alternator on a 50 Hz site

An imported 4 pole set rated 500 kVA, 480 V at 1,800 rpm is slowed to 1,500 rpm to give 4 × 1,500 ÷ 120 = 50 Hz. The flux limit keeps volts per hertz constant, so the voltage regulator should be set to 480 × 50 ÷ 60 = **{V50:.0f} V**. The stator current limit of {I_rated:.0f} A is unchanged, so the available output falls to √3 × {V50:.0f} × {I_rated:.0f} = **{kva50:.0f} kVA**, before any further derating for the slower cooling fan.
''', faq_add=[
    ('How do I find the number of poles from a generator nameplate?',
     'Use P = 120 × f ÷ N with the rated frequency and speed. A nameplate showing 50 Hz at 1,000 rpm gives 120 × 50 ÷ 1,000 = 6 poles, and 60 Hz at 1,200 rpm also gives 6 poles.'),
    ('How much does frequency change for each rpm of speed?',
     'By P ÷ 120 Hz. On a 4 pole machine one rpm is 0.0333 Hz, so the speed must change by 15 rpm to move the frequency by 0.5 Hz; on a 2 pole machine it takes 30 rpm.')],
     min_words=800)

# ---------------------------------------------------------------- Voltage divider
E24 = [1.0, 1.1, 1.2, 1.3, 1.5, 1.6, 1.8, 2.0, 2.2, 2.4, 2.7, 3.0, 3.3, 3.6, 3.9, 4.3, 4.7, 5.1, 5.6, 6.2, 6.8, 7.5, 8.2, 9.1]
Vmax, Vfs, R2 = 30.0, 3.0, 10.0  # kohm
R1_ideal = R2 * (Vmax / Vfs - 1)
cands = [m * 10 ** k for k in (1, 2) for m in E24]
R1 = min((r for r in cands if r >= R1_ideal), key=lambda r: r - R1_ideal)
assert R1 == 91.0
vfs = Vmax * R2 / (R1 + R2)
ratio = (R1 + R2) / R2
lsb_in = 3.3 / 4096 * ratio
rs = R1 * R2 / (R1 + R2)
i_div = Vmax / (R1 + R2)
# alternative: next value down
R1b = 82.0
vfs_b = Vmax * R2 / (R1b + R2)
# scope probe compensation
Rp1, Rp2, Cin = 9.0, 1.0, 100.0  # Mohm, Mohm, pF
Cc = Cin * Rp2 / Rp1
assert abs(Cc - 11.11) < 0.01
edit('electronics/voltage-divider', date=U, before='## Common mistakes', body_add=f'''## Second example: a 0 to 30 V monitor for a 3.3 V ADC

A 12 bit microcontroller ADC with a 3.3 V reference should see about 3.0 V at a 30 V input, leaving headroom for a supply that overshoots. With R2 = 10 kΩ, the ideal top resistor is 10 × (30 ÷ 3.0 − 1) = {R1_ideal:.0f} kΩ, which is not an E24 value:

| R1 (E24) | Output at 30 V | Input that reaches 3.3 V | Comment |
|---|---|---|---|
| {R1b:.0f} kΩ | {vfs_b:.3f} V | {3.3 * (R1b + R2) / R2:.2f} V | Too little headroom |
| {R1:.0f} kΩ | {vfs:.3f} V | {3.3 * ratio:.2f} V | Chosen |

With 91 kΩ the scale factor is {ratio:.2f}, so one ADC count equals 3.3 ÷ 4,096 × {ratio:.2f} = **{lsb_in*1000:.2f} mV** at the input. The divider draws {i_div*1000:.0f} µA at 30 V and its source resistance is {rs:.2f} kΩ, inside the 10 kΩ limit most ADCs ask for. In firmware, multiply the reading by the measured ratio of the fitted resistors rather than the nominal one, since 1% parts can shift it by up to about 2%.
''', faq_add=[
    ('How do I pick standard E24 resistor values for a divider?',
     f'Fix the bottom resistor at a round value, calculate R1 = R2 × (Vin ÷ Vout − 1), then choose the nearest E24 value on the side that keeps the output below the input limit. For 30 V to 3.0 V with 10 kΩ the ideal 90 kΩ becomes 91 kΩ, giving {vfs:.3f} V.'),
    ('Does a resistor divider work on AC and fast signals?',
     f'Yes for low frequencies, but stray capacitance across each resistor upsets the ratio as frequency rises. Oscilloscope 10x probes solve this with a compensated divider where R1 × C1 = R2 × C2: a 9 MΩ tip resistor into a 1 MΩ, 100 pF input needs about {Cc:.1f} pF across the tip.')],
     min_words=800)

# ---------------------------------------------------------------- Line and phase voltage
Pout, eff, pf, VL = 15.0, 0.91, 0.86, 415.0
Pin = Pout / eff
IL = Pin * 1000 / (S3 * VL * pf)
Iph = IL / S3
Vph_star = VL / S3
# starting: locked rotor 7 x rated (illustrative), star gives 1/3 line current
k_lr = 7.0
I_dol = k_lr * IL
I_star = I_dol / 3
assert abs(IL - 26.66) < 0.05
edit('electrical/line-phase-voltage', date=U, before='## Common mistakes', body_add=f'''## Second example: currents in a delta motor and its star start

A 15 kW motor marked Δ 415 V runs at 91% efficiency and 0.86 power factor. Its electrical input is 15 ÷ 0.91 = **{Pin:.2f} kW**, so:

- Line current = {Pin*1000:,.0f} ÷ (√3 × 415 × 0.86) = **{IL:.2f} A**, the value a clamp meter on the supply cable shows
- Winding current = {IL:.2f} ÷ √3 = **{Iph:.2f} A**, which sets the size of the internal links and the overload relay in a star delta starter (fitted in the winding circuit)
- In star during starting, each winding sees 415 ÷ √3 = {Vph_star:.1f} V

If the motor draws about {k_lr:.0f} times rated current direct on line ({I_dol:.0f} A), the star connection cuts the line current to one third, about **{I_star:.0f} A**, because the winding voltage falls by √3 and the line current no longer carries the √3 multiplier of delta.
''', faq_add=[
    ('Why does a star delta starter cut the starting current to one third?',
     f'In star each winding gets 1 ÷ √3 of the line voltage, so its current falls by √3, and in star the line current equals the winding current instead of being √3 times larger. The two factors multiply to 3, so a motor that would draw {I_dol:.0f} A direct on line draws about {I_star:.0f} A in star.')],
     min_words=800)

# ---------------------------------------------------------------- Gas flow correction
Qn, Pg2, T2 = 1000.0, 3.0, 15.0  # Nm3/h, bar(g), C
k2 = ((Pg2 + 1.01325) / 1.01325) * (273.15 / (T2 + 273.15))
Qa2 = Qn / k2
vrows = ''
for dn, idmm in (('DN 50', 52.5), ('DN 80', 77.9), ('DN 100', 102.3), ('DN 150', 154.1)):
    A = math.pi / 4 * (idmm / 1000) ** 2
    v = Qa2 / 3600 / A
    vrows += f"| {dn} | {idmm} mm | {v:.1f} m/s |\n"
v100 = Qa2 / 3600 / (math.pi / 4 * 0.1023 ** 2)
assert 9 < v100 < 11
# SCFM to Nm3/h
ft3 = 0.3048 ** 3
scfm_m3h_60F = ft3 * 60  # m3/h at 60 F, 14.696 psia
P_scf = 14.696 * 6894.757 / 101325
Nm3h_per_scfm = scfm_m3h_60F * P_scf * 273.15 / ((60 - 32) * 5 / 9 + 273.15)
assert abs(Nm3h_per_scfm - 1.6077) < 0.002
edit('engineering/gas-flow-correction', date=U, before='## Common mistakes', body_add=f'''## Second example: sizing a meter from a normal flow figure

A burner needs **1,000 Nm³/h** of natural gas supplied at **3 bar(g)** and **15 °C**. Meters are sized on actual flow, so work the correction backwards:

- Factor = (4.01325 ÷ 1.01325) × (273.15 ÷ 288.15) = **{k2:.4f}**
- Actual flow = 1,000 ÷ {k2:.4f} = **{Qa2:.1f} m³/h** at line conditions

Gas velocity in schedule 40 pipe at that actual flow:

| Line size | Inside diameter | Velocity |
|---|---|---|
{vrows}
DN 100 keeps the velocity near {v100:.0f} m/s, a common design limit for distribution lines that holds down noise and pressure loss. A turbine or ultrasonic meter is then chosen so that {Qa2:.0f} m³/h sits in the upper half of its range, leaving the minimum flow of the burner turndown above the meter's lowest rated flow.
''', faq_add=[
    ('How do I convert SCFM to Nm³/h?',
     f'One standard cubic foot per minute at 60 °F and 14.696 psia equals {scfm_m3h_60F:.4f} m³/h at those conditions. Correcting to 0 °C and 1.01325 bar(a) gives {Nm3h_per_scfm:.4f} Nm³/h per SCFM, so 500 SCFM is about {500*Nm3h_per_scfm:.0f} Nm³/h.')],
     min_words=800)

# ---------------------------------------------------------------- Energy meter constant
V3, I3, C3 = 415.0, 8.0, 1000.0
P3 = S3 * V3 * I3 / 1000  # kW, pf 1 heater
ti3 = 3600 / (C3 * P3)
t100 = 100 * ti3
t_meas = 63.5
P_meas = 3600 * 100 / (C3 * t_meas)
err3 = (P_meas - P3) / P3 * 100
assert abs(P3 - 5.750) < 0.001
# daily energy from a pulse interval
C4, ti4 = 1600, 2.25
P4 = 3600 / (C4 * ti4)
edit('electrical/energy-meter-constant', date=U, before='## Common mistakes', body_add=f'''## Second example: a three phase meter against a clamp meter

A 1,000 imp/kWh three phase meter feeds a balanced heater bank. A clamp meter reads 8.0 A on each line at 415 V, and a resistive heater has a power factor of 1, so the reference load is √3 × 415 × 8.0 = **{P3:.3f} kW**. At that load the LED should flash every 3,600 ÷ (1,000 × {P3:.3f}) = **{ti3:.3f} s**, so 100 pulses should take {t100:.1f} s.

The tester times 100 pulses in **{t_meas} s**:

- Meter power = 3,600 × 100 ÷ (1,000 × {t_meas}) = **{P_meas:.3f} kW**
- Apparent error = ({P_meas:.3f} − {P3:.3f}) ÷ {P3:.3f} = **{err3:+.2f}%**

That looks like a fail for a class 1 meter, but a typical clamp meter is only good to about ±2% on current, so the reference is less accurate than the meter under test. The result justifies a proper test with a calibrated reference standard, not a meter replacement. A useful rule is that the reference should be at least three to five times more accurate than the meter being checked.
''', faq_add=[
    ('How do I estimate daily energy use from the pulse rate?',
     f'Time the interval between two flashes and convert it to power: P = 3,600 ÷ (constant × seconds). On a 1,600 imp/kWh meter flashing every 2.25 s the load is {P4:.2f} kW, so if it stayed steady all day it would record {P4*24:.0f} kWh. Real loads vary, so repeat the check at different times of day.'),
    ('What is the S0 pulse output on an energy meter?',
     'It is a passive opto isolated output, defined in IEC 62053-31, that closes once for each pulse at the same rate as the LED. A data logger, PLC input or home energy monitor counts it to record consumption remotely; the pulse length is typically 30 ms or more, so the counting input must be fast enough to catch it.')],
     min_words=800)

# ======================================================================= SECTION _expand_c6.py
"""Expand (2026-11-30), section c6: factor-of-safety, battery-bank-size, transformer-efficiency, sensor-response-time, venturi-flow.
Every number is computed here from each page's default inputs and equations. Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-11-30'


def c(x, d=0):
    return f"{x:,.{d}f}"


# ---------------------------------------------------------------- Factor of safety: fatigue (Goodman)
Su, Sy, dsh = 625.0, 530.0, 25.0
sm, sa_ = 80.0, 120.0
Se1 = 0.5 * Su
ka = 4.51 * Su ** -0.265
kb = 1.24 * dsh ** -0.107
Se = ka * kb * Se1
n_g = 1 / (sa_ / Se + sm / Su)
n_y = Sy / (sm + sa_)
assert 1.0 < n_g < n_y
# rod diameter vs required FoS for 30 kN
F = 30000.0
drow = ''
for nf in (1.5, 2, 2.5, 3, 4):
    d1 = math.sqrt(4 * F * nf / (math.pi * 235))
    d2 = math.sqrt(4 * F * nf / (math.pi * 355))
    drow += f"| {nf:g} | {235/nf:.1f} MPa | {d1:.1f} mm | {355/nf:.1f} MPa | {d2:.1f} mm |\n"

edit('engineering/factor-of-safety', date=U,
     before='## Common mistakes',
     body_add=f'''## Second example: a shaft under fluctuating load

A static factor of safety can look comfortable while the part still fails in fatigue. A machined 25 mm shaft in cold drawn AISI 1045 (ultimate {Su:g} MPa, yield {Sy:g} MPa) sees a mean bending stress of {sm:g} MPa with an alternating stress of {sa_:g} MPa on top:

- Static check on yield: {Sy:g} ÷ ({sm:g} + {sa_:g}) = **{n_y:.2f}**
- Uncorrected endurance limit: 0.5 × {Su:g} = {Se1:.1f} MPa
- Surface factor for a machined finish: 4.51 × {Su:g}<sup>-0.265</sup> = {ka:.3f}
- Size factor for 25 mm: 1.24 × 25<sup>-0.107</sup> = {kb:.3f}
- Corrected endurance limit: {Se1:.1f} × {ka:.3f} × {kb:.3f} = **{Se:.1f} MPa**
- Goodman: 1 ÷ n = {sa_:g} ÷ {Se:.1f} + {sm:g} ÷ {Su:g}, so **n = {n_g:.2f}**

The fatigue factor of safety is far lower than the static one. Where loads cycle, the Goodman (or Soderberg) line, not the plain strength ratio, decides whether the design passes.

## Rod size needed for a 30 kN tension load

Minimum solid round diameter, d = √(4 F n ÷ (π S<sub>y</sub>)), for the rod example above:

| Required FoS | Allowable, S235 | Diameter, S235 | Allowable, S355 | Diameter, S355 |
|---|---|---|---|---|
{drow}
Going from a factor of 2 to 4 raises the diameter by √2, so the rod mass doubles. Choosing a stronger grade is often cheaper than a larger section.

''', faq_add=[('How do I find the factor of safety for fluctuating (fatigue) loads?',
               f'Use a fatigue criterion such as Goodman: 1 ÷ n = alternating stress ÷ corrected endurance limit + mean stress ÷ ultimate strength. A machined 25 mm AISI 1045 shaft with {sm:g} MPa mean and {sa_:g} MPa alternating stress has a fatigue factor of {n_g:.2f}, against {n_y:.2f} on static yield.')],
     min_words=800)

# ---------------------------------------------------------------- Battery bank: temperature and autonomy
P, tb, V, eta, dod, k = 500.0, 4.0, 48.0, 0.9, 0.8, 1.25
Ah0 = P * tb / (V * eta * dod) * k
assert abs(Ah0 - 72.338) < 0.01
tcf = [(25, 77, 1.000), (21.1, 70, 1.040), (15.6, 60, 1.110), (10.0, 50, 1.190), (4.4, 40, 1.300)]
trow = ''
for tc, tf, f in tcf:
    trow += f"| {tc:g} °C ({tf} °F) | {f:.3f} | {Ah0*f:.1f} Ah |\n"
# off-grid DC example
Ed, days, Vs, dods, ks = 1200.0, 2, 24.0, 0.9, 1.1
Ahs = Ed * days / (Vs * 1.0 * dods) * ks
Iavg = Ed / 24 / Vs
nstd = 150
Csrate = Iavg / nstd

edit('electrical/battery-bank-size', date=U,
     before='## Common mistakes',
     body_add=f'''## Correcting for a cold battery room

Lead-acid capacity is rated at 25 °C. IEEE 485 multiplies the required capacity by a temperature correction factor for the lowest expected electrolyte temperature. For the default 500 W, 4 h load:

| Lowest electrolyte temperature | Correction factor | Capacity needed |
|---|---|---|
{trow}
A bank in an unheated outdoor cabinet at 4 °C needs about {Ah0*1.3 - Ah0:.0f} Ah more than the same bank indoors. Apply this factor on top of the ageing margin, not instead of it.

## Second example: off-grid solar with days of autonomy

A remote telemetry site uses {c(Ed)} Wh a day from a 24 V DC bus (no inverter, so efficiency 100%) and must ride through {days} cloudy days on LiFePO₄ at 90% depth of discharge with a 1.1 margin:

- Energy to store = {c(Ed)} × {days} = **{c(Ed*days)} Wh**
- Capacity = {c(Ed*days)} ÷ (24 × 1.0 × 0.9) × 1.1 = **{Ahs:.1f} Ah**, so a 24 V, {nstd} Ah bank
- Average discharge current = {c(Ed)} ÷ 24 h ÷ 24 V = {Iavg:.2f} A, a rate of only {Csrate:.3f} C

At such a low rate the full rated capacity is available. The solar array must then refill {c(Ed*days)} Wh plus the daily load after the cloudy spell, which sets the panel size rather than the battery.

''', faq_add=[('How do I size a solar battery bank for days of autonomy?',
               f'Multiply the daily energy by the number of days the bank must cover without sun, then divide by bank voltage, efficiency and depth of discharge and apply the margin. {c(Ed)} Wh a day for {days} days on 24 V LiFePO₄ at 90% DoD with a 1.1 margin needs {Ahs:.1f} Ah.'),
              ('How much bigger must a battery bank be in a cold room?',
               f'Multiply the capacity by the temperature correction factor for the lowest electrolyte temperature. For lead-acid it is 1.11 at 15.6 °C and 1.30 at 4.4 °C, so a 72.3 Ah requirement becomes {Ah0*1.11:.1f} Ah or {Ah0*1.3:.1f} Ah.')],
     min_words=800)

# ---------------------------------------------------------------- Transformer efficiency: loss split and owning cost
S, pf, Pi, Pc = 1000.0, 0.9, 1.4, 9.5
lrow = ''
for x in (0.25, 0.384, 0.5, 0.75, 1.0):
    cu = x * x * Pc
    lrow += f"| {x*100:.0f}% | {Pi:.2f} kW | {cu:.2f} kW | {Pi+cu:.2f} kW | {cu/(Pi+cu)*100:.0f}% |\n"
A, B = 400000.0, 150000.0
offers = [('Offer X', 48.0, 1.4, 9.5), ('Offer Y', 50.0, 0.9, 10.5)]
orow = ''
toc = {}
for nm, pr, pi, pc in offers:
    t = pr * 1e5 + A * pi + B * pc
    toc[nm] = t
    orow += f"| {nm} | ₹{pr:g} lakh | {pi} kW | {pc} kW | ₹{A*pi/1e5:.2f} lakh | ₹{B*pc/1e5:.2f} lakh | ₹{t/1e5:.2f} lakh |\n"
assert toc['Offer X'] < toc['Offer Y']
# efficiency of Y at default load
x = 0.75
effY = x * S * pf / (x * S * pf + 0.9 + x * x * 10.5)

edit('electrical/transformer-efficiency', date=U,
     before='## Common mistakes',
     body_add=f'''## Which loss dominates at each load

For the default 1,000 kVA unit, the share of copper loss in the total changes sharply with load:

| Load | Core loss | Copper loss | Total loss | Copper share |
|---|---|---|---|---|
{lrow}
Below about 38% load the fixed core loss is the larger part, so a unit that is oversized for its duty wastes energy mainly in the core. Above it, the winding loss takes over and grows quickly.

## Comparing two tender offers by owning cost

Utilities rank offers by total owning cost: price + A × no-load loss + B × load loss, where A and B are the present values of one kW of each loss over the life of the unit. With example rates of A = ₹4,00,000 per kW and B = ₹1,50,000 per kW:

| Offer | Price | No-load loss | Load loss | Core loss cost | Copper loss cost | Owning cost |
|---|---|---|---|---|---|---|
{orow}
Offer Y has the lower core loss, and at 75% load and PF 0.9 its efficiency is {effY*100:.2f}% against 99.01%, yet offer X costs ₹{(toc['Offer Y']-toc['Offer X'])/1e5:.2f} lakh less to own because its price and load loss are lower. A is usually two to three times B because core loss runs every hour of the year.

''', faq_add=[('How do I compare transformer offers with different losses?',
               f"Work out the total owning cost: price plus A times the no-load loss plus B times the load loss, using the capitalisation rates in the tender. With A = ₹4,00,000 and B = ₹1,50,000 per kW, a ₹48 lakh unit with 1.4 and 9.5 kW losses owns at ₹{toc['Offer X']/1e5:.2f} lakh, below a ₹50 lakh unit with 0.9 and 10.5 kW at ₹{toc['Offer Y']/1e5:.2f} lakh.")],
     min_words=800)

# ---------------------------------------------------------------- Sensor response: trip delay and calibration wait
r = 30.0 / 60.0  # °C per s
T0, Ttrip, tau = 350.0, 400.0, 20.0
t_true = (Ttrip - T0) / r


def y(t):
    return r * (t - tau * (1 - math.exp(-t / tau)))


lo, hi = t_true, t_true + 10 * tau
for _ in range(200):
    mid = (lo + hi) / 2
    if y(mid) < Ttrip - T0:
        lo = mid
    else:
        hi = mid
t_sens = (lo + hi) / 2
delay = t_sens - t_true
over = r * t_sens + T0 - Ttrip
assert abs(delay - tau) < 1.0
# calibration wait to come within an error band after an 80 °C step
step = 80.0
crow = ''
for e in (1.0, 0.5, 0.2, 0.1, 0.05):
    crow += f"| {e:g} °C | {8*math.log(step/e):.1f} s | {30*math.log(step/e):.1f} s | {math.log(step/e):.2f} τ |\n"
t01_8 = 8 * math.log(step / 0.1)

edit('engineering/sensor-response-time', date=U,
     before='## Common mistakes',
     body_add=f'''## Second example: delay in a high-temperature trip

A reactor normally runs at {T0:g} °C and has a trip at {Ttrip:g} °C. In a runaway the temperature climbs at 30 °C per minute ({r:g} °C/s), and the thermocouple in its well has τ = {tau:g} s. For a ramp that starts from steady state the reading is r × (t − τ(1 − e<sup>−t/τ</sup>)) above the start value:

- The process itself reaches {Ttrip:g} °C after ({Ttrip:g} − {T0:g}) ÷ {r:g} = **{t_true:.0f} s**
- Solving the reading for {Ttrip:g} °C gives **{t_sens:.1f} s**, so the trip is **{delay:.1f} s** late
- By then the process is at **{T0+r*t_sens:.1f} °C**, {over:.1f} °C past the setpoint

The delay approaches τ once the ramp is established, so a slow well directly adds its time constant to the safety function response. Lowering the setpoint by r × τ, or fitting a faster sensor, recovers the margin.

## How long to wait during calibration

Time for the reading to settle within a given error after an {step:g} °C step, t = τ × ln(step ÷ error):

| Settled within | τ = 8 s | τ = 30 s | Time constants |
|---|---|---|---|
{crow}
The common five time constant rule leaves 0.67% of the step, which is 0.54 °C here. For a 0.1 °C calibration point the 8 s sensor needs {t01_8:.0f} s, closer to seven time constants, and the dry block itself must also be stable.

''', faq_add=[('How long should I wait before reading a sensor during calibration?',
               f'Wait τ × ln(step ÷ allowed error). After an 80 °C step, an 8 s sensor is within 0.1 °C only after {t01_8:.0f} s, about 6.7 time constants, so the usual 5 τ rule is not enough for tight points.'),
              ('How much does a slow sensor delay a high-temperature trip?',
               f'Once the process is ramping steadily the reading lags by about one time constant. With τ = {tau:g} s and a rise of 30 °C per minute from {T0:g} °C, a {Ttrip:g} °C trip acts {delay:.1f} s late, when the process is already at {T0+r*t_sens:.1f} °C.')],
     min_words=800)

# ---------------------------------------------------------------- Venturi: pumping energy vs orifice, large main sizing
cd, D, d, dP, rho = 0.985, 0.100, 0.060, 20000.0, 998.0
b = d / D
At = math.pi * d * d / 4
Q = cd * At * math.sqrt(2 * dP / (rho * (1 - b ** 4)))
assert abs(Q * 3600 - 68.0) < 0.1
cdo = 0.61
dPo = dP * (cd / cdo) ** 2
loss_o = (1 - b ** 1.9) * dPo
loss_v = 0.10 * dP
eta_p = 0.70
Pw_o = Q * loss_o / eta_p
Pw_v = Q * loss_v / eta_p
E_o = Pw_o * 8760 / 1000
E_v = Pw_v * 8760 / 1000
# sizing a 300 mm main: 400 m3/h at 250 mbar
D2, Q2, dP2 = 0.300, 400.0 / 3600, 25000.0


def q_of(dd):
    bb = dd / D2
    return cd * math.pi * dd * dd / 4 * math.sqrt(2 * dP2 / (rho * (1 - bb ** 4)))


lo, hi = 0.05, 0.29
for _ in range(200):
    m = (lo + hi) / 2
    if q_of(m) < Q2:
        lo = m
    else:
        hi = m
d2 = (lo + hi) / 2
b2 = d2 / D2
assert 0.4 < b2 < 0.75
vt2 = Q2 / (math.pi * d2 * d2 / 4)

edit('engineering/venturi-flow', date=U,
     before='## Common mistakes',
     body_add=f'''## Pumping energy compared with an orifice plate

At the default {Q*3600:.1f} m³/h, compare the Venturi with a sharp-edged orifice of the same β = 0.6 (C<sub>d</sub> about {cdo}). The orifice needs a larger DP for the same flow, and loses most of it:

- Orifice DP = 200 × ({cd} ÷ {cdo})² = **{dPo/100:.0f} mbar**
- Orifice permanent loss ≈ (1 − β<sup>1.9</sup>) × DP = **{loss_o/100:.0f} mbar**
- Venturi permanent loss at about 10% of its DP = **{loss_v/100:.0f} mbar**
- Pump power for the loss, Q × Δp ÷ {eta_p:g}: orifice **{Pw_o:.0f} W**, Venturi **{Pw_v:.0f} W**
- Running all year: {c(E_o)} kWh against {c(E_v)} kWh, a saving of **{c(E_o-E_v)} kWh**

On a small line that saving may not pay for the Venturi. On a large main the same ratio applies to flows a hundred times bigger, which is why water utilities choose Venturis.

## Second example: throat for a 300 mm water main

A 300 mm main must read **400 m³/h** at a DP of 250 mbar with C<sub>d</sub> = {cd}. Solving the flow equation for d by iteration:

- Throat diameter = **{d2*1000:.1f} mm**, β = **{b2:.3f}**, inside the 0.4 to 0.75 range
- Throat velocity = {vt2:.2f} m/s, inlet velocity = {Q2/(math.pi*D2*D2/4):.2f} m/s
- Rounding to a machined 140 mm throat gives {q_of(0.140)*3600:.0f} m³/h at 250 mbar, so set the transmitter range from the throat as built, not the calculated one

''', faq_add=[('How much pumping energy does a Venturi save compared with an orifice plate?',
               f'At {Q*3600:.1f} m³/h in a 100 mm line with β = 0.6, an orifice loses about {loss_o/100:.0f} mbar permanently against about {loss_v/100:.0f} mbar for a Venturi. With a 70% efficient pump that is {Pw_o:.0f} W against {Pw_v:.0f} W, about {c(E_o-E_v)} kWh a year.'),
              ('Can a Venturi meter measure flow in both directions?',
               'Not reliably. A classical Venturi has a short convergent cone and a long divergent cone, and its discharge coefficient is only defined for flow in the marked direction. Reverse flow still produces a DP, but the reading is uncalibrated, so use a symmetric element or a magnetic meter for bidirectional flow.')],
     min_words=800)
