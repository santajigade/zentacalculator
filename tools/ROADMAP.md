# Zenta Calculator — calculator backlog

Daily target: ~20 new calculators, focus on **Engineering, Electrical, Electronics, Physics, Chemistry, Math, Statistics**.
Pick the next unchecked items top-down (mix 2–3 categories per batch). Tick `[x]` when published.
Subcategory = the `groups` entry in `src/data/catseo.ts` the calculator should be added to.
(ib) = a matching instrumentationblog.in article probably exists — check `tools/gen/ib_slugs.txt`.

## Engineering — Instrumentation & signals
- [x] RTD lead wire error (2/3/4-wire) (ib)
- [x] Thermocouple mV ↔ °C (Type K, J, T, NIST polynomials) (ib) (Type K done: thermocouple-mv-to-temperature-calculator; J and T still open)
- [ ] Pt1000 / Ni1000 / Cu10 resistance tables
- [x] HART loop minimum resistance check (ib) (exists: loop-resistance)
- [x] Transmitter re-ranging / turndown accuracy
- [x] Calibration error & as-found / as-left tolerance (ib)
- [x] 5-point calibration table generator (ib)
- [x] Analog input raw counts ↔ engineering units (PLC) (ib)
- [x] Square-root low-flow cutoff
- [x] Signal converter: 0–10 V ↔ 4–20 mA ↔ 1–5 V
- [x] PID tuning: Ziegler–Nichols (ib)
- [x] PID tuning: Cohen–Coon / IMC lambda (ib)
- [x] First-order process time constant & dead time
- [x] Sensor response time (63.2%, T90)
- [x] Thermowell wake frequency (ASME PTC 19.3 TW simplified) (ib)

## Engineering — Flow
- [ ] Orifice plate bore sizing (β from flow & DP) (ib)
- [x] Flow nozzle flow
- [ ] V-cone flow (ib)
- [x] Rotameter density correction (ib)
- [x] Magmeter velocity & minimum conductivity (magnetic-flow-meter-sizing-calculator)
- [x] Ultrasonic transit-time flow (ib)
- [x] Vortex shedding frequency (Strouhal)
- [x] Gas flow through orifice (expansibility factor) (orifice-expansibility-factor-calculator)
- [ ] Steam flow (saturated steam density table)
- [x] SCFM ↔ ACFM ↔ Nm³/h (exists: engineering/gas-flow-correction)
- [x] MMSCFD natural gas converter (ib)
- [x] Open channel: Parshall flume (parshall-flume-calculator)
- [x] Manning equation (open channel)
- [x] Hazen–Williams head loss
- [x] Minor losses (K factors, fittings)
- [x] Equivalent pipe length
- [x] Pipe size for target velocity (exists: engineering/pipe-flow-velocity)
- [x] Flow through restriction orifice
- [x] Gas line sizing (velocity limit)

## Engineering — Pressure, level & tanks
- [x] Manometer (U-tube, inclined) (ib)
- [x] Absolute ↔ gauge ↔ vacuum pressure (ib)
- [x] Bubbler (purge) level (ib)
- [x] Interface level by DP (ib)
- [x] Capacitance level probe (capacitance-level-probe-calculator)
- [x] Radar level: dielectric constant & reflection
- [x] Spherical tank volume (ib)
- [x] Horizontal tank with dished/hemispherical heads
- [x] Cone-bottom tank volume
- [x] Tank fill / drain time
- [x] Pressure vessel wall thickness (ASME, simplified)
- [x] Pipe wall thickness (Barlow)
- [x] Hydrostatic test pressure (ib)
- [x] Pressure gauge range selection (ib)
- [x] Bourdon gauge accuracy class error (ib) (pressure-gauge-accuracy-calculator)

## Engineering — Valves, pumps & compressors
- [x] Control valve sizing for gas (Cg / Cv)
- [ ] Control valve sizing for steam
- [x] Valve authority
- [x] Cavitation index (σ) / choked flow
- [ ] Actuator thrust / torque sizing (ib)
- [x] Pump NPSH available (ib)
- [x] Pump affinity laws
- [x] Pump head from pressure
- [x] System curve & duty point
- [x] Compressor power (isentropic)
- [x] Air compressor receiver size
- [x] Compressed air leak cost
- [x] Fan affinity laws & fan power
- [x] Safety relief valve sizing (API 520 liquid, simplified)

