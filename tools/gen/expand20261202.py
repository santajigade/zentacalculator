"""Part C expansion (2026-12-02): 30 pages from tools/upgrade-backlog.txt (no engineering/electrical/electronics pages qualified; featured pages skipped): 18 statistics and 12 math pages. Assembled from six sections; edits applied in place by inplace.edit. Run once on the original files."""

# ======================================================================= SECTION _expand_c1.py
"""Expand (2026-12-02), section c1: statistics/standard-error, statistics/permutations, statistics/empirical-rule,
statistics/measurement-uncertainty, statistics/sum-of-squares.
Rewrites each intro as 2 short paragraphs, adds practice notes, computed reference tables, Common mistakes and FAQs.
Every number is computed here from each page's default inputs and equations. Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
from scipy import stats
U = '2026-12-02'
MINUS = chr(0x2212)


def c(x, d=0):
    return f"{x:,.{d}f}"


# ---------------------------------------------------------------- Standard error
data = [12, 15, 11, 14, 13, 16, 12, 14, 15, 13]
n = len(data)
m = sum(data) / n
s = math.sqrt(sum((x - m) ** 2 for x in data) / (n - 1))
se = s / math.sqrt(n)
assert abs(m - 13.5) < 1e-9 and abs(s - 1.5811) < 1e-4 and abs(se - 0.5) < 1e-4
t9 = stats.t.ppf(0.975, n - 1)
lo, hi = m - t9 * se, m + t9 * se
# population SD by mistake
sp = math.sqrt(sum((x - m) ** 2 for x in data) / n)
se_p = sp / math.sqrt(n)
# samples needed for SE of 0.25 with the same s
n_need = math.ceil((s / 0.25) ** 2)
rows = ''
for k in (3, 5, 10, 20, 30, 60, 120):
    tk = stats.t.ppf(0.975, k - 1)
    rows += f"| {k} | {k - 1} | {tk:.3f} | {tk / 1.959964:.3f} |\n"
assert abs(t9 - 2.262) < 1e-3

edit('statistics/standard-error', date=U,
     intro=("The standard error of the mean measures how far a sample average is likely to sit from the true population mean, and it shrinks as more values are collected. "
            "This standard error calculator takes raw data and returns the SEM, sample standard deviation, count and mean.\n\n"
            "Lab analysts, survey researchers and quality engineers use it to report a mean with its precision, draw error bars and build confidence intervals."),
     phrase='standard error calculator',
     body_add=f'''## Using the exact t multiplier

The "mean ± 2 SE" shortcut assumes a large sample. For the default ten values the 95% multiplier comes from the t distribution with 9 degrees of freedom, t = {t9:.3f}, so the interval is {m:.1f} ± {t9:.3f} × {se:.3f} = **{lo:.2f} to {hi:.2f}**, slightly wider than 13.5 ± 1.00.

| n | Degrees of freedom | t for 95% | Width versus 1.96 |
|---|---|---|---|
{rows}
Below about 30 observations the t multiplier adds noticeable width; with 3 values it is more than twice the normal figure.

## Where the standard error is reported

- **Replicate lab results.** A titration repeated 10 times is reported as mean ± SE or as a 95% interval, so the reader sees how well the average is pinned down.
- **Survey estimates.** The margin of error quoted in a poll is 1.96 times the standard error of the proportion.
- **Process capability studies.** The SE tells you whether a shift in the mean between two production runs is larger than sampling noise.
- **Planning sample size.** Because SE falls with √n, the number of measurements needed for a target precision is n = (s ÷ SE)².

## Common mistakes

- **Using the population standard deviation.** Dividing by n instead of n − 1 for the default data gives s = {sp:.3f} and SE = {se_p:.3f}, understating the uncertainty. Sample data always use n − 1.
- **Plotting SE bars and calling them spread.** SE bars describe the mean only. A reader who takes ±{se:.2f} as the range of individual values misses most of the data, which span 11 to 16.
- **Ignoring correlation between readings.** Values logged every second from a slow process are not independent, so √n overstates the precision. Average over blocks or use the number of independent samples.
- **Comparing two means by overlapping SE bars.** Two means can differ significantly even when their SE bars nearly touch. Use a [two-sample t-test](/statistics/two-sample-t-test/) instead of judging by eye.
- **Pooling different instruments.** Mixing readings from two gauges with different biases inflates s and hides the bias; compute the SE for each source separately.
''',
     faq_add=[('How many measurements do I need for a target standard error?',
               f'Rearrange SE = s ÷ √n to n = (s ÷ SE)². With the default sample standard deviation of {s:.3f}, reaching an SE of 0.25 needs ({s:.3f} ÷ 0.25)² = {(s / 0.25) ** 2:.1f}, so {n_need} measurements, four times the current 10.'),
              ('Why use a t value instead of 1.96 for a small sample?',
               f'With few values the standard deviation itself is uncertain, and the t distribution allows for that. For 10 values the 95% multiplier is {t9:.3f} rather than 1.96; by 120 values the two differ by less than 1%.')],
     min_words=600)

# ---------------------------------------------------------------- Permutations
n_, r_ = 10, 3
P = math.perm(n_, r_)
Pr = n_ ** r_
C = math.comb(n_, r_)
assert (P, Pr, C) == (720, 1000, 120)
# brute-force time at 1 million guesses per second
pw = []
for label, a, L in (('8 lowercase letters, no repeats', 26, 8), ('8 lowercase letters, repeats allowed', 26, 8),
                    ('8 characters from 62, repeats allowed', 62, 8), ('12 characters from 62, repeats allowed', 62, 12)):
    cnt = math.perm(a, L) if 'no repeats' in label else a ** L
    pw.append((label, cnt))
assert pw[0][1] == math.perm(26, 8)


def sci(x):
    e = int(math.floor(math.log10(x)))
    return f"{x / 10 ** e:.2f} × 10<sup>{e}</sup>"


def dur(secs):
    if secs < 86400:
        return f"{secs / 3600:,.1f} hours"
    if secs < 86400 * 365.25:
        return f"{secs / 86400:,.1f} days"
    y = secs / (86400 * 365.25)
    return f"{y:,.1f} years" if y < 1e4 else f"{sci(y)} years"


prow = ''.join(f"| {lb} | {sci(cnt)} | {dur(cnt / 1e6)} |\n" for lb, cnt in pw)
# round-robin: 10 teams, home and away
rr = math.perm(10, 2)
assert rr == 90

edit('statistics/permutations', date=U,
     intro=("A permutation is an ordered arrangement, so ABC and CBA count as different outcomes. "
            "This permutation calculator returns nPr = n! ÷ (n − r)! for any n and r, the count with repetition allowed, and the matching number of combinations for comparison.\n\n"
            "Students, teachers, quiz setters and anyone sizing a password, PIN or schedule use it to count outcomes quickly and to see how much order multiplies the total."),
     phrase='permutation calculator',
     body_add=f'''## Where permutation counts are used

- **Password and PIN strength.** The size of the search space is a permutation count. At one million guesses per second the time to try every option grows very fast with length:

| Code | Arrangements | Time to try all at 10<sup>6</sup>/s |
|---|---|---|
{prow}
- **Fixture lists.** A league of 10 teams where every team plays every other team at home and away needs 10P2 = {rr} matches, because Pune at home to Delhi is a different game from Delhi at home to Pune.
- **Test sequences.** Running 4 machine startup checks in every possible order to find an order dependence means 4! = 24 trials.
- **Seating and rosters.** Ordered assignments such as shift slots, speaker order or lane allocation are all nPr problems.

## Common mistakes

- **Counting order when it does not matter.** Choosing 3 people for a committee is 10C3 = {C}, not 10P3 = {P}. Ask whether swapping two chosen items gives a new outcome.
- **Forgetting identical items.** Arranging the letters of BOOK is not 4! = 24, because the two O are interchangeable; the answer is 24 ÷ 2! = 12.
- **Using nPr when repeats are allowed.** A 3-digit lock with digits 0 to 9 has {Pr:,} settings, since a digit can appear twice; nPr gives only {P}.
- **Treating a round table like a row.** Rotations of a circle are the same arrangement, so 6 guests give (6 − 1)! = 120 seatings, not 720.
- **Entering r larger than n.** Without repetition you cannot arrange 12 items out of 10, so nPr is 0; only the repetition count stays meaningful.
''',
     faq_add=[('What is nP0 and why is it 1?',
               'nP0 = n! ÷ n! = 1 for any n. There is exactly one way to arrange nothing: the empty arrangement. The same reasoning gives 0! = 1, which keeps formulas like nPn = n! ÷ 0! = n! consistent.'),
              ('How do I count arrangements where some positions are fixed?',
               f'Fix those positions first and arrange only what is left. If one of 10 runners is already known to win gold, the silver and bronze places can be filled in 9P2 = {math.perm(9, 2)} ways instead of 10P3 = {P}.')],
     min_words=800)

# ---------------------------------------------------------------- Empirical rule
mu, sg = 170.0, 8.0
Phi = stats.norm.cdf
assert (mu - sg, mu + sg, mu - 2 * sg, mu + 2 * sg, mu - 3 * sg, mu + 3 * sg) == (162, 178, 154, 186, 146, 194)
erows = ''
for k in (0.5, 1.0, 1.282, 1.5, 1.645, 1.96, 2.0, 2.576, 3.0):
    inside = (Phi(k) - Phi(-k)) * 100
    erows += f"| ±{k:g}σ | {mu - k * sg:.1f} to {mu + k * sg:.1f} | {inside:.2f}% | {100 - inside:.2f}% |\n"
above2 = (1 - Phi(2)) * 100
above1 = (1 - Phi(1)) * 100
p186 = Phi(2) * 100
assert abs(above2 - 2.275) < 1e-3
# between 162 and 186: 34.13 + 47.72
mid = (Phi(2) - Phi(-1)) * 100
# Chebyshev at k=2 for heights
cheb = 1 - 1 / 4

edit('statistics/empirical-rule', date=U,
     intro=("The empirical rule says that in a bell-shaped distribution about 68% of values fall within one standard deviation of the mean, 95% within two and 99.7% within three. "
            "This empirical rule calculator turns a mean and standard deviation into those three ranges.\n\n"
            "Students, teachers, quality engineers and analysts use it to sanity-check data, set rough control limits and judge quickly whether a reading is unusual."),
     phrase='empirical rule calculator',
     body_add=f'''## Ranges for other multiples of σ

The 68, 95 and 99.7 figures are rounded. For the default mean of 170 cm and SD of 8 cm, the exact normal shares for other common multiples are:

| Range | Heights (cm) | Inside | Outside (both tails) |
|---|---|---|---|
{erows}
1.645σ and 1.96σ are the two-sided 90% and 95% points; 2.576σ gives 99%.

## Reading one tail

Because the curve is symmetric, the share outside a range splits equally between the tails. Above μ + 1σ (178 cm) lie about {above1:.1f}% of people, and above μ + 2σ (186 cm) about {above2:.2f}%, so 186 cm sits near the {p186:.1f}th percentile. Combining half-ranges works too: between 162 cm (μ − σ) and 186 cm (μ + 2σ) lie {mid:.2f}% of values.

## How it is used in practice

- **Control charts.** Shewhart limits at μ ± 3σ flag a point outside them; for a stable process this happens only about 3 times in 1,000.
- **Instrument checks.** If a transmitter's repeated readings have σ = 0.1% of span, a single reading 0.4% away from the mean is a 4σ event and points to a fault rather than noise.
- **Exam and test scores.** Teachers use the rule to see roughly how many students will fall in each grade band before marking on a curve.

## Common mistakes

- **Applying it to skewed data.** Incomes, waiting times and particle sizes are right-skewed, so the 68% band is off-centre and the tails are unequal. Check a histogram first.
- **Using the 95% band for one tail.** "2σ above the mean" leaves {above2:.2f}% above, not 5%; the 5% is split across both tails.
- **Mixing up σ and the standard error.** The rule describes individual values with σ. A range for the mean uses σ ÷ √n and is much narrower.
- **Treating 3σ as impossible.** Out of 10,000 normal values, about 27 lie beyond ±3σ. A single extreme value is unusual, not proof of an error.
- **Quoting the rule as a guarantee.** For unknown shapes only Chebyshev's bound holds: at least {cheb * 100:.0f}% within 2σ, compared with 95% for normal data.
''',
     faq_add=[('What percentage of values lie above two standard deviations?',
               f'About {above2:.2f}% for normal data. The 4.55% outside ±2σ is shared equally between the two tails, so roughly 1 value in 44 is above μ + 2σ. With the default heights that means about {above2:.1f}% of adults are taller than 186 cm.'),
              ('Can I use the empirical rule to estimate a percentile?',
               f'Yes, roughly. μ is the 50th percentile, μ + σ about the 84th and μ + 2σ about the 97.7th. So a height of 178 cm is near the 84th percentile and 186 cm near the {p186:.1f}th. For any other value use the z-score and the normal distribution.')],
     min_words=700)

# ---------------------------------------------------------------- Measurement uncertainty
us = [0.05, 0.03, 0.02887, 0.02, 0.0]
uc = math.sqrt(sum(u * u for u in us))
Ux = 2 * uc
assert abs(uc - 0.06807) < 1e-5 and abs(Ux - 0.13614) < 1e-5
names = ['Reference standard', 'Repeatability', 'Resolution', 'Temperature effect']
mrows = ''
for i, nm in enumerate(names):
    halved = [u / 2 if j == i else u for j, u in enumerate(us)]
    uh = math.sqrt(sum(u * u for u in halved))
    mrows += f"| {nm} halved | {uh:.5f} | {2 * uh:.5f} | {(1 - uh / uc) * 100:.1f}% |\n"
lin = sum(us)
tol = 0.5
tur = tol / Ux
# repeatability from 5 readings with s = 0.067: s/sqrt(5)
s_rep = 0.03 * math.sqrt(5)
# k=3
U3 = 3 * uc

edit('statistics/measurement-uncertainty', date=U,
     intro=("Every measurement result needs a stated uncertainty, built from contributions such as the reference standard, repeatability, resolution and temperature. "
            "This measurement uncertainty calculator combines up to five standard uncertainties by root-sum-square and multiplies by a coverage factor to give the expanded uncertainty.\n\n"
            "Calibration technicians and metrologists use it for uncertainty budgets, as in [measurement uncertainty for calibration](https://www.instrumentationblog.in/measurement-uncertainty-in-calibration/), and to check the [test uncertainty ratio](https://www.instrumentationblog.in/test-uncertainty-ratio-tur-calibration/)."),
     phrase='measurement uncertainty calculator',
     body_add=f'''## Which contribution to improve first

Because the contributions add as squares, the largest one controls the result. Halving each default term in turn gives:

| Change | u<sub>c</sub> (bar) | U, k = 2 (bar) | Reduction in u<sub>c</sub> |
|---|---|---|---|
{mrows}
Halving the reference standard cuts the uncertainty far more than halving the temperature effect, so money is better spent on the standard than on a tighter lab temperature.

## How an uncertainty budget is built

1. **List the sources.** Reference standard, repeatability, resolution of the unit under test, temperature, hysteresis, drift of the standard since its last calibration.
2. **Type A terms** come from statistics on your own repeated readings: the repeatability here is the standard deviation of the mean, s ÷ √n. Five readings with s = {s_rep:.4f} bar give {s_rep:.4f} ÷ √5 = 0.0300 bar.
3. **Type B terms** come from certificates, specifications and resolution, converted with the divisors in the table above.
4. **Combine and expand.** u<sub>c</sub> = {uc:.5f} bar, U = {Ux:.5f} bar at k = 2, or {U3:.5f} bar at k = 3.
5. **Compare with the tolerance.** For a gauge with a ±{tol} bar tolerance the ratio is {tol} ÷ {Ux:.4f} = {tur:.2f}, short of the common 4:1 target.

## Common mistakes

- **Adding the terms linearly.** 0.05 + 0.03 + 0.02887 + 0.02 = {lin:.5f} bar, which overstates u<sub>c</sub> by {(lin / uc - 1) * 100:.0f}%. Linear addition is only right for fully correlated terms.
- **Entering expanded values as standard ones.** A certificate quoting ±0.10 bar at k = 2 contributes 0.05 bar, not 0.10. Entering 0.10 would raise U to {2 * math.sqrt(0.1 ** 2 + 0.03 ** 2 + 0.02887 ** 2 + 0.02 ** 2):.4f} bar.
- **Using the full resolution as the half-width.** For a display of 0.1 bar the half-width is 0.05 bar, so u = 0.05 ÷ √3 = 0.02887 bar, not 0.1 ÷ √3.
- **Mixing units.** A temperature effect worked out in % of reading or in kPa must be converted to bar before it is entered.
- **Forgetting drift of the standard.** The certificate value applies on its calibration date. Add a term for drift since then, estimated from the history of earlier certificates.
''',
     faq_add=[('What is the difference between Type A and Type B uncertainty?',
               'Type A is evaluated statistically from repeated readings you took, usually as the standard deviation of the mean. Type B is evaluated from other information such as calibration certificates, manufacturer specifications or display resolution. Once both are converted to standard uncertainties they are combined the same way.'),
              ('Is my uncertainty small enough for the instrument being calibrated?',
               f'Compare the tolerance with the expanded uncertainty. A ±{tol} bar gauge checked with the default budget gives a ratio of {tur:.2f}:1. Many quality systems ask for 4:1, which here would need U of 0.125 bar or less, for example by halving the reference standard term.')],
     min_words=600)

# ---------------------------------------------------------------- Sum of squares
d = [2, 4, 4, 4, 5, 5, 7, 9]
nn = len(d)
mn = sum(d) / nn
dev = [x - mn for x in d]
SS = sum(v * v for v in dev)
SQ = sum(x * x for x in d)
assert mn == 5 and SS == 32 and SQ == 232 and SS == SQ - nn * mn ** 2
srows = ''
for x in d:
    v = x - mn
    vs = f"{v:g}".replace('-', MINUS)
    srows += f"| {x} | {vs} | {v * v:g} |\n"
srows += f"| **Σ = {sum(d)}** | **0** | **{SS:g}** |\n"
var_s = SS / (nn - 1)
sd_s = math.sqrt(var_s)
# ANOVA split: groups (2,4,4,4) and (5,5,7,9)
g1, g2 = d[:4], d[4:]
m1, m2 = sum(g1) / 4, sum(g2) / 4
ssw = sum((x - m1) ** 2 for x in g1) + sum((x - m2) ** 2 for x in g2)
ssb = 4 * (m1 - mn) ** 2 + 4 * (m2 - mn) ** 2
assert abs(ssw + ssb - SS) < 1e-12
F = (ssb / 1) / (ssw / (nn - 2))
# integer sum of squares
n10 = 10 * 11 * 21 // 6
assert n10 == sum(i * i for i in range(1, 11))

edit('statistics/sum-of-squares', date=U,
     intro=("The sum of squares adds the squared distance of every value from the mean, giving a single number for the total variation in a data set. "
            "This sum of squares calculator returns that total, the sum of the squared values, the mean and the count.\n\n"
            "Students, analysts and engineers use it as the first step to variance and standard deviation, and to split variation in ANOVA and regression."),
     phrase='sum of squares calculator',
     body_add=f'''## Deviation table for the default data

Writing out each deviation shows where the total of 32 comes from. The deviations always sum to zero, which is why they must be squared before adding.

| x | x − x̄ | (x − x̄)² |
|---|---|---|
{srows}
The single value 9 contributes 16, half the total, which shows how strongly squaring weights values far from the mean. From SS = 32 the sample variance is 32 ÷ 7 = {var_s:.3f} and the sample SD is {sd_s:.3f}.

## Splitting the total: a one-way ANOVA

Suppose the first four values came from machine A and the last four from machine B. Means are {m1:g} and {m2:g}.

| Source | Sum of squares | df | Mean square |
|---|---|---|---|
| Between machines | {ssb:g} | 1 | {ssb:g} |
| Within machines | {ssw:g} | 6 | {ssw / 6:.3f} |
| Total | {SS:g} | 7 | |

F = {ssb:g} ÷ {ssw / 6:.3f} = {F:.2f}. Between-group and within-group SS always add up exactly to the total SS, which is a useful arithmetic check.

## Common mistakes

- **Confusing Σx² with Σ(x − x̄)².** For the default data these are {SQ} and {SS:g}; using 232 as the variation would give a variance more than seven times too large.
- **Squaring the sum.** (Σx)² = {sum(d) ** 2} is not Σx². The computational formula needs both, as Σx² − (Σx)² ÷ n = {SQ} − {sum(d) ** 2} ÷ {nn} = {SS:g}.
- **Dividing by the wrong count.** SS ÷ n is the population variance ({SS / nn:g}); for a sample divide by n − 1 to get {var_s:.3f}.
- **Rounding the mean before squaring.** With a mean like 5.37 rounded to 5.4, every deviation carries the error and the SS drifts; keep full precision until the end.
- **Comparing SS between data sets of different size.** SS grows with every added value, so compare variances or standard deviations instead.
''',
     faq_add=[('Can the sum of squares be zero or negative?',
               'It can never be negative, because every term is a square. It is zero only when every value equals the mean, that is when all the data are identical. A negative result from the computational formula is a rounding error.'),
              ('What is the sum of the squares of 1 to n?',
               f'For the integers 1, 2, ..., n, Σk² = n(n + 1)(2n + 1) ÷ 6. For n = 10 that is 10 × 11 × 21 ÷ 6 = {n10}. This is the sum of squared values, not the sum of squared deviations; for 1 to 10 the deviations from the mean 5.5 give 82.5.')],
     min_words=600)
assert abs(sum((i - 5.5) ** 2 for i in range(1, 11)) - 82.5) < 1e-12

for cid in ('statistics/standard-error', 'statistics/permutations', 'statistics/empirical-rule',
            'statistics/measurement-uncertainty', 'statistics/sum-of-squares'):
    from inplace import body_words
    print(cid, body_words(cid))

# ======================================================================= SECTION _expand_c2.py
"""Expand (2026-12-02), section c2: confidence-interval, normal-distribution, geometric-mean, poisson-probability, probability.
Rewrites the intro as 2 short paragraphs, adds a practical section, a computed reference table, a Common mistakes section and FAQs.
Every number is computed here from each page's default inputs and equations. Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-02'
MINUS = chr(0x2212)


