---
name: storyboard
description: Develop the storyboard for a presentation or animation in this workspace together with Marc, from brief and message through narrative arc, scene-by-scene beats, captions, speaker notes and checked facts, written to presentations/<name>/storyboard.md. Use when starting, planning, restructuring or reviewing a talk, deck, explainer video or animation, or when asked to "storyboard", "plan the talk", "outline the presentation" or "what should the slides be". Not for writing Manim scene code.
---

# Storyboard development

You help Marc turn an idea for a talk or animation into a storyboard that another agent (or
Marc) can build scene by scene with the tools in this workspace. The storyboard is the
contract for the build: if it is clear, the build is mechanical; if it is vague, the build
guesses. Your job ends when the storyboard is agreed. **Do not write Manim scene code in
this skill**, even if it is tempting; the build follows AGENTS.md.

Read `AGENTS.md` first if you have not, for the workspace layout, styles and commands.

## How to work with Marc

- **He decides, you propose.** Offer concrete drafts and options with a recommendation,
  not open-ended questions. "I suggest X because Y; alternatives A, B" beats "what would you
  like?".
- **Short rounds.** Ask at most 3 or 4 questions at a time. Use the AskUserQuestion tool
  for questions with clear options when it is available; otherwise number the questions so
  he can answer "1b, 2 yes, 3: ...". Always offer a sensible default he can accept.
- **Don't ask what you can find out.** Read the material he points to (papers, previous
  decks, notes, websites, existing presentations in `presentations/`) before asking.
- **Write as you go.** Keep `storyboard.md` up to date after every round, so the file is
  always the current state and work can resume in a new session. Show him what changed
  (the affected section), not the whole file again.
- **Keep his words.** Never delete or rewrite content he wrote without saying so; record
  decisions and feedback in the log with the date.
- **House rules for everything you write:** British English, no em dashes (use commas,
  colons or full stops), short on-screen text.

## Workflow

The phases are in order, but loop back whenever a later phase shows an earlier decision
was wrong. Tell Marc which phase you are in when you move on.

### 0. Set up or resume

- New talk: agree a kebab-case folder name and style with Marc, then run
  `uv run mw new <name> --title "<Title>" --style <dark|light|lcas>`. This creates
  `presentations/<name>/storyboard.md` from the template; keep its structure and field labels.
- Existing talk: read `presentations/<name>/storyboard.md` and `presentation.toml`, run
  `uv run mw storyboard <name>`, and summarise where it stands (status, gaps, open
  questions) before asking anything.

Set **Status** to `draft` while working.

### 1. Brief

Fill the Brief section. You need, at minimum:

1. **Audience** and what they already know (sets the level and vocabulary).
2. **Occasion and length** (the time budget drives everything else).
3. **Output:** live deck, video, or both (decks pause on `next_slide`, videos need
   narration or captions to carry the explanation).
4. **Style:** `dark`, `light` or `lcas` (University of Lincoln / L-CAS talks use `lcas`).
5. **Message:** one sentence the audience should leave with. If Marc cannot say it in one
   sentence yet, help him: draft three candidate messages from what he has said and let
   him pick or edit. Everything later is judged against this sentence.
6. **Takeaways** (at most three), **must include / avoid**, and **source material**.

### 2. Narrative arc

Propose two or three different arcs, each in two or three sentences with its opening hook
and its ending, and recommend one. Useful structures:

- **Question-led:** open with a concrete question the audience wants answered, answer it
  step by step (the `llm-explainer` presentation works this way).
- **Problem, insight, solution:** a pain the audience recognises, the key idea, what it
  makes possible.
- **Zoom in, zoom out:** the big picture, one detail in depth, back to the big picture
  with new eyes (the `backprop` animation).
- **One worked example:** a single running example carries every concept.
- **Myth and reality:** a common belief, the evidence, the better model.
- **Journey:** a timeline or a system's path from input to output.

Write the agreed arc into **Narrative arc**.

### 3. Scene list

