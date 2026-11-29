"""Shared GitHub-native Obsidian Bento SVG primitives and Dark/Light palettes.

Standard library only so GitHub Actions workflows can import it directly.
Surfaces and borders align natively with GitHub Dark (#0d1117) and Light (#ffffff).
"""
from __future__ import annotations

from html import escape

SANS_FONT = 'Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif'
MONO_FONT = '"JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace'

THEMES = {
    "dark": {
        "canvas": "#0d1117",
        "surface": "#161b22",
        "elevated": "#1e242e",
        "inset": "#0d1117",
        "border": "#30363d",
        "border_soft": "#262c36",
        "fg": "#f0f6fc",
        "secondary": "#9da7b6",
        "muted": "#7d8590",
        "accent": "#a5b4fc",
        "cyan": "#7dd3fc",
        "rose": "#f472b6",
        "violet": "#c084fc",
        "emerald": "#3fb950",
        "amber": "#d29922",
        "dot": "#30363d",
        "dot_opacity": "0.6",
    },
    "light": {
        "canvas": "#ffffff",
        "surface": "#ffffff",
        "elevated": "#f6f8fa",
        "inset": "#f6f8fa",
        "border": "#d0d7de",
        "border_soft": "#e5e9f0",
        "fg": "#1f2328",
        "secondary": "#57606a",
        "muted": "#6e7781",
        "accent": "#4f46e5",
        "cyan": "#0969da",
        "rose": "#bf3989",
        "violet": "#8250df",
        "emerald": "#1a7f37",
        "amber": "#bf8700",
        "dot": "#d0d7de",
        "dot_opacity": "0.7",
    },
}


def dot_grid_pattern(pid: str, color: str, opacity: str, step: int = 20) -> str:
    return (
        f'<pattern id="{pid}" width="{step}" height="{step}" patternUnits="userSpaceOnUse">'
        f'<circle cx="1.5" cy="1.5" r="0.85" fill="{color}" fill-opacity="{opacity}"/>'
        "</pattern>"
    )


def sans_text(
    x: float,
    y: float,
    value: object,
    size: float,
    fill: str,
    weight: int = 500,
    anchor: str = "start",
    spacing: str | None = None,
) -> str:
    ls = f' letter-spacing="{spacing}"' if spacing else ""
    return (
        f'<text x="{x:g}" y="{y:g}" font-family="{escape(SANS_FONT)}" '
        f'font-size="{size:g}" font-weight="{weight}" fill="{fill}" '
        f'text-anchor="{anchor}"{ls}>{escape(str(value))}</text>'
    )


def mono_text(
    x: float,
    y: float,
    value: object,
    size: float,
    fill: str,
    weight: int = 500,
    anchor: str = "start",
    spacing: str | None = None,
) -> str:
    ls = f' letter-spacing="{spacing}"' if spacing else ""
    return (
        f'<text x="{x:g}" y="{y:g}" font-family="{escape(MONO_FONT)}" '
        f'font-size="{size:g}" font-weight="{weight}" fill="{fill}" '
        f'text-anchor="{anchor}"{ls}>{escape(str(value))}</text>'
    )
