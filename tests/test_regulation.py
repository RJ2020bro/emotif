#!/usr/bin/env python3
"""Known-answer tests for research/regulation.py on synthetic closed-loop sessions written by the real Recorder.

A planted guide effect (faster, deeper decoded and self-rated recovery in guide than in sham) must be detected;
with no planted effect the guide-vs-sham test must not fire, and the per-round measures must equal the planted values.
"""
import json
import os
import sys
import tempfile

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "research"))
import regulation as R  # noqa: E402
from emotif.recorder import Recorder  # noqa: E402

FS = 4.0


def write_session(root, code, order, effect, rng, post_stress_ratings=True):
    """One closed-loop session. Decoded arousal: baseline 0, stressor 1, recovery decays toward 0 with a time
    constant that is shorter in guide when effect > 0. Ratings follow the same planted effect."""
    rec = Recorder(root, code, FS, ["Pz"], "test", protocol="closedloop")

    def run(seconds, arousal_fn):
        for k in range(int(seconds * FS)):
            rec.samples([[0.0]])
            rec.affect(0.0, float(arousal_fn(k / FS) + 0.02 * rng.standard_normal()), 0.9, "", 1.0)

    rec.event("protocol_start", json.dumps({"protocol": "closedloop", "order": order}))
    rec.event("baseline_start", json.dumps({"seconds": 90}))
    run(90, lambda t: 0.0)
    for i, c in enumerate(order, 1):
        rec.event("block_start", json.dumps({"block": f"stress{i}", "task": "arithmetic", "condition": "mirror"}))
        run(60, lambda t: 1.0)
        rec.event("block_end", json.dumps({"block": f"stress{i}"}))
        if post_stress_ratings:
            rec.event("sam", json.dumps({"block": f"stress{i}", "valence": 3, "arousal": 8}))
            rec.event("intensity", json.dumps({"block": f"stress{i}", "value": 8}))
        tau = 20.0 if (c == "guide" and effect) else 60.0
        rec.event("block_start", json.dumps({"block": f"recover{i}", "task": "watch", "condition": c}))
        run(150, lambda t, tau=tau: np.exp(-t / tau) - 0.05)
        rec.event("block_end", json.dumps({"block": f"recover{i}"}))
        sam_after = 3 if (c == "guide" and effect) else 5
        rec.event("sam", json.dumps({"block": f"recover{i}", "valence": 6, "arousal": sam_after}))
        rec.event("intensity", json.dumps({"block": f"recover{i}", "value": 2 if (c == "guide" and effect) else 5}))
    rec.event("protocol_end", "{}")
    rec.close()
    os.rename(rec.dir, os.path.join(root, f"{rec.id}_{code}"))


def make(root, n, effect, seed=0, post_stress_ratings=True):
    rng = np.random.default_rng(seed)
    orders = [list(o) for o in (("mirror", "guide", "sham"), ("guide", "sham", "mirror"), ("sham", "mirror", "guide"))]
    for k in range(n):
        write_session(root, f"P{k:02d}", orders[k % 3], effect, rng, post_stress_ratings)


def test_planted_effect_detected():
    with tempfile.TemporaryDirectory() as d:
        root = os.path.join(d, "s")
        os.makedirs(root)
        make(root, 9, effect=True)
        res = R.main(["--sessions", root, "--out", os.path.join(d, "out")])
        assert res["n_participants"] == 9
        T = res["tests"]
        for m in ("sam_drop", "stressed_drop", "decoded_drop", "seconds_to_baseline"):
            assert T[m]["n"] == 9, (m, T[m])
            assert T[m]["h3_guide_gt_sham_p"] < 0.01, (m, T[m])
            g = T[m]["guide_minus_sham"]["dz"]
            assert np.isnan(g) or g > 1, (m, T[m])          # nan when every person's difference is identical
        # exact planted values: SAM 8 -> 3 in guide, 8 -> 5 in sham
        pp = next(iter(res["per_person"].values()))
        assert pp["guide"]["sam_drop"] == 5 and pp["sham"]["sam_drop"] == 3, pp
        assert pp["guide"]["stressed_drop"] == 6 and pp["sham"]["stressed_drop"] == 3, pp
        # decoded: tau 20 s reaches baseline (0) at t = 20 ln(1/0.05) ~ 60 s; tau 60 s at ~180 s, i.e. never within 150 s
        assert 55 < pp["guide"]["seconds_to_baseline"] < 100, pp["guide"]   # crosses 0 at ~60 s; noise delays the 10 s hold
        assert pp["sham"]["seconds_to_baseline"] > 140, pp["sham"]      # never recovered: censored near 150 s


def test_no_effect_no_finding():
    with tempfile.TemporaryDirectory() as d:
        root = os.path.join(d, "s")
        os.makedirs(root)
        make(root, 9, effect=False, seed=3)
        res = R.main(["--sessions", root, "--out", os.path.join(d, "out")])
        for m in ("sam_drop", "stressed_drop", "decoded_drop"):
            assert res["tests"][m].get("h3_guide_gt_sham_p", 1.0) > 0.05, (m, res["tests"][m])


def test_old_sessions_without_post_stress_ratings():
    with tempfile.TemporaryDirectory() as d:
        root = os.path.join(d, "s")
        os.makedirs(root)
        make(root, 6, effect=True, post_stress_ratings=False)
        res = R.main(["--sessions", root, "--out", os.path.join(d, "out")])
        assert res["tests"]["sam_drop"]["n"] == 0                      # drop can't be computed ...
        assert res["tests"]["sam_after"]["n"] == 6                     # ... but post-recovery ratings still compare
        assert res["tests"]["sam_after"]["h3_guide_gt_sham_p"] < 0.05


def test_holm():
    adj = R.holm([0.01, 0.04, 0.03])
    assert np.allclose(adj, [0.03, 0.06, 0.06]), adj


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
    print("regulation tests passed")
