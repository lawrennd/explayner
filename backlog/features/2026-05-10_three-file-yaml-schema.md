---
id: "2026-05-10_three-file-yaml-schema"
title: "Design and implement three-file YAML architecture"
status: "Completed"
priority: "High"
category: "features"
owner: "Neil Lawrence"
created: "2026-05-10"
last_updated: "2026-05-10"
related_cips: ["0001"]
tags: ["architecture", "yaml", "schema"]
---

# Task: Design and implement three-file YAML architecture

## Description

Define and implement the strict three-file schema that separates narration content
(`narration.yml`), animation timing (`scene_timings.yml`), and compiled output
(`timings.yml`). Establish the compilation formula `wait = max(0.3, narr_duration - anim_duration)`
and the beat ID naming convention `act<N>_<description>[_<part>]`.

## Acceptance Criteria

- [x] `narration.yml` schema defined: global `wpm`, per-beat `text`, optional per-beat `wpm`
- [x] `scene_timings.yml` schema defined: per-beat `anim_duration` only
- [x] `timings.yml` schema defined as derived output: `words`, `narr_duration`, `anim_duration`, `wait`
- [x] Beat ID naming convention documented
- [x] Architecture documented in `rules/explayner-architecture.md`

## Related

- CIP: 0001
- Requirements: REQ-0001, REQ-0002

## Progress Updates

### 2026-05-10
Completed as part of initial implementation. Architecture documented in
`rules/explayner-architecture.md`. Status set retrospectively.
