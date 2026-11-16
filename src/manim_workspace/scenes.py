"""Base classes for presentations.

Every presentation scene should subclass one of these. They work both as
interactive slides (``mw slides``) and as plain videos (``mw video``):
``self.next_slide()`` marks a pause in a deck and is simply ignored in a video.
"""

from __future__ import annotations

from manim import DOWN, UP, BOLD, ManimColor, config, FadeIn, FadeOut, LaggedStart, MovingCameraScene, Write
from manim_slides import Slide, ThreeDSlide

from . import theme
from .components import T, bullets, heading, title_card


class _Helpers:
    """Mixin with the presentation helpers shared by all base classes."""

    cap = None

    def _save_slides(self, *args, **kwargs):
        # With `-s` (last frame only) no videos exist, so there are no slides to save.
        if config.save_last_frame:
            return None
        return super()._save_slides(*args, **kwargs)

    # ------------------------------------------------------------ captions
    def caption(self, text: str, run_time: float = 0.6):
        """Show a caption at the bottom, replacing the previous one (never overlapping)."""
        new = T(text, theme.CAPTION_SIZE, theme.MUTED).to_edge(DOWN, buff=0.35)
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
    def clear_all(self, run_time: float = 0.6):
        """Fade out everything currently on screen."""
        if self.mobjects:
            self.play(*[FadeOut(m) for m in self.mobjects], run_time=run_time)
        self.cap = None

    def title_slide(self, title: str, subtitle: str | None = None, footer: str | None = None):
        card = title_card(title, subtitle, footer)
        self.play(LaggedStart(*[FadeIn(m, shift=UP * 0.2) for m in card], lag_ratio=0.25))
        return card

    def bullet_slide(self, title: str, lines, numbered: bool = False, step: bool = True):
        """Heading plus bullets. With step=True each bullet is its own slide step."""
        h = heading(title)
        items = bullets(lines, numbered=numbered).next_to(h, DOWN, buff=0.7)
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
        theme.apply()
        super().setup()
        self.camera.background_color = ManimColor(theme.BACKGROUND)


class ThemedCameraSlide(_Helpers, Slide, MovingCameraScene):
    """For presentations that zoom/pan the camera (self.camera.frame)."""

    def setup(self):
        theme.apply()
        super().setup()
        self.camera.background_color = ManimColor(theme.BACKGROUND)


class ThemedThreeDSlide(_Helpers, ThreeDSlide):
    """For 3D presentations."""

    def setup(self):
        theme.apply()
        super().setup()
        self.camera.background_color = ManimColor(theme.BACKGROUND)
