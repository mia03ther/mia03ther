#!/usr/bin/env python3
"""Render static Cyberpunk Pixel SVG assets (hero, nav buttons, project cards, tech matrix).

Usage: python scripts/render_profile_art.py
Standard library only. Shares palettes and pixel primitives with update_profile.py.
"""
from __future__ import annotations

from dataclasses import dataclass
from html import escape
from pathlib import Path
import sys

_SCRIPTS_DIR = str(Path(__file__).resolve().parent)
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

from cyber_theme import (
    THEMES,
    chamfer_points,
    grid_pattern,
    mono_text,
    pixel_brackets,
    render_pixel_sprite,
    render_pixel_text,
    sans_text,
    scanline_pattern,
)

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"

CYBER_CAT_SPRITE: tuple[str, ...] = (
    "..MM........MM..",
    ".MBBM......MBBM.",
    ".MBBBMMMMMMBBBM.",
    ".BBBBBBBBBBBBBB.",
    ".BBCCCCCCCCCCBB.",
    ".BCWWWCCCCCCWCB.",
    ".BBCCCCCCCCCCBB.",
    ".BBBBBBBBBBBBBB.",
    ".BYYBBBBBBBBYYB.",
    "..BBBBBBBBBBBB..",
    "...BBMMMMMMBB...",
    "..BBCCCCCCCCBB..",
    "..BBCBBBBBBCBB..",
    "...BBBBBBBBBB...",
)

PROJECT_SPRITES: dict[str, tuple[str, ...]] = {
    "bolt": (
        "....AA..",
        "...AA...",
        "..AA....",
        ".AAAAAA.",
        "....AA..",
        "...AA...",
        "..AA....",
        ".A......",
    ),
    "cat": (
        ".A....A.",
        "AA....AA",
        "AAAAAAAA",
        "ABBBBBBA",
        "AAAAAAAA",
        "AA.AA.AA",
        ".AAAAAA.",
        "..AAAA..",
    ),
    "chain": (
        "..AAAA..",
        ".A....A.",
        ".A.BB.A.",
        "..BBBB..",
        ".A.BB.A.",
        ".A....A.",
        "..AAAA..",
        "........",
    ),
    "car": (
        "........",
        "..AAAA..",
        ".ABBBBA.",
        "AAAAAAAA",
        "AAABAAAA",
        "AAAAAAAA",
        ".BB..BB.",
        "........",
    ),
    "book": (
        ".AAAAAA.",
        ".ABBBBA.",
        ".ABBBBA.",
        ".AAAAAA.",
        ".ABBBBA.",
        ".AAAAAA.",
        ".A....A.",
        "........",
    ),
    "shield": (
        ".AAAAAA.",
        "AABBBBAA",
        "ABBBBBBA",
        "ABBAABBA",
        ".ABBBBA.",
        "..ABBA..",
        "...AA...",
        "........",
    ),
}


@dataclass(frozen=True)
class ProjectCard:
    slug: str
    slot: str
    date_lang: str
    title: str
    line1: str
    line2: str
    tags: tuple[str, ...]
    cta: str
    accent_key: str
    sprite: str


