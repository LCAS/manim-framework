"""Visual styles shared by all presentations: "dark", "light" and "lcas".

The active style is chosen, in order of priority, by:
  1. the MW_STYLE environment variable (set by `mw ... --style NAME` or from
     `style = "..."` in presentation.toml),
  2. a `style = "..."` class attribute on the scene (useful with Manim Sideview),
  3. the default, "dark".

Read values at call time (``theme.ACCENT``), never copy them into module-level
constants or default arguments, so a style switch reaches everything.
Add a new style by adding an entry to STYLES.
"""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

from manim import (
    BLUE_C, BLUE_D, BLUE_E, GOLD, GREEN_C, GREY_A, GREY_B, GREY_C, GREY_D,
    ORANGE, PURPLE_B, RED_C, TEAL, WHITE, YELLOW, ManimColor,
)

ASSETS = Path(__file__).parent / "assets"
DEFAULT_STYLE = "dark"
LINCOLN_BLUE = "#002D5F"

# Every style defines the same keys.
STYLES: dict[str, dict] = {
    "dark": dict(
        BACKGROUND="#0E1116",
        TEXT=WHITE, HEADING=WHITE, MUTED=GREY_A, SUBTLE=GREY_B, FAINT=GREY_D,
        PRIMARY=BLUE_C, PRIMARY_DARK=BLUE_E,
        ACCENT=YELLOW, POSITIVE=GREEN_C, NEGATIVE=RED_C,
        SURFACE="#1A2029", SURFACE_TEXT=WHITE,             # cards, panels
        SURFACE_STRONG=BLUE_E, SURFACE_STRONG_TEXT=WHITE,  # highlighted card
        PALETTE=[BLUE_D, TEAL, GREEN_C, GOLD, ORANGE, RED_C, PURPLE_B, GREY_C],
        FONTS=["Inter", "Helvetica Neue", "Helvetica", "DejaVu Sans"],
        UPPERCASE_TITLE=False, FOOTER=False, LCAS_LOGO=False,
    ),
    "light": dict(
        BACKGROUND="#FFFFFF",
        TEXT="#1B1F24", HEADING="#0B0D10", MUTED="#3F4650", SUBTLE="#6A737D", FAINT="#D0D5DB",
        PRIMARY="#2563C9", PRIMARY_DARK="#1A3E7A",
        ACCENT="#E8590C", POSITIVE="#2B8A3E", NEGATIVE="#C92A2A",
        SURFACE="#EEF1F5", SURFACE_TEXT="#1B1F24",
        SURFACE_STRONG="#1A3E7A", SURFACE_STRONG_TEXT="#FFFFFF",
        PALETTE=["#2563C9", "#0C8599", "#2B8A3E", "#E67700", "#E8590C", "#C92A2A",
                 "#7048E8", "#495057"],
        FONTS=["Inter", "Helvetica Neue", "Helvetica", "DejaVu Sans"],
        UPPERCASE_TITLE=False, FOOTER=False, LCAS_LOGO=False,
    ),
    # University of Lincoln / L-CAS corporate look, sampled from Marc's PowerPoint template
    "lcas": dict(
        BACKGROUND="#FFFFFF",
        TEXT="#1A1A1A", HEADING="#000000", MUTED="#404040", SUBTLE="#595959", FAINT="#C9D3DF",
        PRIMARY=LINCOLN_BLUE, PRIMARY_DARK=LINCOLN_BLUE,
        ACCENT="#127B00", POSITIVE="#127B00", NEGATIVE="#941100",
        SURFACE="#E8EFF7", SURFACE_TEXT="#404040",       # light blue-grey cards
        SURFACE_STRONG=LINCOLN_BLUE, SURFACE_STRONG_TEXT="#FFFFFF",
        PALETTE=[LINCOLN_BLUE, "#127B00", "#941100", "#3D6FA8", "#0F7C82", "#C28A00",
                 "#6A4C93", "#6B7280"],
        FONTS=["Calibri", "Carlito", "Open Sans", "Inter", "Helvetica Neue", "DejaVu Sans"],
        UPPERCASE_TITLE=True, FOOTER=True, LCAS_LOGO=True,
    ),
}
# University of Lincoln look without the L-CAS logo (e.g. teaching material)
STYLES["uol"] = dict(STYLES["lcas"], LCAS_LOGO=False)

