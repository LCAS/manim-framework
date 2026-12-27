"""Base classes for presentations.

Every presentation scene should subclass one of these. They work both as
interactive slides (``mw slides``) and as plain videos (``mw video``):
``self.next_slide()`` marks a pause in a deck; in a video made with ``mw video`` it
holds the frame for ``--pause`` seconds (default 2).

Style: set ``style = "light"`` (or "dark", "lcas", "uol") on the class, or
``style = "..."`` in presentation.toml; ``mw ... --style NAME`` overrides both.
"""

from __future__ import annotations

import os
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, BOLD, ManimColor, config,
    FadeIn, FadeOut, Group, ImageMobject, LaggedStart, Line, MovingCameraScene, Rectangle, Write,
)
from manim_slides import Slide, ThreeDSlide

from . import theme
from .components import T, bullets, heading, spaced_caps, title_card, wrap


class _Helpers:
    """Mixin with the presentation helpers shared by all base classes."""

    style: str | None = None   # override per scene class; presentation.toml / --style win
    cap = None
    chrome = None              # persistent decoration (lcas footer band and logos)

    def _setup_style(self):
        theme.use(os.environ.get("MW_STYLE") or self.style)
        theme.apply()
        self.camera.background_color = ManimColor(theme.BACKGROUND)
        self.chrome = self._make_chrome()
        if self.chrome is not None:
            self.add(self.chrome)

    def next_slide(self, *args, **kwargs):
        """A pause in the deck. In `mw video` (MW_VIDEO_PAUSE set) it also holds the frame
        for that many seconds, except before anything has been shown."""
        pause = float(os.environ.get("MW_VIDEO_PAUSE") or 0)
        if pause > 0 and getattr(self.renderer, "num_plays", 0) > 0:
            self.wait(pause)
        return super().next_slide(*args, **kwargs)

    def _save_slides(self, *args, **kwargs):
        # With `-s` (last frame only) no videos exist, so there are no slides to save.
        if config.save_last_frame:
            return None
        return super()._save_slides(*args, **kwargs)

    # ------------------------------------------------------------ chrome
    def _make_chrome(self):
        if not theme.FOOTER:
            return None
        h = theme.FOOTER_HEIGHT
        band = Rectangle(width=config.frame_width + 0.1, height=h, stroke_width=0)
        band.set_fill(theme.PRIMARY, 1).move_to([0, -config.frame_height / 2 + h / 2, 0])
        uol = ImageMobject(theme.logo("uol_footer", "white")).set_height(0.56)
        uol.move_to(band).align_to([-config.frame_width / 2 + 0.75, 0, 0], LEFT)
        chrome = Group(band, uol)
        if theme.LCAS_LOGO:
            lcas = ImageMobject(theme.logo("lcas", "white")).set_height(1.05)
            lcas.move_to(band).align_to([config.frame_width / 2 - 0.2, 0, 0], RIGHT)
            lcas.align_to(band, DOWN).shift(UP * 0.12)
            chrome.add(lcas)
        chrome.z_index = -10
        return chrome

    def show_chrome(self, visible: bool = True, animate: bool = True):
        """Show or hide the footer band (lcas). No-op in styles without one."""
        if self.chrome is None:
            return
        on_screen = self.chrome in self.mobjects
        if visible and not on_screen:
            self.play(FadeIn(self.chrome)) if animate else self.add(self.chrome)
        elif not visible and on_screen:
            self.play(FadeOut(self.chrome)) if animate else self.remove(self.chrome)

    # ------------------------------------------------------------ captions
    def caption(self, text: str, run_time: float = 0.6):
        """Show a caption at the bottom, replacing the previous one (never overlapping)."""
        new = T(text, theme.CAPTION_SIZE, theme.MUTED)
        new.move_to([0, theme.CAPTION_Y + new.height / 2, 0])
        if new.width > 2 * theme.SAFE_X:
            new.scale_to_fit_width(2 * theme.SAFE_X)
        if self.cap is not None:
            self.play(FadeOut(self.cap, shift=UP * 0.15), run_time=run_time * 0.5)
        self.play(FadeIn(new, shift=UP * 0.15), run_time=run_time * 0.6)
        self.cap = new
        return new

    def clear_caption(self):
        if self.cap is not None:
            self.play(FadeOut(self.cap))
            self.cap = None

    # ------------------------------------------------------------ whole-slide helpers
    def clear_all(self, run_time: float = 0.6, keep_chrome: bool = True):
        """Fade out everything on screen (the footer band stays, or comes back)."""
        content = [m for m in self.mobjects if m is not self.chrome]
        anims = [FadeOut(m) for m in content]
        if keep_chrome and self.chrome is not None and self.chrome not in self.mobjects:
            anims.append(FadeIn(self.chrome))
        if anims:
            self.play(*anims, run_time=run_time)
        self.cap = None

    def title_slide(self, title: str, subtitle: str | None = None, footer: str | None = None,
                    image: str | Path | None = None):
        """Opening slide in the active style. `image` is an optional background photo (lcas)."""
        if theme.FOOTER:
            return self._lcas_title(title, subtitle, footer, image)
        card = title_card(title, subtitle, footer)
        self.play(LaggedStart(*[FadeIn(m, shift=UP * 0.2) for m in card], lag_ratio=0.25))
        return card

    def _lcas_title(self, title, subtitle, footer, image):
        self.show_chrome(False, animate=False)
        fw, fh = config.frame_width, config.frame_height
        items = []
        if image:
            bg = ImageMobject(str(image))
            bg.scale(max(fw / bg.width, fh / bg.height))
            items.append(bg)
        top, bottom = 1.69, -1.81
        band = Rectangle(width=fw + 0.1, height=top - bottom, stroke_width=0)
        band.set_fill(theme.PRIMARY, 0.9 if image else 1).move_to([0, (top + bottom) / 2, 0])
        crest = ImageMobject(theme.logo("uol_crest", "white")).set_height(1.95)
        crest.move_to([-5.05, (top + bottom) / 2, 0])
        rule = Line([-3.55, 1.2, 0], [-3.55, -1.35, 0], color="#FFFFFF", stroke_width=2)
        left = -2.9
        width = fw / 2 - 0.45 - left
        t_text = wrap(title, 40, width, measure=lambda s: spaced_caps(s, 40).width)
        t = spaced_caps(t_text, 40, "#FFFFFF")
        lines = [t]
        if subtitle:
            lines.append(T(subtitle, 24, "#FFFFFF"))
        if footer:
            lines.append(T(footer, 24, "#FFFFFF"))
        text = Group(*lines).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        text[0].shift(UP * 0.1)
        text.move_to([left, (top + bottom) / 2 - 0.05, 0], aligned_edge=LEFT)
        logos = []
        if theme.LCAS_LOGO:
            lcas = ImageMobject(theme.logo("lcas", "white" if image else "blue")).set_height(1.05)
            lcas.move_to([fw / 2 - 0.2, -fh / 2 + 0.15, 0], aligned_edge=DOWN + RIGHT)
            logos.append(lcas)
        self.play(*[FadeIn(m) for m in items], FadeIn(band), *[FadeIn(m) for m in logos])
        self.play(FadeIn(crest), Write(rule), LaggedStart(*[FadeIn(m, shift=RIGHT * 0.2) for m in text],
                                                         lag_ratio=0.3))
        return Group(*items, band, crest, rule, text, *logos)

    def bullet_slide(self, title: str, lines, numbered: bool = False, step: bool = True,
                     subtitle: str | None = None):
        """Heading plus bullets. With step=True each bullet is its own slide step."""
        h = heading(title, subtitle)
        items = bullets(lines, numbered=numbered).next_to(h, DOWN, buff=0.7)
        if theme.FOOTER:
            items.align_to(h, LEFT)
        if items.width > 2 * theme.SAFE_X:
            items.scale_to_fit_width(2 * theme.SAFE_X)
        self.play(Write(h))
        for it in items:
            if step:
                self.next_slide()
            self.play(FadeIn(it, shift=UP * 0.2))
        return h, items


class ThemedSlide(_Helpers, Slide):
    """Default base class for 2D presentations."""

    def setup(self):
        super().setup()
        self._setup_style()


class ThemedCameraSlide(_Helpers, Slide, MovingCameraScene):
    """For presentations that zoom/pan the camera (self.camera.frame).

    Note: the lcas footer band is part of the scene, so it moves with camera zooms.
    """

    def setup(self):
        super().setup()
        self._setup_style()


class ThemedThreeDSlide(_Helpers, ThreeDSlide):
    """For 3D presentations."""

    def setup(self):
        super().setup()
        self._setup_style()
