---
id: "0004"
title: "The timing pipeline is usable by renderers other than Manim"
status: "Proposed"
priority: "Medium"
created: "2026-05-10"
last_updated: "2026-05-10"
related_tenets: ["renderer-agnostic-core", "separation-of-concerns"]
stakeholders: ["developers adding new renderer targets", "researchers using non-Manim animation tools"]
tags: ["architecture", "extensibility", "rendering"]
---

# REQ-0004: The timing pipeline is usable by renderers other than Manim

## Description

The three-file YAML architecture, the compilation formula, and the `NarrationTrack` data model must remain usable by rendering engines other than Manim. The core pipeline — author narration, author animation durations, compile wait values, render with timed overlays — should translate to any renderer that can display timed text and execute pauses.

This does not mean all renderers must be implemented now. It means the core must not acquire Manim-specific coupling that would make adding a new renderer unnecessarily difficult.

**Why this matters**: Research animations are produced in many contexts — Manim for mathematical visualisations, Matplotlib for scientific plots, web-based tools (Reveal.js, Observable) for browser presentations, or even simple slide-based video tools. The narration authoring workflow should not need to change when the renderer does. This stems from the *Renderer-Agnostic Core* and *Separation of Concerns* tenets.

**Who benefits**: Developers extending Explayner to new renderer targets; researchers who already use a different animation tool and want to adopt the narration workflow.

## Acceptance Criteria

- [ ] `NarrationTrack` can be instantiated and its `wait()` / `duration()` methods called without Manim installed
- [ ] The YAML data format (`narration.yml`, `scene_timings.yml`, `timings.yml`) contains no Manim-specific fields
- [ ] `compile_narration.py` runs without Manim installed
- [ ] A new renderer can be added by implementing a `narrate()`-equivalent method that reads from `NarrationTrack` without modifying the base class or the YAML schema

## Notes

**Candidate future renderer targets**:
- **Matplotlib** — for scientific plot animations using `FuncAnimation`; subtitles via `ax.text()`
- **Reveal.js / HTML** — browser-based slide presentations; timed subtitle overlays via CSS transitions
- **FFmpeg + Pillow** — frame-by-frame video assembly with PIL subtitle rendering; no animation framework required
- **Jupyter widgets** — interactive in-notebook playback using `ipywidgets` and `IPython.display`
- **PowerPoint / Keynote** — slide deck narration via `python-pptx` or AppleScript; wait values map to slide transition timings

The deferred Manim import in `narrate()` is an early implementation of this requirement.

## References

- **Related Tenets**: renderer-agnostic-core, separation-of-concerns

## Progress Updates

### 2026-05-10
Requirement created. Current implementation partially satisfies this: Manim import is already deferred, YAML schema is renderer-neutral, compiler has no Manim dependency. Marked Proposed as formal extensibility has not been tested against a second renderer.
