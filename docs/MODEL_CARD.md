# Model card: Emotif brain-only decoder

## Model
- **Files:** `models/insight_brain.json` (valence, arousal, stress; the app's default for an Emotiv Insight) and
  `models/gameemo_brain.json` (valence, arousal). Format `emotif-model-v2`, built by `train.py --model brain`.
- **What it does:** estimates two slow emotional dimensions (valence, arousal) and acute stress from 2 s EEG windows, smoothed
  over about 30 s for display.
- **How:** filter, ASR (k = 20) and the learned artifact detector clean each window. Band power is pooled into 17 head regions.
  Live face indices (0–3 Hz eye component, 20–30 and 30–45 Hz power, relative to the person's median) and their squares are
  regressed out of the EEG features with ridge regression fitted on the training people. Logistic regression decodes what is left.
  Output probabilities are temperature-calibrated per head.
- **Version and date:** v2, trained 2026-10-21. MIT licence.

## Intended use
- Neurofeedback for relaxation practice and research on emotion regulation, on the user's own device.
- Research measurement of within-person change over minutes, judged against the person's own baseline.

## Not for
- Diagnosis, screening or triage of depression, anxiety, aggression or any other condition. Emotif is not a medical device and
  is never a screening tool (Section 4 of `docs/RESULTS.md` shows the trait screens fail when split by person).
- Judging a person's emotion from a single window, comparing people with each other, or any decision about a person.
- Lie detection, workplace or school monitoring, or use on anyone who has not chosen to use it.

## Training data
| Dataset | People | Headset | Labels |
|---|---|---|---|
| GAMEEMO (Alakus et al. 2020, CC BY 4.0) | 28 | Emotiv EPOC+, 14 ch | each game's intended emotion (not self-report) |
| Acute stress (Mane 2023, CC BY 4.0) | 17 | Emotiv Insight, 5 ch | horror video vs relaxing music, same person, same day |

45 people and 19,070 windows in `insight_brain.json`. Sources and download commands: `docs/DATASETS.md`.

## Evaluation (leave-one-person-out; balanced accuracy, chance 0.5)
| Test | Result | Source |
|---|---|---|
| GAMEEMO valence, 2 s / 30 s | 0.569 / 0.655 | `results/brain_gameemo_v2/` |
| GAMEEMO arousal, 2 s / 30 s | 0.564 / 0.642 | same |
| Share of output explained by the face (valence / arousal) | 0.06 / 0.09 (cleaned standard: 0.29 / 0.36) | same |
| Permutation test, recording-level shuffles | valence p = 0.0099 (100), arousal p = 0.0196 (50) | same |
| Acute stress, Insight, per window | 0.522, permutation p 0.090 | `results/states/stress.json` |
| Acute stress, within person, horror > music | 13 of 17 people, Wilcoxon p = 0.002 | same |
| Calibration error after temperature scaling (held out) | ECE 0.021 valence, 0.020 arousal, 0.065 stress | `models/insight_brain.json` |

`tests/test_headline.py` checks the stress row and the artifact audit against these files.

## Limits and known failure modes
- Accuracy on a new person is modest. Per window, stress is near chance; it shows as a person's slow shift, not window by window.
- GAMEEMO labels are the game's intended emotion, so part of the signal can be game identity (cross-game test, `docs/RESULTS.md`).
- Face removal is linear and quadratic: it cuts the face's share to 6–9%, it does not prove zero. Brain activity that moves with the
  face is removed too, so accuracy is a conservative estimate.
- Consumer headsets differ in fit and contact. Results come from Emotiv EPOC+ and Insight; Muse and OpenBCI use transferred models.
- Small samples (17 to 49 people per test) rule out large effects, not small ones. Results on clinical groups are untested.

## Ethics and privacy
EEG stays on the device. Nothing is uploaded; the optional local server runs on the user's own computer (`web/privacy.html`).
Any new human data needs IRB approval first. Simulation results elsewhere in the repo are labelled as simulation.
