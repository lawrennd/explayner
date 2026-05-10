---
id: "separation-of-concerns"
title: "Strict Separation of Concerns"
status: "Active"
created: "2026-05-10"
last_reviewed: "2026-05-10"
review_frequency: "Annual"
conflicts_with: []
tags:
- tenet
- architecture
---

# Tenet: Strict Separation of Concerns

## Tenet

**Description**: Narration content, animation timing, and compiled output are three distinct concerns that must live in three distinct files. No file should contain data belonging to another concern. `narration.yml` holds only text and speaking pace. `scene_timings.yml` holds only animation durations. `timings.yml` is always derived — it holds compiled output and nothing else.

This separation exists because the two authoring concerns evolve independently. A researcher revising the explanation of a concept should only need to touch `narration.yml`; a developer tweaking the visual pacing should only need to touch `scene_timings.yml`. Mixing them would force coordinated edits that introduce friction and coupling.

**Quote**: *"Every file does one thing, and only one thing."*

**Examples**:
- `narration.yml` contains beat text and a global WPM value; it has no `anim_duration` fields.
- `scene_timings.yml` contains `anim_duration` values per beat with inline comments naming the Manim calls; it has no narration text.
- `timings.yml` is written entirely by `compile_narration.py`; no human ever opens it to make a change.

**Counter-examples**:
- Adding `anim_duration: 1.0` to a beat entry in `narration.yml` — this puts timing data in the narration file.
- Adding `text: "..."` to a beat entry in `scene_timings.yml` — this puts content in the timing file.
- Hardcoding `self.wait(2.5)` in a Manim scene instead of using `NAR.narrate()` — this embeds timing in animation code.

**Conflicts**:
- Convenience may tempt co-locating text and timing in one YAML to avoid maintaining two files.
- Resolution: The friction of one extra file is lower than the cost of entangled edits. Keep them separate always.
