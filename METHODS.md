# How the simulations were scored

[Overview](README.md) · [Analysis notebook](reproduce.ipynb) · [Data](data/)

All results come from simulated somatic voltages. We use **readability** for the accuracy of a particular decoder. It is a graded measure. We apply no threshold to declare that a trace is present or absent.

| Demo step | What we use | What we measure |
| --- | --- | --- |
| 1 · Read the trace | A single late voltage window | How often the decoder identifies input order on held-out trials |
| 2 · Test the timing hypothesis | Quiet and uncued control simulations at each delay | Predicted versus observed phase contrast, then how well the product ranks settings by readability |
| 3 · Forecast readability | Settings alone or repeated early recordings | Error in a separate model’s forecast of mean later decoding accuracy |
| 4 · Test the camera | A simulated camera observing only the early window | Share of the electrical forecast gain retained relative to the final voltage and slope |

The timing product in step 2 is a proposed explanation. The models in steps 3 and 4 do not receive that product as an input. We assess a particular forecasting task. Direct recovery of the original phase contrast from a movie requires a separate test.

The notebook recomputes summary statistics and figures from saved scores. The browser uses a copy of the results embedded by [the build script](tools/build_demo.py). This release omits the underlying simulator, trial arrays and fitted models. It cannot regenerate individual trials or refit the decoders.

### A separate experiment with four cells

The [optical-mixing supplement](OPTICAL_MIXING.md) tests the direction and size of a known phase offset when four simulated cells share a field. It uses a different camera model and a separate set of trials. The single-cell forecasts and their 89.5% retention estimate use only the experiment described below.

## What counts as a cell?

