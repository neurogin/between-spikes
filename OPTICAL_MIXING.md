# Which cell leads when their light overlaps?

[Main study](README.md) · [Open the supplement](https://neurogin.github.io/between-spikes/optical-mixing.html) · [Annotated notebook](reproduce.ipynb) · [Supplementary tables](data/mixing/)

A microscope can collect light from several cells in the same region. If a neighbor contributes enough light, two voltage rhythms may appear closer together in time or even appear in the wrong order. Can a short calibration reveal how to separate the signals?

The [main experiment](METHODS.md) tests a forecast in individual cells. This supplement directly tests a timing measurement in groups of four. The two experiments share a family of model cells. They use different trials, camera models and outcomes.

## A three-minute walkthrough

1. **Start with Stable, 25% leakage and 100k signal.** The first shifted trial in the first field has a known leader. Cell 44 leads cell 45 by 1.46 ms. Their measured order reverses after mixing and noise (−1.92 ms). Coded calibration restores the sign (+0.90 ms) but underestimates the shift. We chose this example after inspecting the simulations.
2. **Check the group results.** Over 4,096 shifted trials the correct leader is identified 83.5% of the time before separation and 97.8% after coded calibration. Recognizing the sign is easier than detecting a shift against a calibrated null. That second test detects 51.4% of shifts at a measured 4.9% false alarm rate.
3. **Reduce the signal to 4k.** After coded separation, the fraction of shifted pairs mistaken for aligned pairs drops from 12.6% to 9.4%. Yet the fraction of truly aligned pairs recognized also falls, from 14.3% to 10.7%. Mean absolute timing error rises from 2.28 to 3.03 ms. Noise has made it harder to recognize any coincidence.
4. **Return to 100k and try Drift, then Spillover.** The live recording is identical across these three 25% leakage cases. The calibration changes. Underestimating the spread pulls the mean lag toward zero. Unexpected spillover during calibration can push the estimate too far in the other direction.

## What counts as a timing difference?

The controlled experiment uses waveforms from 20 simulated mitral cell profiles (28–47). The model adapts [Rubin and Cleland (2006)](https://doi.org/10.1152/jn.00264.2006), [ModelDB 64296](https://modeldb.science/64296). See [third-party credits](THIRD_PARTY.md).

Each of 128 simulated fields contains four distinct profiles. Profiles can recur in other fields. For the controlled test, we replay the first 20 harmonics of each cell’s voltage waveform at a common 20 Hz fundamental. We impose zero lag or a shift of ±1.46 ms on the first two cells. The direction is balanced, and the other two cells have independent random phases. The imposed shift serves as a known reference. Its magnitude is a simulation choice.

Each window spans two cycles, sampled in 100 frames of 1 ms each. We compare the phases of the 20 Hz components over the full window. A full cycle lasts 50 ms. Divide the phase difference in radians by 2π and multiply by 50 ms to obtain a signed lag within ±25 ms. Positive means A leads B. Using all 100 samples permits estimates finer than one frame under these assumptions. The measured quantity is the timing of a rhythm. Peak times, spike delays and conduction times can differ.

### Four ways to read the same recording

| Method | What the software knows |
| --- | --- |
| Mixed | It reads each of four regions directly. |
| Coded | Eight calibration frames illuminate combinations of cells using balanced Walsh patterns. Each cell is on in four slots. |
| One at a time | Eight calibration frames illuminate each cell twice, at twice the coded peak intensity. Total illumination per cell and calibration time match the coded design. |
| Known mixing | The software receives the exact mixing matrix. The camera still adds noise. |

Each field has a new calibration and relative cell brightnesses from 0.7 to 1.3. All four cells are recorded together under uniform illumination after calibration. The two estimated calibrations use least squares and clip negative contributions to zero. The three corrected methods apply the inverse matrix to the same centered four-region time series. This can amplify noise. The direct mixed measurement has no calibration overhead.

At the reference setting, coded calibration reduces absolute timing error by 0.375 ms compared with the mixed signal. The paired 95% simulation interval for the reduction is 0.338 to 0.413 ms. Coded minus sequential error is +0.00115 ms (−0.00008 to +0.00245 ms). These simulations support calibration. They show no clear timing advantage for coding over sequential illumination at this setting.

### Camera and calibration assumptions

- Four regions form a square. Let L be the fraction of a cell’s light collected outside its own region and p = √(1 − L). The intended region receives p², each adjacent region receives p(1 − p) and the diagonal receives (1 − p)². No pixel-level movie is rendered.
- The signal setting gives expected detected photoelectrons per nominal cell per 1 ms frame before mixing. Counts have Poisson noise plus independent read noise of 12 photoelectrons RMS per region per frame. Background is 20% of the nominal signal. The reporter responds instantly and linearly at 0.5% fluorescence change per mV. We assume known background, selective illumination, constant voltage during calibration, no bleaching and stable collection within a window.
- Stable calibration crosses four signal levels (4k, 25k, 100k, 400k) with four leakage levels (0%, 10%, 25%, 40%). The eight additional cases use 25% recording leakage. Drift means calibration leakage was 17%. Spillover means 10% of excitation reached neighboring cells during calibration without the estimator accounting for it.
- The model omits motion within a recording, different indicator kinetics, correlated detector noise and changes in scattering during a window. A test in tissue would need simultaneous electrical references, checks for calibration drift and controls for light-induced activity.

## Understanding the scores

Every field contributes 32 shifted, 32 aligned and 64 additional aligned trials for threshold selection. Each comparison reuses the same underlying signals. The fields receive equal weight. Intervals resample 128 complete fields in pairs 4,000 times, conditional on the model bank, without adjustment for multiple tests.

- **Timing error** averages the absolute wrapped difference between measured and imposed lag. To average the signed lag across shifted trials, reverse the sign when B is the designated leader.
- **False synchrony** counts shifted trials within ±0.5 ms of zero. **True synchrony retained** uses the same criterion on aligned trials. This tolerance is an illustrative decision rule.
- **Shift detection** uses a different rule. For each field and method, take the 62nd smallest absolute lag among 64 additional aligned trials, with a numerical floor of 10⁻⁸ ms. Call a shift if the absolute lag exceeds this threshold. The nominal false alarm probability is 3/65, about 4.6%, under exchangeability with continuous estimates. We report the observed rate on separate aligned trials.

### Independent cells and camera noise

A separate test lets four uncoupled cells run at their own frequencies (18.16–21.56 Hz), starting at random phases with independent current noise (40 pA SD, 5 ms correlation time). The last 100 ms of each 200 ms run supply the data. Of 4,096 runs, 3,513 had no upward crossing of −10 mV in any cell during the run. We compare all six pairs in these windows with their clean 20 Hz phase differences. Mean cosine alignment is near zero for independent phases and approaches one for identical phases.

The optional covariance panel always uses 25% leakage. To estimate noise bias, propagate the diagonal matrix of regional noise variances through the separation matrix D as D diag(variance) Dᵀ and subtract it from the observed covariance. Average first across windows within each field and then across fields. Finally normalize to correlations. This differs from averaging each window’s correlation. A pooled estimate can look accurate even if some adjusted field matrices imply negative variance for a combination of signals. We report those failures. Pooling cannot fix a single trial’s lag.

## Data and reproducibility

Run `python tools/check_release.py` to verify both demos. Run `python tools/build_mixing.py` to refresh the supplement. Both commands use the Python 3.12 standard library. The final notebook section independently fits the lags, recomputes the reference field averages and resamples the paired error differences.

| File | Contents |
| --- | --- |
| [examples.json](data/mixing/examples.json) | First shifted trial in each of 24 settings. Centered waveforms in equivalent mV for the two target cells, rounded to six decimals, and signed lags computed before rounding. |
| [scores.csv](data/mixing/scores.csv) | 24 settings × five series, including clean voltage. The method keys are clean, raw, coded, single and oracle. |
| [reference_fields.csv](data/mixing/reference_fields.csv) | 128 field averages for each series at stable 25% leakage and 100k signal. |
| [comparisons.csv](data/mixing/comparisons.csv) | Paired differences in mean absolute error and 95% percentile intervals for coded minus mixed and coded minus sequential calibration. |
| [covariance.csv](data/mixing/covariance.csv) | Pooled correlations and counts of invalid field matrices for independent and aligned pairs at 25% leakage. |

The tables use milliseconds for lag, mae and native_mae, percentages for false_sync, true_sync, lead, power and far, and unitless values for native_align and native_corr. The 24 conditions reuse simulated trials. These files contain saved results and selected waveforms from the December 2026 four-cell study. They support checking the displayed values. Regenerating all trials would require the full voltage bank and optical simulator. See [reuse terms](REUSE.md).
