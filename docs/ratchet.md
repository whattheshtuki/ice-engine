# Could several freezes wind up one generator run?

[Try the animated replay](../ratchet.html) · [Model](../ratchet.py) · [All 675 cases](../results/ratchet.csv) · [Reversal log](../results/ratchet_events.csv) · [Tests](../tests/test_ratchet.py)

**Yes, in the model.** Paul suggested keeping each gain in height while the working water thaws, then sending the accumulated work through a generator in a single descent. Our [earlier study](gravity.md) considered a generator on a single descent and allowed a pump to share a store across strokes. This experiment combines them and tests discrete ratchet engagement.

## A useful burst

Take the film's original 1 kg of water, 20 MPa constant resistance and 90% ice cutoff. At −10 °C a full outward stroke supplies 1,562 J at the moving boundary, equivalent to 15.93 mm of ideal lift for ten tonnes. The [gear model](gears.md) accounts for drag and transmission. The [pump energy ledger](../thaw_job.py) then reserves the reset cost on every positive displacement. This leaves **1,183 J** at the shaft per complete push. With 80% going to lift, the weight can rise 9.65 mm.

The illustration uses a 1 mm catch interval at the weight, equivalent to 98.07 J per click for ten tonnes. It retains 9 mm after each full push. After seven pushes it holds 63 mm. The eighth reaches the assumed 70 mm limit. A full drop converts 6,865 J of gravitational energy through a 72% transmission and a 74% generator, then pays a 2 J release cost. That gives **1.015 Wh**, equivalent to running a 10 W load for 6.1 minutes if the generator and load can operate at that power. No speed, torque or power rating has been established. The weight is an energy comparison. Trading mass for travel at the same input load leaves mgh unchanged.

A catch interval larger than the possible stroke loses every push as the mechanism rolls back. The 10 mm case never catches in this example. A continuous one-way clutch removes this particular loss in the model. Real backlash, contact losses and minimum torque are unknown.

## Five winters

Replaying [SMHI hourly weather](../data/README.md) for 2021–25, with no purchased cold or solar gain, yields the following results. All totals cover five years for 1 kg of working water. The same 70 mm release level, discrete 1 mm catch, zero standby and illustrative efficiencies apply.

| Replay | Outward pushes followed by a return | Pushes that advanced | Drops | Total electricity |
|---|---:|---:|---:|---:|
| Luleå, film load | 132 | 83 | 5 | 5.08 Wh |
| Stockholm, film load | 64 | 41 | 3 | 3.05 Wh |
| Luleå, middle gear | 240 | 158 | 9 | 9.14 Wh |
| Luleå, high load | 150 | 124 | 15 | 15.23 Wh |

The middle and high alternatives use 16 and 36 MPa respectively with enhanced exchange and a shorter thermal path than the film reference. This is a sensitivity comparison. The pressure change alone does not explain the difference. The original load took **21 real-weather pushes** to produce the first release in Luleå, on 12 January 2022. A push may be interrupted by a partial thaw. The last unfinished push is recorded separately and receives no credit. Counts survived numerical refinement from 64 to 256 segments.

**Can we gain electricity by waiting?** In the film-load Luleå case, releasing after each captured push gives 83 smaller drops totalling 5.66 Wh at the same assumed efficiencies. Waiting for 70 mm gives 5.08 Wh with 28 mm still held at the end. The largest gap spans 9,080 hours. With the fine 0.1 mm catch the model manages six large drops. With 5 mm it manages two. Lowering the lift, descent and generator efficiencies to 60%, 60% and 50% leaves 2.29 Wh at the 1 mm catch. A continuous 120 µW draw over 43,824 hours costs 5.26 Wh, turning the baseline 5.08 Wh into a 0.18 Wh deficit. Such a controller would require another energy source.

The 5.08 Wh equals 32.7% of the credited 15.51 Wh of shaft work after reserving reset. A direct generator converting that work above 32.7% with zero standby would win on total energy. The open engineering question is whether concentrating the motion lets a generator start reliably and run efficiently despite losses on the way up and down.

## Model boundary

- Run **python ratchet.py** from the project root to rebuild both CSVs and the offline viewer. The viewer embeds the event log for 21 combinations. The synthetic series starts each of 12 independent pushes at freezing and applies 24 hours at −10 °C followed by 24 hours at +8 °C. Its numeric hour field is a zero-based trial index. Weather rows use elapsed UTC hours.
- We sum outward work through pauses until the first backward motion. We round down to whole teeth once per reversal. The residual slips away. Previous catches hold. A full store dissipates any overshoot at unchanged input load and releases at reversal. The next push begins with the weight down. The animation compresses delays and exaggerates travel.
- A zero height in the sweep means discharge after every captured push. A zero step means continuous capture. The thermal record is independent of release speed. We assume constant reflected resistance, perfect isolation at cutoff, a passive latch, no creep, reserve for independent reset, no overlapping generation and charging, and enough time to finish discharging. Negative net values measure deficits. No energy from a rise is counted twice.
- The model checks conservation after transmission, missed teeth, overflow, remaining height, conversion and controls. It does not include construction cost, structural feasibility, freezing of the catch, fatigue or generator performance maps. This is computational only.
- [Habeebullah, Zaki and Akyurt (2003), discussion preceding Fig. 7](https://www.researchgate.net/publication/245159696_Prototype_device_for_converting_freezing_energy_into_mechanical_work) mention ratchets to retain potential energy in a spring or preloaded mechanism. Their experiment measured platform motion. It did not verify this generator arrangement. See the [published article](https://doi.org/10.1016/S0196-8904%2802%2900052-3) and [related ice-lift patent](https://patents.google.com/patent/US8191372B2/en). We make no novelty claim.
