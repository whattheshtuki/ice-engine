# Did it really only drop five times?

Yes, for one particular load and release rule. Five is the count of full 70 mm descents over five years. The model had many shorter opportunities to do work.

## Verify the weather and piston trace

The input is [SMHI’s corrected archive for Luleå–Kallax](https://opendata-download-metobs.smhi.se/api/version/1.0/parameter/1/station/162860/period/corrected-archive/data.csv). The [weather ledger](../data/README.md) specifies the station and licence. The audit checked the original archive against its stored SHA-256 and compared every accepted hourly reading and gap against the project CSV. In the 43,824 UTC hours of 2021–25, 184 readings were missing. Replacing linear interpolation with either the previous or the next available reading left the five-drop count unchanged.

In the interpolated series, **423 UTC days** contained temperatures both above and below zero. A brief dip can freeze a little water without starting a stroke. At the 20 MPa load, the equilibrium temperature is about −1.55 °C. It takes time to remove heat and build pressure. Many nights begin with some ice already in the cylinder. A long cold spell can exhaust the available stroke and then hold it there until a thaw.

The [audit](../ratchet_audit.py) uses the existing thermal solver and independently identifies turning points from piston position. It reconstructs work from the change in volume at constant load, checks against the solver integral, reserves the same losses, then compares integer tooth counts with the [ratchet model](../ratchet.py). This is a check of the calculation, without experimental validation of heat transfer, mechanical efficiency or service life.

| Step | Five-year result in the reference design |
|---|---:|
| Forward strokes followed by a return movement | 132 |
| Of those, full-length strokes | 19 |
| Strokes too short to catch a 1 mm tooth | 49 |
| Strokes advancing at least one tooth | 83 |
| Total whole-tooth advance before the height limit | 393 mm |
| Lost travel above the limit | 15 mm |
| Still stored after the final completed push | 28 mm |
| Released travel | 350 mm = **5 × 70 mm** |
| Electrical equivalent after conversion and release costs | **5.077 Wh** |

The first drop took 21 pushes. The [event log](../results/ratchet_events.csv) records releases on 12 January and 26 December 2022, 8 January and 6 December 2024, and 12 April 2025 UTC. The last outward push had yet to reverse at the end of 2025, so it is excluded. Even another nine millimetres on top of the stored 28 mm would fall short of a sixth drop. At a continuous 10 W, 5.077 Wh is about 30 minutes of light in total. A real generator’s operating power was never measured.

## Were we too conservative?

The comparison below keeps the same kilogram, pressure, 90% ice cutoff, losses, catch spacing and release height. The thin case reduces the effective distance for heat to travel through the water from 9 to 4 mm and increases the area. The fins are represented by raising the effective air heat-transfer coefficient from 8 to 14 W/(m² K). Both changes have unpriced hardware consequences.

| One-kilogram case | Full drops | Electrical equivalent after controls |
|---|---:|---:|
| Original, air only | 5 | 5.08 Wh |
| Original, fixed solar collector | 6 | 6.09 Wh |
| Original, controlled sun cover | 7 | 6.83 Wh |
| Thinner, air only | 8 | 8.12 Wh |
| Thinner with fins, air only | 11 | 11.17 Wh |
| Thinner with fins, fixed solar collector | 17 | 17.26 Wh |
| Thinner with fins, controlled sun cover | 18 | 18.00 Wh |

The sunshine is the optimistic [synthetic solar curve](model.md). Air temperatures come from observations. Clouds, snow cover and icing are unmeasured. The controlled case admits solar warmth when there is piston displacement and the estimated collector is warm enough. The model counts 1,129 changes for the thin finned cover. An assumed separate supply provides 5 µW continuously plus 0.2 J per change, or 0.282 Wh in all. This debit is subtracted in the table. No self-starting control system was demonstrated.

At 25%, 50% and 100% of the assumed solar gain, the original controlled case gives 5, 6 and 7 drops. The thin finned controlled version gives 12, 14 and 18. Its fixed equivalent gives 12, 14 and 17. Only at full assumed gain does automatic shading add a complete drop here. At half gain a fixed absorber gives the same count and avoids the control expense.

The original thermal geometry was conservative relative to the other cases. A passive catch with no leakage or standby and perfect isolation at the ice limit are optimistic. A finer 0.1 mm catch alone takes the baseline to six releases. Letting go after each advance yields **83 smaller drops** totalling 5.66 Wh under constant assumed efficiencies. That change in timing cannot supply 83 one-watt-hour bursts.

## Reproduce

Run `python ratchet_audit.py` after the standard study, then `python -m unittest discover -s tests`. The script always reads the tracked temperature CSV. It checks the source archive too when the matching local snapshot is present. [All 23 cases](../results/ratchet_audit.csv) include a higher-load comparison. The main four counts were unchanged at 64, 128 and 256 solver subdivisions. These are sensitivity tests on the same weather record. They do not establish the best possible design or predict field performance.
