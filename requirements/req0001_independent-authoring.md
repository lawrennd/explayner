---
id: "0001"
title: "Narration content and animation timing are independently editable"
status: "Implemented"
priority: "High"
created: "2026-05-10"
last_updated: "2026-05-10"
related_tenets: ["separation-of-concerns", "derived-files-are-never-edited"]
stakeholders: ["researchers authoring narration", "developers animating scenes"]
tags: ["architecture", "authoring"]
---

# REQ-0001: Narration content and animation timing are independently editable

## Description

A researcher revising the spoken explanation of a concept should only need to edit one file. A developer adjusting the visual pacing of an animation should only need to edit a different file. Neither edit should require touching the other person's file.

This means narration text and speaking pace live in a dedicated file (`narration.yml`), animation durations live in a separate file (`scene_timings.yml`), and any derived values that combine both are generated automatically — never maintained by hand.

**Why this matters**: Without this separation, revising narration text forces re-auditing animation timings, and vice versa. The two concerns entangle into a single maintenance burden. This stems directly from the *Separation of Concerns* and *Derived Files Are Never Edited* tenets.

**Who benefits**: Researchers writing the narration; developers timing the animations; anyone re-editing an animation weeks after the initial version.

## Acceptance Criteria

- [ ] A change to narration text in `narration.yml` requires no edits to `scene_timings.yml`
- [ ] A change to `anim_duration` in `scene_timings.yml` requires no edits to `narration.yml`
- [ ] Running the compile step after either edit regenerates correct `timings.yml` without manual intervention
- [ ] `timings.yml` is never committed to source control (it is in `.gitignore`)

## Notes

The compile step (`compile_narration.py`) is the join point. It reads both source files and writes the derived output. The two source files are otherwise completely independent.

## References

- **Related Tenets**: separation-of-concerns, derived-files-are-never-edited

## Progress Updates

### 2026-05-10
Requirement identified from existing implementation. Status set to Implemented — the three-file architecture in `src/` already satisfies all acceptance criteria.