def Phi(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def pct(x, d=2):
    return f"{100 * x:.{d}f}%"


# ---------------------------------------------------------------- Confidence interval
zc, xb, s, n = 1.959964, 50.0, 12.0, 100
E = zc * s / math.sqrt(n)
assert abs(E - 2.352) < 0.001
ci_rows = ''
for nn in (10, 25, 50, 100, 200, 400, 1000):
    e95 = 1.959964 * s / math.sqrt(nn)
    e99 = 2.575829 * s / math.sqrt(nn)
    ci_rows += f"| {nn:,} | {e95:.2f} | {xb - e95:.2f} to {xb + e95:.2f} | {e99:.2f} |\n"
# sample size for a margin of 1.0
n_need = math.ceil((zc * s / 1.0) ** 2)
# prediction range for one new value (large n approximation)
pi_lo, pi_hi = xb - zc * s, xb + zc * s
# t vs z at n = 10
t9 = 2.262157
e_t10 = t9 * s / math.sqrt(10)
e_z10 = zc * s / math.sqrt(10)
# 99% interval at default
E99 = 2.575829 * s / math.sqrt(n)

edit('statistics/confidence-interval', date=U,
     intro=("A confidence interval is a range built around a sample mean that is likely to contain the true population mean. "
            "This confidence interval calculator takes the sample mean, standard deviation, sample size and confidence level and returns the margin of error and both bounds.\n\n"
            "Researchers, quality engineers and lab analysts use it to report how precise an average is, to compare batches or methods, and to judge whether more samples are worth collecting."),
     phrase='confidence interval calculator',
     body_add=f'''## Margin of error against sample size

Standard deviation 12 and mean 50, as in the default example. The margin falls with the square root of n, so each extra sample buys less precision than the one before.

| n | 95% margin | 95% interval | 99% margin |
|---|---|---|---|
{ci_rows}
## Using confidence intervals in practice

A laboratory that reports a mean of 50 from 100 readings should write it as 50 ± {E:.2f} (95%), not just 50. The interval tells the reader how far the true value could plausibly be from the reported one. Quality engineers compare a batch interval against a specification: if the whole interval sits inside the limits, the batch mean is acceptably on target.

When planning a study, run the formula backwards. To get a 95% margin of 1.0 with a standard deviation of 12, you need n = (1.96 × 12 ÷ 1.0)² rounded up, which is {n_need:,} samples. A pilot run gives the standard deviation estimate.

## Common mistakes

- **Using z with a small sample.** With n = 10 the correct t* is 2.262, giving a margin of {e_t10:.2f} instead of the z margin of {e_z10:.2f}. The z interval is about 13% too narrow.
- **Reading the interval as the spread of individual values.** The interval 47.65 to 52.35 is for the mean. About 95% of single values fall between {pi_lo:.1f} and {pi_hi:.1f}, a range ten times wider.
- **Entering the standard error as the standard deviation.** If you already divided by √n, the calculator divides again and the margin comes out 10 times too small for n = 100.
- **Treating overlapping intervals as proof of no difference.** Two means can differ significantly even when their 95% intervals overlap slightly. Use a [two-sample t-test](/statistics/two-sample-t-test/) for the comparison.
- **Ignoring how the sample was taken.** The formula assumes random, independent readings. Readings taken one after another from a drifting instrument give an interval that is too narrow.
''',
     faq_add=[('How many samples do I need for a given margin of error?',
               f'Rearrange the formula: n = (z × s ÷ E)². For a 95% margin of 1.0 with a standard deviation of 12, n = (1.96 × 12)² = {(zc * s) ** 2:.1f}, so collect {n_need:,} samples. Halving the margin needs four times as many.'),
              ('What is the difference between a confidence interval and a prediction interval?',
               f'A confidence interval covers the population mean. A prediction interval covers one future observation and also includes the scatter of individual values. For the default data the 95% confidence interval is 47.65 to 52.35, while a single new reading is expected between about {pi_lo:.1f} and {pi_hi:.1f}.')],
     min_words=600)

# ---------------------------------------------------------------- Normal distribution
mu, sg, a, b = 100.0, 15.0, 85.0, 115.0
pb = Phi((b - mu) / sg)
pbtw = pb - Phi((a - mu) / sg)
assert abs(pb - 0.8413) < 1e-4 and abs(pbtw - 0.6827) < 1e-4
nd_rows = ''
for x in (70, 80, 90, 100, 110, 120, 130, 145):
    z = (x - mu) / sg
    zs = f"{z:+.2f}".replace('-', MINUS)
    nd_rows += f"| {x} | {zs} | {pct(Phi(z))} | {pct(1 - Phi(z))} |\n"
# variance entered by mistake
pb_var = Phi((b - mu) / 225.0)
# sample mean of 9 scores above 105
se9 = sg / 3
p_mean = 1 - Phi((105 - mu) / se9)
# continuity correction: binomial n=100 p=0.5, P(X<=55)
p_cc = Phi((55.5 - 50) / 5)
p_nocc = Phi((55 - 50) / 5)
# process capability: spec 49.8 to 50.2, mean shifted to 50.05
p_in_shift = Phi((50.2 - 50.05) / 0.1) - Phi((49.8 - 50.05) / 0.1)

edit('statistics/normal-distribution', date=U,
     intro=("The normal distribution is the symmetric bell curve that describes measurement errors, test scores, part dimensions and many natural quantities. "
            "This normal distribution calculator finds the probability below, above or between two limits from the mean and standard deviation, and can also work back from a probability to a limit.\n\n"
            "Students, quality engineers and analysts use it to estimate reject rates, set tolerance limits, read percentiles and check how unusual a result is."),
     phrase='normal distribution calculator',
     body_add=f'''## Probability table for μ = 100, σ = 15

Computed from Φ(z) for the default distribution. Use it to check a result or to read percentiles directly.

| x | z | P(X < x) | P(X > x) |
|---|---|---|---|
{nd_rows}
## How it is used in practice

In manufacturing the calculator turns a process mean and standard deviation into a reject rate. The bolt example above has 95.4% within tolerance when centred, but if the mean drifts to 50.05 mm with the same σ, the in-tolerance share falls to {pct(p_in_shift, 1)}. That drop is why process capability indices track centring as well as spread.

For sample averages rather than single values, divide σ by √n first. The mean of 9 IQ scores has a standard deviation of 15 ÷ 3 = 5, so the chance that the average of 9 people exceeds 105 is {pct(p_mean)}, the same as one person exceeding 115.

## Common mistakes

- **Entering the variance instead of the standard deviation.** Typing 225 for σ makes P(IQ < 115) come out as {pct(pb_var, 1)} instead of {pct(pb, 1)}.
- **Swapping the limits.** If a is larger than b the between result goes negative or meaningless. Keep a as the lower limit.
- **Skipping the continuity correction for counts.** For 100 coin flips, P(55 or fewer heads) is {pct(p_cc, 1)} with 55.5 as the limit but {pct(p_nocc, 1)} with 55.
- **Assuming normality for skewed data.** Repair times, incomes and particle sizes are usually right-skewed, so the normal model underestimates the long tail.
- **Using single-value σ for a sample mean.** Probabilities for averages need σ ÷ √n, otherwise unusual averages look common.
''',
     faq_add=[('How do I find the probability for an average of several values?',
               f'Use the standard error σ ÷ √n as the standard deviation. For the average of 9 IQ scores, enter σ = 5. The chance that the average exceeds 105 is {pct(p_mean)}.'),
              ('What is the continuity correction?',
               f'When a normal curve approximates whole-number counts, widen each limit by 0.5. For 100 fair coin flips (mean 50, σ 5), P(55 or fewer heads) uses 55.5 as the limit and gives {pct(p_cc, 1)}.')],
     min_words=600)

# ---------------------------------------------------------------- Geometric mean
data = [1.05, 1.10, 0.95, 1.20]
gm = math.prod(data) ** (1 / len(data))
am = sum(data) / len(data)
assert abs(gm - 1.0712) < 1e-4 and abs(am - 1.075) < 1e-9
logs = [math.log(x) for x in data]
mlog = sum(logs) / len(logs)
assert abs(math.exp(mlog) - gm) < 1e-12
log_str = ', '.join(f"{v:.4f}".replace('-', MINUS) for v in logs)
gm_rows = ''
for r in (0.05, 0.10, 0.20, 0.30, 0.50):
    g = math.sqrt((1 + r) * (1 - r)) - 1
    end = 100 * (1 + r) * (1 - r)
    gm_rows += f"| +{r * 100:.0f}% then {MINUS}{r * 100:.0f}% | 0.00% | {g * 100:.2f}% | {end:.2f} |".replace('|  ', '| ').replace(f"| {g * 100:.2f}%", f"| {MINUS}{abs(g) * 100:.2f}%") + "\n"
# final value of 100 after the four default years
final = 100 * math.prod(data)
assert abs(final - 100 * gm ** 4) < 1e-9
# bacteria counts
cnt = [10, 100, 1000]
gm_c = math.prod(cnt) ** (1 / 3)
am_c = sum(cnt) / 3
# entering percent returns directly: 5, 10, 20 (no negative) gm
wrong = (5 * 10 * 20) ** (1 / 3)

edit('statistics/geometric-mean', date=U,
     intro=("The geometric mean multiplies n positive values together and takes the nth root, giving the typical factor for quantities that compound. "
            "This geometric mean calculator returns it alongside the ordinary arithmetic mean and the count, so you can see how far the two differ.\n\n"
            "Investors use it for average annual returns, microbiologists for bacterial and spore counts, and analysts for growth rates and index numbers where values multiply rather than add."),
     phrase='geometric mean calculator',
     body_add=f'''## Calculating it with logarithms

Multiplying many values can overflow, so software takes the mean of the natural logs and converts back. For the default factors the logs are {log_str}. Their mean is {mlog:.5f}, and e to that power is {gm:.4f}, the same geometric mean. Starting from 100, four years at these factors end at {final:.2f}, exactly what {gm:.4f} compounded four times gives.

## Volatility drag: equal gains and losses

Each pair below has an arithmetic mean return of zero, yet the geometric mean is negative and grows with the swing.

| Two years | Arithmetic mean | Geometric mean per year | 100 becomes |
|---|---|---|---|
{gm_rows}
## Where it is used

- **Fund returns.** Fact sheets quote annualised returns, which are geometric means of yearly factors.
- **Water and food microbiology.** Bathing water and shellfish limits are often set on the geometric mean of coliform counts. Counts of 10, 100 and 1,000 give a geometric mean of {gm_c:.0f} against an arithmetic mean of {am_c:.0f}, so one high sample does not dominate.
- **Price indices.** Many consumer price indices average price relatives geometrically at the lowest level.

## Common mistakes

- **Entering percentages instead of growth factors.** Typing 5, 10 and 20 gives a geometric mean of {wrong:.2f}, which has no meaning as a return. Enter 1.05, 1.10 and 1.20.
- **Forgetting to subtract 1.** A result of {gm:.4f} is a factor. The average return is {(gm - 1) * 100:.2f}%.
- **Averaging speeds or flow rates.** For rates over equal distances or volumes the harmonic mean is correct, not the geometric mean.
- **Mixing periods of different length.** Quarterly and yearly factors cannot go into one list. Convert them all to the same period first.
- **Dropping a zero count.** A zero makes the product zero. Labs usually replace a zero count with half the detection limit and state that they did so.
''',
     faq_add=[('Why do labs use the geometric mean for bacteria counts?',
               f'Counts vary over orders of magnitude and follow a roughly log-normal pattern. The geometric mean of 10, 100 and 1,000 is {gm_c:.0f}, the middle value on a log scale, while the arithmetic mean of {am_c:.0f} is pulled up by the single high count.')],
     min_words=600)

# ---------------------------------------------------------------- Poisson
lam, k = 3.0, 5


def pois(k, lam):
    return lam ** k * math.exp(-lam) / math.factorial(k)


def cdf(k, lam):
    return sum(pois(i, lam) for i in range(k + 1))


P = pois(k, lam)
assert abs(P - 0.1008) < 1e-4 and abs(math.exp(-lam) - 0.0498) < 1e-4
p_ge5 = 1 - cdf(4, lam)
p_rows = ''
for L in (0.5, 1, 2, 3, 4, 5, 6, 8):
    p_rows += f"| {L:g} | {pct(math.exp(-L))} | {pct(1 - math.exp(-L))} | {pct(pois(5, L))} | {pct(1 - cdf(4, L))} |\n"
# staffing: smallest c with P(X <= c) >= 95% for lam = 3
c95 = next(c for c in range(30) if cdf(c, lam) >= 0.95)
# rate estimated from data
calls, hours = 42, 14
# 15-minute window from lam=3 per hour
p15 = 1 - math.exp(-0.75)

edit('statistics/poisson-probability', date=U,
     intro=("The Poisson distribution gives the chance of seeing a certain number of events in a fixed interval when the events occur independently at a steady average rate. "
            "This Poisson probability calculator returns the probability of exactly k events and of none from the average count λ.\n\n"
            "Call centre planners, reliability engineers and quality inspectors use it to size staff, spares and sampling plans for arrivals, failures and defects that occur at random."),
     phrase='poisson probability calculator',
     body_add=f'''## Reference table for different rates

The probability of none, at least one, exactly five and five or more events for a range of λ values.

| λ | P(0) | P(at least 1) | P(exactly 5) | P(5 or more) |
|---|---|---|---|---|
{p_rows}
## How it is used in practice

**Estimating λ.** Count events over a long period and divide by the number of intervals. A help desk that logged {calls} calls in {hours} hours has λ = {calls / hours:g} per hour.

**Staffing and spares.** Find the smallest number c whose cumulative probability reaches your service level. With λ = 3 per hour, P(X ≤ {c95}) = {pct(cdf(c95, lam))}, so planning for {c95} calls covers at least 95% of hours. A maintenance store uses the same logic to set the number of spare parts held for random failures.

**Checking the model.** Compare the variance of your counts with their mean. If the variance is clearly larger, events arrive in bursts and a negative binomial model fits better.

## Common mistakes

- **Answering "at least k" with "exactly k".** The chance of exactly 5 calls is {pct(P)}, but the chance of 5 or more is {pct(p_ge5)}.
- **Keeping λ for the wrong interval.** For a 15-minute window at 3 calls per hour, λ is 0.75 and the chance of at least one call is {pct(p15, 1)}, not 95%.
- **Using one λ for a whole day.** Arrivals that peak at lunchtime need a separate λ for each period.
- **Applying it to linked events.** Failures with a common cause, or customers arriving in groups, are not independent.
- **Entering a fractional k.** The count k must be a whole number. Only λ can be a decimal.
''',
     faq_add=[('What is the probability of 5 or more events when λ is 3?',
               f'Add the probabilities for 0 to 4 and subtract from 1. P(X ≤ 4) = {pct(cdf(4, lam))}, so P(X ≥ 5) = {pct(p_ge5)}.'),
              ('How do I estimate λ from my own data?',
               f'Divide the total number of events by the number of intervals observed. {calls} calls in {hours} hours gives λ = {calls / hours:g} per hour. Use a long enough record that the average is stable.')],
     min_words=600)

# ---------------------------------------------------------------- Probability (two events)
pa, pbb = 0.5, 0.3
pand = pa * pbb
por = pa + pbb - pand
assert abs(pand - 0.15) < 1e-12 and abs(por - 0.65) < 1e-12
pone = por - pand
pr_rows = ''
for p in (0.1, 0.2, 0.3, 0.5, 0.7, 0.9, 0.95, 0.99):
    pr_rows += f"| {pct(p, 0)} | {pct(p * p)} | {pct(2 * p - p * p)} | {pct(2 * p * (1 - p))} | {pct((1 - p) ** 2)} |\n"
# redundant pumps 95% available each
av = 0.95
both_fail = (1 - av) ** 2
series = av * av
# A given B for default independent = pa

edit('statistics/probability', date=U,
     intro=("Probability puts a number from 0 to 1 on how likely an event is, and two independent events combine by simple rules for and, or and not. "
            "This probability calculator takes P(A) and P(B) and returns the chance of both, either, not A and neither.\n\n"
            "Students use it for dice, coins and card problems, while reliability engineers and risk analysts use the same rules to combine the chances of independent failures or outcomes."),
     phrase='probability calculator',
     body_add=f'''## Two events with the same probability

When P(A) = P(B) = p, the combinations follow directly. The table shows how fast the chance of both falls and the chance of either rises.

| p | Both | Either | Exactly one | Neither |
|---|---|---|---|---|
{pr_rows}
## Applying it to redundant equipment

The same rules give the availability of duplicated equipment. Two independent pumps, each available 95% of the time, are both down only {pct(both_fail)} of the time, so a duty and standby pair is available {pct(1 - both_fail)} of the time. If the plant needs both pumps running together (a series arrangement), availability drops to {pct(series)}. Enter 95% for both events: P(A and B) is the series figure and P(A or B) is the redundant figure.

The weak point is independence. Two pumps fed from the same electrical board or the same suction line share a common cause, and the real chance of losing both is far higher than the product suggests.

## Common mistakes

- **Adding probabilities for "or".** 50% + 30% = 80% counts the overlap twice. The correct P(A or B) is {pct(por, 0)}.
- **Multiplying dependent events.** Drawing cards without replacement or failures with a shared cause need conditional probabilities, not P(A) × P(B).
- **Confusing "either" with "exactly one".** P(A or B) includes both happening. Exactly one of them is {pct(por, 0)} {MINUS} {pct(pand, 0)} = {pct(pone, 0)}.
- **Treating mutually exclusive events as independent.** If A and B cannot happen together, P(A and B) is zero and the calculator's product does not apply.
- **Expecting a "due" result.** Independent trials have no memory. After five tails, the next fair toss is still 50% heads.
''',
     faq_add=[('What is the probability that exactly one of the two events happens?',
               f'Subtract the overlap from the "or" result: P(exactly one) = P(A or B) {MINUS} P(A and B). For 50% and 30% that is 65% {MINUS} 15% = {pct(pone, 0)}.'),
              ('How does this apply to redundant equipment?',
               f'Enter each unit\'s availability. For two independent pumps at 95%, P(A or B) = {pct(1 - both_fail)} is the chance at least one is running, and P(A and B) = {pct(series)} is the chance both are. Shared supplies or common causes make the real figure worse.')],
     min_words=600)

# ======================================================================= SECTION _expand_c3.py
"""Expand (2026-12-02), section c3: statistics/binomial-probability, statistics/p-value,
statistics/coefficient-of-variation, statistics/quartiles, statistics/relative-risk.
Rewrites each intro as 2 short paragraphs, adds a practical section, a computed table, a Common mistakes
section and new FAQs. Every number is computed here from each page's default inputs. Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
from scipy import stats
import numpy as np
U = '2026-12-02'
MINUS = chr(0x2212)


def neg(x, d):
    return f"{x:.{d}f}".replace('-', MINUS)


def pct(x, d=2):
    return f"{100 * x:.{d}f}%"


# ---------------------------------------------------------------- Binomial probability
n0, k0, p0 = 10, 3, 0.5
P0 = math.comb(n0, k0) * p0 ** k0 * (1 - p0) ** (n0 - k0)
assert abs(P0 - 0.1171875) < 1e-12
P_atleast3 = 1 - sum(math.comb(10, i) * 0.5 ** 10 for i in range(3))
assert abs(P_atleast3 - 0.9453125) < 1e-12
# acceptance sampling: sample 20, accept the lot if at most 1 defective
oc_rows = ''
oc = {}
for q in (0.01, 0.02, 0.05, 0.10, 0.15, 0.20):
    pa = stats.binom.cdf(1, 20, q)
    p0d = stats.binom.pmf(0, 20, q)
    oc[q] = pa
    oc_rows += f"| {q * 100:.0f}% | {pct(p0d, 1)} | {pct(pa, 1)} | {pct(1 - pa, 1)} |\n"
assert abs(oc[0.05] - (0.95 ** 20 + 20 * 0.05 * 0.95 ** 19)) < 1e-12
# hypergeometric vs binomial: lot of 20 with 4 defective, sample 5, P(no defective)
hyp0 = math.comb(16, 5) / math.comb(20, 5)
bin0 = 0.8 ** 5
# normal approximation failure: n=20, p=0.05
ex0 = 0.95 ** 20
na0 = stats.norm.cdf((0.5 - 1) / math.sqrt(20 * 0.05 * 0.95))

edit('statistics/binomial-probability', date=U,
     intro=("The binomial distribution counts successes in a fixed number of independent trials that each have the same chance of success, such as heads in coin tosses or faulty parts in a sample. "
            "This binomial probability calculator gives the chance of exactly k successes and the expected count.\n\n"
            "Quality inspectors use it to design sampling plans, students use it for probability homework, and engineers use it to judge how many failures a test run can show by chance."),
     phrase='binomial probability calculator',
     body_add=f'''## Binomial probability in acceptance sampling

A common inspection plan takes 20 parts from a lot and accepts the lot if at most 1 is faulty. The chance of acceptance is P(0) + P(1) with n = 20, and plotting it against the true defect rate gives the operating characteristic (OC) curve of the plan:

| True defect rate | P(no faulty part) | P(accept lot, 1 or fewer) | P(reject lot) |
|---|---|---|---|
{oc_rows}
A lot running at 5% defective is still accepted {pct(oc[0.05], 1)} of the time, so a sample of 20 cannot reliably separate 2% from 5%. A larger sample makes the curve steeper. Run the calculator once for k = 0 and once for k = 1 with n = 20 and add the two results to check any row.

## Common mistakes

- **Answering "at least" with the exact value.** P(exactly 3 heads in 10) is 11.72%, but P(at least 3 heads) is {pct(P_atleast3)}. Add the exact values or use the cumulative columns in the table above.
- **Sampling without replacement from a small lot.** Drawing 5 parts from a lot of 20 that holds 4 faulty ones gives P(no faulty part) = {pct(hyp0, 1)} by the hypergeometric distribution, while the binomial with p = 20% gives {pct(bin0, 1)}. The binomial is fine only when the sample is under about 10% of the lot.
- **Using the normal approximation with a small n × p.** With n = 20 and p = 5%, n × p is only 1. The exact chance of zero successes is {pct(ex0, 1)}, but the normal curve with a continuity correction gives {pct(na0, 1)}.
- **Assuming trials are independent when failures cluster.** Parts from the same mould cavity or the same shift tend to fail together, which widens the real spread beyond n × p × (1 − p).
- **Entering k larger than n.** There is no way to get 11 successes in 10 trials, so the probability is zero. Check that n counts trials and k counts successes.
''',
     faq_add=[('What is the probability of at least 3 heads in 10 coin flips?',
               f'{pct(P_atleast3)}. Subtract the chance of 0, 1 or 2 heads from 1: 1 minus (0.10% + 0.98% + 4.39%) gives {pct(P_atleast3)}.'),
              ('How do I check a sampling plan with the binomial distribution?',
               f'Add the exact probabilities for every acceptable number of faulty parts. For a sample of 20 that accepts 1 or fewer, a lot that is 5% defective passes {pct(oc[0.05], 1)} of the time and a 10% defective lot passes {pct(oc[0.10], 1)} of the time.')],
     min_words=560)

# ---------------------------------------------------------------- P-value
p2_z = 2 * (1 - stats.norm.cdf(1.96))
assert abs(p2_z - 0.05) < 1e-4
p2_t = 2 * (1 - stats.t.cdf(1.96, 20))
assert abs(p2_t - 0.0641) < 1e-4
# calibration check: 10 readings, mean 100.12 against reference 100.00, s = 0.15
tcal = 0.12 / (0.15 / math.sqrt(10))
pcal = 2 * (1 - stats.t.cdf(tcal, 9))
pcal_z = 2 * (1 - stats.norm.cdf(tcal))
# critical values table
crit_rows = ''
for df in (1, 2, 5, 10, 20, 30, 60, 120):
    crit_rows += f"| {df} | {stats.t.ppf(0.95, df):.3f} | {stats.t.ppf(0.975, df):.3f} | {stats.t.ppf(0.995, df):.3f} |\n"
crit_rows += f"| ∞ (z) | {stats.norm.ppf(0.95):.3f} | {stats.norm.ppf(0.975):.3f} | {stats.norm.ppf(0.995):.3f} |\n"
assert abs(stats.t.ppf(0.975, 20) - 2.086) < 1e-3
# small t-test treated as z
t5 = 2.2
p_t5 = 2 * (1 - stats.t.cdf(t5, 5))
p_z5 = 2 * (1 - stats.norm.cdf(t5))
# tiny effect with a huge sample: 0.02 SD difference, n = 10000
zbig = 0.02 * math.sqrt(10000)
pbig = 2 * (1 - stats.norm.cdf(zbig))
# F(1, df) and chi-square(1) links
F, dfF = 6.25, 20
pF = 1 - stats.f.cdf(F, 1, dfF)
pF_t = 2 * (1 - stats.t.cdf(math.sqrt(F), dfF))
assert abs(pF - pF_t) < 1e-12

edit('statistics/p-value', date=U,
     intro=("A p-value is the chance of a test statistic at least as extreme as the one observed if the null hypothesis were true. "
            "This p-value calculator turns a z-score, or a t-score with its degrees of freedom, into two-tailed, left-tailed and right-tailed p-values.\n\n"
            "Students, researchers and quality engineers use it to finish a hypothesis test when they already have the statistic, to check software output, or to read a printed result without statistical tables."),
     phrase='p-value calculator',
     body_add=f'''## Where the test statistic comes from in practice

The p-value is the last step of a test. A typical case is a calibration check: ten readings from a transmitter average 100.12 against a reference of 100.00, with a sample standard deviation of 0.15. The one-sample statistic is t = 0.12 ÷ (0.15 ÷ √10) = {tcal:.3f} with 9 degrees of freedom. Choose Student t, enter {tcal:.3f} and df = 9, and the two-tailed p-value is {pcal:.4f}, so the offset is significant at the 5% level. The [one-sample t-test calculator](/statistics/one-sample-t-test/) works out the statistic from the raw summary figures.

## Critical values of t

A statistic beyond the critical value gives a p-value below the chosen α. These are computed from the inverse t distribution:

| df | one-tailed α = 0.05 | two-tailed α = 0.05 | two-tailed α = 0.01 |
|---|---|---|---|
{crit_rows}
## Common mistakes

- **Treating a small-sample t-score as a z-score.** t = 2.2 from a test with 5 degrees of freedom has a two-tailed p of {p_t5:.4f}. Read as z, it gives {p_z5:.4f} and wrongly looks significant.
- **Choosing the tail after seeing the data.** Switching to a one-tailed test because the result went the expected way halves the p-value and doubles the false positive rate. Fix the alternative hypothesis before collecting data.
- **Reading a small p-value as a large effect.** A difference of only 0.02 standard deviations measured on 10,000 items gives z = {zbig:.1f} and p = {pbig:.4f}. Report the size of the effect with its confidence interval as well.
- **Taking p above 0.05 as proof of no difference.** In the calibration example above, the same 0.12 offset measured with only 3 readings would not reach significance, yet the instrument would be just as far off.
- **Using the wrong degrees of freedom.** A one-sample or paired test uses n − 1, a pooled two-sample test n₁ + n₂ − 2, and a Welch test a fractional df from its own formula. The calculator accepts non-integer df.
''',
     faq_add=[('Which degrees of freedom should I enter for a t-score?',
               'For a one-sample or paired t-test use n − 1, where n is the number of readings or pairs. For a two-sample test with pooled variance use n₁ + n₂ − 2. For a Welch test use the fractional value from the Welch formula, which the calculator accepts as it is.'),
              ('Can I get a p-value for an F or chi-square statistic here?',
               f'Only in two special cases. An F statistic with 1 numerator degree of freedom equals t², so F = {F} with (1, {dfF}) df is t = {math.sqrt(F):.2f} with {dfF} df, which gives a two-tailed p of {pF:.4f}. A chi-square statistic with 1 df equals z², so enter its square root as a z-score and read the two-tailed value.')],
     min_words=560)

# ---------------------------------------------------------------- Coefficient of variation
cvd = [98.2, 101.5, 99.8, 100.4, 100.9, 99.1]
m = np.mean(cvd)
s1 = np.std(cvd, ddof=1)
s0 = np.std(cvd, ddof=0)
cv1, cv0 = s1 / m, s0 / m
assert abs(m - 99.983) < 1e-3 and abs(s1 - 1.209) < 1e-3 and abs(100 * cv1 - 1.21) < 5e-3
cv_mean = cv1 / math.sqrt(len(cvd))
bad = [98.2, 110.5, 99.8, 100.4, 100.9, 99.1]
mb, sb = np.mean(bad), np.std(bad, ddof=1)
first3 = cvd[:3]
m3, s3 = np.mean(first3), np.std(first3, ddof=1)
rows = (f"| All six readings, sample (n − 1) | {m:.3f} | {s1:.3f} | {100 * cv1:.2f}% |\n"
        f"| All six readings, population (n) | {m:.3f} | {s0:.3f} | {100 * cv0:.2f}% |\n"
        f"| First three readings only | {m3:.3f} | {s3:.3f} | {100 * s3 / m3:.2f}% |\n"
        f"| 101.5 mistyped as 110.5 | {mb:.3f} | {sb:.3f} | {100 * sb / mb:.2f}% |\n"
        f"| CV of the mean of six (s ÷ √n) | {m:.3f} | {s1 / math.sqrt(6):.3f} | {100 * cv_mean:.2f}% |\n")
# temperature trap
tc = [20.0, 22.0, 24.0]
cv_c = np.std(tc, ddof=1) / np.mean(tc)
cv_k = np.std(tc, ddof=1) / (np.mean(tc) + 273.15)

edit('statistics/coefficient-of-variation', date=U,
     intro=("The coefficient of variation, also called relative standard deviation, is the sample standard deviation divided by the mean and shown as a percentage. "
            "This coefficient of variation calculator takes a list of values and returns the CV, standard deviation and mean.\n\n"
            "Laboratory analysts use it to state assay precision, instrument and quality engineers to judge repeatability, and investors to compare risk per unit of return across funds of different sizes."),
     phrase='coefficient of variation calculator',
     body_add=f'''## How the default figures change

The same six readings give different CVs depending on how they are treated. Each row below is computed from the default data:

| Case | Mean | Standard deviation | CV |
|---|---|---|---|
{rows}
The population formula gives a slightly smaller CV, three readings say little about precision, and a single typing error raises the CV about {100 * sb / mb / (100 * cv1):.0f} times. The last row is the precision of the average itself, which is what matters when the mean of the six is reported.

## Using CV for repeatability checks

To check the repeatability of a balance, a pH meter or a pressure transmitter, apply the same input several times under the same conditions and enter the readings. Keep the operator, method and conditions fixed, otherwise the CV mixes repeatability with reproducibility. Report the CV together with the number of readings and the level at which they were taken, because the CV of most instruments rises near the bottom of their range where the mean is small.

## Common mistakes

- **Using an interval scale.** Readings of 20, 22 and 24 °C give a CV of {100 * cv_c:.2f}%, but the same temperatures in kelvin give {100 * cv_k:.2f}%. Only a scale with a true zero gives a meaningful CV.
- **Mixing sample and population formulas.** For the default data the two give {100 * cv1:.3f}% and {100 * cv0:.3f}%. Use n − 1 for repeat measurements, which are always a sample.
- **Leaving an obvious data entry error in the list.** One mistyped reading turned a {100 * cv1:.2f}% CV into {100 * sb / mb:.2f}%. Look at the values before trusting the result.
- **Pooling runs with different means.** Combining a set near 10 with a set near 100 makes the standard deviation reflect the gap between the sets, not their precision. Work out a CV for each level separately.
- **Quoting a CV from two or three readings.** The CV of a tiny sample is itself very uncertain, so use at least five to ten replicates for a precision statement.
''',
     faq_add=[('How do I calculate the coefficient of variation in Excel?',
               'Use =STDEV.S(range)/AVERAGE(range) and format the cell as a percentage. STDEV.S is the sample standard deviation, which matches this calculator. STDEV.P gives the population version, which is slightly smaller.'),
              ('What is the CV of the mean?',
               f'The standard error divided by the mean, which equals the CV divided by √n. For the six default readings the CV is {100 * cv1:.2f}%, so the CV of their average is {100 * cv1:.2f}% ÷ √6 = {100 * cv_mean:.2f}%.')],
     min_words=560)

# ---------------------------------------------------------------- Quartiles
qd = sorted([1, 3, 5, 6, 7, 8, 9, 12, 15, 21])
q1_7, q2_7, q3_7 = np.percentile(qd, [25, 50, 75], method='linear')
assert (q1_7, q2_7, q3_7) == (5.25, 7.5, 11.25)
q1_6, q3_6 = np.percentile(qd, [25, 75], method='weibull')
lo, hi = qd[:5], qd[5:]
q1_t, q3_t = float(np.median(lo)), float(np.median(hi))
iqr7, iqr6, iqrt = q3_7 - q1_7, q3_6 - q1_6, q3_t - q1_t
fence = lambda a, b: (a - 1.5 * (b - a), b + 1.5 * (b - a))
f7, f6, ft = fence(q1_7, q3_7), fence(q1_6, q3_6), fence(q1_t, q3_t)


def outl(f):
    o = [x for x in qd if x < f[0] or x > f[1]]
    return ', '.join(str(x) for x in o) if o else 'none'


mrows = (f"| Linear interpolation (Excel QUARTILE.INC, this calculator) | {q1_7:g} | {q3_7:g} | {iqr7:g} | {neg(f7[0], 2)} to {f7[1]:g} | {outl(f7)} |\n"
         f"| Exclusive (Excel QUARTILE.EXC, Minitab) | {q1_6:g} | {q3_6:g} | {iqr6:g} | {neg(f6[0], 2)} to {f6[1]:g} | {outl(f6)} |\n"
         f"| Tukey hinges (median of each half) | {q1_t:g} | {q3_t:g} | {iqrt:g} | {neg(ft[0], 2)} to {ft[1]:g} | {outl(ft)} |\n")
flagged = [outl(f) for f in (f7, f6, ft)]
flag_note = ('All three methods flag 21.' if all(x == '21' for x in flagged) else f'Linear interpolation flags 21 ({outl(f7)}), the exclusive method gives {outl(f6)} and Tukey hinges give {outl(ft)}, so whether 21 counts as an outlier depends on the method.')
ext = (q1_7 - 3 * iqr7, q3_7 + 3 * iqr7)
semi = iqr7 / 2

edit('statistics/quartiles', date=U,
     intro=("Quartiles cut sorted data into four groups of equal count, and the interquartile range measures the spread of the middle half. "
            "This quartile calculator returns the five-number summary, the IQR and the 1.5 × IQR outlier fences for any list of numbers.\n\n"
            "Students use it to draw box plots, analysts to describe skewed data such as incomes or response times, and quality engineers to screen process data for readings that need a second look."),
     phrase='quartile calculator',
     body_add=f'''## How much the method matters

The ten default values give three different answers depending on the quartile method. Each row is computed from the same data:

| Method | Q1 | Q3 | IQR | Fences | Flagged |
|---|---|---|---|---|---|
{mrows}
{flag_note} With ten points the method decides borderline cases, so state the method whenever a quartile or an outlier decision is reported.

## Using quartiles on real data

Response times, repair durations and particle sizes are usually skewed, with a long tail on the high side. The median and the IQR describe such data better than the mean and standard deviation, because a handful of slow cases cannot drag them. Service teams often quote the median with the 75th or 90th percentile, and process engineers compare the IQR of one shift with another to see which runs are more consistent. For the default data the extreme outlier fences at 3 × IQR are {neg(ext[0], 2)} and {ext[1]:g}, so 21 is a mild outlier, not an extreme one.

## Common mistakes

- **Finding quartiles from unsorted data.** By hand, the position rule only works after sorting. The calculator sorts the values itself.
- **Comparing quartiles from different software.** Excel's QUARTILE.EXC gives Q3 = {q3_6:g} here while QUARTILE.INC gives {q3_7:g}. Use one method for every group being compared.
- **Deleting flagged points automatically.** A value beyond the fence is a prompt to check the record, the instrument or the sample, not proof of an error.
- **Applying 1.5 × IQR fences to strongly skewed data.** Log-normal data such as particle sizes produce many high "outliers" that are normal for the process. Take logarithms first or use percentiles.
- **Calling a quartile a quarter of the range.** Q1 is the value below which a quarter of the observations fall, which is not the minimum plus a quarter of the range.
''',
     faq_add=[('What is the semi-interquartile range?',
               f'Half the IQR, also called the quartile deviation. For the default data the IQR is {iqr7:g}, so the semi-interquartile range is {semi:g}. For a normal distribution it is about 0.674 standard deviations.'),
              ('Why does Excel QUARTILE.EXC give a different answer?',
               f'QUARTILE.EXC places the quartiles at positions (n + 1)/4 and 3(n + 1)/4, while QUARTILE.INC and this calculator use 1 + (n − 1)/4 and 1 + 3(n − 1)/4. For the ten default values that gives Q1 = {q1_6:g} and Q3 = {q3_6:g} instead of {q1_7:g} and {q3_7:g}.')],
     min_words=560)

# ---------------------------------------------------------------- Relative risk
a, b, cc, d = 30, 70, 10, 90
r1, r0 = a / (a + b), cc / (cc + d)
rr = r1 / r0
orr = a * d / (b * cc)
assert abs(rr - 3) < 1e-12 and abs(orr - 3.857) < 1e-3
se_rr = math.sqrt(1 / a - 1 / (a + b) + 1 / cc - 1 / (cc + d))
lo_rr, hi_rr = math.exp(math.log(rr) - 1.96 * se_rr), math.exp(math.log(rr) + 1.96 * se_rr)
se_or = math.sqrt(1 / a + 1 / b + 1 / cc + 1 / d)
lo_or, hi_or = math.exp(math.log(orr) - 1.96 * se_or), math.exp(math.log(orr) + 1.96 * se_or)
af = (rr - 1) / rr
trows = ''
for base in (0.01, 0.05, 0.10, 0.20, 0.30, 0.40):
    e = 2 * base
    o = (e / (1 - e)) / (base / (1 - base))
    trows += f"| {base * 100:.0f}% | {e * 100:.0f}% | 2.00 | {o:.2f} |\n"
# swapped rows
rr_sw = r0 / r1
# zero cell with Haldane correction
or_h = (5.5 * 100.5) / (95.5 * 0.5)

edit('statistics/relative-risk', date=U,
     intro=("Relative risk and the odds ratio compare how often an outcome happens in an exposed group and an unexposed group, using a 2×2 table of counts. "
            "This relative risk calculator returns the risk ratio, the odds ratio and the absolute risk difference.\n\n"
            "Epidemiologists, clinicians, safety engineers and students use it to read study results, compare injury or failure rates between groups, and explain how much an exposure or treatment really changes the risk."),
     phrase='relative risk calculator',
     body_add=f'''## Confidence intervals for the default table

Using the log method above with the default counts:

- ln RR = {math.log(rr):.4f}, SE = √(1/30 − 1/100 + 1/10 − 1/100) = {se_rr:.4f}
- 95% CI for RR = **{lo_rr:.2f} to {hi_rr:.2f}**
- SE of ln OR = √(1/30 + 1/70 + 1/10 + 1/90) = {se_or:.4f}, so the 95% CI for OR = **{lo_or:.2f} to {hi_or:.2f}**

Both intervals stay above 1, so the higher risk in the exposed group is unlikely to be chance. The attributable fraction among the exposed, (RR − 1) ÷ RR, is {100 * af:.1f}%: two thirds of the cases in the exposed group would not have occurred at the unexposed rate.

## How far the odds ratio drifts from the relative risk

Here the relative risk is held at 2 while the baseline risk rises:

| Unexposed risk | Exposed risk | RR | OR |
|---|---|---|---|
{trows}
Below about 10% the two measures agree closely. At a 40% baseline the OR is several times the RR, which is why an odds ratio from a study of a common outcome should not be read as "times the risk".

## Common mistakes

- **Putting the groups in the wrong rows.** Swapping exposed and unexposed gives RR = {rr_sw:.3f} instead of 3.00. Row one must be the exposed or treated group.
- **Reporting RR from a case-control study.** The number of cases and controls is chosen by the researcher, so a/(a + b) is not a real risk. Only the odds ratio is valid there.
- **Quoting only the relative change.** RR = 3 sounds large, but the risk difference here is 20 percentage points, and the same RR on a 0.1% baseline adds only 0.2 points.
- **Dividing by a zero cell.** If no unexposed person has the outcome, RR and OR are infinite. A common fix adds 0.5 to every cell: with a = 5, b = 95, c = 0, d = 100 the corrected OR is {or_h:.1f}, with a very wide interval.
- **Confusing percentage points with percent.** A risk going from 10% to 30% rises by 20 percentage points, which is a 200% relative increase.
''',
     faq_add=[('How do I calculate the confidence interval for an odds ratio?',
               f'Take the natural log of the OR, find SE = √(1/a + 1/b + 1/c + 1/d), and use exp(ln OR ± 1.96 × SE). For the default table the OR of {orr:.3f} has SE {se_or:.4f} and a 95% interval of {lo_or:.2f} to {hi_or:.2f}.'),
              ('What is the attributable fraction?',
               f'The share of cases among the exposed that is due to the exposure, (RR − 1) ÷ RR. With RR = 3 it is {100 * af:.1f}%, meaning two of every three cases in the exposed group would not have happened at the unexposed risk.')],
     min_words=560)

# ======================================================================= SECTION _expand_c4.py
"""Expand (2026-12-02), section c4: statistics/two-sample-t-test, statistics/control-chart,
statistics/one-sample-t-test, math/arithmetic-sequence, math/system-of-equations.
Rewrites each intro as 2 short paragraphs, adds practice notes, computed tables, Common mistakes and FAQs.
Every number is computed here from each page's default inputs and equations. Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
from scipy import stats
U = '2026-12-02'
MINUS = chr(0x2212)


def neg(x, d):
    return f"{x:.{d}f}".replace('-', MINUS)


# ---------------------------------------------------------------- Two-sample t-test
x1, s1, n1, x2, s2, n2 = 78.4, 6.2, 30, 74.1, 8.9, 25
v1, v2 = s1 ** 2 / n1, s2 ** 2 / n2
se = math.sqrt(v1 + v2)
df = (v1 + v2) ** 2 / (v1 ** 2 / (n1 - 1) + v2 ** 2 / (n2 - 1))
dm = x1 - x2
t = dm / se
p = 2 * stats.t.sf(abs(t), df)
assert abs(se - 2.1094) < 1e-4 and abs(df - 41.69) < 0.01 and abs(p - 0.0479) < 1e-4
ci_rows = ''
ci = {}
for lvl in (0.90, 0.95, 0.99):
    tc = stats.t.ppf(1 - (1 - lvl) / 2, df)
    lo, hi = dm - tc * se, dm + tc * se
    ci[lvl] = (tc, lo, hi)
    ci_rows += f"| {lvl * 100:.0f}% | {tc:.4f} | {neg(lo, 2)} | {hi:.2f} | {'Yes' if lo > 0 else 'No'} |\n"
sp = math.sqrt(((n1 - 1) * s1 ** 2 + (n2 - 1) * s2 ** 2) / (n1 + n2 - 2))
dco = dm / sp
fr = s2 ** 2 / s1 ** 2
tc95, lo95, hi95 = ci[0.95]

edit('statistics/two-sample-t-test', date=U,
     intro=("A two-sample t-test asks whether two independent groups have different population means, using only each group's mean, standard deviation and size. "
            "This two-sample t-test calculator runs Welch's unequal-variance test or the pooled Student's test and returns t, the degrees of freedom and the p-values.\n\n"
            "Quality engineers use it to compare two machines, suppliers or shifts, researchers to compare a treatment group with a control, and analysts to judge an A/B test on an averaged metric."),
     phrase='two-sample t-test calculator',
     body_add=f'''## Confidence interval for the difference

A p-value says only whether the difference could be zero. The interval x̄₁ − x̄₂ ± t* × SE shows how large it plausibly is. For the example data with Welch's {df:.2f} degrees of freedom:

| Confidence level | t* | Lower limit | Upper limit | Excludes 0? |
|---|---|---|---|---|
{ci_rows}
At 95% the interval runs from {lo95:.2f} to {hi95:.2f} points. It only just clears zero, which matches p = {p:.4f}: the groups probably differ, but the true gap could be anything from a trivial fraction of a point to about {hi95:.1f} points.

## How the test is used in practice

- **Machine or supplier comparison.** Take a random sample of parts from each source over several shifts, measure the same characteristic with the same gauge, and test the means. Record the gauge, the dates and the sampling method so the result can be repeated.
- **Clinical and lab studies.** Subjects are randomised into two arms before treatment, so the groups are independent by design.
- **A/B tests on a continuous metric** such as order value or session time. With thousands of users per arm the test detects tiny differences, so judge the size of the gap as well as p.

Report the means, SDs, sizes, the test used (Welch or pooled), t, df, p and the confidence interval. A standardised effect size helps readers compare studies: here Cohen's d = 4.3 ÷ {sp:.3f} = **{dco:.3f}**, using the pooled SD of {sp:.3f}.

## Common mistakes

- **Choosing pooled because it gives the smaller p-value.** In the example the pooled test gives p = 0.0400 against Welch's {p:.4f}. Decide on the method before looking at the result; Welch is the default.
- **Entering the standard error instead of the standard deviation.** Many reports quote mean ± SE. Multiply the SE by √n to get the SD before entering it, or the test becomes far too sensitive.
- **Testing paired data as two samples.** Before-and-after readings on the same units carry a correlation that this test ignores, so it wastes power.
- **Running many pairwise tests.** Comparing four groups two at a time is six tests, and the chance of at least one false positive at α = 0.05 rises to about 26%.
- **Ignoring a large variance ratio.** Here s₂²/s₁² = {fr:.2f}. A ratio like this is exactly when the pooled test misleads, especially when the larger variance sits in the smaller group.
''',
     faq_add=[('How do I get a confidence interval for the difference in means?',
               f'Use x̄₁ − x̄₂ ± t* × SE with the same degrees of freedom as the test. For the default data, 4.3 ± {tc95:.4f} × {se:.4f} gives a 95% interval of {lo95:.2f} to {hi95:.2f}. If the interval excludes zero, the two-tailed test is significant at the matching α.'),
              ("What is Cohen's d for two independent groups?",
               f"It is the difference in means divided by the pooled standard deviation. For the default data the pooled SD is {sp:.3f}, so d = 4.3 ÷ {sp:.3f} = {dco:.3f}, a medium effect by the usual 0.2, 0.5 and 0.8 guide.")],
     min_words=600)

# ---------------------------------------------------------------- Control chart
X, Rb, A2, d2, D4 = 50.0, 2.0, 0.577, 2.326, 2.114
sx = A2 * Rb / 3
assert abs(X + A2 * Rb - 51.154) < 1e-9 and abs(Rb / d2 - 0.8598) < 1e-4
zrows = ''
for k, name in ((3, 'Control limit (3σ)'), (2, 'Zone A / B boundary (2σ)'), (1, 'Zone B / C boundary (1σ)')):
    zrows += f"| {name} | {X - k * sx:.3f} | {X + k * sx:.3f} |\n"
sub = [49.2, 50.6, 50.1, 49.8, 51.0]
sm = sum(sub) / 5
sr = max(sub) - min(sub)
assert abs(sm - 50.14) < 1e-9 and abs(sr - 1.8) < 1e-9
sigma = Rb / d2
cp_tol = 6 * sigma
# shift detectable: probability one subgroup mean beyond UCL after 1 sigma shift
beta = stats.norm.cdf(3 - 1 * math.sqrt(5))
arl = 1 / (1 - beta)
p_false = 2 * stats.norm.sf(3)

edit('statistics/control-chart', date=U,
     intro=("An X-bar and R chart tracks the average and the range of small subgroups taken from a process and flags points outside limits three standard errors from the centre line. "
            "This control chart calculator turns the grand mean, average range and subgroup size into the A₂, D₃, D₄ and d₂ constants and the limits for both charts.\n\n"
            "Quality engineers, line supervisors and Six Sigma teams use it to set up statistical process control, separate normal variation from special causes and estimate process sigma for capability studies."),
     phrase='control chart calculator',
     body_add=f'''## Setting up the chart on the shop floor

1. Pick one measurable characteristic, a capable gauge and a fixed subgroup size, usually 4 or 5 consecutive parts.
2. Take a subgroup at regular intervals, for example every hour. For readings of {', '.join(f'{v}' for v in sub)} g the subgroup mean is **{sm:.2f} g** and the range is {max(sub)} − {min(sub)} = **{sr:.1f} g**.
3. After 20 to 25 subgroups, average the means to get X̿ and the ranges to get R̄, and enter them here.
4. Draw the centre lines and limits, plot every new subgroup as it is taken, and react to signals rather than to individual readings.

A shift of one process sigma ({sigma:.4f} g here) moves each subgroup mean of 5 by √5 = {math.sqrt(5):.3f} standard errors, so the X-bar chart catches it on about 1 in {arl:.1f} subgroups on average. With no shift, a point falls outside the 3σ limits only {p_false * 100:.2f}% of the time.

## Zone limits for the run rules

The Western Electric rules divide the X-bar chart into zones one standard error wide. With σ of the mean = A₂R̄ ÷ 3 = {sx:.4f} g:

| Line | Lower | Upper |
|---|---|---|
{zrows}
Two out of three consecutive points beyond {X + 2 * sx:.3f} g (or below {X - 2 * sx:.3f} g) is a signal even though no point crossed the control limit.

## Common mistakes

- **Using specification limits as control limits.** A tolerance of 50 ± 2 g says nothing about how the process behaves; the limits above come from the data.
- **Mixing subgroup sizes.** The constants depend on n. A subgroup of 4 among subgroups of 5 needs its own limits, or should be dropped.
- **Calculating limits from too little data.** Fewer than about 20 subgroups gives an R̄ that moves noticeably as new data arrives, so the limits wander.
- **Recalculating after every adjustment.** Limits should change only after a deliberate, verified process change, not to make an awkward point disappear.
- **Confusing σ̂ with the standard error.** σ̂ = R̄ ÷ d₂ = {sigma:.4f} g describes individual parts. The X-bar limits use σ̂ ÷ √n. Capability must use σ̂, which puts the natural spread of individual parts at ±3σ̂, a total of {cp_tol:.3f} g.
''',
     faq_add=[('How many subgroups do I need before the control limits can be trusted?',
               'Collect 20 to 25 subgroups for trial limits, roughly 100 individual readings with subgroups of 4 or 5. Remove subgroups with a found and corrected special cause, recalculate, and treat the result as the working limits until the process changes.'),
              ('What are zones A, B and C on a control chart?',
               f'They are bands one standard error wide on each side of the centre line. For the default data, zone C runs from {X - sx:.3f} to {X + sx:.3f} g, zone B out to {X - 2 * sx:.3f} and {X + 2 * sx:.3f} g, and zone A out to the control limits. Run rules such as 2 of 3 points in zone A use them to catch small shifts early.')],
     min_words=600)

# ---------------------------------------------------------------- One-sample t-test
xb, mu0, s, n = 103.2, 100.0, 8.5, 25
se1 = s / math.sqrt(n)
t1 = (xb - mu0) / se1
p1 = 2 * stats.t.sf(abs(t1), n - 1)
assert abs(t1 - 1.8824) < 1e-4 and abs(p1 - 0.0720) < 1e-4
tc = stats.t.ppf(0.975, n - 1)
lo, hi = xb - tc * se1, xb + tc * se1
nrows = ''
for nn in (10, 25, 40, 50, 100):
    se_n = s / math.sqrt(nn)
    tt = (xb - mu0) / se_n
    pp = 2 * stats.t.sf(tt, nn - 1)
    nrows += f"| {nn} | {se_n:.4f} | {tt:.4f} | {pp:.4f} | {'Yes' if pp < 0.05 else 'No'} |\n"
nmin = next(k for k in range(2, 1000) if 2 * stats.t.sf((xb - mu0) / (s / math.sqrt(k)), k - 1) < 0.05)
assert nmin == 30, nmin

edit('statistics/one-sample-t-test', date=U,
     intro=("A one-sample t-test checks whether a sample mean differs from a hypothesised population mean when the population standard deviation is unknown. "
            "This one-sample t-test calculator turns the sample mean, standard deviation and size into the t statistic, degrees of freedom, p-values and Cohen's d.\n\n"
            "Quality inspectors use it to check fill weights or dimensions against a target, lab analysts to test a method against a certified value, and students to learn hypothesis testing step by step."),
     phrase='one-sample t-test calculator',
     body_add=f'''## Confidence interval for the mean

The same numbers give a 95% interval: x̄ ± t* × SE = 103.2 ± {tc:.3f} × 1.7 = **{lo:.2f} g to {hi:.2f} g**. The interval includes 100 g, which is why the two-tailed test at α = 0.05 does not reject μ₀. The test and the interval always agree when they use the same α and df.

## How sample size changes the verdict

Keeping x̄ = 103.2 g and s = 8.5 g but changing the number of packs:

| n | SE (g) | t | p (two-tailed) | Significant at 0.05? |
|---|---|---|---|---|
{nrows}
The 3.2 g overfill becomes significant from n = {nmin} packs. A non-significant result at n = 25 does not show that the machine is on target; it shows the sample was too small to tell.

## Using the test in practice

In a filling or machining check, weigh or measure a random sample spread across the run rather than consecutive parts, so the sample reflects the whole batch. Use a calibrated balance or gauge whose resolution is at least ten times finer than the difference you care about. In a lab, the same test compares repeated measurements of a reference material with its certified value to look for method bias.

## Common mistakes

- **Using n instead of n − 1 for the degrees of freedom.** With small samples this lowers the critical t and overstates significance.
- **Using the population SD formula for s.** Compute s with the n − 1 divisor; most spreadsheets call it STDEV.S.
- **Choosing the tail after seeing the data.** The example is significant one-tailed (p = 0.036) but not two-tailed (p = 0.072); switching tails afterwards doubles the false-positive rate.
- **Reading p > 0.05 as proof that μ = μ₀.** It only means the data are compatible with μ₀; the interval above also allows a mean as high as {hi:.1f} g.
- **Testing non-independent readings.** Repeat measurements of the same pack, or consecutive parts from a drifting process, make s too small and p misleadingly low.
''',
     faq_add=[('How large a sample would make the default result significant?',
               f'With the same mean of 103.2 g and SD of 8.5 g, the two-tailed p-value falls below 0.05 from n = {nmin}. At n = 25 it is {p1:.4f}. Plan the sample size before testing so a real difference of this size is not missed.'),
              ('How does the confidence interval relate to the one-sample t-test?',
               f'A two-tailed test at α rejects μ₀ exactly when μ₀ lies outside the (1 − α) confidence interval. For the default data the 95% interval is {lo:.2f} to {hi:.2f} g, which contains 100 g, so the test does not reject at 0.05.')],
     min_words=600)

# ---------------------------------------------------------------- Arithmetic sequence
a1, d, n = 3, 4, 10
an = a1 + (n - 1) * d
S = n * (a1 + an) / 2
assert an == 39 and S == 210
# which term is 99
k99 = (99 - a1) / d + 1
S99 = k99 * (a1 + 99) / 2
assert k99 == 25 and S99 == 1275
# is 100 a term
k100 = (100 - a1) / d + 1
# savings: 2000 first month, +500 each month, 12 months
sav12 = 2000 + 11 * 500
savS = 12 * (2000 + sav12) / 2
# theatre: 20 seats, +2 per row, 25 rows
row25 = 20 + 24 * 2
seats = 25 * (20 + row25) / 2
# straight-line depreciation 120000, 15000 per year, value after year 5
dep = [120000 - 15000 * k for k in range(0, 9)]
# n for sum to reach 1000 from defaults
nS = next(k for k in range(1, 100) if k * (2 * a1 + (k - 1) * d) / 2 >= 1000)
SnS = nS * (2 * a1 + (nS - 1) * d) / 2
Sprev = (nS - 1) * (2 * a1 + (nS - 2) * d) / 2
rows = [('Theatre seats, 20 in row 1 and 2 more per row', 20, 2, 25, row25, seats),
        ('Savings, 2,000 in month 1 rising by 500 a month', 2000, 500, 12, sav12, savS),
        ('Machine value, 120,000 losing 15,000 a year (year-end values)', 105000, -15000, 8, 105000 - 7 * 15000, None),
        ('Odd numbers 1, 3, 5, ...', 1, 2, 50, 99, 2500)]
assert rows[3][5] == 50 * (1 + 99) / 2
trows = ''
for nm, f, dd, k, last, tot in rows:
    tot_s = '' if tot is None else f"{tot:,.0f}"
    if tot is None:
        tot_s = 'not meaningful'
    trows += f"| {nm} | {f:,} | {MINUS + f'{abs(dd):,}' if dd < 0 else f'{dd:,}'} | {k} | {last:,} | {tot_s} |\n"

edit('math/arithmetic-sequence', date=U,
     intro=("An arithmetic sequence adds the same common difference d to get from one term to the next, as in 3, 7, 11, 15. "
            "This arithmetic sequence calculator finds the nth term and the sum of the first n terms, and solves backwards for the first term, the difference or n.\n\n"
            "Students use it to check homework on progressions, while teachers, planners and accountants use it for any quantity that rises or falls by a fixed step: seating plans, savings schedules and straight-line depreciation."),
     phrase='arithmetic sequence calculator',
     body_add=f'''## Solving for a missing value

Rearranging aₙ = a₁ + (n − 1)d gives each unknown in turn:

- **Which term equals a value?** n = (aₙ − a₁) ÷ d + 1. For 99 in the default sequence, n = (99 − 3) ÷ 4 + 1 = **{k99:.0f}**, and the sum up to it is 25 × (3 + 99) ÷ 2 = **{S99:,.0f}**.
- **Is a value in the sequence at all?** For 100, n = (100 − 3) ÷ 4 + 1 = {k100:.2f}. A fractional n means 100 is not a term.
- **First term from a later term:** a₁ = aₙ − (n − 1)d.
- **Common difference from two terms:** d = (aₙ − a₁) ÷ (n − 1).
- **How many terms to pass a total?** The running sum first reaches 1,000 at n = **{nS}**, where S = {SnS:,.0f} (after {nS - 1} terms it is only {Sprev:,.0f}).

## Arithmetic sequences in everyday problems

| Situation | a₁ | d | n | aₙ | Sₙ |
|---|---|---|---|---|---|
{trows}
The theatre needs {seats:,.0f} seats in total and its last row holds {row25}. The saver puts away {savS:,.0f} over the year. For the machine, the year-end book values form the sequence, but adding them up has no physical meaning, so only aₙ is useful: {105000 - 7 * 15000:,} after 8 years.

## Common mistakes

- **Using n instead of n − 1.** The first term already counts as one step-free term, so a₁₀ = 3 + 9 × 4 = 39, not 3 + 10 × 4 = 43.
- **Counting terms with subtraction alone.** The numbers from 3 to 99 in steps of 4 are 25 terms, not (99 − 3) ÷ 4 = 24. Always add 1.
- **Getting the sign of d wrong.** A falling sequence such as 50, 46, 42 has d = {MINUS}4; entering +4 makes it rise.
- **Applying the arithmetic formulas to a ratio pattern.** 3, 6, 12, 24 doubles each time. Check that the differences, not the ratios, are constant before using this page.
- **Accepting a fractional n.** If the solved term number is not a whole number, the value you entered is not in the sequence.
''',
     faq_add=[('How many terms are there between 3 and 99 in steps of 4?',
               f'Use n = (last − first) ÷ d + 1 = (99 − 3) ÷ 4 + 1 = {k99:.0f}. Forgetting the + 1 is the most common counting error. The sum of those {k99:.0f} terms is {S99:,.0f}.'),
              ('What happens if the calculated number of terms is not a whole number?',
               f'Then the value is not a term of the sequence. For example 100 gives n = {k100:.2f} in the sequence 3, 7, 11, ..., so it falls between the 25th term (99) and the 26th term (103).')],
     min_words=600)

# ---------------------------------------------------------------- System of equations
A1, B1, C1, A2, B2, C2 = 2, 3, 13, 1, -1, -1
D = A1 * B2 - A2 * B1
x = (C1 * B2 - C2 * B1) / D
y = (A1 * C2 - A2 * C1) / D
assert D == -5 and x == 2 and y == 3


def solve(a1, b1, c1, a2, b2, c2):
    dd = a1 * b2 - a2 * b1
    return dd, (c1 * b2 - c2 * b1) / dd, (a1 * c2 - a2 * c1) / dd


# mixture: x + y = 10 kg, 6x + 10y = 84
Dm, xm, ym = solve(1, 1, 10, 6, 10, 84)
assert abs(xm - 4) < 1e-12 and abs(ym - 6) < 1e-12
# two-mesh circuit: R1=4, R2=6, R3=2 shared, V1=12, V2=6 opposing
R1, R2, R3, V1, V2 = 4.0, 6.0, 2.0, 12.0, 6.0
Dc, I1, I2 = solve(R1 + R3, -R3, V1, -R3, R2 + R3, -V2)
I3 = I1 - I2
assert abs((R1 + R3) * I1 - R3 * I2 - V1) < 1e-12
# ill-conditioned pair
cond = []
for c2v in (2.001, 2.002, 2.000):
    dd, xx, yy = solve(1, 1, 2, 1, 1.001, c2v)
    cond.append((c2v, dd, xx, yy))
assert abs(cond[0][2] - 1) < 1e-6 and abs(cond[1][3] - 2) < 1e-6
crows = ''
for c2v, dd, xx, yy in cond:
    crows += f"| x + 1.001y = {c2v:.3f} | {dd:.3f} | {neg(xx + 0.0, 3)} | {yy:.3f} |\n"

edit('math/system-of-equations', date=U,
     intro=("A system of two linear equations ax + by = c has one solution where the two lines cross, none if they are parallel and infinitely many if they are the same line. "
            "This system of equations calculator solves for x and y with Cramer's rule and shows the determinant, which is zero exactly when no unique solution exists.\n\n"
            "Students use it to check substitution and elimination homework, and engineers, chemists and shopkeepers use it for two-unknown problems such as circuit mesh currents, blends and break-even points."),
     phrase='system of equations calculator',
     body_add=f'''## The same example by elimination

Multiply x − y = −1 by 3 to get 3x − 3y = −3, then add it to 2x + 3y = 13. The y terms cancel and 5x = 10, so x = **2**. Substituting into x − y = −1 gives y = **3**, matching Cramer's rule.

## Two-unknown problems from real life

**Blending.** A shop mixes beans costing 6 and 10 per kg to make 10 kg selling at 8.40 per kg. The equations are x + y = 10 and 6x + 10y = 84. The determinant is {Dm}, so x = **{xm:.0f} kg** of the cheaper beans and y = **{ym:.0f} kg** of the dearer ones.

**Circuit mesh currents.** Two loops share a {R3:.0f} Ω resistor. Loop 1 has {R1:.0f} Ω and a {V1:.0f} V source, loop 2 has {R2:.0f} Ω and a {V2:.0f} V source driving the other way. Kirchhoff's voltage law gives {R1 + R3:.0f}I₁ − {R3:.0f}I₂ = {V1:.0f} and −{R3:.0f}I₁ + {R2 + R3:.0f}I₂ = −{V2:.0f}. With D = {Dc:.0f}, I₁ = **{I1:.4f} A**, I₂ = **{neg(I2, 4)} A**, and the shared resistor carries I₁ − I₂ = {I3:.4f} A.

## When nearly parallel lines cause trouble

If D is close to zero the lines are almost parallel and the answer is very sensitive to the inputs. Keep x + y = 2 fixed and change only the right-hand side of the second equation:

| Second equation | D | x | y |
|---|---|---|---|
{crows}
A change of 0.001 in one constant moves the solution from (1, 1) to (0, 2). With measured coefficients, a tiny determinant means the result cannot be trusted to many digits, and rounding the inputs can change the answer completely.

## Common mistakes

- **Not rearranging into ax + by = c first.** For 3y = 2x + 5, enter a = −2, b = 3, c = 5, not a = 2.
- **Dropping a minus sign.** The default second equation x − y = −1 needs b₂ = −1 and c₂ = −1; entering +1 for either gives a different system.
- **Mixing up the columns.** Every x coefficient goes in an a field and every y coefficient in a b field, even when an equation is written as y first.
- **Treating D = 0 as "no solution".** It can also mean infinitely many; check whether one equation is a multiple of the other.
- **Rounding before solving.** As the table shows, rounding coefficients of a near-parallel system can change the solution far more than the rounding itself.
''',
     faq_add=[('Why does a tiny change in one number change the answer so much?',
               'When the determinant is close to zero the two lines are nearly parallel, so moving one line slightly slides the crossing point a long way. In the example on this page, changing a constant from 2.001 to 2.002 moves the solution from (1, 1) to (0, 2).'),
              ('Can I use this calculator for a mixture problem?',
               f'Yes. Write one equation for the total quantity and one for the total value or concentration. Mixing 6 and 10 per kg beans to get 10 kg at 8.40 per kg gives x + y = 10 and 6x + 10y = 84, so x = {xm:.0f} kg and y = {ym:.0f} kg.')],
     min_words=600)

# ======================================================================= SECTION _expand_c5.py
"""Expand (2026-12-02), section c5: math/distance-midpoint, math/factorial, math/geometric-sequence,
math/complex-number, math/vector. Rewrites each intro as 2 short paragraphs, adds a worked example where
missing, a practical section, a computed reference table, a Common mistakes section and new FAQs.
Every number is computed here from each page's default inputs and equations. Run once on the original files."""
import sys, os, math, cmath
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-02'
MINUS = chr(0x2212)


def f(x, d=2):
    s = f"{x:,.{d}f}"
    return s.replace('-', MINUS)


def g(x, d=4):
    s = f"{x:.{d}g}"
    return s.replace('-', MINUS)


# ---------------------------------------------------------------- Distance and midpoint
x1, y1, x2, y2 = 1.0, 2.0, 7.0, 10.0
dx, dy = x2 - x1, y2 - y1
d = math.hypot(dx, dy)
assert abs(d - 10) < 1e-12
# survey grid example (eastings and northings in metres)
E1, N1, E2, N2 = 512340.0, 2105620.0, 512820.0, 2106180.0
dE, dN = E2 - E1, N2 - N1
ds = math.hypot(dE, dN)
brg = math.degrees(math.atan2(dE, dN)) % 360
mE, mN = (E1 + E2) / 2, (N1 + N2) / 2
# section formula 1:3 from point 1
m_, n_ = 1, 3
px, py = (m_ * x2 + n_ * x1) / (m_ + n_), (m_ * y2 + n_ * y1) / (m_ + n_)
assert (px, py) == (2.5, 4.0)
# lat/long degree lengths at 19 deg N
lat = 19.0
km_lat = 111.2
km_lon = 111.32 * math.cos(math.radians(lat))
# metrics table
pairs = [((1, 2), (7, 10)), ((0, 0), (3, 4)), ((-3, 5), (4, -2)), ((2, -1), (-6, 3)), ((0, 0), (5, 12)), ((10, 10), (13, 10))]
rows = ''
for (a1, b1), (a2, b2) in pairs:
    e = math.hypot(a2 - a1, b2 - b1)
    man = abs(a2 - a1) + abs(b2 - b1)
    che = max(abs(a2 - a1), abs(b2 - b1))
    rows += f"| ({f(a1, 0)}, {f(b1, 0)}) | ({f(a2, 0)}, {f(b2, 0)}) | {g(e)} | {man} | {che} |\n"

edit('math/distance-midpoint', date=U,
     intro=("Two points on a coordinate plane are joined by a straight segment whose length comes from the Pythagorean theorem and whose centre is the average of the coordinates. "
            "This distance and midpoint calculator returns that length, the midpoint and the slope from (x₁, y₁) and (x₂, y₂).\n\n"
            "Students use it to check coordinate geometry homework, while surveyors, CAD users and GIS analysts use the same arithmetic on grid coordinates to get chainages, offsets and centre points."),
     phrase='distance and midpoint calculator',
     body_add=f'''## Using it with survey and CAD coordinates

On a projected grid such as UTM, eastings play the part of x and northings the part of y, both in metres. Take station A at E {f(E1, 1)}, N {f(N1, 1)} and station B at E {f(E2, 1)}, N {f(N2, 1)}:

- ΔE = {f(dE, 1)} m and ΔN = {f(dN, 1)} m
- Horizontal distance = √({f(dE, 0)}² + {f(dN, 0)}²) = **{f(ds, 2)} m**
- Midpoint = E {f(mE, 1)}, N {f(mN, 1)}, a handy spot for an intermediate peg
- Grid bearing from A to B = atan2(ΔE, ΔN) = **{f(brg, 2)}°**, measured clockwise from grid north

Note that surveyors put ΔE first inside atan2 because bearings start from north, while the slope in this calculator is Δy ÷ Δx measured from the x axis. In CAD the same distance is what the DIST or MEASURE command reports between two snapped points.

## Straight line, grid and chessboard distance

The Euclidean distance is the shortest straight path. Two other measures turn up in routing, image processing and machine learning: the Manhattan (taxicab) distance |Δx| + |Δy|, for movement along a street grid, and the Chebyshev distance max(|Δx|, |Δy|), for moves like a king on a chessboard.

| Point 1 | Point 2 | Euclidean | Manhattan | Chebyshev |
|---|---|---|---|---|
{rows}
The Euclidean value is never larger than the Manhattan value and never smaller than the Chebyshev value. They are equal only when the two points share an x or a y coordinate.

## Common mistakes

- **Typing a negative difference without brackets.** On many calculators −7² is read as −(7²) = −49, so √(−49 + 49) gives 0 for the points (−3, 5) and (4, −2) instead of 9.899. Square the difference in brackets, (−7)².
- **Mixing the order of subtraction.** For the distance it does not matter, but writing (y₂ − y₁) ÷ (x₁ − x₂) flips the sign of the slope. Keep point 2 minus point 1 in both differences.
- **Using latitude and longitude as x and y.** A degree of latitude is about {km_lat} km, but at {f(lat, 0)}° N a degree of longitude is only {f(km_lon, 1)} km, so the plain formula distorts the result. Convert to grid coordinates first or use a great-circle formula.
- **Mixing units.** One point in metres and the other in feet, or a drawing in millimetres measured against a site plan in metres, gives a result that is off by a constant factor.
- **Expecting a slope for a vertical segment.** When x₁ = x₂ the slope is undefined, although the distance and midpoint are still valid.
''',
     faq_add=[('Can I use this for the distance between two latitude and longitude points?',
               f'Not directly. Degrees of longitude shrink towards the poles, so at {f(lat, 0)}° N one degree of longitude spans about {f(km_lon, 1)} km while one degree of latitude spans about {km_lat} km. For points a few kilometres apart, convert both to a projected grid such as UTM and use this calculator; for longer distances use the haversine great-circle formula.'),
              ('How do I find the point that divides a segment in a given ratio?',
               f'Use the section formula P = ((m x₂ + n x₁) ÷ (m + n), (m y₂ + n y₁) ÷ (m + n)) for a ratio m : n measured from point 1. For the default points (1, 2) and (7, 10) a 1 : 3 split gives ({px}, {f(py, 0)}), a quarter of the way along. The midpoint is the special case m = n.')],
     min_words=600)

# ---------------------------------------------------------------- Factorial
n = 10
fn = math.factorial(n)
dg = math.floor(math.log10(fn)) + 1
assert fn == 3628800 and dg == 7


def tz(k):
    s, p = 0, 5
    while p <= k:
        s += k // p
        p *= 5
    return s


assert tz(10) == 2 and tz(100) == 24
jobs = math.factorial(8)
ratio = math.factorial(100) // math.factorial(98)
assert ratio == 9900
trow = ''
for k in (5, 10, 20, 50, 100, 170):
    ex = math.lgamma(k + 1)
    st = 0.5 * math.log(2 * math.pi * k) + k * (math.log(k) - 1)
    err = (1 - math.exp(st - ex)) * 100
    digits = len(str(math.factorial(k)))
    trow += f"| {k} | {digits} | {tz(k)} | {err:.4f}% |\n"


def dfact(k):
    r = 1
    while k > 1:
        r *= k
        k -= 2
    return r


assert dfact(7) == 105 and dfact(8) == 384
nn = 10 ** 10  # wrong n^n for n=10

edit('math/factorial', date=U,
     intro=("A factorial multiplies every whole number from 1 up to n, so 5! = 5 × 4 × 3 × 2 × 1 = 120. "
            "This factorial calculator returns n! for any n from 0 to 170, the number of digits, and the gamma function value for decimal inputs.\n\n"
            "Students and teachers use it for permutation and combination problems, and engineers and data analysts use it when working with probability distributions, series expansions and scheduling counts."),
     phrase='factorial calculator',
     body_add=f'''## Worked example

With the default n = {n}:

- {n}! = 10 × 9 × 8 × 7 × 6 × 5 × 4 × 3 × 2 × 1 = **{fn:,}**
- Number of digits = floor(log₁₀ {fn:,}) + 1 = floor({math.log10(fn):.4f}) + 1 = **{dg}**
- Trailing zeros = floor(10 ÷ 5) = {tz(10)}, which matches the two zeros at the end of {fn:,}

## Where factorials show up in practice

A planner sequencing 8 jobs on a single machine has 8! = {jobs:,} possible orders, which is why scheduling software uses rules or heuristics instead of trying every order. In a combination formula the factorials should be cancelled before multiplying: 100! ÷ 98! is just 100 × 99 = {ratio:,}, even though 100! alone has 158 digits. Statistical software works with the logarithm of the factorial (the log-gamma function) for the same reason, so it can handle n far above 170 without overflowing.

## Digits, trailing zeros and Stirling accuracy

| n | Digits in n! | Trailing zeros | Stirling error |
|---|---|---|---|
{trow}
Trailing zeros come from Legendre's formula, the sum of floor(n ÷ 5ᵏ). The Stirling error is how far √(2πn)(n ÷ e)ⁿ falls below the true value; it shrinks roughly as 1 ÷ (12n).

## Common mistakes

- **Taking 0! as 0.** 0! is 1. With 0! = 0, the number of ways to choose all n items, n! ÷ (n! × 0!), would be undefined instead of 1.
- **Confusing n! with nⁿ.** 10! is {fn:,}, while 10¹⁰ is {nn:,}, about 2,756 times larger. nⁿ counts sequences where repeats are allowed.
- **Writing (2n)! as 2 × n!.** 6! is 720, while 2 × 3! is only 12.
- **Dividing two huge factorials directly.** 200! ÷ 198! overflows a normal calculator although the answer is just 200 × 199 = {200 * 199:,}. Cancel the common terms first.
- **Reading n!! as (n!)!.** The double factorial multiplies every second number: 7!! = 7 × 5 × 3 × 1 = {dfact(7)}.
''',
     faq_add=[('How many trailing zeros does n! have?',
               f'Count the factors of 5 with Legendre\'s formula: floor(n ÷ 5) + floor(n ÷ 25) + floor(n ÷ 125) and so on. Each 5 pairs with one of the more plentiful 2s to make a 10. So 10! ends in {tz(10)} zeros, 100! ends in {tz(100)} and 170! ends in {tz(170)}.'),
              ('What is a double factorial?',
               f'n!! multiplies n by every second whole number below it down to 1 or 2. So 7!! = 7 × 5 × 3 × 1 = {dfact(7)} and 8!! = 8 × 6 × 4 × 2 = {dfact(8)}. It appears in integrals of powers of sine and cosine and in some physics formulas; it is not the factorial of a factorial.')],
     min_words=600)

# ---------------------------------------------------------------- Geometric sequence
a1, r, N = 2.0, 3.0, 6
an = a1 * r ** (N - 1)
S = a1 * (1 - r ** N) / (1 - r)
assert an == 486 and S == 728
wrong_an = a1 * r ** N
# terms needed for sum above 10,000
need = next(k for k in range(1, 50) if a1 * (1 - r ** k) / (1 - r) > 10000)
S_need = a1 * (1 - r ** need) / (1 - r)
S_prev = a1 * (1 - r ** (need - 1)) / (1 - r)
assert need == 9
# declining balance
V0, dep = 500000.0, 0.15
V5 = V0 * (1 - dep) ** 5
# doubling in 10 steps
rd = 2 ** 0.1
# E12 series
e12 = [10, 12, 15, 18, 22, 27, 33, 39, 47, 56, 68, 82]
erow = ''
for k, v in enumerate(e12):
    t = 10 * 10 ** (k / 12)
    erow += f"| {k + 1} | {t:.3f} | {v} | {(v - t) / t * 100:+.1f}% |\n".replace('+-', MINUS).replace('-', MINUS)
r12 = 10 ** (1 / 12)

edit('math/geometric-sequence', date=U,
     intro=("In a geometric sequence each term is the previous one multiplied by a fixed common ratio, as in 2, 6, 18, 54. "
            "This geometric sequence calculator gives the nth term and the sum of the first n terms, and can solve back for the first term, the ratio or the number of terms.\n\n"
            "Students use it for algebra and series problems, and analysts and engineers use it for compound growth, declining balance depreciation, doubling times and preferred number series."),
     phrase='geometric sequence calculator',
     body_add=f'''## Practical uses of geometric sequences

**Declining balance depreciation.** An asset bought for {f(V0, 0)} that loses 15% of its value each year follows r = 0.85. Its value after 5 years is {f(V0, 0)} × 0.85⁵ = **{f(V5, 0)}**. In the calculator that is a₁ = {f(V0, 0)}, r = 0.85 and n = 6, because the purchase value is term 1.

**Doubling.** A quantity that doubles every 10 steps grows by r = 2^(1/10) = {rd:.4f} per step, about {(rd - 1) * 100:.2f}% each time.

**How many terms reach a target.** For 2, 6, 18 and so on, the sum passes 10,000 at n = {need}: S₈ = {f(S_prev, 0)} and S₉ = {f(S_need, 0)}. Enter the target as Sₙ and clear n to let the calculator solve it, then round up to the next whole term.

## Resistor values: a geometric series in your parts drawer

The E12 resistor series spaces 12 values per decade with ratio 10^(1/12) = {r12:.4f}, so each value is about {(r12 - 1) * 100:.1f}% above the previous one. The standard values are the exact terms rounded to two figures, with a few historical adjustments:

| Term | Exact 10 × 10^((n − 1)/12) | E12 value | Difference |
|---|---|---|---|
{erow}
The same idea gives Renard preferred numbers for shaft sizes and the twelve equal semitones of a musical octave, with r = 2^(1/12).

## Common mistakes

- **Using rⁿ instead of rⁿ⁻¹.** With the defaults this gives {f(wrong_an, 0)} instead of {f(an, 0)}, the 7th term rather than the 6th.
- **Entering a growth rate as the ratio.** A 5% rise per period is r = 1.05, not 5 or 0.05. A 15% fall is r = 0.85.
- **Off by one on the period count.** If the starting value is term 1, the value after k periods is term k + 1.
- **Applying the infinite sum when |r| ≥ 1.** For r = 3 the series has no finite sum; a₁ ÷ (1 − r) would give a meaningless {f(a1 / (1 - r), 0)}.
- **Solving for r with a negative ratio.** Taking an even root of a positive term ratio returns only the positive r, so check alternating signs separately.
''',
     faq_add=[('How many terms of a geometric series are needed to reach a target sum?',
               f'Solve Sₙ = a₁(1 − rⁿ) ÷ (1 − r) for n, which gives n = log(1 − S(1 − r) ÷ a₁) ÷ log r, then round up. For 2, 6, 18 and so on, a target of 10,000 needs n = {need} terms, because S₈ is {f(S_prev, 0)} and S₉ is {f(S_need, 0)}.'),
              ('What common ratio doubles a value in a given number of steps?',
               f'Use r = 2^(1/k) for doubling in k steps. Doubling in 10 steps needs r = {rd:.4f}, a rise of {(rd - 1) * 100:.2f}% per step. The rule of 70 gives a quick check: 70 ÷ {(rd - 1) * 100:.2f} is close to 10.')],
     min_words=600)

# ---------------------------------------------------------------- Complex number
z = complex(3, 4)
rr, th = abs(z), math.degrees(cmath.phase(z))
assert abs(rr - 5) < 1e-12 and abs(th - 53.1301) < 1e-4
# AC load: R 30 ohm, XL 40 ohm, 230 V
R, X, V = 30.0, 40.0, 230.0
Z = complex(R, X)
I = V / abs(Z)
pf = R / abs(Z)
P = I ** 2 * R
Q = I ** 2 * X
# multiplication and division
w = complex(1, 2)
prod = z * w
quot = z / w
assert prod == complex(-5, 10)
assert abs(quot - complex(2.2, -0.4)) < 1e-12
# quadrant table
qrow = ''
for a, b in ((3, 4), (-3, 4), (-3, -4), (3, -4)):
    at2 = math.degrees(math.atan2(b, a))
    naive = math.degrees(math.atan(b / a))
    qrow += f"| {f(a, 0)} {'+' if b > 0 else MINUS} {abs(b)}i | {f(math.hypot(a, b), 0)} | {f(naive, 2)}° | {f(at2, 2)}° |\n"
rad_wrong = 5 * math.cos(53.13)

edit('math/complex-number', date=U,
     intro=("A complex number a + bi can also be written in polar form r∠θ, where r is its distance from the origin and θ its angle from the real axis. "
            "This complex number calculator converts between rectangular and polar form in either direction, with the angle in degrees or radians.\n\n"
            "Electrical engineers use it to handle phasors for "
            "[impedance and reactance in AC circuits](https://www.instrumentationblog.in/impedance-reactance-ac-circuits/), and students use it to check modulus and argument work."),
     phrase='complex number calculator',
     body_add=f'''## Phasors in an AC circuit

A coil with resistance {f(R, 0)} Ω and inductive reactance {f(X, 0)} Ω has impedance Z = {f(R, 0)} + j{f(X, 0)} Ω. Converting it to polar form gives |Z| = **{f(abs(Z), 0)} Ω** at **{f(math.degrees(cmath.phase(Z)), 2)}°**. On a {f(V, 0)} V supply:

- Current = {f(V, 0)} ÷ {f(abs(Z), 0)} = **{f(I, 1)} A**, lagging the voltage by {f(math.degrees(cmath.phase(Z)), 2)}°
- Power factor = cos {f(math.degrees(cmath.phase(Z)), 2)}° = {f(pf, 2)}
- Real power = I²R = {f(P, 0)} W and reactive power = I²X = {f(Q, 0)} var

Engineers write j instead of i because i already stands for current.

## Multiplying and dividing

Multiplication is easiest in polar form: multiply the magnitudes and add the angles. (3 + 4i)(1 + 2i) = {f(abs(z), 0)}∠{f(th, 2)}° × {f(abs(w), 4)}∠{f(math.degrees(cmath.phase(w)), 2)}° = **{f(abs(prod), 4)}∠{f(math.degrees(cmath.phase(prod)), 2)}°**, which converts back to {f(prod.real, 0)} + {f(prod.imag, 0)}i. Division divides the magnitudes and subtracts the angles, giving (3 + 4i) ÷ (1 + 2i) = {f(quot.real, 1)} {MINUS} {f(abs(quot.imag), 1)}i.

## Why the quadrant matters

| z | r | arctan(b ÷ a) | atan2(b, a) |
|---|---|---|---|
{qrow}
All four numbers have the same magnitude, but plain arctan returns only two different angles, so two of its answers point the wrong way. The calculator uses atan2.

## Common mistakes

- **Using arctan(b ÷ a) in the second and third quadrants.** For {MINUS}3 {MINUS} 4i it gives 53.13° instead of {MINUS}126.87°, a phasor pointing the opposite way.
- **Leaving the calculator in radian mode.** 5 × cos(53.13) in radians is {f(rad_wrong, 3)}, not 3.
- **Adding polar numbers by adding magnitudes.** 5∠53.13° plus 5∠{MINUS}53.13° is 6 + 0i, magnitude 6, not 10. Convert to rectangular form to add or subtract.
- **Forgetting that i² = {MINUS}1.** In (3 + 4i)(1 + 2i) the 8i² term becomes {MINUS}8, which is why the real part is {MINUS}5.
- **Dropping the sign of the conjugate.** The conjugate of a + bi is a {MINUS} bi; using it with the wrong sign when dividing leaves an imaginary term in the denominator.
''',
     faq_add=[('How do I multiply or divide complex numbers in polar form?',
               f'Multiply the magnitudes and add the angles; to divide, divide the magnitudes and subtract the angles. For example 5∠53.13° × {abs(w):.4f}∠{math.degrees(cmath.phase(w)):.2f}° = {abs(prod):.4f}∠{math.degrees(cmath.phase(prod)):.2f}°, which is {f(prod.real, 0)} + {f(prod.imag, 0)}i in rectangular form.'),
              ('What is the complex conjugate used for?',
               f'The conjugate of a + bi is a {MINUS} bi, and a number times its conjugate is the real value a² + b². Multiplying top and bottom of a fraction by the conjugate of the denominator clears the i from it: (3 + 4i) ÷ (1 + 2i) = (3 + 4i)(1 {MINUS} 2i) ÷ 5 = {f(quot.real, 1)} {MINUS} {f(abs(quot.imag), 1)}i. In AC power, S = V × I* uses the conjugate of the current.')],
     min_words=600)

# ---------------------------------------------------------------- Vector
a = (3.0, -2.0, 1.0)
b = (1.0, 4.0, 2.0)
ma = math.sqrt(sum(v * v for v in a))
mb = math.sqrt(sum(v * v for v in b))
dt = sum(p * q for p, q in zip(a, b))
cr = (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
mc = math.sqrt(sum(v * v for v in cr))
th = math.degrees(math.acos(dt / (ma * mb)))
assert cr == (-8.0, -5.0, 14.0) and dt == -3 and abs(th - 100.08) < 0.01
th_sin = math.degrees(math.asin(mc / (ma * mb)))
proj = dt / mb
projv = tuple(dt / mb ** 2 * v for v in b)
area = mc / 2
# work example
F = (10.0, 0.0, 5.0)
dd = (4.0, 3.0, 0.0)
W = sum(p * q for p, q in zip(F, dd))
# direction table
drow = ''
for name, v, m in (('a', a, ma), ('b', b, mb), ('a × b', cr, mc)):
    u = [c / m for c in v]
    ang = [math.degrees(math.acos(c)) for c in u]
    drow += f"| {name} | ({', '.join(f(c, 4) for c in u)}) | {f(ang[0], 2)}° | {f(ang[1], 2)}° | {f(ang[2], 2)}° |\n"
# check cross product is perpendicular to both
assert abs(sum(p * q for p, q in zip(cr, a))) < 1e-12 and abs(sum(p * q for p, q in zip(cr, b))) < 1e-12

edit('math/vector', date=U,
     intro=("A vector has a size and a direction, and two vectors can be combined into a dot product, which is a number, or a cross product, which is a new vector. "
            "This vector calculator returns both magnitudes, a · b, a × b and the angle between two 3D vectors.\n\n"
            "Physics and engineering students use it for work, torque and force resolution, and CAD, robotics and game developers use it to find normals, projections and angles."),
     phrase='vector calculator',
     body_add=f'''## Using the results

**Work done by a force.** A force F = (10, 0, 5) N moving an object through d = (4, 3, 0) m does work W = F · d = 10 × 4 + 0 × 3 + 5 × 0 = **{f(W, 0)} J**. Only the part of the force along the motion counts.

**Projection.** With the default vectors, the scalar projection of a onto b is a · b ÷ |b| = {f(dt, 0)} ÷ {f(mb, 4)} = **{f(proj, 4)}**. The negative sign says a points partly against b. The vector projection is (a · b ÷ |b|²) b = ({', '.join(f(c, 4) for c in projv)}).

**Area of a triangle.** The triangle with sides a and b from a common corner has area |a × b| ÷ 2 = {f(mc, 4)} ÷ 2 = **{f(area, 4)}** square units.

**Surface normal.** In 3D graphics and CAD, the cross product of two edges of a face gives the normal used for lighting and for checking which way a surface faces. Here a × b = ({', '.join(f(c, 0) for c in cr)}) has a zero dot product with both a and b, confirming it is perpendicular to each.

## Unit vectors and direction angles

Dividing a vector by its magnitude gives the unit vector, and the arccos of each component is the angle it makes with the x, y and z axes:

| Vector | Unit vector | Angle to x | Angle to y | Angle to z |
|---|---|---|---|---|
{drow}
The squares of each unit vector's components add up to 1, which is a quick check on the arithmetic.

## Common mistakes

- **Swapping the order of the cross product.** b × a = ({', '.join(f(-c, 0) for c in cr)}), the opposite direction to a × b. For torque, the order is r × F.
- **Finding the angle from the cross product.** arcsin(|a × b| ÷ (|a||b|)) gives {f(th_sin, 2)}°, but the true angle is {f(th, 2)}°. Arcsin cannot tell an obtuse angle from an acute one, so use the dot product.
- **Leaving z blank for a 2D vector.** Enter 0 for both z components, or the calculator has no value to work with.
- **Using rounded magnitudes in arccos.** For nearly parallel vectors, rounding can push a · b ÷ (|a||b|) just above 1, which has no arccos. Keep full precision until the last step.
- **Treating the dot product as a vector.** a · b is a single number; it has no direction and cannot be added to a vector.
''',
     faq_add=[('How do I project one vector onto another?',
               f'The scalar projection of a onto b is a · b ÷ |b|, and the vector projection is (a · b ÷ |b|²) × b. For a = (3, {MINUS}2, 1) and b = (1, 4, 2) the scalar projection is {f(proj, 4)} and the vector projection is ({", ".join(f(c, 4) for c in projv)}). Engineers use this to split a force into components along and across a member.'),
              ('How do I find the area of a triangle or parallelogram from two vectors?',
               f'The parallelogram spanned by a and b has area |a × b|, and the triangle with the same two sides has half that. For the default vectors |a × b| = {f(mc, 4)}, so the parallelogram is {f(mc, 4)} and the triangle {f(area, 4)} square units.')],
     min_words=600)

# ======================================================================= SECTION _expand_c6.py
"""Expand (2026-12-02), section c6: math/linear-interpolation, math/torus, math/polygon,
math/fraction-to-decimal, math/pyramid-volume.
Rewrites each intro as 2 short paragraphs, adds the missing worked example, practical notes, a computed
reference table and a Common mistakes section, and adds FAQs. Every number is computed here from each
page's default inputs and equations. Run once on the original files."""
import sys, os, math
from fractions import Fraction
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-02'
MINUS = chr(0x2212)


def c(x, d=0):
    return f"{x:,.{d}f}"


def neg(x, d):
    return f"{x:.{d}f}".replace('-', MINUS)


# ---------------------------------------------------------------- Linear interpolation
def lerp(x1, y1, x2, y2, x):
    return y1 + (x - x1) * (y2 - y1) / (x2 - x1)


x1, y1, x2, y2 = 20.0, 0.99821, 30.0, 0.99565
assert abs(lerp(x1, y1, x2, y2, 25) - 0.99693) < 1e-9
# inverse interpolation: temperature at which density is 0.99700 g/cm3
yt = 0.99700
xt = x1 + (yt - y1) * (x2 - x1) / (y2 - y1)
assert abs(xt - 24.7266) < 1e-3
# tabulated water density (g/cm3, CRC handbook, 5 figures)
tab = {20: 0.99821, 22: 0.99777, 24: 0.99730, 25: 0.99705, 26: 0.99679, 28: 0.99624, 30: 0.99565}
rows = ''
for T in (22, 24, 25, 26, 28):
    wide = lerp(20, tab[20], 30, tab[30], T)
    err = (wide - tab[T]) * 1e5
    rows += f"| {T} °C | {tab[T]:.5f} | {wide:.5f} | {neg(err, 1)} |\n"
close25 = lerp(24, tab[24], 26, tab[26], 25)
assert abs(close25 - 0.997045) < 1e-9
# vapour pressure of water (kPa): linear vs logarithmic interpolation at 25 C
p20, p25, p30 = 2.3392, 3.1699, 4.2469
lin_p = lerp(20, p20, 30, p30, 25)
log_p = math.exp(lerp(20, math.log(p20), 30, math.log(p30), 25))
lin_e = (lin_p - p25) / p25 * 100
log_e = (log_p - p25) / p25 * 100
assert abs(lin_p - 3.29305) < 1e-4 and abs(log_p - 3.1519) < 1e-3

edit('math/linear-interpolation', date=U,
     intro=("Engineering tables list values only at fixed steps, so anything in between is estimated by drawing a straight line through the two nearest rows. "
            "This linear interpolation calculator does that for steam tables, density charts or sensor calibration points, and it also solves the inverse problem.\n\n"
            "Engineers, technicians and students use it whenever a lookup falls between rows. The error depends on how closely the curve follows a straight line, the [sensor linearity](https://www.instrumentationblog.in/what-is-sensor-linearity/)."),
     phrase='linear interpolation calculator',
     body_add=f'''## Inverse interpolation

The same straight line answers the opposite question. At what temperature does water reach 0.99700 g/cm³? Rearranged, x = x₁ + (y − y₁)(x₂ − x₁) ÷ (y₂ − y₁):

- x = 20 + (0.99700 − 0.99821) × 10 ÷ (0.99565 − 0.99821)
- x = 20 + ({neg(yt - y1, 5)} × 10) ÷ ({neg(y2 - y1, 5)}) = **{xt:.2f} °C**

In the calculator, clear the x field and type 0.997 into the result field to get the same answer.

## How much error does a wide table step add?

The table compares handbook water densities with values interpolated across the full 20 to 30 °C step. The error is in units of 0.00001 g/cm³.

| Temperature | Handbook density | Interpolated from 20 and 30 °C | Error (×10⁻⁵) |
|---|---|---|---|
{rows}
The error peaks near the middle of the step, as it does for any smoothly curved function. Using the closer 24 and 26 °C rows instead gives {close25:.6f} g/cm³ at 25 °C, within 0.000005 of the handbook figure. Halving the step cuts the error to roughly a quarter, because the error of a straight chord grows with the square of the spacing.

## Where interpolation is used in practice

- **Steam and refrigerant tables.** Enthalpy, specific volume and saturation temperature are read between pressure rows, often twice for superheated steam (double interpolation).
- **Thermocouple and RTD tables.** A transmitter reading of millivolts or ohms is turned into temperature by inverse interpolation between the reference table rows.
- **Calibration certificates.** The correction at a reading between two test points is interpolated from the certificate's error column.
- **Tank strapping tables.** Volume at a measured dip between two tabulated levels is interpolated in the same way.

## Common mistakes

- **Pairing the wrong x with the wrong y.** Typing 30 °C with the 20 °C density reverses the slope and gives a value outside the bracket. Check that the result lies between y₁ and y₂.
- **Interpolating exponential data on a linear scale.** Water vapour pressure is 2.3392 kPa at 20 °C and 4.2469 kPa at 30 °C. A straight line gives {lin_p:.4f} kPa at 25 °C, {lin_e:.1f}% high against the true 3.1699 kPa. Interpolating the logarithm of pressure gives {log_p:.4f} kPa, only {neg(log_e, 1)}% off.
- **Using rows that do not bracket the value.** Two rows on the same side of x turn the job into extrapolation, which magnifies any curvature.
- **Interpolating across a phase change.** In a steam table, a row in the liquid region and a row in the superheated region describe different states. Interpolate within one region only.
- **Rounding the slope too early.** The density slope here is only {neg((y2 - y1) / 10, 6)} per °C, so rounding it to three decimals would wipe it out completely.
''',
     faq_add=[('When should I interpolate on a logarithmic scale?',
               f'When the data grows or decays exponentially, such as vapour pressure, reaction rate or attenuation. Interpolate ln(y) linearly and take the exponential of the result. For water vapour pressure at 25 °C this gives {log_p:.3f} kPa against {lin_p:.3f} kPa for a plain straight line, and the true value is 3.170 kPa.'),
              ('How much does a closer table spacing improve accuracy?',
               'For smooth data the error of a straight chord is proportional to the square of the step. Halving the spacing cuts the error to about one quarter, and a step one tenth as wide cuts it to about one hundredth.')],
     min_words=600)

# ---------------------------------------------------------------- Torus
R, r = 10.0, 3.0
V = 2 * math.pi ** 2 * R * r * r
A = 4 * math.pi ** 2 * R * r
assert abs(V - 1776.53) < 0.01 and abs(A - 1184.35) < 0.01
sec = math.pi * r * r
path = 2 * math.pi * R
assert abs(sec * path - V) < 1e-9
# hollow tube: wall 0.4 cm on the default ring
ri = r - 0.4
Vmat = 2 * math.pi ** 2 * R * (r * r - ri * ri)
# common error: R taken as the inner radius (7 cm)
V_wrong = 2 * math.pi ** 2 * 7 * r * r
# r taken as the diameter (6 cm)
V_wrong2 = 2 * math.pi ** 2 * R * 6 * 6
# O-ring rubber volume for 50 mm ID rings, NBR at 1.25 g/cm3
rho = 1.25
orow = ''
for d in (1.78, 2.62, 3.53, 5.33, 6.99):
    Ro = (50 + d) / 2 / 10  # cm
    ro = d / 2 / 10
    v = 2 * math.pi ** 2 * Ro * ro * ro
    orow += f"| 50 × {d:.2f} mm | {(50 + 2 * d):.2f} mm | {v:.3f} cm³ | {v * rho:.2f} g |\n"
Ro1, ro1 = (50 + 3.53) / 2 / 10, 3.53 / 2 / 10
assert abs(math.pi * ro1 ** 2 * 2 * math.pi * Ro1 - 2 * math.pi ** 2 * Ro1 * ro1 ** 2) < 1e-12 and 1.6 < 2 * math.pi ** 2 * Ro1 * ro1 ** 2 < 1.7

edit('math/torus', date=U,
     intro=("A torus is the ring or doughnut shape traced when a circle of radius r sweeps around an axis at distance R from its centre. "
            "This torus volume calculator gives the volume and surface area with Pappus's theorem, together with the inner and outer diameters of the ring.\n\n"
            "Seal designers use it to work out O-ring rubber volume and gland fill, and engineers use it for toroidal tanks, inner tubes, coil formers and ring-shaped castings."),
     phrase='torus volume calculator',
     body_add=f'''## Checking the result with Pappus's theorem

For the default ring the tube cross-section is π × 3² = {sec:.3f} cm² and its centre travels 2π × 10 = {path:.3f} cm around the axis. Multiplying the two gives {V:.2f} cm³, the same as 2π²Rr². This view is useful when the tube is not round: any cross-section area times its centroid path length gives the volume of the ring.

## Rubber in standard O-rings

O-rings are tori, so the formula gives the rubber volume directly. The table uses a 50 mm inner diameter, standard metric cross-sections and NBR at about 1.25 g/cm³. Here R = (ID + section) ÷ 2 and r = section ÷ 2.

| O-ring (ID × section) | Outer diameter | Rubber volume | Mass (NBR) |
|---|---|---|---|
{orow}
## How the torus formula is used in practice

- **Gland fill.** Seal designers divide the O-ring volume by the volume of the groove around the circumference. A fill of about 75 to 85% leaves room for swell and thermal expansion.
- **Toroidal tanks.** LPG tanks for cars sit in the spare wheel well. Their water capacity is the torus volume minus the wall material.
- **Pipe and tube rings.** A ring bent from tube has a material volume of 2π²R(r₀² − rᵢ²). With a 0.4 cm wall on the default ring, that is {Vmat:.1f} cm³ of metal.
- **Toroidal transformer cores.** Core volume sets core loss, so it is found from the same R and r (or from a rectangular section times 2πR).

## Common mistakes

- **Using the inner radius as R.** R runs to the centre of the tube, not to its inner edge. Entering 7 cm instead of 10 cm for the default ring gives {V_wrong:.1f} cm³, {(1 - V_wrong / V) * 100:.0f}% too low.
- **Entering the tube diameter as r.** Typing 6 cm for a 6 cm thick tube gives {c(V_wrong2, 1)} cm³, four times the real volume, because r is squared.
- **Taking an O-ring's outside diameter as its size.** Catalogue sizes quote the inner diameter and the section. Convert with R = (ID + section) ÷ 2 before calculating.
- **Applying the formula when r is larger than R.** The tube then passes through the axis and overlaps itself, so 2π²Rr² counts the overlap twice.
- **Using total surface area for a hollow tube's paint or plating.** The calculator gives the outer skin only. A tube open at the ends also has an inner skin of 4π²Rrᵢ.
''',
     faq_add=[('How much rubber is in an O-ring?',
               f'Treat it as a torus with R = (ID + section) ÷ 2 and r = section ÷ 2. A 50 × 3.53 mm O-ring holds about {2 * math.pi ** 2 * Ro1 * ro1 ** 2:.3f} cm³ of rubber, roughly {2 * math.pi ** 2 * Ro1 * ro1 ** 2 * rho:.2f} g of NBR at 1.25 g/cm³.'),
              ('How do I find the material volume of a ring bent from tube?',
               f'Subtract the hollow torus from the solid one: V = 2π²R(r₀² − rᵢ²), where r₀ and rᵢ are the outer and inner tube radii. A ring with R = 10 cm, r₀ = 3 cm and a 0.4 cm wall contains {Vmat:.1f} cm³ of material.')],
     min_words=600)

# ---------------------------------------------------------------- Polygon
n, s = 6, 10.0
tot = (n - 2) * 180
ia = tot / n
ea = 360 / n
dg = n * (n - 3) / 2
P = n * s
Ap = n * s * s / (4 * math.tan(math.pi / n))
Rc = s / (2 * math.sin(math.pi / n))
ri_ = s / (2 * math.tan(math.pi / n))
assert tot == 720 and ia == 120 and ea == 60 and dg == 9 and P == 60
assert abs(Ap - 259.81) < 0.01
assert abs(Ap - 0.5 * P * ri_) < 1e-9
# hex nut sizes (ISO 4032 across flats, mm)
nuts = [('M6', 10), ('M8', 13), ('M10', 16), ('M12', 18), ('M16', 24), ('M20', 30), ('M24', 36)]
nrow = ''
for m, af in nuts:
    side = af / math.sqrt(3)
    ac = 2 * side
    ar = 6 * side * side / (4 * math.tan(math.pi / 6))
    nrow += f"| {m} | {af} mm | {side:.2f} mm | {ac:.2f} mm | {ar:.1f} mm² |\n"
assert abs(2 * 10 / math.sqrt(3) - 11.547) < 1e-3
# common error: tan in degrees treated as radians
A_bad = n * s * s / (4 * math.tan(180 / n))
# octagon from circumradius
Ao = 0.5 * 8 * 10 ** 2 * math.sin(2 * math.pi / 8)

edit('math/polygon', date=U,
     intro=("A regular polygon has all sides equal and all angles equal, so its angles, area and perimeter follow from the number of sides and one length. "
            "This regular polygon calculator returns the angle sum, each interior and exterior angle, the number of diagonals, the perimeter and the area.\n\n"
            "Students use it for geometry homework, while machinists, tilers and woodworkers use it to set out hexagonal nuts, octagonal frames, paving patterns and mitre angles."),
     phrase='polygon calculator',
     body_add=f'''## Worked example

A regular hexagon with 10 cm sides, the default:

- Sum of interior angles = (6 − 2) × 180° = **{tot}°**
- Each interior angle = 720° ÷ 6 = **{ia:.0f}°**, each exterior angle = 360° ÷ 6 = **{ea:.0f}°**
- Diagonals = 6 × (6 − 3) ÷ 2 = **{dg:.0f}**
- Perimeter = 6 × 10 = **{P:.0f} cm**
- Area = 6 × 10² ÷ (4 × tan 30°) = **{Ap:.2f} cm²**

The circumradius is {Rc:.2f} cm and the inradius is {ri_:.3f} cm. As a check, half the perimeter times the inradius gives 0.5 × 60 × {ri_:.3f} = {0.5 * P * ri_:.2f} cm², the same area.

## Hexagon nut dimensions

A hex nut is a regular hexagon. Its spanner size is the distance across flats, twice the inradius, and the distance across corners is twice the circumradius. The side and area below are computed from ISO 4032 across-flats sizes.

| Thread | Across flats | Side length | Across corners | Hexagon area |
|---|---|---|---|---|
{nrow}
## Setting out polygons in practice

- **Mitre angle.** Each joint of an n-sided frame is cut at half the exterior angle, 180° ÷ n. An octagonal frame needs 22.5° cuts and a hexagonal one 30°.
- **Drawing on a circle.** Mark the circumradius with compasses and step around with chords of length s. For a hexagon the chord equals the radius, which is why a compass marks six equal steps around a circle.
- **Bar stock.** The smallest round bar that a hexagon or square can be machined from has a diameter equal to the distance across corners.

## Common mistakes

- **Evaluating tan in degrees as if it were radians.** π ÷ n is in radians. A spreadsheet that receives 180 ÷ 6 = 30 as radians gives {neg(A_bad, 1)} cm² for the default hexagon instead of {Ap:.1f} cm².
- **Using the spanner size as the side length.** A 13 mm nut has 13 mm across the flats, but each side is only {13 / math.sqrt(3):.2f} mm.
- **Applying "each interior angle" to an irregular polygon.** The sum (n − 2) × 180° holds for every simple polygon, but dividing it by n only works when all angles are equal.
- **Mixing up circumradius and inradius.** For a hexagon with 10 cm sides they differ by {Rc - ri_:.2f} cm, enough to make a cut-out too tight or too loose.
- **Counting sides as diagonals.** n(n − 3) ÷ 2 counts only the lines through the inside. The 6 sides of the hexagon are not among its 9 diagonals.
''',
     faq_add=[('How do I find the side of a hexagon from the across-flats size?',
               f'Divide the across-flats distance by √3. A 10 mm hex has sides of {10 / math.sqrt(3):.3f} mm and measures {20 / math.sqrt(3):.3f} mm across the corners.'),
              ('What is the area of a regular polygon from its circumradius?',
               f'A = ½ n R² sin(360° ÷ n). A regular octagon drawn inside a circle of 10 cm radius has an area of {Ao:.2f} cm².')],
     min_words=600)

# ---------------------------------------------------------------- Fraction to decimal
a, b = 3, 8
dd = a / b
assert dd == 0.375 and dd * 100 == 37.5
mm = dd * 25.4
assert abs(mm - 9.525) < 1e-9


def period(den):
    """length of the non-repeating part and of the repeating block of 1/den"""
    pre = 0
    while den % 2 == 0 or den % 5 == 0:
        if den % 2 == 0:
            den //= 2
        else:
            den //= 5
        pre += 1
    if den == 1:
        return pre, 0
    k, x = 1, 10 % den
    while x != 1:
        x = x * 10 % den
        k += 1
    return pre, k


def digits(num, den, nd):
    out, rem = [], num % den
    for _ in range(nd):
        rem *= 10
        out.append(str(rem // den))
        rem %= den
    return ''.join(out)


prow = ''
for den in (3, 6, 7, 9, 11, 12, 13, 17):
    pre, k = period(den)
    dg_ = digits(1, den, pre + k)
    block = dg_[pre:]
    shown = '0.' + dg_[:pre] + '(' + block + ')'
    prow += f"| 1/{den} | {shown} | {pre} | {k} |\n"
assert period(7) == (0, 6) and period(12) == (2, 1) and period(17) == (0, 16)
# long division digits of 3/8
assert digits(3, 8, 3) == '375'
# mixed-start repeating decimal 0.1666...
assert Fraction(15, 90) == Fraction(1, 6)
# rounding error from 0.33 vs 1/3
err33 = (1 / 3 - 0.33) / (1 / 3) * 100
assert Fraction(33, 100) != Fraction(1, 3)

edit('math/fraction-to-decimal', date=U,
     intro=("Any fraction becomes a decimal when the numerator is divided by the denominator. Some decimals stop, such as 3/8 = 0.375, while others repeat forever. "
            "This fraction to decimal calculator converts a fraction to a decimal and a percentage, and works backwards to find a missing numerator.\n\n"
            "Students use it to check homework, and machinists, carpenters and cooks use it to turn inch fractions, recipe quantities and shares into decimals and percentages."),
     phrase='fraction to decimal calculator',
     body_add=f'''## Worked example

Convert the default 3/8 by long division. 8 does not go into 3, so write 0. and bring down zeros:

- 30 ÷ 8 = 3 remainder 6
- 60 ÷ 8 = 7 remainder 4
- 40 ÷ 8 = 5 remainder 0, so the division stops

3/8 = **{dd}**, and multiplying by 100 gives **{dd * 100:g}%**. On a drawing, a 3/8 inch hole is {dd} × 25.4 = **{mm:.3f} mm**. The division stopped because 8 = 2³ has no prime factor other than 2.

## How long is the repeating block?

For a unit fraction 1/n, the remainders in long division can take at most n − 1 values, so the repeating block is never longer than n − 1 digits. The table, computed by long division, shows the digits before the repeat and the length of the repeating block (in brackets).

| Fraction | Decimal | Digits before repeat | Repeating block length |
|---|---|---|---|
{prow}
Factors of 2 and 5 in the denominator add the digits before the repeat, which is why 1/6 and 1/12 start with non-repeating digits.

## Converting a decimal with a non-repeating start

For 0.1666…, only the 6 repeats. Multiply by 10 to move the non-repeating digit left of the point and by 100 to shift one full block: 100x = 16.666… and 10x = 1.666…. Subtracting gives 90x = 15, so x = 15/90 = **1/6**.

## Common mistakes

- **Dividing the wrong way.** 8 ÷ 3 = 2.667, not the 0.375 that 3/8 should give. The numerator (top) is always divided by the denominator (bottom).
- **Converting a rounded repeating decimal back.** 0.33 is 33/100, not 1/3. Rounding 1/3 to two places already loses {err33:.0f}% of its value, which matters when the decimal is multiplied by a large quantity.
- **Typing a mixed number as written.** 2 3/4 is not 2.3/4. Convert it to an improper fraction first (11/4) or add 0.75 to 2.
- **Confusing the decimal with the percentage.** 3/8 is 0.375, which is 37.5%, not 0.375%.
- **Leaving the fraction unsimplified before judging it.** 6/30 looks as if it should repeat because of the 3 in 30, but it simplifies to 1/5 = 0.2 exactly.
''',
     faq_add=[('How many digits repeat in 1/7?',
               'Six. 1/7 = 0.142857142857…, and the block 142857 repeats forever. 7 is a prime for which the block reaches the maximum length of 7 − 1 = 6 digits.'),
              ('How do I convert 0.1666… to a fraction?',
               'Let x = 0.1666…. Then 100x = 16.666… and 10x = 1.666…. Subtracting gives 90x = 15, so x = 15/90 = 1/6.')],
     min_words=600)

# ---------------------------------------------------------------- Pyramid
l, w, h = 6.0, 6.0, 4.0
Vp = l * w * h / 3
sl = math.sqrt(h * h + (w / 2) ** 2)
ed = math.sqrt(h * h + (l / 2) ** 2 + (w / 2) ** 2)
LA = l * sl + w * sl
TA = LA + l * w
assert Vp == 48 and sl == 5 and LA == 60 and TA == 96 and abs(ed - 5.831) < 1e-3
face = math.degrees(math.atan(h / (w / 2)))
edge_ang = math.degrees(math.atan(h / math.hypot(l / 2, w / 2)))
assert abs(face - 53.13) < 0.01
# stockpile: sand at 1,600 kg/m3
mass_t = Vp * 1.6
# cone of same width and height
Vc = math.pi * (w / 2) ** 2 * h / 3
# height from slant height
# common error: using slant height as height
V_bad = l * w * sl / 3
arow = ''
for ang in (30, 35, 40, 45, 52):
    hh = 3 * math.tan(math.radians(ang))
    arow += f"| {ang}° | {hh:.3f} m | {36 * hh / 3:.2f} m³ |\n"

edit('math/pyramid-volume', date=U,
     intro=("A pyramid holds exactly one third of the volume of a prism with the same base and height. "
            "This pyramid volume calculator works for right rectangular and square pyramids and also gives the slant heights, lateral edge, lateral area and total surface area.\n\n"
            "Students use it for solid geometry, and builders, quarry staff and engineers use it for hip roofs, hopper bottoms, spire cladding and the volume of material in square stockpiles."),
     phrase='pyramid volume calculator',
     body_add=f'''## Face and edge angles

The default 6 m × 6 m × 4 m pyramid has faces sloping at atan(4 ÷ 3) = **{face:.2f}°** to the base, and its corner edges rise at atan(4 ÷ {math.hypot(3, 3):.3f}) = **{edge_ang:.2f}°**. The face angle is the pitch a roofer works with; the edge angle is the hip rafter slope.

## Square piles at different slopes

A loose material heaped on a square 6 m base comes to a point at a height set by its slope. The table shows the height h = 3 × tan(angle) and the volume l × w × h ÷ 3 for common slopes. Dry sand rests at about 30° to 35° and crushed stone at about 40°.

| Face slope | Height | Volume |
|---|---|---|
{arow}
## Using the calculator in practice

- **Stockpile tonnage.** A 6 m square pile 4 m high holds 48 m³. At a bulk density of 1,600 kg/m³ for dry sand, that is {mass_t:.1f} t.
- **Hip roofs.** A pyramid roof over a square plan has a sloped area equal to the lateral area, so the default shape needs {LA:.0f} m² of covering before laps and waste.
- **Hopper bottoms.** An inverted pyramid below a bin that runs to a point holds l × w × h ÷ 3. A hopper that ends in a smaller square outlet is a frustum, so use the [frustum volume calculator](/math/frustum-volume/) for it.

## Common mistakes

- **Entering the slant height as the height.** The calculator needs the vertical height. Using the 5 m slant height for the default shape gives {V_bad:.0f} m³ instead of 48 m³.
- **Forgetting the one third.** l × w × h alone is the volume of the box around the pyramid, three times too much.
- **Confusing the slant height with the lateral edge.** The slant height runs down the middle of a face ({sl:.0f} m here); the edge runs to a corner ({ed:.3f} m) and is always longer.
- **Treating a cone as a pyramid.** A cone 6 m across and 4 m high holds {Vc:.2f} m³, about {Vc / Vp * 100:.1f}% of the square pyramid with the same width and height.
- **Ordering material for the total area on a roof.** The base l × w is not covered on a roof, so use the lateral area.
''',
     faq_add=[('How do I find the height of a pyramid from its slant height?',
               f'For a square pyramid with side a, h = √(s² − (a/2)²). A slant height of 5 m on a 6 m base gives h = √(25 − 9) = 4 m.'),
              ('How much bigger is a square pyramid than a cone of the same width and height?',
               f'The cone holds π/4 of the pyramid, about {math.pi / 4 * 100:.1f}%. For a 6 m width and 4 m height the pyramid holds 48 m³ and the cone {Vc:.2f} m³.')],
     min_words=600)
