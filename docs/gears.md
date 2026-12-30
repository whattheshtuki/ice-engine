# Can we make the piston almost impossible to move?

[Try the 40 settings offline](../gearbox.html) · [Single strokes](../results/gear_trials.csv) · [Weather replay](../results/shift_check.csv) · [Model](model.md)

**Yes, and at some settings we succeed a little too well.** In this model the ice can build pressure even while the weight sits perfectly still. The kart compressed gas so it could release energy quickly. Paul was asking a different question. How much resistance can the freezing water overcome while it still has time to move?

## Put the same weight on every gear

Hold one tonne on an ideal winch, vary the ratio, and start again with a kilogram of liquid water at its freezing point. A speed-increasing ratio asks the piston to wind more cable for every millilitre it displaces. Each gear therefore needs a different total pressure. The reverse gearing gives a bigger output force for less motion. In either direction, work at the weight is force times distance.

In the existing gear model the resisting pressure p includes 0.32 MPa of input drag. The efficiency after that drag is 0.78. At fixed p the integral of gauge pressure over the **actual** outward swept volume gives gross work. With pressure in MPa and volume in mL the product is in joules. The energy available to lift the weight is 0.78 × (p − 0.32) × ΔV. Equating it to mgh gives the cable travel. Relative to the 13 MPa setting the speed gain per unit displacement is (p − 0.32) / (13 − 0.32). Neither gear tooth counts nor physical component sizes are implied.

We simulated 2,520 separate cold exposures. The three drive curves were constant resistance, rising gas pressure and a preloaded spring. Each got 40 peak settings, seven air temperatures and three durations. The screened pressure range caps the comparisons at 40 MPa. The base thermal model uses 9 mm effective thermal length, 8 W/(m² K) air film, 84% contact, 90% cutoff and 128 integration segments. The following table fixes the air at −3 °C for twelve hours. These are simulated single-stroke values before reset and electricity generation.

| Total resistance | Relative speed ratio | Swept volume | Shaft work | Ideal lift of one tonne |
|---:|---:|---:|---:|---:|
| 13 MPa | 1.00 | 12.32 mL | 121.8 J | 12.42 mm |
| 26 MPa | 2.03 | 1.39 mL | 27.8 J | 2.84 mm |
| 30 MPa | 2.34 | 0 | 0 | 0 |
| 40 MPa | 3.13 | 0 | 0 | 0 |

At 30 MPa the piston is still waiting after twelve hours. About 13.8% of the water is ice and pressure has reached 28.37 MPa. Give that same setting 24 hours and it delivers 126.1 J. At 40 MPa, waiting at −3 °C cannot help. The [IAPWS melting curve](https://iapws.org/technical-guidance/release/MeltSub) puts the equilibrium limit at 37.47 MPa gauge. At the limit itself, heat transfer stalls. At −5 °C the 40 MPa setting moves in twelve hours. A colder source can change which gear wins.

For this particular −3 °C trial, the best gas and spring cases produce about 110 J each after their respective assumed transmission losses. These are modelled mechanical equivalents. The gas curve describes charging a store. A gas system can trade a long charging time for a faster release, with its own discharge losses. A direct ram can avoid that stage for a load that accepts slow movement.

## Could a gearbox choose the right moment?

- **An optimistic test.** On seven equally weighted, separately reset 12-hour nights at −2, −3, −4, −5, −6, −8 and −10 °C, select the better setting in advance. The best fixed gear averaged 468 J and the best two-gear pair averaged 523 J, up 11.8%. A completely free choice of all forty gives 542 J. The [comparison](../results/gear_choices.csv) assumes perfect knowledge, no shift losses and a fully reset start each night.
- **A controller with real weather.** At an eligible cold hour with liquid fully reset and zero gauge pressure, choose the higher of two loads if the measured air temperature is at or below a threshold. Hold the setting through all partial freezes and thaws. No forecast. The engine records actual changes and returns. We subtract 5 µW of extra standby and 1 J per shift beyond the normal debits. We credit only returned volume and deduct the unfinished portion of the last stroke.
- **How it was selected.** On 2021–23 Luleå weather test 20 even fixed pressures from 2 to 40 MPa and all 190 distinct pairs at six thresholds. Rank by annual net electrical energy. Replay the winners on 2024–25 starting both from liquid. Geometry stays fixed. This comparison omits cost and wear screening. A 40 MPa optimum lies at the edge of this grid. A selectable system could always disable shifting.

| Held-out result per kg per year | Fixed at 40 MPa | Automatic 38 / 40 MPa, threshold −1.5 °C |
|---|---:|---:|
| Mechanical work after transmission | 6.187 Wh | 6.052 Wh |
| Net electricity before selector cost | 1.630 Wh | 1.570 Wh |
| Additional selector cost | 0 | 0.048 Wh |
| Net electricity | **1.630 Wh** | **1.522 Wh** |

The two-speed rule lost 6.6% even though it was allowed to choose its pair on the training set. It lost before the extra selector debit as well. This is one controller, with one opportunity to choose at reset. A forecast, shifting under load with explicit losses or a different thermal geometry could change the result. The film's 3.94 Wh/year comes from a separate spring optimisation using a thinner heat path and improved exchange.

## Skip the gas and lift directly

A different case starts at freezing with air held at −10 °C and 20 MPa total resistance. In 13.48 hours the constant-load path sweeps 78.10 mL and delivers 1,562 J at the moving boundary. Imagine an ideal separator displacing the same volume of oil. Force equals pressure times piston area, and travel equals displaced volume divided by area. The area cancels in the work, as in [OpenStax on hydraulics](https://openstax.org/books/university-physics-volume-1/pages/14-3-pascals-principle-and-hydraulics).

- A lossless ram could lift one tonne 15.9 cm or ten tonnes 15.9 mm. This is the same gross work. The heavier load needs ten times the output area at the same pressure.
- Average displaced flow is only 5.80 mL/hour. A hypothetical bypass averaging 1 mL/hour consumes 17.3% of that stroke. At an assumed 75% transfer efficiency plus that bypass, one tonne would rise about 9.9 cm. A real leak could stop pressure building in the first place. [Loss sensitivity](../results/direct_ram.csv) is a volume budget with prescribed pressure, separate from any component rating.
- The gear route uses the same boundary work but deducts its own friction and transmission losses, leaving 1,199 J. A lossless flywheel delivering that in 25 seconds averages 48 W during discharge. Average shaft power during charging is only 24.7 mW.

## What job actually needs this?

The most interesting candidate is a one-shot mechanical trigger in a place that cares about freezing itself. A [1968 freezing-valve patent](https://patents.google.com/patent/US3380464A/en) proposes freezing a small sample to move a valve so warmer water can flow. The water supply does most of the subsequent work. It illustrates how a small shove can control a much larger external energy source. The patent alone establishes neither reliability nor savings.

A latch that records a freeze event, releases a cover or changes a vent position is another hypothesis. A spring, gravity or flowing fluid would have to do any extra work, and someone or something has to reset the device. Timing, supercooling, false alarms and competition from a passive thermometer matter. There is no evidence here of an advantage over a simpler thermostat or a battery. A heavy load lifted a short distance is a striking energy comparison, with no claim of a usable jack.

This work is computational. The model assumes equilibrium, ideal isolation at cutoff and simple losses. It excludes component stresses, dynamics of real valves and gearboxes, lubricant behaviour, ice blockage and structural compliance. Nothing in it establishes safe apparatus or operating conditions.
