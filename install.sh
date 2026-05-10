#!/usr/bin/env bash
# install.sh — install explayner into the current paper repository.
#
# Usage (from the root of any paper repo):
#
#   bash <(curl -s https://raw.githubusercontent.com/lawrennd/explayner/main/install.sh)
#
# Or, if the repo is already cloned locally:
#
#   bash ~/lawrennd/explayner/install.sh
#
# What this script does:
#   1. Clones github.com/lawrennd/explayner locally (or git-pulls if present).
#   2. Copies shared Python utilities into explayner/ in the paper repo.
#   3. Writes AI-assistant rule files from the canonical source:
#        .cursor/rules/explayner-architecture.mdc  (Cursor)
#        CLAUDE.md                                  (Claude Code)
#        AGENTS.md                                  (OpenAI Codex)
#        .github/copilot-instructions.md            (GitHub Copilot)
#   4. Adds a .gitignore section to exclude system files:
#        explayner/narration.py, explayner/compile_narration.py,
#        explayner/*/timings.yml (generated)
#   User content (narration.yml, scene_timings.yml, scene .py files) is
#   never overwritten.
#
# Clean-installation philosophy: every run is a reinstall of system files.
# Idempotent: repeated runs produce the same result.

set -euo pipefail

# ── Configuration ────────────────────────────────────────────────────────────
EXPLAYNER_REPO="https://github.com/lawrennd/explayner.git"
EXPLAYNER_LOCAL="${HOME}/lawrennd/explayner"
PAPER_ROOT="$(pwd)"
SECTION_TAG="<!-- explayner-architecture -->"

# ── Colours (gracefully absent if not a terminal) ────────────────────────────
if [ -t 1 ]; then
    BOLD="\033[1m"; GREEN="\033[0;32m"; YELLOW="\033[0;33m"; RESET="\033[0m"
else
    BOLD=""; GREEN=""; YELLOW=""; RESET=""
fi

log_info()  { echo -e "${GREEN}[explayner]${RESET} $*"; }
log_warn()  { echo -e "${YELLOW}[explayner]${RESET} $*"; }
log_title() { echo -e "${BOLD}[explayner]${RESET} $*"; }

# ── 1. Ensure the explayner repo is available locally ────────────────────────
log_title "Step 1 — Ensure explayner is available locally"

if [ -d "${EXPLAYNER_LOCAL}/.git" ]; then
    log_info "Found ${EXPLAYNER_LOCAL} — pulling latest..."
    git -C "${EXPLAYNER_LOCAL}" pull --ff-only --quiet
else
    log_info "Cloning explayner into ${EXPLAYNER_LOCAL}..."
    mkdir -p "$(dirname "${EXPLAYNER_LOCAL}")"
    git clone --quiet "${EXPLAYNER_REPO}" "${EXPLAYNER_LOCAL}"
fi

# ── 2. Copy shared Python utilities into explayner/ ──────────────────────────
log_title "Step 2 — Install shared utilities"

mkdir -p "${PAPER_ROOT}/explayner"
cp "${EXPLAYNER_LOCAL}/src/narration.py"         "${PAPER_ROOT}/explayner/narration.py"
cp "${EXPLAYNER_LOCAL}/src/compile_narration.py" "${PAPER_ROOT}/explayner/compile_narration.py"
cp "${EXPLAYNER_LOCAL}/src/lint.py"              "${PAPER_ROOT}/explayner/lint.py"
log_info "Copied narration.py, compile_narration.py, and lint.py → explayner/"

# ── 3. Helper: write or replace a fenced section in a file ───────────────────
# write_section FILE HEADING CONTENT
# Writes:
#   <!-- explayner-architecture -->
#   ## HEADING
#   CONTENT
#   <!-- explayner-architecture -->
# If the markers are already present the section is replaced; otherwise it is appended.

write_section() {
    local target_file="$1"
    local heading="$2"
    local content="$3"

    local block
    block="$(printf '%s\n## %s\n\n%s\n\n%s' \
        "${SECTION_TAG}" "${heading}" "${content}" "${SECTION_TAG}")"

    if [ -f "${target_file}" ] && grep -q "${SECTION_TAG}" "${target_file}"; then
        # Replace existing section (Python one-liner — available everywhere)
        python3 - "${target_file}" "${SECTION_TAG}" "${block}" <<'PYEOF'
import sys, re, pathlib
path = pathlib.Path(sys.argv[1])
tag  = re.escape(sys.argv[2])
block = sys.argv[3]
text  = path.read_text(encoding="utf-8")
new_text = re.sub(
    rf'{tag}.*?{tag}',
    block,
    text,
    flags=re.DOTALL,
)
path.write_text(new_text, encoding="utf-8")
PYEOF
        log_info "Updated ${target_file}"
    else
        # Append section (create file if absent)
        if [ ! -f "${target_file}" ]; then
            touch "${target_file}"
        fi
        printf '\n%s\n' "${block}" >> "${target_file}"
        log_info "Wrote ${target_file}"
    fi
}

