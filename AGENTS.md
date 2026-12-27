# AGENTS.md: how to work in this workspace

Instructions for AI coding agents (Claude Code, GitHub Copilot, Codex, Cursor and others) and
for humans working with them. Read this whole file before changing anything.

## What this repository is

A framework for **Manim Community** animations that become **interactive slide decks**
(via manim-slides, exported to HTML/RevealJS or PowerPoint) or **videos**. Each presentation
lives in its own folder under `presentations/` in a separate content repository and uses
the shared library (`src/manim_workspace`) for styles and building blocks. See
[README.md](README.md) for the tag-pinned setup.

Owner: Marc Hanheide. Write all on-screen text, comments and docs in **British English**, and
**do not use em dashes** (use commas, colons or full stops instead).

## Layout

```
pyproject.toml            uv project; dependencies pinned here (see "Versions")
.claude/skills/storyboard/  the storyboard skill: how to develop a storyboard with Marc
                          (SKILL.md, references/visual-vocabulary.md)
src/manim_workspace/      shared library, imported by every presentation
  theme.py                the styles ("dark", "light", "lcas", "uol"): colours, fonts, footer, safe area
  components.py           T(), heading(), bullets(), card(), stat_card(), uniform_row(), icon_point(),
                          highlight_box(), fit_below(), bar_chart(), chip(), panel(), wrap(), ...
  scenes.py               ThemedSlide, ThemedCameraSlide, ThemedThreeDSlide (+ title_slide(),
                          caption(), clear_all(), bullet_slide(), show_chrome())
  assets/logos/           University of Lincoln and L-CAS logos (white and blue) used by "lcas" and "uol"
  templates/_template/    bundled starter copied by `mw new`
  cli.py                  the `mw` command
presentations/            content workspace (in the presentations repository)
  <name>/                 one folder per presentation (kebab-case)
    presentation.toml     title, description, style, scene file, ordered list of scenes
    storyboard.md         the plan: audience, message, scene-by-scene intent, facts with sources
    main.py               the scenes (split into more files only if it grows large)
    assets/               optional images, SVGs, data used by the scenes (committed)
    media/ slides/ exports/   generated output (git-ignored, never edit by hand)
```

## Commands (run from the content repository root via `uv run`)

| Command | What it does |
|---|---|
| `uv run mw list` | list presentations |
| `uv run mw new <name> --title "..." --style lcas` | create `presentations/<name>` from the template |
| `uv run mw storyboard <name>` | check `storyboard.md`: timing against the slot, scenes vs `presentation.toml`, fact IDs, em dashes, open questions |
| `uv run mw check <name> [Scene ...]` | low-quality render, then a contact sheet per scene in `exports/check/<Scene>.png` |
| `uv run mw render <name> [Scene ...] [-q l\|m\|h\|k] [-s] [-n 3,7]` | render videos; `-s` last frame only, `-n` only animations 3 to 7 |
| `uv run mw slides <name> [--to html\|pptx\|pdf] [--one-file]` | render with manim-slides (1080p) and export a deck to `exports/` |
| `uv run mw present <name>` | render (720p) and open the manim-slides presenter window |
| `uv run mw video <name> [--pause S]` | render all scenes at 1080p and join them into `exports/<name>.mp4`, holding S seconds (default 2) at each `next_slide()` |

`<name>` can also be a path to the presentation folder. `check`, `render`, `slides`,
`present` and `video` accept `--style dark|light|lcas|uol` to override the style for that run;
outputs then get a `-<style>` suffix (e.g. `exports/check/Intro-light.png`). Never install packages with pip; use
`uv add <package>` (it updates `pyproject.toml` and `uv.lock`). Never touch `.venv` directly.

## Workflow for a new presentation or animation

1. **Storyboard first.** Develop `storyboard.md` with the user by following
   `.claude/skills/storyboard/SKILL.md` (Claude Code loads it as the `storyboard` skill; other
   agents should read and follow that file). It covers the brief, the one-sentence message,
   the narrative arc, scene-by-scene beats, captions, speaker notes and checked facts, and
   ends with `**Status:** agreed`. Do not write scene code until the storyboard is agreed,
   unless the user asks you to go straight ahead.
2. **Check facts.** Any factual claim shown on screen must be verified (web search) and listed
   with its source under "Facts and sources" in the storyboard. Mark illustrative numbers as such.
