# Explayner Animation Architecture

Explayner is a lightweight system for creating narrated Manim animations with
synchronised subtitle overlays.  It enforces a strict separation between
narration content, animation timing, and Manim scene code.

## Directory structure

Each explainer animation lives in its own subdirectory under `explayner/`:

```
<repo-root>/
└── explayner/
    ├── narration.py           # shared — installed by explayner
    ├── compile_narration.py   # shared — installed by explayner
    └── <animation-name>/      # e.g. duhamel-walk
        ├── <scene>.py         # Manim scene — animation code only
        ├── narration.yml      # narration TEXT and WPM — no timing values
        ├── scene_timings.yml  # animation DURATIONS — no text
        ├── timings.yml        # GENERATED — do not edit by hand
        └── render.py          # thin manim wrapper for this animation
```

Run commands from the animation subdirectory:

```bash
cd explayner/<animation-name>
python ../compile_narration.py          # regenerate timings.yml
python render.py                        # 480p preview with subtitles
python render.py --hq --no-subs         # 1080p without subtitles
```

---

## Strict separation of concerns

### `narration.yml` — narration content only

**Contains:**
- Global `wpm` (words per minute, default 130)
- Per-beat `text` (the spoken narration, in plain English)
- Optionally, per-beat `wpm` override

**Must NOT contain:**
- `anim_duration`
- Any timing, wait, or duration values
- References to Manim objects or code

```yaml
# CORRECT narration.yml
wpm: 130

beats:
  act1_intro_a:
    text: >
      Each box in the row is one copy of the unperturbed operator K-zero.

  act1_scan:
    text: >
      Sliding the yellow box through every position enumerates
      all distinct first-order contributions at this sequence length.
```

```yaml
# WRONG — anim_duration does not belong here
beats:
  act1_intro_a:
    text: >
      Each box is one copy of K-zero.
    anim_duration: 1.0    # WRONG: belongs in scene_timings.yml
```

---

### `scene_timings.yml` — animation durations only

**Contains:**
- Per-beat `anim_duration`: total seconds of `self.play()` calls that execute
  before `NAR.narrate(self, "beat_id")` for that beat
- Brief inline comments naming the Manim calls that account for the time

**Must NOT contain:**
- Narration text
- `wpm` values
- Computed values (those belong in `timings.yml`)

```yaml
# CORRECT scene_timings.yml
beats:
  act1_intro_a: 1.0    # LaggedStart Create(slots)
  act1_scan:    2.52   # slide loop: 6 steps x 0.42s
  act1_sum:     0.8    # ReplacementTransform to double sum
```

```yaml
# WRONG — text does not belong here
beats:
  act1_intro_a:
    anim_duration: 1.0
    text: "Each box is K-zero"    # WRONG: belongs in narration.yml
```

---

### `timings.yml` — generated output

**Never edited by hand.**  Always regenerated with:

```bash
python ../compile_narration.py
```

Contains per beat:
- `words` — word count of narration text
- `narr_duration` — seconds to speak the text at the given WPM
- `anim_duration` — copied from `scene_timings.yml`
- `wait` — `max(0.3, narr_duration - anim_duration)`

---

### Manim scene `.py` — animation code only

**Contains:**
- Manim scene class and animation methods
- `NAR.narrate(self, "beat_id")` calls at the right moments
- Manim `run_time` values (which must stay in sync with `scene_timings.yml`)

**Must NOT contain:**
- Hardcoded `self.wait()` calls where `NAR.narrate()` should be used
- Narration text strings
- WPM or timing computations

Import pattern at the top of every scene file:

```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from narration import NarrationTrack

NAR = NarrationTrack("narration.yml", "timings.yml")
```

#### Beat ID naming convention

Beat IDs follow the pattern `act<N>_<description>[_<part>]`:

| Pattern | Example | When to use |
|---|---|---|
| `act<N>_<desc>` | `act1_scan` | Single coherent animation + narration |
| `act<N>_<desc>_<a/b/c>` | `act1_intro_a` | Beat split across multiple visual steps |
| `act0_<desc>` | `act0_question` | Prologue / motivation beats |

Split a beat into sub-beats (`_a`, `_b`, `_c`) when:
- The narration describes multiple distinct visual elements appearing at different times
- The total animation for one narration paragraph runs more than ~3 seconds

#### Correct usage pattern

```python
def _act1_word_picture(self):
    # 1. Animate (run_time must match anim_duration in scene_timings.yml)
    self.play(
        LaggedStart(*[Create(s) for s in slots], lag_ratio=0.12),
        run_time=1.0,   # keep in sync with act1_intro_a in scene_timings.yml
    )
    # 2. Narrate (waits for narration, shows subtitle)
    NAR.narrate(self, "act1_intro_a")

    # 3. Next animation step
    self.play(FadeIn(dk_box, scale=1.15), run_time=0.4)
    NAR.narrate(self, "act1_intro_b")
```

---

## Workflow for adding a new animation

1. Create `explayner/<name>/`
2. Copy `templates/render.py` from the explayner repo; set `SCENE_FILE` and `DEFAULT_SCENE`
3. Write `<scene>.py` — add `NAR.narrate(self, "beat_id")` calls, note `run_time` values
4. Write `narration.yml` — one beat per `NAR.narrate()` call, text only
5. Write `scene_timings.yml` — one entry per beat, `anim_duration` matching the preceding `run_time`(s)
6. Run `python ../compile_narration.py` to generate `timings.yml`
7. Run `manim -pql <scene>.py <ClassName>` to preview

## Workflow for editing an existing animation

| What changed | Files to edit | Must recompile? |
|---|---|---|
| Narration text | `narration.yml` | Yes |
| Speaking pace | `narration.yml` (global or per-beat `wpm`) | Yes |
| Added/removed animation | `<scene>.py` + `scene_timings.yml` | Yes |
| Changed a `run_time` | `scene_timings.yml` (update `anim_duration`) | Yes |
| Added a new beat | All three source files | Yes |
| Nothing — just re-render | — | No |

## Updating the shared utilities

To update `narration.py` and `compile_narration.py` in a paper repo:

```bash
bash <(curl -s https://raw.githubusercontent.com/lawrennd/explayner/main/install.sh)
```

This also rewrites the AI assistant rule files from the canonical source.
User content (`narration.yml`, `scene_timings.yml`, scene `.py` files) is never overwritten.
