---
id: "0002"
title: "Subtitle display is togglable without affecting animation timing"
status: "Implemented"
priority: "High"
created: "2026-05-10"
last_updated: "2026-05-10"
related_tenets: ["subtitles-are-optional", "separation-of-concerns"]
stakeholders: ["researchers rendering final videos", "developers previewing animations"]
tags: ["subtitles", "rendering"]
---

# REQ-0002: Subtitle display is togglable without affecting animation timing

## Description

It must be possible to render an animation with or without subtitle overlays, and the choice must have no effect on the timing of the animation. The wait durations between beats, the overall animation length, and the synchronisation between narration and visuals must be identical in both cases.

This enables two distinct use cases: a captioned version for accessibility and online publication, and a clean version without text overlays for contexts where subtitles are not appropriate.

**Why this matters**: If disabling subtitles changed the animation's timing, the two renders would not be equivalent representations of the same content. This stems from the *Subtitles Are an Optional Overlay* tenet.

**Who benefits**: Researchers producing both a captioned and an uncaptioned version of an animation; developers previewing pacing without subtitle clutter.

## Acceptance Criteria

- [ ] Rendering with `show_subtitles=True` and `show_subtitles=False` produces animations of equal total duration
- [ ] The `SUBTITLES=0` environment variable disables subtitle display without any other changes to the pipeline
- [ ] `render.py --no-subs` renders without subtitles at the correct pacing
- [ ] `scene.wait(total_wait)` is always called regardless of subtitle display mode

## Notes

The per-sentence subtitle slicing inside `narrate()` must also respect this: the sum of sentence slice waits must equal `total_wait`, regardless of how many sentences there are.

## References

- **Related Tenets**: subtitles-are-optional, separation-of-concerns

## Progress Updates

### 2026-05-10
Requirement identified from existing implementation. Status set to Implemented — `NarrationTrack` already handles the toggle via `show_subtitles` and the `SUBTITLES` env var.
