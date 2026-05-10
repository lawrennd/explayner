"""Lint a Manim scene file against narration.yml + scene_timings.yml.

The architecture invariant (rules/explayner-architecture.md) requires:

    Beat IDs must exactly match the strings passed to NAR.narrate() in
    the Manim scene file.

``compile_narration.py`` already cross-validates the two YAML files
(hard error on beats present in narration.yml but missing from
scene_timings.yml, warning on the reverse). This module closes the
third edge of the triangle: it AST-walks the scene file, extracts
every string literal passed to ``NAR.narrate()``, and three-way-diffs
the resulting beat set against both YAML beat sets.

Renderer-agnostic by construction: imports only ``ast`` from the
stdlib and ``yaml`` (which compile_narration.py already depends on).
Never imports Manim.

Usage
-----
Standalone::

    python explayner/lint.py scene.py

Composed with ``compile_narration.py``::

    python explayner/compile_narration.py --lint scene.py

Both forms exit non-zero on a hard mismatch.

Dynamic beat IDs (loop variables, f-strings) cannot be statically
resolved. The linter emits a warning and skips them rather than
failing, so dynamic scenes remain authorable.
"""

from __future__ import annotations

import argparse
import ast
import sys
from pathlib import Path
from typing import Iterable

import yaml


def _is_narrate_call(node: ast.AST) -> bool:
    """True if ``node`` is a call like ``NAR.narrate(self, "<beat>")``.

    The exact receiver name varies by scene (people sometimes import
    NarrationTrack as ``NAR``, ``nar``, or a method on ``self``), so we
    only require the attribute name to be ``narrate``.
    """
    if not isinstance(node, ast.Call):
        return False
    func = node.func
    return isinstance(func, ast.Attribute) and func.attr == "narrate"


def _literal_beat_arg(node: ast.Call) -> str | None:
    """Return the string-literal beat-id arg from a narrate() call, or
    ``None`` if no positional arg matches (e.g. dynamic id).

    The convention is ``NAR.narrate(self, "<beat>")`` so we scan the
    positional args for the first ``ast.Constant`` of type ``str``.
    """
    for arg in node.args:
        if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
            return arg.value
    return None


def extract_beat_ids(scene_path: Path) -> tuple[set[str], list[tuple[int, str]]]:
    """Walk ``scene_path`` and return ``(beat_ids, warnings)``.

    ``warnings`` is a list of ``(line_no, message)`` tuples for narrate
    calls whose beat-id couldn't be resolved statically.
    """
    source = scene_path.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(scene_path))

    ids: set[str] = set()
    warnings: list[tuple[int, str]] = []

    for node in ast.walk(tree):
        if not _is_narrate_call(node):
            continue
        beat = _literal_beat_arg(node)
        if beat is None:
            warnings.append(
                (
                    node.lineno,
                    "narrate() called with a non-literal beat id; skipped by linter",
                )
            )
            continue
        ids.add(beat)

    return ids, warnings


def _load_yaml_beats(path: Path) -> set[str]:
    with path.open(encoding="utf-8") as fh:
        data = yaml.safe_load(fh) or {}
    beats = data.get("beats") or {}
    return set(beats.keys())


def lint(
    scene_path: Path,
    narration_path: Path,
    timings_path: Path,
) -> int:
    """Run the three-way diff. Returns a Unix-style exit code.

    ``0``  - scene, narration.yml, scene_timings.yml agree on beat ids.
    ``1``  - hard mismatch: a beat exists on one side but not another.
    ``2``  - one of the input files is missing or malformed.
    """

    for path in (scene_path, narration_path, timings_path):
        if not path.exists():
            print(f"Error: {path} not found.", file=sys.stderr)
            return 2

    try:
        scene_ids, warnings = extract_beat_ids(scene_path)
    except SyntaxError as exc:
        print(f"Error: could not parse {scene_path}: {exc}", file=sys.stderr)
        return 2
    try:
        narr_ids = _load_yaml_beats(narration_path)
        timing_ids = _load_yaml_beats(timings_path)
    except yaml.YAMLError as exc:
        print(f"Error: could not parse YAML: {exc}", file=sys.stderr)
        return 2

    for line_no, msg in warnings:
        print(f"Warning: {scene_path}:{line_no}: {msg}")

    failures: list[str] = []

    scene_minus_narr = scene_ids - narr_ids
    if scene_minus_narr:
        failures.append(
            "beats in scene file but missing from narration.yml: "
            f"{sorted(scene_minus_narr)}"
        )
    narr_minus_scene = narr_ids - scene_ids
    if narr_minus_scene:
        failures.append(
            "beats in narration.yml but missing from scene file: "
            f"{sorted(narr_minus_scene)}"
        )
    scene_minus_timing = scene_ids - timing_ids
    if scene_minus_timing:
        failures.append(
            "beats in scene file but missing from scene_timings.yml: "
            f"{sorted(scene_minus_timing)}"
        )
    timing_minus_scene = timing_ids - scene_ids
    if timing_minus_scene:
        failures.append(
            "beats in scene_timings.yml but missing from scene file: "
            f"{sorted(timing_minus_scene)}"
        )

    if failures:
        for msg in failures:
            print(f"Error: {msg}", file=sys.stderr)
        return 1

    print(
        f"lint OK: {scene_path.name} ↔ narration.yml ↔ scene_timings.yml "
        f"({len(scene_ids)} beat ids agree)."
    )
    return 0


def _default_yaml_paths(scene_path: Path) -> tuple[Path, Path]:
    """The convention is for all three files to live in the same
    animation directory."""
    anim_dir = scene_path.parent
    return anim_dir / "narration.yml", anim_dir / "scene_timings.yml"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Verify that NAR.narrate() beat ids in a Manim scene file match "
            "the beat keys in narration.yml and scene_timings.yml."
        )
    )
    parser.add_argument(
        "scene", metavar="SCENE_FILE", help="Path to the Manim scene .py file"
    )
    parser.add_argument(
        "--narration", default=None, help="Override narration.yml path"
    )
    parser.add_argument(
        "--scene-timings", default=None, help="Override scene_timings.yml path"
    )
    args = parser.parse_args(argv)

    scene_path = Path(args.scene).resolve()
    default_narr, default_timing = _default_yaml_paths(scene_path)
    narration_path = Path(args.narration).resolve() if args.narration else default_narr
    timings_path = (
        Path(args.scene_timings).resolve() if args.scene_timings else default_timing
    )

    return lint(scene_path, narration_path, timings_path)


if __name__ == "__main__":
    raise SystemExit(main())