## Engineering — Heat transfer & HVAC
- [x] LMTD heat exchanger
- [x] Heat exchanger area (Q = U·A·LMTD) (ib)
- [x] Steam consumption for heating
- [x] Pipe heat loss (insulated)
- [x] Insulation thickness (exists: engineering/pipe-heat-loss)
- [x] Convection heat transfer (Q = hAΔT)
- [x] Radiation heat transfer (Stefan–Boltzmann)
- [x] Cooling tower range/approach & evaporation
- [x] Chiller tonnage (TR) from flow & ΔT
- [x] Air conditioner BTU / room size
- [x] Duct size (equal friction)
- [x] CFM air changes per hour — air-changes-per-hour
- [x] Psychrometric: dew point from RH (ib)
- [x] Relative humidity ↔ absolute humidity (exists: engineering/dew-point)
- [x] Heater kW for tank heating

## Engineering — Mechanical design
- [x] Bolt torque (T = K·D·F)
- [x] Shaft diameter for torque
- [x] Beam deflection (simply supported, cantilever)
- [x] Bending stress (M/Z)
- [x] Moment of inertia (rectangle, circle, I-beam) — area-moment-of-inertia (rectangle, circle, tube; I-beam not yet)
- [x] Spring rate (helical compression)
- [x] Gear ratio & speed
- [x] Chain / sprocket speed & length — chain-length
- [x] Belt tension
- [x] Bearing L10 life
- [x] Press fit interference
- [x] Factor of safety
- [x] Young's modulus / stress-strain
- [x] Weld size (fillet throat)
- [x] Conveyor belt speed & capacity

## Engineering — Process & chemical
- [x] Mass balance (mixing two streams)
- [x] Residence time
- [x] Reactor space time / conversion
- [x] Boiler efficiency (direct method)
- [x] Steam table lookup (saturated) (saturation pressure and boiling point: chemistry/water-vapor-pressure-calculator)
- [x] Specific gravity ↔ density ↔ °Brix / °Baumé
- [x] Viscosity converter (cP, cSt, SSU) (ssu-to-cst-converter; cP to cSt exists: engineering/kinematic-viscosity)
- [x] Kinematic ↔ dynamic viscosity
- [x] Combustion air requirement
- [x] Flue gas O₂ to excess air
- [x] Heating value converter (GCV/NCV)
- [x] Gas density (ideal + Z) — gas-density (chemistry)
- [x] Molar flow ↔ mass flow ↔ volume flow

## Engineering — Safety & reliability
- [ ] Risk graph / LOPA (simplified) (ib)
- [x] 1oo2 / 2oo3 PFDavg (ib)
- [x] Safe failure fraction (SFF) (ib)
- [x] Proof test coverage effect
- [x] MTTF ↔ FIT ↔ failure rate converter (FIT table in availability-mtbf; life-test FIT: acceleration-factor)
- [x] Weibull reliability
- [x] Hazardous area: temperature class check (ib)
- [x] IS loop entity parameters (Uo/Io/Co/Lo) check (intrinsic-safety-entity-parameter-calculator)

## Electrical
- [ ] Cable size for load current (with derating) (ib)
- [x] Neutral sizing with harmonics (ib)
- [x] MCCB / breaker selection (ib) (breaker-size-calculator, NEC 125% rule)
- [x] Fuse I²t / let-through
- [x] Motor starting voltage dip (ib)
- [x] Soft starter current (ib)
- [x] Capacitor bank current & kVAr ↔ µF
- [x] Busbar size (current density)
- [x] Arc flash incident energy (simplified) (ib)
- [x] Battery bank sizing (Ah for backup)
- [ ] Substation battery sizing (IEEE 485 simplified) (ib)
- [x] Solar string sizing (Voc, Vmp vs inverter)
- [x] Solar inverter sizing
- [x] Energy consumption kWh (plant) (ib) (exists: everyday-life/electricity-cost)
- [x] Maximum demand & load factor
- [ ] Electricity bill with demand charges (India HT tariff)
- [x] Lighting: lumens & lux (room) 
- [x] Number of light fixtures (lumen method)
- [x] Single-phase transformer current (exists: transformer-current)
- [x] Autotransformer power
- [x] Generator frequency & poles
- [x] Synchronous generator power angle
- [x] Transmission line: Ferranti effect (ib)
- [x] Skin depth (ib)
- [x] Insulation resistance / PI (ib)
- [x] Motor winding resistance unbalance (ib)
- [x] Watt-hour meter constant (imp/kWh)
- [x] Lightning protection: rolling sphere radius
- [x] Voltage drop for DC (solar/battery) (exists: cable-voltage-drop)

