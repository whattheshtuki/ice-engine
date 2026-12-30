# Follow the numbers in the episode

Use the timestamps to match each question to its calculation. The designs change between questions. Replaying the same weather lets us compare them, but it does not make them one machine.

| Time | What changed? | Evidence and calculations |
|---|---|---|
| 00:00 | The Icy Rider stored work by compressing gas. The reported top speed remains unverified. | [History and sources](evidence.md) · [Recalculated claims](../results/replication.json) |
| 00:47 | At −3 °C for 12 hours, 13 MPa gives 121.8 J of shaft work. A 30 MPa load gets no motion in that time. | [Load and time](gears.md) · [Gear results](../results/gear_ratio.csv) |
| 01:40 | A separate ideal ram at −10 °C and 20 MPa displaces 78.10 mL in 13.48 hours. That gives 1,562 J, or 15.93 mm under ten tonnes. | [Hydraulic cases](../results/direct_ram.csv) · [Solver](../engine.py) |
| 02:10 | The geared drive now pays transmission, reset and lifting losses. Each complete example push catches 9 mm on a 1 mm ratchet. Eight reach the 70 mm stop. | [Ratchet](ratchet.md) · [Push log](../results/ratchet_events.csv) |
| 02:45 | In Luleå, 132 completed pushes include 19 full strokes. Only 83 advance the catch. Five full drops yield 5.08 Wh in five years. | [Audit and solar cover](ratchet-audit.md) · [23 variations](../results/ratchet_audit.csv) |
| 03:11 | The ideal flywheel gets 1,199 J at the shaft over 13.48 hours. Spending that in 25 seconds would average 48 W. The charge averages just 24.7 mW. | [Charge history](../results/charge.csv) · [Drag sensitivity](../results/flywheel.csv) |
| 03:44 | The screened spring gives 3.9446 Wh per year for 1 kg. Doubling this five-year mean gives 7.89 Wh. The AA-sized Saft LS 14500 is rated 9.36 Wh nominal under specified conditions. | [Selected designs](../results/winners.csv) · [Saft sheet](https://saft4u.saft.com/en/download_file/738dfd7b-3131-4e31-8924-401cd9a36bbc/English#page=1) |
| 04:23 | The spring uses a shorter thermal path and enhanced heat exchange. At −10 °C, 1, 1,000 and 10,000 L in similar shapes reach 90% ice in 3.55, 39.2 and 94.8 hours. These times exclude thawing. | [Scaling](scale.md) · [Filter by reference and similar](../results/scale.csv) |
| 05:16 | A smaller store holds useful work through thaw. The test assumes 37 opportunities to pump in 2024–25. | [Pump model](gravity.md) · [Job trials](../results/job_replay.csv) |
| 06:05 | With 24 separate 1 kg cells, hydraulics and a 1 mm ratchet deliver 219.6 and 174.3 Wh of shaft work respectively in five years with zero holding loss. | [Comparison](accumulator.md) · [Mechanical work](../results/accumulator.csv) |
| 06:26 | A gate or valve could use a freeze as a signal. These are possible applications. No gate load or protection performance was established. | [Potential jobs](edge-cases.md) · [1968 valve patent](https://patents.google.com/patent/US3380464A/en) |
| 06:53 | Fast geothermal thawing is a hypothetical warm-air case. A continuous extra 10 mW would erase its gain. | [Heat scenarios](../results/edge_cases.csv) · [Industrial pumping](../results/industrial_retry.csv) |
| 07:10 | NASA and partners reported about 6,100 J per dive for the whole SOLO-TREC float. Its wax-like material expands on melting. | [Evidence](evidence.md) · [JPL](https://www.jpl.nasa.gov/news/nasa-demonstrates-novel-ocean-powered-underwater-vehicle/) |

## Check the arithmetic

- **Lift.** Work is the integral of gauge pressure over actual displaced volume. Only the constant-load part of this ram stroke reduces to 20 MPa × 78.10 mL = 1,562 J. Pressure can rise while the boundary stands still. See [the load curves](model.md).
- **Ratchet.** Of 393 mm caught, 15 mm spill over the travel limit and 28 mm remain stored. The other 350 mm fund five 70 mm drops. Changing the catch to 0.1 mm gives six drops. The cover and thinner cells are different trials with assumed sunlight and separate control costs.
- **Scale.** In the weather replay, one enlarged 10,000 L unit gives 5.08 kWh/year. Ten thousand independent one-litre units give 39.43 kWh/year under ideal exposure. They require about 2,500 m² of exchange area. The one-litre study specifies volume exactly, while the original spring study specifies mass.
- **Pump.** Filter [job_replay.csv](../results/job_replay.csv) to Lulea, gear, 8 MPa, 250 J, efficiency 0.5 for the episode. A separate sensitivity case at 16 MPa, 300 J and 0.4 also reaches 370 L. [The electric comparison](../edge_cases.py) uses the latter total. Either way, 370 kg × 9.80665 m/s² × 1 m ÷ 0.40 ÷ 3,600 = 2.52 Wh of electricity. At $1/kWh that costs 0.252 cents. Equipment, maintenance and starting costs are excluded.
- **Shared store.** The 100 L test restarts empty in 2024 and waits for thaw requests. The hydraulic store completes 34 of 37 fills. A 1 mm ratchet completes 33 and a 0.1 mm ratchet completes 34. Adding 0.1 mL/h of assumed internal hydraulic loss reduces the count to 31. [The table](../results/accumulator_duty.csv) also counts partial fills.

[Back to the experiments](../README.md)
