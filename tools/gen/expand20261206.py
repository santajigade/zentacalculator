"""Part C expansion (2026-12-06): 30 pages. No priority pages and no engineering/electrical/electronics pages qualified; the physics/chemistry/math/statistics backlog lines and the remaining biology, construction, ecology and finance lines are featured pages and were skipped. 30 non-featured pages from the top of the rest of the backlog (20 health, 10 conversion). Assembled from six sections; edits applied in place by inplace.edit. Run once on the original files."""

# ======================================================================= SECTION _expand_c1.py
"""Expand (2026-12-06), section c1: health/ldl-cholesterol, health/qtc, health/egfr,
health/pregnancy-weight-gain, health/iv-drip-rate.
Rewrites each intro as 2 short paragraphs, adds worked examples, practice notes, computed reference tables,
Common mistakes and FAQs. Every number is computed here from each page's default inputs and equations.
Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-06'
M = chr(0x2212)


def c(x, d=0):
    return f"{x:,.{d}f}"


# ---------------------------------------------------------------- LDL cholesterol
tc, hdl, tg = 200.0, 50.0, 150.0
ldl = tc - hdl - tg / 5
nhdl = tc - hdl
ratio = tc / hdl
assert ldl == 120 and nhdl == 150 and ratio == 4.0
# same patient in mmol/L
tc_m, hdl_m, tg_m = tc / 38.67, hdl / 38.67, tg / 88.57
ldl_m = tc_m - hdl_m - tg_m / 2.2
assert abs(ldl_m * 38.67 - ldl) < 0.6
# effect of triglycerides on calculated LDL (TC 200, HDL 50)
trows = ''
for t in [50, 100, 150, 200, 300, 399]:
    trows += f"| {t} | {t / 5:.0f} | {tc - hdl - t / 5:.0f} | {nhdl:.0f} |\n"
# LDL to non-HDL gap = TG/5 (VLDL estimate)
vldl = tg / 5
# Follow-up: diet change to TC 185, HDL 52, TG 110
tc2, hdl2, tg2 = 185.0, 52.0, 110.0
ldl2 = tc2 - hdl2 - tg2 / 5
assert ldl2 == 111
drop = (ldl - ldl2) / ldl * 100

edit('health/ldl-cholesterol', date=U,
     intro=("LDL is the cholesterol carried by low density lipoprotein particles, the main driver of plaque in arteries. "
            "This LDL cholesterol calculator estimates it from total cholesterol, HDL and triglycerides with the Friedewald formula, and adds non-HDL cholesterol and the total to HDL ratio.\n\n"
            "Patients use it to make sense of a lipid report, and students and health workers use it to check "
            "calculated LDL values and see why high triglycerides make the estimate unreliable."),
     phrase='LDL cholesterol calculator',
     body_add=f'''## Worked example in both unit systems

The default lipid panel is total cholesterol {tc:.0f}, HDL {hdl:.0f} and triglycerides {tg:.0f} mg/dL.

1. Estimate VLDL cholesterol as triglycerides ÷ 5 = {tg:.0f} ÷ 5 = {vldl:.0f} mg/dL.
2. LDL = {tc:.0f} {M} {hdl:.0f} {M} {vldl:.0f} = **{ldl:.0f} mg/dL** (near optimal, 100 to 129).
3. Non-HDL = {tc:.0f} {M} {hdl:.0f} = **{nhdl:.0f} mg/dL**, and the total to HDL ratio is {tc:.0f} ÷ {hdl:.0f} = **{ratio:.1f}**.

A lab that reports in mmol/L would show the same panel as {tc_m:.2f}, {hdl_m:.2f} and {tg_m:.2f} mmol/L. Using triglycerides ÷ 2.2 gives LDL = {tc_m:.2f} {M} {hdl_m:.2f} {M} {tg_m / 2.2:.2f} = **{ldl_m:.2f} mmol/L**, which converts back to {ldl_m * 38.67:.0f} mg/dL. The two systems agree, so the only thing that changes is the triglyceride divisor.

If a later panel after diet changes reads {tc2:.0f}, {hdl2:.0f} and {tg2:.0f} mg/dL, the calculated LDL falls to {ldl2:.0f} mg/dL, a drop of {drop:.1f}%. Part of that fall comes from lower triglycerides rather than from fewer LDL particles, which is one reason clinicians look at non-HDL cholesterol as well.

## How triglycerides change the estimate

With total cholesterol fixed at {tc:.0f} and HDL at {hdl:.0f} mg/dL:

| Triglycerides (mg/dL) | VLDL estimate (TG ÷ 5) | Calculated LDL | Non-HDL |
|---|---|---|---|
{trows}
The gap between non-HDL and LDL is simply the VLDL estimate. As triglycerides rise, a fixed divisor of 5 becomes less accurate, and above 400 mg/dL the formula should not be used at all.

## How the numbers are measured

A standard lipid panel measures total cholesterol, HDL and triglycerides directly from a blood sample. LDL is usually calculated rather than measured, which is why this formula matters. Many labs now report LDL with the Martin and Hopkins or Sampson equations, which adjust the triglyceride divisor, so your report may differ slightly from the Friedewald value here. A direct LDL test is ordered when triglycerides are very high.

## Common mistakes

- **Mixing units.** Entering a total cholesterol in mmol/L next to an HDL in mg/dL gives a meaningless result. Convert every value to mg/dL first.
- **Using the formula on a non-fasting sample with high triglycerides.** After a fatty meal triglycerides can jump, which pushes the calculated LDL down and makes it look better than it is.
- **Ignoring HDL on its own.** A good LDL with HDL under 40 mg/dL in men or 50 mg/dL in women still raises the total to HDL ratio.
- **Treating one result as final.** Cholesterol varies from test to test by several percent, so trends over repeated panels matter more than one reading.
- **Reading a population range as a personal target.** People with diabetes or known heart disease are often given much lower LDL goals by their doctor.
''',
     faq_add=[("Why is my lab's LDL different from this calculator?",
               "Many labs now use the Martin and Hopkins or Sampson equation, or measure LDL directly. These give slightly different values from Friedewald, especially when triglycerides are high or LDL is low."),
              ("Do I need to fast before a cholesterol test?",
               "Often not. Non-fasting panels are widely accepted for routine screening. Your doctor may ask for a fasting test if triglycerides were high, because a recent meal raises them and lowers calculated LDL.")])

# ---------------------------------------------------------------- QTc
qt, hr = 400.0, 75.0
rr = 60 / hr
baz = qt / math.sqrt(rr)
fri = qt / rr ** (1 / 3)
fra = qt + 154 * (1 - rr)
hod = qt + 1.75 * (hr - 60)
assert abs(rr - 0.8) < 1e-12 and round(baz) == 447 and round(fri) == 431 and round(fra) == 431 and round(hod) == 426
spread = max(baz, fri, fra, hod) - min(baz, fri, fra, hod)
# QT at which Bazett hits 450 and 500 ms at 75 bpm
qt450 = 450 * math.sqrt(rr)
qt500 = 500 * math.sqrt(rr)
# small boxes at 25 mm/s: 1 small box = 40 ms
boxes = qt / 40
rr_boxes = rr * 1000 / 40
# reference: QT that gives Fridericia QTc of 450 ms at various heart rates
qrows = ''
for h in [50, 60, 75, 90, 110]:
    r = 60 / h
    qrows += f"| {h} bpm | {r:.3f} s | {450 * math.sqrt(r):.0f} ms | {450 * r ** (1 / 3):.0f} ms |\n"

edit('health/qtc', date=U,
     intro=("The QT interval on an ECG shortens as the heart beats faster, so it is corrected to a standard rate of 60 bpm before comparing readings. "
            "This QTc calculator applies the Bazett, Fridericia, Framingham and Hodges formulas side by side.\n\n"
            "Nurses, pharmacists and doctors use it when starting or monitoring medicines that can prolong QT, "
            "and students use it to see how much the choice of formula matters at fast or slow heart rates."),
     phrase='QTc calculator',
     body_add=f'''## Worked example at the default heart rate

QT is {qt:.0f} ms and the heart rate is {hr:.0f} bpm.

1. RR interval = 60 ÷ {hr:.0f} = **{rr:.3f} s**.
2. Bazett: {qt:.0f} ÷ √{rr:.1f} = {qt:.0f} ÷ {math.sqrt(rr):.4f} = **{baz:.0f} ms**.
3. Fridericia: {qt:.0f} ÷ {rr:.1f}<sup>1/3</sup> = {qt:.0f} ÷ {rr ** (1 / 3):.4f} = **{fri:.0f} ms**.
4. Framingham: {qt:.0f} + 154 × (1 {M} {rr:.1f}) = **{fra:.0f} ms**.
5. Hodges: {qt:.0f} + 1.75 × ({hr:.0f} {M} 60) = **{hod:.0f} ms**.

The four results span {spread:.0f} ms. Bazett lands just under the common 450 ms threshold for men, while the other three sit near 430 ms. At this heart rate Bazett would cross 450 ms once the raw QT reaches {qt450:.0f} ms, and 500 ms at a QT of {qt500:.0f} ms.

## Measured QT that gives a QTc of 450 ms

| Heart rate | RR | QT for Bazett 450 | QT for Fridericia 450 |
|---|---|---|---|
{qrows}
Below 60 bpm a given QT looks shorter after correction, and above 60 bpm it looks longer. The gap between the two formulas widens at fast rates, which is why Fridericia is often preferred in tachycardia and in drug trials.

## Reading QT from a paper ECG

At the standard paper speed of 25 mm/s one small box is 40 ms. A QT of {qt:.0f} ms spans {boxes:.0f} small boxes, and an RR interval of {rr:.1f} s spans {rr_boxes:.0f} small boxes. Machine readings are a useful start, but automated QT often misplaces the end of the T wave when a U wave is present, so many units ask for a manual check using the tangent method in lead II or V5.

## Common mistakes

- **Entering RR in milliseconds into a formula that expects seconds.** The square root of 800 is not the square root of 0.8, and the result is off by a factor of about 28.
- **Relying on Bazett at high heart rates.** At 110 bpm Bazett can label a normal QT as prolonged, prompting unnecessary changes to medicines.
- **Measuring the U wave as part of the T wave.** Including a U wave adds tens of milliseconds and inflates every corrected value.
- **Ignoring a wide QRS.** Bundle branch block lengthens QT without the same arrhythmia risk, so many clinicians use the JT interval instead.
- **Comparing QTc values from different formulas.** Use the same formula on serial ECGs, or a trend can appear that is only a change of method.
''',
     faq_add=[("How do I calculate QTc in atrial fibrillation?",
               "The RR interval varies beat to beat, so average QT and RR over about 10 beats, or correct several beats and average the QTc values. A single beat after a long or short pause can be misleading."),
              ("Is a QTc of 500 ms an emergency?",
               "It is a recognised high risk threshold, and medicines that prolong QT are usually reviewed urgently. Whether it is an emergency depends on symptoms, electrolytes and the full ECG, so it needs prompt clinical assessment.")])

# ---------------------------------------------------------------- eGFR
def egfr(cr, age, s):
    k = 0.9 - 0.2 * s
    a = -0.302 + 0.061 * s
    return 142 * min(cr / k, 1) ** a * max(cr / k, 1) ** -1.2 * 0.9938 ** age * (1 + 0.012 * s)


cr, age = 1.0, 50
g = egfr(cr, age, 0)
gf = egfr(cr, age, 1)
f1 = (cr / 0.9) ** -1.2
f2 = 0.9938 ** age
assert abs(g - 142 * f1 * f2) < 1e-9
G = round(g)
stage = 'G1 (normal or high)' if g >= 90 else 'G2 (mildly decreased)'
umol = cr * 88.4
# age trend at Scr 1.0 male
arows = ''
for a in [30, 40, 50, 60, 70, 80]:
    arows += f"| {a} | {egfr(1.0, a, 0):.0f} | {egfr(0.8, a, 1):.0f} |\n"
# creatinine rise 1.0 -> 1.3
g13 = egfr(1.3, age, 0)
fall = (g - g13) / g * 100

edit('health/egfr', date=U,
     intro=("Estimated glomerular filtration rate (eGFR) describes how much blood the kidneys filter each minute, scaled to a standard body size. "
            "This eGFR calculator uses the race free CKD-EPI 2021 equation with serum creatinine, age and sex, and shows the matching CKD stage.\n\n"
            "Patients use it to understand a kidney function result, and pharmacists, nurses and students use it "
            "to see how age and small creatinine changes move eGFR across stage boundaries."),
     phrase='eGFR calculator',
     body_add=f'''## Worked example with the default inputs

A {age}-year-old man has a serum creatinine of {cr:.1f} mg/dL ({umol:.0f} µmol/L).

1. For men κ = 0.9 and α = {M}0.302. Scr ÷ κ = {cr:.1f} ÷ 0.9 = {cr / 0.9:.3f}, which is above 1, so the min term is 1 and the max term is {cr / 0.9:.3f}<sup>{M}1.200</sup> = {f1:.4f}.
2. Age term = 0.9938<sup>{age}</sup> = {f2:.4f}.
3. eGFR = 142 × {f1:.4f} × {f2:.4f} = **{g:.1f}, reported as {G} mL/min/1.73 m²**, stage {stage}.

A woman of the same age and the same creatinine gets {gf:.0f}, because women of the same creatinine typically have less muscle mass, so the equation uses a lower κ. If the man's creatinine rose to 1.3 mg/dL, eGFR would fall to {g13:.0f}, a drop of {fall:.0f}%, even though creatinine only rose by 30%.

## eGFR by age at a fixed creatinine

| Age | Male, Scr 1.0 mg/dL | Female, Scr 0.8 mg/dL |
|---|---|---|
{arows}
The age term lowers eGFR by about 0.6% a year, so an unchanged creatinine gives a lower eGFR as people get older. Stage G2 in an older adult with no protein in the urine is often not kidney disease.

## How eGFR is used in practice

Labs calculate eGFR automatically whenever serum creatinine is measured on an adult. Clinicians read it alongside the urine albumin to creatinine ratio, because CKD risk depends on both. A single low value is repeated after a few weeks, as dehydration, a recent heavy meat meal or a new medicine can raise creatinine temporarily. Some medicines are dosed by eGFR and others by Cockcroft and Gault creatinine clearance, so check which one the drug label uses.

## Common mistakes

- **Entering µmol/L as mg/dL.** A creatinine of 88 typed into the mg/dL box gives an eGFR near zero. Divide by 88.4 first.
- **Choosing the wrong sex option.** The female branch changes κ, α and the final multiplier, so the result can differ by 20 to 30%.
- **Using eGFR during acute kidney injury.** The equation assumes a steady creatinine and overestimates filtration while creatinine is rising.
- **Comparing with an old result calculated by a different equation.** MDRD, CKD-EPI 2009 and CKD-EPI 2021 give different numbers for the same blood test.
- **Diagnosing CKD from one reading.** Staging needs a value below 60, or other signs of damage, lasting at least 3 months.
''',
     faq_add=[("Can I raise my eGFR?",
               "eGFR reflects kidney filtration, so a reading improves when a temporary cause such as dehydration is corrected. For lasting kidney health, managing blood pressure, blood sugar and medicines with your doctor helps slow any decline."),
              ("What is cystatin C eGFR?",
               "An estimate based on cystatin C, a blood protein that depends less on muscle mass than creatinine. Combining creatinine and cystatin C gives a more accurate eGFR when muscle mass is unusual.")])

# ---------------------------------------------------------------- Pregnancy weight gain
m, h = 60.0, 1.62
bmi = m / h ** 2
lo, hi = 11.5, 16.0
assert abs(bmi - 22.86) < 0.01 and 18.5 <= bmi < 25
first_lo, first_hi = 0.5, 2.0
weeks = 40 - 13
wk_lo = (lo - first_hi) / weeks
wk_hi = (hi - first_lo) / weeks
# weight thresholds for this height
w185 = 18.5 * h ** 2
w25 = 25 * h ** 2
w30 = 30 * h ** 2
# category rows for a 162 cm woman at different starting weights
prows = ''
for w in [45, 55, 60, 70, 80, 90]:
    b = w / h ** 2
    if b < 18.5:
        cat, r = 'Underweight', (12.5, 18)
    elif b < 25:
        cat, r = 'Healthy', (11.5, 16)
    elif b < 30:
        cat, r = 'Overweight', (7, 11.5)
    else:
        cat, r = 'Obese', (5, 9)
    prows += f"| {w} kg | {b:.1f} | {cat} | {r[0]:g} to {r[1]:g} kg | {w + r[0]:.1f} to {w + r[1]:.1f} kg |\n"

edit('health/pregnancy-weight-gain', date=U,
     intro=("How much weight to gain in pregnancy depends mainly on body mass index before conception. "
            "This pregnancy weight gain calculator works out pre-pregnancy BMI from weight and height and shows the total gain range recommended by the 2009 Institute of Medicine guidelines for one baby.\n\n"
            "Expectant mothers use it to know what range to aim for, and midwives and dietitians use it "
            "to explain a target at the first antenatal visit."),
     phrase='pregnancy weight gain calculator',
     body_add=f'''## Worked example for the default inputs

Weight before pregnancy is {m:.0f} kg and height is {h * 100:.0f} cm.

1. BMI = {m:.0f} ÷ {h:.2f}² = {m:.0f} ÷ {h ** 2:.4f} = **{bmi:.1f}**, in the healthy range of 18.5 to 24.9.
2. The recommended total gain for one baby is **{lo:g} to {hi:g} kg**, so the expected weight near term is {m + lo:.1f} to {m + hi:.1f} kg.
3. Allowing {first_lo:g} to {first_hi:g} kg in the first 13 weeks, the remaining gain spread over the last {weeks} weeks works out to about {wk_lo:.2f} to {wk_hi:.2f} kg a week.

For this height, the BMI category boundaries fall at {w185:.1f} kg (BMI 18.5), {w25:.1f} kg (BMI 25) and {w30:.1f} kg (BMI 30). A woman a few kilograms either side of one of those weights moves to a different recommended range, so a measured weight is better than a remembered one.

## Ranges for a {h * 100:.0f} cm woman at different starting weights

| Pre-pregnancy weight | BMI | Category | Recommended gain | Weight near term |
|---|---|---|---|---|
{prows}
## How weight gain is tracked in practice

Antenatal teams usually record weight at booking and then at some or all later visits. A single reading means little, because fluid shifts and the time of day change scale weight by a kilogram or more. What matters is the trend across weeks. A sudden gain of more than about 1 kg in a week, especially with swelling of the face or hands, headache or vision changes, should be reported promptly, because it can be a sign of pre-eclampsia rather than normal growth.

## Common mistakes

- **Using current weight instead of pre-pregnancy weight.** Weight measured at 20 weeks already includes pregnancy gain and pushes BMI into a higher category.
- **Applying single baby ranges to twins.** Twin pregnancies have their own, higher provisional ranges.
- **Expecting a steady weekly gain from week 1.** First trimester gain is small, and nausea can mean little or no gain at first.
- **Dieting to stay under the lower limit.** Restricting food in pregnancy is not advised without medical supervision, even with a high starting BMI.
- **Treating the range as a pass or fail test.** Many healthy pregnancies fall slightly outside it. Discuss any concern with your midwife or doctor.
''',
     faq_add=[("Do the IOM ranges apply to teenagers?",
               "The IOM suggests that adolescents use adult BMI categories but often aim toward the upper part of their range, as they may still be growing. A care provider should guide the target."),
              ("How much weight is lost right after birth?",
               "Typically around 5 to 6 kg at delivery from the baby, placenta and fluid, with more fluid lost over the next weeks. The rest usually comes off gradually over months.")])

# ---------------------------------------------------------------- IV drip rate
v, t, df = 1000.0, 8.0, 20.0
mlh = v / t
gtt = v * df / (t * 60)
assert mlh == 125 and round(gtt) == 42
mins = t * 60
per15 = gtt / 4
sec_per_drop = 60 / gtt
# what happens if 42 is mis-set to 50
wrong = 50
wrong_mlh = wrong * 60 / df
wrong_t = v / wrong_mlh
# behind schedule recalculation: after 5 h only 500 mL in, remaining 500 over 3 h
inf_done, el = 500.0, 5.0
rem, trem = v - inf_done, t - el
new_mlh = rem / trem
new_gtt = rem * df / (trem * 60)
pct_up = (new_mlh - mlh) / mlh * 100
# reference: seconds between drops
srows = ''
for d in [10, 15, 20, 60]:
    g_ = v * d / mins
    srows += f"| {d} gtt/mL | {g_:.1f} | {round(g_)} | {g_ / 4:.1f} | {60 / g_:.2f} s |\n"

edit('health/iv-drip-rate', date=U,
     intro=("An IV infusion has to deliver a prescribed volume over a set time, either on a pump in mL per hour or by gravity in drops per minute. "
            "This IV drip rate calculator converts volume, time and the drip factor of the giving set into both rates.\n\n"
            "Nurses and nursing students use it to set and check gravity drips and pump rates, "
            "and to practise the drug calculation questions used in exams and competency tests."),
     phrase='IV drip rate calculator',
     body_add=f'''## Checking the drip at the bedside

For the default order of {v:,.0f} mL over {t:.0f} hours on a {df:.0f} gtt/mL set, the exact rate is {gtt:.2f} drops per minute, rounded to {round(gtt)}. That is about {per15:.1f} drops in a 15 second count, or one drop every {sec_per_drop:.2f} seconds.

| Drip factor | Exact gtt/min | Rounded | Drops per 15 s | Time between drops |
|---|---|---|---|---|
{srows}
## Worked example: an infusion running behind

After {el:.0f} hours only {inf_done:,.0f} mL of the {v:,.0f} mL bag has gone in. If the prescriber agrees to keep the original finish time, the remaining {rem:,.0f} mL must run over {trem:.0f} hours:

- New pump rate = {rem:,.0f} ÷ {trem:.0f} = **{new_mlh:.1f} mL/h**, {pct_up:.0f}% faster than before.
- New gravity rate = {rem:,.0f} × {df:.0f} ÷ ({trem:.0f} × 60) = **{new_gtt:.1f}, about {round(new_gtt)} drops/min**.

Local policy usually sets a limit on how much a rate may be increased to catch up, and some fluids or patients should never be sped up. Check before adjusting.

## Gravity sets in practice

A gravity drip changes as the bag empties, the patient moves an arm or the cannula position shifts, so the count drifts. Recheck the rate regularly and label the bag with time strips. Pumps are preferred for medicines, potassium, children and anyone at risk of fluid overload. If {round(gtt)} drops a minute were mis-set at {wrong}, the line would deliver {wrong_mlh:.0f} mL/h and empty the bag in {wrong_t:.1f} hours instead of {t:.0f}.

## Common mistakes

- **Dividing by hours instead of minutes for gtt/min.** {v:,.0f} × {df:.0f} ÷ {t:.0f} gives {v * df / t:,.0f}, sixty times too fast.
- **Using the wrong drip factor.** Blood sets are often 10 or 15 gtt/mL and paediatric sets 60. Read the packaging of the set actually in use.
- **Counting for only a few seconds.** A 6 second count multiplied by 10 magnifies a one drop error to 10 drops a minute.
- **Forgetting flushes and secondary infusions.** Piggyback antibiotics and line flushes add volume that affects total fluid balance.
- **Rounding mL/h to whole numbers on a pump that accepts decimals.** For small volumes in children, a rounded rate can change the dose noticeably.
''',
     faq_add=[("How do I find the infusion time from a drip rate?",
               "Time in minutes = volume × drip factor ÷ drops per minute. 1,000 mL at 42 drops per minute on a 20 gtt/mL set takes about 476 minutes, or just under 8 hours."),
              ("Can I use a gravity drip for a medicine infusion?",
               "Some medicines may be given by gravity, but many hospitals require a pump for high risk drugs, potassium and paediatric infusions. Follow your local policy.")])

print('done')

# ======================================================================= SECTION _expand_c2.py
"""Expand (2026-12-06), section c2: health/body-surface-area, health/macros, health/waist-to-hip,
health/lean-body-mass, health/mean-arterial-pressure.
Rewrites each intro as 2 short paragraphs, adds worked examples, practice notes, computed reference tables,
Common mistakes and FAQs. Every number is computed here from each page's default inputs and equations.
Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-06'
M = chr(0x2212)


