"""Shared Cyberpunk Pixel SVG primitives, palettes, and bitmap renderer.

Standard library only so GitHub Actions workflows can import it directly.
"""
from __future__ import annotations

from html import escape

MONO_FONT = 'ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", monospace'
SANS_FONT = '-apple-system, BlinkMacSystemFont, "Segoe UI", Arial, sans-serif'

THEMES = {
    "dark": {
        "bg": "#060811",
        "surface": "#0c1020",
        "panel": "#11172d",
        "fg": "#eef2ff",
        "muted": "#8a97ba",
        "line": "#222c4f",
        "border": "#2d3b6b",
        "cyan": "#00f5d4",
        "magenta": "#ff2a85",
        "yellow": "#ffe600",
        "violet": "#b565ff",
        "green": "#39ff14",
        "blue": "#38bdf8",
        "scanline": "#000000",
        "scan_opacity": "0.22",
        "grid_opacity": "0.14",
    },
    "light": {
        "bg": "#e9eefb",
        "surface": "#f7f9ff",
        "panel": "#ffffff",
        "fg": "#11162b",
        "muted": "#4b5778",
        "line": "#c5d0ea",
        "border": "#1b2345",
        "cyan": "#0087a8",
        "magenta": "#d61a6c",
        "yellow": "#b87400",
        "violet": "#7c3aed",
        "green": "#048a5e",
        "blue": "#0277bd",
        "scanline": "#1b2345",
        "scan_opacity": "0.035",
        "grid_opacity": "0.16",
    },
}

# 5x7 bitmap font for crisp pixel-art headlines & tags.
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


def chamfer_points(x: float, y: float, w: float, h: float, cut: float = 8) -> str:
    """Return polygon points for a 45-degree cyber-chamfered frame."""
    pts = [
        (x + cut, y),
        (x + w - cut, y),
        (x + w, y + cut),
        (x + w, y + h - cut),
        (x + w - cut, y + h),
        (x + cut, y + h),
        (x, y + h - cut),
        (x, y + cut),
    ]
    return " ".join(f"{px:g},{py:g}" for px, py in pts)


def pixel_brackets(w: float, h: float, color: str, span: int = 12, thickness: int = 2, inset: int = 4) -> str:
    """Draw 4 crisp pixel-stepped HUD corner brackets."""
    x0, y0 = inset, inset
    x1, y1 = w - inset, h - inset
    paths = [
        f"M{x0},{y0 + span}V{y0}H{x0 + span}",
        f"M{x1 - span},{y0}H{x1}V{y0 + span}",
        f"M{x0},{y1 - span}V{y1}H{x0 + span}",
        f"M{x1 - span},{y1}H{x1}V{y1 - span}",
    ]
    return (
        f'<path d="{" ".join(paths)}" fill="none" stroke="{color}" '
        f'stroke-width="{thickness}" shape-rendering="crispEdges"/>'
    )


def scanline_pattern(pid: str, color: str, opacity: str) -> str:
    return (
        f'<pattern id="{pid}" width="4" height="3" patternUnits="userSpaceOnUse">'
        f'<rect width="4" height="1" fill="{color}" fill-opacity="{opacity}"/>'
        f"</pattern>"
    )


def grid_pattern(pid: str, color: str, opacity: str, step: int = 18) -> str:
    return (
        f'<pattern id="{pid}" width="{step}" height="{step}" patternUnits="userSpaceOnUse">'
        f'<path d="M{step} 0H0V{step}" fill="none" stroke="{color}" '
        f'stroke-width="1" stroke-opacity="{opacity}"/>'
        f"</pattern>"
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


def mono_text(
    x: float,
    y: float,
    value: object,
    size: int,
    fill: str,
    weight: int = 500,
    anchor: str = "start",
    spacing: str | None = None,
) -> str:
    ls = f' letter-spacing="{spacing}"' if spacing else ""
    return (
        f'<text x="{x:g}" y="{y:g}" font-family="{escape(MONO_FONT)}" '
        f'font-size="{size}" font-weight="{weight}" fill="{fill}" '
        f'text-anchor="{anchor}"{ls}>{escape(str(value))}</text>'
    )


def sans_text(
    x: float,
    y: float,
    value: object,
    size: int,
    fill: str,
    weight: int = 500,
    anchor: str = "start",
) -> str:
    return (
        f'<text x="{x:g}" y="{y:g}" font-family="{escape(SANS_FONT)}" '
        f'font-size="{size}" font-weight="{weight}" fill="{fill}" '
        f'text-anchor="{anchor}">{escape(str(value))}</text>'
    )
