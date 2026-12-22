#!/usr/bin/env python3
"""Group analysis of closed-loop regulation sessions (protocol "closedloop" in the app, recorded by the server).

  python research/regulation.py --sessions data/sessions --out results/regulation

Each session has three rounds of a 60 s arithmetic stressor followed by 150 s of recovery in a world that mirrors the
decoded state, guides it toward calm, or follows a sham path (order counterbalanced, hidden from the participant).
For every round this script measures how far the person came down:

  self-report   SAM arousal (1-9) after the stressor minus after recovery, and the 0-10 "stressed" rating likewise
                (sessions recorded before the post-stressor ratings were added give post-recovery ratings only)
  decoded       mean decoded arousal in the last 30 s of the stressor minus the last 60 s of recovery (affect.csv),
                and the seconds from the start of recovery until the decoded arousal first falls to the person's own
                baseline level (mean of the baseline block) and stays there for 10 s
                (censored at the 150 s recovery length if it never does)

Pre-registered tests (docs/RESEARCH_PLAN.md, RQ3), within person:
  H3  primary: recovery in guide > sham (one-sided Wilcoxon signed-rank on the per-person difference);
  omnibus: Friedman across mirror / guide / sham, then pairwise Wilcoxon with Holm correction.
Measures where smaller is better (seconds, post-recovery ratings) are sign-flipped in the tests so that larger always
means better recovery. Effect sizes are d_z (mean difference / SD of differences) with a bootstrap 95 % CI over people.
Nothing here says the world helps anyone regulate unless the guide-vs-sham test says so.
"""
import argparse
import csv
import json
import os
import sys

import numpy as np

CONDITIONS = ("mirror", "guide", "sham")
SETTLE_S = 10.0          # decoded arousal must stay at or below baseline this long to count as recovered


def _rows(path):
    with open(path, newline="") as fh:
        return list(csv.reader(fh))[1:]


def _json(s):
    try:
        v = json.loads(s) if s else {}
    except ValueError:
        return {}
    return v if isinstance(v, dict) else {}


def read_session(folder):
    """One session folder -> {"participant", "baseline": (t0, t1) | None, "rounds": [...]} or None if not closed-loop.

    A round is {"condition", "stress": (t0, t1), "recover": (t0, t1), "sam_stress", "sam_recover",
    "stressed_stress", "stressed_recover"} with ratings None where they were not collected."""
    meta_p, ev_p = os.path.join(folder, "meta.json"), os.path.join(folder, "events.csv")
    if not (os.path.isfile(meta_p) and os.path.isfile(ev_p)):
        return None
    meta = json.load(open(meta_p))
    blocks, order, baseline, protocol = {}, [], None, meta.get("protocol", "")
    for r in _rows(ev_p):
        if len(r) < 3:
            continue
        t, kind, v = float(r[0]), r[1], _json(r[2])
        if kind == "protocol_start":
            protocol = v.get("protocol", protocol)
        elif kind == "baseline_start":
            baseline = (t, t + float(v.get("seconds", 0)))
        elif kind == "block_start" and v.get("block"):
            blocks[v["block"]] = {"t0": t, "t1": None, "condition": v.get("condition")}
            order.append(v["block"])
        elif kind == "block_end" and v.get("block") in blocks:
            blocks[v["block"]]["t1"] = t
        elif kind == "sam" and v.get("block") in blocks:
            blocks[v["block"]]["sam_arousal"] = float(v.get("arousal"))
        elif kind == "intensity" and v.get("block") in blocks:
            blocks[v["block"]]["stressed"] = float(v.get("value"))
    if protocol != "closedloop":
        return None
    rounds = []
    for i in range(1, 4):
        s, rc = blocks.get(f"stress{i}"), blocks.get(f"recover{i}")
        if not s or not rc or s["t1"] is None or rc["t1"] is None or rc["condition"] not in CONDITIONS:
            continue
        rounds.append({"condition": rc["condition"], "stress": (s["t0"], s["t1"]), "recover": (rc["t0"], rc["t1"]),
                       "sam_stress": s.get("sam_arousal"), "sam_recover": rc.get("sam_arousal"),
                       "stressed_stress": s.get("stressed"), "stressed_recover": rc.get("stressed")})
    return {"participant": meta.get("participant", os.path.basename(folder)), "baseline": baseline, "rounds": rounds,
            "folder": folder}


def read_affect(folder):
    """affect.csv -> (t, arousal) arrays, rows with no decoded value dropped."""
    p = os.path.join(folder, "affect.csv")
    if not os.path.isfile(p):
        return np.zeros(0), np.zeros(0)
    t, a = [], []
    for r in _rows(p):
        try:
            tt, aa = float(r[0]), float(r[2])
        except (ValueError, IndexError):
            continue
        if np.isfinite(aa):
            t.append(tt)
            a.append(aa)
    return np.asarray(t), np.asarray(a)


def _mean_in(t, a, t0, t1):
    m = (t >= t0) & (t < t1)
    return float(a[m].mean()) if m.any() else float("nan")


def seconds_to_baseline(t, a, t0, t1, level, settle=SETTLE_S):
    """Seconds from t0 until arousal first drops to <= level and stays there for `settle` s (nan if never)."""
    m = (t >= t0) & (t < t1)
    tt, aa = t[m], a[m]
    below = aa <= level
    for i in np.flatnonzero(below):
        end = tt[i] + settle
        if end > t1:
            break
        span = (tt >= tt[i]) & (tt <= end)
        if below[span].all():
            return float(tt[i] - t0)
    return float("nan")