def c(x, d=0):
    return f"{x:,.{d}f}"


# ---------------------------------------------------------------- Body surface area
h, m = 175.0, 70.0
bsa = math.sqrt(h * m / 3600)
assert abs(bsa - 1.8447) < 1e-3
dose_rate = 75.0                       # mg per m2, hypothetical drug
dose = dose_rate * bsa
co = 5.0                               # L/min
ci = co / bsa
gfr_abs = 100.0                        # mL/min
gfr_idx = gfr_abs * 1.73 / bsa
ft2 = bsa * 10.7639
assert round(dose) == 138 and abs(ci - 2.71) < 0.005 and abs(gfr_idx - 93.8) < 0.05
# weight change effect
m2 = 60.0
bsa2 = math.sqrt(h * m2 / 3600)
pct_w = (m - m2) / m * 100
pct_b = (bsa - bsa2) / bsa * 100
hs = [150, 160, 170, 180, 190]
ws = [50, 60, 70, 80, 90, 100]
grid = '| Height \\ Weight | ' + ' | '.join(f'{w} kg' for w in ws) + ' |\n|---|' + '---|' * len(ws) + '\n'
for hh in hs:
    grid += f'| {hh} cm | ' + ' | '.join(f'{math.sqrt(hh * w / 3600):.2f}' for w in ws) + ' |\n'

edit('health/body-surface-area', date=U,
     intro=("Body surface area (BSA) is the estimated outer area of the body in square metres, worked out from height and weight. "
            "This body surface area calculator uses the Mosteller formula, the one most hospitals and dosing charts quote.\n\n"
            "Oncology pharmacists, nurses and doctors use BSA to scale certain drug doses, index cardiac output "
            "and kidney function, and compare patients of very different sizes on a common basis."),
     phrase='body surface area calculator',
     body_add=f'''## Worked example: indexing a dose, cardiac output and GFR

Take the default patient, 175 cm and 70 kg, with BSA = √(175 × 70 ÷ 3600) = **{bsa:.3f} m²** ({ft2:.1f} ft²).

- **Dose per m².** For a hypothetical drug prescribed at {dose_rate:.0f} mg/m², the dose is {dose_rate:.0f} × {bsa:.3f} = **{dose:.0f} mg**. Real protocols round to vial sizes and may cap the BSA, so the prescriber's chart always wins.
- **Cardiac index.** A cardiac output of {co:.1f} L/min gives {co:.1f} ÷ {bsa:.3f} = **{ci:.2f} L/min/m²**, inside the usual resting range of about 2.5 to 4.0.
- **Kidney function.** A measured GFR of {gfr_abs:.0f} mL/min expressed per 1.73 m² is {gfr_abs:.0f} × 1.73 ÷ {bsa:.3f} = **{gfr_idx:.1f} mL/min/1.73 m²**.

BSA follows the square root of weight, so it moves more slowly than weight. If the same person drops from {m:.0f} kg to {m2:.0f} kg ({pct_w:.1f}% of body weight), BSA falls only from {bsa:.2f} to {bsa2:.2f} m², a {pct_b:.1f}% change.

## Mosteller BSA grid (m²)

{grid}
## How BSA is used on the ward

Height should come from a stadiometer and weight from a calibrated scale on the same day, not from a patient's memory or an old record. A 5 cm error in height shifts BSA by roughly 1.4%, while a 5 kg error at 70 kg shifts it by about 3.5%, so weight is the measurement to get right. Many cancer units recheck weight before each cycle and recalculate the dose when it has changed by more than about 10%. For burns, clinicians do not use this number directly; they estimate the percentage of BSA burned with charts such as the rule of nines or the Lund and Browder chart.

## Common mistakes

- **Typing inches into the centimetre box.** 69 entered as cm instead of inches gives a BSA about 37% too low. Switch the unit instead of converting by hand.
- **Using a remembered or months-old weight.** A dose based on last season's weight can be well off after illness or treatment related weight loss.
- **Mixing formulas between visits.** Mosteller, Du Bois and Haycock differ by a few hundredths of a m², which looks like a real change in a trend chart when it is not.
- **Rounding BSA too early.** Rounding 1.845 to 1.8 before multiplying cuts a per-m² dose by about 2.4%. Keep two or three decimals until the final step.
- **Confusing m² with ft².** One square metre is 10.76 square feet, so the units must be stated on any chart or order.
''',
     faq_add=[("How much does BSA change if someone loses weight?",
               f"Less than you might expect. BSA rises with the square root of weight, so a {pct_w:.0f}% weight loss (from {m:.0f} to {m2:.0f} kg at {h:.0f} cm) lowers BSA by only about {pct_b:.1f}%."),
              ("How do I convert BSA from square metres to square feet?",
               f"Multiply by 10.764. A BSA of {bsa:.2f} m² is about {ft2:.1f} ft².")])

# ---------------------------------------------------------------- Macros
cal, pp, cp = 2200.0, 0.30, 0.40
fp = 1 - pp - cp
pg, cg, fg = cal * pp / 4, cal * cp / 4, cal * fp / 9
assert round(pg) == 165 and round(cg) == 220 and round(fg) == 73
check = pg * 4 + cg * 4 + fg * 9
assert abs(check - cal) < 1e-9
meals = 4
pm, cm_, fm_ = pg / meals, cg / meals, fg / meals
chick = pg / 31 * 100       # g cooked chicken breast at about 31 g protein per 100 g
splits = [('Balanced', .20, .50), ('Default on this page', .30, .40), ('Higher protein', .35, .35),
          ('Lower carb', .30, .25), ('Endurance training', .20, .55)]
srows = ''
for name, a, b in splits:
    f = 1 - a - b
    srows += f"| {name} | {a*100:.0f} / {b*100:.0f} / {f*100:.0f} | {cal*a/4:.0f} g | {cal*b/4:.0f} g | {cal*f/9:.0f} g |\n"
bad_cp = 0.75
bad_fp = 1 - pp - bad_cp

edit('health/macros', date=U,
     intro=("Protein, carbohydrate and fat supply almost all of your daily calories, at about 4, 4 and 9 kcal per gram. "
            "This macro calculator converts a calorie target and the percentage you choose for each macronutrient into grams per day.\n\n"
            "People tracking food in an app, gym members cutting or bulking, and dietitians writing meal plans use it "
            "to turn a percentage split into numbers that can be weighed and logged."),
     phrase='macro calculator',
     body_add=f'''## Worked example: turning grams into meals

With the defaults, {c(cal)} kcal at 30 / 40 / 30 gives {pg:.0f} g protein, {cg:.0f} g carbohydrate and {fg:.1f} g fat. Check the total: {pg:.0f} × 4 + {cg:.0f} × 4 + {fg:.1f} × 9 = {c(check)} kcal, so nothing is lost.

Spread over {meals} meals, that is about **{pm:.0f} g protein, {cm_:.0f} g carbohydrate and {fm_:.0f} g fat per meal**. Grams of protein are not grams of food: cooked chicken breast holds roughly 31 g of protein per 100 g, so all {pg:.0f} g from chicken alone would need about {chick:.0f} g of cooked meat. In practice the target is met from several foods, including dairy, eggs, pulses and grains.

## Grams at {c(cal)} kcal for common splits

| Split | Protein / carbs / fat (%) | Protein | Carbs | Fat |
|---|---|---|---|---|
{srows}
## Tracking macros in practice

Most people log food with a kitchen scale and a tracking app that reads nutrition labels. Weigh foods in the same state as the database entry: 100 g of dry rice and 100 g of cooked rice differ about threefold in carbohydrate. Label values may legally differ from the true content by a margin, so day to day precision of a few grams is not meaningful. Review the weekly average against your target and adjust calories by body weight trend over two to four weeks rather than from one day.

## Common mistakes

- **Shares that add up to more than 100%.** Fat is calculated as what is left. Entering 30% protein and {bad_cp*100:.0f}% carbohydrate leaves {bad_fp*100:.0f}% fat, which is impossible and shows as a negative value.
- **Using 4 kcal per gram for fat.** Fat carries about 9 kcal per gram, so dividing fat calories by 4 more than doubles the fat grams.
- **Logging cooked weight against a raw entry.** Meat loses water when cooked and rice and pasta gain it, so mixing the two skews protein and carbs by 25% or more.
- **Ignoring alcohol.** At about 7 kcal per gram it uses up calories without counting toward any of the three macros.
- **Setting protein by percentage alone at low calories.** At 1,400 kcal, 20% protein is only 70 g; many people check protein in grams per kg of body weight as well.
''',
     faq_add=[("Why does the fat result show a negative number?",
               "Your protein and carbohydrate shares add up to more than 100%. Fat is whatever is left, so lower one of the other two until all three total 100%."),
              ("Does 165 g of protein mean eating 165 g of meat?",
               f"No. It means 165 g of the protein nutrient. Cooked chicken breast is only about 31% protein, so 165 g of protein from chicken alone would take roughly {chick:.0f} g of meat.")])

