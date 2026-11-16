"""Reusable building blocks (mobject factories) for presentations.

Everything here returns plain Manim mobjects, so it works in any Scene or Slide.
"""

from __future__ import annotations

from collections.abc import Sequence

from manim import (
    DOWN, LEFT, RIGHT, UP, ORIGIN, BOLD, NORMAL,
    Line, Rectangle, RoundedRectangle, SurroundingRectangle, Text, VGroup,
)

from . import theme


def T(text: str, size: float = theme.BODY_SIZE, color=theme.TEXT, weight=NORMAL, **kw) -> Text:
    """Text in the house font. Use this instead of Text() so fonts stay consistent."""
    f = theme.font()
    if f:
        kw.setdefault("font", f)
    return Text(text, font_size=size, color=color, weight=weight, **kw)


def wrap(words: Sequence[str] | str, size: float = theme.BODY_SIZE, max_width: float = 11.5) -> str:
    """Greedy word wrap measured with the real font. Returns text with newlines.

    Accepts a string or a list of tokens; tokens '.' and ',' attach to the previous word.
    """
    tokens = words.split() if isinstance(words, str) else list(words)
    lines: list[str] = []
    cur = ""
    for tok in tokens:
        cand = cur + tok if (tok in ".,;:!?" or not cur) else f"{cur} {tok}"
        if cur and T(cand, size).width > max_width:
            lines.append(cur)
            cur = tok
        else:
            cur = cand
    lines.append(cur)
    return "\n".join(lines)


def chip(text: str, color, size: float = theme.BODY_SIZE) -> VGroup:
    """A rounded, tinted label, e.g. for tokens or tags. Returns VGroup(box, text)."""
    t = T(text, size)
    box = SurroundingRectangle(t, buff=0.12, corner_radius=0.1, color=color, stroke_width=2)
    box.set_fill(color, 0.25)
    return VGroup(box, t)


def panel(width: float, height: float, color=theme.SUBTLE, fill_opacity: float = 0.0) -> RoundedRectangle:
    """A framed area for grouping content (chat windows, side panels)."""
    p = RoundedRectangle(width=width, height=height, corner_radius=0.25,
                         stroke_color=color, stroke_width=2)
    return p.set_fill(theme.BACKGROUND, fill_opacity)


def bar_chart(items: Sequence[tuple[str, float]], max_bar: float = 4.3, row_gap: float = 0.68,
              label_size: float = 24, color=theme.PRIMARY) -> VGroup:
    """Horizontal bar chart of (label, value in 0..1) rows, top to bottom.

    Returns VGroup of rows; each row is VGroup(label, bar, percentage). Position the
    result with .move_to()/.next_to(); labels are right-aligned against the bars.
    """
    rows = VGroup()
    for r, (label, p) in enumerate(items):
        y = -row_gap * r
        lab = T(label, label_size)
        lab.move_to([0, y, 0]).align_to([-0.2, 0, 0], RIGHT)
        bar = Rectangle(width=max(0.03, max_bar * p), height=0.42, stroke_width=0)
        bar.set_fill(color, 1).move_to([0, y, 0], aligned_edge=LEFT)
        pct = T(f"{round(p * 100)}%", label_size - 2, theme.SUBTLE).next_to(bar, RIGHT, buff=0.12)
        rows.add(VGroup(lab, bar, pct))
    return rows


def bullets(lines: Sequence[str], size: float = theme.BODY_SIZE, marker_color=theme.ACCENT,
            numbered: bool = False, buff: float = 0.35) -> VGroup:
    """A left-aligned bullet (or numbered) list. Reveal items one by one with LaggedStart."""
    items = VGroup()
    for i, line in enumerate(lines, 1):
        marker = T(f"{i}" if numbered else "•", size, marker_color, weight=BOLD)
        items.add(VGroup(marker, T(line, size)).arrange(RIGHT, buff=0.3, aligned_edge=UP))
    return items.arrange(DOWN, aligned_edge=LEFT, buff=buff)


def title_card(title: str, subtitle: str | None = None, footer: str | None = None) -> VGroup:
    """Title, optional subtitle and footer (e.g. speaker and venue), centred."""
    g = VGroup(T(title, theme.TITLE_SIZE, weight=BOLD))
    if subtitle:
        g.add(T(subtitle, theme.HEADING_SIZE - 6, theme.MUTED))
    g.arrange(DOWN, buff=0.4).move_to(UP * 0.4)
    rule = Line(LEFT * 2, RIGHT * 2, color=theme.ACCENT, stroke_width=3).next_to(g, DOWN, buff=0.5)
    g.add(rule)
    if footer:
        g.add(T(footer, theme.CAPTION_SIZE, theme.SUBTLE).next_to(rule, DOWN, buff=0.5))
    return g


def heading(text: str) -> Text:
    """Slide heading placed at the top of the frame."""
    return T(text, theme.HEADING_SIZE, weight=BOLD).to_edge(UP, buff=0.5)


__all__ = ["T", "wrap", "chip", "panel", "bar_chart", "bullets", "title_card", "heading", "ORIGIN"]
