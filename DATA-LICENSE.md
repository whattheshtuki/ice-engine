# Data credits and terms

The [MIT licence](LICENSE) covers the original software and written documentation. The following sources and results have separate terms.

## Weather

© SMHI. [SMHI open data terms](https://www.smhi.se/data/om-smhis-data/villkor-for-anvandning) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

We extracted accepted hourly air temperature readings for 2021–25 UTC from Luleå–Kallax and Stockholm–Observatoriekullen A, combined them into [one file](data/temperature.csv) and left gaps blank. The default model interpolates missing values. The [input ledger](data/README.md) links the source archives and details the changes. These observations retain their original licence.

## Study results

Our original contributions to the simulation tables in `results/`, their embedded copies in the viewers and the generated comparison chart are available under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). Credit WhatTheShtuki, identify this study, include the licence link and indicate changes. This applies only to our contributions. It places no additional restrictions on SMHI's observations or underlying facts.

## Published measurements and metadata

[Six lift measurements](data/lifts.csv) come from Habeebullah, Zaki and Akyurt (2003), Table 1. [Metadata](data/provenance.json) includes selected Crossref fields and archive digests. [Sources and limitations](docs/evidence.md) identify the papers, patents and comparisons. Third-party works, software and data retain their respective terms. The episode, source recordings and third-party illustrations are outside this distribution.
