"""Starter scenes. The plan lives in storyboard.md."""

from manim import *

from manim_workspace import ThemedSlide, T, fit_below, heading, theme


class Intro(ThemedSlide):
    def construct(self):
        self.title_slide("{{TITLE}}", "A subtitle", "Speaker · Venue · Date")
        self.next_slide(notes="Welcome and why this matters.")
        self.clear_all()


class MainIdea(ThemedSlide):
    def construct(self):
        h = heading("One idea per scene")
        self.play(Write(h))

        axes = Axes(x_range=[-4, 4, 1], y_range=[-1.5, 1.5, 0.5], x_length=9, y_length=4)
        fit_below(axes, h, align_left=False)   # under the heading, centred, inside the safe area
        graph = axes.plot(lambda x: np.sin(x), color=theme.PRIMARY)
        self.play(Create(axes))
        self.caption("Each next_slide() is a pause in the deck")
        self.next_slide()

        self.play(Create(graph), run_time=2)
        self.caption("Loops repeat until you press next")
        dot = Dot(axes.i2gp(-4, graph), color=theme.ACCENT)
        self.add(dot)

        self.next_slide(loop=True)
        self.play(MoveAlongPath(dot, graph), run_time=3, rate_func=linear)
        self.next_slide()

        self.clear_all()
        self.bullet_slide("Summary", ["Plan in storyboard.md", "Build scene by scene", "Check frames, then export"],
                          numbered=True)