PROJECTS: tuple[ProjectCard, ...] = (
    ProjectCard(
        slug="kite-x402-chaos-lab",
        slot="PRJ_01",
        date_lang="2026.11 // TS",
        title="kite-x402-chaos-lab",
        line1="Adversarial conformance runner for Kite x402",
        line2="payment APIs: replay, auth & idempotency probes.",
        tags=("x402", "CHAOS-TEST", "CLI"),
        cta="REPO ->",
        accent_key="cyan",
        sprite="bolt",
    ),
    ProjectCard(
        slug="dafeiyu-wechat",
        slot="PRJ_02",
        date_lang="2026.11 // PY",
        title="dafeiyu-wechat",
        line1="AstrBot + custom WeChat bridge AI companion",
        line2="with vision parsing & scheduled daily posters.",
        tags=("ASTRBOT", "VISION", "★1"),
        cta="REPO ->",
        accent_key="magenta",
        sprite="cat",
    ),
    ProjectCard(
        slug="reactive-wallet-watch",
        slot="PRJ_03",
        date_lang="2026.11 // SOL",
        title="reactive-wallet-transfer-watch",
        line1="Cross-chain ERC-20 monitor via Reactive Network:",
        line2="Sepolia logs trigger Lasna callback alerts.",
        tags=("REACTIVE", "SOLIDITY", "OMNI"),
        cta="REPO ->",
        accent_key="yellow",
        sprite="chain",
    ),
    ProjectCard(
        slug="monad-garage",
        slot="PRJ_04",
        date_lang="2026.11 // SOL+WEB",
        title="monad-garage",
        line1="GENESIS GARAGE on Monad Testnet: swap parts,",
        line2="verify budget on-chain & race the champion ghost.",
        tags=("MONAD", "ONCHAIN-GAME", "LIVE"),
        cta="DEMO ->",
        accent_key="green",
        sprite="car",
    ),
    ProjectCard(
        slug="web3-learning-wiki",
        slot="PRJ_05",
        date_lang="2026.11 // MKDOCS",
        title="web3-learning-wiki",
        line1="Open-source Web3 x AI field notes: Bittensor,",
        line2="Reactive Network & ETHShenzhen build logs.",
        tags=("WIKI", "WEB3-AI", "★2 LIVE"),
        cta="SITE ->",
        accent_key="blue",
        sprite="book",
    ),
    ProjectCard(
        slug="veritas-os",
        slot="PRJ_06",
        date_lang="2026.09 // TS",
        title="VeritasOS",
        line1="Auditable AI trust layer combining smart-contract",
        line2="escrow, AI Judge verdicts & MCP risk scoring.",
        tags=("AI-JUDGE", "MCP", "★1"),
        cta="REPO ->",
        accent_key="violet",
        sprite="shield",
    ),
)

NAV_ITEMS = (
    ("nav-x", "X / TWITTER", "cyan"),
    ("nav-portfolio", "PORTFOLIO", "magenta"),
    ("nav-wiki", "WEB3 WIKI", "yellow"),
    ("nav-email", "EMAIL", "violet"),
)

STACK_COLUMNS = (
    (
        "01 // LANGUAGES & WEB",
        "cyan",
        (
            ("Python", 5),
            ("TypeScript", 5),
            ("Solidity", 4),
            ("React / Next.js", 4),
            ("Tailwind CSS", 4),
        ),
    ),
    (
        "02 // AI & WEB3 PROTOCOL",
        "magenta",
        (
            ("AI Agents / LLM", 5),
            ("MCP Tooling", 5),
            ("x402 Payments", 4),
            ("EVM / Reactive", 4),
            ("Onchain Data / ZK", 4),
        ),
    ),
    (
        "03 // RUNTIME & INFRA",
        "yellow",
        (
            ("Node.js / CLI", 5),
            ("GitHub Actions", 4),
            ("Docker / Linux", 4),
            ("SQLite / Prisma", 4),
            ("MkDocs / Pages", 4),
        ),
    ),
)


def _skyline_blocks() -> str:
    """Crisp pixel night-city skyline silhouette along the bottom right of hero."""
    buildings = [
        (465, 198, 22, 46),
        (490, 184, 28, 60),
        (522, 192, 18, 52),
        (544, 174, 30, 70),
        (578, 188, 24, 56),
        (606, 166, 32, 78),
        (642, 180, 22, 64),
        (668, 170, 26, 74),
        (698, 192, 20, 52),
        (826, 176, 24, 68),
        (854, 188, 26, 56),
    ]
    windows = [
        (496, 192, "#00f5d4"),
        (506, 200, "#ffe600"),
        (550, 182, "#ff2a85"),
        (560, 194, "#00f5d4"),
        (552, 206, "#00f5d4"),
        (612, 174, "#ffe600"),
        (624, 186, "#00f5d4"),
        (614, 198, "#ff2a85"),
        (674, 178, "#00f5d4"),
        (682, 190, "#ffe600"),
        (832, 186, "#ff2a85"),
        (860, 196, "#00f5d4"),
    ]
    parts = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#111936" shape-rendering="crispEdges"/>'
        for x, y, w, h in buildings
    ]
    for idx, (wx, wy, color) in enumerate(windows):
        delay = (idx % 5) * 0.7
        parts.append(
            f'<rect x="{wx}" y="{wy}" width="4" height="4" fill="{color}" shape-rendering="crispEdges">'
            f'<animate attributeName="opacity" values="0.9;0.25;0.9" dur="{2.4 + (idx % 3) * 0.8:.1f}s" '
            f'begin="{delay:.1f}s" repeatCount="indefinite"/></rect>'
        )
    return "".join(parts)


