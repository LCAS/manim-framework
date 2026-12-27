# Build environment for the Manim workspace: everything Manim, manim-slides and `mw` need that
# is not Python: Cairo, Pango, ffmpeg, LaTeX (with dvisvgm) and the fonts used by the styles.
# Python dependencies are NOT baked in: `uv sync` installs them into the content repository's
# own .venv, so the image only changes when system libraries change.
# Build and run with docker/mw-docker.sh (see AGENTS.md, "Running in Docker").
FROM python:3.13-slim-bookworm

ENV DEBIAN_FRONTEND=noninteractive \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    UV_CACHE_DIR=/uv-cache \
    HOME=/tmp/home \
    QT_QPA_PLATFORM=offscreen

RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential pkg-config git ca-certificates \
        libcairo2-dev libpango1.0-dev ffmpeg \
        texlive-latex-base texlive-latex-extra texlive-fonts-recommended \
        texlive-science texlive-xetex dvisvgm cm-super \
        fonts-inter fonts-crosextra-carlito fontconfig \
        libegl1 libgl1 libxkbcommon0 libdbus-1-3 libfontconfig1 \
    && rm -rf /var/lib/apt/lists/* \
    && fc-cache -f \
    && mkdir -p /uv-cache /tmp/home && chmod 777 /uv-cache /tmp/home

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /usr/local/bin/

WORKDIR /work
CMD ["bash"]