## Electronics
- [x] Op-amp: summing, differential, integrator (ib)
- [x] Sallen–Key low-pass filter (ib)
- [x] LC filter / pi filter
- [x] RC snubber (ib)
- [x] Linear regulator power (LM317 resistors)
- [x] LM317 output voltage resistor calculator
- [x] Buck-boost / SEPIC (ib) (buck-boost-converter; SEPIC covered in notes)
- [x] Flyback transformer turns ratio (ib)
- [x] Inductor design (turns for AL value)
- [x] Air-core coil inductance (Wheeler)
- [x] Ohm's law for AC (power, apparent, reactive) (exists: electrical/kva-to-kw)
- [x] Decoupling capacitor selection (ib)
- [x] Crystal load capacitance
- [x] RC oscillator / phase-shift oscillator frequency (ib)
- [x] Schmitt trigger thresholds
- [x] Comparator hysteresis resistors (exists: schmitt-trigger)
- [x] Photodiode transimpedance amplifier (ib)
- [x] Thermocouple amplifier gain
- [x] Battery internal resistance & runtime (Peukert) (peukerts-law)
- [x] Antenna length (λ/2, λ/4 dipole)
- [x] Free-space path loss
- [x] Microstrip impedance (ib)
- [x] Skin effect in PCB / wire (ib)
- [ ] Binary / hex / decimal / BCD converter (ib)
- [ ] Gray code converter (ib)
- [x] Logic level / pull-up resistor (I2C)
- [x] UART baud rate error
- [x] RS-485 cable length & termination (ib) (built as rs485-bias-resistor-calculator: failsafe bias and termination)
- [x] Hall-effect current sensor scaling (ib)
- [x] Shunt resistor current measurement (ib)

## Physics
- [x] Impulse & momentum change
- [x] Elastic / inelastic collision
- [x] Friction force & coefficient
- [x] Inclined plane
- [x] Angular velocity ↔ rpm
- [x] Rotational kinetic energy & moment of inertia
- [x] Simple harmonic motion
- [x] Spring-mass frequency
- [x] Stress, strain & Young's modulus
- [x] Bernoulli equation (ib)
- [x] Stokes' law / terminal velocity
- [x] Drag force
- [x] Lift force
- [x] Thermal expansion of liquids (volumetric)
- [x] Latent heat
- [x] Newton's law of cooling
- [x] Stefan–Boltzmann radiation
- [x] Wien's law
- [x] Photon energy (E = hf)
- [x] de Broglie wavelength
- [x] E = mc²
- [x] Radioactive activity (Bq, Ci)
- [x] Magnetic field of a wire / solenoid
- [x] Lorentz force
- [x] Faraday's law (EMF) (ib)
- [x] Capacitance of parallel plates (ib)
- [x] Electric field & potential
- [x] Speed of sound in gases
- [x] Standing waves / string frequency
- [x] Beat frequency
- [x] Inverse square law (light, sound, radiation)
- [x] Lens power & magnification (mirror) — covered by thin-lens
- [x] Relativistic time dilation
- [x] Specific heat mixture (final temperature)
- [x] Carnot efficiency

## Chemistry
- [x] Mass ↔ moles ↔ volume (STP) (exists: chemistry/moles)
- [x] Molar mass from formula
- [x] Empirical formula
- [x] Limiting reagent
- [x] Theoretical yield
- [x] Normality
- [x] Solution preparation from solid (mass needed)
- [x] Stock dilution series (exists: biology/serial-dilution)
- [x] pOH / [H+] / [OH−]
- [x] Ka ↔ pKa, Kb ↔ pKb
- [x] pH of weak acid / weak base
- [x] Equilibrium constant (Kc, Kp)
- [x] Reaction rate & order
- [x] Activation energy from two rates
- [x] Enthalpy of reaction (Hess)
- [x] Heat of combustion / calorimetry (bomb)
- [x] Faraday electrolysis (mass deposited)
- [x] Cell potential (E°cell)
- [x] Raoult's law (vapour pressure)
- [x] Henry's law (gas solubility)
- [x] Van der Waals equation
- [x] Gay-Lussac's law
- [x] Avogadro's law
- [x] Water hardness (ppm CaCO₃)
- [x] TDS ↔ conductivity (ib)
- [x] Dissolved oxygen saturation
- [x] Conductivity cell constant (ib)
- [x] ORP / chlorine dose (water treatment) (chlorine dose built; ORP not)