def _perspective_grid() -> str:
    """Synthwave cyberpunk perspective grid floor."""
    lines = ['<path d="M0 212H900 M0 222H900 M0 234H900" stroke="#ff2a85" stroke-opacity="0.22" stroke-width="1"/>']
    for x in range(40, 900, 60):
        dx = (x - 450) * 1.45
        lines.append(
            f'<line x1="{x}" y1="204" x2="{450 + dx:g}" y2="246" stroke="#7b2cbf" stroke-opacity="0.28" stroke-width="1"/>'
        )
    return "".join(lines)


def build_hero(mode: str) -> str:
    w, h = 900, 252
    outer_bg = "#060811" if mode == "dark" else "#e9eefb"
    frame_stroke = "#2d3b6b" if mode == "dark" else "#1b2345"
    # Keep the CRT terminal interior dark in both themes so neon pixel art pops cleanly.
    screen_pts = chamfer_points(4, 4, w - 8, h - 8, cut=12)
    outer_pts = chamfer_points(1, 1, w - 2, h - 2, cut=12)

    cat_palette = {
        "B": "#172040",
        "M": "#ff2a85",
        "C": "#00f5d4",
        "W": "#ffffff",
        "Y": "#ffe600",
    }

    chips = [
        ("x402", "#00f5d4"),
        ("MCP", "#ff2a85"),
        ("SOL", "#ffe600"),
        ("PY / TS", "#b565ff"),
        ("AGENTS", "#38bdf8"),
    ]
    chip_svgs: list[str] = []
    cx = 36
    for label_text, color in chips:
        cw = len(label_text) * 8 + 20
        chip_svgs.append(
            f'<rect x="{cx}" y="174" width="{cw}" height="22" fill="#0e1429" stroke="{color}" stroke-width="1" shape-rendering="crispEdges"/>'
            f'<rect x="{cx}" y="174" width="3" height="22" fill="{color}" shape-rendering="crispEdges"/>'
            + mono_text(cx + cw / 2 + 1, 189, label_text, 10, color, weight=700, anchor="middle", spacing="0.8")
        )
        cx += cw + 10

    return "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">',
            '<title id="title">MIA_ETHER — Cyberpunk Pixel Terminal</title>',
            '<desc id="desc">AI x Web3 x Data Builder. Cyberpunk pixel-art banner with RGB glitch lettering and animated cyber-cat visor.</desc>',
            "<defs>",
            grid_pattern("hgrid", "#222c4f", "0.18", step=20),
            scanline_pattern("hscan", "#000000", "0.24"),
            '<radialGradient id="neonglow" cx="84%" cy="52%" r="36%"><stop stop-color="#ff2a85" stop-opacity="0.22"/><stop offset="0.55" stop-color="#00f5d4" stop-opacity="0.12"/><stop offset="1" stop-color="#080b18" stop-opacity="0"/></radialGradient>',
            f'<clipPath id="crt"><polygon points="{screen_pts}"/></clipPath>',
            "</defs>",
            "<style>@media(prefers-reduced-motion:reduce){.anim{display:none}}</style>",
            f'<rect width="{w}" height="{h}" fill="{outer_bg}" fill-opacity="0"/>',
            f'<polygon points="{outer_pts}" fill="{outer_bg}" stroke="{frame_stroke}" stroke-width="2"/>',
            '<g clip-path="url(#crt)">',
            f'<rect x="4" y="4" width="{w - 8}" height="{h - 8}" fill="#080b18"/>',
            f'<rect x="4" y="4" width="{w - 8}" height="{h - 8}" fill="url(#hgrid)"/>',
            f'<rect x="4" y="4" width="{w - 8}" height="{h - 8}" fill="url(#neonglow)"/>',
            # Top cyber-window status bar
            '<rect x="4" y="4" width="892" height="28" fill="#0f152b"/>',
            '<path d="M4 32H896" stroke="#26325b" shape-rendering="crispEdges"/>',
            '<rect x="20" y="13" width="8" height="8" fill="#ff2a85" shape-rendering="crispEdges"/>',
            '<rect x="32" y="13" width="8" height="8" fill="#ffe600" shape-rendering="crispEdges"/>',
            '<rect x="44" y="13" width="8" height="8" fill="#00f5d4" shape-rendering="crispEdges"/>',
            mono_text(64, 21, "SYS://MIA_ETHER.NODE_03", 11, "#eef2ff", weight=700, spacing="1"),
            mono_text(850, 21, "GUANGZHOU · UTC+8  [ONLINE]", 11, "#00f5d4", weight=600, anchor="end", spacing="0.6"),
            '<rect x="862" y="13" width="8" height="8" fill="#39ff14" shape-rendering="crispEdges">'
            '<animate attributeName="opacity" values="1;0.2;1" dur="1.6s" repeatCount="indefinite"/></rect>',
            # Horizon skyline + perspective grid
            _perspective_grid(),
            _skyline_blocks(),
            # Pixel-art title with RGB chromatic glitch offset
            render_pixel_text("MIA_ETHER", 33, 61, 6, "#00f5d4", char_gap=1, opacity=0.88),
            render_pixel_text("MIA_ETHER", 39, 63, 6, "#ff2a85", char_gap=1, opacity=0.88),
            render_pixel_text("MIA_ETHER", 36, 62, 6, "#f4f7ff", char_gap=1),
            # Subtle animated glitch scan bar across title
            '<rect class="anim" x="32" y="76" width="330" height="3" fill="#00f5d4" fill-opacity="0.35" shape-rendering="crispEdges">'
            '<animate attributeName="y" values="64;96;72;100;64" dur="4.2s" repeatCount="indefinite"/>'
            '<animate attributeName="opacity" values="0;0.45;0;0.3;0" dur="4.2s" repeatCount="indefinite"/></rect>',
            # Prompt & subtitle
            mono_text(36, 134, "> BUILDER // AI AGENTS · WEB3 · ONCHAIN DATA", 14, "#eef2ff", weight=700, spacing="0.4"),
            '<rect x="422" y="122" width="8" height="14" fill="#00f5d4" shape-rendering="crispEdges">'
            '<animate attributeName="opacity" values="1;0;1" dur="1.1s" repeatCount="indefinite"/></rect>',
            mono_text(36, 156, "SHIPPING EXPERIMENTS IN PUBLIC · OPEN SOURCE & PROTOCOL TOOLING", 11, "#8a97ba", weight=500, spacing="0.8"),
            *chip_svgs,
            # Right-side Cyber-Cat Pixel Hologram pedestal & sprite
            '<rect x="734" y="64" width="114" height="114" fill="#0d1327" stroke="#283663" stroke-width="1.5" shape-rendering="crispEdges"/>',
            '<rect x="734" y="64" width="114" height="4" fill="#00f5d4" shape-rendering="crispEdges"/>',
            '<rect x="734" y="174" width="114" height="4" fill="#ff2a85" shape-rendering="crispEdges"/>',
            render_pixel_sprite(CYBER_CAT_SPRITE, 751, 86, 5, cat_palette),
            # Floating pixel bits around mascot
            '<rect class="anim" x="716" y="88" width="6" height="6" fill="#00f5d4" shape-rendering="crispEdges">'
            '<animate attributeName="y" values="88;78;88" dur="2.8s" repeatCount="indefinite"/></rect>',
            '<rect class="anim" x="858" y="142" width="6" height="6" fill="#ff2a85" shape-rendering="crispEdges">'
            '<animate attributeName="y" values="142;152;142" dur="3.1s" repeatCount="indefinite"/></rect>',
            '<rect class="anim" x="720" y="156" width="5" height="5" fill="#ffe600" shape-rendering="crispEdges">'
            '<animate attributeName="opacity" values="1;0.2;1" dur="2.0s" repeatCount="indefinite"/></rect>',
            mono_text(791, 194, "AVATAR // CYBER_03", 9, "#8a97ba", weight=700, anchor="middle", spacing="1"),
            f'<rect x="4" y="4" width="{w - 8}" height="{h - 8}" fill="url(#hscan)"/>',
            "</g>",
            pixel_brackets(w, h, "#00f5d4", span=14, thickness=2, inset=4),
            "</svg>",
            "",
        ]
    )


