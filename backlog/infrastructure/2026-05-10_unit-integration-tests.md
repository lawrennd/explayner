---
id: "2026-05-10_unit-integration-tests"
title: "Write unit and integration tests for compiler and NarrationTrack"
status: "Ready"
priority: "High"
category: "infrastructure"
owner: "Neil Lawrence"
created: "2026-05-10"
last_updated: "2026-05-10"
related_cips: ["0001"]
tags: ["testing", "pytest", "compiler", "narration"]
---

# Task: Write unit and integration tests for compiler and NarrationTrack

## Description

CIP-0001 identifies tests as the one outstanding implementation item. Write a pytest
test suite covering the compiler (`compile_narration.py`) and the `NarrationTrack`
class, without requiring Manim to be installed.

## Acceptance Criteria

- [ ] `pytest tests/` passes with no Manim dependency
- [ ] Compiler: normal case produces correct `wait` values from known inputs
- [ ] Compiler: beat in `narration.yml` but missing from `scene_timings.yml` → exits with error
- [ ] Compiler: beat in `scene_timings.yml` but missing from `narration.yml` → warning, skipped in output
- [ ] Compiler: per-beat `wpm` override produces correct `narr_duration`
- [ ] `NarrationTrack`: `wait()` and `duration()` return correct floats from fixture YAML
- [ ] `NarrationTrack`: importable without Manim installed
- [ ] Integration: compile a two-beat fixture, verify full `timings.yml` output matches expected values

## Implementation Notes

- Use `tmp_path` pytest fixture for writing temporary YAML files
- Keep test fixtures inline (no separate fixture files needed for two-beat cases)
- Tests should live in `tests/test_compile_narration.py` and `tests/test_narration.py`

## Related

- CIP: 0001
- Requirements: REQ-0001, REQ-0002, REQ-0004

## Progress Updates

### 2026-05-10
Task created. Outstanding item from CIP-0001 implementation checklist.
