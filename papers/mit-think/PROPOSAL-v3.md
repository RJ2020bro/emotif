# Does Seeing Your Own Brain Help You Calm Down? A Sham-Controlled Test of Low-Cost EEG Feedback for Emotion Regulation

**Ryan Jian**, Troy High School, Fullerton, California
Teacher advisor: Mrs. Hanyin Silavong

*Format for submission: 12 pt Times New Roman, double-spaced, 1-inch margins, at most 10 pages before references. Check the 2027 guidelines on think.mit.edu for any change before you paste this in. This version (v3) replaces v2, which was about measuring the face for its own sake; v2 is kept beside it.*

---

## Abstract

Recovering after stress is a skill people can practice, and neurofeedback lets them practice it by watching a live picture of their own brain state. Consumer EEG headsets could bring that practice out of the clinic and into homes and schools for a few hundred dollars. Two things stand in the way. Nobody has shown, with a proper control, that the feedback itself helps rather than the calming scene around it, and consumer headsets sit over the muscles of the forehead and jaw, so a "calming" display can end up rewarding a relaxed face instead of a calmer brain. My open-source game, Emotif Voyage, already runs the feedback loop on a $300 Emotiv Insight: the player sails a sea built from their own brain state, and stormy stages clear only when they calm down, while the world follows a brain-only stress estimate. This project tests whether it works. Twenty participants will each recover from three short stressors while the world either follows their brain and leads it toward calm (guide), follows it exactly (mirror), or follows a pre-generated path unrelated to their brain (sham), in counterbalanced order and without knowing which is which. At the same time, three facial muscle sensors recorded on the same clock will measure directly how much of the feedback came from the face. The result will be one of the first sham-controlled tests of consumer-EEG emotion-regulation feedback, with the feedback signal itself verified, and an open method another student can rebuild for under $1,000.

---

## Idea

### Problem

Stress and anxiety are common in teenagers, and the skills that help, such as noticing rising arousal, slowing down, and recovering after something stressful, are learned by doing them. Clinical neurofeedback offers a way to practice with a live signal from the brain, but it needs a lab, a technician and research-grade equipment. A browser app with a consumer headset could put the same kind of practice in a student's bedroom or a school counseling office.

Before anyone builds on that idea, two questions need honest answers. First, does the feedback help? A calming 3-D world might relax people whether or not it is connected to their brain, so the only fair test compares real feedback with a sham that looks the same. Second, is the feedback really from the brain? Muscle activity at the forehead and temples is far larger than cortical signal, so if users learn to unclench their jaw to clear the sky, the tool is a face-relaxation trainer that calls itself neurofeedback.

*Ry: the opening of this section is the place for your own moment (for example, when you saw the world calm down because you relaxed your jaw, not your mind). Keep the factual frame after it.*

### Current work

Neurofeedback is closed-loop training in which a person learns to change a measured brain signal by watching it (Sitaram et al., 2017), and emotion regulation is the set of processes by which people shape which emotions they have and how they experience them (Gross, 1998). Muscle contamination of scalp EEG is well documented: facial and scalp EMG spreads across EEG frequencies and is strongest at the frontal and temporal sites where consumer headsets put their electrodes (Goncharova et al., 2003), and recordings under neuromuscular paralysis show that much of normal scalp EEG above 20 Hz is muscle (Whitham et al., 2007).

My own work, Emotif, built the loop and checked the signal as far as I could without new hardware:

- In an IRB-approved study, 17 people wore a 5-electrode Emotiv Insight while watching a horror video and listening to relaxing music. Emotif's brain-only stress output was higher during the horror video in 13 of 17 people (Wilcoxon p = .002, d<sub>z</sub> = 0.91), and, unlike a standard decoder, it could not tell which recording came first, so it was not simply tracking time.
- Replaying 554 minutes of real recordings through the whole app, no part of the world driven by the brain-only decoder could be predicted from facial activity in new people, while a standard decoder's world was 29–44% face-explained.
- A deliberate relaxation control based on posterior alpha rhythm responded to a genuine alpha change 95% of the time, and face artifacts paused it rather than triggering it.

