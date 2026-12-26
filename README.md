# Emotif

[![CI](https://github.com/RJ2020bro/emotif/actions/workflows/ci.yml/badge.svg)](https://github.com/RJ2020bro/emotif/actions/workflows/ci.yml) ![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)

Emotif is the engine behind **[Emotif Voyage](https://rj2020bro.github.io/emotif-voyage/)**, a game in which the player sails a 360° sea built from their own brain state, and stormy stages clear only when they calm down. The goal is a real product for practicing emotion regulation on a $300 Emotiv Insight. This repository is the decoder, the closed-loop protocols and the research that checks the feedback is honest.

Emotif is an open neurofeedback tool for practicing emotion regulation with a consumer EEG headset. After a stressor, the user tries to bring a 3-D world back to calm; the world follows a brain-only estimate of their stress and arousal, and a posterior-alpha control lets them steer toward calm on purpose. A guide mode pulls the world gently toward calm ahead of the user, and mirror, sham and yoked-sham modes make it possible to test whether the feedback itself helps.

A regulation trainer teaches whatever it measures, so the feedback has to come from the brain. Consumer headsets sit on the forehead and behind the ears, where blinks and jaw-muscle activity are many times larger than brain signals and change with emotion too; a calming world built on them can end up rewarding a relaxed face. Emotif measures that facial activity in every 2-second window and removes everything it explains before decoding, and it measures how well that worked, all the way to what the user sees.

**Why it matters.** Stress and anxiety are common in teenagers and adults, and the skills that help (noticing arousal, slowing down, recovering after a stressor) are learned by practice. Clinical neurofeedback needs a lab and a technician. A browser app and a headset that costs a few hundred dollars could let people practice at home or at school, if the signal is honest. Emotif is built to find out, with a sham-controlled test (`research/regulation.py`) rather than a demo.

```
headset ─┬─ Emotiv Insight / EPOC (Cortex) · Muse (Web Bluetooth) · OpenBCI Cyton (Web Serial), in the browser
         ├─ 40 BrainFlow boards / any LSL stream ──▶ emotif.server ───┐
         └─ simulator / EDF · BDF · CSV replay                         │ WebSocket
                                                                       ▼
 app (browser)
  filter 0.5 Hz HP + 50/60 Hz notch ─┬─▶ face indices per channel: blink size (0-3 Hz), jaw power (20-30, 30-45 Hz)
                                     └─▶ ASR artifact repair ─▶ AI artifact detector ─▶ differential entropy, 5 bands
  ─▶ 17-region scalp embedding (any headset) ─▶ brain-only decoder: remove what the face explains, then decode
  ─▶ calibrated valence + arousal (+ stress) ─▶ Kalman smoothing ─▶ 3-D world (mirror / guide / sham)  ·  OSC ─▶ Unreal Engine 5
                                                                                                 ·  Arm mode: RoArm-M2-S
```

## The regulation loop and its test

- **Practice.** The *Closed-loop regulation* protocol in the app: a 90 s baseline, then three rounds of a 60 s arithmetic stressor and 150 s of recovery in the world. Each recovery runs in a different mode (mirror, guide or sham), counterbalanced by participant code and hidden from the participant. SAM arousal and a 0-10 stress rating are taken after the stressor and again after recovery. The Voyage world keeps a logbook of seconds to regulate, stage by stage.
- **Analysis.** `python research/regulation.py --sessions data/sessions --out results/regulation` measures, per round, the drop in self-rated arousal and stress, the drop in decoded arousal, and the seconds until decoded arousal returns to the person's own baseline. The pre-registered test is guide > sham (one-sided Wilcoxon), with a Friedman test across the three modes and Holm-corrected pairwise tests. Known-answer tests: `tests/test_regulation.py` (a planted guide effect is found; no effect, no finding).
- **What the feedback signal has been checked against** (all in `docs/RESULTS.md`): the brain-only stress output rises under stress within a person on a real Insight without tracking time on task (13/17, p = 0.002); in a whole-loop replay no world parameter is predictable from the face in new people; a genuine alpha increase triggers the relax command in 95 % of injected epochs, and face artifacts pause the control rather than fire it. Valence decoders recognise the game, not the emotion (section 3g), so the loop is driven by stress, arousal and alpha.

## Results at a glance (details in `docs/RESULTS.md`)
| | |
|---|---|
| **Brain-only decoder**, GAMEEMO (28 new people, 14-ch Emotiv, chance 0.5) | valence 0.569, arousal 0.564 per 2 s window (permutation p = 0.010, 0.020); 0.655 and 0.642 over 30 s |
| Share of the decoder's output the face explains (independent face measure) | standard decoder 29–36 % (52 % without cleaning) → brain-only 6–9 % |
| Valence without the face vs with it (30 s) | 0.655 vs 0.670: valence is decoded from the brain, not the face |
| What the brain-only decoder reads | pleasant: less left-frontal alpha (F7); high arousal: less right-frontal alpha (F4); both stable in 100 % of 200 resampled refits |
| Same decoder on consumer layouts | Muse positions 0.534 / 0.536 (valence / arousal) |
| **Stress on a real Emotiv Insight** (17 new people, horror video vs relaxing music) | brain-only output higher for horror in 13/17 (Wilcoxon p = 0.002), all 5 who heard music second; does not decode recording order (the standard decoder does) |
| Depression (PHQ-9), anxiety (GAD-7), sleepiness from 5 min of rest, Insight layout | brain-only at chance (AUC 0.46–0.58, all p ≥ 0.21); standard decoders' best result (sleepiness, p = 0.042) is half face; random window splits inflate the same data to 0.82–0.84 |
| Artifact-leakage audit, real Muse data (4 people) | 3 face numbers per electrode decode the state as well as the EEG (0.693 vs 0.689, chance 0.333): small-headset pilots need a face control |
| Artifact repair, ground truth, 4 headset layouts | error −13 to −29 %, 100 % of data kept, clean data and real alpha changes unchanged |
| AI artifact detector, held-out | 93.4 % accuracy (clean / eye / muscle), 0.8 % false alarms at rest |
| Live engine | 0.6–0.8 ms per decoded window in a browser |
| Python ↔ app agreement | ≤ 1e-8 for every algorithm, including the face indices and the brain-only decoder |

## What's new
1. **Brain-only decoding.** For every window the app measures blink size and jaw-muscle power per electrode, pools them into the same 17 scalp regions as the EEG, and subtracts from the EEG features everything those numbers (and their squares) predict; the coefficients are learned on the training people. The subtraction folds into the decoder's weights, so it costs nothing at run time. Its success is checked with a face measure it never saw (the audit's): the face-explained share of the output falls from 29–36 % to 6–9 %.
2. **An artifact-leakage audit** (`python -m emotif.audit`). Six decoders on the same windows and split, specific face indices, face-partialled EEG and recording-level permutation tests: any consumer-EEG study can report how much of its result the face explains. Validated with known-answer simulations.
3. **Brain vs face, live.** The Live view runs the standard decoder next to the brain-only one, with eye and jaw activity drawn underneath. When facial activity goes beyond anything in the training data (0.7 % of a new person's windows), the brain-only decoder holds its last value instead of guessing.
4. **Cleaning built for consumer headsets.** Artifact Subspace Reconstruction (ASR), redesigned to stay stable on rank-deficient data and to never erase genuine state changes, plus a neural-network artifact detector that judges each channel against its own resting baseline.
5. **Montage-agnostic.** Any electrode layout is pooled into 17 fixed scalp regions, so one model runs on Muse, Emotiv, OpenBCI, Neurosity, Unicorn, BrainBit or a lab cap. Confidence is calibrated.
6. **A sham-controlled closed loop.** The world can mirror the decoded state, guide it toward calm, or follow a random path that ignores the brain. Conditions are counterbalanced and hidden from the participant.
7. **An inner world driven by the brain.** The decoded state sets the light, colour, mist, wind, weather and the explorer's pace in an endless world; every second leaves a beacon on its path (time as the fourth dimension). An optional short theme and an art style (voxel, low-poly, dreamscape, neon) set only the scenery, locally, with no cloud service. In Voyage mode the player stands on the ship's foredeck in 360° (or VR): tap a monument for a sourced card on what it is, hear a procedural sea (the swell follows the breathing pace in a stage), and meet dolphins and a humpback in calm water. At an anchorage, focus puts the player ashore: sustained focus walks them where they look, and holding a state while standing still leaves a lasting mark on the island (blossom for calm, stormglass for unrest, which calm later clears), saved per world (`G` lands and boards on a screen).
8. **Accessible.** Screen-reader announcements, keyboard navigation, a sound display of the state, reduced motion, high contrast, and a world that cannot flash.
9. **Personal state calibration: calm, stress, anxiety, anger, low mood, drowsiness.** A 28-minute session (Study → *Personal state calibration*) induces each state three times; Emotif learns that person's brain signature of each with facial activity removed, tests every state on rounds it never saw against 199 label shuffles, and shows a state live only if it passes. A face-only reference reports how much the face alone could have done. Depression- and insomnia-related change is tracked over days with 3-minute *Daily check-ins* (resting markers vs the person's own mood and sleep answers, within-person, Holm-corrected), never as a diagnosis. Why personal: on public data the same features separate states within a person (stress 13/17) but not traits between people.
10. **More states, tested honestly.** Stress, depression, anxiety and sleepiness on the Emotiv Insight layout with person-level evaluation, permutation tests, an order control and the face audit (`research/states.py`). Stress works slowly within a person; the trait screens don't work from the brain, and the app makes no clinical claim.
11. **Emotiv Insight, Unreal Engine 5.** A Cortex source in the browser; the decoded state (and the experimental stress head) goes out over OSC to an Unreal Engine 5 scene (`ue5/`).
12. **Any screen, any headset.** On a phone, *Phone VR* turns the view as the phone moves; tap again for a split-screen view to slide into a Cardboard-style viewer. A VR headset or phone can also be a viewer for the computer that reads the EEG: start the server with `python -m emotif.server --host 0.0.0.0 --https`, open Emotif with the headset on that computer, and open `https://<that computer>:8000/?voyage&viewer` on the phone or headset (accept the self-signed certificate once). The viewer gets the decoded state, control and world seed every window; no EEG leaves the computer. `K` or a tap on the sea's name opens the story behind the current sea (27 myths, 12 traditions, each with its source). On foot, trees, rocks and ruins block the way, and VR adds a comfort vignette while walking. *Steady control* on the start screen raises the focus/relax bar (unintended commands 3.2 → 2.2 per minute on the Insight recordings, `docs/RESULTS.md` §3j).
13. **Arm mode.** A separate mode for the RoArm-M2-S: embody the state, draw it, or drive it deliberately with double blinks and jaw clenches (eye and muscle signals, used on purpose). Workspace limits, a speed limit, a watchdog and Esc stop apply to every command.

## Which headset
**Emotiv Insight** ($499): 5 semi-dry sensors (AF3, AF4, T7, T8, Pz), no gel, and Pz covers parietal alpha, which forehead bands miss. Emotif's stress head is trained on real Insight recordings. It connects through the EMOTIV Launcher (Setup → *Emotiv Insight / EPOC X*); raw EEG needs an Emotiv licence that includes the EEG stream, so check that before buying. Cheaper, no licence: **Muse 2** ($249.99, Web Bluetooth). Details in `docs/HARDWARE.md`.

**Audit of the published numbers** (`research/leaderboard.py`, RESULTS 3e): with windows split at random, as most papers do, scrambled labels score as high as real ones on the stress and trait datasets (the split recognises recordings), and on GAMEEMO eye and jaw indices alone name the game for new people 84 % of the time. The checks ship as a tool: `pip install ./facecheck`, then `facecheck audit data.npz`.

**More data, December 2026** (`research/more_data.py`, RESULTS 3k): 118 more people from two public Emotiv sets. Trained on GAMEEMO and tested on 88 new people watching other stimuli, emotion decoders scored at chance (person AUC 0.48–0.52). The app's focus command fired as often during rest as during a puzzle (1.9 vs 2.0 per minute), and concentration couldn't be decoded, even for the same person on a later day. Within the 88-person set, arousal held weakly on unseen clips (0.547), no better than eye and jaw activity alone (0.553).

## Run it
```bash
pip install -r requirements.txt
python -m emotif.server            # open http://localhost:8000
```
- **No headset:** the simulator starts on its own. **Booth demo** (top bar) runs a narrated tour for an exhibit.
- **Emotiv Insight / EPOC X:** EMOTIV Launcher running and signed in → Setup → *Emotiv Insight / EPOC X* → paste the Cortex app's client ID and secret → approve Emotif in the Launcher.
- **Muse 2 / S:** Setup → *Muse over Bluetooth* (Chrome or Edge), or via the server with BrainFlow.
- **OpenBCI Cyton:** Setup → *OpenBCI Cyton over USB* (Chrome or Edge), or via the server.
- **40 BrainFlow boards** (OpenBCI, Muse, Neurosity, Unicorn, ANT Neuro, Mentalab, BrainBit, FreeEEG…): Setup → *Headset through the Emotif server*.
- **Emotiv and others:** publish an LSL stream from the vendor app, then Setup → *Lab Streaming Layer*; or export EDF and play the file.
- Full list: `docs/HARDWARE.md`.
- **Fit:** Setup → *Electrode fit* shows, per electrode, what to fix (no contact, mains hum, muscle, drift).
- **Participant sessions (guided):** Study → *Guided session* → pick Session 1 (calibration) or Session 2 (stress and recovery) and follow the six steps: connect the Insight, participant code + consent, fit (all sensors green), the 2-minute blink and jaw check (the server scores it with `research/session_qa.py` and shows pass/fail with what to fix), the main task, then the finish/debrief text and *Next participant*. Each step unlocks the next; every protocol is recorded automatically.
- **Headset check:** Study → *Headset check* (4 min, with an eyes-closed minute) or *Blink and jaw check* (1 min), then `python research/session_qa.py data/sessions/<folder>`: alpha eyes closed/open ≥ 1.5 at Pz/T7/T8 (when run), blink index ≥ 2 at AF3/AF4, jaw power ≥ 3 at T7/T8, every electrode ≤ 20 % unusable windows.
- **Every session:** sit still for the 30 s resting baseline. It calibrates the cleaning and the decoder to the wearer.
- **RoArm-M2-S:** Robot arm → USB or Wi-Fi (192.168.4.1 on the arm's own network). Tick the safety box, then Enable motion.
- **Personal states:** Study → participant code → *Personal state calibration*. When it ends, the Study view shows each state's held-out AUC, p and whether it's shown; the Live view then lists the passing states and the world's weather follows the dominant one (calm: fireflies, stress: rain, anxiety: haze, anger: storm, low mood: snow and cloud, drowsiness: dimmer light). *Daily check-in* builds the over-days record.
- **Brain-only decoder:** selected by default (Models). The *Brain vs face* panel (Live) shows it next to the standard decoder, with eye and jaw activity underneath.
- **Moving things by brain state:** in the world, a ring marks the nearest glowing crystal. Focus (posterior alpha drops below the resting level for a second) lifts it and it floats alongside; relax (alpha rises) sets it down and a ring of flowers grows around it. The control holds whenever the face is active, so blinking or clenching can't do it. The bar at the bottom shows the focus/relax level.
- **World:** Live → *World* panel: art style (default *Natural*: photographed ground and sky from an open image library, leaf-card trees, palms, water, wind-blown grass) and an optional theme (e.g. "forest with a lake"). The decoded state sets light, haze, clouds, wind and weather, and decides what grows on each piece of land as it appears, so the landscape is a map of the session. Click the world, then arrow keys or W A S D steer.
- **Unreal Engine 5:** `python -m emotif.server --osc 127.0.0.1:8001` sends the decoded state as OSC; `ue5/README.md` wires it into a UE5 scene.
- **Method** (sidebar) shows every pipeline stage with live numbers and the result figures, for judges.

Without the server the app still runs the simulator, CSV replay, models and the arm twin. Recording and the physical arm need the server.

## Models, data and research
```bash
./scripts/get_bird_muse.sh            # real Muse recordings (Bird et al. 2018)
./scripts/get_eegdenoisenet.sh        # EEGdenoiseNet clean/EOG/EMG epochs (MIT)

python research/train_artifact.py     # AI artifact detector -> models/artifact_detector.json
python research/denoise_benchmark.py  # ground-truth cleaning benchmark -> results/denoise
python -m emotif.audit --data muse_mental:data/external/bird_muse --perms 1000      # brain or face? -> results/audit
python research/brain_decoder.py --data gameemo_raw:data/external/gameemo --hop 2 --out results/brain_gameemo_v2   # brain-only decoder vs standard
python research/brain_map.py --cache results/brain_gameemo_v2/cache.npz --out results/brain_gameemo_v2           # what it reads
python scripts/get_mendeley.py wnshbvdxs2 --out data/external/stress_insight   # + ct5vrc4k2t, rh3fy75zdv, wnp3jnymvn (docs/DATASETS.md)
python research/states.py stress --perms 200 --out results/states     # stress within a person, real Insight data
python research/states.py transfer --out results/states                # GAMEEMO decoder on the Insight stress data
python research/states.py traits --perms 1000 --out results/states     # depression, anxiety, sleepiness (add --full for all electrodes)
python research/states.py figure --out results/states
python research/personal_states.py --sessions data/sessions --out results/personal_states   # calibration sessions: per-person and group tests
python research/confound_analysis.py --data muse_mental:data/external/bird_muse   # cleaning pipelines compared
python research/benchmark.py --data muse_mental:data/external/bird_muse --out results/muse_mental --models logreg,mlp,graph

python train.py --data muse_mental:data/external/bird_muse --out models/muse_mental_logreg.json
python train.py --data gameemo_raw:data/external/gameemo --hop 2 --model brain --out models/gameemo_brain.json   # brain-only
python train.py --data gameemo_raw:data/external/gameemo --data stress_insight:data/external/stress_insight --hop 2 --model brain --targets valence,arousal,stress --cv none --out models/insight_brain.json
python train.py --data gameemo:./GAMEEMO --data dreamer:./DREAMER.mat --model mlp --out models/emotiv.json
python train.py --data session:data/sessions --out models/my_study.json     # self-rated sessions
```
`train.py` cleans exactly as the app does (`--clean full|asr|detector|none`, `--asr-k 20`). Cross-validation always splits by recording, never by window.

## Synthetic Emotiv data
Simulated Emotiv Insight signals (AF3, AF4, T7, T8, Pz at 128 Hz) for testing the pipeline and driving the world without a headset. **They are not research data**: no person was recorded, the state signatures are textbook directions written into `emotif/data/synthetic_states.json`, and any accuracy on them only shows the code works. Keep them out of `results/` and `docs/RESULTS.md`.

In the app: Setup → Simulator, layout "Emotiv Insight" (streams at 128 Hz). Behaviour "Story" plays a 3-minute loop (calm walk, focus to lift the crystal, relax to set it down, stress, recovery, joy, drowsiness) and shows what the simulated mind is doing; "Virtual participant" acts out each protocol block, so Study → Personal state calibration trains on it. From the console: `emotif.sim.state = "anxiety"` (any of the six states, `null` to go back to valence/arousal), `emotif.sim.focus = 1` (focused: lifts) or `-1` (relaxed: sets down), `emotif.sim.seed = 7` before starting the source for a reproducible signal.

Offline sessions in the recorder's format (`meta.json` has `"synthetic": true`; numpy only):
```bash
python scripts/synth_insight.py --participants 8 --protocol face,states,induction --seed 1   # -> data/synthetic/ (git-ignored)
python research/session_qa.py data/synthetic/synthetic-face-SYN01 --out /tmp/qa                # blink and jaw check: Ready
python scripts/train_synthetic.py      # personal states per participant + valence/arousal (LOSO); prints held-out accuracy
                                       # models -> models/synthetic/ (git-ignored); real models in models/ are never touched
python scripts/synth_insight.py --participants 8 --protocol states --effect 0 --out data/synthetic_null   # null check: no state differences
python scripts/train_synthetic.py --sessions data/synthetic_null --out models/synthetic/null --skip-affect  # should stay near chance
```
Protocols: `states`, `face`, `check` (adds eyes closed), `closedloop` (recovery is identical in all three conditions: no planted effect), `induction`. `--block-sec 20` shortens the task blocks; `--effect 0.3` makes the states harder to tell apart. `train_synthetic.py` refuses sessions not marked synthetic and refuses to write anywhere in the repository except `models/synthetic/`.

## Tests
```bash
./run_tests.sh      # 7 suites: parity (incl. face indices + brain-only decoder), cleaning, training, server + arm, app modules + world, real-data replay, full browser run (incl. a simulated jaw clench)
```

## Layout
```
emotif/      features · face · asr · artifact · audit · erasure · montage · models · datasets · edf · server · osc · devices · recorder · roarm
app/src/     TypeScript app (engine, asr, artifact, dsp, montage, model, edf, sources, cortex, safety, sonify, intent, director, protocol, arm, face, worldspec, terrain, world, charts, main)
web/         built single-file app (served by the server; also works as a static page)
research/    brain_decoder · brain_map · states · train_artifact · denoise_benchmark · confound_analysis · benchmark
docs/        RESULTS · ENGINEERING_NOTEBOOK · LITERATURE · HARDWARE · RESEARCH_PLAN · JUDGES · ISEF_CHECKLIST · DATASETS · AI_USE
ue5/         Unreal Engine 5 showcase recipe (OSC)
models/      gameemo_brain.json (default) · insight_brain.json (+ stress) · gameemo_logreg.json · gameemo_graph.json · muse_mental_logreg.json · artifact_detector.json
```
Rebuild the app after editing TypeScript: `cd app && npm install && npm run build`.

## Data and code availability
All code is in this repository under the MIT licence. Every dataset used is public (CC BY 4.0 or the source's own open licence);
`docs/DATASETS.md` lists each one with its download command, and no participant data is stored here. Result files behind every
number in `docs/RESULTS.md` are in `results/`, and the shipped models, with their training settings, are in `models/`
(model card: `docs/MODEL_CARD.md`).

## Limits
- EEG emotion estimates are noisy and person-specific; treat them as research measurements, never as a diagnosis.
- The bundled models are trained on GAMEEMO, whose labels are each game's intended emotion, not self-report; accuracy on a new person is modest (0.56–0.66, chance 0.5). Training on a person's own rated sessions (Study → Models → Fit to my ratings) does better.
- The brain-only decoder removes what the measured face activity predicts *linearly and quadratically*; it cuts the face's share (to 6–9 %), it does not prove zero. In the simulator, a jaw clench is mostly removed by the cleaning before it reaches either decoder, so the live panel isn't a test of the decoder; the evidence is the GAMEEMO comparison and a known-answer test. Brain activity that moves together with facial activity is removed too, so accuracy is a conservative estimate.
- Blink and jaw control uses eye and muscle signals on purpose; describe it as a hybrid EEG/EOG/EMG interface.
- Web Bluetooth and Web Serial aren't available in Safari or on iOS; use the server there.

## Acknowledgements
Data: GAMEEMO (Alakus et al. 2020), Bird et al. (2018) and EEGdenoiseNet (Zhang et al. 2021).

## Privacy

EEG is decoded in the browser and never uploaded. The full policy is in [`web/privacy.html`](web/privacy.html), published next to the app. Emotif is a relaxation game and research tool; it does not diagnose or treat any condition.