# ---------------------------------------------------------------- Waist to hip
w, hp = 85.0, 95.0
r = w / hp
assert abs(r - 0.895) < 0.0005
men_max = 0.90 * hp
women_max = 0.85 * hp
w2, hp2 = 80.0, 93.0
r2 = w2 / hp2
hips = [85, 90, 95, 100, 105, 110, 115, 120]
trows = ''.join(f"| {x} cm ({x/2.54:.1f} in) | {0.90*x:.1f} cm | {0.85*x:.1f} cm |\n" for x in hips)
win, hin = w / 2.54, hp / 2.54
rin = win / hin

edit('health/waist-to-hip', date=U,
     intro=("Waist-to-hip ratio (WHR) divides waist circumference by hip circumference to show whether body fat sits around the abdomen or the hips. "
            "This waist-to-hip ratio calculator gives the ratio and compares it with the WHO risk cut-offs.\n\n"
            "Doctors, nurses and fitness coaches use WHR as a quick screen for abdominal fat, which is more closely "
            "linked to heart disease and type 2 diabetes than total weight alone."),
     phrase='waist-to-hip ratio calculator',
     body_add=f'''## Worked example: how much waist the threshold allows

With the defaults, 85 cm waist and 95 cm hips, WHR = 85 ÷ 95 = **{r:.3f}**. The same ratio comes out in inches: {win:.1f} ÷ {hin:.1f} = {rin:.3f}, because the units cancel.

For a {hp:.0f} cm hip, the WHO cut-off of 0.90 for men corresponds to a waist of 0.90 × {hp:.0f} = **{men_max:.1f} cm**, and the 0.85 cut-off for women to 0.85 × {hp:.0f} = **{women_max:.1f} cm**. So this reading sits {men_max - w:.1f} cm under the male limit and {w - women_max:.2f} cm over the female one.

If, after a few months of training, waist falls to {w2:.0f} cm and hips to {hp2:.0f} cm, WHR becomes {w2:.0f} ÷ {hp2:.0f} = **{r2:.3f}**. Hips shrink too when fat is lost, which is why the ratio usually moves more slowly than the waist measurement itself.

## Waist limit for each hip size

| Hip circumference | Men: waist at WHR 0.90 | Women: waist at WHR 0.85 |
|---|---|---|
{trows}
## Measuring for a reliable ratio

Measure in the morning before eating, standing with feet together and arms relaxed. Breathe out normally and read the tape at the end of the breath. Take each measurement twice; if they differ by more than 1 cm, take a third and average the two closest. Use a non-stretch tape and the same landmarks every time, so a change in the ratio reflects your body and not your technique. Checking every four weeks is enough to see a trend.

## Common mistakes

- **Measuring the waist at the navel.** The WHO protocol uses the midpoint between the lowest rib and the top of the hip bone. On many people the navel sits lower and gives a larger reading.
- **Holding the breath in or pulling the stomach in.** Either can take several centimetres off the waist and make the ratio look healthier than it is.
- **Mixing units.** A waist in inches divided by hips in centimetres gives a meaningless ratio. Use the same unit for both, or let the calculator convert.
- **Tape tilted at the back.** A tape that dips below the buttocks or rides up at the waist changes both numbers. Check in a mirror that it stays level.
- **Reading the ratio without the waist size.** A large waist with equally large hips can produce a normal ratio, so look at waist circumference as well.
''',
     faq_add=[("Does waist-to-hip ratio change with age?",
               "It tends to rise with age as more fat is stored around the abdomen, and in women this shift often becomes noticeable after menopause. Comparing your own readings over time is more useful than a single value."),
              ("Can I measure in inches instead of centimetres?",
               f"Yes. The ratio has no units, so it is the same either way as long as both measurements use the same unit: {win:.1f} in ÷ {hin:.1f} in also gives {rin:.3f}.")])

# ---------------------------------------------------------------- Lean body mass
H, W = 180.0, 80.0
lbm = 0.407 * W + 26.7 * (H / 100) - 19.2
fat = 1 - lbm / W
assert abs(lbm - 61.42) < 0.005 and abs(fat * 100 - 23.2) < 0.05
james = 1.1 * W - 128 * (W / H) ** 2
hume = 0.3281 * W + 0.33929 * H - 29.5336
p_lo, p_hi = 1.6 * lbm, 2.2 * lbm
fatkg = W - lbm
ws_ = [60, 70, 80, 90, 100, 110]
lrows = ''
for x in ws_:
    lm = 0.407 * x + 0.267 * 175 - 19.2
    lw = 0.252 * x + 0.473 * 175 - 48.3
    lrows += f"| {x} kg | {lm:.1f} kg ({(1 - lm / x) * 100:.0f}%) | {lw:.1f} kg ({(1 - lw / x) * 100:.0f}%) |\n"

edit('health/lean-body-mass', date=U,
     intro=("Lean body mass is your weight minus body fat: muscle, bone, organs, skin and water. "
            "This lean body mass calculator estimates it from height, weight and sex with the Boer formula and shows the body fat percentage it implies.\n\n"
            "Coaches set protein targets from it, clinicians use lean or fat-free mass to dose some medicines, "
            "and people who are cutting use it to check that weight lost is mostly fat."),
     phrase='lean body mass calculator',
     body_add=f'''## Worked example: three formulas and a protein target

For the default man, 180 cm and 80 kg, the three estimates are:

- **Boer:** 0.407 × 80 + 0.267 × 180 {M} 19.2 = **{lbm:.1f} kg** (implied body fat {fat*100:.1f}%, or {fatkg:.1f} kg of fat)
- **James:** 1.1 × 80 {M} 128 × (80 ÷ 180)² = **{james:.1f} kg**
- **Hume:** 0.3281 × 80 + 0.33929 × 180 {M} 29.5336 = **{hume:.1f} kg**

The spread of about {james - hume:.0f} kg between formulas is typical and shows why these are estimates. Using the Boer value, a protein target of 1.6 to 2.2 g per kg of lean mass works out at **{p_lo:.0f} to {p_hi:.0f} g a day**.

## Lean mass and implied fat at 175 cm (Boer)

| Weight | Men | Women |
|---|---|---|
{lrows}
The implied fat percentage rises with weight because the formula assumes extra weight is a fixed mix of fat and lean tissue. It cannot tell a heavy lifter from someone who carries extra fat.

## How lean mass is measured

A DEXA scan separates fat, lean soft tissue and bone and is the usual reference in clinics and research. Bioelectrical impedance scales and handheld devices estimate fat-free mass from how a small current passes through the body; results shift with hydration, a recent meal or exercise, so measure at the same time of day under the same conditions. Skinfold callipers, used by a trained tester, give a body fat percentage from which lean mass follows as weight × (1 {M} fat %).

## Common mistakes

- **Treating the implied body fat as measured.** It comes from height and weight only. A muscular athlete may be told 25% fat while a scan shows 12%.
- **Comparing scale readings taken in different conditions.** An impedance reading after a workout or a large drink can move lean mass by a kilogram or more with no real change.
- **Expecting lean mass to stay fixed while dieting.** Glycogen and water drop early in a diet, so some lean mass loss in the first weeks is water, not muscle.
- **Using the female equation for the wrong person.** The male and female equations differ by about 4 to 5 kg at the same height and weight.
- **Applying adult formulas to children.** Boer, James and Hume were built from adult data and are not valid for growing children.
''',
     faq_add=[("Why does the calculator say my body fat is high when I am muscular?",
               "The Boer formula only knows height and weight, so it assumes an average build. Extra muscle looks the same as extra fat to it. A DEXA scan, skinfolds or the body fat calculator using tape measurements will be closer."),
              ("Is lean body mass the same as fat-free mass?",
               "Almost. Fat-free mass excludes all fat, while lean body mass strictly includes a small amount of essential fat in cell membranes, bone marrow and nerves. The difference is a few percent and the two terms are often used interchangeably.")])

# ---------------------------------------------------------------- Mean arterial pressure
sbp, dbp = 120.0, 80.0
pp_ = sbp - dbp
mp = dbp + pp_ / 3
assert pp_ == 40 and abs(mp - 93.33) < 0.01
naive = (sbp + dbp) / 2
mp41 = dbp + 0.412 * pp_
a = (150.0, 70.0); b = (130.0, 90.0)
ma = a[1] + (a[0] - a[1]) / 3
mb = b[1] + (b[0] - b[1]) / 3
sb = [90, 100, 110, 120, 130, 140, 160]
db = [50, 60, 70, 80, 90, 100]
mgrid = '| SBP \\ DBP | ' + ' | '.join(f'{d}' for d in db) + ' |\n|---|' + '---|' * len(db) + '\n'
for s in sb:
    mgrid += f'| {s} | ' + ' | '.join((f'{d + (s - d) / 3:.0f}' if s > d else 'n/a') for d in db) + ' |\n'
low = [(s, d) for s in sb for d in db if s > d and d + (s - d) / 3 < 65]
assert low == [(90, 50)]
low_map = 50 + 40 / 3

edit('health/mean-arterial-pressure', date=U,
     intro=("Mean arterial pressure (MAP) is the average pressure in the arteries across one whole heartbeat, weighted toward diastole. "
            "This mean arterial pressure calculator works out MAP and pulse pressure from a systolic and diastolic reading.\n\n"
            "Nurses, paramedics and intensive care teams track MAP because it reflects how well the brain, kidneys "
            "and heart are perfused, and students use it to check textbook blood pressure problems."),
     phrase='mean arterial pressure calculator',
     body_add=f'''## Worked example: why MAP is not the plain average

For 120/80 mmHg the pulse pressure is 40 mmHg and MAP = 80 + 40 ÷ 3 = **{mp:.1f} mmHg**. The plain average, (120 + 80) ÷ 2 = {naive:.0f} mmHg, overstates it by {naive - mp:.1f} mmHg because at rest the heart spends roughly two thirds of each cycle in diastole. Some studies suggest a factor near 0.41 fits measured values better than one third; with it, 80 + 0.412 × 40 = {mp41:.1f} mmHg.

MAP alone also hides the shape of a reading. A reading of 150/70 has pulse pressure 80 and MAP **{ma:.1f}**, while 130/90 has pulse pressure 40 and MAP **{mb:.1f}**. The first suggests stiff arteries, the second a raised diastolic pressure, so MAP is read alongside both numbers and never in place of them.

## MAP grid by systolic and diastolic pressure (mmHg)

{mgrid}
Only 90/50 falls below 65 mmHg in this grid, at {low_map:.1f} mmHg, a reminder that a low diastolic pressure pulls MAP down quickly.

## How MAP is measured in practice

Automated oscillometric cuffs detect the point of maximum cuff oscillation, which corresponds closely to MAP, and then derive systolic and diastolic values from it, so many monitors display MAP directly. In intensive care an arterial line measures pressure continuously and the monitor averages the whole waveform, which is more accurate than the one third formula. The formula is mostly used to estimate MAP from a manual reading or a home monitor that does not show it.

## Common mistakes

- **Taking the simple average.** (SBP + DBP) ÷ 2 overestimates MAP, by about 7 mmHg at 120/80.
- **Swapping the two numbers.** Entering 80 as systolic and 120 as diastolic gives a negative pulse pressure and a nonsense MAP.
- **Using a cuff that is too small.** A narrow cuff on a large arm reads high, which pushes MAP up as well.
- **Arm hanging below heart level.** The extra column of blood raises the reading; rest the arm on a table at chest height.
- **Judging from one reading.** Blood pressure varies minute to minute, so average two or three readings before working out MAP.
''',
     faq_add=[("Does my home blood pressure monitor measure MAP?",
               "Most automatic cuffs find MAP first, as the point of maximum oscillation, and calculate systolic and diastolic from it. Some models show MAP on screen; if yours does not, enter the two numbers here."),
              ("Is 65 mmHg the right MAP target for everyone?",
               "No. A target of at least 65 mmHg is common in intensive care, for example in septic shock, but doctors set targets for each patient. People with long-standing high blood pressure may need a higher MAP to perfuse their organs.")])

print('done c2')

