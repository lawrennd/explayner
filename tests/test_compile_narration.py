"""Tests for compile_narration.py.

All tests use tmp_path and inline YAML fixtures — no Manim dependency.

Formula under test:
    narr_duration = word_count / wpm * 60
    wait          = max(0.3, narr_duration - anim_duration)
"""
import sys
import textwrap
from pathlib import Path

import pytest
import yaml

from compile_narration import compile_timings, _word_count


# ── helpers ───────────────────────────────────────────────────────────────────

def write_narration(path: Path, beats: dict, wpm: float = 130) -> None:
    data = {"wpm": wpm, "beats": beats}
    with path.open("w") as fh:
        yaml.dump(data, fh)


def write_scene_timings(path: Path, beats: dict) -> None:
    data = {"beats": beats}
    with path.open("w") as fh:
        yaml.dump(data, fh)


def read_timings(path: Path) -> dict:
    with path.open() as fh:
        return yaml.safe_load(fh)


# ── word count ────────────────────────────────────────────────────────────────

def test_word_count_basic():
    assert _word_count("Hello world.") == 2


def test_word_count_multiline():
    assert _word_count("One two\nthree four five") == 5


def test_word_count_empty():
    assert _word_count("") == 0


# ── normal compilation ────────────────────────────────────────────────────────

def test_normal_two_beats(tmp_path):
    """Two beats compile to correct wait values."""
    # "Hello world." = 2 words at 130 WPM → narr_dur = 2/130*60 = 0.923s
    # anim_dur = 0.0 → wait = max(0.3, 0.923) = 0.923
    write_narration(tmp_path / "narration.yml", {
        "act1_intro": {"text": "Hello world."},
        "act1_main":  {"text": "A longer sentence with more words here."},
    })
    # "A longer sentence with more words here." = 7 words
    # at 130 WPM → narr_dur = 7/130*60 = 3.231s
    # anim_dur = 1.5 → wait = max(0.3, 3.231-1.5) = 1.731
    write_scene_timings(tmp_path / "scene_timings.yml", {
        "act1_intro": 0.0,
        "act1_main":  1.5,
    })

    compile_timings(tmp_path)

    result = read_timings(tmp_path / "timings.yml")
    beats = result["beats"]

    assert beats["act1_intro"]["words"] == 2
    assert beats["act1_intro"]["narr_duration"] == pytest.approx(0.923, abs=0.001)
    assert beats["act1_intro"]["anim_duration"] == 0.0
    assert beats["act1_intro"]["wait"] == pytest.approx(0.923, abs=0.001)

    assert beats["act1_main"]["words"] == 7
    assert beats["act1_main"]["narr_duration"] == pytest.approx(3.231, abs=0.001)
    assert beats["act1_main"]["anim_duration"] == 1.5
    assert beats["act1_main"]["wait"] == pytest.approx(1.731, abs=0.001)


def test_min_wait_floor(tmp_path):
    """wait is floored at MIN_WAIT (0.3s) when anim_duration exceeds narr_duration."""
    # "Quick." = 1 word at 130 WPM → narr_dur = 1/130*60 ≈ 0.462s
    # anim_dur = 2.0 → narr_dur - anim_dur = -1.538 → wait = 0.3
    write_narration(tmp_path / "narration.yml", {"act1_a": {"text": "Quick."}})
    write_scene_timings(tmp_path / "scene_timings.yml", {"act1_a": 2.0})

    compile_timings(tmp_path)

    beats = read_timings(tmp_path / "timings.yml")["beats"]
    assert beats["act1_a"]["wait"] == pytest.approx(0.3, abs=0.001)


# ── per-beat WPM override ─────────────────────────────────────────────────────