3. **Build one scene at a time** in `main.py` from its storyboard entry: one class per
   `### Scene N: ClassName` heading, one `self.next_slide()` per numbered beat (unless the
   beat is marked "(flows)"), captions and on-screen text exactly as written, components as
   named in **On screen** / **Build notes**. `presentation.toml` lists the classes in order;
   `uv run mw storyboard <name>` reports any mismatch. If the build shows the storyboard
   is wrong, update the storyboard (and its log) rather than silently diverging.
4. **Check every scene visually** with `uv run mw check <name> <Scene>` and **look at the
   contact sheet image** (`exports/check/<Scene>.png`) before saying a scene is done. Fix any:
   text overlapping text or lines, content outside the frame or the safe area, labels cut off,
   unreadably small text, two captions visible at once, objects left on screen by mistake.
   Use `--frames 24` for long scenes, or `-s` / `-n` with `mw render` to inspect one moment.
5. **Report** to the user with the contact sheet and what changed; record decisions and user
   feedback in the storyboard's "Decisions and feedback log".
6. **Export** only when asked: `mw slides` (deck) and/or `mw video`.

Work only inside the presentation you were asked about. Change `src/manim_workspace` only when
the user asks for a style or shared-component change, or when a reusable component clearly
belongs there; then re-run `mw check` on every presentation, since they all depend on it.

## Styles

Four styles are defined in `src/manim_workspace/theme.py` (`STYLES`):

