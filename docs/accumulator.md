# Could the cells share one hydraulic accumulator?

[Model](../accumulator.py) · [Checks](../tests/test_accumulator.py) · [264 comparisons](../results/accumulator.csv) · [Full releases](../results/accumulator_events.csv) · [48 pump cases](../results/accumulator_duty.csv) · [Overlap example](../results/accumulator_window.csv)

**The shared store can collect useful work in the simulation.** On the same 24 cells, hydraulics delivered 26% more mechanical work than the film's 1 mm ratchet with both stores holding perfectly. Yet there was only one additional complete 100 L fill in a separate two-year pump replay. A finer ratchet matched that count. We cannot establish a practical winner without component loss and cost data.

## What we compared

Paul asked whether each cell could feed a common oil line as it froze, then thaw independently. We gave both designs the same hourly stroke record and the same useful storage capacity of 6,864.655 J, equivalent to the ten-tonne weight at 70 mm. A return stroke refills from a separate ambient-pressure reservoir. It never draws back the stored work.

- The [water model](model.md) tracks each kilogram separately, with a 9 mm model heat path, one-degree start threshold, 90% ice cutoff and 20 MPa gauge resistance when moving out. It computes the pressure-dependent ice fraction, melting point and heat transfer. It checks the first law and reservoir entropy on every trajectory. The 20 MPa load means no displacement until the water can push against that pressure. Perfect thermal isolation at cutoff is optimistic.
- For the main bank we cross six air-side heat transfer factors from 0.6 to 1.4 with four local air response times of 0, 1, 3 and 6 hours. Each nonzero response filters the same [hourly weather](../data/README.md) causally, with weight exp(−1/τ) on the previous local temperature. This is a **hypothetical exposure spread**. The station observed one temperature per hour. All 24 cells share the same seasons. A 96-cell case repeats these 24 exposures four times with no extra shading or interference.
- **Ratchet** · Each cell has its own one-way input to a shared work store. The [film assumptions](ratchet.md) include friction, 78% transmission, a reset allowance and 80% lift transfer. A 1 mm step at the weight retains 98.07 J. We count whole teeth as the piston moves, keep unfinished teeth through pauses and forfeit them on reversal. A 0.1 mm pitch and continuous clutch bound the effect. The earlier single-cell film released at reversal and discarded overflow. Here both paths can release immediately at capacity and keep the surplus. A one-cell control still gives five releases with 1 mm teeth.
- **Hydraulics** · The comparison assumes a pressure-maintaining inlet and a check valve on each branch. We deliberately hold the water-side load fixed so a steadier or lower load cannot create extra thermal strokes in just one design. This costs energy. We subtract 0.22 MPa equivalent drag and a reserve for reset of 0.10 MPa / 0.65 plus 2 J per 78.10 mL. We assume 90% of displaced oil reaches the store and charge the missing 10% as a flow loss. The regulated pressure surplus above the instantaneous gas load is dissipated. This is a regulated architecture. A directly coupled variable-pressure manifold would require a new thermal solution.
- The output coupling delivers an assumed 72% to a shaft on either path. Each delivery consumes another 2 J. No generator or powered control is credited. We assume adequate flow capacity, negligible start torque and enough time for discharge. We do not rate instantaneous power. Work in the store at the end earns no credit.

## Where the work goes

The gas starts at its lower working limit with zero usable oil admitted. Write q for the added oil in mL, V for the volume of gas at that limit and a for ambient pressure in MPa. For a slow, ideal, isothermal gas cycle between gauge pressures L and H, the available gauge work in joules is

    p(q) = (L + a) V / (V − q) − a
    W(q) = −(L + a) V ln(1 − q/V) − a q

