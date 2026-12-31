"""Synthetic acoustics and table integrity. No private recordings required."""

import importlib.util
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("recheck", ROOT / "scripts" / "recheck_focus_audio.py")
assert SPEC and SPEC.loader
recheck = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(recheck)


def test_source_inventory_joins_every_target_and_interval():
    inventory = recheck.rows("recheck-sources.csv")
    ids = {row["id"] for row in inventory}
    assert len(ids) == len(inventory) == 36
    assert ids == {row["id"] for row in recheck.rows("stereo-movement-fits.csv")}
    assert {row["id"] for row in recheck.rows("stereo-movement-pairs.csv")} == {
        f"G{n}" for n in range(1, 11)
    }
    assert sum(int(row["local_tests"]) for row in inventory) == 1326
    for row in inventory:
        assert len(range(0, int(float(row["decoded_duration_s"]) - 0.25) - 119, 60)) == int(
            row["local_tests"]
        )
    targets = recheck.rows("focus25-49-source-comparison.csv")
    hashes = {row["file_sha256"] for row in targets}
    assert len(targets) == 113 and len(hashes) == 26
    assert hashes <= {row["file_sha256"] for row in inventory}


@pytest.mark.parametrize("side,passed", [("LR", 1), ("XX", 1), ("RR", 0), ("LL", 0)])
def test_joint_peaks_shift_and_ear_assignment(side, passed):
    row = dict(channels=side, target_pairs_Hz="100/110|120/130", search_half_bins=2,
               windows=0, pass12=0, pass18=0, control_up_2p35=0)
    spectrum = np.ones((2, 3000))
    spectrum[0, [2002, 2400]] = 20
    spectrum[1, [2200, 2600]] = 5  # 14 dB
    recheck.count_targets(row, spectrum)
    assert (row["windows"], row["pass12"], row["pass18"]) == (1, passed, 0)
    assert row["control_up_2p35"] == 0
    recheck.count_targets(row, np.roll(2 * spectrum, 47, axis=1))
    assert row["pass12"] == row["control_up_2p35"] == passed
    spectrum[0, 2003] = 30  # Window edge is no longer a local maximum.
    recheck.count_targets(row, spectrum)
    assert row["pass12"] == passed


def test_primary_fit_does_not_learn_a_phase_flip_from_the_second_half():
    t = np.arange(2399) / 4
    balance = np.sin(2 * np.pi * t / 7.5)[:, None]
    fit = recheck.fit(balance)
    assert fit["candidate_s"] == pytest.approx(7.5, abs=0.001)
    assert fit["heldout_r"] > 0.99
    balance[len(t) // 2:] *= -1
    reversed_fit = recheck.fit(balance)
    assert reversed_fit["candidate_s"] == fit["candidate_s"]
    assert reversed_fit["heldout_r"] < -0.99


def test_paired_motion_and_common_sign_are_distinct():
    rate = 1000
    t = np.arange(120 * rate) / rate
    lo, hi = (np.sin(2 * np.pi * f * t) for f in (194, 198))
    motion = 10 ** (0.3 * np.sin(2 * np.pi * t / 30))
    audio = np.c_[lo * motion + hi / motion, hi * motion + lo / motion] / 4
    pair = recheck.exchange([audio], rate, dict(low_Hz=194, high_Hz=198))
    assert pair["ILD_phase_separation_deg"] > 179
    assert pair["actual_ILD_r"] < -0.99
    assert pair["low_heldout_r"] > 0.99 and pair["high_heldout_r"] > 0.99
    noise = np.random.default_rng(42).normal(size=48000)
    powers = recheck.band_powers(np.c_[noise, -noise], np.hanning(24001)[:-1])
    assert powers.shape == (3, 3, 40)
    assert recheck.signed(powers) == [-1.0] * 5


def test_wrong_file_stops_before_decode(tmp_path):
    path = tmp_path / "unrelated.mp3"
    path.write_bytes(b"wrong file")
    with pytest.raises(ValueError, match="hash differs"):
        recheck.analyze(path, recheck.rows("recheck-sources.csv")[0])
