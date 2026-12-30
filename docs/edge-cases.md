# When is one push enough?

A cold place is only half the story. The best candidate is a job where the arrival of frost itself is the signal and a short movement is enough. A latch can remember an event after the ice melts. A continuously powered beacon has a different problem.

## What if we had a volcano handy?

[Grímsvötn in Iceland](https://www.sciencedirect.com/science/article/abs/pii/S0377027317307278) is a real example of geothermal heat melting glacier ice. That observation does not establish a viable power site. A bath of melting ice near 0 °C cannot take heat away from a water cell freezing at about −1.55 °C under our 20 MPa gauge load. A genuinely subzero sink and a separate thaw source have to reach the cell **in turn**. With both permanently connected, heat could bypass the working cycle. Compare using spare heat directly for snow melting, as in [Reykjavík’s return-water example](https://fundur.reykjavik.is/sites/default/files/agenda-items/19_artunshofdi_-_lodarvilyrdi_-re-inventing_cities_c40._mss22040238.pdf#page=65).

We reused the [one-kilogram gravity model](gravity.md) with a 90% ice cutoff and changed only the air temperature on the return. The cold side stays at −10 °C. These temperatures describe a thought experiment with a warm air supply, without Icelandic weather, a geothermal flow model or a site survey. The calculation retains the original air-side heat transfer, 75% lift efficiency, 72% transfer, 74% generation, 0.10 MPa return drag, 0.22 mW idle draw and 2 J release cost. Each cycle starts again immediately.

| Thaw air | Freeze | Reset | Total | Net electricity per cycle | Average |
|---|---:|---:|---:|---:|---:|
| +2 °C | 13.48 h | 60.28 h | 73.75 h | 0.155 Wh | 2.11 mW |
| +30 °C | 13.48 h | 4.06 h | 17.54 h | 0.168 Wh | 9.57 mW |

The warmer air cuts the wait. The ideal stroke still delivers 1,562 J. At +30 °C the water takes in 84.6 Wh of heat per reset. The model delivers 0.168 Wh of net electricity after internal losses. A hypothetical **additional** continuous 10 mW for moving heat would consume 0.175 Wh in 17.54 h, wiping out the gain. That is a break-even sensitivity, not a measured fan load. Using pumped water in place of air would change both the rate and the power budget. A real site would also need comparison with direct heat use, a thermoelectric device across the same gradient, or an existing electrical supply.

## How much water is actually moved?

In the [pump replay](gravity.md) the 16 MPa geared case with a 300 J store and 40% mechanical pump efficiency could meet 37 assumed demands. A ten-litre puddle at each of 37 thaws is 370 litres over 731 days in 2024–25. The mean is **0.506 L/day**, delivered in bursts. This says nothing about reliability at a particular sump. The water in the sump is separate from the kilogram in the engine. Actual meltwater and its timing are unknown.

For the same lift an electric pump at an assumed 40% overall wire-to-water efficiency needs 370 kg × 9.80665 m/s² × 1 m ÷ 0.40 ÷ 3,600 = **2.52 Wh**. Even at an illustrative $1/kWh this costs **0.252 cents** for the two years. No local tariff is assumed. Neither comparison prices a pump, a connection, standby, starting, pipe resistance or maintenance. A tiny intermittent pump may be much less efficient. Even at 10% the lift alone would use 10.1 Wh.

Where electricity is already available, the energy saving leaves almost no budget for a pressure-rated cell, heat exchanger, supports, winch, installation, seal replacement and checks for leaks, icing or jamming. There are no supplier quotes or lifetime data. In an isolated site the potentially expensive thing is the trip to service equipment. There is no evidence this mechanism would save trips compared with a simple passive valve or a battery-powered sensor.

## Edge cases worth asking about

| Job | Why the timing could work | What might beat it or make it fail |
|---|---|---|
| Leave a visible flag after a frost at a remote pipe, shed or cargo store | A single stroke trips a catch. The flag stays visible after the thaw. No sunlight or ongoing power is needed. | [Irreversible freeze indicators](https://www.zebra.com/content/dam/zebra_dam/en/fact-sheet/freezemarker-fact-sheet-en-us.pdf) already exist. A water sample may supercool or respond late. A resettable visible flag is a hypothesis. |
| Trigger a small bypass in an unpowered, shaded pipe run | In [US3380464A](https://patents.google.com/patent/US3380464A/en) the sample opens a valve. Supply pressure provides the flow. | A [commercial thermostatic valve](https://www.caleffi.com/en-int/antifreeze-valve-with-air-sensor-108-108612) can act near +3 °C. Waiting for ice may be too late. No frost protection is established by our model. |
| Take the first meltwater sample after a freeze | A latch armed by frost could release a gravity-fed sampler as it thaws. The water supplies the flow. | Timing, refreezing, debris and contamination are unresolved. Compare with a float valve or simple passive collector. |
| Operate a small flap at a seasonal drain | A short stroke could release a balanced flap. Gravity would do most of the work. | Ice could jam it. A counterweighted or float-operated flap may be enough. The film’s gate is an illustration, with no gate-load analysis. |
| Power an instrument in a dark cold store | Existing intermittent refrigeration and a warm defrost phase might provide both temperatures. | Any extra refrigeration or flow losses count. Test against a wired connection or a battery. The separate [industrial study](scale.md) only credits otherwise wasted streams. |

### What about the Russian lighthouses?

The [Norwegian Radiation Protection Authority](https://www.dsa.no/publikasjoner/straleverninfo-15-2009-risk-and-environmental-impact-assessments-for-the-decommissioning-of-radioisotope-thermoelectric-generators-rtgs-in-northwest-russia/StralevernInfo_15-2009.pdf) documents remote Russian navigation lights powered by radioisotope thermoelectric generators. [NASA explains the conversion](https://science.nasa.gov/resource/how-does-a-radioisotope-thermoelectric-generator-rtg-work-the-seebeck-effect/). Radioactive decay provides heat throughout winter. Ice delivers a finite stroke and must thaw before another one. A prolonged freeze can still set a flag once. Supplying continuous electrical power through that winter would require another source or enough previously stored energy.

### Reproduce

Run `python edge_cases.py` after `python thaw_job.py`. Inspect [all five warm-air cases](../results/edge_cases.csv) and the [electric pump calculation](../results/pump_reference.csv). [Tests](../tests/test_edge_cases.py) check the heat balance, unchanged stroke, reset times, added load, unit conversion and equivalent lift. All scenarios are computational.
