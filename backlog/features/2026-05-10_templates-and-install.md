---
id: "2026-05-10_templates-and-install"
title: "Create starter templates, architecture rules doc, and install script"
status: "Completed"
priority: "High"
category: "features"
owner: "Neil Lawrence"
created: "2026-05-10"
last_updated: "2026-05-10"
related_cips: ["0001"]
tags: ["templates", "install", "documentation"]
---

# Task: Create starter templates, architecture rules doc, and install script

## Description

Provide everything needed to bootstrap a new animation in a paper repo:

- `templates/narration_template.yml` — starter `narration.yml` with act structure and inline rules
- `templates/scene_timings_template.yml` — starter `scene_timings.yml` matching the template narration
- `templates/render.py` — per-animation Manim render wrapper template
- `rules/explayner-architecture.md` — canonical architecture reference and AI assistant rule source
- `install.sh` — copies system files into a paper repo and writes AI rule sections; re-runnable

## Acceptance Criteria

- [x] `narration_template.yml` includes inline comments enforcing the narration-only rule
- [x] `scene_timings_template.yml` includes inline comments enforcing the timing-only rule
- [x] `render.py` template supports `--hq` and `--no-subs` flags
- [x] `rules/explayner-architecture.md` covers all four file types, beat naming, and workflow tables
- [x] `install.sh` copies `narration.py` and `compile_narration.py` into `explayner/` in the target repo
- [x] `install.sh` writes AI rule files (`.cursor/rules/`, `CLAUDE.md`, `AGENTS.md`)
- [x] `install.sh` adds installed files to `.gitignore`
- [x] Re-running `install.sh` updates system files without touching user content

## Related

- CIP: 0001
- Requirements: REQ-0003

## Progress Updates

### 2026-05-10
Completed as part of initial implementation. Status set retrospectively.