Two limits remain, and they are what this project addresses. Every facial share above was estimated from the EEG itself (blink and jaw-band indices computed from the headset's own electrodes), not from measuring the face. And no person has yet used the loop in a controlled comparison, so I do not know whether it helps anyone calm down.

### Solution

Run the comparison the field is missing, and measure the face while doing it.

Each participant completes Emotif Voyage's closed-loop regulation session: a resting baseline, then three rounds of one minute of fast mental arithmetic followed by two and a half minutes of recovery at sea, where the storm the stressor left behind clears only as they calm down. In each recovery the world runs in a different mode. In *guide*, it shows the brain-only stress estimate pulled gently toward calm, so the scene leads the user. In *mirror*, it shows the estimate as it is. In *sham*, it follows a pre-generated random path with the same pace and range, unrelated to the brain. The order is counterbalanced by participant code and hidden from the participant. After every stressor and every recovery, participants rate how aroused and how stressed they feel.

At the same time, three surface EMG sensors record the corrugator (frown), zygomaticus (smile) and masseter (jaw), the muscles that reach the headset's electrodes, on the same clock as the EEG. That turns the facial share from an estimate into a measurement, during the very sessions whose outcome it could explain.

The project answers three questions:

1. **Does brain-driven feedback help people recover from stress more than a sham?** Primary outcome: the drop in self-rated arousal and stress from the end of the stressor to the end of recovery, guide versus sham.
2. **Was the feedback from the brain?** The share of the world's movement explained by measured facial EMG, by muscle, compared with the estimate from the EEG-only method.
3. **Does it hold up as a method?** An open build guide, code and de-identified data, so another student or lab can repeat it.

---

## Plan

### Approach

**Step 1: Build the EMG rig (weeks 1–2).** Three MyoWare 2.0 sensors in raw-EMG mode feed a Teensy 4.0, which samples them at 1 kHz and streams to the laptop as a Lab Streaming Layer stream (Kothe et al., 2025). The Emotiv Insight's raw EEG comes into the same session through EmotivPRO. I check each muscle on myself against deliberate frowns, smiles and clenches.

**Step 2: Prove the timing (weeks 3–4).** This is the part I have never done. The Teensy sends a square-wave pulse into its own input and, through a resistor divider, onto one headset electrode resting on a saline-soaked sponge. The pulse edge is found in both recordings and the offset measured over 200 pulses and a full 20-minute session. The rig passes if the offset is stable within one EEG sample with no drift; if it drifts, a pulse every 30 seconds re-aligns the streams and I report the precision achieved.

**Step 3: IRB amendment and pre-registration (in parallel, done by week 5).** Adding EMG and the regulation protocol to my approved protocol needs an amendment, which I am preparing now regardless of this proposal. Before the first participant, I pre-register the hypotheses and the analysis on the Open Science Framework.

**Step 4: Pilot (weeks 6–7).** Three participants, to check setup time, comfort, data quality and whether the stressor raises ratings as intended.

**Step 5: Main study (weeks 8–12).** Twenty participants, about 35 minutes each: fitting, baseline, the three stress-and-recovery rounds, and a one-minute scripted block of blinks, frowns, smiles and clenches at known times for EMG calibration.

**Step 6: Analysis (week 13).** The analysis code already exists and is tested: Emotif's `research/regulation.py` computes, for every round, the drop in self-rated arousal and stress, the drop in decoded arousal, and the seconds until decoded arousal returns to the person's baseline. The pre-registered test is guide better than sham (one-sided Wilcoxon signed-rank across people), with a Friedman test across all three modes and Holm-corrected pairwise comparisons. For the facial share, a mixed-effects regression with participant as a random effect divides the world's movement between the three EMG channels and the rest. I run LeakCheck, a tool I built to catch cross-validation leakage, on every split before interpreting anything.

**Step 7: Write-up (week 14).** A paper reporting the guide-versus-sham result whichever way it comes out, the measured facial share, and the full build and synchronization method.

**Sample size.** My public pilot effect (d<sub>z</sub> = 0.91 for the brain-only stress difference) would need about 12 people for 80% power, but pilot effects are usually optimistic. The one primary test, written down before any data, is guide versus sham (one-sided Wilcoxon signed-rank, as coded in `regulation.py`). With 20 participants it has 80% power for d<sub>z</sub> ≈ 0.60, allowing for the Wilcoxon test's slightly lower efficiency; the three-way comparison is secondary, since detecting the same effect in every Holm-corrected pair would need about 28. I will recruit 24 to finish 20.

### Resources

- Emotiv Insight headset (already owned; used in my approved study).
- Laptop with Python, Lab Streaming Layer and the Emotif code, including the regulation protocol and its analysis.
- Testing space at Troy High School, supervised by my teacher advisor.
- An approved IRB protocol (amendment needed for EMG and the regulation protocol).
- From THINK: the funding below and, most of all, a mentor.

### Goals

The project succeeds if it delivers:

1. A rig with measured synchronization of one EEG sample or better, held over 20 minutes.
2. Twenty complete sessions with EEG, EMG and ratings.
3. A pre-registered guide-versus-sham comparison of stress recovery, with effect size and 95% confidence interval, reported whatever the result.
4. A directly measured facial share of the feedback, by muscle, with a verdict on whether the EEG-only estimate was right.
5. A public build guide, code and de-identified data.

A null result is still a result. If guide does no better than sham, that is worth knowing before anyone sells consumer EEG as a regulation tool, and the measured facial share will say whether the signal or the training was the problem.

### Risks

| Risk | Why it might happen | Mitigation |
|---|---|---|
| The clocks drift or jitter more than one sample | Separate devices, wireless headset, USB buffering | Measure first (Step 2). Re-align with a pulse every 30 s. Ratings and 2-second epochs tolerate about 50 ms. |
| The stressor does not stress people | Mental arithmetic is mild for some | Pilot checks that ratings rise after the stressor; if not, add time pressure or a visible score. |
| Participants guess the sham | Sham may look less responsive | The sham matches the real world's pace and range; at debrief I ask which round felt connected and report how often people guessed right. |
| Facial sensors are uncomfortable | MyoWare boards are made for limb muscles | Short leads, comfort tested in the pilot; drop to two muscles if one site is not tolerated. |
| IRB amendment is delayed | Review schedule outside my control | Submitted at the start; weeks 1–4 need no participants. |
| Too few usable sessions | Dropouts and bad contact | Recruit 24 to finish 20; electrode check before every session. |

### Timeline

| Weeks | Milestone | Done when |
|---|---|---|
| 1–2 | Parts arrive, EMG works on myself | Clean EMG from all three muscles |
| 3–4 | Synchronization validated | Offset within one sample over 200 pulses, no drift over 20 min |
| 5 | IRB amendment approved, pre-registration posted | Written approval; OSF link |
| 6–7 | Pilot, 3 participants | Setup under 15 min; ratings rise after the stressor |
| 8–12 | Main study, 20 participants | 20 complete sessions |
| 13 | Pre-registered analysis | Guide vs sham result; measured facial share |
| 14 | Write-up | Paper draft and public repository |

### Current progress and need for funding

Already done: the Emotif feedback loop with guide, mirror, sham and yoked-sham modes; the closed-loop regulation protocol with ratings after every stressor and recovery; the tested analysis script; the brain-only stress decoder and the 17-person IRB-approved study; a whole-loop audit of what drives the world; a working Lab Streaming Layer pipeline in the open-source NeuroTendrils Suite; and LeakCheck. Not yet done: any recording with real users in the regulation protocol, any facial EMG, any hardware synchronization between two devices, and the IRB amendment.

The funding buys the EMG hardware, electrodes for 23 sessions, and the headset license for raw EEG and streaming during the study. None of it is otherwise available to me.

The mentorship matters more than the money. I can build the loop and write the analysis, but I cannot check alone whether my synchronization test would satisfy someone who works with physiological recordings, or whether my sham is convincing enough and my outcome measures are the right ones for an emotion-regulation study. A mentor with either background would turn a careful student project into a result other people trust.

### Project budget

Prices checked on December 21, 2026.

| Item | Supplier | Qty | Unit | Total |
|---|---|---|---|---|
| MyoWare 2.0 Muscle Sensor (DEV-27924), raw EMG output | [SparkFun](https://www.sparkfun.com/myoware-2-muscle-sensor.html) | 4 (3 + 1 spare) | $43.50 | $174.00 |
| Teensy 4.0 microcontroller (DEV-15583) | [SparkFun](https://www.sparkfun.com/teensy-4-0.html) | 2 (1 + 1 spare) | $23.80 | $47.60 |
| Disposable surface EMG electrodes, 10-pack (SEN-12969) | [SparkFun](https://www.sparkfun.com/disposable-surface-emg-ecg-ekg-electrode-24mm-10-pack.html) | 25 | $9.95 | $248.75 |
| EmotivPRO Standard license, raw EEG and LSL (monthly) | [Emotiv](https://www.emotiv.com/pages/emotivpro-licensing-monthly) | 3 months | $149.00 | $447.00 |
| Shipping and California sales tax (estimate) | | | | $80.00 |
| **Total** | | | | **$997.35** |

Electrode count: 3 muscles × 3 electrodes × 23 sessions (3 pilot + 20 main) = 207, plus bench testing. If raw EEG access is already covered, the license line becomes participant thank-you gift cards.

---

## Personal

*Ry: these two sections are read as you. Write them in your own words. Below is what to cover and the facts you can use.*

### Interest

About 150 words. Cover:

- Why emotion regulation, for you: a moment you or someone close to you needed to calm down and had no tool for it, or the moment the Emotif world calmed because you relaxed your jaw, not your mind.
- Why a sham control matters to you: you would rather know it doesn't work than sell something that only looks like it does.
- Who it is for: students who can't get to a clinic, and people who can only practice at home.

### Qualifications

About 200 words. Pick three with one number each:

- Emotif: the brain-only stress estimate (13 of 17, p = .002, IRB-approved) and the whole-loop audit showing the face doesn't drive the world.
- NeuroTendrils Suite: the live EEG pipeline into a robot arm with a safety gate and a 2 s watchdog (4.7 ms median on a simulated headset; always say "simulated").
- LeakCheck or NeuroGuard: tools that catch your own errors (LeakCheck showed shuffled labels gain as much as real ones, so the gain was leakage).

End with one sentence naming what you cannot do yet: synchronizing two physical devices and designing a convincing sham, which is why you want a mentor.

---

## References

Alakus, T. B., Gonen, M., & Turkoglu, I. (2020). Database for an emotion recognition system based on EEG signals and various computer games – GAMEEMO. *Biomedical Signal Processing and Control, 60*, 101951. https://doi.org/10.1016/j.bspc.2020.101951

Goncharova, I. I., McFarland, D. J., Vaughan, T. M., & Wolpaw, J. R. (2003). EMG contamination of EEG: Spectral and topographical characteristics. *Clinical Neurophysiology, 114*(9), 1580–1593. https://doi.org/10.1016/s1388-2457(03)00093-2

Gross, J. J. (1998). The emerging field of emotion regulation: An integrative review. *Review of General Psychology, 2*(3), 271–299. https://doi.org/10.1037/1089-2680.2.3.271

Kothe, C., et al. (2025). The lab streaming layer for synchronized multimodal recording. *Imaging Neuroscience*. https://doi.org/10.1162/imag.a.136

Sitaram, R., Ros, T., Stoeckel, L., et al. (2017). Closed-loop brain training: The science of neurofeedback. *Nature Reviews Neuroscience, 18*(2), 86–100. https://doi.org/10.1038/nrn.2016.164

Whitham, E. M., et al. (2007). Scalp electrical recording during paralysis: Quantitative evidence that EEG frequencies above 20 Hz are contaminated by EMG. *Clinical Neurophysiology, 118*(8), 1877–1888. https://doi.org/10.1016/j.clinph.2007.04.027