| Style | Look | Use for |
|---|---|---|
| `dark` | near-black background, Inter, yellow accent | explainer videos, the default |
| `light` | off-white background, Inter, blue and orange | general talks, printed handouts |
| `lcas` | white background, Lincoln blue (#002D5F), Calibri (Carlito fallback), blue footer band with University of Lincoln and L-CAS logos, spaced-capitals title slide | University of Lincoln and L-CAS talks |
| `uol` | as `lcas`, but without the L-CAS logo (`LCAS_LOGO=False`) | University of Lincoln teaching and talks outside L-CAS |

The style is set by `style = "..."` in `presentation.toml` (`mw new --style lcas` fills it in).
A scene class may also set `style = "..."` (used when rendering directly, e.g. with Sideview);
`presentation.toml` and `--style` take priority.

Rules so a presentation works in any style:
- Never hard-code colours. Use `theme.TEXT`, `theme.HEADING`, `theme.MUTED`, `theme.PRIMARY`,
  `theme.ACCENT`, `theme.POSITIVE`, `theme.NEGATIVE`, `theme.SURFACE` (card fill),
  `theme.SURFACE_STRONG` (highlight fill) with `theme.SURFACE_STRONG_TEXT`, `theme.PALETTE`.
- Read `theme.X` inside `construct()` or functions, never at module level or in default
  arguments: the style is activated when the scene starts.
- Keep content between `theme.SAFE_BOTTOM` and `theme.SAFE_TOP` (in `lcas` the footer band
  takes the bottom 1.4 units). `fit_below(group, heading)` places a group under the heading
  and shrinks it to fit; use it for rows of cards and lists.
- `heading()` is centred in dark/light and top-left in lcas; `title_slide()` draws each
  style's own title page (lcas: blue band, crest, spaced capitals, optional `image=` photo).
- If a presentation is meant for more than one style, run `mw check` in each.

## Running in Docker (no system installs)

`docker/Dockerfile` builds the non-Python environment (Cairo, Pango, ffmpeg, LaTeX with dvisvgm,
Inter and Carlito fonts, uv); `docker/mw-docker.sh` runs a command in it. Python dependencies are
not baked in: `uv sync` fills the content repository's own `.venv` (git-ignored).

```bash
docker/mw-docker.sh build                           # build or rebuild the image manim-workspace:latest
docker/mw-docker.sh -C ../manim-presentations uv sync
docker/mw-docker.sh -C ../manim-presentations mw check particle-filter-localisation
```

`-C` names the content repository; its parent directory is mounted at `/work`, so the sibling
`../manim-workspace` checkout that its `pyproject.toml` points to is found. Use this where
Manim's libraries cannot be installed directly (for example agent containers). Rebuild the image
only when the Dockerfile changes. `mw present` needs a display and does not work in the image;
use `check`, `render`, `slides` and `video`.

## Writing scenes

```python
from manim import *
from manim_workspace import ThemedSlide, T, heading, bullets, bar_chart, theme


class MyScene(ThemedSlide):          # ThemedCameraSlide for zooms, ThemedThreeDSlide for 3D
    def construct(self):
        self.title_slide("Title", "Subtitle", "Speaker · Venue · Date")
        self.next_slide(notes="Speaker notes for this step")   # pause in the deck
        self.clear_all()
        ...
        self.caption("One caption at a time at the bottom")   # replaces the previous caption
        self.next_slide(loop=True)    # this step loops until the presenter continues
        self.play(...)
        self.next_slide()             # ends the loop
```

- `self.next_slide()` marks a pause in the deck; in `mw video` it becomes a hold of `--pause`
  seconds (default 2, `--pause 0` for none), so the same code serves both outputs. Prefer
  `next_slide()` over long `self.wait()` calls in decks. End a scene with `self.next_slide()`
  so its last frame is held in a video (a trailing pause adds no slide to the deck).
- Use `T()` (style font) instead of `Text()`, and colours from `theme` (see "Styles").
- Use `self.caption()` for running explanations; never place two captions at once.
- Keep content inside the safe area: `|x| <= theme.SAFE_X` (6.6) and
  `theme.SAFE_BOTTOM <= y <= theme.SAFE_TOP`. Captions occupy the strip just above SAFE_BOTTOM.
- Put tunable numbers (sizes, layout constants, data) at the top of `main.py` as constants.
- Maths: `MathTex(r"...")` needs LaTeX (installed per README). Use raw strings.
- One idea per scene class; long talks get several scenes rather than one huge `construct`.

## Lessons learnt (avoid these known pitfalls)

- **Plotted functions** must stay within the `Axes` `y_range` over their `x_range`, or they draw
  off the axes. Check the curve's maximum before choosing ranges.
- **`axes.get_graph_label()`** often overlaps the curve; a label in a corner
  (`.to_corner(UL)`) or with explicit `x_val`/`direction` is more reliable.
- **Moving dots along curves**: `always_redraw(lambda: Dot(axes.i2gp(t.get_value(), graph)))`
  with a `ValueTracker` `t`.
- **Camera zoom** (`ThemedCameraSlide`): `frame = self.camera.frame; frame.save_state()`, then
  `frame.animate.scale(s).move_to(p)` and `Restore(frame)`. Stroke widths scale with the zoom,
  and text added while zoomed must be scaled by `s` to look normal.
- **`Text` indexing skips whitespace**: `Text("a b")[1]` is "b". Useful for revealing tokens
  of a pre-laid-out paragraph (`components.wrap()` + slicing).
- **Captions crossfading** look messy; `self.caption()` already fades out, then in.
- **Arcs between labels**: `CubicBezier(a, a + UP*h, b + UP*h, b)` gives clean "rainbow"
  arcs above a row; `ArcBetweenPoints` bulges in a direction that depends on point order.
- **Thousands of mobjects** (dense networks) render slowly; prefer `LaggedStart` over many
  `self.play` calls and keep line counts in the low thousands.
- **Images fading in** (`FadeIn(ImageMobject)`) crash with Pillow 12+ under Manim 0.21
  ("Invalid mode for data type"); Pillow is pinned below 12 for this reason.
- **`Text.text` loses spaces**; keep the original string if you need to re-wrap text later.
- **Wrapped text**: `T()` uses `line_spacing=0.8` for multi-line text; Pango's default is cramped.
- **Speaker notes** go to the slide that *starts* at a `next_slide()` call: write
  `self.next_slide(notes="...")` at the beginning of the beat the note describes (a call
  before the first animation is fine), not at its end, or every note is one slide late and the
  last one is lost. Check with python-pptx after `mw slides --to pptx`.
- `mw check` renders at 480p/15 fps: thin lines and small text look worse than at 1080p. Judge
  layout there, judge fine detail with `uv run mw render <name> <Scene> -q h -s`.

## Versions

- Manim is pinned to `>=0.19,<0.22`: manim-slides 5.7.0 is not compatible with Manim 0.22
  (it uses removed config options such as `write_to_movie`). Lift the pin only after testing a
  newer manim-slides with `mw slides` on every presentation.
- Pillow is pinned to `<12` (see "Lessons learnt"); lift it together with the Manim pin.
- Python 3.13, managed by uv (`.python-version`).

## Definition of done for a scene

- [ ] Listed in `presentation.toml`, described in `storyboard.md`; `mw storyboard` reports OK
- [ ] Facts on screen verified, sources in the storyboard
- [ ] `mw check` contact sheet inspected: no overlaps, clipping or leftover objects
- [ ] Pauses (`next_slide`) where the presenter will talk
- [ ] British English, no em dashes, style font and `theme` colours only
- [ ] Checked in every style the presentation is meant for
