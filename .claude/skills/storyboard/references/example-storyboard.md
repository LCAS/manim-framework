# Worked example: a storyboard at the right level of detail

An abridged storyboard for Marc's ROSCon UK Education Workshop talk, based on its slides.
It shows the level of detail to aim for: a builder could implement each scene without
asking, and Marc could give the talk from the **Say** fields. Only three of the six scenes
are written out.

---

# A UK reference curriculum for robotic systems: storyboard

**Status:** agreed
**Last updated:** 2026-10-15

## Brief

- **Audience:** UK robotics academics and some industry partners at ROSCon UK; they teach
  or hire robotics graduates, know ROS well, and have opinions about their own programmes.
- **Occasion:** 2nd ROSCon UK Education Workshop, 22 October 2026.
- **Length:** 15 min
- **Output:** deck
- **Style:** lcas
- **Message:** The UK needs an open, community-owned reference curriculum for robotic
  systems, and this workshop can start it.
- **Takeaways:** (1) UK robotics degrees have no shared core today; (2) the proposal is a
  lean, mapped, open Body of Knowledge, not a national syllabus; (3) how to contribute.
- **Must include / avoid:** must not sound like Lincoln imposing its course design.
- **Source material:** last year's workshop notes, Marc's survey of UK programmes.

## Narrative arc

Problem, insight, solution. Open with what industry asks of graduates (the audience
recognises the gap), show that UK degrees have no shared core to close it, then propose an
open reference curriculum and say clearly what it is not, ending with the call to
contribute on GitHub.

## Scene list

| # | Scene class | Purpose (one idea) | Time |
|---|---|---|---|
| 1 | Title | Who, what, where | 0:30 |
| 2 | IndustryNeeds | Four capabilities employers ask for that degrees rarely make explicit | 2:30 |
| 3 | NoSharedCore | UK robotics degrees have many routes and no shared core | 2:30 |
| 4 | Proposal | An open reference curriculum, and what it is not | 3:30 |
| 5 | HowItWorks | Core, extended topics and pathways, mapped to accreditation | 3:00 |
| 6 | GetInvolved | How to contribute; repeat the message | 1:30 |

Total 13:30 of 15:00, leaving time for questions.

## Scenes

### Scene 2: IndustryNeeds: Four capabilities employers ask for

- **Purpose:** the audience agrees there is a gap between what industry needs and what
  degrees make explicit.
- **Time:** 2:30
- **On screen:** `heading("What industry needs from robotics graduates", subtitle)`, then a
  `uniform_row` of four `card`s with icon badges, filling the width above the footer.
- **Beats:**
  1. Heading and subtitle only.
  2. Card "Systems thinking" (requirements, architecture, interfaces, hazard analysis,
     integration and field trials).
  3. Card "Professional software practice" (version control, code review, testing, CI/CD,
     working in a codebase you did not write).
  4. Card "AI-assisted engineering" (using LLM coding assistants competently: specify,
     verify, own every line).
  5. Card "Simulation and digital twins" (simulation-based testing, the sim-to-real gap,
     models fed by data from real robots).
- **Say:** "Last year we asked employers what they need from our graduates. None of these
  four will surprise you, but ask yourself where in your programme each one is taught and
  assessed explicitly..." (one or two sentences per card).
- **Captions:** none
- **Facts:** [F1]
- **Assets:** none (icons are glyphs in `icon_badge`)
- **Build notes:** `ThemedSlide`, `fit_below(cards, heading)`; reveal each card with
  `FadeIn(shift=UP)` on its own beat.

### Scene 3: NoSharedCore: Many routes, no shared core

- **Purpose:** show with four numbers that there is no common core to build on.
- **Time:** 2:30
- **On screen:** heading, a `uniform_row` of four `stat_card`s (first one `strong=True`),
  and a one-line glossary of the acronyms underneath in `theme.MUTED`.
- **Beats:**
  1. Heading.
  2. "~35" named undergraduate robotics programmes across ~40 universities. (strong card)
  3. "4+" accreditation routes: IET, IMechE, BCS, or none.
  4. "2" programmes name ROS in their public module titles.
  5. "0" QAA Subject Benchmark Statements for robotics. Glossary appears with it (flows).
- **Say:** "Here is the landscape..." The "0" is the punchline: pause on it.
- **Captions:** none
- **Facts:** [F2], [F3], [F4], [F5]
- **Assets:** none
- **Build notes:** `GrowFromCenter` per card; glossary text from the style-gallery `Stats`
  scene.

### Scene 4: Proposal: An open reference curriculum, and what it is not

- **Purpose:** the proposal in four principles, and pre-empt the "national syllabus"
  objection.
- **Time:** 3:30
- **On screen:** left, four `icon_point`s (Body of Knowledge; Lean core, chosen depth;
  Mapped, not imposed; Open and versioned). Right, a navy `theme.SURFACE_STRONG` box
  "What it is not" with four `bullets(marker="✕")`.
- **Beats:**
  1. Heading and the first icon point.
  2. to 4. Remaining icon points, one per beat.
  5. The "What it is not" box with all four items (flows in one by one, about 1 second each).
- **Say:** stress "mapped, not imposed" and "open and versioned"; for the box: "This is
  the part I most want you to hear..."
- **Captions:** none
- **Facts:** none
- **Assets:** none
- **Build notes:** as the style-gallery `Proposal` scene; `fit_below` on the whole group so
  nothing touches the footer.

(Scenes 1, 5 and 6 omitted in this example.)

## Facts and sources

| ID | Claim (as shown) | Source | Checked |
|---|---|---|---|
| F1 | Employers ask for these four capabilities | Notes from the 1st ROSCon UK Education Workshop (Marc's Obsidian notes) | provided by Marc |
| F2 | ~35 named undergraduate robotics programmes across ~40 universities | Marc's survey of UK programme listings | provided by Marc, survey date to add |
| F3 | Accreditation routes: IET, IMechE, BCS, or none | same survey | provided by Marc |
| F4 | 2 programmes name ROS in public module titles | same survey | provided by Marc |
| F5 | No QAA Subject Benchmark Statement for robotics | QAA Subject Benchmark Statements list (link to add) | to verify |

**Illustrative values:** none.

## Open questions

- [ ] Add the survey date and method to F2 to F4.
- [ ] Link and verify the QAA list for F5.

## Decisions and feedback log

- 2026-10-10: chose problem-insight-solution over question-led; the audience already
  knows the question.
- 2026-10-15: moved "What it is not" into the Proposal scene instead of the end, to answer
  the objection when it arises. Status agreed.