def build_nav_button(label: str, accent_key: str, mode: str) -> str:
    w, h = 186, 34
    t = THEMES[mode]
    accent = t[accent_key]
    pts = chamfer_points(1, 1, w - 2, h - 2, cut=6)
    return "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}">',
            f'<polygon points="{pts}" fill="{t["panel"]}" stroke="{t["border"]}" stroke-width="1.5"/>',
            f'<rect x="7" y="7" width="4" height="{h - 14}" fill="{accent}" shape-rendering="crispEdges"/>',
            f'<rect x="{w - 13}" y="7" width="5" height="5" fill="{accent}" shape-rendering="crispEdges"/>',
            mono_text(22, 21, label, 11, t["fg"], weight=700, spacing="0.8"),
            mono_text(w - 14, 22, "↗", 12, accent, weight=700, anchor="end"),
            "</svg>",
            "",
        ]
    )


def build_project_card(card: ProjectCard, mode: str) -> str:
    w, h = 420, 154
    t = THEMES[mode]
    accent = t[card.accent_key]
    pts = chamfer_points(1, 1, w - 2, h - 2, cut=9)
    sprite_palette = {"A": accent, "B": t["fg"] if mode == "dark" else t["border"]}

    tag_svgs: list[str] = []
    tx = 16
    for tag in card.tags:
        tw = len(tag) * 7 + 14
        tag_svgs.append(
            f'<rect x="{tx}" y="118" width="{tw}" height="20" fill="{t["surface"]}" stroke="{t["line"]}" shape-rendering="crispEdges"/>'
            + mono_text(tx + tw / 2, 132, tag, 9, accent, weight=700, anchor="middle", spacing="0.6")
        )
        tx += tw + 7

    return "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">',
            f'<title id="title">{escape(card.title)}</title>',
            f'<desc id="desc">{escape(card.line1 + " " + card.line2)}</desc>',
            "<defs>",
            grid_pattern("pgrid", t["line"], t["grid_opacity"], step=16),
            scanline_pattern("pscan", t["scanline"], t["scan_opacity"]),
            f'<clipPath id="pclip"><polygon points="{pts}"/></clipPath>',
            "</defs>",
            f'<polygon points="{pts}" fill="{t["panel"]}" stroke="{t["border"]}" stroke-width="1.5"/>',
            '<g clip-path="url(#pclip)">',
            f'<rect width="{w}" height="{h}" fill="url(#pgrid)"/>',
            f'<rect width="{w}" height="26" fill="{t["surface"]}"/>',
            f'<path d="M0 26H{w}" stroke="{t["line"]}" shape-rendering="crispEdges"/>',
            f'<rect x="0" y="0" width="4" height="{h}" fill="{accent}" shape-rendering="crispEdges"/>',
            f'<rect x="14" y="9" width="8" height="8" fill="{accent}" shape-rendering="crispEdges"/>',
            mono_text(28, 17, f"{card.slot} // {card.date_lang}", 10, t["muted"], weight=700, spacing="0.8"),
            mono_text(w - 14, 17, card.cta, 10, accent, weight=700, anchor="end", spacing="0.8"),
            mono_text(16, 52, card.title, 15, t["fg"], weight=700, spacing="0.2"),
            render_pixel_sprite(PROJECT_SPRITES[card.sprite], w - 46, 36, 3, sprite_palette),
            sans_text(16, 77, card.line1, 12, t["muted"], weight=500),
            sans_text(16, 97, card.line2, 12, t["muted"], weight=500),
            *tag_svgs,
            f'<rect width="{w}" height="{h}" fill="url(#pscan)"/>',
            "</g>",
            pixel_brackets(w, h, accent, span=9, thickness=2, inset=4),
            "</svg>",
            "",
        ]
    )


