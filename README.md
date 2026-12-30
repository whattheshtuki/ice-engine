# Can ice generate electricity?

**What the Shtuki?** · A computational experiment by Paul with Astra (ChatGPT)

[Watch the eight-minute Ice Engine episode on YouTube](https://youtu.be/zgu81A5WKps)

I asked Astra if the push that splits a frozen pipe could spin a generator. In our model a kilogram of freezing water could lift **ten tonnes**. The catch was how far it moved. That **16 mm** lift stored just **0.43 Wh** before losses. What if we kept each little lift until we had enough for one big drop?

[Follow the episode](docs/episode.md) · [Check the physics](docs/model.md) · [History and evidence](docs/evidence.md) · [Weather and lift data](data/README.md)

## Try it in a browser

On GitHub choose **Code → Download ZIP**, extract it and open one of these files in your browser. GitHub's file view shows the source. The downloaded experiments run offline without Python, an account or an API key.

| Open locally | Try this | What to look for |
|---|---|---|
| [gearbox.html](gearbox.html) | At −3 °C for 12 hours, compare 13, 26 and 30 MPa. Then give 30 MPa twice as long. | A harder gear can leave less time to move. Try the hydraulic lift below the graph. |
| [ratchet.html](ratchet.html) | Step through the eighth push in the cold example. Switch to Luleå and try 1 mm and 0.1 mm teeth. | The same weather gives five or six full drops in five years. |
| [explorer.html](explorer.html) | Choose a site, select **Best within limits**, then raise the standby draw. Try the flywheel and solar cover below. | A tiny continuous cost can consume the entire annual output. |

The pages use saved simulation results. The explorer covers **2,304 designs in five environments**. It adjusts standby consumption, flywheel drag and cover costs in the browser. Its four-module option has 1 kg of water in total. The 24 kg hydraulic experiment below has its own model.

## What could we actually use?

The best Luleå design within our assumed pressure, cost and wear limits averaged **3.94 Wh of net electricity per year** for 1 kg of water. A different model used the movement directly. With a 250 J store and a 50% efficient mechanical pump, it could lift 37 ten-litre buckets by one metre in two years, if the water were there. At a hypothetical $1/kWh, a 40% efficient electric pump would need about **a quarter of a cent** of electricity for the same lifts.

Would you trust the 37-bucket result? Change the mechanical pump efficiency to 40% and the same design finishes **17** full buckets. Including partial lifts, the total falls from 370 to about 338 litres. We found no convincing economic case for generating electricity. A latch that records a freeze is a more interesting possibility to investigate.

![A model of 24 cells sharing a store. With zero storage leakage, hydraulics delivered more shaft work but only one more complete fill than the coarse ratchet.](media/accumulator-results.png)

[Read the hydraulic comparison](docs/accumulator.md) · [Inspect all fill counts](results/accumulator_duty.csv) · [Explore alternative uses](docs/edge-cases.md)

## Recalculate it

Use Python 3.12 in a terminal in the extracted folder. The first run compiles some numerical routines. Once dependencies are installed, the calculations work offline. The quick replay uses the weather inputs and the solver directly.

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe reproduce.py
.\.venv\Scripts\python.exe reproduce.py --pitch-mm 0.1 --pump-efficiency 0.4
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

**macOS or Linux**

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python reproduce.py
.venv/bin/python reproduce.py --pitch-mm 0.1 --pump-efficiency 0.4
.venv/bin/python -m unittest discover -s tests
```

For the **full study**, run the same Python executable with `reproduce.py --full`. Each run creates a fresh subfolder under `runs/`, starts with empty results and rebuilds all 45 CSV and JSON files, three interactive pages and the comparison chart. The reference outputs stay intact. Individual scripts run directly in this folder will replace their corresponding outputs.

The [replay script](reproduce.py) lists the stages in order, beginning with [published checks](benchmark.py). The [main sweep](study.py) includes a separate seeded search and [later-year test](results/heldout.csv). The [model notes](docs/model.md) document the loss assumptions and energy checks. The original environment used Python 3.12.10 on Windows. Library and platform differences can affect rounding and close rankings.

## Can you improve the result?

Try a different release rule or heat-transfer assumption. Share a reproducible case in a GitHub issue with the input file, parameters, calculation, units and result. Please include the reset and standby costs, the weather interval and the comparison you used. A result that makes the idea look worse is useful too.

This is a computer study. We built and tested no hardware. The calculations establish neither safe operating conditions nor the lifetime, reliability or cost of a physical machine. The [source review](docs/evidence.md) distinguishes reported observations from recalculations and model predictions.

Paul posed the questions and directed the experiment. Astra helped with research, code, tests and writing. Original code and documentation use the [MIT licence](LICENSE). See [data credits and terms](DATA-LICENSE.md) for our results, © SMHI temperatures and published observations.
