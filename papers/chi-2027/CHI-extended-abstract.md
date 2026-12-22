# Emotif Voyage: A Brain-Driven World for Practicing Emotion Regulation, with a Feedback Signal Checked Against the Face

**Ryan Jian**
Troy High School, Fullerton, California, USA

*CHI 2027 Poster / Interactive Demo extended abstract draft, due January 21, 2027. Use the ACM CHI Extended Abstracts template (check the 2027 page limit). Every number is from Emotif docs/RESULTS.md, sections 3c, 3f and 5.*

---

**Abstract.** Learning to calm down after stress is a skill, and neurofeedback lets people practice it by watching a live picture of their own brain state. Consumer EEG makes this cheap, but its electrodes sit over the muscles of the forehead and jaw, so a calming world can end up rewarding a relaxed face instead of a calmer brain. We present Emotif Voyage, an open, browser-based sailing world for emotion-regulation practice: its light, weather, sea and pace follow a brain-only estimate of the user's state, a posterior-alpha control lets the user steer deliberately toward calm, and a guide mode pulls the world gently toward calm ahead of the user. Before testing it on people, we audited what actually drives the world. Replaying 554 minutes of real EEG from 28 people through the complete loop, facial activity explained 29–44% of what a standard decoder's world displays, while with the brain-only decoder no displayed parameter could be predicted from the face in new people. Injected jaw clenches moved the standard world about three times as much as the brain-only world, while a genuine change in alpha rhythm moved both equally. Voyage also includes sham and yoked-sham modes, so a regulation study can separate the effect of a brain-responsive world from the effect of a world that merely moves.

**CCS Concepts:** Human-centered computing → Interactive systems and tools; Applied computing → Life and medical sciences.
**Keywords:** emotion regulation, neurofeedback, brain–computer interface, EEG, stress recovery, sham control

---

## 1 Introduction

Recovering from stress is a skill that can be practiced, and worlds that change with a user's brain state offer one way to practice it: the user sees their state in the scene and learns what moves it toward calm. Most such worlds are built on consumer EEG, whose electrodes sit on the forehead and around the ears. At those sites, muscle activity from the face and jaw is broadband and large compared with cortical signal [1], and much of the scalp signal above 20 Hz is muscle [2]. Facial expressions also change with emotion. A world that seems to reward a calmer mind may be rewarding a relaxed face.

This matters for regulation practice in two ways. First, users learn whatever the system rewards; if unclenching the jaw clears the sky, users will learn to manage their face rather than their state. Second, evaluation becomes ambiguous: a positive effect of a "brain-responsive" world could come from feedback about facial tension, or from the novelty of a world that moves at all.

We contribute (1) Emotif Voyage, an open world for emotion-regulation practice with a brain-only decoder, a deliberate calm control and four director modes, including a guide mode and a yoked sham; and (2) a closed-loop audit that replays real recordings through the entire system and measures how much of what the user sees is explained by facial activity.

## 2 The System

**Signal path.** Voyage runs in a web browser and reads headsets directly (Emotiv, Muse, OpenBCI) or through a local server supporting BrainFlow boards and Lab Streaming Layer. Each 2-second window, updated every 0.25 s, passes through filtering, artifact subspace reconstruction, an amplitude gate and a learned artifact detector, then a decoder that outputs valence and arousal. A Kalman filter smooths the output, which a director maps to the world.

**Brain-only decoding.** For every window, Voyage computes three facial indices per electrode (blink size and jaw-muscle power in two bands, each relative to the person's median) and subtracts from the EEG features everything these indices and their squares predict, with coefficients learned on training data. On GAMEEMO (28 people, leave-one-person-out), this reduces the share of the decoder's output explained by an independent face measure from 0.29–0.36 to 0.06–0.09, while keeping accuracy above chance [3]. If facial activity exceeds anything seen in training, the decoder holds its last value rather than guessing.

**World.** The decoded state sets light, colour saturation, cloud, fog, storm, wind and the ship's pace in an endless procedurally generated sea. A separate focus/relax control, based on posterior alpha, lets the user act deliberately: sustained focus brings the ship ashore and walks the explorer forward. The world is limited to at most one flash per second, and an accessibility layer provides screen-reader state announcements, keyboard control and a sound display of the state.

**Director modes.** *Mirror* shows the decoded state. *Guide* pulls the shown state toward a target, such as calm. *Sham* follows a seeded random trajectory unrelated to the brain. *Yoked* replays the decoded trace of an earlier real session, so the sham has the same pacing, gate openings and control events as a real session; only the link to the present brain is cut. Conditions can be counterbalanced and hidden from the participant.

## 3 Closed-Loop Audit

**Method.** Each held-out person's real recording was replayed through the complete loop, using code ported from the app and checked against it to within 10⁻¹⁵: windowing, amplitude gate, decoder, smoothing, director, world slew and displayed weather. We used GAMEEMO [4] (28 people, 14-channel Emotiv, 554 minutes, models fitted on the other 27 people) and an acute-stress set recorded on an Emotiv Insight (17 people, 97 minutes). For each displayed world parameter we computed the out-of-person R² from an independent face measure (the audit's facial indices averaged causally over 2, 8 and 30 s), with permutation tests that pair each recording with another person's face history. We then injected synthetic blinks, jaw clenches and genuine alpha changes into the recordings and compared the world against the same recording replayed clean.

