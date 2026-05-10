"""Tests for explayner.src.lint."""

from __future__ import annotations

import sys
import textwrap
from pathlib import Path

import pytest

# Make ``src`` importable the same way the existing test suite does.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from lint import extract_beat_ids, lint  # noqa: E402


def _write_scene(tmp_path: Path, body: str) -> Path:
    scene = tmp_path / "scene.py"
    scene.write_text(textwrap.dedent(body), encoding="utf-8")
    return scene


def _write_narr(tmp_path: Path, beat_ids: list[str]) -> Path:
    narr = tmp_path / "narration.yml"
    body = "wpm: 130\nbeats:\n" + "".join(
        f"  {b}:\n    text: hello\n" for b in beat_ids
    )
    narr.write_text(body, encoding="utf-8")
    return narr


def _write_timings(tmp_path: Path, beat_ids: list[str]) -> Path:
    tim = tmp_path / "scene_timings.yml"
    body = "beats:\n" + "".join(f"  {b}: 1.0\n" for b in beat_ids)
    tim.write_text(body, encoding="utf-8")
    return tim


def test_extract_finds_string_literal_narrate_calls(tmp_path: Path) -> None:
    scene = _write_scene(
        tmp_path,
        """
        from manim import Scene

        class MyScene(Scene):
            def construct(self):
                NAR.narrate(self, "act1_intro_a")
                NAR.narrate(self, "act1_main")
                NAR.narrate(self, "act2_main")
        """,
    )
    ids, warnings = extract_beat_ids(scene)
    assert ids == {"act1_intro_a", "act1_main", "act2_main"}
    assert warnings == []


def test_extract_skips_dynamic_beat_ids_with_warning(tmp_path: Path) -> None:
    scene = _write_scene(
        tmp_path,
        """
        for beat in beats:
            NAR.narrate(self, beat)        # dynamic - skipped
        NAR.narrate(self, "act1_intro_a")  # literal - kept
        """,
    )
    ids, warnings = extract_beat_ids(scene)
    assert ids == {"act1_intro_a"}
    assert len(warnings) == 1
    assert "non-literal" in warnings[0][1]


def test_extract_handles_multi_class_scene(tmp_path: Path) -> None:
    scene = _write_scene(
        tmp_path,
        """
        class SceneA:
            def construct(self):
                NAR.narrate(self, "act1_intro_a")
        class SceneB:
            def construct(self):
                NAR.narrate(self, "act3_result")
        """,
    )
    ids, _ = extract_beat_ids(scene)
    assert ids == {"act1_intro_a", "act3_result"}


def test_lint_ok_when_everything_agrees(tmp_path: Path, capsys) -> None:
    beats = ["a", "b", "c"]
    scene = _write_scene(
        tmp_path,
        f"""
        class S:
            def construct(self):
                NAR.narrate(self, "a")
                NAR.narrate(self, "b")
                NAR.narrate(self, "c")
        """,
    )
    narr = _write_narr(tmp_path, beats)
    tim = _write_timings(tmp_path, beats)

    assert lint(scene, narr, tim) == 0
    out = capsys.readouterr().out
    assert "lint OK" in out
    assert "3 beat ids agree" in out


def test_lint_fails_on_typo_in_scene(tmp_path: Path, capsys) -> None:
    narr = _write_narr(tmp_path, ["act1_intro_a", "act1_main"])
    tim = _write_timings(tmp_path, ["act1_intro_a", "act1_main"])
    scene = _write_scene(
        tmp_path,
        """
        class S:
            def construct(self):
                NAR.narrate(self, "act1_intro_a")
                NAR.narrate(self, "act1_mian")  # typo
        """,
    )
    assert lint(scene, narr, tim) == 1
    err = capsys.readouterr().err
    assert "act1_mian" in err  # the typo should be surfaced
    assert "missing from narration.yml" in err


def test_lint_fails_when_yaml_has_unused_beat(tmp_path: Path, capsys) -> None:
    narr = _write_narr(tmp_path, ["a", "b"])
    tim = _write_timings(tmp_path, ["a", "b"])
    scene = _write_scene(
        tmp_path,
        """
        class S:
            def construct(self):
                NAR.narrate(self, "a")
        """,
    )
    assert lint(scene, narr, tim) == 1
    err = capsys.readouterr().err
    assert "missing from scene file" in err


def test_lint_returns_2_on_missing_input_file(tmp_path: Path, capsys) -> None:
    scene = _write_scene(tmp_path, "x = 1")
    rc = lint(scene, tmp_path / "missing.yml", tmp_path / "missing2.yml")
    assert rc == 2


def test_lint_returns_2_on_unparseable_scene(tmp_path: Path, capsys) -> None:
    narr = _write_narr(tmp_path, ["a"])
    tim = _write_timings(tmp_path, ["a"])
    scene = _write_scene(tmp_path, "def broken(:")
    assert lint(scene, narr, tim) == 2
