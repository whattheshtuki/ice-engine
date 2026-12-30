# Could we make it work?

[Study guide](../README.md) · [Physical assumptions](model.md) · [Weather sources](../data/README.md)

Ten times as much water can do **ten times as much work on one full push** at the same pressure history. Winter limits how often we get another push. The most promising electrical case in these follow-ups needs alternating streams of waste heat and cold, very little added pumping and a tiny load. Nothing here establishes an economic advantage.

## Why start with a pipe?

Water expands on freezing. In some pipe failures ice blocks trap liquid and continued freezing pressurises that water. The break can occur away from the frozen section. See [University of Alaska Fairbanks, Where Pipes Freeze](https://www.gi.alaska.edu/alaska-science-forum/where-pipes-freeze) and [Illinois Sustainable Technology Center](https://blog.istc.illinois.edu/2014/01/06/protect-your-pipes-during-polar-vortex/). The Icy Rider was an attempt to store that push. Its reported speed remains unverified.

## Does bigger change the physics?

All figures below are **model outputs**. The original weather case used 1 kg, about 1.00016 litres of liquid. The extension specifies litres exactly, so 10,000 litres means 10 cubic metres. The first comparison holds the 36 MPa peak spring curve, 90% ice cutoff and enhanced air exchange constant. The film's earlier geared-piston trial uses a different pressure history and thermal length. Its 13.5 hours cannot be applied to this spring.

| Liquid volume | Layout | Exchange area | Hours to 90% at steady −10 °C | Annual net electricity | Annual mean |
|---:|---|---:|---:|---:|---:|
| 1 L | Reference cell | 0.25 m² | 3.55 | 3.94 Wh | 0.45 mW |
| 1,000 L | One enlarged unit | 25.0 m² | 39.2 | 1.12 kWh | 0.127 W |
| 1,000 L | 1,000 separate cells | 250 m² | 3.55 | 3.94 kWh | 0.450 W |
| 10,000 L | One enlarged unit | 116 m² | 94.8 | 5.08 kWh | 0.580 W |
| 10,000 L | Compact comparison | 27.8 m² | 651 | 2.35 kWh | 0.268 W |
| 10,000 L | 10,000 separate cells | 2,500 m² | 3.55 | 39.43 kWh | 4.50 W |

The clock is a separate constant-temperature experiment starting at the freezing point and excludes thaw. Annual figures replay hourly Luleå–Kallax temperatures from 2021–25, including thaws, partial cycles, standby and unreturned work at the end. The 90% cutoff assumes perfect thermal isolation once reached. The natural case has no solar assistance. A cell’s output is intermittent.

- **Stroke size** comes from the same integral of gauge pressure over swept volume as in the main model. Each litre yields 0.452 Wh of gross mechanical work per completed reference push, so 10,000 litres yield 4.52 kWh mechanical per push. Net electrical yield depends on how often, how far and at what pressure the boundary moves, plus conversion and auxiliary losses.
- **Thermal travel** uses length = liquid volume / exchange area. In the enlarged unit, all dimensions scale with the cube root of mass relative to the 1 kg original. A tenfold increase from 1,000 to 10,000 L multiplies exchange area by only 4.64. Both the film resistance and the growing frozen layer matter. The cube icons in the film show volume. The compact sensitivity alone uses a cube's six-face area and the same one-dimensional thermal approximation. Its large extrapolation is particularly uncertain.
- **Parallel cells** each retain the 4 mm effective thermal length, 14 W/(m² K) film and 84% contact assumption. Each sees the same unrestricted weather. The 2,500 m² is the sum of active surfaces. Land, fans, spacing, shading and plumbing are unpriced. A real array could shelter or warm its neighbours. Each cell still sees a simultaneous 3,934 hours with no outward work. Multiplication cannot bridge a shared weather gap.
- **Scale limits** include unknown vessel mass and stress distribution, thermal gradients, ice blockage, leakage, structural compliance and fatigue. The model preserves pressure history, conversion and swept-volume drag per kilogram. It assigns one controller and one event debit per actuator, an optimistic allowance for the big chamber. This is a computational comparison only. No engineering rating, price quote or physical trial is implied.

### Did we give the large unit a fair go?

We reselected the drive, pressure and cutoff in [528 runs](../results/scale_retune.csv) across the two large volumes and two single-unit layouts. Each group includes three drives, eleven peak pressures through 40 MPa and four cutoffs. These are energy rankings. The kilogram-scale cost proxy would be inappropriate here, and the wear index is recorded without filtering. The best enlarged 10,000 L case reached 5.45 kWh/year, just 7% higher. The best compact case reached 2.78 kWh. A further optimisation over surface or extra exchangers must charge for the materials, extra pumping and the space.

[Scale sensitivity](../results/scale.csv) includes 1, 10, 100, 1,000 and 10,000 L. The 10,000-cell bank falls to 26.64 kWh/year with half the heat-transfer coefficient and 15.76 kWh in Stockholm weather. Sharing one ideal controller with no new wiring loss raises the reference bank to 47.31 kWh. Charging the enlarged unit the same electronics and event overheads per litre as the bank changes +5.08 to −2.81 kWh. These are alternatives, not additive adjustments. The 64-segment reference and 128-segment check agree within 0.5% for the large-case times and annual net results. This tests numerical resolution only.

## What has to change at a factory?

Imagine two existing streams at −12 °C and +15 °C. The engine alternates between them every six hours. Both sources are assumed available all year at no energy cost. We charge the engine for circulating fluid through its own added resistance. Incremental pumping work = added pressure drop × total absolute heat exchanged / (4 MJ/m³/K × 4 K × 0.45). The model assumes fluid heat capacity, usable temperature change and pump efficiency. A real plant needs all three measured together with the extra pressure drop, flow and heat-transfer coefficient.

The original 10 kPa case lost 79.36 Wh per kilogram per year. We now also debit 50 µW continuously and 1 J per stream change, another 0.844 Wh/year. Those assumptions apply to **both** shots in edit 02. The film rounds this revised loss to 80.20 Wh. At each pressure drop we choose again from the eligible designs. At the reference film, 536 pass the original 40 MPa, 350 cost and 250 wear limits.

| Extra pressure drop | Best eligible drive | Before pumping, Wh/year | Pumping, Wh/year | Net, Wh/year |
|---:|---|---:|---:|---:|
| 10 kPa | Geared | 9.83 | 90.03 | −80.20 |
| 2.5 kPa | Geared | 33.41 | 37.93 | −4.53 |
| 2 kPa | Four modules | 46.41 | 41.04 | +5.37 |
| 1 kPa | Four modules | 46.41 | 20.52 | +25.89 |
| 0 kPa | Four modules | 46.41 | 0 | +46.41 |

Each system contains **one kilogram total**. The pressure drop is in the circulating fluid. The freezing water has its own much higher load pressure. The best break-even point across this grid is about 2.26 kPa at the reference film. Existing flow alone guarantees no such saving. We reran 2,112 candidates at each of three film settings before applying seven drop scenarios algebraically. At 1 kPa, half and quarter film give about 26 and 31 Wh/year after reselecting. Slower heat exchange can avoid some wasted sensible heating between strokes. The runs vary resistance and film independently. They do not prove that a combination is hydraulically achievable. See [industrial cases](../results/industrial_retry.csv).

## Would the sensor actually stay on?

A positive annual total can hide repeated outages. [The extra service test](../results/sensor.csv) replays the settled 12-hour cycle of the 1 kPa case. The four modules together supply 25.884 Wh/year before storage, within 0.003 Wh of the first year including startup. Charge and discharge each have the stated one-way efficiency. We bill all controls, reversal, pumping, leakage and load before crediting each hour's generation. The minimum usable energy is the largest cumulative deficit across any interval, including intervals that wrap around the cycle. An energy deficit over a full cycle cannot be fixed by a bigger store.

| Each way | Continuous overhead added | Maximum steady load | Usable store for 1 mW |
|---|---:|---:|---:|
| 100% | 0 µW | 2.95 mW | 38.2 mWh |
| 90% | 10 µW | 1.80 mW | 42.5 mWh |
| 80% | 10 µW | 0.78 mW | Cannot sustain |

At 90% each way, a 100 µW load needs around 32.5 mWh usable in this calculation. The store can start partly charged. This only balances energy on an hourly clock under uninterrupted service. No claim about cold-start, peak actuator current, radio bursts, outages, ageing or battery chemistry follows. A plant with two available streams may also have an easier way to supply one milliwatt.

## What is the better use of the cold?

The positive 1 kPa case rejects about 73.8 kWh of heat per kilogram per year to the cold stream for just 0.0259 kWh of net electricity. If a neighbouring cooling load could use even **0.105%** of that cold duty to displace an electric chiller at an assumed coefficient of performance of three, the electricity saved would match the engine. The fraction is 3 × 25.89 / 73,798. This thought experiment requires compatible temperatures, coincident demand and negligible delivery costs. [Barcelona’s port](https://piernext.portdebarcelona.cat/en/technology/circular-economy-applied-to-industrial-cooling-the-pioneering-case-of-barcelona/) describes a real example of reusing industrial cold for cooling. It does not validate our engine or numerical assumptions.

The strongest remaining use for ice itself may be a mechanical memory of freezing. A latched flag would need no continuous generation. [US4191125A](https://patents.google.com/patent/US4191125A/en) is an earlier freeze indicator using a different mechanism. We have no priority claim. A water capsule senses its own freezing history, which can lag air or crop temperatures. Supercooling, false triggers, reset and cost have to beat a passive indicator or minimum thermometer. The film's last joke is a hypothesis.

## Reproduce the follow-up

From the project root run `scale.py`, `rescue.py` and `sensor.py` in that order in the [project environment](../README.md). [Regression tests](../tests/test_scale.py) compare the original kilogram calculation, geometric scaling, energy and entropy balances, the time gap, integration resolution, industrial reselection, retuning and periodic storage.
