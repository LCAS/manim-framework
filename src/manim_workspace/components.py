"""Reusable building blocks (mobject factories) for presentations.

Everything returns plain Manim mobjects and follows the active style in `theme`.
Colour arguments default to None, meaning "use the style's colour".
"""

from __future__ import annotations

from collections.abc import Sequence

from manim import (
    DOWN, LEFT, ORIGIN, RIGHT, UP, UL, BOLD, NORMAL,
    Circle, Line, MarkupText, Mobject, Rectangle, RoundedRectangle, SurroundingRectangle,
    Text, VGroup,
)

from . import theme


def _c(value, default):
    return default if value is None else value


def T(text: str, size: float | None = None, color=None, weight=NORMAL, **kw) -> Text:
    """Text in the style's font and colour. Use this instead of Text()."""
    f = theme.font()
    if f:
        kw.setdefault("font", f)
    if "\n" in text:
        kw.setdefault("line_spacing", 0.8)   # Pango's default is too tight for most fonts
    return Text(text, font_size=_c(size, theme.BODY_SIZE), color=_c(color, theme.TEXT),
                weight=weight, **kw)


def spaced_caps(text: str, size: float | None = None, color=None, spacing: float = 0.12,
                weight=NORMAL) -> MarkupText:
    """Upper-case text with wide letter spacing (lcas title style). spacing is in em."""
    size = _c(size, theme.HEADING_SIZE)
    f = theme.font()
    ls = int(spacing * size * 1024 * 0.75)  # Pango units (1/1024 pt); Manim font_size ~ 1.33 pt
    esc = text.upper().replace("&", "&amp;").replace("<", "&lt;")
    lines = "\n".join(f'<span letter_spacing="{ls}">{line}</span>' for line in esc.split("\n"))
    return MarkupText(lines, font_size=size, color=_c(color, theme.TEXT), weight=weight,
                      **({"font": f} if f else {}))


def wrap(words: Sequence[str] | str, size: float | None = None, max_width: float = 11.5,
         measure=None) -> str:
    """Greedy word wrap measured with the real font. Returns text with newlines.

    Accepts a string or a list of tokens; tokens '.' and ',' attach to the previous word.
    `measure` (optional) is a function str -> width, e.g. for spaced capitals.
    """
    size = _c(size, theme.BODY_SIZE)
    measure = measure or (lambda s: T(s, size).width)
    tokens = words.split() if isinstance(words, str) else list(words)
    lines: list[str] = []
    cur = ""
    for tok in tokens:
        cand = cur + tok if (tok in ".,;:!?" or not cur) else f"{cur} {tok}"
        if cur and measure(cand) > max_width:
            lines.append(cur)
            cur = tok
        else:
            cur = cand
    lines.append(cur)
    return "\n".join(lines)


def chip(text: str, color, size: float | None = None) -> VGroup:
    """A rounded, tinted label, e.g. for tokens or tags. Returns VGroup(box, text)."""
    t = T(text, size)
    box = SurroundingRectangle(t, buff=0.12, corner_radius=0.1, color=color, stroke_width=2)
    box.set_fill(color, 0.25)
    return VGroup(box, t)


def panel(width: float, height: float, color=None, fill=None, fill_opacity: float = 0.0) -> RoundedRectangle:
    """A framed area for grouping content (chat windows, side panels)."""
    p = RoundedRectangle(width=width, height=height, corner_radius=0.25,
                         stroke_color=_c(color, theme.SUBTLE), stroke_width=2)
    return p.set_fill(_c(fill, theme.BACKGROUND), fill_opacity)


def bar_chart(items: Sequence[tuple[str, float]], max_bar: float = 4.3, row_gap: float = 0.68,
              label_size: float = 24, color=None) -> VGroup:
    """Horizontal bar chart of (label, value in 0..1) rows, top to bottom.

    Returns VGroup of rows; each row is VGroup(label, bar, percentage).
    """
    rows = VGroup()
    for r, (label, p) in enumerate(items):
        y = -row_gap * r
        lab = T(label, label_size)
        lab.move_to([0, y, 0]).align_to([-0.2, 0, 0], RIGHT)
        bar = Rectangle(width=max(0.03, max_bar * p), height=0.42, stroke_width=0)
        bar.set_fill(_c(color, theme.PRIMARY), 1).move_to([0, y, 0], aligned_edge=LEFT)
        pct = T(f"{round(p * 100)}%", label_size - 2, theme.SUBTLE).next_to(bar, RIGHT, buff=0.12)
        rows.add(VGroup(lab, bar, pct))
    return rows