RULE_CONTENT="$(cat "${EXPLAYNER_LOCAL}/rules/explayner-architecture.md")"

# ── 3a. Cursor rule ───────────────────────────────────────────────────────────
log_title "Step 3a — Cursor rule"

mkdir -p "${PAPER_ROOT}/.cursor/rules"
CURSOR_FILE="${PAPER_ROOT}/.cursor/rules/explayner-architecture.mdc"

cat > "${CURSOR_FILE}" <<CURSOR_EOF
---
description: Architecture rules for explainer animations under explayner/
globs:
  - "explayner/**/*.py"
  - "explayner/**/*.yml"
alwaysApply: false
---

${RULE_CONTENT}
CURSOR_EOF
log_info "Wrote .cursor/rules/explayner-architecture.mdc"

# ── 3b. CLAUDE.md (Claude Code) ───────────────────────────────────────────────
log_title "Step 3b — CLAUDE.md"
write_section "${PAPER_ROOT}/CLAUDE.md" "Explayner Architecture" "${RULE_CONTENT}"

# ── 3c. AGENTS.md (OpenAI Codex) ─────────────────────────────────────────────
log_title "Step 3c — AGENTS.md"
write_section "${PAPER_ROOT}/AGENTS.md" "Explayner Architecture" "${RULE_CONTENT}"

# ── 3d. GitHub Copilot instructions ──────────────────────────────────────────
log_title "Step 3d — .github/copilot-instructions.md"
mkdir -p "${PAPER_ROOT}/.github"
write_section "${PAPER_ROOT}/.github/copilot-instructions.md" "Explayner Architecture" "${RULE_CONTENT}"

# ── 4. Update .gitignore ─────────────────────────────────────────────────────
# System files installed by explayner must not be committed to the paper repo.
# Generated timings.yml is also excluded.
log_title "Step 4 — .gitignore"

GITIGNORE="${PAPER_ROOT}/.gitignore"
GI_BEGIN="# BEGIN explayner"
GI_END="# END explayner"
GI_BLOCK="${GI_BEGIN}
# Explayner system files — managed by install.sh, do not commit.
explayner/narration.py
explayner/compile_narration.py
explayner/lint.py
# Generated by compile_narration.py — do not commit.
explayner/*/timings.yml
${GI_END}"

if [ -f "${GITIGNORE}" ] && grep -q "${GI_BEGIN}" "${GITIGNORE}"; then
    python3 - "${GITIGNORE}" "${GI_BEGIN}" "${GI_END}" "${GI_BLOCK}" <<'PYEOF'
import sys, pathlib
path      = pathlib.Path(sys.argv[1])
begin_tag = sys.argv[2]
end_tag   = sys.argv[3]
block     = sys.argv[4]
lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
out = []
inside = False
for line in lines:
    if line.rstrip() == begin_tag:
        inside = True
        continue
    if line.rstrip() == end_tag:
        inside = False
        continue
    if not inside:
        out.append(line)
# Append updated block
out.append("\n" + block + "\n")
path.write_text("".join(out), encoding="utf-8")
PYEOF
    log_info "Updated .gitignore"
else
    printf '\n%s\n' "${GI_BLOCK}" >> "${GITIGNORE}"
    log_info "Wrote .gitignore"
fi

# ── Done ─────────────────────────────────────────────────────────────────────
echo ""
log_title "Installation complete."
echo ""
echo "  explayner/narration.py         — shared NarrationTrack class"
echo "  explayner/compile_narration.py — shared compilation script"
echo "  .cursor/rules/explayner-architecture.mdc — Cursor AI rules"
echo "  CLAUDE.md, AGENTS.md, .github/copilot-instructions.md — other AI rules"
echo "  .gitignore                     — system files excluded from git"
echo ""
echo "  To add a new animation:"
echo "    mkdir explayner/<name>"
echo "    cp ${EXPLAYNER_LOCAL}/templates/render.py explayner/<name>/"
echo "    cp ${EXPLAYNER_LOCAL}/templates/narration_template.yml explayner/<name>/narration.yml"
echo "    cp ${EXPLAYNER_LOCAL}/templates/scene_timings_template.yml explayner/<name>/scene_timings.yml"
echo "    # write your Manim scene, then:"
echo "    cd explayner/<name> && python ../compile_narration.py"