# ======================================================================= SECTION _expand_c3.py
"""Expand (2026-12-06), section c3: health/pack-years, health/water-intake, health/heart-rate-zones,
health/creatinine-clearance, health/steps-to-distance.
Rewrites each intro as 2 short paragraphs, adds worked examples, practice notes, computed reference tables,
Common mistakes and FAQs. Every number is computed here from each page's default inputs and equations.
Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-06'
M = chr(0x2212)


def c(x, d=0):
    return f"{x:,.{d}f}"


# ---------------------------------------------------------------- Pack-years
def py(cpd, yrs):
    return cpd / 20 * yrs


assert py(20, 20) == 20.0
# history: 8 a day for 6 years (age 18 to 24), 25 a day for 14 years, 12 a day for 9 years, then quit
periods = [(8, 6), (25, 14), (12, 9)]
parts = [py(a, b) for a, b in periods]
tot = sum(parts)
assert abs(tot - 25.3) < 1e-9
yrs_total = sum(b for _, b in periods)
avg_cpd = tot * 20 / yrs_total
start_age = 18
quit_age = start_age + yrs_total            # 47
now_age = 58
since = now_age - quit_age                  # 11
eligible = 50 <= now_age <= 80 and tot >= 20 and since <= 15
assert eligible and since == 11
last_year = quit_age + 15                   # last age still within 15 years of quitting
# years to reach 20 pack-years at several daily amounts
rows = ''
for cpd in (5, 10, 15, 20, 30, 40):
    rows += f"| {cpd} | {cpd / 20:.2f} | {20 / (cpd / 20):.1f} years | {30 / (cpd / 20):.1f} years |\n"
pw = [f"{a} a day for {b} years = {p:.1f}" for (a, b), p in zip(periods, parts)]

edit('health/pack-years', date=U,
     intro=("Pack-years turn a smoking history into one number: packs smoked per day multiplied by the years smoked at that level. "
            "This pack-year calculator does the multiplication from cigarettes per day and years, so a history of 10 a day for 20 years reads as 10 pack-years.\n\n"
            "Doctors, nurses and screening programmes use the figure to judge lung cancer and COPD risk and to check "
            "eligibility for low-dose CT lung screening."),
     phrase='pack-year calculator',
     body_add=f'''## Worked example: a history that changed over time

The default inputs, 20 cigarettes a day for 20 years, give **{py(20, 20):.1f} pack-years**. Real histories are rarely that steady. Take someone who started at {start_age}, smoked in three phases and stopped at {quit_age}:

- {pw[0]} pack-years
- {pw[1]} pack-years
- {pw[2]} pack-years

Total = **{tot:.1f} pack-years** over {yrs_total} years, the same exposure as a steady {avg_cpd:.1f} cigarettes a day. Now aged {now_age}, this person quit {since} years ago. Under the 2021 US Preventive Services Task Force criteria (age 50 to 80, at least 20 pack-years, still smoking or quit within 15 years) they qualify for yearly low-dose CT screening until about age {last_year}, when the 15-year window closes. A rough guess of "about 15 a day" would have given 15 × {yrs_total} ÷ 20 = {py(15, yrs_total):.2f}, understating exposure by {tot - py(15, yrs_total):.2f} pack-years because it hides the heavy middle period.

## How long it takes to reach a screening threshold

| Cigarettes a day | Packs a day | Years to 20 pack-years | Years to 30 pack-years |
|---|---|---|---|
{rows}
Lighter smokers reach the threshold more slowly, but even 5 a day for 30 years is {py(5, 30):.1f} pack-years and carries a clearly raised risk of lung cancer and heart disease compared with never smoking.

## How the number is used in practice

Clinicians record pack-years when taking a history, usually by asking for each phase of smoking separately. The total feeds into lung screening invitations (the US uses 20 pack-years; England's targeted lung health checks invite people aged 55 to 74 who have ever smoked and then apply risk models), COPD assessment and some surgical risk scores. It measures exposure only: it does not include second-hand smoke, vaping or how deeply someone inhaled.

## Common mistakes

- **Counting packs as 20 when the local pack is different.** The definition always uses 20 cigarettes, even where packs of 10 or 25 are sold. Enter cigarettes per day, not packs.
- **Leaving out years with lighter smoking.** "Only social smoking" at 3 a day for 10 years still adds {py(3, 10):.1f} pack-years.
- **Subtracting quit attempts that did not last.** Count every period actually smoked; short breaks of a few weeks make little difference, but long gaps should be left out.
- **Treating pack-years as falling after quitting.** The total never goes down. What changes after quitting is the time since the last cigarette, which screening rules count separately.
- **Ignoring other tobacco.** Bidis, cigars and pipes are not in the formula, but they still matter to your doctor.
''',
     faq_add=[("Does my pack-year total go down after I quit?",
               "No. Pack-years record past exposure, so the number stays the same. Your risk does fall year by year after quitting, which is why screening rules also ask how long ago you stopped."),
              ("How do I count hand-rolled cigarettes?",
               "Count each hand-rolled cigarette as one cigarette. They are not standardised and often deliver as much or more tar, so this is a conservative way to record them.")])

# ---------------------------------------------------------------- Water intake
m, ex = 70.0, 30.0
W = (0.000033 * m + 0.0000117 * ex) * 1000      # litres
assert abs(W - 2.661) < 1e-9
base = 0.033 * m
exw = 0.0117 * ex
food = 0.2 * W
drink = W - food
glasses = drink / 0.25
assert abs(drink - 2.1288) < 1e-9
# sweat-rate example: 72.0 kg before, 71.2 kg after a 60 min run, drank 0.4 L during
pre, post, drank, mins = 72.0, 71.2, 0.4, 60
sweat = (pre - post) + drank                    # litres per hour (1 kg ~ 1 L)
pct_loss = (pre - post) / pre * 100
rep_lo, rep_hi = 1.25 * (pre - post), 1.5 * (pre - post)
assert abs(sweat - 1.2) < 1e-9 and abs(pct_loss - 1.111) < 0.001
exrows = ''
for t in (15, 30, 45, 60, 90, 120):
    exrows += f"| {t} min | {0.0117 * t:.2f} L | {0.033 * 60 + 0.0117 * t:.2f} L | {0.033 * 80 + 0.0117 * t:.2f} L |\n"

edit('health/water-intake', date=U,
     intro=("Daily water needs scale with body size and rise with sweating, heat and illness. "
            "This water intake calculator estimates a daily target from body weight (about 33 mL per kg) plus roughly 350 mL for every 30 minutes of exercise.\n\n"
            "People use it to plan drinks around training, long workdays or travel, and coaches use the same logic "
            "to remind athletes to replace sweat losses before the next session."),
     phrase='water intake calculator',
     body_add=f'''## Worked example: turning the target into glasses

With the default inputs, 70 kg and 30 minutes of exercise, the calculator gives {base:.2f} L + {exw:.3f} L = **{W:.2f} L** of total water. Food normally supplies about a fifth of that, around {food:.2f} L, so the amount to drink is roughly {drink:.2f} L. In 250 mL glasses that is about **{glasses:.1f} glasses** spread across the day, with tea, coffee and milk counting towards it.

## Measure your own sweat rate

The exercise allowance is an average, and sweat rates vary several-fold between people. A simple field test gives a personal figure:

1. Weigh yourself in minimal clothing before a session of known length.
2. Note everything you drink during it.
3. Towel dry and weigh again straight afterwards.

Example: {pre:.1f} kg before, {post:.1f} kg after a {mins}-minute run, {drank:.1f} L drunk on the way. Sweat loss ≈ ({pre:.1f} {M} {post:.1f}) + {drank:.1f} = **{sweat:.1f} L per hour**, and body weight fell {pct_loss:.1f}%. Sports medicine guidance is to keep losses under about 2% of body weight and to drink around 1.25 to 1.5 L for each kilogram lost during recovery, here {rep_lo:.1f} to {rep_hi:.1f} L. This runner sweats far more than the calculator's 0.70 L per hour, so on training days they should use their measured rate instead.

## Extra water by exercise time

| Exercise | Added by exercise | Total at 60 kg | Total at 80 kg |
|---|---|---|---|
{exrows}
## Common mistakes

- **Drinking the whole target as plain water on top of meals.** The figure is total water; soups, fruit, milk and other drinks all count.
- **Forcing large volumes in a short time.** More than about 1 L per hour for hours on end, with little salt, can lower blood sodium. Spread intake through the day.
- **Using the formula during illness.** Fever, vomiting and diarrhoea raise losses well beyond the estimate; oral rehydration solution is better than water alone.
- **Ignoring a fluid limit from a doctor.** Heart failure and some kidney conditions need a set daily cap that overrides any general calculator.
- **Judging hydration by thirst alone in older age.** Thirst weakens with age, so urine colour and regular drinking habits are more reliable.
''',
     faq_add=[("How do I work out my sweat rate?",
               f"Weigh yourself before and after an hour of exercise without drinking or with measured drinks. Each kilogram lost is about 1 L of sweat, so a drop from {pre:.1f} to {post:.1f} kg with {drank:.1f} L drunk means about {sweat:.1f} L per hour."),
              ("Is eight glasses a day the right amount?",
               "Eight 250 mL glasses is 2 L, which is close to the drinking part of the target for many adults but too little for large or active people and more than some small, inactive people need. A weight based estimate is a better starting point.")])

# ---------------------------------------------------------------- Heart rate zones
age, rhr, i = 40, 60, 0.70
mhr = 208 - 0.7 * age
thr = rhr + i * (mhr - rhr)
assert mhr == 180 and abs(thr - 144) < 1e-9
pct_max = i * mhr                      # simple % of max method
old_max = 220 - age
assert abs(pct_max - 126) < 1e-9
gap = thr - pct_max
rrows = ''
for r in (45, 50, 60, 70, 80):
    z2lo = r + 0.6 * (mhr - r)
    z2hi = r + 0.7 * (mhr - r)
    z4lo = r + 0.8 * (mhr - r)
    rrows += f"| {r} bpm | {mhr - r:.0f} | {z2lo:.0f} to {z2hi:.0f} | {r + 0.7 * (mhr - r):.0f} | {z4lo:.0f} to {r + 0.9 * (mhr - r):.0f} |\n"
# a fitter year later: resting HR falls to 52
rhr2 = 52
thr2 = rhr2 + i * (mhr - rhr2)

edit('health/heart-rate-zones', date=U,
     intro=("Training zones split effort into bands between resting and maximum heart rate. "
            "This heart rate zone calculator estimates maximum heart rate with the Tanaka formula (208 minus 0.7 times age) and sets the target for any intensity with the Karvonen heart rate reserve method.\n\n"
            "Runners, cyclists and people starting a fitness plan use it to keep easy days easy and hard sessions "
            "hard, and to set alarms on a watch or chest strap."),
     phrase='heart rate zone calculator',
     body_add=f'''## Worked example: Karvonen versus percent of maximum

With the default inputs (age {age}, resting {rhr} bpm, 70% intensity) the Karvonen target is **{thr:.0f} bpm**. The simpler percent-of-maximum method takes 70% of {mhr:.0f} = **{pct_max:.0f} bpm**, {gap:.0f} beats lower. The difference comes from the resting heart rate: Karvonen applies the percentage only to the reserve of {mhr - rhr:.0f} beats above rest. That is why 70% of reserve feels like a steady aerobic effort while 70% of maximum feels very easy. Plans written for one method should be followed with the same method.

If training lowers resting heart rate to {rhr2} bpm a year later, the 70% target moves to {thr2:.0f} bpm, so recalculate zones every few months.

## Zones for different resting heart rates (age {age}, max {mhr:.0f} bpm)

| Resting HR | Reserve | Zone 2 (60 to 70%) | 70% target | Zone 4 (80 to 90%) |
|---|---|---|---|---|
{rrows}
## Using the zones with a monitor

A chest strap reads the heart's electrical signal and tracks quick changes well. Wrist sensors use light and can lag or lock onto running cadence during intervals, so they suit steady efforts better. Heart rate also takes one to two minutes to settle after the pace changes, so judge short repeats by effort or pace and use heart rate for longer steady work. In heat, or late in a long session, heart rate drifts upward at the same pace; slowing down to stay in zone is normal.

## Common mistakes

- **Mixing methods.** A zone 2 of 60 to 70% means different numbers under Karvonen and percent of maximum; check which one your plan uses.
- **Measuring resting heart rate after coffee or a walk.** Take it lying down on waking, over several mornings.
- **Treating the age formula as exact.** Real maximums can sit 10 bpm or more either side; a hard field test or lab test gives a better anchor.
- **Using running zones on a bike.** Maximum heart rate on a bike is often several beats lower, so cycling zones may need lowering.
- **Chasing a number while ill or under-slept.** A raised resting heart rate is a sign to train easier, not to push harder.
''',
     faq_add=[("Why does my heart rate keep rising during a steady run?",
               "This is called cardiac drift. As you warm up, sweat and lose fluid, the heart beats faster to keep output steady even at the same pace. It is stronger in hot weather, and easing off slightly keeps you in the intended zone."),
              ("Should I use a chest strap or a wrist watch?",
               "A chest strap is more accurate for intervals and changing efforts. A wrist sensor is usually fine for steady easy runs and walking if it is worn snugly above the wrist bone.")])

# ---------------------------------------------------------------- Creatinine clearance
def crcl(age, m, cr, k):
    return (140 - age) * m * k / (72 * cr)


d = crcl(60, 70, 1.0, 1)
assert abs(d - 77.777) < 0.001
# obese woman example
a2, h_cm, tbw, cr_umol = 75, 160, 95.0, 106
cr2 = cr_umol / 88.4
h_in = h_cm / 2.54
ibw = 45.5 + 2.3 * (h_in - 60)
adj = ibw + 0.4 * (tbw - ibw)
c_tbw = crcl(a2, tbw, cr2, 0.85)
c_ibw = crcl(a2, ibw, cr2, 0.85)
c_adj = crcl(a2, adj, cr2, 0.85)
assert abs(ibw - 52.38) < 0.01 and abs(c_adj - 44.5) < 0.2
ages = (40, 50, 60, 70, 80, 90)
crs = (0.8, 1.0, 1.5, 2.0)
crow = ''
for ag in ages:
    crow += f"| {ag} | " + ' | '.join(f"{crcl(ag, 70, x, 1):.0f}" for x in crs) + ' |\n'

edit('health/creatinine-clearance', date=U,
     intro=("Creatinine clearance estimates how many millilitres of blood the kidneys clear of creatinine each minute. "
            "This creatinine clearance calculator applies the Cockcroft and Gault equation to age, body weight, sex and serum creatinine in mg/dL.\n\n"
            "Pharmacists and prescribers use the result to adjust doses of kidney-cleared medicines such as some "
            "antibiotics, anticoagulants and diabetes drugs, where eGFR alone can mislead at extremes of body size."),
     phrase='creatinine clearance calculator',
     body_add=f'''## Worked example: obesity and a result in µmol/L

The default inputs (man, 60 years, 70 kg, 1.0 mg/dL) give **{d:.1f} mL/min**. A harder case: a {a2}-year-old woman, {h_cm} cm tall, weighing {tbw:.0f} kg, with creatinine {cr_umol} µmol/L.

1. Convert creatinine: {cr_umol} ÷ 88.4 = {cr2:.2f} mg/dL.
2. Ideal body weight (Devine, women): 45.5 + 2.3 × ({h_in:.1f} {M} 60) = {ibw:.1f} kg.
3. Adjusted body weight: {ibw:.1f} + 0.4 × ({tbw:.0f} {M} {ibw:.1f}) = {adj:.1f} kg.
4. CrCl with each weight: actual {c_tbw:.1f}, ideal {c_ibw:.1f}, adjusted **{c_adj:.1f} mL/min**.

The actual weight gives a result about {c_tbw / c_adj * 100 - 100:.0f}% higher than adjusted weight, enough to move a dose band for some medicines. Many hospitals specify adjusted weight when actual weight is well above ideal; follow local policy.

## CrCl for a 70 kg man by age and creatinine

| Age | 0.8 mg/dL | 1.0 mg/dL | 1.5 mg/dL | 2.0 mg/dL |
|---|---|---|---|---|
{crow}
The same creatinine of 1.0 mg/dL means {crcl(40, 70, 1, 1):.0f} mL/min at 40 but {crcl(90, 70, 1, 1):.0f} mL/min at 90, which is why older patients often need dose reductions despite a "normal" lab value. For a woman, multiply each figure by 0.85.

## How it is used in practice

Drug labels and dosing handbooks often state kidney cut-offs as CrCl bands (for example below 50, below 30 or below 15 mL/min), many of them set from Cockcroft and Gault in the original drug trials. Pharmacists therefore calculate it alongside the lab's eGFR. A measured clearance from a 24-hour urine collection is used when estimates are unreliable, such as after an amputation or in very low muscle mass.

## Common mistakes

- **Entering creatinine in µmol/L.** The equation needs mg/dL; 88 µmol/L entered as 88 gives a meaningless result.
- **Using it when kidney function is changing fast.** In acute kidney injury creatinine lags behind the real filtration rate, so the estimate is too high.
- **Using total body weight in obesity without thinking.** It can overstate clearance markedly, as the example shows.
- **Using CrCl to stage chronic kidney disease.** Staging uses eGFR in mL/min/1.73 m² plus urine albumin.
- **Applying it to children.** Cockcroft and Gault was derived in adults; children use other equations.
''',
     faq_add=[("Why is my creatinine clearance different from the eGFR on my lab report?",
               "eGFR uses a different equation and is scaled to a standard body surface area of 1.73 m². Cockcroft and Gault gives an unscaled value in mL/min that depends on actual weight, so the two can differ by 10 to 30% or more."),
              ("Can this calculator be used for children?",
               "No. The Cockcroft and Gault equation was developed in adults. Children's kidney function is estimated with paediatric equations such as the bedside Schwartz formula, interpreted by their care team.")])

# ---------------------------------------------------------------- Steps to distance
n, h, mm = 10000, 1.75, 70.0
s = 0.414 * h
dist = n * s / 1000
kcal = n * 0.00057 * mm
assert abs(s - 0.7245) < 1e-9 and abs(dist - 7.245) < 1e-9 and abs(kcal - 399) < 1e-9
# measured stride: 13 steps over 10 m
meas = 10 / 13
dist_m = n * meas / 1000
diff = (dist_m - dist) / dist * 100
steps_5k = 5000 / s
walk30 = 30 * 100
walk30_km = walk30 * s / 1000
assert round(steps_5k) == 6901
targets = [('1 km', 1000), ('1 mile', 1609.344), ('5 km', 5000), ('10 km', 10000)]
trow = ''
for name, metres in targets:
    trow += f"| {name} | " + ' | '.join(c(metres / (0.414 * hh)) for hh in (1.55, 1.65, 1.75, 1.85)) + ' |\n'

edit('health/steps-to-distance', date=U,
     intro=("Distance walked equals steps multiplied by step length, and step length is roughly 41% of height. "
            "This steps to distance calculator turns a step count, height and weight into step length, kilometres or miles, and an approximate calorie burn.\n\n"
            "Walkers use it to see what their daily pedometer total means, and people training for charity walks "
            "use it to convert a distance goal into a daily step target."),
     phrase='steps to distance calculator',
     body_add=f'''## Worked example: estimated versus measured step length

With the defaults (10,000 steps, 175 cm, 70 kg) the estimate is a step of {s * 100:.1f} cm, a distance of **{dist:.2f} km** and about **{kcal:.0f} kcal**. Suppose you walk a measured 10 m at your normal pace and take 13 steps. Your real step is 10 ÷ 13 = {meas * 100:.1f} cm, and the same 10,000 steps cover {dist_m:.2f} km, {diff:.0f}% more than the height estimate. Typing your measured step length into the calculator removes that error.

Working the other way, a 5 km charity walk at the default step length takes 5,000 ÷ {s:.4f} ≈ **{c(steps_5k)} steps**. A brisk 30-minute walk at about 100 steps a minute adds roughly {c(walk30)} steps, or {walk30_km:.1f} km.

## Steps needed for common distances

| Distance | 155 cm | 165 cm | 175 cm | 185 cm |
|---|---|---|---|---|
{trow}
Figures use the 0.414 × height estimate for normal walking. Fast walking lengthens the step and uphill walking shortens it.

## How step counts are measured

Phones and fitness bands count steps with an accelerometer that looks for the regular bump of each heel strike. They are usually within a few percent on steady walks but miss steps when the arm is still, such as pushing a pram or holding a shopping trolley, and can add steps on bumpy bus rides. Distance on a watch may come from GPS instead of steps, which is why the two numbers rarely match exactly.

## Common mistakes

- **Using running steps with a walking step length.** Running strides are much longer, so the distance comes out too short.
- **Confusing stride and step.** A stride is two steps (left plus right); entering a stride as step length doubles the distance.
- **Measuring step length over a few metres.** Count over at least 10 m, or better 20 m, at your usual pace.
- **Reading the calorie figure as extra food allowance.** It is a gross estimate that includes the energy you would burn anyway.
- **Entering height in the wrong unit.** 175 typed while the unit is set to inches produces an impossible step length.
''',
     faq_add=[("What is the difference between a step and a stride?",
               "A step is the distance from one foot to the other. A stride is a full gait cycle, from one heel strike to the next strike of the same foot, so it is two steps long."),
              ("How many steps is a 30-minute walk?",
               f"At a brisk pace of about 100 steps a minute, roughly {c(walk30)} steps. For a 175 cm adult that is about {walk30_km:.1f} km.")])

print('done')

# ======================================================================= SECTION _expand_c4.py
"""Expand (2026-12-06), section c4: health/waist-to-height, health/vo2-max, health/alcohol-units,
health/ideal-weight, health/weight-loss-time.
Rewrites each intro as 2 short paragraphs, adds worked examples, practice notes, computed reference tables,
Common mistakes and FAQs. Every number is computed here from each page's default inputs and equations.
Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-06'
M = chr(0x2212)
IN = 2.54


