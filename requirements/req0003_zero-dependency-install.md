---
id: "0003"
title: "Shared utilities deploy into paper repos without a package manager"
status: "Implemented"
priority: "High"
created: "2026-05-10"
last_updated: "2026-05-10"
related_tenets: ["installable-not-dependable"]
stakeholders: ["researchers setting up a new paper repo", "collaborators reproducing results"]
tags: ["deployment", "install"]
---

# REQ-0003: Shared utilities deploy into paper repos without a package manager

## Description

Setting up Explayner in a paper repository must require only a single shell command. No package manager invocation, no version pinning, no virtual environment setup beyond what Manim itself requires. After running that command, the paper repo is fully self-contained: it holds its own copy of the shared utilities and has no runtime dependency on the Explayner repository.

**Why this matters**: Paper repositories are long-lived, shared with collaborators, and often revisited years later. Adding a pinned package dependency introduces version-management overhead that is disproportionate for a small set of utility files. This stems from the *Installable, Not a Dependency* tenet.

**Who benefits**: Researchers starting a new paper repo; collaborators cloning and trying to reproduce results; anyone returning to a paper repo after a gap.

## Acceptance Criteria

- [ ] Running `bash <(curl -s .../install.sh)` from a paper repo root installs all required Explayner files
- [ ] After installation, the paper repo works without network access to the Explayner repository
- [ ] Installed system files are listed in `.gitignore` so they are not committed as user content
- [ ] Re-running the install command updates system files without overwriting any user content
- [ ] User content (`narration.yml`, `scene_timings.yml`, scene `.py` files, `render.py`) is never touched by the install

## Notes

The only runtime Python dependencies are Manim (≥ 0.18) and PyYAML — both of which are already required by the paper's Manim setup. Explayner adds no new runtime dependencies.

## References

- **Related Tenets**: installable-not-dependable

## Progress Updates

### 2026-05-10
Requirement identified from existing implementation. Status set to Implemented — `install.sh` already satisfies all acceptance criteria.
