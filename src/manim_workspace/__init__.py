"""Shared library for the Manim presentations workspace.

Typical use in a presentation:

    from manim import *
    from manim_workspace import ThemedSlide, T, theme

The command-line tool lives in ``manim_workspace.cli`` (run ``uv run mw --help``).
Names are imported lazily, so the CLI starts quickly without loading Manim.
"""

from importlib import import_module

_EXPORTS = {
    "theme": ".theme",
    "T": ".components", "bar_chart": ".components", "bullets": ".components",
    "chip": ".components", "heading": ".components", "panel": ".components",
    "title_card": ".components", "wrap": ".components", "spaced_caps": ".components", "fit_below": ".components",
    "icon_badge": ".components", "card": ".components", "stat_card": ".components", "uniform_row": ".components",
    "icon_point": ".components", "highlight_box": ".components",
    "ThemedSlide": ".scenes", "ThemedCameraSlide": ".scenes", "ThemedThreeDSlide": ".scenes",
}

__all__ = [*_EXPORTS, "main"]


def __getattr__(name: str):
    if name not in _EXPORTS:
        raise AttributeError(f"module 'manim_workspace' has no attribute {name!r}")
    module = import_module(_EXPORTS[name], __name__)
    value = module if name == "theme" else getattr(module, name)
    globals()[name] = value
    return value


def main() -> None:
    from .cli import main as _main

    _main()
