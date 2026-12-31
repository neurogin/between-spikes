# Between Spikes

**A second later, can a neuron’s voltage still reveal which input came first?**

**Can an earlier recording tell us how readable that history will be?**

**How much of that forecasting ability survives voltage imaging?**

**When we image several neurons together, can we still trust their relative timing?**

Two simulated neurons can receive the same inputs yet differ in how clearly their voltage reveals the past. We test whether the timing and stability of a cell’s voltage rhythm help explain that difference.

The first demo asks which input arrived first. The second asks which cell’s voltage rhythm leads. We use different simulations to test each question.

### What we found

Across 20 held-out simulated mitral cells, a small timing shift in a steady rhythm could leave a clearer trace than a larger shift in one that drifted. With inputs 25 ms apart, we forecast mean decoding accuracy at 500 and 1,000 ms. Using repeated 100 ms voltage recordings instead of the last voltage and slope cut mean absolute error from **4.7 to 3.0 percentage points**.

A simulated camera at 200 frames per second with 1 mV of noise per frame retained **89.5% of the electrical forecast improvement overall**. Yet only **13 of 19 eligible cells** retained at least 80% of their own improvement. How many cells could a lab follow together at the same light exposure?

[**Launch the four-step demo**](https://neurogin.github.io/between-spikes/) · [**Explore optical mixing in four cells**](https://neurogin.github.io/between-spikes/optical-mixing.html) · [Annotated notebook](reproduce.ipynb) · [Methods and data](METHODS.md)

**Open either demo offline.** Choose the [forecast HTML file](docs/index.html) or the [optical-mixing HTML file](docs/optical-mixing.html), select **Download raw file** on GitHub and open the saved file in a browser. Each works on its own. Keep both files in the same folder to switch between them. All cells are simulated profiles from one model family. Paired recordings in living cells are proposed experiments.

## 1 · Read the trace

Two sites receive inputs 25 ms apart, in either order. On each test trial a decoder sees just 48 ms of voltage ending one second after stimulation stops. It guesses which input came first. **Readability** is the percentage of correct guesses on held-out trials. Chance is 50%.

Start with **cell 28**. If both input strength and background noise increase fourfold, does the order become easier to recover? Try **cell 33** next.

![One second after stimulation, the quieter setting wins for cell 28, 78.1% to 52.7%. The stronger, noisier setting wins for cell 33, 86.3% to 66.0%.](figures/two-cells.png)

The quieter setting won in 8 of 20 profiles. The stronger, noisier setting won in 12. We selected these examples after inspecting the results. Changing both factors together cannot isolate either effect.

The opening voltage plot in the demo illustrates **early averages** over 64 trials per order. The decoder works on **individual late trials**. Successful decoding tells us that voltage still carries evidence of the past. Waveform shape, spikes and the time since the last local input could all contribute.

## 2 · Test the timing hypothesis

Imagine that two input orders shift a cell’s rhythm to different points in its cycle. A small shift in a steady rhythm might outlast a large shift in one that drifts. We multiply two measurements from separate control simulations at each delay.

- **Separation** measures how differently the two orders shift the rhythm in quiet trials.
- **Reliability** measures how steadily the rhythm advances in noise without cues.

Their product predicts **timing contrast**, a score from 0 to 1 for how differently the phases cluster under the two input orders. Select **Show largest miss** at 1,000 ms. In cell 39 the predicted contrast was 0.757 and the observed contrast was 0.027. The decoder got 51.6% of trials right. A contrast of 0.757 does not mean 75.7% accuracy.

Does the product also rank the 18 settings by readability? Averaging rank correlations across two delays and 20 profiles gives **0.863** for the product, 0.440 for separation, 0.677 for reliability and 0.755 for drive divided by noise.

In a separate check, we averaged across delays *before* ranking. A model using only drive and noise nearly matched the timing product (0.875 versus 0.882). If the settings alone rank conditions this well, why record voltage?

## 3 · Forecast readability

**The decoder guesses which input came first. A separate model forecasts how often the decoder will be right.** For each input order the voltage models use 64 recordings from 150 to 250 ms after stimulation ends. We check each forecast against mean decoding accuracy at 500 and 1,000 ms on independent trials. We trained the forecasters on 28 profiles and tested them on 20 others.

Keep the drive at **4×** and background noise at **40 pA**. Reveal the forecasts and then the outcome.

| Forecast or outcome | Cell 28 | Cell 33 |
| --- | ---: | ---: |
| Stimulus settings alone | 68.9% | 68.9% |
| Early electrical voltage | 64.1% | 80.5% |
| Simulated camera at 200 fps and 1 mV | 66.9% | 83.9% |
| **Observed mean later accuracy** | **55.3%** | **89.1%** |

The settings alone give both cells the same forecast. Early voltage helps distinguish them, although the camera forecast still misses cell 28’s outcome by 11.6 percentage points. Cell 33’s 89.1% is the mean of 91.8% at 500 ms and 86.3% at one second.

## 4 · Test the camera

We average **only the early voltage** into frames and add measurement noise. Each camera setting gets its own fitted model. The later electrical trials stay fixed. This lets us compare forecasts against the same outcome.

### Why are there two percentages?

At 200 fps and 1 mV, the camera’s mean absolute forecast error is **3.177 percentage points** across all 360 cases. We use this same error to answer two questions.

| Question | Starting point | Result |
| --- | --- | --- |
| Does the camera help beyond knowing the stimulus settings? | Drive and background noise alone give 5.201 points of error. | **38.9% less error** · (5.201 − 3.177) ÷ 5.201 |
| How much of the electrical forecast gain survives? | The last voltage and slope give 4.721 points of error. The full electrical trace lowers it to 2.996. | **89.5% of the gain retained** · (4.721 − 3.177) ÷ (4.721 − 2.996) |

The second percentage measures how much of a reduction in forecast error survives. It does not measure the fraction of the original trace recovered, information in bits or direct optical recovery of phase.

### Try cell 42

In **Test the camera**, choose **Try cell 42**. This sets the camera to 200 fps and 1 mV. Hold the drive at 4× and compare three levels of background current noise.

| Noise in the cell | Settings alone | Electrical forecast | Camera forecast | Observed readability |
| --- | ---: | ---: | ---: | ---: |
| 10 pA | 85.7% | 70.6% | 67.8% | **94.7%** |
| 40 pA | 68.9% | 57.2% | 58.2% | **65.8%** |
| 100 pA | 51.4% | 49.9% | 50.0% | **50.0%** |

At 10 pA the camera forecast misses by 26.94 points. The electrical forecast already falls well short at 70.6%, so much of that error precedes imaging. At 100 pA the decoder averages chance performance, and the camera forecast misses by just 0.03 points before rounding. **A good forecast can predict that the trace will be hard to read.**

Across all 18 settings for cell 42, the camera retains **99.5%** of the electrical gain over the last voltage and slope. Yet settings alone give slightly less error than the camera for this cell (5.037 versus 5.195 points). Both can be true because the comparisons start from different baselines. We chose this illustration after inspecting the results. Across the full test set, the camera improved on settings alone in 18 of 20 profiles.

### How many cells meet the target?

Switch the grid to **Cell count**. Each tile compares one profile’s average errors across all 18 settings. The illustrative target is at least 80% of that profile’s electrical forecast gain.

At 200 fps, raising camera noise from 1 to 4 mV drops the count from **13 to 2 of 19**. At 1,000 fps and 4 mV, **5 of 19** meet the target.

![At 200 fps, raising measurement noise from 1 to 4 mV changes the count from 13 to 2 of 19. At 1,000 fps and 4 mV, 5 meet the target.](figures/profile-retention.png)

The aggregate uses all 20 profiles. Cell 44 had no positive electrical gain, leaving 19 eligible for the count. The profiles were simulated separately. The camera model varies frame rate and measurement noise independently, without a shared photon budget. These counts cannot establish how many cells a microscope can record at once.

**A good forecast can still leave an important question unanswered.**

In our simulations, coarse features of the voltage waveform recovered most of the forecast improvement. A camera could therefore preserve useful predictions even if it missed subtle differences in timing. For researchers studying how neurons coordinate, those differences may be the very signals they need. We designed a separate four-cell simulation to test whether we could recover those timing differences when light from several cells overlaps.

## Supplement · When imaging changes who appears to lead

We imposed a known phase offset on two voltage rhythms and let light from all four cells overlap. We measured the phase difference over 100 ms, even when neither cell spiked.

[**Open the optical-mixing demo**](https://neurogin.github.io/between-spikes/optical-mixing.html) · [How we tested timing](OPTICAL_MIXING.md)

In the opening trial, cell 44 led cell 45 by **1.46 ms**. After mixing and measurement noise, cell 45 appeared to lead by **1.92 ms**. Using a short, patterned illumination sequence to calibrate the overlap restored the correct order, with cell 44 ahead by **0.90 ms**. This example illustrates a reversal. The table summarizes 128 simulated fields with stable calibration, 25% leakage and 100,000 expected detected photoelectrons per nominal cell per 1 ms frame.

| Outcome | Mixed | Coded calibration | One cell at a time |
| --- | ---: | ---: | ---: |
| Mean absolute timing error | 0.943 ms | 0.568 ms | 0.567 ms |
| Shifted pairs mistaken for aligned pairs | 22.1% | 8.3% | 8.2% |
| Truly aligned pairs recognized | 34.4% | 52.3% | 52.1% |

We used 4,096 shifted and 4,096 aligned trials per setting. A pair counted as aligned within ±0.5 ms. Both calibration methods helped here, with no clear advantage for coding at matched total light dose. Try **4k** in the demo. At that lower signal, separation increased the timing error. An apparent drop in false synchrony can come at the cost of missing real synchrony.

The **89.5%** result above concerns forecasting in individually simulated cells. This supplement asks which cell leads when optical signals overlap. A lab would need to check both outcomes against electrodes before widening the field of view.

## From simulation to the microscope

### How could the software improve imaging?

Some pixels in a voltage movie may track the electrical recording more closely than others. A small shift in timing can also be easier to spot when voltage is rising or falling steeply than near a peak. We will test whether giving those pixels and frames more weight helps us recover useful signals from dimmer recordings. If it works, a lab could spread the same light across more neurons and still forecast which traces will be readable.

The current simulation tests the forecast after averaging voltage into frames and adding noise. Testing this signal extraction method requires real movies.

### What would count as progress?

Coarse waveform features gave 3.119 points of error, close to 2.996 for the full electrical trace. The smaller 10 ms cue-gap test showed an uncertain gain over the last voltage and slope. Whether precise phase is essential remains open.

1. **Test the mechanism.** Pair patch recordings and voltage movies in mouse olfactory bulb slices. Hold the final local pulse fixed. Check ordinary recovery, waveform and spike explanations. Test directly whether the movie preserves electrical timing contrast using known shifts and unchanged signals.
2. **Compare forecasts.** At equal light exposure, compare pixel averaging, CellMincer and proposed weighting of informative pixels and frames. Score every method against the same independent later electrical trials in new animals.
3. **Measure useful scale.** Specify a reliability criterion for electrical gain, report exclusions and count cells retaining at least 80% of that gain. The first simultaneous imaging goal is four cells.

### How many neurons can we reliably follow together?

We aim to develop open software that compares voltage movies with electrical recordings from the same neurons. Researchers could test how well their recordings preserve both individual neurons’ voltage dynamics and the timing relationships between cells. By comparing imaging and signal extraction methods at the same light exposure, labs could determine how many neurons they can follow while retaining the signals their experiments depend on.

## Reproduce the analysis

Use Python 3.12 in an isolated environment. From the repository root run

```sh
python -m pip install -r requirements.txt
python -m pip install jupyterlab
python -m jupyterlab reproduce.ipynb
```

Choose **Restart Kernel and Run All Cells**. The notebook recomputes the main statistics, intervals and five figures from [four CSV files](data/). Its optional final section checks the timing reversal and reference averages using the [supplementary data](data/mixing/). Both demos use saved simulation results. The neuron solver, full trial banks and fitted models are outside this release.

With standard Python 3.12, check both demos without installing the notebook dependencies.

```sh
python tools/check_release.py
```

To refresh the embedded data, run `python tools/build_demo.py` for the main demo and `python tools/build_mixing.py` for the supplement.

## Cite this version

Cruz, G. E. (2026). *Between Spikes — Predicting the trace of input order in simulated mitral cells* (Version 0.5.0) [Computer software]. Zenodo. [https://doi.org/10.5281/zenodo.25835171](https://doi.org/10.5281/zenodo.25835171)

## Credits and reuse

Georgina Estrella Cruz, PhD · [Citation](CITATION.cff) · [Third-party acknowledgments](THIRD_PARTY.md)

The simulations adapt [Rubin and Cleland’s mitral cell model (2006)](https://doi.org/10.1152/jn.00264.2006), shared through [ModelDB 64296](https://modeldb.science/64296). Please also cite [McDougal et al. (2017)](https://doi.org/10.1007/s10827-016-0623-7).

Original code is under [MIT](LICENSE), original numerical simulation data under [CC0 1.0](LICENSES/CC0-1.0.txt) and original text, protocols and figures under [CC BY 4.0](LICENSES/CC-BY-4.0.txt). See [reuse by component](REUSE.md) for the mixed files and embedded fonts.