def c(x, d=0):
    return f"{x:,.{d}f}"


def ftin(inches):
    return f"{int(inches // 12)} ft {int(round(inches % 12))} in"


# ---------------------------------------------------------------- Waist-to-height
w, h = 85.0, 178.0
r = w / h
assert round(r, 3) == 0.478
w2 = 95.0
r2 = w2 / h
target = 0.5 * h
cut = w2 - target
assert round(r2, 3) == 0.534 and abs(target - 89) < 1e-9 and abs(cut - 6) < 1e-9
risk_top = 0.6 * h
wtrows = ''
for hin in range(60, 77, 2):
    wtrows += f"| {ftin(hin)} ({hin * IN:.0f} cm) | {hin * 0.5:.1f} in | {hin * 0.6:.1f} in |\n"

edit('health/waist-to-height', date=U,
     intro=("Waist-to-height ratio divides your waist circumference by your height to show how much fat sits around the middle. "
            "This waist-to-height ratio calculator gives the ratio and its risk band from a tape measure and your height.\n\n"
            "GPs, nurses and fitness coaches use it as a quick screen for central obesity, and adults use it at home "
            "to track belly fat, since the simple goal is a waist under half your height."),
     phrase='waist-to-height ratio calculator',
     body_add=f'''## Worked example: setting a waist target

Take the default height of {h:.0f} cm, but a waist of {w2:.0f} cm instead of {w:.0f} cm:

- WHtR = {w2:.0f} {chr(0xF7)} {h:.0f} = **{r2:.3f}**, which falls in the increased risk band (0.5 to 0.59)
- Waist for a ratio of 0.5 = 0.5 × {h:.0f} = **{target:.0f} cm**
- Reduction needed = {w2:.0f} {M} {target:.0f} = **{cut:.0f} cm** ({cut / IN:.1f} in)
- The high risk band starts at 0.6 × {h:.0f} = {risk_top:.1f} cm

At the default waist of {w:.0f} cm the ratio is {r:.3f}, so this person is already {target - w:.0f} cm inside the healthy limit.

## How to measure your waist for this ratio

The 2022 NICE guidance uses the waist measured halfway between the lowest rib and the top of the hip bone. Stand upright with feet together, find both landmarks with your fingers, and place the tape on bare skin at the midpoint, level all the way round. Breathe out gently and read the tape at the end of a normal breath without pulling it tight enough to dent the skin. Take two readings and use the average. Measure height without shoes, standing against a wall.

## Maximum waist by height in inches

For readers who think in feet and inches, these are the waist sizes at the two band boundaries:

| Height | Waist at ratio 0.5 (healthy limit) | Waist at ratio 0.6 (high risk starts) |
|---|---|---|
{wtrows}
## Common mistakes

- **Using your trouser size.** Trousers usually sit below the natural waist, and labelled sizes are often smaller than the real measurement, so the ratio comes out too low.
- **Measuring at the navel.** In many adults the navel sits below the midpoint between rib and hip bone, which changes the reading by a few centimetres.
- **Holding the breath in.** Pulling the stomach in can take several centimetres off. Read the tape after a relaxed breath out.
- **Comparing readings taken at different times of day.** Waist size is larger after meals. Measure at the same time, ideally in the morning before eating.
- **Using the adult bands in pregnancy.** The ratio is not meaningful while pregnant, so wait until well after the birth.
''',
     faq_add=[('Can I use my trouser size as my waist measurement?',
               'No. Trousers sit lower than the natural waist and sizes vary by brand. Measure with a tape at the midpoint between your lowest rib and the top of your hip bone.'),
              ('How much does my waist need to change to move from one band to the next?',
               f'One band step is 0.1 of your height. At {h:.0f} cm that is {0.1 * h:.1f} cm of waist, so a {cut:.0f} cm reduction moves a {w2:.0f} cm waist from increased risk to healthy.')],
     min_words=600)

# ---------------------------------------------------------------- VO2 max (Cooper)
d = 2400.0
vo2 = (d - 504.9) / 44.73
assert round(vo2, 1) == 42.4
v_kmh = d / 1000 / (12 / 60)
pace_s = 12 * 60 / (d / 1000)
assert abs(v_kmh - 12) < 1e-9 and abs(pace_s - 300) < 1e-9
laps = d / 400
tgt = 45.0
d_tgt = tgt * 44.73 + 504.9
assert round(d_tgt) == 2518
extra = d_tgt - d
lap_rows = ''
for lp in [4, 4.5, 5, 5.5, 6, 6.5, 7, 7.5, 8]:
    dd = lp * 400
    p = 720 / (dd / 1000)
    lap_rows += f"| {lp:g} | {c(dd)} m | {(dd - 504.9) / 44.73:.1f} | {int(p // 60)}:{int(round(p % 60)):02d} per km |\n"

edit('health/vo2-max', date=U,
     intro=("VO₂ max is the most oxygen your body can take up and use during hard exercise, in ml per kg of body weight per minute. "
            "This VO₂ max calculator estimates it from the distance covered in the 12-minute Cooper run.\n\n"
            "Runners, coaches, PE teachers and fitness testers use it to rate aerobic fitness without a lab, and "
            "to check progress between training blocks by repeating the same test."),
     phrase='VO₂ max calculator',
     body_add=f'''## Worked example: from track laps to a fitness target

A runner covers {laps:g} laps of a 400 m track in 12 minutes, the default distance of {c(d)} m.

- Average speed = {d / 1000:.1f} km {chr(0xF7)} 0.2 h = **{v_kmh:.0f} km/h**, a pace of {int(pace_s // 60)}:{int(pace_s % 60):02d} per km
- VO₂ max = ({c(d)} {M} 504.9) {chr(0xF7)} 44.73 = **{vo2:.1f} ml/kg/min**

To reach {tgt:.0f} ml/kg/min the distance must be {tgt:.0f} × 44.73 + 504.9 = **{c(d_tgt)} m**, which is {extra:.0f} m more, or about {extra / 400 * 100:.0f}% of an extra lap in the same 12 minutes.

## Running the test in practice

A standard 400 m athletics track gives the most reliable distance, because each lap is measured and the surface is flat. Warm up for about 10 minutes with easy running and a few short strides, then start a stopwatch and run at the fastest pace you can hold for the full 12 minutes. A partner counting laps and marking where you stop to the nearest 10 m saves guesswork. Kenneth Cooper built the equation in 1968 from tests on young US Air Force men, so it is most accurate for fit young adults and less precise for very slow walkers or elite runners.

## Laps of a 400 m track and VO₂ max

| Laps in 12 minutes | Distance | VO₂ max (ml/kg/min) | Average pace |
|---|---|---|---|
{lap_rows}
## Common mistakes

- **Starting too fast.** A sprint in the first two minutes forces a slow finish. Even laps give the best distance.
- **Trusting GPS distance on a track.** Watches often over or under read by several percent on tight bends. Count laps instead.
- **Testing on a hilly or windy route.** Hills and headwind lower the distance and the estimate. Use flat ground on a calm day.
- **Skipping the warm-up.** A cold start costs distance in the first laps and raises the risk of a strain.
- **Comparing results from different methods.** A Cooper result, a watch estimate and a lab test can differ by several units. Track progress with the same method each time.
''',
     faq_add=[('Why does my smartwatch show a different VO₂ max from the Cooper test?',
               'Watches estimate VO₂ max from the link between running speed and heart rate on everyday runs, while the Cooper test uses a maximal 12-minute effort. Differences of a few ml/kg/min are normal.'),
              ('How often should I repeat the Cooper test?',
               'Every 6 to 8 weeks is enough to see a training effect. Test on the same track, at a similar time of day and in similar weather so the results are comparable.')],
     min_words=600)

# ---------------------------------------------------------------- Alcohol units
v, abv = 500.0, 0.05
u = v * abv * 1000 / 1000  # ml x ABV% / 1000 with ABV% = 5
u = v * (abv * 100) / 1000
sd = v * abv / 17.74
assert abs(u - 2.5) < 1e-9 and round(sd, 2) == 1.41
night = [('2 pints (568 mL) of 4.5% beer', 2 * 568 * 4.5 / 1000),
         ('1 glass (175 mL) of 13% wine', 175 * 13 / 1000),
         ('2 single shots (25 mL) of 40% spirit', 2 * 25 * 40 / 1000)]
tot = sum(x for _, x in night)
assert round(tot, 2) == 9.39
share = tot / 14 * 100
nrows = ''.join(f"| {n} | {x:.2f} |\n" for n, x in night)
OZ = 29.5735
us = [('Beer, 12 fl oz at 5%', 12, 5), ('Wine, 5 fl oz at 12%', 5, 12), ('Spirit, 1.5 fl oz at 40%', 1.5, 40)]
usrows = ''
for n, oz, a in us:
    ml = oz * OZ
    usrows += f"| {n} | {ml:.0f} mL | {ml * a / 100:.1f} mL | {ml * a / 100 / 17.74:.2f} | {ml * a / 1000:.2f} |\n"
wk = [('500 mL bottles of 5% beer', 500 * 5 / 1000), ('175 mL glasses of 13% wine', 175 * 13 / 1000),
      ('25 mL shots of 40% spirit', 1.0), ('60 mL pegs of 42.8% spirit', 60 * 42.8 / 1000),
      ('568 mL pints of 4% beer', 568 * 4 / 1000)]
wkrows = ''.join(f"| {n} | {x:.2f} | {14 / x:.1f} |\n" for n, x in wk)
bottle = 700 * 40 / 1000
assert abs(bottle - 28) < 1e-9

edit('health/alcohol-units', date=U,
     intro=("A UK alcohol unit is 10 mL (8 g) of pure alcohol, and a US standard drink is about 14 g. "
            "This alcohol units calculator works out both from a drink's volume and its ABV printed on the label.\n\n"
            "Drinkers use it to keep a weekly total against the UK guideline of 14 units, and doctors, "
            "pharmacists and health workers use it to turn a patient's description of their drinking into a clear figure."),
     phrase='alcohol units calculator',
     body_add=f'''## Worked example: adding up a night out

The default drink, a {v:.0f} mL bottle of {abv * 100:.0f}% beer, holds {v:.0f} × {abv * 100:.0f} {chr(0xF7)} 1,000 = **{u:.1f} units**, or {sd:.2f} US standard drinks. Now add up a typical evening:

| Drinks | UK units |
|---|---|
{nrows}| **Total** | **{tot:.2f}** |

That single evening is {share:.0f}% of the 14 unit weekly guideline. At roughly one unit cleared per hour, it takes about {math.ceil(tot)} hours from the first drink for this amount to leave the body, so someone who stops at midnight may still have alcohol in their blood well into the morning.

## Why a US standard drink is the same for beer, wine and spirits

US guidance picks the usual serving sizes so that each holds close to 14 g (17.7 mL) of alcohol:

| Serving | Volume | Pure alcohol | US standard drinks | UK units |
|---|---|---|---|---|
{usrows}
Each of these is about 1.8 UK units, which is why one "drink" in an American study counts for almost two units in British advice.

## How many drinks reach 14 units a week

| Drink | Units each | Drinks to reach 14 units |
|---|---|---|
{wkrows}
## Common mistakes

- **Counting one glass of wine as one unit.** That was roughly true for small 125 mL glasses of 8% wine. A modern 175 mL glass at 13% is over 2 units.
- **Confusing proof with ABV.** US proof is twice the ABV, so 80 proof whisky is 40%. Entering 80 gives double the true units.
- **Forgetting home pours.** Drinks poured at home are often larger than pub measures. Measure a usual pour once with a measuring jug.
- **Mixing up definitions between countries.** A guideline from Australia, the US or Japan uses a different gram value per drink, so check before comparing.
- **Saving units for the weekend.** The 14 unit guideline assumes drinking spread over three or more days; drinking it in one or two sessions raises the risk of harm.
''',
     faq_add=[('How many units are in a 700 mL bottle of spirits?',
               f'A 700 mL bottle at 40% ABV holds 700 × 40 {chr(0xF7)} 1,000 = {bottle:.0f} units, which is twice the UK weekly guideline.'),
              ('How do I convert proof to ABV?',
               'In the US, divide proof by 2, so 80 proof is 40% ABV. Enter the ABV, not the proof, in the calculator.')],
     min_words=650)

# ---------------------------------------------------------------- Ideal weight (Devine)
base, hm = 50.0, 1.75
hin = hm / 0.0254
iw = base + 2.3 * (hin - 60)
lo = 18.5 * hm ** 2
hi = 24.9 * hm ** 2
assert round(iw, 1) == 70.5 and round(lo, 1) == 56.7 and round(hi, 1) == 76.3
LB = 0.45359237
wf = 45.5 + 2.3 * (1.65 / 0.0254 - 60)
assert round(wf, 1) == 56.9
pbw = 50 + 0.91 * (175 - 152.4)
assert round(pbw, 1) == 70.6
tv6, tv8 = 6 * pbw, 8 * pbw
iwrows = ''
for hi_in in range(60, 77, 2):
    mm = hi_in * 0.0254
    dm = (50 + 2.3 * (hi_in - 60)) / LB
    dw = (45.5 + 2.3 * (hi_in - 60)) / LB
    iwrows += f"| {ftin(hi_in)} | {dm:.0f} lb | {dw:.0f} lb | {18.5 * mm ** 2 / LB:.0f} to {24.9 * mm ** 2 / LB:.0f} lb |\n"

old_ex = '''A man 180 cm tall (70.87 inches):

- Devine ideal weight = 50 + 2.3 × 10.87 = **75.0 kg** (165 lb)
- Healthy BMI range = 18.5 × 1.8² to 24.9 × 1.8² = **59.9 {ND} 80.7 kg**'''.replace('{ND}', chr(0x2013))
new_ex = f'''A man {hm * 100:.0f} cm tall ({hin:.2f} inches, the default):

- Devine ideal weight = 50 + 2.3 × {hin - 60:.2f} = **{iw:.1f} kg** ({iw / LB:.0f} lb)
- Healthy BMI range = 18.5 × {hm}² to 24.9 × {hm}² = **{lo:.1f} to {hi:.1f} kg**'''

