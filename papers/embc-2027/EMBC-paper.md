# Can a Consumer EEG Headset Close the Loop on Emotion Regulation? Validating the Feedback Signal Before a Sham-Controlled Trial

**Ryan Jian**
Troy High School, Fullerton, CA, USA

*Full paper draft for IEEE EMBC 2027, 4-page full paper, due January 24, 2027. Every number is from Emotif docs/RESULTS.md (commit 319c6a4). Re-check each against the repository before submitting. The earlier decoding-focused version is kept as EMBC-paper-v1-decoding.*

---

**Abstract.** Closed-loop neurofeedback could teach people to regulate stress with a low-cost headset, but only if the signal fed back comes from the brain. On consumer EEG it often does not: frontal and temporal electrodes pick up facial muscle activity, and affect decoders can learn the stimulus instead of the state. We built Emotif Voyage, an open game in which the player sails a 360° sea built from their own brain state and clears stormy stages only by calming down; a brain-only stress estimate and a posterior-alpha relaxation control drive the world, and we validated each part of the feedback path on real recordings before running a trial. Within 17 people recorded with a 5-electrode Emotiv Insight, the brain-only output was higher during a stressor than during relaxing music in 13 of 17 (Wilcoxon p = 0.002, d<sub>z</sub> = 0.91) and could not decode recording order. Replaying 554 minutes of recordings through the full app loop, no world parameter driven by the brain-only decoder was predictable from facial activity in new people (all out-of-person R² < 0), against up to 0.34 for a standard cleaned decoder. A genuine alpha increase produced the relaxation command in 95% of injected epochs, while face artifacts removed commands rather than adding them. Two limits shaped the design: valence decoders recognized the game rather than the emotion, so the loop uses stress and alpha only, and natural alpha fluctuations caused 1.2 unintended commands per minute. We describe the guide, mirror and sham trial that these checks make possible.

*Clinical relevance:* a regulation tool that rewards facial tension or stimulus identity would train the wrong behavior. The checks here give a minimum standard for consumer-EEG neurofeedback before it is tested on people.

---

## I. Introduction

Emotion regulation, the set of processes by which people influence which emotions they have and how they experience and express them [1], is a target of many mental-health interventions. Neurofeedback offers one route: a person sees a live representation of a brain signal and learns, through practice, to move it [2]. Consumer headsets now cost a few hundred dollars, which could put this kind of training within reach of students and clinics without a lab.

The difficulty is that a feedback loop trains whatever it measures. The electrodes of most consumer headsets sit over the frontalis and temporalis muscles, and electromyographic contamination of scalp EEG is broadband and strongest at exactly these sites [3]. Under neuromuscular paralysis, much of normal scalp EEG above 20 Hz disappears [4]. If the signal that drives the feedback is partly facial, a user can "regulate" by relaxing the jaw, and the tool will report success. A second problem comes from study design: when each emotion label is tied to one stimulus, a decoder can learn the stimulus, and block-design confounds of this kind inflate EEG results [5].

Neurofeedback systems are usually shown working, but the feedback signal itself is rarely audited, and a comparison with a control that ignores the brain is often missing. This paper does the auditing first. Our contributions are: (i) an open regulation game for the Emotiv Insight, with explicit guide, mirror, sham and yoked modes; (ii) evidence that its stress signal tracks a within-person stress shift on a 5-electrode headset without decoding time on task; (iii) a whole-loop replay that measures how much of the world the user sees is explained by the face; and (iv) a relaxation control tested against injected genuine and artifactual changes, with its false-command rate.

## II. System

### A. The regulation loop