## Math
- [x] Linear equation solver / two equations
- [x] System of 3 equations
- [x] Cubic equation
- [ ] Polynomial roots
- [x] Matrix determinant / inverse (2×2, 3×3)
- [x] Vector magnitude, dot & cross product
- [x] Distance & midpoint
- [x] Equation of a line (two points) (exists: slope)
- [x] Circle equation from points
- [x] Angle converter (deg, rad, grad)
- [x] Law of sines
- [x] Triangle solver (SSS, SAS, ASA) — SSS: sss-triangle; SAS exists: law-of-cosines; ASA exists: law-of-sines
- [x] Hexagon / octagon (exists: math/polygon)
- [x] Prism / pyramid / frustum volume
- [x] Torus / capsule / hemisphere (torus done)
- [x] Surface area of shapes (exists: math/sphere, math/cone, math/cylinder-volume, math/box-volume)
- [x] Arithmetic sequence
- [x] Geometric sequence & series
- [ ] Prime factorization
- [ ] Prime number checker
- [x] LCM of many numbers
- [x] Fraction calculator (+ − × ÷) — fraction-calculator
- [x] Mixed number ↔ improper fraction
- [x] Decimal to fraction (decimal-to-fraction-calculator)
- [x] Scientific notation
- [x] Significant figures
- [x] Rounding (in significant-figures)
- [x] Modulo
- [ ] Roman numerals
- [x] Derivative (power rule, numeric)
- [ ] Definite integral (numeric)
- [ ] Limits / series sums
- [x] Interpolation (linear) (very useful for engineers)
- [x] Unit circle / trig values
- [x] Inverse trig
- [x] Complex numbers (polar ↔ rectangular)
- [x] Log base converter / antilog (exists: math/logarithm)
- [x] Exponential growth & decay (exists: biology/exponential-population-growth)
- [x] Percentage increase/decrease of a value (exists: percentage-change)
- [x] Ratio to percentage (ratio-to-percentage-calculator)

## Statistics
- [x] t-test (one sample, two sample)
- [x] Chi-square test (2x2 test of independence)
- [x] Linear regression (least squares)
- [x] Correlation coefficient
- [x] Variance (exists: standard-deviation)
- [x] Mean absolute deviation
- [x] Percentile / percentile rank (percentile-calculator)
- [x] Outlier (IQR / Grubbs) (exists: quartiles)
- [x] Expected value
- [x] Bayes' theorem
- [x] Birthday paradox
- [x] Lottery odds (exists: combinations)
- [x] Exponential distribution
- [x] Uniform distribution
- [x] Hypergeometric distribution
- [x] Geometric distribution
- [x] P-value from z / t
- [x] Moving average
- [x] Process capability (Cp, Cpk)
- [x] Control chart limits (X-bar, R)
- [x] Six sigma DPMO / sigma level
- [x] Measurement uncertainty (RSS combination)

## Added 2027-01-01 (not yet on the site)
- [ ] AWG wire gauge to mm² and resistance per length
- [ ] Cable pulling tension and sidewall pressure
- [ ] Op amp slew rate and full power bandwidth
- [ ] RLC circuit Q factor and bandwidth
- [ ] Rectifier filter capacitor ripple voltage
- [ ] Power supply hold-up time capacitor
- [ ] Cantilever beam natural frequency
- [ ] Euler column buckling load
- [ ] Shaft torsion shear stress and angle of twist
- [ ] Thermocouple cold junction compensation
- [ ] Orifice plate permanent pressure loss
- [ ] Pipe wall thickness (ASME B31.3 internal pressure)
- [ ] Mass moment of inertia (common solids)
- [ ] Lensmaker's equation
- [ ] Heat index
- [ ] Rydberg equation (hydrogen spectral lines)
- [ ] One way ANOVA
- [ ] Paired t test
- [ ] Spearman rank correlation
- [ ] Parabola vertex, focus and directrix
