# Acknowledgments and third-party notices

## Mitral cell model and simulation results

The simulations adapt the four-compartment olfactory bulb mitral cell model implemented by Daniel B. Rubin and shared through [ModelDB, accession 64296](https://modeldb.science/64296). We thank the authors and ModelDB for making the model available.

The tables, waveform examples and data embedded in both demos contain results from the *Between Spikes* simulations. The optical-mixing experiment draws its waveforms from the same family of mitral cell models. This release excludes the upstream model source and the adapted simulator. The CC0 dedication covers only the project’s rights in its own data. It grants no rights in the upstream model or third-party materials.

Following [ModelDB’s citation guidance](https://modeldb.science/howtocite), please credit both the model and the repository when using work derived from the model.

- Rubin DB, Cleland TA (2006). [Dynamical mechanisms of odor processing in olfactory bulb mitral cells](https://doi.org/10.1152/jn.00264.2006). *Journal of Neurophysiology*, 96.
- McDougal RA et al. (2017). [Twenty years of ModelDB and beyond: building essential modeling tools for the future of neuroscience](https://doi.org/10.1007/s10827-016-0623-7). *Journal of Computational Neuroscience*, 42, 1–10.

## Embedded fonts

Each offline demo embeds two font families under the [SIL Open Font License 1.1](https://openfontlicense.org/open-font-license-official-text/). The copyright notices and full license text appear in the source of [the main demo](docs/index.html) and [the supplement](docs/optical-mixing.html). Keep those notices with the fonts when redistributing the demo.

- DM Sans — Copyright 2014 [The DM Sans Project Authors](https://github.com/googlefonts/dm-fonts).
- Lora — Copyright 2011 [The Lora Project Authors](https://github.com/cyrealtype/Lora-Cyrillic), with Reserved Font Name “Lora”.

## Software and proposed comparisons

The notebook uses Python, NumPy, pandas, Matplotlib and Jupyter tools. Install the packages separately using [requirements.txt](requirements.txt). Each dependency retains its own license. Both interactive demos run in a browser without a Python installation.

[CellMincer](https://github.com/cellarium-ai/CellMincer) is a proposed comparison for future voltage movies. This release includes no CellMincer code, weights, data or benchmark results. References to third parties do not imply endorsement.
