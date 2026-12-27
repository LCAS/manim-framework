#!/usr/bin/env bash
# Run `mw` (or any command) for a content repository inside the Manim build image.
#
#   docker/mw-docker.sh build                 build or rebuild the image
#   docker/mw-docker.sh [-C DIR] mw check my-talk
#   docker/mw-docker.sh [-C DIR] uv sync
#   docker/mw-docker.sh [-C DIR] bash          interactive shell
#
# DIR is the content repository (default: the current directory). Its parent directory is
# mounted at /work, so a sibling checkout of this framework (../manim-workspace, as the
# content repository's pyproject.toml expects) is visible too. A bare `mw` is run as `uv run mw`.
# Environment: MW_IMAGE (default manim-workspace:latest), MW_UV_CACHE (named volume for the uv cache).
set -euo pipefail

IMAGE="${MW_IMAGE:-manim-workspace:latest}"
CACHE="${MW_UV_CACHE:-manim-workspace-uv-cache}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [ "${1:-}" = build ]; then
  shift
  exec docker build -t "$IMAGE" "$@" "$HERE"
fi

DIR="$PWD"
if [ "${1:-}" = "-C" ]; then DIR="$(cd "$2" && pwd)"; shift 2; fi
PARENT="$(dirname "$DIR")"
NAME="$(basename "$DIR")"

docker image inspect "$IMAGE" >/dev/null 2>&1 || "$0" build

[ $# -gt 0 ] || set -- bash
[ "$1" = mw ] && set -- uv run "$@"

# Keep stdin attached so piped input works; allocate a terminal only when both ends are one.
TTY=(-i)
[ -t 0 ] && [ -t 1 ] && TTY=(-it)

exec docker run --rm "${TTY[@]}" \
  --user "$(id -u):$(id -g)" \
  -v "$PARENT:/work" -v "$CACHE:/uv-cache" \
  -w "/work/$NAME" \
  "$IMAGE" "$@"
