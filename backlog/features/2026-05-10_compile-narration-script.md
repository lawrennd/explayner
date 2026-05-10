---
id: "2026-05-10_compile-narration-script"
title: "Implement compile_narration.py compiler"
status: "Completed"
priority: "High"
category: "features"
owner: "Neil Lawrence"
created: "2026-05-10"
last_updated: "2026-05-10"
related_cips: ["0001"]
tags: ["compiler", "yaml", "cli"]
---

# Task: Implement compile_narration.py compiler

## Description

Implement `src/compile_narration.py`: a standalone script that reads `narration.yml`
and `scene_timings.yml` from an animation directory and writes `timings.yml`. Must
validate beat consistency between the two source files and support `--dir PATH` for
running from any working directory.

## Acceptance Criteria

- [x] Reads `narration.yml` and `scene_timings.yml` from the target animation directory
- [x] Computes `narr_duration = word_count / wpm * 60` per beat
- [x] Computes `wait = max(0.3, narr_duration - anim_duration)` per beat
- [x] Writes `timings.yml` with a `# DO NOT EDIT BY HAND` header
- [x] Hard error if a beat exists in `narration.yml` but not `scene_timings.yml`
- [x] Warning (not error) if a beat exists in `scene_timings.yml` but not `narration.yml`
- [x] Supports `--dir PATH` argument; defaults to current working directory
- [x] No Manim dependency

## Related

- CIP: 0001
- Requirements: REQ-0001, REQ-0004

## Progress Updates

### 2026-05-10
Completed as part of initial implementation (`src/compile_narration.py`). Status set retrospectively.
