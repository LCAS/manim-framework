"""``mw``: command-line helper for the presentations workspace.

Run ``uv run mw --help``. Presentation commands take a name (folder in
``presentations/``) or a path to a presentation folder, so VS Code tasks can
pass ``${fileDirname}``.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tomllib
from importlib.metadata import version
from importlib.resources import as_file, files
from pathlib import Path

QUALITY = {"l": "-ql", "m": "-qm", "h": "-qh", "p": "-qp", "k": "-qk"}
STYLES = ["dark", "light", "lcas", "uol"]   # keep in sync with theme.STYLES
FRAMEWORK_URL = "https://github.com/marc-hanheide/manim-workspace.git"


# ------------------------------------------------------------------ discovery
def repo_root() -> Path:
    env = os.environ.get("MW_ROOT")
    if env:
        root = Path(env).resolve()
        if not (root / "presentations").is_dir():
            sys.exit(f"mw: MW_ROOT={root} does not contain a presentations/ directory.")
        return root
    cwd = Path.cwd()
    for d in [cwd, *cwd.parents]:
        if (d / "presentations").is_dir() and (d / "pyproject.toml").is_file():
            return d
    sys.exit("mw: no presentation workspace found. Run `mw init` in a new directory, "
             "or set MW_ROOT to the directory containing presentations/.")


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


def display_path(path: Path) -> Path:
    cwd = Path.cwd()
    return path.relative_to(cwd) if path.is_relative_to(cwd) else path


def run(cmd: list[str], cwd: Path) -> None:
    print("$", " ".join(cmd), f"   (in {display_path(cwd)})")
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


def _minutes(text: str) -> float | None:
    """Parse '1:30', '90s', '2 min', '1.5 minutes' into minutes."""
    text = text.strip().lower()
    m = re.match(r"^(\d+):(\d{1,2})", text)
    if m:
        return int(m.group(1)) + int(m.group(2)) / 60
    m = re.match(r"^(\d+(?:\.\d+)?)\s*(s|sec|secs|seconds)\b", text)
    if m:
        return float(m.group(1)) / 60
    m = re.match(r"^(\d+(?:\.\d+)?)\s*(m|min|mins|minutes)?\b", text)
    if m:
        return float(m.group(1))
    return None


def _fmt(minutes: float) -> str:
    secs = round(minutes * 60)
    return f"{secs // 60}:{secs % 60:02d}"


def cmd_storyboard(a):
    """Check a storyboard: timing, scene list vs presentation.toml, facts, house style."""
    pres = resolve(a.presentation)
    path = pres / "storyboard.md"
    if not path.is_file():
        sys.exit(f"mw: {path} not found")
    text = path.read_text()
    with open(pres / "presentation.toml", "rb") as f:
        toml_scenes = tomllib.load(f).get("scenes", [])

    field = lambda label, block: (re.search(rf"^\s*-\s*\*\*{label}:\*\*\s*(.+)$", block, re.M) or [None, None])[1]
    status = (re.search(r"^\*\*Status:\*\*\s*(\S+)", text, re.M) or [None, "?"])[1]
    length_txt = field("Length", text)
    length = _minutes(length_txt) if length_txt else None

    parts = re.split(r"^### Scene (\d+):\s*([A-Za-z_][A-Za-z0-9_]*)(?::\s*(.*))?$", text, flags=re.M)
    scenes = []  # (num, cls, title, minutes, facts)
    for i in range(1, len(parts), 4):
        num, cls, title, body = parts[i], parts[i + 1], parts[i + 2] or "", parts[i + 3]
        body = body.split("\n## ")[0]
        t = field("Time", body)
        facts = re.findall(r"\[(F\d+)\]", field("Facts", body) or "")
        scenes.append((int(num), cls, title.strip(), _minutes(t) if t else None, facts))

    fact_ids = set(re.findall(r"^\|\s*(F\d+)\s*\|", text, re.M))
    open_qs = re.findall(r"^\s*-\s*\[ \]\s*(.+)$", text, re.M)
    open_qs = [q for q in open_qs if q.strip() not in ("...", "")]

    print(f"{pres.name}: status {status}, {len(scenes)} scenes")
    w = max((len(c) for _, c, _, _, _ in scenes), default=5)
    total = 0.0
    for num, cls, title, mins, facts in scenes:
        total += mins or 0
        tt = _fmt(mins) if mins is not None else "  ?  "
        print(f"  {num:>2}. {cls:<{w}}  {tt:>6}  {title}")
    print(f"  total {_fmt(total)}" + (f" of {_fmt(length)} ({total / length:.0%})" if length else ""))

    problems, notes = [], []
    if length:
        if total > length:
            problems.append(f"scenes take {_fmt(total)}, longer than the {_fmt(length)} slot")
        elif total > 0.9 * length:
            notes.append("less than 10 per cent slack (fine for a video, tight for a live talk)")
    missing_time = [c for _, c, _, m, _ in scenes if m is None]
    if missing_time:
        problems.append("no Time for: " + ", ".join(missing_time))
    nums = [n for n, *_ in scenes]
    if nums != list(range(1, len(nums) + 1)):
        notes.append(f"scene numbers are not 1..{len(nums)} in order")
    sb_classes = [c for _, c, *_ in scenes]
    if sb_classes != toml_scenes:
        not_in_toml = [c for c in sb_classes if c not in toml_scenes]
        not_in_sb = [c for c in toml_scenes if c not in sb_classes]
        if not_in_toml:
            problems.append("in storyboard but not in presentation.toml: " + ", ".join(not_in_toml))
        if not_in_sb:
            problems.append("in presentation.toml but not in storyboard: " + ", ".join(not_in_sb))
        if not not_in_toml and not not_in_sb:
            problems.append("scene order differs from presentation.toml")
    used = {f for *_, fs in scenes for f in fs}
    if used - fact_ids:
        problems.append("fact IDs used but not in the facts table: " + ", ".join(sorted(used - fact_ids)))
    if fact_ids - used:
        notes.append("facts listed but not referenced by a scene: " + ", ".join(sorted(fact_ids - used)))
    dashes = [i + 1 for i, line in enumerate(text.splitlines()) if "\u2014" in line]
    if dashes:
        problems.append(f"em dashes on line(s) {', '.join(map(str, dashes))} (house style: none)")
    if open_qs:
        notes.append(f"{len(open_qs)} open question(s): " + "; ".join(q[:60] for q in open_qs))

    for p_ in problems:
        print(f"  PROBLEM: {p_}")
    for n in notes:
        print(f"  note: {n}")
    if not problems:
        print("  OK" + (" (with notes)" if notes else ""))
    if problems and a.strict:
        sys.exit(1)


def cmd_init(a):
    root = Path.cwd()
    project = root / "pyproject.toml"
    if project.exists() or project.is_symlink():
        sys.exit("mw: pyproject.toml already exists. Add the framework dependency to it instead.")
    content = root / "presentations"
    content.mkdir(exist_ok=True)
    (content / ".gitkeep").touch(exist_ok=True)
    dependency = f"manim-workspace @ git+{FRAMEWORK_URL}@{a.tag}"
    with project.open("x", encoding="utf-8") as f:
        f.write('[project]\nname = "presentation-workspace"\nversion = "0.1.0"\n'
                'requires-python = ">=3.13"\n'
                f"dependencies = [{json.dumps(dependency)}]\n")
    try:
        with (root / ".gitignore").open("x", encoding="utf-8") as f:
            f.write(".venv/\n__pycache__/\n.DS_Store\nmedia/\nslides/\nexports/\n.preview/\n")
    except FileExistsError:
        print("Kept existing .gitignore. Check that media/, slides/, exports/ and .preview/ are ignored.")
    print("Workspace ready. Run `uv sync`, then `uv run mw new my-talk`.")


def cmd_new(a):
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", a.name):
        sys.exit("mw: use a kebab-case name such as my-talk.")
    dst = presentations_dir() / a.name
    if dst.exists() or dst.is_symlink():
        sys.exit(f"mw: {dst} already exists")
    template = files("manim_workspace").joinpath("templates", "_template")
    with as_file(template) as src:
        shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__"))
    title = a.title or a.name.replace("-", " ").title()
    for filename, text_title in [("presentation.toml", json.dumps(title, ensure_ascii=False)),
                                 ("main.py", repr(title))]:
        f = dst / filename
        text = f.read_text(encoding="utf-8").replace("{{STYLE}}", a.style).replace('"{{TITLE}}"', text_title)
        f.write_text(text, encoding="utf-8")
    f = dst / "storyboard.md"
    values = {"NAME": a.name, "TITLE": title}
    text = re.sub(r"\{\{(NAME|TITLE)\}\}", lambda m: values[m[1]], f.read_text(encoding="utf-8"))
    f.write_text(text, encoding="utf-8")
    print(f"Created {display_path(dst)}. Next: edit storyboard.md, then `uv run mw check {a.name}`")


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
        print(f"{scene}: {dur:.1f}s, {n} frames at every {dur / n:.1f}s -> {display_path(sheet)}")


def cmd_video(a):
    pres = resolve(a.presentation)
    meta = load(pres)
    scenes = meta["scenes"]
    suffix = set_style(a, meta)
    if not a.no_render:
        # Hold every slide pause for a moment, so viewers can read each step (see scenes.py).
        os.environ["MW_VIDEO_PAUSE"] = str(a.pause)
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
    print(f"Video: {display_path(out)}")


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
    print(f"Deck: {display_path(out)}")


def slides_render(pres: Path, meta: dict, q: str) -> None:
    # "--quality h", not "-qh": manim-slides' click parser reads "-qh" as "-q -h" and only
    # prints its help (exit 0), so nothing would be rendered.
    run([sys.executable, "-m", "manim_slides", "render", "--quality", QUALITY[q][-1],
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
    framework_version = version("manim-workspace")
    p.add_argument("--version", action="version", version=f"%(prog)s {framework_version}")
    sub = p.add_subparsers(dest="cmd", required=True)

    def pres_arg(sp):
        sp.add_argument("presentation", help="name in presentations/ or path to its folder")
        sp.add_argument("--style", choices=STYLES,
                        help="override the style in presentation.toml (dark, light, lcas, uol)")

    sp = sub.add_parser("list", help="list presentations")
    sp.set_defaults(func=cmd_list)

    sp = sub.add_parser("init", help="set up a separate presentations workspace in this directory")
    sp.add_argument("--tag", default=f"v{framework_version}", help="framework Git tag to pin")
    sp.set_defaults(func=cmd_init)

    sp = sub.add_parser("new", help="create a presentation from the bundled template")
    sp.add_argument("name", help="folder name, kebab-case, e.g. llm-explainer")
    sp.add_argument("--title")
    sp.add_argument("--style", choices=STYLES, default="dark")
    sp.set_defaults(func=cmd_new)

    sp = sub.add_parser("storyboard", help="check storyboard.md: timing, scenes vs presentation.toml, facts")
    sp.add_argument("presentation", help="name in presentations/ or path to its folder")
    sp.add_argument("--strict", action="store_true", help="exit with an error if there are problems")
    sp.set_defaults(func=cmd_storyboard)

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
    sp.add_argument("--pause", type=float, default=2.0,
                    help="seconds to hold at every next_slide() pause (default 2, 0 for none)")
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