edit('health/ideal-weight', date=U,
     intro=("Ideal body weight formulas give a single reference weight for an adult of a given height and sex. "
            "This ideal weight calculator uses the Devine formula and adds the healthy weight range for BMI 18.5 to 24.9.\n\n"
            "Doctors, pharmacists and dietitians use ideal body weight to dose some medicines and plan nutrition, "
            "while adults use the healthy range to pick a realistic weight goal for their height."),
     phrase='ideal weight calculator',
     replace=[(old_ex, new_ex)],
     before='## Important',
     body_add=f'''## How ideal body weight is used in hospitals

The Devine formula was written for drug dosing, and that is still its main clinical use. Some antibiotics and other medicines are dosed on ideal rather than actual weight in people with obesity, because the drug does not spread into fat tissue. In intensive care, ventilator settings are based on predicted body weight, which uses the same idea in centimetres: 50 + 0.91 × (height in cm {M} 152.4) for men. For the default man of 175 cm that gives {pbw:.1f} kg, so a lung protective tidal volume of 6 to 8 mL/kg is about **{tv6:.0f} to {tv8:.0f} mL**. Dosing decisions always rest with the prescriber.

## Ideal weight by height in feet and inches

| Height | Devine (men) | Devine (women) | Healthy BMI range |
|---|---|---|---|
{iwrows}
## Common mistakes

- **Using it below 5 feet.** The formula subtracts weight for each inch under 60, so results for shorter adults are too low. Use the BMI range instead.
- **Treating the number as a personal goal.** A muscular person can be healthy well above the Devine figure; the range is a better guide than one value.
- **Measuring height in shoes.** Two or three centimetres of heel adds over 2 kg to the Devine result.
- **Confusing ideal and adjusted body weight.** Adjusted weight sits between ideal and actual weight and is a separate dosing value.
- **Applying it to children.** These formulas are for adults. Children are assessed with growth charts and BMI-for-age percentiles.
''',
     faq_add=[('What is predicted body weight on a ventilator?',
               f'It is a height based weight used to set breath size in intensive care: 50 + 0.91 × (height in cm {M} 152.4) for men and 45.5 + 0.91 × (height in cm {M} 152.4) for women. It is almost the same as the Devine formula.'),
              ('Can the ideal weight calculator be used for children?',
               'No. The Devine formula is for adults of 5 feet and over. A child\'s weight is judged on growth charts and BMI-for-age percentiles by a health professional.')],
     min_words=650)

# ---------------------------------------------------------------- Weight loss time
L, dd = 5.0, 500.0
days = L * 7700 / dd
assert abs(days - 77) < 1e-9 and round(days / 7) == 11
wkly = dd * 7 / 7700
goal, weeks = 4.0, 12
need = goal * 7700 / (weeks * 7)
assert round(need) == 367
wl_rows = ''
for kg in [2, 5, 10, 15]:
    cells = ' | '.join(f"{kg * 7700 / dfc / 7:.0f} weeks" for dfc in (250, 500, 750))
    wl_rows += f"| {kg} kg | {cells} |\n"
bw = 80.0
pct_rate = wkly / bw * 100

edit('health/weight-loss-time', date=U,
     intro=("Losing body fat takes a steady gap between the calories you eat and the calories you burn. "
            "This calorie deficit and weight loss time calculator estimates the weeks needed for a goal, or the daily deficit for a deadline, using about 7,700 kcal per kg.\n\n"
            "People planning a diet use it to set a realistic timeline, and dietitians and coaches use it to "
            "explain why moderate deficits work better than crash diets."),
     phrase='weight loss time calculator',
     before='## Important',
     body_add=f'''## Worked example: working back from a deadline

The default goal of {L:.0f} kg at {dd:.0f} kcal a day takes {L:.0f} × 7,700 {chr(0xF7)} {dd:.0f} = {days:.0f} days, about **{days / 7:.0f} weeks**, at {wkly:.2f} kg a week. For an {bw:.0f} kg adult that is {pct_rate:.2f}% of body weight a week, inside the usual 0.5 to 1 kg range.

Now suppose the target is {goal:.0f} kg in {weeks} weeks for an event:

- Total energy = {goal:.0f} × 7,700 = {c(goal * 7700)} kcal
- Days available = {weeks} × 7 = {weeks * 7}
- Daily deficit = {c(goal * 7700)} {chr(0xF7)} {weeks * 7} = **{need:.0f} kcal a day**

That is a moderate deficit. If a deadline produces a figure above 1,000 kcal a day, move the date rather than eat less.

## Weeks to reach common goals

| Weight to lose | At 250 kcal/day | At 500 kcal/day | At 750 kcal/day |
|---|---|---|---|
{wl_rows}
Real progress is usually slower than these figures in the later months, because a lighter body burns fewer calories.

## Measuring your real deficit

A deficit cannot be measured directly, so estimate it from your results. Weigh yourself at the same time each morning and compare weekly averages. Each 0.5 kg drop in the weekly average over a week suggests an average deficit of about 550 kcal a day. If the average does not move for three or four weeks, reduce intake slightly or add activity.

## Common mistakes

- **Expecting the 7,700 kcal rule to hold for a year.** It works for the first weeks and months. Over longer periods the body adapts and the same intake gives a smaller deficit.
- **Eating back all exercise calories.** Fitness trackers often overestimate calories burned, so eating them back can wipe out the deficit.
- **Judging progress on single weigh-ins.** Water and food can move the scale 1 to 2 kg from one day to the next.
- **Choosing the biggest deficit possible.** Large deficits are hard to keep up, increase muscle loss and are more likely to end in regain.
- **Forgetting drinks.** Juice, sweetened coffee and alcohol add calories that people rarely log.
''',
     faq_add=[('What daily deficit do I need to lose weight by a set date?',
               f'Multiply the kilograms to lose by 7,700 and divide by the days available. Losing {goal:.0f} kg in {weeks} weeks needs about {need:.0f} kcal a day. Keep the deficit at 1,000 kcal a day or less.'),
              ('Should my calorie deficit change as I lose weight?',
               'Your maintenance calories fall as you get lighter, so the same food intake gives a smaller deficit over time. Recalculate your needs after every 4 to 5 kg lost.')],
     min_words=650)

print('c4 done')

