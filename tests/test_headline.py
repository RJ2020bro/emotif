"""Headline numbers in docs/RESULTS.md, read back from the committed result files (no data download).

Section 3 (Muse artifact-leakage audit) and the Insight acute-stress row of the regulation section.
"""
import json
from pathlib import Path

R = Path(__file__).resolve().parents[1] / "results"


def load(p):
    return json.loads((R / p).read_text())


def test_muse_audit_face_matches_eeg():
    a = load("audit/results.json")
    c = a["conditions"]
    assert round(c["eeg_filtered"]["bacc"], 3) == 0.689
    assert round(c["eeg_cleaned"]["bacc"], 3) == 0.592
    assert round(c["face_index"]["bacc"], 3) == 0.693
    assert round(a["leakage_ratio"], 2) == 1.01


def test_insight_stress_brain_only_row():
    b = load("states/stress.json")["stress"]["brain_live"]
    assert round(b["bacc_s1"], 3) == 0.522 and round(b["bacc_s15"], 3) == 0.501
    assert round(b["p_perm"], 2) == 0.09
    assert round(b["face_r2"], 2) == 0.12
    assert b["paired"]["n"] == 17 and b["paired"]["higher"] == 13
    assert round(b["paired"]["wilcoxon_p"], 3) == 0.002
    assert b["paired_music_second"]["higher"] == b["paired_music_second"]["n"] == 5
