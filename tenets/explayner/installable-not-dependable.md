---
id: "installable-not-dependable"
title: "Installable, Not a Dependency"
status: "Active"
created: "2026-05-10"
last_reviewed: "2026-05-10"
review_frequency: "Annual"
conflicts_with: []
tags:
- tenet
- architecture
- deployment
---

# Tenet: Installable, Not a Dependency

## Tenet

**Description**: Explayner's shared utilities should be deployable into a paper repository with a single command — no package manager, no `pip install explayner`, no version pinning, no virtual environment setup. The utilities are copied directly into the paper repo and treated as local files. This keeps the paper repo self-contained and removes Explayner from the paper's dependency graph entirely.

The trade-off is that updates to the utilities require re-running the install command. This is an acceptable cost: Explayner utilities are stable infrastructure, not frequently-changing application code. The benefit — a paper repo that has zero non-standard runtime dependencies beyond Manim and PyYAML — is worth it.

**Quote**: *"Copy it in, don't depend on it."*

**Examples**:
- `install.sh` copies `narration.py` and `compile_narration.py` into `explayner/` inside the paper repo — the paper repo then uses them as local files.
- The installed files are listed in `.gitignore` so they are clearly system files, not user content.
- Re-running `install.sh` updates the system files without touching user content.

**Counter-examples**:
- Publishing `explayner` as a PyPI package and requiring `pip install explayner` in the paper repo — adds a versioned dependency that must be managed.
- Keeping `narration.py` only in the explayner repo and importing it via a `sys.path` hack pointing to `~/lawrennd/explayner` — breaks on any machine where that path doesn't exist.
- Submoduling explayner into the paper repo — adds git submodule complexity to a simple paper repo.

**Conflicts**:
- Updates to shared utilities don't automatically propagate to paper repos; re-install is manual.
- Resolution: Updates to stable utilities are rare. The install command is a one-liner. Explicit re-install is preferable to silent automatic updates in a publication-grade repo.