# ======================================================================= SECTION _expand_c5.py
"""Expand (2026-12-06), section c5: conversion/feet-to-inches, conversion/cent-to-sq-ft, conversion/stone-to-kg,
conversion/oz-to-grams, conversion/gallons-to-liters.
Rewrites each intro as 2 short paragraphs, adds worked examples from each page's DEFAULT input, practice notes,
computed tables, Common mistakes and FAQs. Every number is computed here with exact conversion factors.
Run once on the original files."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-06'

IN_CM = 2.54
FT_M = 0.3048
LB_KG = 0.45359237
OZ_G = LB_KG * 1000 / 16
ST_KG = 14 * LB_KG
GAL_US = 3.785411784
GAL_UK = 4.54609
ACRE_FT2 = 43560.0
CENT_FT2 = ACRE_FT2 / 100
CENT_M2 = CENT_FT2 * FT_M ** 2


def c(x, d=0):
    return f"{x:,.{d}f}"


# ---------------------------------------------------------------- Feet to inches (default 5 ft)
ft = 5.0
inch = ft * 12
cm = inch * IN_CM
yd = ft / 3
assert inch == 60 and abs(cm - 152.4) < 1e-9 and abs(yd - 1.6667) < 1e-4
# extend: 5 ft 7 in
h_in = 5 * 12 + 7
h_cm = h_in * IN_CM
assert h_in == 67 and abs(h_cm - 170.18) < 1e-9
# decimal feet to feet-inches-fraction table
dec = [0.1, 0.25, 0.3, 0.5, 0.6, 0.75, 0.9]
drows = ''
for d in dec:
    ins = d * 12
    sixteenths = round(ins * 16)
    whole, frac = divmod(sixteenths, 16)
    fr = ''
    if frac:
        num, den = frac, 16
        while num % 2 == 0:
            num //= 2; den //= 2
        fr = f' {num}/{den}'
    drows += f"| {d:g} ft | {ins:.2f} in | about {whole}{fr} in |\n"
# room: 12 ft 6 in by 10 ft 9 in, area in sq ft
L1 = 12 + 6 / 12
W1 = 10 + 9 / 12
A1 = L1 * W1
assert abs(A1 - 134.375) < 1e-9
A1_m2 = A1 * FT_M ** 2

edit('conversion/feet-to-inches', date=U,
     intro=("A foot is exactly 12 inches, so converting between the two is a single multiplication, but mixed "
            "measurements like 5 ft 7 in still trip people up. This feet to inches calculator converts feet to "
            "inches, centimetres and yards at once.\n\n"
            "Carpenters, tailors, parents checking a child's height chart and anyone reading a US or UK spec sheet "
            "use it to move between whole inches, decimal feet and metric without rounding slips."),
     phrase='feet to inches calculator',
     body_add=f'''## Worked example: 5 feet

The calculator opens at **{ft:g} ft**.

1. Inches: {ft:g} × 12 = **{inch:g} in**.
2. Centimetres: {inch:g} × 2.54 = **{cm:.1f} cm** (or {ft:g} × 30.48).
3. Yards: {ft:g} ÷ 3 = **{yd:.4f} yd**.

For a height such as 5 ft 7 in, convert only the feet and then add the loose inches: {ft:g} × 12 + 7 = **{h_in} in**, which is {h_in} × 2.54 = **{h_cm:.2f} cm**.

## Decimal feet to inches on a tape

Site plans and laser measures often print decimal feet, while tape measures are marked in inches and sixteenths. Multiply the decimal part by 12, then round to the nearest 1/16 in to find the mark on the tape.

| Decimal part | Exact inches | Nearest tape mark |
|---|---|---|
{drows}
## Measuring rooms in feet and inches

A room measured as 12 ft 6 in by 10 ft 9 in must be turned into decimal feet before multiplying: 12.5 × 10.75 = **{A1:.3f} sq ft**, or {A1_m2:.2f} m². Multiplying 12.6 by 10.9 instead (reading the inches as decimals) gives {12.6 * 10.9:.2f} sq ft, an error of {(12.6 * 10.9 - A1) / A1 * 100:.1f}%, which is enough to under-order flooring.

## Common mistakes

- **Reading 5.6 ft as 5 ft 6 in.** 5.6 ft is 5 ft 7.2 in. Only 5.5 ft equals 5 ft 6 in, because one foot has 12 inches, not 10.
- **Dropping the loose inches.** For 6 ft 2 in, convert the 6 ft to 72 in and then add 2, giving 74 in. Converting only the feet gives a height 2 in short.
- **Mixing up the prime marks.** A single mark (′) means feet and a double mark (″) means inches, so 6′2″ is six feet two inches.
- **Assuming lumber is the stated size.** A 2 by 4 board is sold by its nominal size; the real cross section is about 1.5 by 3.5 in, although the length in feet is accurate.
''',
     faq_add=[("What is 5.6 feet in feet and inches?",
               "5 ft 7.2 in. Multiply the decimal part by 12: 0.6 × 12 = 7.2 in."),
              ("How many inches tall is 6 ft 1 in?",
               f"{6 * 12 + 1} inches, which is {(6 * 12 + 1) * IN_CM:.2f} cm.")])

# ---------------------------------------------------------------- Cent to sq ft (default 5 cents)
cents = 5.0
sqft = cents * CENT_FT2
m2 = cents * CENT_M2
acre = cents / 100
ha = m2 / 10000
assert abs(sqft - 2178) < 1e-9 and abs(m2 - 202.343) < 1e-3 and abs(ha - 0.0202343) < 1e-7
# frontage: square-ish plot 33 ft x 66 ft
fr, dp = 33.0, 66.0
plot_ft2 = fr * dp
plot_cents = plot_ft2 / CENT_FT2
assert abs(plot_cents - 5.0) < 1e-9
# Kerala area units relative to cent: ares, guntha, ground (Tamil Nadu, 2400 sq ft)
GUNTHA_FT2 = 1089.0
GROUND_FT2 = 2400.0
ARE_M2 = 100.0
cmp_rows = (f"| 1 are | {ARE_M2 / FT_M ** 2:,.1f} | {ARE_M2 / CENT_M2:.3f} |\n"
            f"| 1 guntha | {GUNTHA_FT2:,.0f} | {GUNTHA_FT2 / CENT_FT2:.3f} |\n"
            f"| 1 ground (Chennai) | {GROUND_FT2:,.0f} | {GROUND_FT2 / CENT_FT2:.3f} |\n"
            f"| 1 acre | {ACRE_FT2:,.0f} | 100 |\n"
            f"| 1 hectare | {10000 / FT_M ** 2:,.0f} | {10000 / CENT_M2:.2f} |\n")
assert abs(GUNTHA_FT2 / CENT_FT2 - 2.5) < 1e-9
# price per cent -> total and per sq ft
ppc = 450000.0
total = ppc * cents
ppsf = ppc / CENT_FT2
assert total == 2250000

edit('conversion/cent-to-sq-ft', date=U,
     intro=("One cent is one hundredth of an acre, exactly 435.6 square feet, and it is the everyday land unit in "
            "Kerala and much of South India. This cent to sq ft calculator converts cents to square feet, square "
            "metres, acres and hectares together.\n\n"
            "Plot buyers, brokers and surveyors use it to compare listings quoted in cents with building rules and "
            "sale deeds written in square feet or square metres."),
     phrase='cent to sq ft calculator',
     body_add=f'''## Worked example: a 5 cent plot

The calculator opens at **{cents:g} cents**.

1. Square feet: {cents:g} × 435.6 = **{c(sqft)} sq ft**.
2. Square metres: {c(sqft)} × 0.09290304 = **{m2:.2f} m²**.
3. Acres: {cents:g} ÷ 100 = **{acre:g} acre**.
4. Hectares: {m2:.2f} ÷ 10,000 = **{ha:.4f} ha**.

A rectangular plot measuring {fr:g} ft along the road and {dp:g} ft deep has {c(plot_ft2)} sq ft, which is exactly {plot_cents:g} cents. If the seller asks ₹{c(ppc)} per cent, the plot costs ₹{c(total)}, or about ₹{c(ppsf)} per sq ft.

## How cents relate to other South Indian land units

| Unit | Sq ft | Cents |
|---|---|---|
{cmp_rows}
A guntha, common in Karnataka and Telangana, is exactly 2.5 cents. A Chennai ground of 2,400 sq ft is about 5.5 cents, so a "one ground" plot is a little larger than a 5 cent plot.

## Checking a plot on paper

Land documents in Kerala often give the extent in ares as well as cents, since the survey department works in metric. Multiply ares by 2.471 to get cents. When a listing gives road frontage and depth in feet, multiply them for sq ft and divide by 435.6 to check the cents figure the seller quotes. Irregular plots need the full survey sketch, because a simple length times width overstates a plot that narrows towards the back.

## Common mistakes

- **Treating 1 cent as 400 or 450 sq ft.** Rounded figures sound convenient but a 10 cent plot would be off by 356 sq ft at 400.
- **Using a ground or guntha rate as a per cent rate.** A guntha is 2.5 cents and a ground is about 5.5 cents, so the price per unit is not comparable without converting.
- **Confusing cents with ares.** One are is 100 m², about 2.47 cents, not one cent.
- **Measuring a sloping plot along the ground.** Area in records is the horizontal (plan) area; taping up and down a slope gives a larger number.
- **Ignoring setbacks.** A 5 cent plot of {c(sqft)} sq ft does not allow a {c(sqft)} sq ft footprint; local building rules reserve front, side and rear margins.
''',
     faq_add=[("How many cents is one guntha?",
               "Exactly 2.5 cents. A guntha is 1,089 sq ft and a cent is 435.6 sq ft."),
              ("How do I convert ares to cents?",
               f"Multiply by about 2.471. One are is 100 m², which is {ARE_M2 / CENT_M2:.3f} cents.")])

# ---------------------------------------------------------------- Stone to kg (default 11 st)
st = 11.0
kg = st * ST_KG
lb = st * 14
assert abs(kg - 69.853) < 1e-3 and lb == 154
# 11 st 9 lb
lb2 = 11 * 14 + 9
kg2 = lb2 * LB_KG
assert lb2 == 163
# kg to stone and pounds: 82 kg
k3 = 82.0
tot_lb = k3 / LB_KG
s3 = int(tot_lb // 14)
p3 = tot_lb - 14 * s3
assert s3 == 12 and abs(p3 - 12.78) < 0.01
# weight change table: losing 1 lb/week etc. Instead: half stone steps around default
rows = ''
for kgv in [45, 55, 62, 68, 74, 80, 88, 95, 105, 115]:
    t = kgv / LB_KG
    s = int(t // 14)
    p = t - 14 * s
    if round(p) == 14:
        s, p = s + 1, 0.0
    rows += f"| {kgv} kg | {s} st {round(p)} lb | {kgv / ST_KG:.2f} st |\n"

edit('conversion/stone-to-kg', date=U,
     intro=("A stone is exactly 14 pounds, or 6.35029318 kg, and in the UK and Ireland it is still the usual way "
            "people state body weight. This stone to kg calculator converts stone to kilograms and pounds in both "
            "directions.\n\n"
            "Slimmers, gym members, NHS patients and travellers use it to match bathroom scales in stone with "
            "medical records, flight limits and health calculators that work in kilograms."),
     phrase='stone to kg calculator',
     body_add=f'''## Worked example: 11 stone

The calculator opens at **{st:g} st**.

1. Pounds: {st:g} × 14 = **{lb:g} lb**.
2. Kilograms: {lb:g} × 0.45359237 = **{kg:.2f} kg** (the same as {st:g} × 6.35029).

Most UK scales read stone and pounds, so a reading of 11 st 9 lb is {st:g} × 14 + 9 = {lb2} lb, which is {lb2} × 0.45359237 = **{kg2:.2f} kg**. Typing 11.9 into the stone field instead would give {11.9 * ST_KG:.2f} kg, because 11.9 st means 11 st and 12.6 lb.

## Kilograms back to stone and pounds

To go the other way, convert kg to pounds, take whole stones, and keep the remainder as pounds. For {k3:g} kg: {k3:g} ÷ 0.45359237 = {tot_lb:.2f} lb; {tot_lb:.2f} ÷ 14 = {s3} whole stone with {p3:.1f} lb left, so **{s3} st {round(p3)} lb**.

| Kilograms | Stone and pounds | Decimal stone |
|---|---|---|
{rows}
## Where stone is still used

Stone appears on UK bathroom scales, slimming club cards and in boxing and horse racing commentary, while GP surgeries, hospitals and airlines record kilograms. Weight loss is often tracked in pounds within a stone, so a target of "lose half a stone" means 7 lb, or {7 * LB_KG:.2f} kg.

## Common mistakes

- **Typing stone and pounds as a decimal.** 10 st 5 lb is not 10.5 st. It is 10 + 5/14 = {10 + 5 / 14:.3f} st, or {(10 * 14 + 5) * LB_KG:.2f} kg.
- **Using 6.3 or 6.4 kg per stone.** Over a body weight of 15 st those rounded factors are off by about {15 * (ST_KG - 6.3):.1f} kg and {15 * (6.4 - ST_KG):.1f} kg.
- **Assuming the US uses stone.** American scales and forms use pounds only, so a US figure of 150 means pounds, about 10 st 10 lb.
- **Rounding kg to stone before rounding pounds.** Convert the whole value to pounds first, then split into stone, so the remaining pounds never exceed 13.
''',
     faq_add=[("How do I convert 10 st 5 lb to kg?",
               f"Multiply 10 by 14, add 5 to get 145 lb, then multiply by 0.45359237: about {145 * LB_KG:.1f} kg."),
              ("What is 82 kg in stone and pounds?",
               f"About {s3} st {round(p3)} lb ({k3 / ST_KG:.2f} stone).")])

# ---------------------------------------------------------------- Ounces to grams (default 1 oz)
oz = 1.0
g = oz * OZ_G
lbv = oz / 16
kgv = g / 1000
assert abs(g - 28.349523125) < 1e-12 and lbv == 0.0625
# recipe: 6 oz flour, 3 oz sugar, 2 oz butter
recipe = [('Plain flour', 6), ('Caster sugar', 3), ('Butter', 2), ('Chocolate chips', 4)]
rrows = ''
tot = 0
for name, o in recipe:
    gg = o * OZ_G
    tot += gg
    rrows += f"| {name} | {o} oz | {gg:.1f} g | {5 * round(gg / 5)} g |\n"
assert abs(tot - 15 * OZ_G) < 1e-9
# troy vs avoirdupois
TROY = 31.1034768
diff_pct = (TROY - OZ_G) / OZ_G * 100
assert abs(diff_pct - 9.71) < 0.01

edit('conversion/oz-to-grams', date=U,
     intro=("The avoirdupois ounce is exactly 28.349523125 grams, and 16 of them make a pound. This ounces to grams "
            "calculator converts ounces to grams, pounds and kilograms together, and works backwards from grams.\n\n"
            "Home bakers following American or older British recipes, shippers weighing letters and small parcels, "
            "and people reading nutrition labels use it to switch between imperial and metric weights accurately."),
     phrase='ounces to grams calculator',
     body_add=f'''## Worked example: 1 ounce

The calculator opens at **{oz:g} oz**.

1. Grams: {oz:g} × 28.349523125 = **{g:.2f} g**.
2. Pounds: {oz:g} ÷ 16 = **{lbv:g} lb**.
3. Kilograms: {g:.2f} ÷ 1,000 = **{kgv:.5f} kg**.

## Converting a recipe from ounces

A cookie recipe written in ounces converts line by line. Scales in 5 g steps are fine for baking, because rounding each line changes it by no more than 2.5 g.

| Ingredient | Recipe | Exact grams | Rounded |
|---|---|---|---|
{rrows}
The batch weighs {tot:.0f} g in total, or 15 oz. Many British cookbooks used a shortcut of 25 g per ounce; for this recipe that would give {15 * 25} g, about {(15 * OZ_G - 375) / (15 * OZ_G) * 100:.0f}% too little of every ingredient, which is why metric reprints often look slightly odd.

## Ounces on labels and in shipping

Packaged food sold in the US carries both oz and g, and the gram figure is the legal one in most other countries. Carriers in the US price letters by the ounce, so a 3.5 oz envelope ({3.5 * OZ_G:.0f} g) costs more than a 3 oz one. Kitchen and postal scales usually switch between the two units with a button, using the same 28.35 g factor.

## Common mistakes

- **Using fluid ounces for dry ingredients.** A cup of flour is 8 fl oz by volume but weighs only about 4.25 oz (120 g). Fluid ounces measure volume and need a density to turn into grams.
- **Using troy ounces for food or avoirdupois for gold.** A troy ounce is {TROY:.4f} g, {diff_pct:.1f}% heavier than the ordinary ounce.
- **Rounding to 30 g per ounce.** That overstates a pound by {16 * 30 - 16 * OZ_G:.0f} g, which matters for yeast, salt and baking powder.
- **Writing pounds and ounces as a decimal.** 1 lb 8 oz is 24 oz or {24 * OZ_G:.0f} g, and equals 1.5 lb, not 1.8 lb.
''',
     faq_add=[("Is an ounce of gold the same as an ounce of food?",
               f"No. Gold uses the troy ounce of {TROY:.4f} g, while food uses the avoirdupois ounce of 28.3495 g."),
              ("How many grams is a quarter pound?",
               f"4 oz, which is {4 * OZ_G:.1f} g.")])

# ---------------------------------------------------------------- Gallons to liters (default 1 US gal)
gal = 1.0
L = gal * GAL_US
uk = L / GAL_UK
mL = L * 1000
m3 = L / 1000
assert abs(L - 3.785411784) < 1e-12 and abs(uk - 0.832674) < 1e-6
# fuel economy: mpg US vs UK to L/100 km
MILE_KM = 1.609344
mrows = ''
for mpg in [20, 25, 30, 40, 50]:
    us = 100 * GAL_US / (mpg * MILE_KM)
    ukv = 100 * GAL_UK / (mpg * MILE_KM)
    mrows += f"| {mpg} mpg | {us:.2f} L/100 km | {ukv:.2f} L/100 km |\n"
# water tank 300 US gal mass
tank = 300
tank_L = tank * GAL_US
tank_kg = tank_L * 0.998  # water at 20 C, kg per L
# 12 gallon fill
fill = 12
fill_L = fill * GAL_US

edit('conversion/gallons-to-liters', date=U,
     intro=("A US gallon holds exactly 3.785411784 litres, while the imperial gallon used in the UK holds 4.54609 "
            "litres. This gallons to liters calculator converts US gallons to litres, imperial gallons, millilitres "
            "and cubic metres at once.\n\n"
            "Drivers comparing fuel figures, homeowners sizing water heaters and tanks, and anyone following an "
            "American spec sheet use it to avoid mixing up the two gallons."),
     phrase='gallons to liters calculator',
     body_add=f'''## Worked example: 1 US gallon

The calculator opens at **{gal:g} US gal**.

1. Litres: {gal:g} × 3.785411784 = **{L:.4f} L**.
2. Imperial gallons: {L:.4f} ÷ 4.54609 = **{uk:.4f} UK gal**.
3. Millilitres: {L:.4f} × 1,000 = **{c(mL, 1)} mL**.
4. Cubic metres: {L:.4f} ÷ 1,000 = **{m3:.6f} m³**.

At a US pump, a {fill} gallon fill is {fill} × 3.785 = **{fill_L:.1f} L**. A {tank} gallon US water tank holds {c(tank_L)} L, and the water in it weighs about {c(tank_kg)} kg, which is worth knowing before placing it on a raised stand or floor.

## Gallons and fuel economy

The size of the gallon changes what an mpg figure means. The same mpg number in the UK describes a more thirsty car than in the US, because each imperial gallon contains 20% more fuel.

| Fuel economy | Using US gallons | Using UK gallons |
|---|---|---|
{mrows}
To convert, use L/100 km = 235.21 ÷ US mpg or 282.48 ÷ UK mpg. The [fuel economy calculator](/everyday-life/fuel-economy/) handles the full set of units.

## Common mistakes

- **Using the US gallon for UK figures.** British tank sizes, older recipes and mpg ratings use the 4.546 L imperial gallon.
- **Mixing up dry and liquid gallons.** The US dry gallon (4.405 L) is an obsolete grain measure and is not used for fuel or water.
- **Treating a gallon of water as 4 kg.** A US gallon of water weighs about {GAL_US * 0.998:.2f} kg, and an imperial gallon about {GAL_UK * 0.998:.2f} kg.
- **Rounding 3.785 to 4 for large volumes.** For a {tank} gallon tank that adds about {c(tank * 4 - tank_L)} L that does not exist.
- **Forgetting that tank ratings are nominal.** A "50 gallon" water heater often delivers less hot water than its full volume because incoming cold water mixes in as it drains.
''',
     faq_add=[("Why do UK cars show higher mpg than US cars?",
               "UK mpg uses the imperial gallon of 4.546 L, which is about 20% larger than the US gallon, so more miles fit in each gallon for the same fuel use."),
              ("How much does a gallon of water weigh?",
               f"About {GAL_US * 0.998:.2f} kg (8.33 lb) for a US gallon and about {GAL_UK * 0.998:.2f} kg (10 lb) for an imperial gallon at room temperature.")])

print('c5 done')

# ======================================================================= SECTION _expand_c6.py
"""Expand (2026-12-06), section c6: conversion/mph-to-kmh, conversion/ml-to-oz, conversion/gaj-to-sq-ft,
conversion/feet-to-meters, conversion/psi-to-bar.
Rewrites each intro as 2 short paragraphs, adds worked examples from each page's DEFAULT inputs, practice notes,
computed reference tables, Common mistakes and FAQs. Exact unit factors as in src/lib/units.ts.
Run once on the original files."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inplace import edit
U = '2026-12-06'


def c(x, d=0):
    return f"{x:,.{d}f}"


def g(x, sig=6):
    """Up to `sig` significant figures, thousands separators, no trailing zeros."""
    if x == 0:
        return '0'
    d = max(0, sig - 1 - int(math.floor(math.log10(abs(x)))))
    s = f"{x:,.{d}f}"
    if '.' in s:
        s = s.rstrip('0').rstrip('.')
    return s


# ======================================================================= MPH to KM/H
MPH = 0.44704            # m/s
KMH = 1 / 3.6            # m/s
KN = 1852 / 3600         # m/s
v = 60.0
ms = v * MPH
kmh = ms / KMH
kn = ms / KN
assert abs(kmh - 96.56064) < 1e-9 and abs(ms - 26.8224) < 1e-12 and abs(kn - 52.138575) < 1e-5
# distance per second and per minute at the default
m_per_min = ms * 60
# Travel time over 100 km at various speeds, and time saved going from 60 to 70 mph over 100 miles
trip_mi = 100.0
t60 = trip_mi / 60 * 60
t70 = trip_mi / 70 * 60
saved = t60 - t70
assert abs(saved - 14.2857) < 1e-3
# reaction distance (1.5 s) table
rows = ''
for s_mph in (20, 30, 40, 50, 60, 70, 80):
    s_ms = s_mph * MPH
    rows += f"| {s_mph} mph | {s_mph * MPH / KMH:.1f} km/h | {s_ms:.2f} m/s | {s_ms * 1.5:.1f} m |\n"
# 1.5 s at 60 mph
react60 = ms * 1.5
assert abs(react60 - 40.2336) < 1e-9

edit('conversion/mph-to-kmh', date=U,
     intro=("Miles per hour is the road speed unit of the US and UK, while kilometres per hour is used on signs and "
            "speedometers almost everywhere else. This mph to km/h calculator converts both ways and also shows the "
            "speed in metres per second and knots.\n\n"
            "Drivers renting a car abroad, cyclists comparing ride data and students solving motion problems use it "
            "to read a speed limit, a speedometer or a test result in the unit they think in."),
     phrase='mph to km/h calculator',
     faq_add=[("Why does my speedometer show a higher speed than my GPS?",
               "Speedometers are allowed to over read but never under read. UK and EU rules permit roughly 10% plus "
               "4 km/h of over reading, so a dial showing 70 mph often means about 66 to 67 mph by GPS. Worn or "
               "smaller tyres change it too."),
              ("How do I convert mph to metres per second?",
               "Multiply by 0.44704. 60 mph is 26.82 m/s, which is the unit physics formulas such as kinetic energy "
               "and stopping distance expect.")],
     body_add=f'''## Worked example: 60 mph in every unit

The calculator opens at **60 mph**. One mile is exactly 1,609.344 m and one hour is 3,600 s, so:

- Metres per second: 60 × 1,609.344 ÷ 3,600 = **{g(ms)} m/s**
- Kilometres per hour: {g(ms)} × 3.6 = **{g(kmh, 7)} km/h** (about {kmh:.2f})
- Knots: {g(ms)} ÷ (1,852 ÷ 3,600) = **{kn:.2f} kn**

At this speed a car covers {ms:.1f} m every second, or {c(m_per_min)} m a minute. On a 100 mile drive, 60 mph takes {t60:.0f} minutes and 70 mph takes {t70:.1f} minutes, so going 10 mph faster saves only {saved:.1f} minutes.

## Reading foreign speed limits

A UK visitor in France sees 130 on motorway signs: that is {130 * KMH / MPH:.1f} mph, a little faster than the UK limit of 70. An American in Canada seeing 100 is limited to {100 * KMH / MPH:.1f} mph. Many dashboards have both scales, but the small inner ring is hard to read at night, so it helps to remember a few pairs: 50 km/h is about 31 mph, 80 km/h about 50 mph and 120 km/h about 75 mph.

## Distance covered while reacting

A driver takes about 1.5 seconds to see a hazard and press the brake. The car travels at full speed during that time:

| Speed | km/h | m/s | Distance in 1.5 s |
|---|---|---|---|
{rows}
At 60 mph the car moves {react60:.1f} m before the brakes even start working.

## Common mistakes

- **Using 1.6 for precise work.** The factor is 1.609344. Using 1.6 makes 70 mph read 112 km/h instead of 112.65, close enough for driving but not for lab or survey data.
- **Mixing up knots and mph.** A knot is a nautical mile per hour (1.852 km/h), about 15% faster than one mph. Wind and boat speeds are usually in knots.
- **Dividing when you should multiply.** mph to km/h multiplies by 1.609; km/h to mph divides. If the km/h figure comes out smaller than the mph figure, the direction is wrong.
- **Forgetting m/s in physics formulas.** Kinetic energy and braking formulas need metres per second. Putting 60 straight into ½mv² overstates energy by more than five times.
''')

