# Explayner

A lightweight system for creating narrated [Manim](https://www.manim.community/)
animations with synchronised subtitle overlays, designed for mathematical
and scientific explainer videos accompanying research papers.

## Install into a paper repo

Run this from the root of any paper repository:

```bash
bash <(curl -s https://raw.githubusercontent.com/lawrennd/explayner/main/install.sh)
```

The script will:

1. Clone (or update) this repo to `~/lawrennd/explayner`
2. Copy shared utilities into `explayner/` in your paper repo
3. Write AI-assistant rule files from the canonical source
4. Add a `.gitignore` section to exclude installed system files

## What gets installed

```
<paper-repo>/
├── explayner/
│   ├── narration.py           ← NarrationTrack class (system file)
│   ├── compile_narration.py   ← compilation script   (system file)
│   └── <animation-name>/      ← your animations (user content, not touched)
├── .cursor/rules/
│   └── explayner-architecture.mdc
├── CLAUDE.md                  ← Explayner section appended
├── AGENTS.md                  ← Explayner section appended
└── .github/
    └── copilot-instructions.md
```

System files (`narration.py`, `compile_narration.py`, generated `timings.yml`)
are listed in `.gitignore` automatically.  Your animation files (`narration.yml`,
`scene_timings.yml`, scene `.py` files, `render.py`) are never touched.

## Adding a new animation

```bash
# From the paper repo root:
mkdir explayner/my-animation
cp ~/lawrennd/explayner/templates/render.py             explayner/my-animation/
cp ~/lawrennd/explayner/templates/narration_template.yml     explayner/my-animation/narration.yml
cp ~/lawrennd/explayner/templates/scene_timings_template.yml explayner/my-animation/scene_timings.yml

# Write your Manim scene, then compile and preview:
cd explayner/my-animation
python ../compile_narration.py
manim -pql my_scene.py MyScene
```

## The three-file architecture

| File | Owner | What it contains |
|------|-------|-----------------|
| `narration.yml` | **You** | Narration text and WPM — no timing |
| `scene_timings.yml` | **You** | `anim_duration` per beat — no text |
| `timings.yml` | Generated | `wait` values compiled from the above two |

The key rule: **narration content and animation timing are always in separate files.**
`timings.yml` is always derived — never edit it by hand.

For full architecture details see [`rules/explayner-architecture.md`](rules/explayner-architecture.md).

## Repository layout

```
explayner/
├── README.md
├── install.sh                       ← install into a paper repo
├── src/
│   ├── narration.py                 ← NarrationTrack class
│   └── compile_narration.py         ← narration.yml + scene_timings.yml → timings.yml
├── templates/
│   ├── render.py                    ← per-animation render wrapper template
│   ├── narration_template.yml       ← starter narration file
│   └── scene_timings_template.yml   ← starter scene timings file
└── rules/
    └── explayner-architecture.md    ← single source for all AI assistant rules
```

## Renderer targets

The current renderer is **Manim**. The timing pipeline (`NarrationTrack`, `compile_narration.py`, the three-file YAML schema) is deliberately renderer-agnostic — Manim is only imported inside `NarrationTrack.narrate()`, and the compiler has no renderer dependency at all.

Planned future renderer targets:

| Target | Use case | Notes |
|--------|----------|-------|
| **Matplotlib** | Scientific plot animations | `FuncAnimation`; subtitles via `ax.text()` |
| **Reveal.js / HTML** | Browser-based slide presentations | Timed subtitle overlays via CSS transitions |
| **FFmpeg + Pillow** | Frame-by-frame video without an animation framework | PIL subtitle rendering |
| **Jupyter widgets** | Interactive in-notebook playback | `ipywidgets` + `IPython.display` |
| **PowerPoint / Keynote** | Slide deck narration | `python-pptx` or AppleScript; wait values → slide transition timings |

Adding a new renderer means implementing a `narrate()`-equivalent method that reads from `NarrationTrack.wait()` and `NarrationTrack.duration()`. The YAML schema and compiler are reused unchanged.

## Updating

Re-running `install.sh` updates system files and rewrites all AI rule sections.
User content is never overwritten.

```bash
bash <(curl -s https://raw.githubusercontent.com/lawrennd/explayner/main/install.sh)
```

## Requirements

- Python ≥ 3.8
- [Manim Community](https://docs.manim.community/en/stable/installation.html) ≥ 0.18
- PyYAML (`pip install pyyaml`)
