"""Shared visual identity for all presentations in this workspace.

Change colours or fonts here and every presentation picks them up.
"""

from __future__ import annotations

from functools import lru_cache

from manim import (
    BLUE_C, BLUE_D, BLUE_E, GOLD, GREEN_C, GREY_A, GREY_B, GREY_C, GREY_D,
    ORANGE, PURPLE_B, RED_C, TEAL, WHITE, YELLOW, ManimColor, MarkupText, Text, config,
)

# ---------------------------------------------------------------- fonts
# First installed font wins. Inter is the house font (macOS: `brew install --cask font-inter`).
FONT_CANDIDATES = ["Inter", "Helvetica Neue", "Helvetica", "DejaVu Sans"]


@lru_cache(maxsize=1)
def font() -> str:
    try:
        import manimpango

        installed = set(manimpango.list_fonts())
    except Exception:  # pragma: no cover - manimpango always ships with manim
        installed = set()
    for name in FONT_CANDIDATES:
        if name in installed:
            return name
    return ""  # Pango default


# ---------------------------------------------------------------- colours
BACKGROUND = "#0E1116"
TEXT = WHITE
MUTED = GREY_A
SUBTLE = GREY_B
FAINT = GREY_D
ACCENT = YELLOW          # "look here"
POSITIVE = GREEN_C
NEGATIVE = RED_C
PRIMARY = BLUE_C
PRIMARY_DARK = BLUE_E
# categorical palette for chips, series, clusters
PALETTE = [BLUE_D, TEAL, GREEN_C, GOLD, ORANGE, RED_C, PURPLE_B, GREY_C]

# ---------------------------------------------------------------- sizes (Manim font_size)
TITLE_SIZE = 56
HEADING_SIZE = 40
BODY_SIZE = 30
CAPTION_SIZE = 26
SMALL_SIZE = 20

# Safe area: keep content inside x in [-SAFE_X, SAFE_X], y in [-SAFE_Y, SAFE_Y]
SAFE_X = 6.6
SAFE_Y = 3.7


def apply() -> None:
    """Apply the theme globally. Called automatically by ThemedSlide/ThemedScene."""
    config.background_color = ManimColor(BACKGROUND)
    f = font()
    if f:
        Text.set_default(font=f)
        MarkupText.set_default(font=f)
