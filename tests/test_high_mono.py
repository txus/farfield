#!/usr/bin/env python3
"""High shared mono tones remain subject to the output limits."""

import numpy as np
import pytest

from farfield.render import render_session
from farfield.session import load_session_dict


def _tones(pairs, rate=48000, **settings):
    return load_session_dict({
        "name": "shared-mono", "sample_rate": rate,
        "segments": [{"duration": 1, "groups": [
            {"name": "tones", "pairs": pairs, "harmonics": [1.0], **settings},
        ]}],
    })


def test_high_shared_mono_does_not_remove_binaural_fusion_ceiling():
    session = _tones([{"mono": hz} for hz in (2396.667, 7190.0, 11983.335)])
    audio = render_session(session)
    assert np.isfinite(audio).all()
    np.testing.assert_array_equal(audio[:, 0], audio[:, 1])
    with pytest.raises(ValueError, match="fusion ceiling"):
        render_session(_tones([{"left": 2396.667, "right": 2400.667}]))


@pytest.mark.parametrize("rate, frequency", [(8000, 4000), (48000, 20000)])
def test_mono_must_stay_below_nyquist_and_the_audio_limit(rate, frequency):
    with pytest.raises(ValueError, match="Nyquist or 20 kHz"):
        render_session(_tones([{"mono": frequency}], rate))


def test_empty_groups_still_rejected():
    with pytest.raises(ValueError, match="at least one group"):
        load_session_dict({"name": "empty", "segments": [
            {"duration": 2, "groups": [], "bed": {"level_db": -10.0}},
        ]})
