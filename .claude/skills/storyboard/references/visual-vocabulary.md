# Visual vocabulary for storyboards

How to describe what is on screen so it maps onto this workspace. Name these components in
a scene's **On screen** and **Build notes** fields. Everything listed exists in
`src/manim_workspace` (see `presentations/style-gallery` for each one rendered in every
style) or is standard Manim.

## Content type to component

| Content | Component | Notes |
|---|---|---|
| Opening slide | `self.title_slide(title, subtitle, footer, image=)` | lcas: Lincoln blue band, crest, spaced capitals, optional background photo |
| Slide heading | `heading(text, subtitle)` | centred in dark/light, top left in lcas |
| 2 to 4 parallel ideas | `card(title, body, icon=)` in a `uniform_row(...)` | one card per idea, revealed one per beat |
| Key numbers | `stat_card(value, label, strong=)` in a `uniform_row(...)` | one `strong=True` card for the headline number |
| A list with short explanations | `icon_point(icon, title, text)` stacked | max 4 or 5 items |
| Plain list | `bullets(lines, numbered=, marker=)` or `self.bullet_slide(...)` | each bullet a beat |
| "What it is / is not" contrast | `bullets(..., marker="✕")` inside a `theme.SURFACE_STRONG` box next to an icon list | see style-gallery `Proposal` |
| Emphasis of a few labels | `highlight_box(text, colour)` | `theme.POSITIVE` / `PRIMARY` / `NEGATIVE` |
| Proportions or probabilities | `bar_chart([(label, value), ...])` | values 0 to 1 |
| Tokens, tags, categories | `chip(text, colour)` | see llm-explainer |
| Running explanation | `self.caption(text)` | one caption at a time, about 12 words max |
| A framed area (chat window, panel) | `panel(width, height)` | |
| Functions, curves, data | Manim `Axes` + `axes.plot(...)` | keep curves inside the y range |
| Equations | `MathTex(r"...")` | needs LaTeX; build up term by term |
| Networks, graphs, pipelines | `Dot`/`Circle` nodes, `Line`/`Arrow` edges, `VGroup` | dense graphs render slowly, keep to low thousands of lines |
| Photos, screenshots, logos | `ImageMobject(path)` with the file in `assets/` | list it under **Assets** |

## Motion patterns (what moves, and why)

Motion should explain, not decorate. For each animated beat, say which pattern it is and
what the audience should notice.

| Pattern | Use it to show | Manim mechanism |
|---|---|---|
| Reveal one by one | a list or row where each item is discussed | `FadeIn`/`GrowFromCenter` per beat |
| Build up | a diagram or equation assembled from parts | `Create`, `Write`, `TransformMatchingTex` |
| Transform | one thing becoming another (before and after, A into B) | `Transform`, `ReplacementTransform` |
| Flow | data or signals moving through a system | `ShowPassingFlash` along edges, moving `Dot`s |
| Zoom in, zoom out | detail inside a big picture | `ThemedCameraSlide`, `frame.animate.scale(...)`, `Restore(frame)` |
| Parameter sweep | how an output changes with an input | `ValueTracker` + `always_redraw` |
| Highlight | where to look now | `Indicate`, `Circumscribe`, colour to `theme.ACCENT` |
| Loop | a repeating process while the speaker talks | `self.next_slide(loop=True)` ... `self.next_slide()` |
| Compare side by side | two options, before and after | two groups, then `Transform` or highlight differences |
| Grow a sequence | step-by-step generation (text, plans, paths) | add items to a laid-out group one at a time |

## Text budgets per beat

- Heading: one line, at most about 8 words.
- Cards: 4 per row at most; card body at most about 15 words.
- Bullets or icon points: at most 5, each at most about 12 words.
- Captions: one line, at most about 12 words.
- Avoid paragraphs on screen; put the explanation in **Say**.
- In `lcas` the footer band takes the bottom of the frame; plan less vertical content than
  in `dark` or `light`. `fit_below()` shrinks content to fit, but shrunken text is a sign
  the beat holds too much.

## Pacing

- A live talk: roughly one scene per 2 to 4 minutes, one beat per 10 to 40 seconds.
- A video: animation run times of 1 to 3 seconds per change, then a pause long enough to
  read (about 0.3 seconds per word of new on-screen text).
- First appearance of a new idea gets a slow, single animation; repeats can be fast.
- Speed up deliberately to show "and so on" (the llm-explainer generation loop slows for
  the first tokens, then accelerates).

## Anti-patterns

- Animating text in for no reason (every bullet flying in from a different side).
- Two things moving at once that the audience must both follow.
- Reading the slide: on-screen text that duplicates the speaker notes.
- A dense static slide disguised as an animation; if nothing needs to move, a static beat
  is fine.
- Hard-coded colours, which break the other styles; use `theme.*` names in Build notes.
