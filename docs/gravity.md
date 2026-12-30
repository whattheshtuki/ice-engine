# Can we use the weight on the way down?

**Yes, the descending weight could run a generator.** The earlier [geared and hydraulic lift calculation](gears.md) stopped at the top. We have now followed one kilogram of water through the return, then tested the alternative Paul suggested. A catch holds the weight while the working water thaws independently. That allows us to choose when to spend the energy.

## A falling weight can do one job

[Gravity model](../gravity.py) · [42 complete cycles](../results/gravity.csv) · [Checks](../tests/test_gravity.py)

At −10 °C, starting from freezing, the 20 MPa constant-load case takes 13.48 hours to reach the 90% ice cutoff. Only the outward motion counts. The measured quantity in the simulation is the integral of gauge pressure over that motion. We get 1,562 J for 78.10 mL of displacement. In a lossless lift this equals the change in potential energy of 10,000 kg raised 15.93 mm. The rounded film value of 16 mm gives a slightly different answer.

The work of the fall divides between back pressure, friction and the resisting load. The store starts with mgh. During the return the water receives the integral of gauge back pressure over the contracting volume. The generator can absorb the difference after friction. We credit no useful work during ascent in this experiment.

| Return pressure | Work back into water | Upper limit for the load |
|---|---:|---:|
| 0 MPa gauge | 0 J | 0.434 Wh |
| 10 MPa gauge | 781 J | 0.217 Wh |
| 20 MPa gauge | 1,562 J | 0 Wh |

The limit at zero gauge assumes perfect braking and tracking with negligible restoring force. At +8 °C the pressure takes 0.754 hours to relax at fixed displacement. The moving part takes another 14.44 hours, or just 30 mW on average before losses. The mean downward speed is about 0.31 micrometres per second. A practical generator might never turn. With nonzero return pressure, any residual ice melts at zero displacement. The water-side check is Q in minus Q out equals outward work less work back into the water. All cases close within 0.001 J with nonnegative reservoir entropy production.

One **assumed** loss case stores 75% of the lift, dropping the height to 11.95 mm. Charge the return 0.10 MPa of equivalent drag, then use 72% transmission, 74% generation, a 2 J event and 220 µW of continuous auxiliary power. At +8 °C and zero gauge back pressure, the result is 0.165 Wh net over the 28.67-hour cycle, a mean 5.77 mW. With only 10% generation it falls to 0.0164 Wh. No component measurements validate these efficiencies.

## Keep the weight up, let the ice melt

With a one-way coupling the water can follow the same low-pressure return path with the weight held independently. The pressure and thermal history still matter. A passive return force and heat input are needed. The water can be ready again before the weight is released, although a full store cannot bank a second lift. Releasing the ideal 1,562 J in a minute would give about 26 W for that minute. No power curve or short-duration rating has been established.

| Steady thaw air | Pressure relaxation plus return |
|---|---:|
| +2 °C | 60.28 h |
| +8 °C | 15.19 h |
| +15 °C | 8.12 h |

