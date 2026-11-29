"""Shared Cyberpunk Pixel Bento SVG primitives, bitmap font, and Dark/Light palettes.

Standard library only so GitHub Actions workflows can import it directly.
Balances crisp pixel-art HUD craft with GitHub Dark (#0d1117) / Light (#ffffff) surface contrast.
"""
from __future__ import annotations

from html import escape

SANS_FONT = 'Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif'
MONO_FONT = '"JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace'

THEMES = {
    "dark": {
        "canvas": "#0d1117",
        "surface": "#141925",
        "elevated": "#1b2232",
        "inset": "#0f141e",
        "border": "#303b54",
        "border_soft": "#242d42",
        "fg": "#f0f5ff",
        "secondary": "#a1aecb",
        "muted": "#7b88a8",
        "cyan": "#00e5ff",
        "magenta": "#ff3b9a",
        "yellow": "#ffd166",
        "violet": "#b78bfa",
        "green": "#39ff88",
        "blue": "#38bdf8",
        "accent": "#00e5ff",
        "emerald": "#39ff88",
        "amber": "#ffd166",
        "rose": "#ff3b9a",
        "grid": "#2a3550",
        "grid_opacity": "0.22",
        "scan": "#000000",
        "scan_opacity": "0.09",
    },
    "light": {
        "canvas": "#ffffff",
        "surface": "#f7f9fe",
        "elevated": "#ffffff",
        "inset": "#eef2fb",
        "border": "#1e293b",
        "border_soft": "#cbd5e1",
        "fg": "#0f172a",
        "secondary": "#475569",
        "muted": "#64748b",
        "cyan": "#0077a3",
        "magenta": "#c81e6e",
        "yellow": "#b45309",
        "violet": "#6d28d9",
        "green": "#047857",
        "blue": "#0369a1",
        "accent": "#0077a3",
        "emerald": "#047857",
        "amber": "#b45309",
        "rose": "#c81e6e",
        "grid": "#cbd5e1",
        "grid_opacity": "0.35",
        "scan": "#0f172a",
        "scan_opacity": "0.025",
    },
}

FONT_5X7: dict[str, tuple[str, ...]] = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#..##", "#...#", "#...#", ".####"),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "#..#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#...#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#...#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "..##.", ".#...", "#....", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("#...#", "#...#", "#...#", "#####", "....#", "....#", "....#"),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "####.", "#...#", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "...#.", ".##.."),
    "_": (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", "..#..", "..#.."),
    "/": ("....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."),
    ":": (".....", "..#..", "..#..", ".....", "..#..", "..#..", "....."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
}


def grid_pattern(pid: str, color: str, opacity: str, step: int = 20) -> str:
    return (
        f'<pattern id="{pid}" width="{step}" height="{step}" patternUnits="userSpaceOnUse">'
        f'<path d="M{step} 0H0V{step}" fill="none" stroke="{color}" '
        f'stroke-width="1" stroke-opacity="{opacity}"/>'
        "</pattern>"
    )


def scanline_pattern(pid: str, color: str, opacity: str) -> str:
    return (
        f'<pattern id="{pid}" width="4" height="4" patternUnits="userSpaceOnUse">'
        f'<rect width="4" height="1" fill="{color}" fill-opacity="{opacity}"/>'
        "</pattern>"
    )


def pixel_brackets(
    x: float,
    y: float,
    w: float,
    h: float,
    color: str,
    span: int = 10,
    thickness: int = 2,
    inset: int = 0,
) -> str:
    """Draw 4 crisp pixel-stepped HUD corner brackets at the card's exact corners."""
    x0, y0 = x + inset, y + inset
    x1, y1 = x + w - inset, y + h - inset
    paths = [
        f"M{x0:g},{y0 + span:g}V{y0:g}H{x0 + span:g}",
        f"M{x1 - span:g},{y0:g}H{x1:g}V{y0 + span:g}",
        f"M{x0:g},{y1 - span:g}V{y1:g}H{x0 + span:g}",
        f"M{x1 - span:g},{y1:g}H{x1:g}V{y1 - span:g}",
    ]
    return (
        f'<path d="{" ".join(paths)}" fill="none" stroke="{color}" '
        f'stroke-width="{thickness}" shape-rendering="crispEdges"/>'
    )


def render_pixel_text(
    text: str,
    x: float,
    y: float,
    pixel: int,
    fill: str,
    char_gap: int = 1,
    opacity: float = 1.0,
) -> str:
    """Render uppercase text using the 5x7 bitmap font as one merged crispEdges path."""
    segs: list[str] = []
    cursor_x = x
    advance = (5 + char_gap) * pixel
    for ch in text.upper():
        glyph = FONT_5X7.get(ch, FONT_5X7[" "])
        for row_idx, row in enumerate(glyph):
            col_idx = 0
            while col_idx < len(row):
                if row[col_idx] == "#":
                    run = 1
                    while col_idx + run < len(row) and row[col_idx + run] == "#":
                        run += 1
                    rx = cursor_x + col_idx * pixel
                    ry = y + row_idx * pixel
                    rw = run * pixel
                    segs.append(f"M{rx:g},{ry:g}h{rw:g}v{pixel:g}h-{rw:g}z")
                    col_idx += run
                else:
                    col_idx += 1
        cursor_x += advance
    if not segs:
        return ""
    op = f' fill-opacity="{opacity:g}"' if opacity < 1.0 else ""
    return f'<path d="{"".join(segs)}" fill="{fill}"{op} shape-rendering="crispEdges"/>'


def render_pixel_sprite(
    rows: tuple[str, ...],
    x: float,
    y: float,
    pixel: int,
    palette: dict[str, str],
) -> str:
    """Render a multi-color ASCII pixel map into merged crispEdges paths per palette key."""
    by_color: dict[str, list[str]] = {}
    for row_idx, row in enumerate(rows):
        col_idx = 0
        while col_idx < len(row):
            ch = row[col_idx]
            if ch in palette:
                run = 1
                while col_idx + run < len(row) and row[col_idx + run] == ch:
                    run += 1
                rx = x + col_idx * pixel
                ry = y + row_idx * pixel
                rw = run * pixel
                by_color.setdefault(palette[ch], []).append(
                    f"M{rx:g},{ry:g}h{rw:g}v{pixel:g}h-{rw:g}z"
                )
                col_idx += run
            else:
                col_idx += 1
    return "".join(
        f'<path d="{"".join(segs)}" fill="{color}" shape-rendering="crispEdges"/>'
        for color, segs in by_color.items()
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
