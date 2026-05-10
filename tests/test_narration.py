"""Tests for NarrationTrack (narration.py).

All tests run without Manim installed. Manim-dependent rendering is tested
by mocking the scene object and verifying wait() is called with the right value.
"""
import os
import textwrap
from pathlib import Path
from unittest.mock import MagicMock, call, patch

import pytest
import yaml

from narration import NarrationTrack


# ── helpers ───────────────────────────────────────────────────────────────────

def write_yaml(path: Path, data: dict) -> None:
    with path.open("w") as fh:
        yaml.dump(data, fh)


def make_track(tmp_path, beats_narr: dict, beats_timings: dict,
               show_subtitles: bool = False) -> NarrationTrack:
    """Build a NarrationTrack from inline dicts, disabling subtitles by default."""
    narration_path = tmp_path / "narration.yml"
    timings_path   = tmp_path / "timings.yml"
    write_yaml(narration_path, {"beats": beats_narr})
    write_yaml(timings_path,   {"beats": beats_timings})
    return NarrationTrack(narration_path, timings_path, show_subtitles=show_subtitles)


# ── importability ─────────────────────────────────────────────────────────────

def test_importable_without_manim():
    """NarrationTrack module imports successfully — Manim is not a top-level import."""
    import narration  # noqa: F401 — just verifying import doesn't raise


# ── accessors ─────────────────────────────────────────────────────────────────

def test_wait_returns_correct_float(tmp_path):
    track = make_track(tmp_path,
        beats_narr={"act1_a": {"text": "Hello."}},
        beats_timings={"act1_a": {"narr_duration": 1.5, "wait": 0.8}},
    )
    assert track.wait("act1_a") == pytest.approx(0.8)


def test_duration_returns_correct_float(tmp_path):
    track = make_track(tmp_path,
        beats_narr={"act1_a": {"text": "Hello."}},
        beats_timings={"act1_a": {"narr_duration": 2.3, "wait": 1.1}},
    )
    assert track.duration("act1_a") == pytest.approx(2.3)


# ── subtitle toggle ───────────────────────────────────────────────────────────

def test_narrate_no_subtitles_calls_scene_wait(tmp_path):
    """With show_subtitles=False, narrate() calls scene.wait(total_wait) exactly once."""
    track = make_track(tmp_path,
        beats_narr={"act1_a": {"text": "One two three."}},
        beats_timings={"act1_a": {"narr_duration": 1.4, "wait": 1.2}},
        show_subtitles=False,
    )
    scene = MagicMock()
    track.narrate(scene, "act1_a")
    scene.wait.assert_called_once_with(pytest.approx(1.2))


def test_show_subtitles_true_by_default_via_env(tmp_path, monkeypatch):
    """SUBTITLES env var controls show_subtitles when show_subtitles arg is None."""
    monkeypatch.setenv("SUBTITLES", "0")
    narration_path = tmp_path / "narration.yml"
    timings_path   = tmp_path / "timings.yml"
    write_yaml(narration_path, {"beats": {"act1_a": {"text": "Hello."}}})
    write_yaml(timings_path,   {"beats": {"act1_a": {"narr_duration": 1.0, "wait": 0.8}}})

    track = NarrationTrack(narration_path, timings_path, show_subtitles=None)
    assert track.show_subtitles is False


def test_subtitles_enabled_by_default(tmp_path, monkeypatch):
    """show_subtitles defaults to True when SUBTITLES env var is absent."""
    monkeypatch.delenv("SUBTITLES", raising=False)
    narration_path = tmp_path / "narration.yml"
    timings_path   = tmp_path / "timings.yml"
    write_yaml(narration_path, {"beats": {"act1_a": {"text": "Hello."}}})
    write_yaml(timings_path,   {"beats": {"act1_a": {"narr_duration": 1.0, "wait": 0.8}}})

    track = NarrationTrack(narration_path, timings_path, show_subtitles=None)
    assert track.show_subtitles is True


def _mock_manim():
    """Return a context manager that injects a mock manim module into sys.modules.

    narrate() uses `from manim import ...` inside the function body, so the names
    are never bound at module level. We must mock the whole manim package so that
    the deferred import resolves to mock objects.
    """
    import sys
    mock_manim = MagicMock()
    # Text(...).to_edge(...) must return something scene.add() can accept
    mock_text_inst = MagicMock()
    mock_text_inst.to_edge.return_value = mock_text_inst
    mock_manim.Text.return_value = mock_text_inst
    return patch.dict(sys.modules, {"manim": mock_manim})


def test_narrate_with_subtitles_single_sentence_wait_equals_total(tmp_path):
    """Single-sentence beat: scene.wait is called once with exactly total_wait."""
    track = make_track(tmp_path,
        beats_narr={"act1_a": {"text": "One single sentence here."}},
        beats_timings={"act1_a": {"narr_duration": 2.0, "wait": 1.5}},
        show_subtitles=True,
    )
    with _mock_manim():
        scene = MagicMock()
        track.narrate(scene, "act1_a")

    wait_calls = [c.args[0] for c in scene.wait.call_args_list]
    assert len(wait_calls) == 1
    assert wait_calls[0] == pytest.approx(1.5)


def test_narrate_with_subtitles_one_call_per_sentence(tmp_path):
    """Multi-sentence beat: scene.wait is called once per sentence."""
    track = make_track(tmp_path,
        beats_narr={"act1_a": {"text": "First sentence. Second sentence. Third sentence."}},
        beats_timings={"act1_a": {"narr_duration": 3.0, "wait": 2.7}},
        show_subtitles=True,
    )
    with _mock_manim():
        scene = MagicMock()
        track.narrate(scene, "act1_a")

    wait_calls = [c.args[0] for c in scene.wait.call_args_list]
    assert len(wait_calls) == 3


def test_narrate_with_subtitles_minimum_sentence_wait(tmp_path):
    """Each sentence gets at least 0.8s even when its proportional slice is smaller."""
    # "Hi." is 1 word; total_wait=0.3 → proportional slice = 0.3 < 0.8 → floor applies
    track = make_track(tmp_path,
        beats_narr={"act1_a": {"text": "Hi."}},
        beats_timings={"act1_a": {"narr_duration": 0.5, "wait": 0.3}},
        show_subtitles=True,
    )
    with _mock_manim():
        scene = MagicMock()
        track.narrate(scene, "act1_a")

    wait_calls = [c.args[0] for c in scene.wait.call_args_list]
    assert all(w >= 0.8 for w in wait_calls)


# ── missing PyYAML ────────────────────────────────────────────────────────────

def test_import_error_without_pyyaml(tmp_path, monkeypatch):
    """NarrationTrack raises ImportError with a helpful message if PyYAML is absent."""
    import narration as narration_mod

    original = narration_mod._YAML_AVAILABLE
    narration_mod._YAML_AVAILABLE = False
    try:
        with pytest.raises(ImportError, match="PyYAML"):
            NarrationTrack(tmp_path / "n.yml", tmp_path / "t.yml")
    finally:
        narration_mod._YAML_AVAILABLE = original