We match W at the upper limit to the common capacity. No energy is credited for baseline gas compression or the return of the water. The base window is 12 to 19 MPa, below the effective inlet pressure. Gas temperature changes, non-ideal gas behaviour, oil compressibility, line compliance and actual flow curves could change both output and usable capacity. The model is not equipment sizing guidance. [HYDAC's accumulator notes](https://betterfit-us.hydac.com/wp-content/uploads/AOSS-%20accumulators.pdf#page=3) discuss gas laws, temperature and real-gas corrections. [US5375983A](https://patents.google.com/patent/US5375983A/en) describes related freeze-driven fluid storage with check valves. No novelty claim.

For every run we reconcile boundary work with drive and reset losses, rejected fractions of teeth, bypass, throttling, spill, internal leakage, unfinished storage, output losses, event costs and useful shaft work. We check the gas integral against numerical quadrature. A holding leak is a fixed **internal bypass flow for the whole bank** while charged, capped at available oil at the start of each hour. We debit the change in W. These leak rates are sensitivities, not measured or typical values.

## Release whenever full

We first assume an available load every time the store reaches capacity. Each release supplies about 4.94 kJ at the shaft. No pump demand is imposed. The following results cover **all five years** of Luleå weather, 2021–25. Both designs receive 1.638 MJ of gross boundary work from the same 24 independent cells.

| Store | Releases | Shaft work, Wh | Average, mW |
|---|---:|---:|---:|
| 1 mm ratchet | 127 | 174.3 | 3.98 |
| 0.1 mm ratchet | 142 | 194.9 | 4.45 |
| Continuous clutch | 144 | 197.6 | 4.51 |
| Hydraulic, zero holding leak | 160 | 219.6 | 5.01 |
| Hydraulic, 0.1 mL/h | 152 | 208.6 | 4.76 |
| Hydraulic, 1 mL/h | 124 | 170.2 | 3.88 |

The 26% margin shrinks to 13% against finer teeth and 11% against the ideal continuous catch. The original teeth forfeit 120 kJ. The oil path pays about 342 kJ of throttling in addition to bypass and reset losses, but avoids the assumed gear and lifting losses. At 80% oil capture the bank ties the fine ratchet at 142 releases. At 65% it delivers 116. At 90% capture a 6–19 MPa window gives 108 releases and 16–19 MPa gives 186 with the same storage energy. All three windows require different gas volumes. The assumed efficiencies and pressure range affect the ranking.

**Separate cells do not create independent winters.** Under identical exposure the hydraulic bank delivered 242.9 Wh, charging in 1,638 hours. With varied air exchange alone it delivered 238.8 Wh across 2,105 charging hours. The mixed response spread charging over 2,675 hours but reduced output to 219.6 Wh. Only 12 of 43,824 hours had simultaneous forward and return *travel* in different cells. Pressure changes and partial melting without travel are excluded. The longest interval without a hydraulic release was 5,105 hours, about 213 days. The [25-hour sample](../results/accumulator_window.csv) centres on the strongest overlap. It is deliberately unusual.

The 96-cell mixed replay delivered 881.1 Wh at the shaft over five years, averaging 20.1 mW. In Stockholm the 24-cell oil bank produced 142.7 Wh versus 115.3 Wh for the original ratchet. Neither city supports a continuous-power claim.

## Spend the work only at thaw

We then **restart empty** in 2024. Each call offers up to 100 L of separate liquid to lift one metre at 40% pump efficiency after the shaft. We use the [earlier weather rule](gravity.md) of six hours at or below −2 °C then three at or above +2 °C. Unlike the earlier 10 L study this uses 24 kg of working water, the film's 20 MPa resistance, a larger common store and explicit delivery losses. Incoming oil or teeth above capacity are discarded while waiting. Partial fills contribute to volume.

| Luleå 2024–25 | Complete fills | Total including partial fills |
|---|---:|---:|
| Original 1 mm ratchet | 33 / 37 | 3,430.8 L |
| Fine 0.1 mm ratchet | 34 / 37 | 3,468.9 L |
| Hydraulic, zero holding leak | 34 / 37 | 3,471.4 L |
| Hydraulic, 0.1 mL/h | 31 / 37 | 3,450.3 L |
| Hydraulic, 1 mL/h | 21 / 37 | 2,620.5 L |

Three fewer complete fills at 0.1 mL/h mean **21.2 L less water overall**, since two incomplete calls still delivered over 97 L each. The no-leak case moved only 40.6 L more than the original ratchet. Stockholm gave 20 full loads for sealed hydraulics and fine teeth, 18 for coarse teeth. The Luleå full-release and duty counts persisted at 64, 128 and 256 state segments for the tested cases.

**A better question for viewers** · What occasional job benefits from a short push after a freeze, even if the machine sits idle all summer? Avoiding a large suspended weight could be an advantage of the oil store. Real seals, cold starts, independent return, regulation at tiny flows, reliability, extra moving parts, demand timing and costs remain open. There is no evidence of a cost advantage over a gravity drain, a conventional pump or a passive mechanical trigger. No hardware was built.

Run `python accumulator.py` to regenerate the four result files and `python bank_plot.py` to plot them. The latter writes a companion figure to the media directory.