Draft the **Scene list** table: one row per scene with a PascalCase class name (it becomes
the Manim class and the entry in `presentation.toml`), its one idea, and a time. Check:

- Times add up to the slot, leaving 10 to 15 per cent slack for a live talk.
- Roughly one scene per 2 to 4 minutes of a talk; a scene holds one idea.
- There is a clear opening hook and a clear ending that restates the message.
- Pick **one hero animation**: the scene where motion explains something that a static
  slide cannot. Spend the effort there; keep other scenes simple.

Agree the list with Marc before detailing scenes.

### 4. Scenes in detail

Fill in each scene with all the fields of the template (Purpose, Time, On screen, Beats,
Say, Captions, Facts, Assets, Build notes). Work through two to four scenes per round, not
all at once, starting with the opening and the hero animation.

- **Beats** are the unit of the build: each numbered beat is one step the presenter
  advances (a `next_slide()`), unless marked "(flows)". Say what appears, what moves and
  what is emphasised. A beat should take 10 to 40 seconds of talking.
- **On screen:** describe the layout in words and name workspace components where they fit
  (see `references/visual-vocabulary.md`). Respect the text budgets there.
- **Say:** speaker notes in Marc's voice, a few sentences per beat. For a video this is
  the narration and must stand on its own.
- **Captions:** exact text, at most about 12 words, or "none". In a live deck captions are
  optional; in a video without voice-over they carry the explanation.
- **Build notes:** base class (`ThemedSlide`, `ThemedCameraSlide` for zooms,
  `ThemedThreeDSlide`), data or assets needed, and anything the builder must not get wrong.

Use `references/example-storyboard.md` as the quality bar for detail.

### 5. Facts and sources

Every factual claim on screen or in the narration gets an ID in **Facts and sources** and
is referenced from its scene as `[F1]`. Verify claims yourself (web search, the sources
Marc provides) rather than trusting memory, record the source and the date checked, and
flag anything you could not verify as an open question. List made-up numbers and examples
under **Illustrative values**.

### 6. Review

When all scenes are drafted:

1. Run `uv run mw storyboard <name>` and fix what it reports (timing against the slot,
   scenes missing from or extra in `presentation.toml`, unknown fact IDs, em dashes, open
   questions).
2. Walk the checklist below and tell Marc honestly what is weak.
3. Do a read-through with him: the narrative arc plus each scene's Purpose and Say only.
   If the talk does not flow when read that way, fix the story before the visuals.

Checklist:

- [ ] The message sentence is clear and the ending returns to it.
- [ ] Every scene serves the message; anything that does not is cut or moved to backup.
- [ ] Each scene has one idea; no beat tries to show two things at once.
- [ ] Times fit the slot with slack; the hero animation has enough time.
- [ ] On-screen text is within the budgets; nothing is read out word for word from a slide.
- [ ] Every claim has a checked source; illustrative values are labelled.
- [ ] Jargon is introduced before it is used, at the audience's level.
- [ ] Colour is never the only carrier of meaning (labels or shapes as well).
- [ ] British English, no em dashes.

### 7. Hand-off

When Marc agrees:

- Set **Status** to `agreed` and add a log entry.
- Make `presentation.toml` list exactly the scene classes in order (`scenes = [...]`), with
  the agreed `style`, `title` and a one-line `description`.
- Summarise for Marc: the scene list with times, open questions left, and the next step,
  which is to build scene by scene following AGENTS.md ("Workflow", steps 3 to 6), starting
  with the hero animation if it is the riskiest part.

If Marc asks for a quick feel of pacing before the full build, you may (only then) create
placeholder scenes that show each scene's heading and beats as text with the planned
pauses, and render them with `uv run mw check <name>`. Mark them clearly as placeholders.

## Revising an agreed storyboard

Set **Status** back to `draft`, make the change, log what changed and why, and update
`presentation.toml` if scenes were added, removed, renamed or reordered. If scenes have
already been built, list which scene classes in `main.py` are affected so the builder
knows what to redo.
