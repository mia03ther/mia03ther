#!/usr/bin/env python3
"""Render flush-edge Cyberpunk Pixel Bento SVG assets (hero, stack bento, project cartridges).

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

from profile_theme import (
    THEMES,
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
    "zap": (
        "....AA..",
        "...AA...",
        "..AA....",
        ".AAAAAA.",
        "....AA..",
        "...AA...",
        "..AA....",
        ".A......",
    ),
    "bot": (
        ".A....A.",
        "AA....AA",
        "AAAAAAAA",
        "ABBBBBBA",
        "AAAAAAAA",
        "AA.AA.AA",
        ".AAAAAA.",
        "..AAAA..",
    ),
    "activity": (
        "..AAAA..",
        ".A....A.",
        ".A.BB.A.",
        "..BBBB..",
        ".A.BB.A.",
        ".A....A.",
        "..AAAA..",
        "........",
    ),
    "cpu": (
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
    title: str
    badge: str
    badge_live: bool
    line1: str
    line2: str
    language: str
    accent_key: str
    tags: str
    sprite: str


PROJECTS: tuple[ProjectCard, ...] = (
    ProjectCard(
        slug="kite-x402-chaos-lab",
        slot="PRJ_01",
        title="kite-x402-chaos-lab",
        badge="2026.11",
        badge_live=False,
        line1="Adversarial conformance runner for Kite x402 payment",
        line2="endpoints: replay, auth & idempotency probes.",
        language="TypeScript",
        accent_key="cyan",
        tags="x402 · CHAOS CLI",
        sprite="zap",
    ),
    ProjectCard(
        slug="dafeiyu-wechat",
        slot="PRJ_02",
        title="dafeiyu-wechat",
        badge="★ 3",
        badge_live=False,
        line1="AstrBot + custom WeChat bridge AI companion with",
        line2="vision parsing, memory & scheduled daily posters.",
        language="Python",
        accent_key="magenta",
        tags="ASTRBOT · VISION",
        sprite="bot",
    ),
    ProjectCard(
        slug="reactive-wallet-watch",
        slot="PRJ_03",
        title="reactive-wallet-transfer-watch",
        badge="2026.11",
        badge_live=False,
        line1="Cross-chain ERC-20 transfer monitor via Reactive",
        line2="Network: Sepolia event logs trigger Lasna callbacks.",
        language="Solidity",
        accent_key="violet",
        tags="REACTIVE · EVM",
        sprite="activity",
    ),
    ProjectCard(
        slug="monad-garage",
        slot="PRJ_04",
        title="monad-garage",
        badge="LIVE",
        badge_live=True,
        line1="GENESIS GARAGE on Monad Testnet: swap parts,",
        line2="verify budget on-chain & race the champion ghost.",
        language="Solidity · Web",
        accent_key="green",
        tags="MONAD · ONCHAIN GAME",
        sprite="cpu",
    ),
    ProjectCard(
        slug="web3-learning-wiki",
        slot="PRJ_05",
        title="web3-learning-wiki",
        badge="★ 2 · LIVE",
        badge_live=True,
        line1="Open-source Web3 × AI field notes covering Bittensor,",
        line2="Reactive Network & ETHShenzhen build logs.",
        language="MkDocs",
        accent_key="yellow",
        tags="FIELD NOTES · WIKI",
        sprite="book",
    ),
    ProjectCard(
        slug="veritas-os",
        slot="PRJ_06",
        title="VeritasOS",
        badge="★ 1",
        badge_live=False,
        line1="Auditable AI trust layer combining smart-contract",
        line2="escrow, AI Judge verdicts & MCP risk scoring.",
        language="TypeScript",
        accent_key="blue",
        tags="AI JUDGE · MCP",
        sprite="shield",
    ),
    ProjectCard(
        slug="pc-build-config-generator",
        slot="PRJ_07",
        title="pc-build-config-generator",
        badge="★ 3",
        badge_live=False,
        line1="One-click PC picker for college freshmen: major +",
        line2="budget in, laptop or desktop plan out. No guesswork.",
        language="Python",
        accent_key="yellow",
        tags="CLI · EDUCATION",
        sprite="cpu",
    ),
)

STACK_COLUMNS: tuple[tuple[str, str, tuple[str, ...]], ...] = (
    (
        "01 // LANGUAGES",
        "cyan",
        ("TypeScript", "Python", "Solidity", "JavaScript", "SQL", "Shell"),
    ),
    (
        "02 // AI & WEB3",
        "magenta",
        ("AI Agents", "MCP", "x402", "Foundry", "EVM / Reactive", "Onchain Data"),
    ),
    (
        "03 // WEB & INFRA",
        "yellow",
        ("React", "Next.js", "Node.js", "Docker", "SQLite", "GitHub Actions"),
    ),
)


def build_hero(mode: str) -> str:
    w, h = 960, 214
    t = THEMES[mode]
    is_dark = mode == "dark"

    cat_palette = {
        "B": "#1e2942" if is_dark else "#1e293b",
        "M": t["magenta"],
        "C": t["cyan"],
        "W": "#ffffff",
        "Y": t["yellow"],
    }

    chips = [
        ("AI AGENTS", t["cyan"]),
        ("x402 & MCP", t["magenta"]),
        ("SOLIDITY / EVM", t["violet"]),
        ("PYTHON · TS", t["yellow"]),
    ]
    chip_svgs: list[str] = []
    cx = 28
    for label_text, color in chips:
        cw = round(len(label_text) * 7.2 + 24)
        chip_svgs.append(
            f'<rect x="{cx}" y="164" width="{cw}" height="24" fill="{t["elevated"]}" stroke="{t["border"]}" stroke-width="1" shape-rendering="crispEdges"/>'
            f'<rect x="{cx}" y="164" width="3" height="24" fill="{color}" shape-rendering="crispEdges"/>'
            + mono_text(cx + cw / 2 + 1.5, 180, label_text, 10, t["fg"], weight=700, anchor="middle", spacing="0.6")
        )
        cx += cw + 8

    # Right-side Cyber HUD box: NODE_03 info + Cyber-Cat pixel mascot
    hx, hy, hw, hh = 556, 44, 376, 144
    hud_lines = [
        ("ROLE", "AI × Web3 × Data", t["fg"]),
        ("FOCUS", "Agents · x402 · EVM", t["cyan"]),
        ("STACK", "TS · Python · Solidity", t["violet"]),
        ("BUILD", "Open-source tools", t["green"]),
    ]
    hud_svgs: list[str] = []
    for idx, (k, v, vc) in enumerate(hud_lines):
        ly = hy + 52 + idx * 21
        hud_svgs.extend(
            [
                mono_text(hx + 14, ly, k, 9.8, t["muted"], weight=700, spacing="0.8"),
                mono_text(hx + 66, ly, v, 10.5, vc, weight=600),
            ]
        )

    cat_box_x = hx + hw - 108
    cat_box_y = hy + 36
    glow_c = t["cyan"]
    glow_m = t["magenta"]

    return "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">',
            '<title id="title">MIA_ETHER — Cyberpunk Pixel Terminal</title>',
            '<desc id="desc">AI x Web3 x Data Builder. Cyberpunk pixel-art banner with crisp bitmap lettering and animated cyber-cat visor.</desc>',
            "<defs>",
            grid_pattern("hgrid", t["grid"], t["grid_opacity"], step=20),
            scanline_pattern("hscan", t["scan"], t["scan_opacity"]),
            f'<radialGradient id="hglowc" cx="78%" cy="46%" r="36%"><stop stop-color="{glow_c}" stop-opacity="0.14"/><stop offset="1" stop-color="{glow_c}" stop-opacity="0"/></radialGradient>',
            f'<radialGradient id="hglowm" cx="22%" cy="62%" r="38%"><stop stop-color="{glow_m}" stop-opacity="0.10"/><stop offset="1" stop-color="{glow_m}" stop-opacity="0"/></radialGradient>',
            f'<clipPath id="hclip"><rect x="1" y="1" width="{w - 2}" height="{h - 2}"/></clipPath>',
            "</defs>",
            "<style>@media(prefers-reduced-motion:reduce){.anim{display:none}}</style>",
            f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1.5" shape-rendering="crispEdges"/>',
            '<g clip-path="url(#hclip)">',
            f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" fill="url(#hgrid)"/>',
            f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" fill="url(#hglowc)"/>',
            f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" fill="url(#hglowm)"/>',
            # Top cyber terminal bar
            f'<rect x="1" y="1" width="{w - 2}" height="28" fill="{t["inset"]}"/>',
            f'<path d="M1 29H{w - 1}" stroke="{t["border_soft"]}" shape-rendering="crispEdges"/>',
            f'<rect x="16" y="11" width="7" height="7" fill="{t["magenta"]}" shape-rendering="crispEdges"/>',
            f'<rect x="27" y="11" width="7" height="7" fill="{t["yellow"]}" shape-rendering="crispEdges"/>',
            f'<rect x="38" y="11" width="7" height="7" fill="{t["cyan"]}" shape-rendering="crispEdges"/>',
            mono_text(56, 19, "SYS://MIA_ETHER.NODE_03", 10.5, t["fg"], weight=700, spacing="1"),
            mono_text(w - 30, 19, "GUANGZHOU · UTC+8  [ONLINE]", 10.5, t["cyan"], weight=600, anchor="end", spacing="0.6"),
            f'<rect class="anim" x="{w - 22}" y="11" width="7" height="7" fill="{t["green"]}" shape-rendering="crispEdges">'
            '<animate attributeName="opacity" values="1;0.25;1" dur="1.8s" repeatCount="indefinite"/></rect>',
            # Left column: 5x7 Pixel Logo with subtle cyan/magenta chromatic offset
            render_pixel_text("MIA_ETHER", 26, 49, 6, t["cyan"], char_gap=1, opacity=0.85),
            render_pixel_text("MIA_ETHER", 30, 51, 6, t["magenta"], char_gap=1, opacity=0.85),
            render_pixel_text("MIA_ETHER", 28, 50, 6, t["fg"], char_gap=1),
            mono_text(28, 118, "> BUILDER // AI AGENTS · WEB3 · ONCHAIN DATA", 12.5, t["fg"], weight=700, spacing="0.4"),
            f'<rect class="anim" x="410" y="107" width="7" height="12" fill="{t["cyan"]}" shape-rendering="crispEdges">'
            '<animate attributeName="opacity" values="1;0;1" dur="1.1s" repeatCount="indefinite"/></rect>',
            sans_text(28, 142, "Shipping AI agents, x402 payment protocols, MCP tooling & onchain EVM apps.", 13, t["secondary"], weight=500),
            *chip_svgs,
            # Right column: Cyber HUD terminal card + Pixel Cat Mascot
            f'<rect x="{hx}" y="{hy}" width="{hw}" height="{hh}" fill="{t["inset"]}" stroke="{t["border"]}" stroke-width="1" shape-rendering="crispEdges"/>',
            f'<rect x="{hx}" y="{hy}" width="{hw}" height="24" fill="{t["elevated"]}"/>',
            f'<path d="M{hx} {hy + 24}H{hx + hw}" stroke="{t["border_soft"]}" shape-rendering="crispEdges"/>',
            f'<rect x="{hx + 12}" y="{hy + 9}" width="6" height="6" fill="{t["cyan"]}" shape-rendering="crispEdges"/>',
            mono_text(hx + 24, hy + 15.5, "NODE_CONFIG.SYS", 9.8, t["fg"], weight=700, spacing="0.8"),
            mono_text(hx + hw - 12, hy + 15.5, "CYBER_03", 9.5, t["magenta"], weight=700, anchor="end", spacing="0.8"),
            *hud_svgs,
            # Pixel Cat pedestal inside HUD right side
            f'<rect x="{cat_box_x}" y="{cat_box_y}" width="94" height="94" fill="{t["surface"]}" stroke="{t["border_soft"]}" stroke-width="1" shape-rendering="crispEdges"/>',
            f'<rect x="{cat_box_x}" y="{cat_box_y}" width="94" height="3" fill="{t["cyan"]}" shape-rendering="crispEdges"/>',
            f'<rect x="{cat_box_x}" y="{cat_box_y + 91}" width="94" height="3" fill="{t["magenta"]}" shape-rendering="crispEdges"/>',
            render_pixel_sprite(CYBER_CAT_SPRITE, cat_box_x + 15, cat_box_y + 19, 4, cat_palette),
            f'<rect class="anim" x="{cat_box_x - 6}" y="{cat_box_y + 18}" width="4" height="4" fill="{t["cyan"]}" shape-rendering="crispEdges">'
            '<animate attributeName="y" values="54;48;54" dur="2.8s" repeatCount="indefinite"/></rect>',
            f'<rect class="anim" x="{cat_box_x + 96}" y="{cat_box_y + 66}" width="4" height="4" fill="{t["magenta"]}" shape-rendering="crispEdges">'
            '<animate attributeName="y" values="110;116;110" dur="3.1s" repeatCount="indefinite"/></rect>',
            f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" fill="url(#hscan)"/>',
            "</g>",
            pixel_brackets(0, 0, w, h, t["cyan"], span=12, thickness=2, inset=1),
            "</svg>",
            "",
        ]
    )


def build_project_card(card: ProjectCard, mode: str, side: str) -> str:
    """Render a 480x144 pixel cartridge SVG with 6px transparent inner gutter (50%+50% flush)."""
    outer_w, h = 480, 144
    card_w = 474
    ox = 0 if side == "left" else 6
    t = THEMES[mode]
    accent = t[card.accent_key]
    sprite_palette = {"A": accent, "B": t["fg"] if mode == "dark" else t["border"]}

    badge_w = round(len(card.badge) * 7 + 16)
    badge_x = ox + card_w - 16 - badge_w
    badge_fg = t["green"] if card.badge_live else t["muted"]
    badge_border = t["green"] if card.badge_live else t["border_soft"]

    return "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{outer_w}" height="{h}" viewBox="0 0 {outer_w} {h}" role="img" aria-labelledby="title desc">',
            f'<title id="title">{escape(card.title)}</title>',
            f'<desc id="desc">{escape(card.line1 + " " + card.line2)}</desc>',
            "<defs>",
            grid_pattern("pgrid", t["grid"], t["grid_opacity"], step=18),
            scanline_pattern("pscan", t["scan"], t["scan_opacity"]),
            f'<clipPath id="pclip"><rect x="{ox + 1}" y="1" width="{card_w - 2}" height="{h - 2}"/></clipPath>',
            "</defs>",
            f'<rect x="{ox + 1}" y="1" width="{card_w - 2}" height="{h - 2}" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1.5" shape-rendering="crispEdges"/>',
            '<g clip-path="url(#pclip)">',
            f'<rect x="{ox + 1}" y="1" width="{card_w - 2}" height="{h - 2}" fill="url(#pgrid)"/>',
            # Top HUD header strip
            f'<rect x="{ox + 1}" y="1" width="{card_w - 2}" height="26" fill="{t["inset"]}"/>',
            f'<path d="M{ox + 1} 27H{ox + card_w - 1}" stroke="{t["border_soft"]}" shape-rendering="crispEdges"/>',
            f'<rect x="{ox + 1}" y="1" width="4" height="{h - 2}" fill="{accent}" shape-rendering="crispEdges"/>',
            f'<rect x="{ox + 16}" y="10" width="7" height="7" fill="{accent}" shape-rendering="crispEdges"/>',
            mono_text(ox + 30, 18, f"{card.slot} // {card.language.upper()}", 9.8, t["muted"], weight=700, spacing="0.8"),
            f'<rect x="{badge_x}" y="5" width="{badge_w}" height="17" fill="{t["elevated"]}" stroke="{badge_border}" stroke-width="1" shape-rendering="crispEdges"/>',
            mono_text(badge_x + badge_w / 2, 16.5, card.badge, 9.2, badge_fg, weight=700, anchor="middle", spacing="0.5"),
            # Title + 8x8 Pixel Sprite
            mono_text(ox + 18, 52, card.title, 14.5, t["fg"], weight=700, spacing="-0.2"),
            render_pixel_sprite(PROJECT_SPRITES[card.sprite], ox + card_w - 44, 36, 3, sprite_palette),
            # Readable 2-line description
            sans_text(ox + 18, 76, card.line1, 12.6, t["secondary"], weight=400),
            sans_text(ox + 18, 95, card.line2, 12.6, t["secondary"], weight=400),
            # Bottom pixel footer
            f'<path d="M{ox + 18} 110H{ox + card_w - 18}" stroke="{t["border_soft"]}" stroke-dasharray="3 3" shape-rendering="crispEdges"/>',
            f'<rect x="{ox + 18}" y="122" width="6" height="6" fill="{accent}" shape-rendering="crispEdges"/>',
            mono_text(ox + 30, 128.5, card.tags, 9.8, t["muted"], weight=600, spacing="0.6"),
            mono_text(ox + card_w - 18, 128.5, "OPEN ->", 9.8, accent, weight=700, anchor="end", spacing="0.6"),
            f'<rect x="{ox + 1}" y="1" width="{card_w - 2}" height="{h - 2}" fill="url(#pscan)"/>',
            "</g>",
            pixel_brackets(ox, 0, card_w, h, accent, span=9, thickness=2, inset=1),
            "</svg>",
            "",
        ]
    )


def build_stack_bento(mode: str) -> str:
    w, h = 960, 134
    t = THEMES[mode]
    col_w = 304
    gap = 12
    start_x = 12
    cols: list[str] = []

    for idx, (heading, accent_key, items) in enumerate(STACK_COLUMNS):
        accent = t[accent_key]
        cx = start_x + idx * (col_w + gap)
        cy = 12
        ch = h - 24
        cols.extend(
            [
                f'<rect x="{cx}" y="{cy}" width="{col_w}" height="{ch}" fill="{t["elevated"]}" stroke="{t["border_soft"]}" stroke-width="1" shape-rendering="crispEdges"/>',
                f'<rect x="{cx}" y="{cy}" width="{col_w}" height="3" fill="{accent}" shape-rendering="crispEdges"/>',
                mono_text(cx + 12, cy + 22, heading, 10, accent, weight=700, spacing="0.8"),
            ]
        )
        px = cx + 12
        py = cy + 38
        max_x = cx + col_w - 12
        for item in items:
            pw = round(len(item) * 6.3 + 21)
            if px + pw > max_x:
                px = cx + 12
                py += 30
            cols.extend(
                [
                    f'<rect x="{px}" y="{py}" width="{pw}" height="24" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1" shape-rendering="crispEdges"/>',
                    f'<rect x="{px}" y="{py}" width="3" height="24" fill="{accent}" shape-rendering="crispEdges"/>',
                    sans_text(px + pw / 2 + 1.5, py + 15.8, item, 11, t["fg"], weight=500, anchor="middle"),
                ]
            )
            px += pw + 7

    return "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">',
            '<title id="title">MIA_ETHER — Stack &amp; Focus</title>',
            '<desc id="desc">Cyberpunk pixel tech stack matrix covering languages, AI and Web3 protocols, and web infrastructure.</desc>',
            "<defs>",
            grid_pattern("sgrid", t["grid"], t["grid_opacity"], step=18),
            scanline_pattern("sscan", t["scan"], t["scan_opacity"]),
            f'<clipPath id="sclip"><rect x="1" y="1" width="{w - 2}" height="{h - 2}"/></clipPath>',
            "</defs>",
            f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1.5" shape-rendering="crispEdges"/>',
            '<g clip-path="url(#sclip)">',
            f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" fill="url(#sgrid)"/>',
            *cols,
            f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" fill="url(#sscan)"/>',
            "</g>",
            pixel_brackets(0, 0, w, h, t["cyan"], span=10, thickness=2, inset=1),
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
        write_svg(ASSETS_DIR / "ui" / f"stack-{mode}.svg", build_stack_bento(mode))
        for idx, card in enumerate(PROJECTS):
            side = "left" if idx % 2 == 0 else "right"
            write_svg(ASSETS_DIR / "projects" / f"{card.slug}-{mode}.svg", build_project_card(card, mode, side))
    print(f"Rendered flush Cyberpunk Pixel Bento hero, stack bento, and {len(PROJECTS)} project cartridges (dark + light).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