These cases assume access to the heat. Buying heat or running fans would need a new energy budget. [US8191372B2](https://patents.google.com/patent/US8191372B2/en) describes a related ice-lifted mass, gravity, gears and a heater. The earlier [US4075845A](https://patents.google.com/patent/US4075845A/en) is also relevant. Neither establishes the performance of this proposal. No novelty claim.

## Ask for a bucket of water instead

[Computation](../thaw_job.py) · [Selection](../results/job_training.csv) · [Replay and sensitivities](../results/job_test.csv) · [Event log](../results/job_events.csv) · [Sun exposure](../results/job_thermal.csv)

The pump test uses a **different, smaller store**. Ten tonnes was a way to picture the work of one ideal cold stroke. Here a geared piston can top up a 250 J store over multiple partial strokes. A one-way catch retains it between freezes and thaws. No generator, battery or electrically powered controller is included in the passive base case. The comparison uses an equivalent mechanical store for each drive. A physical mechanism for matching variable loads to this store remains unverified.

We ask for 10 L of separate water to be lifted 1 m at each weather cue. At 1 kg/L and g = 9.80665 m/s² that costs 98.07 J at the water, or 196.13 J from the store at 50% pump efficiency. A call follows six consecutive hours at or below −2 °C, then three consecutive hours at or above +2 °C. The detector must rearm in the cold. Hourly [SMHI air data](../data/README.md) supply these cues. They do not measure actual meltwater or pipe availability.

1. Begin each replay with liquid water and an empty store. Repeat the thermal histories for the 2021–23 training years. Apply the same pressure, cost and wear screens as the [original study](model.md). Exclude paths unable to reserve their local reset cost. Of 2,304 designs, 1,812 remain.
2. Deduct drive friction, transmission loss and a reset reserve on each positive increment. Transfer 80% of the remaining shaft work to storage. Reject energy above capacity at the same load, assuming passive dissipation. Allow no unearned energy. Each request uses only the energy needed for a bucket, keeping any remainder. No holding loss, trigger cost or start threshold in the base case. Add all partial volumes to the total.
3. Pick separate leaders for electricity, annual mechanical work and total litres. The shaft score credits completed returns, deducts reset and omits generator and standby. Stored work for the pump is available on ascent with reset already reserved. This can leave a different end balance. The study retains the original hardware cost indices as filters. They exclude the added catch, store and pump.
4. **34 designs tied** at the 560 L training ceiling. One more came within 0.01 L. Prefer lower modelled cost then lower wear. Freeze the choices. Replay 2024–25 without carrying over the store or weather detector. Count volume and full calls. The paper design comparisons here are conditional on imposed weather and a demand pattern chosen for this investigation.

| Selection goal | Selected load | Shaft Wh/year, test | Full calls | Total volume |
|---|---|---:|---:|---:|
| Most annual shaft work | 40 MPa geared | 10.35 | 32/37 | 328.3 L |
| Most net electricity | 36 MPa peak spring | 7.32 | 37/37 | 370 L |
| Water with cost and wear tie-breaks | 8 MPa geared | 2.05 | 37/37 | 370 L |

**The initial choice was the light geared load.** It met the same calls as the spring with lower model cost and wear. It can move on milder nights. The two gear designs also differ in cutoff, 50% ice versus 90%. A high annual total may arrive at the wrong time or spill from a full store. In this replay the high-load winner also exceeded the original training wear screen, scoring 265 against 250. Increasing storage to 1,000 J lets it meet all 37 calls. The lighter design would have lost 0.19 Wh/year net with the original electricity conversion and controls.

### Ask Astra to try the worse pump again

Changing the pump efficiency reveals a weakness. At 40% efficiency the light gear finishes only 17 calls while the spring finishes 36. **For the next model I would pick the middle geared case with a catch and 300 J of storage.** It matched the spring on this test with lower model cost. This is a research candidate. The cost score has no real component quotations and does not include the extra storage.

We revisited the [34 tied designs](../results/job_retry.csv) at 40% pump efficiency using 2021–23 alone to rank them by complete calls, then total litres, then estimated cost. The leading 16 MPa geared case reached 55 of 56, or 556.84 L. Three cutoffs differed by less than 0.01 L, far too close to treat as meaningful. The nominal winner used 90% cutoff. The 16 MPa choice therefore changes both load and cutoff from the first light setting. The original drive cost index was 210 here and 337 for the spring. The selected drive is a constant-resistance alternative to a spring, with an abstract catch storing mechanical energy for both.

We then [replayed both cities](../results/job_replay.csv) with 128 solver segments. The question was prompted by an observed weakness on the test years. These post-hoc changes use the same weather. They are exploratory, with no new independent validation.

| 40% pump, 2024–25 | 250 J store in Luleå | 300 J store in Luleå | 300 J store in Stockholm |
|---|---:|---:|---:|
| 8 MPa geared | 17/37 | 24/37 | 15/22 |
| 16 MPa geared | 36/37 | 37/37 | 22/22 |
| 36 MPa spring | 36/37 | 37/37 | 22/22 |
| 40 MPa geared | 30/37 | 32/37 | 12/22 |

A bucket now costs 245.17 J. A full 250 J store has under 5 J to spare. A 300 J store can carry nearly 55 J into the next call. Capacity only helps when energy arrives in time. Making the 8 MPa store as large as the 1,562 J reference lift produced 32 full calls at 40% efficiency. The same larger store let the 40 MPa design reach 37. The solar comparison below concerns the **original 8 MPa** case at **50%** pump efficiency.

### What would change the verdict?

- At 40% pump efficiency the lighter case fills **17** complete buckets but still moves **337.9 L**. At 35%, even a full store cannot finish a bucket, yet 296.8 L moves. A 0.1% hourly storage loss alone drops full buckets to 25. A 5 J release cost alone gives 36. Reducing charge transfer to 60% gives 23. A finer 128-segment calculation preserves the three base full counts.
- In the same two test years, 77 full returns become 110 with a fixed solar collector or 128 with selective exposure. The latter accepts modelled solar heat when displaced and warm enough and shades reset liquid during warmth. It still delivers 37 complete buckets. Its assumed low-power cover uses 421 J externally over 527 changes and two years of standby. The fixed case delivers 369.84 L. Sunlight is synthetic. These runs track the control debit separately and offer no evidence that a cover pays for itself.
- A conventional powered pump doing the same lifting at 50% overall efficiency would require about **2.02 Wh** for all 37 buckets, or **2.52 Wh at 40%**, before standby, motor starting and line losses. A gravity drain could be simpler wherever a downhill path exists. There is no demonstrated advantage over either alternative.
- This is an energy-availability test. It assumes liquid when called, successful release, continuous adjustment of load, acceptable force and speed, no blockage, no head beyond the stated lift and negligible response delay. It does not demonstrate pumping rate, trigger reliability, safe equipment, site suitability or commercial value. There was no physical test.