def build_stack_matrix(mode: str) -> str:
    w, h = 860, 192
    t = THEMES[mode]
    pts = chamfer_points(1, 1, w - 2, h - 2, cut=10)
    cols: list[str] = []
    col_w = 266
    for idx, (heading, accent_key, items) in enumerate(STACK_COLUMNS):
        accent = t[accent_key]
        cx = 16 + idx * (col_w + 15)
        cy = 38
        ch = 140
        cols.extend(
            [
                f'<rect x="{cx}" y="{cy}" width="{col_w}" height="{ch}" fill="{t["panel"]}" stroke="{t["line"]}" shape-rendering="crispEdges"/>',
                f'<rect x="{cx}" y="{cy}" width="{col_w}" height="3" fill="{accent}" shape-rendering="crispEdges"/>',
                mono_text(cx + 12, cy + 21, heading, 10, accent, weight=700, spacing="0.8"),
                f'<path d="M{cx + 12} {cy + 29}H{cx + col_w - 12}" stroke="{t["line"]}" shape-rendering="crispEdges"/>',
            ]
        )
        for row_idx, (skill_name, level) in enumerate(items):
            ry = cy + 48 + row_idx * 20
            cols.append(mono_text(cx + 12, ry, skill_name, 11, t["fg"], weight=600))
            for block in range(5):
                bx = cx + col_w - 58 + block * 9
                by = ry - 9
                bfill = accent if block < level else t["line"]
                cols.append(
                    f'<rect x="{bx}" y="{by}" width="6" height="9" fill="{bfill}" shape-rendering="crispEdges"/>'
                )

    return "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">',
            '<title id="title">MIA_ETHER Tech Stack Loadout</title>',
            '<desc id="desc">Cyberpunk pixel tech stack matrix covering languages, AI/Web3 protocols, and runtime infrastructure.</desc>',
            "<defs>",
            grid_pattern("sgrid", t["line"], t["grid_opacity"], step=18),
            scanline_pattern("sscan", t["scanline"], t["scan_opacity"]),
            f'<clipPath id="sclip"><polygon points="{pts}"/></clipPath>',
            "</defs>",
            f'<polygon points="{pts}" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1.5"/>',
            '<g clip-path="url(#sclip)">',
            f'<rect width="{w}" height="{h}" fill="url(#sgrid)"/>',
            f'<rect width="{w}" height="28" fill="{t["panel"]}"/>',
            f'<path d="M0 28H{w}" stroke="{t["line"]}" shape-rendering="crispEdges"/>',
            f'<rect x="14" y="10" width="8" height="8" fill="{t["cyan"]}" shape-rendering="crispEdges"/>',
            mono_text(28, 18, "LOADOUT.SYS // TECH_STACK_&_PROTOCOLS", 11, t["fg"], weight=700, spacing="0.8"),
            mono_text(w - 16, 18, "MODULES: 15 ACTIVE", 10, t["muted"], weight=600, anchor="end", spacing="0.6"),
            *cols,
            f'<rect width="{w}" height="{h}" fill="url(#sscan)"/>',
            "</g>",
            pixel_brackets(w, h, t["cyan"], span=10, thickness=2, inset=4),
            "</svg>",
            "",
        ]
    )


def write_svg(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")


def main() -> int:
    for mode in ("dark", "light"):
        write_svg(ASSETS_DIR / f"hero-{mode}.svg", build_hero(mode))
        write_svg(ASSETS_DIR / "ui" / f"stack-{mode}.svg", build_stack_matrix(mode))
        for slug, label, accent_key in NAV_ITEMS:
            write_svg(ASSETS_DIR / "ui" / f"{slug}-{mode}.svg", build_nav_button(label, accent_key, mode))
        for card in PROJECTS:
            write_svg(ASSETS_DIR / "projects" / f"{card.slug}-{mode}.svg", build_project_card(card, mode))
    print("Rendered hero, nav buttons, 6 project cartridges, and tech stack matrix (dark + light).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
