# How to read and reproduce the model

## 1 · Thermodynamic state

The system boundary is **1 kg of pure water**. Use Pa, m³/kg, J/kg and K internally. Output pressures are gauge unless marked absolute. The environment reference is p₀ = 101,325 Pa. For gauge load p solve Pm(T) = p+p₀ by Brent inversion of [IAPWS R14-08](https://iapws.org/public/documents/MdUFK/MeltSub2011.pdf). Use [IAPWS ice Ih](https://iapws.org/technical-guidance/release/Ice-2009) and [cold liquid water](https://iapws.org/technical-guidance/release/Supercooled) for the two endpoints. The public simulation restricts load to 100 MPa, the design grid stops at 50 MPa. No high-pressure solid phases.

The pinned iapws package's internal supercooled helper supplies density and entropy. We avoid its derived h and u because its Gibbs expression appears nondimensional and its internal-energy expression appears inconsistent with u = h − Pv in SI. Instead take ice enthalpy and apply Gibbs equality, hℓ = hᵢ + T(sℓ−sᵢ). The resulting latent heat is 333.43 kJ/kg at atmospheric pressure. An independent numerical derivative of the melting curve agrees with the Clapeyron slope within 0.1% at the four checked pressures up to 50 MPa. Small inconsistencies between fits remain.

Let v₀ be the ambient-pressure liquid volume at melting, Δv₀ = vᵢ₀ − v₀ = 90.686 mL/kg and x the fraction of that free stroke. Actual v = v₀ + xΔv₀. Ice mass fraction f = (v − vℓ)/(vᵢ − vℓ). Enthalpy and entropy are phase mass averages. At constant v₀, about 10.08% has frozen before a 20 MPa piston moves. At 36 MPa this rises to 16.89%. Equilibrium falls from approximately 0 °C to −1.55 and −2.87 °C respectively.

Tabulate T, fraction, deficit D = h₀ − (u+p₀v) = h₀−h+pv and entropy relative to initial liquid on 65 pressure nodes. Interpolate in p, with exact linear dependence on x at each node. Start from the atmospheric melting point and x = 0. Above melting, approximate cp = 4,218 J/kg/K and neglect sensible volume change. An empirical 1 K air-temperature gate inhibits first nucleation at zero pressure and zero stroke. It represents an onset delay, with no stochastic nucleation or supercooled enthalpy trajectory. It exerts no continuing penalty after ice forms.

## 2 · Mechanical path and time

When cooling at fixed displacement, pressure rises to the applied load. Further freezing moves the boundary along that load curve. On reversal a one-way coupling holds displacement while pressure drops. At zero gauge pressure the return proceeds as melting continues. A new cold spell can interrupt the return. At the selected ice cutoff we assume perfect thermal disconnection from any further cold until heat can enter. This optimistic condition avoids treating a fully blocked solid as an engine. It is a strong assumption for unattended hardware. A real unregulated vessel could develop additional stress. There is no apparatus design here.

Define cap as x at the selected maximum ice fraction and load, r = x/cap, and p = pmax g(r). Work on any outward segment is

**W = pmax Δv₀ cap [G(r₂) − G(r₁)]**, with G the integral of g.

| Drive | g(r) | G(r) | Outward drag MPa | Transmission | Generator | Reset MPa | Idle μW | Event J |
|---|---|---|---:|---:|---:|---:|---:|---:|
| Gear | 1 | r | 0.32 | .78 | .44 | .12 | 120 | 1.2 |
| Gas accumulator | .4/(1−.6r) | −(.4/.6) ln(1−.6r) | .22 | .72 | .74 | .10 | 220 | 2 |
| Spring | .2+.8r | .2r+.4r² | .24 | .80 | .67 | .14 | 90 | 1 |
| Four modules | 1 | r | .40 | .71 | .60 | .13 | 190 | 2.4 |

All drive losses are **assumptions**, not measurements. The gas profile idealises isothermal storage with a pressure ratio of 2.5 in gauge coordinates. Transfer efficiency includes storage and release. Unlike the historical gas calculation, no additional work is credited for reheating the gas. Each branch presumes a way to decouple, extract and restore the preload without recovering that preload twice. The return stroke yields zero gauge work. An external reset penalty covers return drag at 65% efficiency, plus an event overhead proportional to returned stroke equivalents. Actual per-start overhead could be larger for short motions. The four identical cells share one control system and see the same weather. Their effective length shrinks by 4^(1/3), lifting area per kg. There is no simulated phase staggering.

Heat leaving on a substep equals ΔD − W. Heat flux follows UA(T−Tb) to the boundary at Tb. With thermal length L and area A = v₀/L, use

**UA = 0.84 A / (1/h + 0.001 + Rlayer)**.

Rlayer is Lf/2.2 on cooling, L(1−f)/0.56 on warming and L/(3 × 0.56) for sensible liquid. Conductivities are rounded near-freezing approximations in W/(m K). The film is 8 W/(m² K) in air and 100 for streams, times 1.75 for enhanced exchange. The 0.001 m² K/W series resistance and 84% effective contact derate the heat transfer rate. These are effective loss assumptions. No fabricated electricity charge for ambient heat. The model omits wall thermal inertia, frost insulation history, thermal bridging around an isolated cell, nonuniform stress, convection inside liquid, salts, gas pockets, creep, jamming and leak dynamics. In particular, lower contact is a sensitivity, not a quantified model of every parasitic heat path.

Hourly sources are held constant. Within an hour the integrator detects boundary changes and takes steps up to 1/16 of the pressure or motion range. For each step integrate a linear local T versus exchanged heat relation with constant midpoint UA analytically. Partial steps interpolate the state coordinate and re-evaluate D and the exact work integral. Substep means give the reported mechanical peak. A 64-segment refinement changes the Luleå leader by −0.00117 Wh/year. Timing under weather is a reduced-order estimate.

Audit first law by Qin − Qout + Dend − W = 0, including any unfinished stroke. Check ΔSwater + Σ(Qout−Qin)/Tb ≥ 0. Totals across the design grid have residuals below 0.00015 J per record, with positive entropy generation in all five scenarios. The heat ledger uses the state change, so this checks bookkeeping. Stronger tests separately compare numeric quadrature, Clapeyron, heat-rate limits and the Carnot inequality W ≤ Qin(1−Tc/Th) on closed cycles. A passing test cannot establish hardware performance.

## 3 · Electrical and decision boundaries

Over the record subtract any unreturned prefix of the work curve. Let Vret be total volume returned and n = Vret/(cap Δv₀). Multiply remaining work less outward drag × Vret by the two efficiencies. Subtract reset drag × Vret/0.65, n times event energy, continuous electronics and any incremental pumping. Keep negative values. Convert J to Wh by dividing by 3,600 and annualise over actual calendar years. Full resets count returns to zero after any travel. One short reset is not a full stroke. The H₂O mass denominator excludes all hardware.

The grid is four drives × 12 pressures (2–50 MPa) × six thermal lengths (4–28 mm) × four cutoffs (30, 50, 70 and 90%) × two exchange options. These are conceptual variables. Results include the fixed 20 MPa geared case, unconstrained maximum, and highest net within all three following **illustrative** limits.

- Pressure at most 40 MPa. This is a class filter only. It establishes no permissible stresses or certified safety margin.
- Cost proxy up to 350 hypothetical USD. Model cost = drive allowance (90/175/115/210 in table order) + A(180 + 145 if enhanced, else 180 total) + 55(pmax/20 MPa)^1.6. Add 110A for solar, or 70 for streams. No quotes, financing, replacements, site labour or storage costs included.
- Wear proxy up to 250 per year. Sum each positive pressure increment divided by design peak, annualise and multiply by (pmax/20 MPa)². Counts partial pressure reversals. This deliberately penalises repeated high pressure, but is not a stress-life relation, strength analysis or fatigue forecast.

The non-dominated positive set in pareto.csv uses higher annual net, lower cost and lower wear. A negative winner is the least costly energy deficit among forced operating designs. Switching off yields zero. constraints.csv shows how the limits change selection.

## 4 · Climate experiments and control

- **Luleå and Stockholm** use the [tracked hourly weather](../data/README.md). Continuous 2021–25 runs establish annual means. Single-year sensitivity runs restart from liquid each January. They omit any year-end unreturned work, so do not average them to reconstruct the continuous result.
- **Solar** adds an equivalent surface temperature rise 225 max(0,sin solar altitude)/14 in K to Luleå air. Simplified declination, longitude time shift and hourly UTC, assumed 450 W/m² normal beam and 50% useful absorption on equal projected area. No observed irradiance, cloud, snow or albedo. Enhanced film 14 gives the full potential absorbed input before contact and layer losses. Standard film gets less.
- **Diurnal** repeats a −6 to +6 °C sine every day for 365 days. **Waste** alternates −12 and +15 °C every six hours, 730 cold periods. Cold itself costs nothing here. Pump work is total absolute heat exchanged times 10 kPa divided by (4 MJ/m³/K × 4 K × .45). These assumptions are neither measured plant conditions nor a zero-cost connection.
- **Automatic shroud** uses that same Luleå 36 MPa leader for all comparisons, without reoptimising the extra capital. The open reference already has the ideal cutoff. An hourly controller with no forecast can restrict UA to 10% when a reset cell would warm, or also suppress reversals until cutoff and then resist renewed cooling until reset. Alternatives pass 2% or 40%. A third mode admits synthetic solar gain only after displacement when the estimated collector temperature exceeds the atmospheric melting point by 1 K. Otherwise it shades reset liquid or exposes the cell to air. Each mode change counts as one move. Ideal, low (5 μW + 0.2 J/move) and costly (50 μW + 1 J/move) debits are separate from ordinary drive costs. The decisive comparison is with the same collector left fixed, in solar_check.csv. Its incremental break-even J/move assumes zero extra idle draw. Negative values mean no positive allowance. The shroud's actual mass, icing, aperture and actuator are unknown.

## 5 · Search, comparison and limits

A Gaussian-process surrogate replays the Luleå 2021–23 table by revealing only queried outputs. Drive is one-hot encoded. A squared exponential kernel on scaled parameters, diagonal regularisation .003 and a mean-plus-1.5-standard-deviations rule guide 24 picks after 16 random initial observations. Compare with 40 random choices without replacement including the same 16 starts. Both see the same cost and pressure eligibility. Final choice must pass wear screening. Seeds 3120–3127 are explicit. The algorithm models output, not wear. The complete grid is the oracle for scoring. This is a search-efficiency experiment, not a claim of actual saved compute. The first seed is the fixed holdout demonstration on 2024–25. Holdout uses a new liquid start. No hardware training data.

For the separate geared flywheel example, take 78% of work after dry friction before electrical conversion. During hourly bins solve dE/dt = shaft input − constant loss − λE with λ in inverse hours, flooring at rest and using consistent hour units. Use E = ½Iω², no minimum speed, rating, generator cut-in or safety model. The final partial hour is binned as a whole hour. The alternative pre-store assumes 80% transfer after lossless waiting and an ideal immediate wheel discharge. [Sandia's handbook, flywheel section](https://www.sandia.gov/ess-ssl/wp-content/uploads/2020/06/2016-ESHB-FINAL.pdf#page=100) discusses storage duration and self-discharge. No commercial loss curve is scaled to this concept.

For the wax illustration alone assume Δv = +120 mL/kg on melting, L = 200 kJ/kg, melting near 10 °C. First-order Clapeyron shifts melting by TΔvΔp/L. Integrate a constant 20 MPa load over the phase fraction with zero gauge reset. The estimate ignores compliance and incomplete transitions. PV comparison applies 70% delivery to the same synthetic incident irradiation and uses 18% nominal area efficiency. These are opportunity-cost comparisons, not production data.
