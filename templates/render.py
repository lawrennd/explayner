"""
render.py — render <SCENE_CLASS> with optional narration subtitles.

Copy this file into your animation directory and set SCENE_FILE and
DEFAULT_SCENE for your specific animation.

Usage
-----
    python render.py [--no-subs] [--hq] [--scene SCENE]

Options
-------
--no-subs   Suppress subtitle overlays.  Narration-driven timing is still
            applied (scene lengths reflect WPM from narration.yml).
--hq        Render at 1080p 60fps instead of the default 480p 15fps preview.
--scene     Scene class to render (default: <DEFAULT_SCENE>).

The script sets the SUBTITLES environment variable and delegates to manim.
Recompile timings before rendering if you have changed narration.yml or
scene_timings.yml::

    python ../compile_narration.py
"""

import os
import subprocess
import sys

# ── Configure these for your animation ──────────────────────────────────────
SCENE_FILE    = "scene.py"           # replace with your Manim scene filename
DEFAULT_SCENE = "MyScene"            # replace with your Scene class name
# ─────────────────────────────────────────────────────────────────────────────


def main() -> None:
    args = sys.argv[1:]

    show_subs = "--no-subs" not in args
    high_q    = "--hq"      in args

    scene = DEFAULT_SCENE
    if "--scene" in args:
        idx = args.index("--scene")
        try:
            scene = args[idx + 1]
        except IndexError:
            print("Error: --scene requires a scene class name.", file=sys.stderr)
            sys.exit(1)

    quality_flag = "-pqh" if high_q else "-pql"

    env = os.environ.copy()
    env["SUBTITLES"] = "1" if show_subs else "0"

    cmd = ["manim", quality_flag, SCENE_FILE, scene]

    sub_status = "with subtitles" if show_subs else "without subtitles"
    qual_label = "high quality" if high_q else "preview quality"
    print(f"Rendering {scene} — {qual_label}, {sub_status}")
    print(f"  Command: {' '.join(cmd)}")

    result = subprocess.run(cmd, env=env)
    sys.exit(result.returncode)


if __name__ == "__main__":
    main()
