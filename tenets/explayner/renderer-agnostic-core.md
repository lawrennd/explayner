---
id: "renderer-agnostic-core"
title: "Renderer-Agnostic Core"
status: "Active"
created: "2026-05-10"
last_reviewed: "2026-05-10"
review_frequency: "Annual"
conflicts_with: []
tags:
- tenet
- architecture
- extensibility
---

# Tenet: Renderer-Agnostic Core

## Tenet

**Description**: The timing system — the three-file YAML architecture, the compilation formula, the `NarrationTrack` data model — must not be coupled to any specific rendering engine. Manim is the first supported renderer, but the core pipeline (narration text → compiled wait values → subtitle display) should be expressible for any renderer that can display timed overlays and execute pauses.

This is already reflected in a deliberate design decision: `NarrationTrack` does not import Manim at module load time. The Manim import is deferred inside `narrate()`, so the class is fully usable for data access (`wait()`, `duration()`) without Manim being installed. New renderers can either subclass `NarrationTrack`, wrap it, or implement their own rendering method against the same YAML data format.

**Quote**: *"The timing knows nothing about the renderer."*

**Examples**:
- `NarrationTrack.wait("beat_id")` returns a float regardless of which renderer will use it — Manim, Matplotlib, or anything else.
- The YAML data format (`narration.yml`, `scene_timings.yml`, `timings.yml`) is renderer-neutral; any renderer that can read YAML and pause for a given number of seconds can use it.
- A future `MatplotlibNarrationTrack` subclass could override `narrate()` to display subtitles as `plt.text()` calls, reusing all timing logic from the base class.

**Counter-examples**:
- Putting Manim type annotations (e.g. `scene: manim.Scene`) in the `NarrationTrack` constructor — this forces a Manim import at class instantiation.
- Hardcoding Manim colour constants (`#FFFFFF`) or layout classes (`BackgroundRectangle`) in shared timing logic — these belong only in the Manim-specific rendering path.
- Designing the YAML schema around Manim concepts (e.g. using Manim animation names as beat IDs) — the schema should be renderer-neutral.

**Conflicts**:
- Keeping the core renderer-agnostic requires discipline when adding Manim-specific conveniences — it is tempting to add them to `NarrationTrack` directly.
- Resolution: Manim-specific logic belongs in `narrate()` (or a Manim-specific subclass). Shared timing logic belongs in the base class and the compiler. When in doubt, ask: would this work for a non-Manim renderer?
