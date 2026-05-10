---
id: "2026-05-10_narration-track-class"
title: "Implement NarrationTrack class with subtitle rendering"
status: "Completed"
priority: "High"
category: "features"
owner: "Neil Lawrence"
created: "2026-05-10"
last_updated: "2026-05-10"
related_cips: ["0001"]
tags: ["narration", "manim", "subtitles"]
---

# Task: Implement NarrationTrack class with subtitle rendering

## Description

Implement the `NarrationTrack` class in `src/narration.py`. The class loads
`narration.yml` and `timings.yml`, exposes `wait()` and `duration()` accessors,
and provides a `narrate()` method that displays sentence-level subtitle overlays
in a Manim scene for the pre-compiled wait duration.

Key design constraints:
- Manim import must be deferred inside `narrate()` so the class is usable without Manim
- Subtitle display must be togglable via `show_subtitles` argument or `SUBTITLES` env var
- Sentence slicing must keep total wait equal to the compiled value regardless of sentence count

## Acceptance Criteria

- [x] `NarrationTrack.__init__` loads both YAML files; raises `ImportError` if PyYAML absent
- [x] `wait(beat_id)` and `duration(beat_id)` return floats from `timings.yml`
- [x] `narrate()` calls `scene.wait(total_wait)` when `show_subtitles=False` (timing preserved)
- [x] `narrate()` splits text into sentences and displays each as a subtitle card with `BackgroundRectangle`
- [x] `SUBTITLES=0` env var disables subtitle display
- [x] Module importable without Manim installed

## Related

- CIP: 0001
- Requirements: REQ-0002

## Progress Updates

### 2026-05-10
Completed as part of initial implementation (`src/narration.py`). Status set retrospectively.