def round_measures(sess):
    """Per round: the four recovery measures (positive = came down more)."""
    t, a = read_affect(sess["folder"])
    base = _mean_in(t, a, *sess["baseline"]) if sess["baseline"] else float("nan")
    out = []
    for r in sess["rounds"]:
        (s0, s1), (r0, r1) = r["stress"], r["recover"]
        dec = _mean_in(t, a, s1 - 30, s1) - _mean_in(t, a, max(r0, r1 - 60), r1)
        diff = lambda x, y: (x - y) if (x is not None and y is not None) else float("nan")  # noqa: E731
        out.append({"condition": r["condition"],
                    "sam_drop": diff(r["sam_stress"], r["sam_recover"]),
                    "stressed_drop": diff(r["stressed_stress"], r["stressed_recover"]),
                    "sam_after": r["sam_recover"] if r["sam_recover"] is not None else float("nan"),
                    "stressed_after": r["stressed_recover"] if r["stressed_recover"] is not None else float("nan"),
                    "decoded_drop": dec,
                    # never reaching baseline within recovery is censored at the recovery length (worst possible score)
                    "seconds_to_baseline": (np.nan_to_num(seconds_to_baseline(t, a, r0, r1, base), nan=r1 - r0)
                                            if np.isfinite(base) else float("nan"))})
    return out


def holm(ps):
    """Holm-adjusted p-values, same order as given."""
    ps = np.asarray(ps, float)
    order = np.argsort(ps)
    adj = np.empty_like(ps)
    run = 0.0
    for k, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - k) * ps[i]))
        adj[i] = run
    return adj


def dz(diff, rng, boots=2000):
    diff = diff[np.isfinite(diff)]
    if len(diff) < 2 or diff.std(ddof=1) == 0:
        return {"dz": float("nan"), "ci": [float("nan"), float("nan")]}
    f = lambda x: x.mean() / x.std(ddof=1) if x.std(ddof=1) > 0 else 0.0  # noqa: E731
    bs = [f(diff[rng.integers(0, len(diff), len(diff))]) for _ in range(boots)]
    return {"dz": float(f(diff)), "ci": [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]}


# measures where a smaller value means better recovery are flipped so that larger = better everywhere
MEASURES = {"sam_drop": 1, "stressed_drop": 1, "decoded_drop": 1, "seconds_to_baseline": -1, "sam_after": -1, "stressed_after": -1}


def analyse(per_person, seed=0):
    """per_person: {participant: {condition: {measure: value}}} -> group statistics per measure."""
    from scipy.stats import friedmanchisquare, wilcoxon
    rng = np.random.default_rng(seed)
    res = {}
    for m, sign in MEASURES.items():
        rows = [[sign * per_person[p][c][m] for c in CONDITIONS] for p in per_person
                if all(c in per_person[p] for c in CONDITIONS)]
        X = np.array([r for r in rows if np.all(np.isfinite(r))]) if rows else np.zeros((0, 3))
        row = {"n": int(len(X)), "mean": {c: float(X[:, i].mean()) if len(X) else float("nan") for i, c in enumerate(CONDITIONS)}}
        if len(X) >= 5:
            row["friedman_p"] = float(friedmanchisquare(*X.T).pvalue)
            pairs = [("guide", "sham"), ("guide", "mirror"), ("mirror", "sham")]
            raw = []
            for a, b in pairs:
                d = X[:, CONDITIONS.index(a)] - X[:, CONDITIONS.index(b)]
                raw.append(float(wilcoxon(d, zero_method="zsplit").pvalue) if np.any(d != 0) else 1.0)
            row["pairwise_holm"] = {f"{a}_vs_{b}": float(p) for (a, b), p in zip(pairs, holm(raw))}
            d = X[:, CONDITIONS.index("guide")] - X[:, CONDITIONS.index("sham")]
            row["h3_guide_gt_sham_p"] = float(wilcoxon(d, alternative="greater", zero_method="zsplit").pvalue) if np.any(d != 0) else 1.0
            row["guide_minus_sham"] = dz(d, rng)
        res[m] = row
    return res


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--sessions", required=True)
    p.add_argument("--out", required=True)
    a = p.parse_args(argv)
    per_person = {}
    for d in sorted(os.listdir(a.sessions)):
        sess = read_session(os.path.join(a.sessions, d))
        if not sess or not sess["rounds"]:
            continue
        acc = per_person.setdefault(sess["participant"], {})
        for r in round_measures(sess):
            acc.setdefault(r["condition"], []).append(r)
    # average repeated rounds of a condition within a person (one session normally has one round per condition)
    pp = {p: {c: {m: float(np.nanmean([r[m] for r in rs])) if any(np.isfinite(r[m]) for r in rs) else float("nan")
                  for m in MEASURES} for c, rs in conds.items()} for p, conds in per_person.items()}
    res = {"n_participants": len(pp), "per_person": pp, "tests": analyse(pp)}
    for m, row in res["tests"].items():
        line = f"{m:20s} n={row['n']:2d}  " + "  ".join(f"{c} {row['mean'][c]:+.2f}" for c in CONDITIONS)
        if "h3_guide_gt_sham_p" in row:
            g = row["guide_minus_sham"]
            line += f"  | guide>sham p {row['h3_guide_gt_sham_p']:.3f}, d_z {g['dz']:.2f} [{g['ci'][0]:.2f}, {g['ci'][1]:.2f}]; Friedman p {row['friedman_p']:.3f}"
        print(line)
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "regulation.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    return res


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
