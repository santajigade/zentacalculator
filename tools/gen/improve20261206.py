"""Part B (2026-12-06): improve 3 older pages last touched on 2026-11-18/24 and thinner than the current standard:
physics/rotational-kinetic-energy, physics/inclined-plane, statistics/bayes-theorem.
Equations, worked examples, existing tables and FAQ figures re-verified below from the DEFAULT inputs (no numeric
errors found). Descriptions rewritten to remove dash characters (120-160 chars), dashes removed from three FAQ answers
and one body line, and one new computed section with practical notes plus one new FAQ added per page.
Titles are already keyword-first and intros already contain "<topic> calculator" (asserted). Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml
from inplace import edit, BASE
U = '2026-12-06'
g = 9.80665


def fm(cid):
    return yaml.safe_load(open(os.path.join(BASE, cid + '.mdx')).read().split('---', 2)[1])


for cid, ph in [('physics/rotational-kinetic-energy', 'rotational kinetic energy calculator'),
                ('physics/inclined-plane', 'inclined plane calculator'),
                ('statistics/bayes-theorem', "bayes' theorem calculator")]:
    d = fm(cid)
    assert ph in d['intro'].split('\n\n')[0].lower()
    assert d['title'].lower().startswith(ph.replace(' calculator', ''))


def c(x, n=0):
    return f"{x:,.{n}f}"


# ---------------------------------------------------------------- Rotational kinetic energy
m, r, N = 20.0, 0.25, 1000.0
I = 0.5 * m * r ** 2
w = 2 * math.pi * N / 60
E = 0.5 * I * w ** 2
assert I == 0.625 and round(w, 2) == 104.72 and round(E) == 3427
w6 = 2 * math.pi * 600 / 60
assert round(0.5 * I * (w ** 2 - w6 ** 2)) == 2193
alpha = 5 / I
assert alpha == 8 and round(w / alpha, 1) == 13.1 and round(w ** 2 / (2 * alpha) / (2 * math.pi)) == 109
assert round((1000 / w) ** 2) == 91
# flywheel sizing: release 1500 J while dropping from 1000 to 900 rpm
dE = 1500.0
w1, w2 = w, 2 * math.pi * 900 / 60
Ireq = 2 * dE / (w1 ** 2 - w2 ** 2)
m_disc = 2 * Ireq / r ** 2
m_ring = Ireq / r ** 2
Cs = (w1 - w2) / ((w1 + w2) / 2)
assert round(Ireq, 3) == 1.440 and round(m_disc, 1) == 46.1 and round(m_ring, 1) == 23.0
# energy per kg vs rim speed, steel rim hoop stress sigma = rho v^2
rho = 7850.0
srows = ''
for v in (25, 50, 100, 150, 200):
    srows += (f"| {v} m/s | {c(v * v / 4)} J/kg | {c(v * v / 2)} J/kg | {rho * v * v / 1e6:.1f} MPa |\n")
vlim = math.sqrt(200e6 / rho)
assert round(vlim, 1) == 159.6
vrim = w * r
assert round(vrim, 2) == 26.18 and round(E / m, 1) == round(vrim ** 2 / 4, 1)

edit('physics/rotational-kinetic-energy', date=U,
     description="Calculate rotational kinetic energy (½Iω²) and moment of inertia of a disc, ring or sphere from mass, radius and rpm, to size flywheels and rotors.",
     faq_replace=[('How does speed affect stored energy?', 'How does speed affect stored energy?',
                   'Energy rises with the square of speed. Doubling rpm stores four times the energy, which is also why overspeed failures are so violent.')],
     faq_add=[('How do I size a flywheel to supply a given burst of energy?',
               f'Rearrange the energy difference: I = 2 ΔE ÷ (ω₁² − ω₂²). To release {c(dE)} J while slowing from 1,000 to 900 rpm '
               f'you need I = {Ireq:.3f} kg·m², which is a {m_disc:.1f} kg solid disc or a {m_ring:.1f} kg thin rim at a 250 mm radius.')],
     body_add=f'''## Worked example: sizing a flywheel for a punching stroke

A small press needs **{c(dE)} J** for each stroke, and the motor speed may only dip from 1,000 to 900 rpm while the flywheel supplies it. The energy the wheel gives up between two speeds is ½ I (ω₁² − ω₂²), so the required inertia is:

- ω₁ = {w1:.2f} rad/s and ω₂ = {w2:.2f} rad/s
- ω₁² − ω₂² = {w1 ** 2:,.1f} − {w2 ** 2:,.1f} = {w1 ** 2 - w2 ** 2:,.1f} rad²/s²
- I = 2 × {c(dE)} ÷ {w1 ** 2 - w2 ** 2:,.1f} = **{Ireq:.3f} kg·m²**

At a 250 mm radius that is a **{m_disc:.1f} kg** solid disc or only **{m_ring:.1f} kg** if the mass is concentrated in a thin rim. The speed dip of 100 rpm is a coefficient of fluctuation of {Cs * 100:.1f}%, a typical figure for presses and shears. Allowing a larger dip, say down to 800 rpm, would let a lighter flywheel do the same job, at the cost of a bigger speed swing on the tool.

## Energy per kilogram and rim speed

For a given shape, the energy stored in each kilogram depends only on the rim speed v = ω r: a solid disc holds v² ÷ 4 J/kg and a thin ring v² ÷ 2 J/kg. The default disc has a rim speed of {vrim:.2f} m/s, so it stores {E / m:,.1f} J in each of its 20 kg. The limit is set by stress: in a thin spinning rim the hoop stress is σ = ρ v², whatever the radius.

| Rim speed | Solid disc | Thin ring | Hoop stress in a steel rim |
|---|---|---|---|
{srows}
A steel rim worked at 200 MPa therefore tops out near {vlim:.0f} m/s. That is why high energy flywheels for storage use carbon fibre rims, which have far higher strength for their density, and run inside a vacuum housing to cut air drag.

## Practical notes

- **Gearing changes the inertia the motor sees.** A flywheel geared up by a ratio n appears n² times heavier at the motor shaft, which is why a small fast flywheel can do the work of a large slow one.
- **Rolling bodies split their energy.** A rolling solid cylinder carries one third of its kinetic energy as spin and two thirds as straight line motion; a thin hoop splits it half and half.
- **Guarding scales with energy.** Burst containment for grinding wheels and rotors is sized from the stored energy, so a guard rated for one speed is not adequate at a higher one.
''')

# ---------------------------------------------------------------- Inclined plane
m, th, mu = 10.0, math.radians(30), 0.2
assert round(m * g * math.sin(th), 2) == 49.03 and round(m * g * math.cos(th), 2) == 84.93
assert round(g * (math.sin(th) - mu * math.cos(th)), 3) == 3.205 and round(m * g * (math.sin(th) + mu * math.cos(th)), 2) == 66.02
# holding force range with static friction
mus = 0.3
hold_rows = ''
for deg in (10, 15, 20, 30, 45):
    t = math.radians(deg)
    lo = m * g * (math.sin(t) - mus * math.cos(t))
    hi = m * g * (math.sin(t) + mus * math.cos(t))
    lo_txt = f"{lo:.1f} N" if lo > 0 else "0 N (holds itself)"
    hold_rows += f"| {deg}° | {lo_txt} | {hi:.1f} N |\n"
# winch sizing: 250 kg crate on timber skids, mu 0.3, 20 deg ramp, 0.2 m/s, SF 1.5
M, tw, muw, vw, L = 250.0, math.radians(20), 0.3, 0.2, 6.0
Fw = M * g * (math.sin(tw) + muw * math.cos(tw))
Pw = Fw * vw
Fsf = Fw * 1.5
hw = L * math.sin(tw)
Wf = muw * M * g * math.cos(tw) * L
Wg = M * g * hw
tt = L / vw
assert round(Fw) == 1530 and round(Pw) == 306 and round(hw, 2) == 2.05
# 15% grade to angle
gr = math.degrees(math.atan(0.15))
assert round(gr, 1) == 8.5

edit('physics/inclined-plane', date=U,
     description="Calculate the forces on an inclined plane: parallel and normal components, friction, acceleration down the slope and the push needed to move a load up.",
     faq_replace=[('What is the acceleration down an inclined plane?', 'What is the acceleration down an inclined plane?',
                   'a = g (sin θ − μ cos θ). Without friction it is simply g sin θ, about 4.9 m/s² on a 30° slope.'),
                  ('At what angle will an object start to slide?', 'At what angle will an object start to slide?',
                   'When tan θ exceeds the static coefficient of friction. The angle of repose is θ = arctan μs, so for μs = 0.5 it is about 26.6°.')],
     faq_add=[('What force is needed to hold a load still on a ramp?',
               'Any force between m g (sin θ − μs cos θ) and m g (sin θ + μs cos θ) keeps it still, because static friction can act either way. '
               'For 10 kg on a 30° slope with μs = 0.3 that range is 23.6 N to 74.5 N; below it the load slides down, above it the load moves up.')],
     body_add=f'''## Holding a load still on the slope

Static friction can act up or down the slope, so a load at rest can be held by any force inside a band rather than one exact value. With a static coefficient μ<sub>s</sub> = {mus} and the same 10 kg load:

| Angle | Smallest holding force m g (sin θ − μ<sub>s</sub> cos θ) | Largest before it moves up m g (sin θ + μ<sub>s</sub> cos θ) |
|---|---|---|
{hold_rows}
Below the angle of repose, arctan {mus} = {math.degrees(math.atan(mus)):.1f}°, the load holds itself and needs no force at all. Above it, a brake, chock or winch must supply at least the lower figure.

## Worked example: sizing a winch for a loading ramp

A {M:.0f} kg crate on timber skids (μ = {muw}) is pulled {L:.0f} m up a 20° ramp at {vw} m/s:

- Pull at steady speed: F = {M:.0f} × {g:.3f} × (sin 20° + {muw} × cos 20°) = **{Fw:,.0f} N**
- Power at the rope: P = F v = {Fw:,.0f} × {vw} = **{Pw:.0f} W**, before drum and gearbox losses
- Height gained: {L:.0f} × sin 20° = {hw:.2f} m, so the lift work is {Wg:,.0f} J and friction adds {Wf:,.0f} J
- Time for the pull: {L:.0f} ÷ {vw} = {tt:.0f} s

With a safety factor of 1.5 for starting friction and rough skids, choose a winch and rope rated for at least **{Fsf:,.0f} N** (about {Fsf / g:,.0f} kgf). Static friction is higher than the sliding value, so the peak pull comes at the moment the crate breaks free.

## Practical notes

- **Grades and angles.** Road and ramp gradients are quoted as rise over run. A 15% grade is arctan 0.15 = {gr:.1f}°, and a 1 in 12 wheelchair ramp is {math.degrees(math.atan(1 / 12)):.1f}°.
- **Wheels change the friction model.** A trolley on a ramp is resisted by rolling resistance, often 0.01 to 0.03, so use that value for μ instead of a sliding coefficient.
- **Lowering is the risky direction.** Going down, gravity pulls with m g (sin θ − μ cos θ), and if that is positive the load runs away unless a brake holds it.
''')

# ---------------------------------------------------------------- Bayes' theorem
pA, se, fp = 0.01, 0.95, 0.05
pB = se * pA + fp * (1 - pA)
post = se * pA / pB
pAnB = (1 - se) * pA / (1 - pB)
assert round(pB * 100, 2) == 5.90 and round(post * 100, 2) == 16.10 and round(pAnB * 100, 4) == 0.0531
frows = ''
for f in (0.10, 0.05, 0.02, 0.01, 0.005, 0.001):
    b = se * pA + f * (1 - pA)
    p = se * pA / b
    fpos = f * (1 - pA) * 10000
    frows += f"| {f * 100:g}% | {fpos:,.0f} | {p * 100:.1f}% |\n"
# spam filter example
ps, sens, fpr = 0.40, 0.98, 0.005
pf = sens * ps + fpr * (1 - ps)
ppost = sens * ps / pf
legit_flag = fpr * (1 - ps) / pf
miss = (1 - sens) * ps / (1 - pf)
assert round(ppost * 100, 2) == 99.24 and round(miss * 100, 2) == 1.32

edit('statistics/bayes-theorem', date=U,
     faq_replace=[('What is P(A | not B)?', 'What is P(A | not B)?',
                   'The chance that A is true even though the evidence was negative, which is the false-negative risk. It depends on the sensitivity and the prior.')],
     replace=[('495 false positives ' + chr(0x2014) + ' so only about 1 in 6', '495 false positives, so only about 1 in 6')],
     faq_add=[("Can Bayes' theorem handle more than two hypotheses?",
               'Yes. For several exclusive causes A₁, A₂, A₃ the posterior of each is P(B|Aᵢ) P(Aᵢ) divided by the sum of P(B|Aⱼ) P(Aⱼ) over all of them. '
               'This calculator covers the common two way case, A against not A.')],
     body_add=f'''## Worked example: how a better specificity changes the answer

Keep the default 1% prior and 95% sensitivity and improve only the false-positive rate. Per 10,000 people there are always 95 true positives, but the number of false positives falls with the rate:

| False-positive rate | False positives per 10,000 | Posterior probability of A |
|---|---|---|
{frows}
Cutting the false-positive rate from 5% to 2% doubles the posterior to 32.4%, while raising sensitivity from 95% to 99% would only lift it to 16.7%, because the false positives come from the 9,900 people without it. This is why confirmation tests for rare conditions are chosen for high specificity.

## Bayes outside medicine: a spam filter

Suppose {ps * 100:.0f}% of incoming mail is spam, the filter flags {sens * 100:.0f}% of spam and wrongly flags {fpr * 100:.1f}% of genuine mail:

- P(flagged) = {sens} × {ps} + {fpr} × {1 - ps:.2f} = **{pf * 100:.2f}%**
- P(spam | flagged) = {sens} × {ps} ÷ {pf:.4f} = **{ppost * 100:.2f}%**
- P(genuine | flagged) = {legit_flag * 100:.2f}%, and P(spam | not flagged) = {miss * 100:.2f}%

Here the prior is high, so a flag is very reliable. The same filter on a mailbox where only 1% of mail is spam would give P(spam | flagged) = {sens * 0.01 / (sens * 0.01 + fpr * 0.99) * 100:.1f}%, which shows that the prior matters as much as the test.

## Practical notes

- **Get the prior from the right population.** Use the prevalence among people like the one being tested, not the national figure.
- **Quote sensitivity and specificity from the same study.** Mixing figures from different trials or cut-off values gives a posterior that no real test achieves.
- **Alarms follow the same arithmetic.** A trip that is rare but monitored by a sensitive detector with even a small false alarm rate will mostly produce nuisance alarms, which is why plants use voting such as two out of three.
''')
print('ok')