A cell is a parameter profile in a single family of four-compartment olfactory bulb mitral cell models. The simulations adapt [Rubin and Cleland (2006), ModelDB 64296](https://modeldb.science/64296), *Dynamical mechanisms of odor processing in olfactory bulb mitral cells*. Profiles vary dendritic persistent sodium and potassium conductances and membrane capacitance. We selected profiles with stable spontaneous oscillations, at least 1 mV peak-to-peak and no spikes during screening. Stimulated trials can include spikes.

The early forecast used 28 development profiles (0–27) and 20 held-out profiles (28–47). The CSVs cover the latter. Every profile had new trials. Performance on this selected model family does not establish performance in animals.

## What happened on each trial?

1. Start at a random phase of the spontaneous oscillation. Simulate 250 ms of settling, then 130 ms of synaptic drive. The integration step is 0.025 ms. Background current has a 5 ms correlation time and a standard deviation (SD) of 10 pA during these two periods.
2. Exchange the order of two input sites. The later cue starts 60 ms before the drive ends. The local cue triggers excitation and inhibition. Both cues contribute unequally to lateral inhibition. Reversing the order also changes how recently the local site was stimulated.
3. Set time zero at the **end of the drive**. Change the background current SD to the chosen value. At each trial index, reuse the same starting state, standardized current fluctuations and synaptic delays across orders and conditions within a profile.
4. Collect **64 pairs** of early trials per condition. On a separate **128 pairs**, score the later readouts. Each pair contains one trial of each order.

| Cue spacing | Synaptic conductance multiplier | Current SD after the drive | Conditions per profile |
| --- | --- | --- | --- |
| 25 ms, primary | 0.25, 0.5, 1, 2, 4, 8 | 10, 40, 100 pA | 18 |
| 10 ms, secondary | 0.5, 2, 8 | 40 pA | 3 |

Only test profiles received the 10 ms conditions. The change in settings limits what this comparison can tell us about cue spacing alone. Scaling a conductance multiplier and a current SD together does not hold the biological signal-to-noise ratio fixed.

## 1 · Read the trace

A linear ridge classifier sees 48 voltage samples at 1 ms intervals ending at either 500 or 1,000 ms. We fit it separately for each profile, condition and delay. Four balanced folds keep each pair together. Each fold uses 96 pairs for training and 32 for testing. Training data determine the mean waveform and a shared root-mean-square scale. The ridge penalty is 0.01 times the number of training examples, with order labels −1 and +1.

**Accuracy** is the percentage of correctly classified held-out examples across folds. Chance is 50%. The decoder can use waveform shape and spikes. It learns within a profile. The early forecaster below must generalize across profiles.

## 2 · Test the timing hypothesis

Fit a sine, cosine and constant to each 48 ms window at the profile's natural frequency. Represent the fitted phase by a point on a unit circle. A tightly clustered set of points has a long mean vector. Widely scattered phases tend to cancel.

- **Separation, E.** Present each input order without noise, using the mean stimulus and 32 evenly spaced starting phases. Measure half the distance between the two mean phase vectors.
- **Reliability, R.** Use 128 evenly spaced starts with noise and no cues. Subtract each starting phase and measure the length of the mean phase-advance vector.
- **Predicted contrast, S = E × R.** Compare this score with the observed contrast from independent noisy cue trials, using the same half-distance as for E. All four scores range from 0 to 1. A contrast of 0.75 does not mean 75% accuracy.

For each profile and delay, calculate Spearman rank correlation across the 18 primary conditions between each score and decoding accuracy. Average the two correlations within each profile, then average across profiles. The product’s mean correlation is **0.863**. Ranking by the drive multiplier divided by background current SD gives 0.755. This simple ratio differs from the fitted two-input model below. The two opening examples and the largest one-second contrast error were selected after inspecting the results.

A separate exploratory comparison averages the two delays **before** ranking. The product (0.882) and a predictor trained on gain and noise alone (0.875) perform similarly. This comparison asks how much the calibrations add beyond knowledge of the settings.

## 3 · Forecast readability

The target is the mean of the two later decoding accuracies for one profile and condition. The early forecaster receives 64 labeled examples per order from 150 to 250 ms. The electrical reference samples at 4 kHz. It preserves simulated current fluctuations.

Each trial contributes 19 features including voltage level, slope, variability, extrema, five time bins and a fixed 20 Hz harmonic. We summarize each feature across repeats using means, standard deviations, absolute differences between orders and scaled differences. Two more features summarize phase contrast and concentration. The full model receives no profile identity, intrinsic frequency, gain or current SD. It estimates condition-level accuracy from repeated examples and does not classify individual early trials.

Each feature set uses a separate ensemble of 128 extremely randomized trees (minimum leaf size 4, feature fraction 0.8, seed 43912). The main comparison uses **mean absolute error (MAE)** in percentage points. Lower is better.

| Early information at 25 ms cue spacing | MAE |
| --- | ---: |
| Voltage averaged over the final 2 ms and its slope from the preceding 2 ms | 4.721 |
| Endpoint features, waveform statistics and five time bins, excluding explicit harmonic features | 3.119 |
| Full 100 ms feature set | 2.996 |

The middle control is exploratory. Its performance leaves the specific contribution of precise phase unresolved. At 10 ms spacing the full model's advantage over the endpoint is 0.24 points (95% interval −0.51 to 0.98). Intervals use 5,000 paired resamples of the 20 test profiles with replacement, conditional on the training set. Exploratory comparisons have no multiplicity adjustment.

### Why compare against stimulus settings alone?

The settings-only model uses the stimulus gain and background current SD. It receives neither profile identity nor any voltage data. At a given setting it must give every cell the same answer. Averaging across delays before ranking tests the order of conditions within each profile. In contrast, MAE measures how close the forecast comes to each profile’s actual accuracy. Good rankings can coexist with poor estimates of the absolute values.

For the exploratory comparison at 25 ms, let each of the 360 profile–condition pairs contribute one absolute error. There are 18 settings per profile. The settings-only MAE was 5.201 points. A simulated camera at 200 frames/s and 1 mV per frame gave 3.177 points. The reduction is 2.024 points, or 38.9% of the settings-only error, using unrounded values. Mean error decreased in 18 of 20 profiles. The paired 95% interval for the reduction in points is 1.336 to 2.803, resampling profiles with the fitted models held fixed.

Both percentages use mean absolute errors in percentage points. The denominator changes with the question.

| Comparison | Calculation at 200 fps and 1 mV | What a value of 100% would mean |
| --- | --- | --- |
| Reduction in error relative to stimulus settings | (5.201 − 3.177) ÷ 5.201 ≈ 38.9% | Zero camera forecast error |
| Electrical forecast gain retained relative to the endpoint | (4.721 − 3.177) ÷ (4.721 − 2.996) ≈ 89.5% | Camera and full electrical forecasts have equal mean errors |

Here **endpoint** means the last voltage and slope of the early electrical record. We compute ratios from unrounded values. Neither comparison directly measures recovery of the timing contrast in step 2.

## 4 · Test the camera

Average the early voltage over each frame exposure, then add independent Gaussian measurement error in equivalent mV per frame. Fit a separate model at each of 25 settings. Keep the later electrical target and the clean electrical endpoint baseline fixed.

**Gain retained (%) = 100 × (endpoint MAE − camera MAE) / (endpoint MAE − full electrical MAE)**

This aggregate ratio uses all 360 cases at 25 ms spacing, including those of profile 44. For 200 frames/s and 1 mV it is (4.721 − 3.177) / (4.721 − 2.996) ≈ 89.5%. The percentage measures the share of the improvement in forecast error. It does not count cells. Each camera setting has its own fitted model. The proxy omits pixels, motion, sensor kinetics and photon constraints.

### How does the per-profile count work?

1. For one profile, average absolute errors across its 18 settings separately for the electrical endpoint, full electrical record and each camera model.
2. Compute the **electrical gain** as endpoint MAE minus full electrical MAE. If it is zero or negative, mark the profile ineligible for every camera setting. This happens only for profile 44, whose average error rises from 4.906 to 5.742 points.
3. For each remaining profile compute the **camera gain** as endpoint MAE minus camera MAE. Divide by that profile’s electrical gain. Count ratios at least 0.80, using unrounded estimates.
4. Report eligible and excluded profiles. At 200 frames/s and 1 mV, 13 of 19 eligible profiles meet the threshold. At 4 mV, 2 of 19 meet it at 200 frames/s and 5 of 19 at 1,000 frames/s.

A negative ratio means that the camera performed worse than the electrical endpoint. Values above 100% occur when the camera model does better than the full electrical model in that sample. We retain those values. Ratios can become unstable for small positive denominators. This exploratory count uses positive point estimates alone. The 80% threshold is a proposed target. Individually simulated profiles cannot establish how many cells a microscope can image together.

### Worked example · Cell 42

We selected this profile after inspecting the results. Fix drive at 4× and the camera at 200 fps with 1 mV added noise. At 10 pA of background current noise the two delayed accuracies are 92.96875% and 96.484375%. Their mean is 94.7265625%. The camera forecast of 67.7843% misses by 26.94 percentage points. At 100 pA the delayed accuracies are 50.78125% and 49.21875%, averaging 50%. The camera forecast of 50.0292% misses by 0.03 points. A near-chance average describes this decoder and these trials.

The profile score uses **all 18 settings**. Its endpoint, full electrical and camera errors are 6.413508, 5.187766 and 5.194504 points. The ratio of improvements is 99.4503%, displayed as 99.5%. Settings alone have an error of 5.036660 points, so the same camera has 3.1% more error than that baseline. This demonstrates why a high share of electrical gain does not guarantee low error on every setting or superiority to a settings-only forecast.

## Validation in tissue

Pair electrode and optical recordings from the same cells. Fix the final local pulse and compare against isolated-pulse recovery, waveform and spike controls. First ask whether the movie preserves the electrode’s timing contrast directly. Include known shifts and unchanged signals to test misses and false alarms.

**Proposed signal extraction.** Use separate calibration recordings to identify pixels that track the electrode and moments at which small timing differences produce a measurable change. Fit the weighting rule on calibration data. Apply it to new movies without using their test electrode traces to set the weights. This step has yet to be tested. The released frame simulation contains no pixels.

Independently assess forecasts in new animals, using the same later electrical outcomes across methods. Compare pixel averaging, CellMincer and the proposed weighting of pixels and frames at equal light exposure. Specify a reliability criterion for the electrical gain before evaluating the movies. Report all tested cells, exclusions, counts meeting the target and the number recorded simultaneously. A first goal is to image four cells together. These are proposed experiments.

## Data dictionary and provenance

The source is the 28 December 2026 *Between Spikes* voltage analysis archive, `Between_Spikes_Voltage_Analysis.zip`, under `optical/out/`. The earlier recovery study supplied the adapted solver, rate tables and starting states.

| File | Fields and units |
| --- | --- |
| [product.csv](data/product.csv) and [forecasts.csv](data/forecasts.csv) | Shared key `cell` (profile ID), `gap` (ms), `gain` (multiplier), `sd` (current SD, pA). |
| [product.csv](data/product.csv) · 840 rows | Add `delay` (ms) to make the key unique. `accuracy` (%), `separation` (E), `stability` (R), `product` (S), `phase` (observed contrast), `strength_noise` (gain divided by current SD), `late_spike` (fraction of late windows with a sampled voltage above −10 mV, a screen that can miss spikes). |
| [forecasts.csv](data/forecasts.csv) · 420 rows | `target` and all predictions are percentages. `end` uses the electrical endpoint, `blocks` the coarse waveform control, `pred0` the full electrical record, `settings` gain and noise only, and `pred1` through `pred25` the camera settings. |
| [camera.csv](data/camera.csv) · 25 rows | `setting` is the numeric suffix in the forecast column, `fps` the frame rate and `noise` the added SD per frame in mV. |
| [traces.csv](data/traces.csv) · 400 rows | `ms` since drive cutoff, `one` and `two` mean voltages in mV for local cue first and second. This selected illustration uses profile 28, 25 ms spacing, **2× gain, 10 pA**, separate from the opening comparison. |

The product and trace tables come directly from the source outputs. The forecast table retains selected columns and adds `0_blocks` from `budget_predictions.csv` as `blocks`. We checked row alignment by matching `0_all_64_0` to `pred0` and `0_last_64_0` to `end` across all 420 rows. The camera key follows the grid in `against_endpoint.csv`.

See [third-party acknowledgments](THIRD_PARTY.md) for the source model and [reuse by component](REUSE.md) for the terms covering these files.