# ======================================================================= ML to OZ
FLOZ = 29.5735295625     # mL
UKFLOZ = 28.4130625      # mL
CUP = 236.5882365        # mL
TBSP = 14.78676478125    # mL
ml = 100.0
oz = ml / FLOZ
cups = ml / CUP
tbsp = ml / TBSP
L = ml / 1000
ukoz = ml / UKFLOZ
assert abs(oz - 3.3814) < 1e-4 and abs(cups - 0.422675) < 1e-6 and abs(tbsp - 6.7628) < 1e-4 and abs(ukoz - 3.5195) < 1e-4
# label table: common metric pack sizes in US and UK fl oz
packs = [(5, 'Medicine spoon'), (30, 'Small serum or sample bottle'), (50, 'Travel perfume'), (100, 'Cabin bag limit'),
         (200, 'Shampoo travel size'), (330, 'European can'), (473, 'US pint can'), (1000, 'One litre carton')]
prow = ''.join(f"| {n} | {name} | {n / FLOZ:.2f} | {n / UKFLOZ:.2f} |\n" for n, name in packs)
# baby feed: 150 mL in each
feed = 150
feed_us = feed / FLOZ
feed_uk = feed / UKFLOZ

edit('conversion/ml-to-oz', date=U,
     intro=("A millilitre is one thousandth of a litre, while the fluid ounce on US labels is 29.57 mL and the UK "
            "imperial one is 28.41 mL. This ml to oz calculator converts millilitres to US fluid ounces and also "
            "gives cups, tablespoons and litres.\n\n"
            "Parents measuring baby feeds, shoppers comparing bottle sizes, bartenders and home cooks following "
            "American recipes use it to swap between metric and US volume without guessing."),
     phrase='ml to oz calculator',
     faq_add=[("Is a UK fluid ounce the same as a US fluid ounce?",
               f"No. A UK imperial fluid ounce is 28.41 mL and a US one is 29.57 mL, so 100 mL is {oz:.2f} US fl oz but {ukoz:.2f} UK fl oz. Baby bottles sold in the UK are usually marked in imperial ounces.")],
     body_add=f'''## Worked example: 100 mL

The calculator opens at **100 mL**, the usual cabin bag limit for liquids.

- US fluid ounces: 100 ÷ 29.5735 = **{oz:.4f} fl oz** (labels round to 3.4)
- US cups: 100 ÷ 236.588 = **{cups:.4f} cups**
- Tablespoons: 100 ÷ 14.7868 = **{tbsp:.4f} tbsp**
- Litres: 100 ÷ 1,000 = **{L:g} L**

In UK imperial ounces the same 100 mL is {ukoz:.4f} fl oz, because the imperial ounce is about 4% smaller.

## Where the conversion matters

Baby formula scoops are made for a set volume of water, so a parent reading a recipe in ounces needs the right ounce. A {feed} mL feed is {feed_us:.2f} US fl oz but {feed_uk:.2f} UK fl oz. Cosmetics and supplements sold internationally print both units, and the ounce figure is rounded down so the pack never holds less than stated. Bartenders use 1 oz as 30 mL in practice, which is close enough for a cocktail but 1.4% too large for nutrition labelling.

## Common pack sizes in both ounces

| mL | Typical item | US fl oz | UK fl oz |
|---|---|---|---|
{prow}
## Common mistakes

- **Converting fluid ounces to grams with the same factor.** Fluid ounces are volume. Only water comes close to 29.6 g per fl oz; oil is lighter and syrup heavier. Use the [oz to grams converter](/conversion/oz-to-grams/) for weight.
- **Using a UK bottle with a US recipe.** Over 8 oz the difference is about 9 mL, which matters for baby feeds and baking.
- **Treating a cup as 250 mL.** A US cup is 236.6 mL; the 250 mL metric cup is used in Australia and some recipe books.
- **Trusting the bottle markings at the bottom.** Graduations on cheap bottles can be off by several mL. A measuring jug or syringe is more reliable for small volumes.
''')

# ======================================================================= GAJ to SQ FT
YD2 = 0.83612736          # m2
ACRE = 4046.8564224       # m2
MARLA = 25.2928526        # m2 (site unit)
gaj = 100.0
sqft = gaj * 9
m2 = gaj * YD2
acres = m2 / ACRE
marla = m2 / MARLA
assert sqft == 900 and abs(m2 - 83.612736) < 1e-9 and abs(acres - 0.0206612) < 1e-7 and abs(marla - 3.305785) < 1e-5
# plot dimensions: 100 gaj plot of 30 ft x 30 ft
w_ft, l_ft = 30, 30
assert w_ft * l_ft / 9 == gaj
# common plot dimensions to gaj
dims = [(15, 30), (20, 40), (25, 45), (30, 40), (30, 50), (30, 60), (40, 60), (50, 80)]
drow = ''.join(f"| {a} × {b} ft | {c(a * b)} | {a * b / 9:.1f} | {a * b * 0.09290304:.1f} |\n" for a, b in dims)
# price conversion
price_gaj = 60000
price_sqft = price_gaj / 9
price_m2 = price_gaj / YD2
total = price_gaj * gaj
assert abs(price_sqft - 6666.67) < 0.01

edit('conversion/gaj-to-sq-ft', date=U,
     intro=("Gaj is the everyday name for a square yard in plot sales across Delhi, Uttar Pradesh, Haryana, Punjab and "
            "Rajasthan. This gaj to sq ft calculator multiplies by 9 to give square feet and also shows square metres, "
            "acres and marla.\n\n"
            "Plot buyers, property dealers and builders use it to check a sale deed, compare a price quoted per gaj "
            "with one per sq ft, and work out how much floor area a plot allows."),
     phrase='gaj to sq ft calculator',
     faq_add=[("How many gaj is a 30 x 40 plot?",
               "A 30 ft by 40 ft plot is 1,200 sq ft, and 1,200 ÷ 9 = 133.3 gaj."),
              ("How do I convert a price per gaj to price per sq ft?",
               f"Divide by 9. A rate of ₹60,000 per gaj is ₹{c(price_sqft)} per sq ft, and a 100 gaj plot at that rate costs ₹60,00,000.")],
     body_add=f'''## Worked example: a 100 gaj plot

The calculator opens at **100 gaj**.

- Square feet: 100 × 9 = **{c(sqft)} sq ft**, for example a 30 × 30 ft plot
- Square metres: 100 × 0.836127 = **{g(m2)} m²**
- Acres: {g(m2)} ÷ 4,046.86 = **{acres:.6f} acres**
- Marla (272.25 sq ft site marla): {g(m2)} ÷ 25.2929 = **{marla:.4f} marla**

If the dealer quotes ₹{c(price_gaj)} per gaj, the plot costs ₹60,00,000. The same rate is ₹{c(price_sqft)} per sq ft or ₹{c(price_m2)} per m², which is how to compare it with a flat priced per sq ft of carpet area.

## Plot dimensions to gaj

Most plots are sold by frontage and depth in feet. Multiply them, then divide by 9:

| Plot size | Sq ft | Gaj | m² |
|---|---|---|---|
{drow}
## Using gaj in a property deal

Registry offices and development authorities often record plot area in square metres, while the market talks in gaj, so the deed may show both. Check that the m² figure on the registry matches the gaj figure the dealer quoted: 100 gaj must read 83.61 m². The plot area is not the same as the buildable area. Local bye-laws set ground coverage and floor area ratio, so a 100 gaj plot with a FAR of 2.0 allows about {c(sqft * 2)} sq ft of covered floor area across all storeys.

## Common mistakes

- **Dividing by 9 the wrong way.** sq ft to gaj divides by 9, gaj to sq ft multiplies. A 1,000 sq ft plot is 111 gaj, not 9,000.
- **Mixing gaj with square metres.** One gaj is 0.836 m², so a plot of 100 m² is 119.6 gaj, not 100.
- **Using the wrong marla.** The revenue marla in Punjab is 272.25 sq ft, but some urban colonies and authorities use a 225 sq ft marla. Check which one the document uses.
- **Measuring to the boundary wall centre.** Plot area is measured to the legal boundary line. A thick shared wall can make the usable area smaller than the deed area.
''')

# ======================================================================= FEET to METERS
FT = 0.3048
f = 6.0
m = f * FT
cm = m * 100
inch = f * 12
assert abs(m - 1.8288) < 1e-12 and abs(cm - 182.88) < 1e-9 and inch == 72
# room: 12 ft x 14 ft room, ceiling 9 ft
rw, rl, rh = 12, 14, 9
rw_m, rl_m, rh_m = rw * FT, rl * FT, rh * FT
area_ft2 = rw * rl
area_m2 = rw_m * rl_m
assert abs(area_m2 - 15.6077) < 1e-4
wrong_area = area_ft2 * FT   # mistake: linear factor on area
# lumber and pipe nominal lengths
lens = [(8, 'Standard stud or drywall sheet length'), (10, 'Pipe and conduit stick'), (12, 'Long joist or board'),
        (16, 'Long timber or skirting'), (20, 'Steel rebar or pipe length'), (40, 'Shipping container length')]
lrow = ''.join(f"| {ft} ft | {name} | {ft * FT:.3f} m |\n" for ft, name in lens)

edit('conversion/feet-to-meters', date=U,
     intro=("A foot is defined as exactly 0.3048 metres, so the conversion is a single multiplication. This feet to "
            "meters calculator converts feet to metres, centimetres and inches and works in reverse for any field you type in.\n\n"
            "People use it for heights on forms and medical records, room sizes on floor plans, ceiling and door "
            "heights, pilots' altitudes and lumber lengths when a drawing in one system meets a tape in the other."),
     phrase='feet to meters calculator',
     faq_add=[("How do I convert a room size in feet to square metres?",
               f"Convert each side to metres first, then multiply. A 12 × 14 ft room is {rw_m:.4f} × {rl_m:.4f} m = {area_m2:.2f} m². Alternatively divide the square feet by 10.764.")],
     body_add=f'''## Worked example: 6 feet

The calculator opens at **6 ft**. Since 1 ft = 0.3048 m exactly:

- Metres: 6 × 0.3048 = **{g(m)} m**
- Centimetres: {g(m)} × 100 = **{g(cm)} cm**
- Inches: 6 × 12 = **{inch:.0f} in**

A 6 ft tall person is therefore about 183 cm, the figure a passport or visa form wants.

## Converting a room from a floor plan

An older plan shows a bedroom of {rw} × {rl} ft with a {rh} ft ceiling. Each side converts separately: {rw} ft = {rw_m:.3f} m, {rl} ft = {rl_m:.3f} m and the ceiling is {rh_m:.3f} m. The floor area is {rw_m:.3f} × {rl_m:.3f} = **{area_m2:.2f} m²** ({area_ft2} sq ft). Paint, flooring and tiles sold by the square metre should be ordered from that area, plus a waste allowance.

## Common lengths on site

| Length | Typical use | Metres |
|---|---|---|
{lrow}
Timber sold as "8 foot" is often cut slightly long, so measure it before relying on the nominal figure.

## Common mistakes

- **Using 0.3048 on an area.** Square feet need 0.3048² = 0.0929. Multiplying {area_ft2} sq ft by 0.3048 gives {wrong_area:.1f}, a meaningless number, instead of {area_m2:.2f} m².
- **Typing 5.10 for 5 ft 10 in.** Decimal feet are not feet and inches. 5 ft 10 in is 5.833 ft or 70 in; 5.10 ft is only 5 ft 1.2 in.
- **Rounding 0.3048 to 0.3.** That is 1.6% short, which over a 100 ft run is 1.6 ft (almost 0.5 m).
- **Confusing the US survey foot.** Some older US land surveys used 1200/3937 m, 2 parts per million longer. It only matters on long survey distances, not for heights or rooms.
''')

# ======================================================================= PSI to BAR
PSI = 6894.757293168   # Pa
p = 32.0
bar = p * PSI / 1e5
kpa = p * PSI / 1e3
assert abs(bar - 2.20632) < 1e-5 and abs(kpa - 220.632) < 1e-3
atm_psi = 101325 / PSI
abs_bar = bar + 1.01325
# tyre temperature effect: cold 32 psi at 15 C, hot at 45 C (constant volume, absolute pressure)
T1, T2 = 15 + 273.15, 45 + 273.15
pa1 = p + atm_psi
pa2 = pa1 * T2 / T1
hot_g = pa2 - atm_psi
assert abs(hot_g - 36.86) < 0.05
# equipment table
equip = [('Bicycle road tyre', 90), ('Car tyre', 32), ('SUV or light truck tyre', 40), ('Home water supply', 50),
         ('Pressure washer (domestic)', 1800), ('Workshop air compressor', 120), ('Scuba tank (full)', 3000),
         ('Hydraulic excavator circuit', 5000)]
erow = ''.join(f"| {name} | {c(v)} psi | {v * PSI / 1e5:,.2f} bar | {v * PSI / 1e6:,.3f} MPa |\n" for name, v in equip)

edit('conversion/psi-to-bar', date=U,
     intro=("Psi is pounds-force per square inch, the pressure unit of US gauges and tyre labels, while bar is used on "
            "European and Indian equipment. This psi to bar calculator converts psi to bar and kilopascals, using "
            "1 psi = 0.0689476 bar.\n\n"
            "Drivers checking tyres, mechanics setting compressor cut-outs and engineers reading hydraulic or "
            "pneumatic datasheets use it when a gauge and a manual disagree on units."),
     phrase='psi to bar calculator',
     faq_add=[("Why does tyre pressure rise after driving?",
               f"The air heats up at nearly constant volume, so absolute pressure rises with absolute temperature. A tyre set to 32 psi at 15 °C reads about {hot_g:.1f} psi at 45 °C. Always set pressure cold and never let air out of hot tyres to reach the cold figure.")],
     body_add=f'''## Worked example: 32 psi

The calculator opens at **32 psi**, a common car tyre setting. With 1 psi = 6,894.757 Pa:

- Bar: 32 × 6,894.757 ÷ 100,000 = **{bar:.5f} bar** (about 2.2 bar)
- Kilopascals: 32 × 6.894757 = **{kpa:.3f} kPa**

Tyre gauges read gauge pressure. The absolute pressure inside the tyre is {bar:.3f} + 1.013 = {abs_bar:.2f} bar(a). That absolute figure is the one to use in gas law calculations: after a drive that warms the air from 15 °C to 45 °C, the gauge rises to about {hot_g:.1f} psi.

## Typical pressures in psi, bar and MPa

| Equipment | psi | bar | MPa |
|---|---|---|---|
{erow}
## Using the conversion in practice

Compressors made for Europe and India show cut-in and cut-out pressures in bar, for example 6 and 8 bar, while air tools from US makers are rated at 90 psi ({90 * PSI / 1e5:.2f} bar). Hydraulic datasheets often use MPa, where 1 MPa = 10 bar = 145 psi. When setting a relief valve or a pressure switch, convert the rating once, write the converted value on the equipment, and check whether the gauge on that line reads bar(g) or bar(a).

## Common mistakes

- **Mixing gauge and absolute pressure.** Adding or forgetting 14.7 psi (1.013 bar) is the most common error. Gauges read psig or bar(g); gas laws need absolute values.
- **Treating 1 bar as 1 atmosphere.** 1 atm is 1.01325 bar. The 1.3% gap is small but adds up in vacuum and calibration work.
- **Using 14.5 for exact work.** The precise factor is 14.5038 psi per bar. At 200 bar the rounding error is about 0.8 psi.
- **Inflating tyres to the sidewall number.** The sidewall shows the maximum pressure, not the recommended one. Use the placard in the door frame.
- **Ignoring kPa on tyre machines.** Many Asian and European inflators display kPa. 220 kPa is 2.2 bar or 31.9 psi, not 220 psi.
''')

print('done')