def test_per_beat_wpm_override(tmp_path):
    """A per-beat wpm key overrides the global wpm for that beat."""
    # "Hello world." = 2 words
    # global WPM = 130, per-beat WPM = 60
    # at 60 WPM → narr_dur = 2/60*60 = 2.0s
    # anim_dur = 0.5 → wait = max(0.3, 2.0-0.5) = 1.5
    write_narration(tmp_path / "narration.yml", {
        "act1_slow": {"text": "Hello world.", "wpm": 60},
    }, wpm=130)
    write_scene_timings(tmp_path / "scene_timings.yml", {"act1_slow": 0.5})

    compile_timings(tmp_path)

    beats = read_timings(tmp_path / "timings.yml")["beats"]
    assert beats["act1_slow"]["narr_duration"] == pytest.approx(2.0, abs=0.001)
    assert beats["act1_slow"]["wait"] == pytest.approx(1.5, abs=0.001)


# ── validation errors ─────────────────────────────────────────────────────────

def test_missing_beat_in_scene_timings_exits(tmp_path):
    """Beat in narration.yml but absent from scene_timings.yml → SystemExit."""
    write_narration(tmp_path / "narration.yml", {
        "act1_a": {"text": "First beat."},
        "act1_b": {"text": "Second beat — not in scene timings."},
    })
    write_scene_timings(tmp_path / "scene_timings.yml", {"act1_a": 1.0})

    with pytest.raises(SystemExit):
        compile_timings(tmp_path)


def test_extra_beat_in_scene_timings_warns_and_skips(tmp_path, capsys):
    """Beat in scene_timings.yml but absent from narration.yml → warning, skipped."""
    write_narration(tmp_path / "narration.yml", {"act1_a": {"text": "Only beat."}})
    write_scene_timings(tmp_path / "scene_timings.yml", {
        "act1_a":    1.0,
        "act1_extra": 0.5,  # not in narration.yml
    })

    compile_timings(tmp_path)  # must not raise

    output = capsys.readouterr()
    assert "Warning" in output.out
    assert "act1_extra" in output.out

    beats = read_timings(tmp_path / "timings.yml")["beats"]
    assert "act1_extra" not in beats
    assert "act1_a" in beats


# ── generated file format ─────────────────────────────────────────────────────

def test_timings_file_has_do_not_edit_header(tmp_path):
    """timings.yml begins with a DO NOT EDIT header comment."""
    write_narration(tmp_path / "narration.yml", {"act1_a": {"text": "One beat."}})
    write_scene_timings(tmp_path / "scene_timings.yml", {"act1_a": 0.5})

    compile_timings(tmp_path)

    raw = (tmp_path / "timings.yml").read_text()
    assert "DO NOT EDIT BY HAND" in raw


# ── integration: full round-trip ──────────────────────────────────────────────

def test_integration_round_trip(tmp_path):
    """Full compile of a two-beat fixture matches expected timings.yml values."""
    narration = textwrap.dedent("""\
        wpm: 130
        beats:
          act1_intro:
            text: Each box in the row is one copy.
          act1_scan:
            text: Sliding the yellow box through every position enumerates all contributions.
    """)
    scene_timings = textwrap.dedent("""\
        beats:
          act1_intro: 1.0
          act1_scan:  2.52
    """)
    (tmp_path / "narration.yml").write_text(narration)
    (tmp_path / "scene_timings.yml").write_text(scene_timings)

    compile_timings(tmp_path)

    beats = read_timings(tmp_path / "timings.yml")["beats"]

    # "Each box in the row is one copy." = 8 words
    # narr_dur = 8/130*60 = 3.692s; anim_dur=1.0; wait = 2.692
    assert beats["act1_intro"]["words"] == 8
    assert beats["act1_intro"]["narr_duration"] == pytest.approx(3.692, abs=0.001)
    assert beats["act1_intro"]["anim_duration"] == pytest.approx(1.0, abs=0.001)
    assert beats["act1_intro"]["wait"] == pytest.approx(2.692, abs=0.001)

    # "Sliding the yellow box through every position enumerates all contributions." = 10 words
    # narr_dur = 10/130*60 = 4.615s; anim_dur=2.52; wait = 2.095
    assert beats["act1_scan"]["words"] == 10
    assert beats["act1_scan"]["narr_duration"] == pytest.approx(4.615, abs=0.001)
    assert beats["act1_scan"]["anim_duration"] == pytest.approx(2.52, abs=0.001)
    assert beats["act1_scan"]["wait"] == pytest.approx(2.095, abs=0.001)
