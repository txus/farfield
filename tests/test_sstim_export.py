"""The SSTIM export must say what is rendered, and refuse what it cannot say."""

import sys
from pathlib import Path

import pytest

from farfield.cli import main
from farfield.session import load_session
from farfield.sstim_export import sstim_turtle
from farfield.timeline import resolve
from tests.support import load_preset, preset_path

pytest.importorskip("sstim")

from rdflib import RDF, Graph, Namespace  # noqa: E402  (installed with sstim)

SSTIM = Namespace("https://w3id.org/sstim#")
SSTIM_EX = Namespace("https://w3id.org/sstim/exposure#")
BASE = "https://example.org/stimuli/demo/"


def write_session(tmp_path: Path, group: str) -> Path:
    path = tmp_path / "s.yaml"
    path.write_text(
        "name: demo\ntitle: Demo\nfidelity: original\n"
        "segments:\n"
        "  - duration: 4\n"
        "    groups:\n"
        f"      - {group}\n"
        "emerge: false\n"
    )
    return path


def described(session) -> Graph:
    return Graph().parse(data=sstim_turtle(session, resolve(session), BASE))


def channels(graph: Graph) -> set[tuple]:
    """(ear, mechanism, lowest Hz, highest Hz, carrier Hz) of every channel."""
    found = set()
    for channel in graph.objects(None, SSTIM.hasStimulusChannel):
        rendering = graph.value(channel, SSTIM.hasSignalRendering)
        signal = graph.value(rendering, SSTIM.rendersSignal)
        carrier = graph.value(rendering, SSTIM.renderingCarrierHz)
        found.add((
            graph.value(channel, SSTIM_EX.hasBodyPlacement).split("placement")[1],
            graph.value(rendering, SSTIM.hasRenderingMechanism).split("mechanism")[1],
            float(graph.value(signal, SSTIM.hzMin)),
            float(graph.value(signal, SSTIM.hzMax)),
            None if carrier is None else float(carrier),
        ))
    return found


def test_a_stack_is_one_binaural_beat_on_every_carrier(tmp_path: Path):
    src = write_session(
        tmp_path, "{name: A, beat: 4.0, carrier_base: 200.0, pairs: 2}"
    )
    graph = described(load_session(src))
    assert channels(graph) == {
        ("EarLeft", "BinauralBeat", 4.0, 4.0, 200.0),
        ("EarLeft", "BinauralBeat", 4.0, 4.0, 204.0),
        ("EarRight", "BinauralBeat", 4.0, 4.0, 204.0),
        ("EarRight", "BinauralBeat", 4.0, 4.0, 208.0),
    }
    assert len(set(graph.subjects(RDF.type, SSTIM.StimulationSignal))) == 1


def test_an_explicit_pair_and_a_mono_tone(tmp_path: Path):
    src = write_session(
        tmp_path, "{name: A, pairs: [{left: 100.0, right: 104.1}, {mono: 50.0}]}"
    )
    assert channels(described(load_session(src))) == {
        ("EarLeft", "BinauralBeat", 4.1, 4.1, 100.0),
        ("EarRight", "BinauralBeat", 4.1, 4.1, 104.1),
        ("Ears", "DirectPresentation", 50.0, 50.0, None),
    }


def test_a_glide_states_its_range_and_no_single_carrier(tmp_path: Path):
    src = write_session(
        tmp_path, "{name: A, pairs: [{center: 200.0, beat: {from: 10, to: 4}}]}"
    )
    graph = described(load_session(src))
    assert channels(graph) == {
        ("EarLeft", "BinauralBeat", 4.0, 10.0, None),
        ("EarRight", "BinauralBeat", 4.0, 10.0, None),
    }
    assert "10 to 4 Hz binaural beat" in graph.serialize(format="turtle")


def test_a_gated_tone_is_pulses_and_not_also_a_steady_tone(tmp_path: Path):
    src = write_session(
        tmp_path,
        "{name: A, pairs: [{mono: 300.0}],"
        " gate: {rate_hz: 10.0, depth: 1.0, duty: 0.5, edge_ms: 5.0}}",
    )
    assert channels(described(load_session(src))) == {
        ("Ears", "AmplitudeModulation", 10.0, 10.0, 300.0),
    }


def test_a_split_tremolo_keeps_each_ears_rate(tmp_path: Path):
    src = write_session(
        tmp_path,
        "{name: A, pairs: [{mono: 300.0}], tremolo: {left: {rate_hz: 3.0,"
        " depth: 0.5}, right: {rate_hz: 5.0, depth: 0.5}}}",
    )
    assert channels(described(load_session(src))) == {
        ("EarLeft", "AmplitudeModulation", 3.0, 3.0, 300.0),
        ("EarRight", "AmplitudeModulation", 5.0, 5.0, 300.0),
    }


def test_beds_are_noise_bands_and_make_the_stimulus_stochastic():
    graph = described(load_preset("focus-10"))
    assert [str(r) for r in graph.objects(None, SSTIM.stimulusRegime)] == ["stochastic"]
    assert ("Ears", "DirectPresentation", 10.0, 24000.0, None) in channels(graph)


@pytest.mark.parametrize(
    "name, reason",
    [("sam-gamma", "sam"), ("focus-10-mss", "rotation or placement")],
)
def test_sessions_the_export_cannot_state_are_refused(name: str, reason: str):
    session = load_preset(name)
    with pytest.raises(ValueError, match=f"not cover {reason}"):
        sstim_turtle(session, resolve(session), BASE)


def test_main_writes_the_description_next_to_the_audio(tmp_path: Path):
    src = write_session(tmp_path, "{name: A, beat: 4.0, pairs: 1}")
    out = tmp_path / "out.wav"
    assert main(["render", str(src), "-o", str(out), "--sstim", BASE]) == 0
    assert out.exists()
    assert channels(Graph().parse(tmp_path / "out.ttl"))


def test_main_refuses_before_rendering(tmp_path: Path, capsys):
    out = tmp_path / "out.wav"
    source = str(preset_path("sam-gamma"))
    assert main(["render", source, "-o", str(out), "--sstim", BASE]) == 2
    assert "sam" in capsys.readouterr().err
    assert not out.exists()


def test_main_reports_an_unusable_url(tmp_path: Path, capsys):
    src = write_session(tmp_path, "{name: A, beat: 4.0, pairs: 1}")
    out = tmp_path / "out.wav"
    assert main(["render", str(src), "-o", str(out), "--sstim", "demo"]) == 2
    assert "http" in capsys.readouterr().err


def test_a_missing_package_says_how_to_get_it(tmp_path: Path, monkeypatch):
    monkeypatch.setitem(sys.modules, "sstim", None)
    session = load_session(write_session(tmp_path, "{name: A, beat: 4.0, pairs: 1}"))
    with pytest.raises(ValueError, match="pip install"):
        sstim_turtle(session, resolve(session), BASE)
