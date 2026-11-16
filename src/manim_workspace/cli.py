"""``mw``: command-line helper for the presentations workspace.

Run ``uv run mw --help``. Every command takes a presentation name (folder in
``presentations/``) or a path to a presentation folder, so VS Code tasks can
pass ``${fileDirname}``.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

QUALITY = {"l": "-ql", "m": "-qm", "h": "-qh", "p": "-qp", "k": "-qk"}
STYLES = ["dark", "light", "lcas"]   # keep in sync with theme.STYLES
TEMPLATE = "_template"


# ------------------------------------------------------------------ discovery
def repo_root() -> Path:
    env = os.environ.get("MW_ROOT")
    if env:
        return Path(env).resolve()
    for d in [Path.cwd(), *Path.cwd().parents]:
        if (d / "presentations").is_dir() and (d / "pyproject.toml").is_file():
            return d
    return Path(__file__).resolve().parents[2]


def presentations_dir() -> Path:
    return repo_root() / "presentations"


def resolve(name: str) -> Path:
    p = Path(name)
    if p.is_dir() and (p / "presentation.toml").is_file():
        return p.resolve()
    cand = presentations_dir() / name
    if (cand / "presentation.toml").is_file():
        return cand
    sys.exit(f"mw: no presentation '{name}' (expected {cand}/presentation.toml). Try `mw list`.")


def load(pres: Path) -> dict:
    with open(pres / "presentation.toml", "rb") as f:
        meta = tomllib.load(f)
    meta.setdefault("file", "main.py")
    meta.setdefault("scenes", [])
    meta.setdefault("title", pres.name)
    meta.setdefault("style", "dark")
    if not meta["scenes"]:
        sys.exit(f"mw: {pres.name}/presentation.toml lists no scenes")
    return meta


def set_style(a, meta: dict) -> str:
    """Resolve the style (--style beats presentation.toml), export it to the render
    subprocesses via MW_STYLE, and return a file-name suffix ('' unless overridden)."""
    chosen = getattr(a, "style", None) or meta["style"]
    os.environ["MW_STYLE"] = chosen
    print(f"style: {chosen}")
    return f"-{chosen}" if chosen != meta["style"] else ""


def run(cmd: list[str], cwd: Path) -> None:
    print("$", " ".join(cmd), f"   (in {cwd.relative_to(repo_root()) if cwd.is_relative_to(repo_root()) else cwd})")
    r = subprocess.run(cmd, cwd=cwd)
    if r.returncode:
        sys.exit(r.returncode)


def need(tool: str) -> str:
    path = shutil.which(tool)
    if not path:
        sys.exit(f"mw: `{tool}` not found on PATH (macOS: brew install {tool})")
    return path


def videos_for(pres: Path, file: str, scene: str) -> Path:
    """Newest rendered mp4 for a scene."""
    stem = Path(file).stem
    hits = [p for p in (pres / "media" / "videos" / stem).glob(f"*/{scene}.mp4")]
    if not hits:
        sys.exit(f"mw: no rendered video for {scene}; render it first")
    return max(hits, key=lambda p: p.stat().st_mtime)


def manim_render(pres: Path, meta: dict, scenes: list[str], q: str, extra: list[str]) -> None:
    cmd = [sys.executable, "-m", "manim", "render", QUALITY[q], "--media_dir", "media",
           *extra, meta["file"], *scenes]
    run(cmd, pres)


# ------------------------------------------------------------------ commands
def cmd_list(a):
    rows = []
    for d in sorted(presentations_dir().iterdir()):
        if d.name.startswith(("_", ".")) or not (d / "presentation.toml").is_file():
            continue
        m = load(d)
        rows.append((d.name, f'{m["title"]} ({m["style"]})', ", ".join(m["scenes"])))
    if not rows:
        print("No presentations yet. Create one with: uv run mw new <name>")
    w = max((len(r[0]) for r in rows), default=4)
    for name, title, scenes in rows:
        print(f"{name:<{w}}  {title}  [{scenes}]")


def cmd_new(a):
    src = presentations_dir() / TEMPLATE
    dst = presentations_dir() / a.name
    if dst.exists():
        sys.exit(f"mw: {dst} already exists")
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns("media", "slides", "exports", "__pycache__"))
    title = a.title or a.name.replace("-", " ").title()
    for f in [dst / "presentation.toml", dst / "main.py", dst / "storyboard.md"]:
        if f.exists():
            f.write_text(f.read_text().replace("{{TITLE}}", title).replace("{{NAME}}", a.name)
                         .replace("{{STYLE}}", a.style))
    print(f"Created {dst.relative_to(repo_root())}. Next: edit storyboard.md, then `uv run mw check {a.name}`")


def cmd_render(a):
    pres = resolve(a.presentation)
    meta = load(pres)
    extra = []
    if a.last_frame:
        extra.append("-s")
    if a.anim:
        extra += ["-n", a.anim]
    if a.preview:
        extra.append("-p")
    set_style(a, meta)
    manim_render(pres, meta, a.scenes or meta["scenes"], a.quality, extra)


def cmd_check(a):
    """Render at low quality and build a contact sheet of frames per scene."""
    pres = resolve(a.presentation)
    meta = load(pres)
    scenes = a.scenes or meta["scenes"]
    suffix = set_style(a, meta)
    if not a.no_render:
        manim_render(pres, meta, scenes, a.quality, [])
    ffmpeg, ffprobe = need("ffmpeg"), need("ffprobe")
    out_dir = pres / "exports" / "check"
    out_dir.mkdir(parents=True, exist_ok=True)
    for scene in scenes:
        video = videos_for(pres, meta["file"], scene)
        dur = float(subprocess.check_output(
            [ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)]))
        n = a.frames
        tmp = out_dir / f".{scene}{suffix}"
        shutil.rmtree(tmp, ignore_errors=True)   # frames from an earlier run would break the tile
        tmp.mkdir(parents=True)
        for i in range(n):
            t = dur * (i + 0.5) / n
            subprocess.run([ffmpeg, "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", str(video),
                            "-frames:v", "1", "-vf", "scale=640:-1", str(tmp / f"f{i:03d}.png")], check=True)
        cols = 3
        rows = -(-n // cols)
        sheet = out_dir / f"{scene}{suffix}.png"
        subprocess.run([ffmpeg, "-v", "error", "-y", "-pattern_type", "glob", "-i", str(tmp / "f*.png"),
                        "-vf", f"tile={cols}x{rows}:padding=6:color=gray", str(sheet)], check=True)
        print(f"{scene}: {dur:.1f}s, {n} frames at every {dur / n:.1f}s -> {sheet.relative_to(repo_root())}")


def cmd_video(a):
    pres = resolve(a.presentation)
    meta = load(pres)
    scenes = meta["scenes"]
    suffix = set_style(a, meta)
    if not a.no_render:
        manim_render(pres, meta, scenes, a.quality, [])
    out = pres / "exports" / f"{pres.name}{suffix}.mp4"
    out.parent.mkdir(parents=True, exist_ok=True)
    vids = [videos_for(pres, meta["file"], s) for s in scenes]
    if len(vids) == 1:
        shutil.copy(vids[0], out)
    else:
        lst = out.parent / ".concat.txt"
        lst.write_text("".join(f"file '{v}'\n" for v in vids))
        subprocess.run([need("ffmpeg"), "-v", "error", "-y", "-f", "concat", "-safe", "0",
                        "-i", str(lst), "-c", "copy", str(out)], check=True)
    print(f"Video: {out.relative_to(repo_root())}")


def cmd_slides(a):
    pres = resolve(a.presentation)
    meta = load(pres)
    scenes = meta["scenes"]
    suffix = set_style(a, meta)
    if not a.no_render:
        slides_render(pres, meta, a.quality)
    ext = {"html": "html", "pptx": "pptx", "pdf": "pdf", "zip": "zip"}[a.to]
    out = pres / "exports" / f"{pres.name}{suffix}.{ext}"
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = [sys.executable, "-m", "manim_slides", "convert", "--to", a.to, *scenes, str(out)]
    if a.to == "html":
        cmd += ["-cslide_number=true"]
        if a.one_file:
            cmd.append("--one-file")
    if a.open:
        cmd.append("--open")
    run(cmd, pres)
    print(f"Deck: {out.relative_to(repo_root())}")


def slides_render(pres: Path, meta: dict, q: str) -> None:
    run([sys.executable, "-m", "manim_slides", "render", QUALITY[q],
         "--media_dir", "media", meta["file"], *meta["scenes"]], pres)


def cmd_present(a):
    pres = resolve(a.presentation)
    meta = load(pres)
    set_style(a, meta)
    if not a.no_render:
        slides_render(pres, meta, a.quality)
    run([sys.executable, "-m", "manim_slides", "present", *meta["scenes"]], pres)


# ------------------------------------------------------------------ entry point
def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(prog="mw", description="Manim presentations workspace helper")
    sub = p.add_subparsers(dest="cmd", required=True)

    def pres_arg(sp):
        sp.add_argument("presentation", help="name in presentations/ or path to its folder")
        sp.add_argument("--style", choices=STYLES,
                        help="override the style in presentation.toml (dark, light, lcas)")

    sp = sub.add_parser("list", help="list presentations")
    sp.set_defaults(func=cmd_list)

    sp = sub.add_parser("new", help="create a presentation from presentations/_template")
    sp.add_argument("name", help="folder name, kebab-case, e.g. llm-explainer")
    sp.add_argument("--title")
    sp.add_argument("--style", choices=STYLES, default="dark")
    sp.set_defaults(func=cmd_new)

    sp = sub.add_parser("render", help="render scenes to video (default: all, low quality)")
    pres_arg(sp)
    sp.add_argument("scenes", nargs="*")
    sp.add_argument("-q", "--quality", choices=QUALITY, default="l")
    sp.add_argument("-s", "--last-frame", action="store_true", help="save only the last frame as PNG")
    sp.add_argument("-n", "--anim", help="render only animations N or N,M")
    sp.add_argument("-p", "--preview", action="store_true", help="open the result")
    sp.set_defaults(func=cmd_render)

    sp = sub.add_parser("check", help="low-quality render + contact sheet of frames (for review)")
    pres_arg(sp)
    sp.add_argument("scenes", nargs="*")
    sp.add_argument("-q", "--quality", choices=QUALITY, default="l")
    sp.add_argument("--frames", type=int, default=12)
    sp.add_argument("--no-render", action="store_true")
    sp.set_defaults(func=cmd_check)

    sp = sub.add_parser("video", help="render all scenes and join them into exports/<name>.mp4")
    pres_arg(sp)
    sp.add_argument("-q", "--quality", choices=QUALITY, default="h")
    sp.add_argument("--no-render", action="store_true")
    sp.set_defaults(func=cmd_video)

    sp = sub.add_parser("slides", help="render with manim-slides and convert to a deck")
    pres_arg(sp)
    sp.add_argument("--to", choices=["html", "pptx", "pdf", "zip"], default="html")
    sp.add_argument("-q", "--quality", choices=QUALITY, default="h")
    sp.add_argument("--one-file", action="store_true", help="embed videos in a single HTML file")
    sp.add_argument("--open", action="store_true")
    sp.add_argument("--no-render", action="store_true")
    sp.set_defaults(func=cmd_slides)

    sp = sub.add_parser("present", help="render and present in the manim-slides window")
    pres_arg(sp)
    sp.add_argument("-q", "--quality", choices=QUALITY, default="m")
    sp.add_argument("--no-render", action="store_true", help="reuse the last slides render")
    sp.set_defaults(func=cmd_present)

    a = p.parse_args(argv)
    a.func(a)


if __name__ == "__main__":
    main()