**Face share of the world.** With the standard decoder (filter only), facial activity explained 0.42 of the displayed valence, 0.44 of displayed arousal and 0.43 of colour saturation (all p = 0.005). Cleaning reduced these to 0.29–0.34. With the brain-only decoder, no displayed world parameter was predictable from the face in new people (all R² < 0, none above the permutation null), and the displayed valence and saturation were less face-driven than under the cleaned decoder in all 28 people (p = 7 × 10⁻⁹). Smoothing increased the face share of the standard decoders, because facial behaviour differs between whole games and the loop integrates it (Fig. 1a).

![Closed loop audit](fig_closed_loop.png)

*Fig. 1. Closed-loop audit. (a) Share of each displayed world parameter explained by the face in new people. (b) How far the shown state moves when artifacts or genuine alpha changes are injected; numbers give the percentage of time the displayed weather differs from a clean replay. (c) Commands per minute added to the focus/relax control. (d–f) The same on 17 Emotiv Insight recordings.*

**Injected artifacts.** A 20 µV jaw clench moved the shown state by 0.46 under the filter-only decoder, 0.21 cleaned and 0.16 brain-only, and changed the displayed weather 67%, 38% and 25% of the time (Fig. 1b). A genuine doubling of alpha moved all three similarly (0.19–0.23; weather changed 57–61% of the time), so the brain-only world is not simply unresponsive. Per unit of world movement, the ratio of jaw-driven to alpha-driven movement fell from 2.4 (filter only) to 0.7 (brain-only).

**Deliberate control.** Facial artifacts did not create false focus/relax commands; they removed commands, because the gate and detector hold the control. Genuine alpha changes produced the intended command in 95–96% of injected 30-s epochs, against 29–30% without injection. However, on clean recordings the control issued 1.2 unintended commands per minute, and a later replication found it fired as often during eyes-open rest as during a puzzle. In Voyage, focus is therefore treated as a skill the player learns with feedback, not as a measure of effort.

**Real-time operation.** On real recordings, the browser decodes a window in 0.58–0.64 ms (99th percentile ≤ 4.9 ms), running 194–348× faster than real time. Total latency is dominated by the 313-ms look-ahead of artifact repair and the 2-s analysis window.

## 4 Demo

Visitors wear a consumer headset. After a 60-second calibration they sail through a brief storm and then try to bring the sea back to calm in guide mode, using slow breathing or any strategy they like, for about 90 seconds in all, while the live EEG trace, facial indices and decoded state are shown beside the world. The table also offers a "clench test": visitors clench their jaw and watch the standard decoder's state jump while the brain-only decoder holds. The demo needs a laptop, a headset, one power outlet and a small table.

## 5 Limitations and Future Work

The audit uses synthetic artifacts with fixed spatial patterns and replays recordings rather than live users. GAMEEMO's labels are the intended emotion of each game, and decoders on that dataset largely recognize the game rather than the emotion [3]; Voyage therefore makes no claim that it reads emotion in general, and the shipped decoder is a demonstration. The next step is the regulation study the system was built for: a within-subject comparison of guide, mirror and sham recovery after a mild arithmetic stressor, with the fall in self-rated arousal and stress as the primary outcome, to test whether a brain-responsive world helps people calm down more than a world that only appears to respond.

## Acknowledgments

The author thanks Mrs. Hanyin Silavong for advising. Code was developed with AI assistance, as described in the repository's docs/AI_USE.md.

*Ry: ACM policy also asks for disclosure of AI-generated text. Update this line and AI_USE.md to match how this draft was produced.*

## References

[1] Irina I. Goncharova, Dennis J. McFarland, Theresa M. Vaughan, and Jonathan R. Wolpaw. 2003. EMG contamination of EEG: spectral and topographical characteristics. *Clinical Neurophysiology* 114, 9, 1580–1593. https://doi.org/10.1016/s1388-2457(03)00093-2

[2] Emma M. Whitham et al. 2007. Scalp electrical recording during paralysis: quantitative evidence that EEG frequencies above 20 Hz are contaminated by EMG. *Clinical Neurophysiology* 118, 8, 1877–1888. https://doi.org/10.1016/j.clinph.2007.04.027

[3] Ryan Jian. 2026. Emotif: results. GitHub repository RJ2020bro/emotif, docs/RESULTS.md.

[4] Talha Burak Alakus, Murat Gonen, and Ibrahim Turkoglu. 2020. Database for an emotion recognition system based on EEG signals and various computer games – GAMEEMO. *Biomedical Signal Processing and Control* 60, 101951. https://doi.org/10.1016/j.bspc.2020.101951