def bullets(lines: Sequence[str], size: float | None = None, marker_color=None, color=None,
            numbered: bool = False, marker: str = "•", buff: float = 0.35,
            max_width: float | None = None) -> VGroup:
    """A left-aligned bullet (or numbered) list. marker can be e.g. "•", "✕", "✓".

    max_width wraps each item so the whole list (markers included) fits that width.
    """
    size = _c(size, theme.BODY_SIZE)
    items = VGroup()
    for i, line in enumerate(lines, 1):
        m = T(f"{i}" if numbered else marker, size, _c(marker_color, theme.ACCENT), weight=BOLD)
        if max_width:
            line = wrap(line, size, max_width - m.width - 0.3)
        items.add(VGroup(m, T(line, size, color)).arrange(RIGHT, buff=0.3, aligned_edge=UP))
    return items.arrange(DOWN, aligned_edge=LEFT, buff=buff)


def fit_below(mob: Mobject, anchor: Mobject, buff: float = 0.45, align_left: bool | None = None):
    """Place mob below anchor (e.g. a heading) and shrink it if needed so it stays inside
    the safe area of the active style (above the lcas footer band, within SAFE_X).

    align_left: True aligns with the anchor's left edge, False centres on the frame,
    None (default) left-aligns in styles with a left-aligned heading (lcas)."""
    left = align_left if align_left is not None else theme.FOOTER
    mob.next_to(anchor, DOWN, buff=buff)
    if left:
        mob.align_to(anchor, LEFT)
    else:
        mob.set_x(0)
    avail_h = anchor.get_bottom()[1] - buff - theme.SAFE_BOTTOM
    scale = min(1.0, avail_h / mob.height, 2 * theme.SAFE_X / mob.width)
    if scale < 1.0:
        top_left = mob.get_corner(UL)
        mob.scale(scale)
        if left:
            mob.move_to(top_left, aligned_edge=UL)
        else:
            mob.next_to(anchor, DOWN, buff=buff).set_x(0)
    return mob


def heading(text: str, subtitle: str | None = None) -> VGroup:
    """Slide heading (and optional grey sub-line) at the top of the frame.

    Centred in "dark"/"light"; top-left aligned in "lcas", like the PowerPoint template.
    """
    h = T(text, theme.HEADING_SIZE, theme.HEADING, weight=BOLD)
    g = VGroup(h)
    if subtitle:
        g.add(T(subtitle, theme.BODY_SIZE - 6, theme.SUBTLE))
        g.arrange(DOWN, buff=0.25, aligned_edge=LEFT if theme.FOOTER else ORIGIN)
    if g.width > 2 * theme.SAFE_X:
        g.scale_to_fit_width(2 * theme.SAFE_X)
    if theme.FOOTER:
        g.to_corner(UL, buff=0.55)
    else:
        g.to_edge(UP, buff=0.5)
    return g


def title_card(title: str, subtitle: str | None = None, footer: str | None = None) -> VGroup:
    """Centred title, subtitle, accent rule and footer line (dark and light styles)."""
    width = 2 * theme.SAFE_X - 1
    g = VGroup(T(wrap(title, theme.TITLE_SIZE, width,
                      measure=lambda s: T(s, theme.TITLE_SIZE, weight=BOLD).width),
                 theme.TITLE_SIZE, theme.HEADING, weight=BOLD))
    if subtitle:
        g.add(T(wrap(subtitle, theme.HEADING_SIZE - 10, width), theme.HEADING_SIZE - 10, theme.MUTED))
    g.arrange(DOWN, buff=0.4).move_to(UP * 0.4)
    rule = Line(LEFT * 2, RIGHT * 2, color=theme.ACCENT, stroke_width=3).next_to(g, DOWN, buff=0.5)
    g.add(rule)
    if footer:
        g.add(T(footer, theme.CAPTION_SIZE, theme.SUBTLE).next_to(rule, DOWN, buff=0.5))
    return g


def icon_badge(icon: str | Mobject, radius: float = 0.42, fill=None, color=None) -> VGroup:
    """A filled circle with a glyph or small mobject inside (as in the lcas cards)."""
    c = Circle(radius=radius, stroke_width=0).set_fill(_c(fill, theme.PRIMARY), 1)
    if isinstance(icon, str):
        icon = T(icon, radius * 70, _c(color, "#FFFFFF"), weight=BOLD)
    icon.scale_to_fit_height(min(icon.height, radius * 1.05)).move_to(c)
    return VGroup(c, icon)