Emotif Voyage is a browser game (screen or WebXR headset). The player stands on the deck of a ship whose sea, sky and weather are set by their decoded state. When a negative state holds for 2 s, the sea becomes a *stage*: a headwind slows the ship until a calm meter fills, which moves only while the player is calmer than a personal, adaptive bar, and a 6-breaths-per-minute pace runs through the swell. A logbook records seconds to clear each stage, so every session is a measured record of how fast the player regulates. Underneath, the Emotif engine streams EEG from an Emotiv headset (Insight, 5 electrodes; EPOC, 14). Every 0.25 s it takes a 2 s window, applies Artifact Subspace Reconstruction and a 200 µV amplitude gate, and computes two signals. The *state estimate* comes from a brain-only decoder: it computes simple face indices for each window (blink size from 0–3 Hz, power at 20–30 and 30–45 Hz, each relative to the person's median), regresses the EEG features on them with ridge regression fitted on training people, and decodes only the residual. The *relaxation control* compares posterior alpha with the person's baseline and issues relax or focus commands past a threshold of 0.7 with a 1 s dwell, hysteresis and a hold during extreme face activity. Both signals pass through Kalman smoothing and a director that moves the world at most 0.25 units per second, so the scene (cloud, storm, fog, colour saturation and a displayed weather) changes gradually.

### B. Feedback modes

*Mirror* shows the decoded state as it is (biofeedback). *Guide* shows the decoded state pulled toward a calm target by a fixed gain, so the world runs slightly ahead of the user toward calm. *Sham* drives the world from a seeded Ornstein–Uhlenbeck process that is unrelated to the brain; the seed is saved with the session. *Yoked* replays the decoded trace of an earlier real session, so a sham session has realistic pacing while its link to the present brain is cut. Each participant keeps one inner world across conditions, and world generation is locked during a session, so conditions differ only in how the brain drives the scene.

## III. Validation methods

### A. Data

An acute-stress set was recorded with a real Emotiv Insight under an approved IRB protocol: 17 people, a horror video and relaxing music, 2 s windows. GAMEEMO [6] (28 people, 14-channel EPOC, four 5-minute games) supplied a larger set for the whole-loop replay. The Fusion relaxation and concentration set (30 people, EPOC+, eyes-open rest, a picture puzzle and eyes closed over 2 days) tested what the relaxation control responds to.

### B. Stress tracking

For each held-out person we compared the mean decoder output during the stressor with the mean during music (Wilcoxon across people) and, as a control, asked whether the same decoder could tell the first recording from the second (200 recording-label permutations). A stress signal that only tracked time on task would pass the first test and fail the second.

### C. Whole-loop replay

Each held-out person's recording was replayed through the app's full loop, ported from the TypeScript source and matched to it within 10<sup>−15</sup>. For every world parameter we computed the out-of-person R² explained by an independent face measure (face indices averaged over the last 2, 8 and 30 s, with squares), against a permutation null that gave each recording another person's face series (200 permutations). We then injected 30 s epochs of blinks (100–200 µV), jaw clenches (10–40 µV) or a genuine alpha change (the 8–13 Hz component of every channel scaled ×2 or ×0.5) and measured how far the world moved compared with the same recording replayed clean.

### D. Relaxation control

We counted commands per minute in clean replays, the fraction of injected alpha epochs that produced the correct command, and commands added by artifacts. On Fusion we compared command rates during rest and during the puzzle at thresholds from 0.5 to 1.2.

## IV. Results

### A. The stress signal follows the person, not the clock

The brain-only output was higher during the stressor than during music in 13 of 17 people (Wilcoxon p = 0.002, d<sub>z</sub> = 0.91), including all 5 who heard the music second (Fig. 1). It did not decode recording order (0.510, permutation p 0.15). The standard cleaned decoder separated the conditions as often (14 of 17, p = 0.002) but also decoded order (0.548, p 0.030), so part of its "stress" was time on task. Its output was also more facial: R² of 0.24 from the face indices, against 0.12 for the brain-only decoder. Per 2 s window the brain-only decoder was near chance (0.522). Stress appeared as a slow shift within a person rather than a window-by-window readout, which suits a display that changes over tens of seconds.

![Stress within a person](fig_stress.png)

*Fig. 1. Horror minus music output per held-out person for three decoders on the 17-person Insight stress set; orange marks people who heard the music second.*

### B. The face does not drive the world

With the standard filter-only decoder, the face explained 0.42 of the valence and 0.44 of the arousal the app displayed in new people, more than per window (0.33 and 0.35), because the loop integrates slow differences in facial activity. Cleaning reduced this to 0.29 and 0.34. With the brain-only decoder, no world parameter was predictable from the face (all R² < 0, none above the permutation null), and the cleaned decoder's displayed valence was more face-explained than the brain-only decoder's in all 28 people (p = 7×10<sup>−9</sup>). Under 20 µV jaw clenches, the displayed weather changed 67% of the time with the filter-only decoder, 38% cleaned and 25% brain-only, while a genuine doubling of alpha changed it 61% of the time with the brain-only decoder (Fig. 2b). The brain-only loop is not insensitive; it is selective.

![Closed-loop replay](fig_closed_loop.png)

*Fig. 2. Whole-loop replay on GAMEEMO (top) and the Insight stress set (bottom). (a, d) Face share of each world parameter or decoder output. (b, e) World movement under injected face artifacts and genuine alpha changes. (c, f) Relaxation-control commands added by each injection.*

### C. The relaxation control responds to alpha, and faces suppress it

A genuine alpha increase produced the relax command in 95% of injected epochs and a decrease produced the focus command in 96%, against 29–30% of the same epochs replayed without injection; with 150 µV blinks on top, 85% (Fig. 2c). Face artifacts did not create commands. They removed them, because the gate and cleaning hold the control during contaminated windows (−1.06 commands per minute under 40 µV clenches). On the Insight layout, where only Pz is available, detection fell to 72–74%.

On Fusion, the control fired as often during eyes-open rest as during the puzzle (1.91 vs 1.97 per minute at the default threshold), and the match held at every threshold from 0.5 to 1.2. Closing the eyes raised posterior alpha (+0.27 log units; higher in 89 of 120 sessions). The control is therefore not a readout of mental effort. It reports a posterior-alpha change that the user can learn to produce, which is what a regulation trainer needs.

### D. What the loop does not use

Two findings set limits on the design. First, valence decoders trained on some GAMEEMO games and tested on other games with the same label contrast performed at chance (AUC 0.47–0.51; permutation p 0.58): they recognized the game, not the emotion. Valence trained on GAMEEMO also transferred the wrong way to the Insight stress set (horror rated more pleasant in 13 of 17). The regulation loop therefore drives the world from the stress estimate trained on Insight data and from the alpha control, not from a general valence axis. Second, in clean replays the control issued 1.2 unintended commands per minute (1.3 on the Insight) as natural alpha fluctuations crossed the threshold. A "steady control" setting at 0.9 cut unintended commands by 31% at the cost of hit rate, and a self-adapting threshold did worse than a fixed one at matched false-command rates, so the fixed threshold was kept.

## V. Planned trial

These checks make a fair test possible. In a 45-minute session, each participant completes an arithmetic stressor followed by closed-loop recovery under guide, mirror and sham, in counterbalanced order and blind to condition. The primary outcome is the fall in self-rated arousal (SAM) and in a 0–10 stress rating from stressor to recovery; the secondary outcome is mean decoded stress in the last 60 s of recovery. The single pre-registered primary test is guide versus sham, one-sided Wilcoxon signed-rank on the per-person difference in recovery; the Friedman test and Holm-corrected pairwise comparisons across all three modes are secondary. The Insight stress effect (d<sub>z</sub> = 0.91) would need 12 participants for 80% power, but pilot effects are optimistic. With 20, the primary test has 80% power for d<sub>z</sub> ≈ 0.60 (one-sided α = 0.05, allowing 95% Wilcoxon efficiency); detecting the same effect in all three Holm-corrected pairs would need about 28. Depressive symptoms (BDI-II) are recorded at intake as an exploratory moderator.

## VI. Discussion

A regulation trainer has to pass a harder test than an emotion classifier. A classifier whose output is largely facial still reports a plausible accuracy. A trainer whose output is largely facial teaches users to relax their face. On this platform the brain-only decoder removed the face from everything the user sees, the stress estimate tracked a within-person shift without tracking time, and the relaxation control responded to genuine alpha changes while artifacts only paused it.

The limits are real. The stress set is small (17 people) and its recordings are short. Artifacts were injected synthetically with idealized spatial patterns, and real EMG reaches below 20 Hz. The relaxation control's level was 24% face-explained even with the face hold, plausibly because posterior alpha rises when the eyes are still, so it is not face-independent in the way the state estimate is. Unintended commands at 1.2 per minute are a usability problem. And none of this shows that the feedback helps anyone regulate; only the sham-controlled trial can.

## VII. Conclusion

Before asking whether consumer-EEG feedback improves emotion regulation, one has to show that the feedback comes from the brain. Emotif's brain-only stress estimate and alpha control pass that check on real recordings, the valence axis does not and was dropped, and the remaining question goes to a guide, mirror and sham trial.

## Acknowledgment

The author thanks Mrs. Hanyin Silavong for advising. Code was developed with AI assistance, as described in the repository's docs/AI_USE.md.

*Ry: IEEE requires AI-generated text to be disclosed in the acknowledgments. Emotif's AI_USE.md currently says Claude was not used to write the abstract or poster. If you submit this drafted text, update both. Also confirm the IRB wording for the stress set and the planned trial.*

## References

[1] J. J. Gross, "The emerging field of emotion regulation: An integrative review," *Rev. Gen. Psychol.*, vol. 2, no. 3, pp. 271–299, 1998.

[2] R. Sitaram et al., "Closed-loop brain training: The science of neurofeedback," *Nat. Rev. Neurosci.*, vol. 18, no. 2, pp. 86–100, 2017.

[3] I. I. Goncharova, D. J. McFarland, T. M. Vaughan, and J. R. Wolpaw, "EMG contamination of EEG: Spectral and topographical characteristics," *Clin. Neurophysiol.*, vol. 114, no. 9, pp. 1580–1593, 2003.

[4] E. M. Whitham et al., "Scalp electrical recording during paralysis: Quantitative evidence that EEG frequencies above 20 Hz are contaminated by EMG," *Clin. Neurophysiol.*, vol. 118, no. 8, pp. 1877–1888, 2007.

[5] R. Li et al., "The perils and pitfalls of block design for EEG classification experiments," *IEEE Trans. Pattern Anal. Mach. Intell.*, vol. 43, no. 1, pp. 316–333, 2021.

[6] T. B. Alakus, M. Gonen, and I. Turkoglu, "Database for an emotion recognition system based on EEG signals and various computer games – GAMEEMO," *Biomed. Signal Process. Control*, vol. 60, p. 101951, 2020.