# ---------------------------------------------------------------- shared sizes (Manim font_size)
TITLE_SIZE = 56
HEADING_SIZE = 40
BODY_SIZE = 30
CAPTION_SIZE = 26
SMALL_SIZE = 20
SAFE_X = 6.6            # keep content within |x| <= SAFE_X

# ---------------------------------------------------------------- active style (set by use())
NAME = DEFAULT_STYLE
BACKGROUND = TEXT = HEADING = MUTED = SUBTLE = FAINT = None
PRIMARY = PRIMARY_DARK = ACCENT = POSITIVE = NEGATIVE = None
SURFACE = SURFACE_TEXT = SURFACE_STRONG = SURFACE_STRONG_TEXT = None
PALETTE: list = []
FONTS: list = []
UPPERCASE_TITLE = False
FOOTER = False
LCAS_LOGO = False
FOOTER_HEIGHT = 1.42    # Lincoln blue band at the bottom (lcas)
SAFE_TOP = 3.7          # content area: SAFE_BOTTOM <= y <= SAFE_TOP
SAFE_BOTTOM = -3.7
CAPTION_Y = -3.55       # centre line of captions


def use(name: str | None) -> str:
    """Activate a style by name and return the name actually used."""
    global NAME, FOOTER, SAFE_BOTTOM, CAPTION_Y
    name = (name or DEFAULT_STYLE).lower()
    if name not in STYLES:
        raise ValueError(f"Unknown style {name!r}; choose from {', '.join(STYLES)}")
    g = globals()
    for key, value in STYLES[name].items():
        if key == "PALETTE":
            value = [ManimColor(c) for c in value]
        elif isinstance(value, (str, ManimColor)) and key not in ("FONTS",):
            value = ManimColor(value)
        g[key] = value
    NAME = name
    if FOOTER:
        SAFE_BOTTOM = -4 + FOOTER_HEIGHT + 0.35
        CAPTION_Y = -4 + FOOTER_HEIGHT + 0.35
    else:
        SAFE_BOTTOM = -3.7
        CAPTION_Y = -3.55
    font.cache_clear()
    return name


def available_styles() -> list[str]:
    return list(STYLES)


@lru_cache(maxsize=1)
def font() -> str:
    """First installed font of the active style ('' means Pango's default)."""
    try:
        import manimpango

        installed = set(manimpango.list_fonts())
    except Exception:  # pragma: no cover
        installed = set()
    for name in FONTS:
        if name in installed:
            return name
    return ""


def logo(name: str, variant: str | None = None) -> Path:
    """Path to a logo PNG: `uol_footer`, `uol_crest` or `lcas`, in `white` or `blue`."""
    variant = variant or ("blue" if NAME != "dark" else "white")
    if variant == "navy":  # Compatibility with presentations using the old variant name.
        variant = "blue"
    return ASSETS / "logos" / f"{name}_{variant}.png"


def apply() -> None:
    """Make Manim's own defaults follow the active style (text, lines, maths, axes)."""
    from manim import (
        Arrow, DashedLine, DecimalNumber, Dot, Integer, Line, MarkupText, MathTex,
        NumberLine, Paragraph, SingleStringMathTex, Tex, Text, config,
    )

    config.background_color = BACKGROUND
    f = font()
    for cls in (Text, MarkupText, Paragraph):
        cls.set_default(color=TEXT, **({"font": f} if f else {}))
    for cls in (MathTex, Tex, SingleStringMathTex, DecimalNumber, Integer):
        cls.set_default(color=TEXT)
    for cls in (Line, DashedLine, Arrow, NumberLine, Dot):
        cls.set_default(color=TEXT)


use(os.environ.get("MW_STYLE"))