def _boxed(content: VGroup, width: float, height: float | None, fill, pad: float) -> VGroup:
    """Put content top-left inside a rounded box; height None means fit the content."""
    h = max(height or 0, content.height + 2 * pad)
    box = RoundedRectangle(width=width, height=h, corner_radius=0.22, stroke_width=0)
    box.set_fill(fill, 1)
    content.move_to(box.get_corner(UL) + [pad, -pad, 0], aligned_edge=UL)
    return VGroup(box, content)


def card(title: str, body: str = "", width: float = 2.95, height: float | None = None,
         icon: str | Mobject | None = None, strong: bool = False, pad: float = 0.3,
         title_size: float = 24, body_size: float = 20) -> VGroup:
    """A rounded card with optional icon badge, bold title and wrapped body text.

    height None fits the content; use uniform_row() to give a row of cards equal heights.
    strong=True uses the dark highlight fill (e.g. the key card in a row).
    Returns VGroup(box, content).
    """
    fill = theme.SURFACE_STRONG if strong else theme.SURFACE
    title_col = theme.SURFACE_STRONG_TEXT if strong else theme.PRIMARY
    body_col = theme.SURFACE_STRONG_TEXT if strong else theme.SURFACE_TEXT
    inner = width - 2 * pad
    content = VGroup()
    if icon is not None:
        content.add(icon_badge(icon, fill=theme.SURFACE_STRONG_TEXT if strong else theme.PRIMARY,
                               color=theme.SURFACE_STRONG if strong else "#FFFFFF"))
    content.add(T(wrap(title, title_size, inner, measure=lambda s: T(s, title_size, weight=BOLD).width),
                  title_size, title_col, weight=BOLD))
    if body:
        content.add(T(wrap(body, body_size, inner), body_size, body_col))
    content.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
    return _boxed(content, width, height, fill, pad)


def stat_card(value: str, label: str, width: float = 2.95, height: float | None = None,
              strong: bool = False, pad: float = 0.3) -> VGroup:
    """A big number with a short explanation underneath (e.g. "~35" / "named programmes")."""
    fill = theme.SURFACE_STRONG if strong else theme.SURFACE
    fg = theme.SURFACE_STRONG_TEXT if strong else theme.PRIMARY
    body_col = theme.SURFACE_STRONG_TEXT if strong else theme.SURFACE_TEXT
    num = T(value, 96, fg, weight=BOLD)
    lab = T(wrap(label, 24, width - 2 * pad), 24, body_col)
    content = VGroup(num, lab).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
    return _boxed(content, width, height, fill, pad)


def uniform_row(*cards: VGroup, buff: float = 0.3) -> VGroup:
    """Arrange cards side by side, top-aligned, all stretched to the tallest one's height."""
    tallest = max(c[0].height for c in cards)
    for c in cards:
        top = c[0].get_top()
        c[0].stretch_to_fit_height(tallest)
        c[0].move_to(top, aligned_edge=UP)
    return VGroup(*cards).arrange(RIGHT, buff=buff, aligned_edge=UP)


def icon_point(icon: str | Mobject, title: str, text: str = "", width: float = 6.5) -> VGroup:
    """Icon badge on the left, bold title and grey text on the right (a list item)."""
    badge = icon_badge(icon, radius=0.38)
    words = VGroup(T(title, 26, theme.PRIMARY, weight=BOLD))
    if text:
        words.add(T(wrap(text, 22, width - 1.1), 22, theme.MUTED))
    words.arrange(DOWN, aligned_edge=LEFT, buff=0.12)
    return VGroup(badge, words).arrange(RIGHT, buff=0.3, aligned_edge=UP)


def highlight_box(text: str, color=None, width: float = 2.6, height: float = 1.6,
                  size: float = 28) -> VGroup:
    """A filled rounded box with centred white text (green/navy/red highlights in lcas)."""
    box = RoundedRectangle(width=width, height=height, corner_radius=0.22,
                           stroke_color=theme.TEXT, stroke_width=1)
    box.set_fill(_c(color, theme.PRIMARY), 1)
    t = T(wrap(text, size, width - 0.3), size, "#FFFFFF").move_to(box)
    return VGroup(box, t)


__all__ = [
    "T", "spaced_caps", "wrap", "fit_below", "chip", "panel", "bar_chart", "bullets", "heading", "title_card",
    "icon_badge", "card", "stat_card", "uniform_row", "icon_point", "highlight_box",
]
