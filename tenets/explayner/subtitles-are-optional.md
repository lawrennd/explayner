---
id: "subtitles-are-optional"
title: "Subtitles Are an Optional Overlay"
status: "Active"
created: "2026-05-10"
last_reviewed: "2026-05-10"
review_frequency: "Annual"
conflicts_with: []
tags:
- tenet
- architecture
- subtitles
---

# Tenet: Subtitles Are an Optional Overlay

## Tenet

**Description**: The timing system — wait durations, animation synchronisation, beat structure — must work correctly regardless of whether subtitle overlays are displayed. Subtitles are a visual enhancement layered on top of the timing logic, not a structural part of it. Disabling subtitles must preserve all wait durations exactly; the animation plays at the same pace either way.

This principle protects the integrity of the timing system. If timing depended on subtitle rendering, then toggling subtitles would change the visual rhythm of the animation. Instead, `NarrationTrack.narrate()` computes the wait first, then optionally renders subtitle cards within that wait — the total time consumed is the same.

**Quote**: *"The timing is always right; the text is optional."*

**Examples**:
- `NarrationTrack(show_subtitles=False)` skips subtitle rendering but still calls `scene.wait(total_wait)` — timing is preserved.
- The `SUBTITLES=0` environment variable disables subtitle display for a render without any other changes to the pipeline.
- `render.py --no-subs` produces a clean render at the correct pacing, suitable for a version without captions.

**Counter-examples**:
- Computing `total_wait` based on subtitle layout (e.g. reducing wait if text is short) — this ties timing to presentation.
- Skipping `scene.wait()` entirely when subtitles are disabled — this changes the animation's duration depending on display mode.
- Putting timing logic inside the subtitle rendering path so that disabling subtitles also removes the wait — invisible change to animation length.

**Conflicts**:
- Sentence-level subtitle slicing divides `total_wait` among sentences for readability; if a sentence is very short its slice may be noticeably shorter than the beat wait.
- Resolution: A minimum per-sentence wait (0.8 s) ensures readability without deviating from `total_wait`. The sum of sentence slices equals `total_wait`.
