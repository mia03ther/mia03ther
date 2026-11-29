#!/usr/bin/env python3
"""Render GitHub-native Bento SVG assets (hero, stack bento & flush 50% project cards).

Usage: python scripts/render_profile_art.py
Standard library only. Shares palettes and typography helpers with update_profile.py.
"""
from __future__ import annotations

from dataclasses import dataclass
from html import escape
from pathlib import Path
import sys

_SCRIPTS_DIR = str(Path(__file__).resolve().parent)
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

from profile_theme import THEMES, dot_grid_pattern, mono_text, sans_text

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"

# Clean 16x16 Lucide-style stroke icons (stroke-width="1.6", round caps/joins).
ICONS: dict[str, str] = {
    "zap": '<polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2" transform="scale(0.667)"/>',
    "bot": (
        '<g transform="scale(0.667)">'
        '<rect x="3" y="11" width="18" height="10" rx="2"/>'
        '<circle cx="12" cy="5" r="2"/>'
        '<path d="M12 7v4M8 16h.01M16 16h.01"/>'
        "</g>"
    ),
    "activity": '<polyline points="22 12 18 12 15 21 9 3 6 12 2 12" transform="scale(0.667)"/>',
    "cpu": (
        '<g transform="scale(0.667)">'
        '<rect x="5" y="5" width="14" height="14" rx="2"/>'
        '<rect x="9" y="9" width="6" height="6"/>'
        '<path d="M9 1v4M15 1v4M9 19v4M15 19v4M1 9h4M1 15h4M19 9h4M19 15h4"/>'
        "</g>"
    ),
    "book": (
        '<g transform="scale(0.667)">'
        '<path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/>'
        '<path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/>'
        "</g>"
    ),
    "shield": (
        '<g transform="scale(0.667)">'
        '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>'
        '<path d="m9 12 2 2 4-4"/>'
        "</g>"
    ),
}


@dataclass(frozen=True)
class ProjectCard:
    slug: str
    title: str
    badge: str
    badge_live: bool
    line1: str
    line2: str
    language: str
    lang_color_key: str
    tags: str
    icon: str


PROJECTS: tuple[ProjectCard, ...] = (
    ProjectCard(
        slug="kite-x402-chaos-lab",
        title="kite-x402-chaos-lab",
        badge="2026.11",
        badge_live=False,
        line1="Adversarial conformance runner for Kite x402 payment",
        line2="endpoints: replay, auth & idempotency probes.",
        language="TypeScript",
        lang_color_key="cyan",
        tags="x402 · Chaos CLI",
        icon="zap",
    ),
    ProjectCard(
        slug="dafeiyu-wechat",
        title="dafeiyu-wechat",
        badge="★ 1",
        badge_live=False,
        line1="AstrBot + custom WeChat bridge AI companion with",
        line2="vision parsing, memory & scheduled daily posters.",
        language="Python",
        lang_color_key="accent",
        tags="AstrBot · Vision",
        icon="bot",
    ),
    ProjectCard(
        slug="reactive-wallet-watch",
        title="reactive-wallet-transfer-watch",
        badge="2026.11",
        badge_live=False,
        line1="Cross-chain ERC-20 transfer monitor via Reactive",
        line2="Network: Sepolia event logs trigger Lasna callbacks.",
        language="Solidity",
        lang_color_key="violet",
        tags="Reactive · EVM",
        icon="activity",
    ),
    ProjectCard(
        slug="monad-garage",
        title="monad-garage",
        badge="LIVE",
        badge_live=True,
        line1="GENESIS GARAGE on Monad Testnet: swap parts,",
        line2="verify budget on-chain & race the champion ghost.",
        language="Solidity · Web",
        lang_color_key="emerald",
        tags="Monad · Onchain Game",
        icon="cpu",
    ),
    ProjectCard(
        slug="web3-learning-wiki",
        title="web3-learning-wiki",
        badge="★ 2 · LIVE",
        badge_live=True,
        line1="Open-source Web3 × AI field notes covering Bittensor,",
        line2="Reactive Network & ETHShenzhen build logs.",
        language="MkDocs",
        lang_color_key="amber",
        tags="Field Notes · Wiki",
        icon="book",
    ),
    ProjectCard(
        slug="veritas-os",
        title="VeritasOS",
        badge="★ 1",
        badge_live=False,
        line1="Auditable AI trust layer combining smart-contract",
        line2="escrow, AI Judge verdicts & MCP risk scoring.",
        language="TypeScript",
        lang_color_key="rose",
        tags="AI Judge · MCP",
        icon="shield",
    ),
)

STACK_COLUMNS: tuple[tuple[str, str, tuple[str, ...]], ...] = (
    (
        "01 · LANGUAGES",
        "accent",
        ("TypeScript", "Python", "Solidity", "JavaScript", "SQL", "Shell"),
    ),
    (
        "02 · AI & WEB3 PROTOCOLS",
        "cyan",
        ("AI Agents", "MCP", "x402", "Foundry", "EVM / Reactive", "Onchain Data"),
    ),
    (
        "03 · WEB & INFRASTRUCTURE",
        "emerald",
        ("React", "Next.js", "Node.js", "Docker", "SQLite", "GitHub Actions"),
    ),
)


def build_hero(mode: str) -> str:
    w, h = 960, 206
    t = THEMES[mode]
    is_dark = mode == "dark"

    glow_a = "#818cf8" if is_dark else "#6366f1"
    glow_b = "#f472b6" if is_dark else "#ec4899"
    glow_a_op = "0.14" if is_dark else "0.07"
    glow_b_op = "0.08" if is_dark else "0.04"
    top_highlight = "#a5b4fc" if is_dark else "#6366f1"
    top_hi_op = "0.4" if is_dark else "0.22"

    pills = [
        ("AI Agents", t["accent"]),
        ("x402 & MCP", t["cyan"]),
        ("Solidity / EVM", t["violet"]),
        ("Python · TypeScript", t["rose"]),
    ]
    pill_svgs: list[str] = []
    px = 32
    for label, dot_color in pills:
        pw = round(len(label) * 6.8 + 30)
        pill_svgs.append(
            f'<rect x="{px}" y="152" width="{pw}" height="26" rx="7" '
            f'fill="{t["elevated"]}" stroke="{t["border"]}" stroke-width="1"/>'
            f'<circle cx="{px + 12}" cy="165" r="2.75" fill="{dot_color}"/>'
            + sans_text(px + 21, 169, label, 11.2, t["secondary"], weight=500)
        )
        px += pw + 8

    # Right-side balanced builder.config.ts card
    cx, cy, cw, ch = 582, 24, 346, 158
    code_lines = [
        ("1", "role:", '"AI × Web3 × Data Builder"', t["fg"]),
        ("2", "focus:", '["Agents", "x402", "EVM"]', t["cyan"]),
        ("3", "stack:", '["TS", "Python", "Solidity"]', t["accent"]),
        ("4", "build:", '"open-source & protocol tools"', t["emerald"]),
        ("5", "state:", '"learning by shipping"', t["rose"]),
    ]
    code_svgs: list[str] = []
    for idx, (num, key, val, val_color) in enumerate(code_lines):
        ly = cy + 52 + idx * 20
        code_svgs.extend(
            [
                mono_text(cx + 14, ly, num, 10, t["muted"], weight=400),
                mono_text(cx + 32, ly, key, 10.8, t["secondary"], weight=500),
                mono_text(cx + 84, ly, val, 10.8, val_color, weight=500),
            ]
        )

    return "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">',
            '<title id="title">MIA_Ether — AI × Web3 × Data Builder</title>',
            '<desc id="desc">Minimal editorial developer banner for MIA_Ether focusing on AI Agents, x402 payments, MCP tooling, and EVM systems.</desc>',
            "<defs>",
            dot_grid_pattern("hdot", t["dot"], t["dot_opacity"], step=20),
            f'<radialGradient id="hglow1" cx="76%" cy="28%" r="48%"><stop stop-color="{glow_a}" stop-opacity="{glow_a_op}"/><stop offset="1" stop-color="{glow_a}" stop-opacity="0"/></radialGradient>',
            f'<radialGradient id="hglow2" cx="22%" cy="88%" r="42%"><stop stop-color="{glow_b}" stop-opacity="{glow_b_op}"/><stop offset="1" stop-color="{glow_b}" stop-opacity="0"/></radialGradient>',
            f'<linearGradient id="topedge" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{top_highlight}" stop-opacity="0"/><stop offset="0.3" stop-color="{top_highlight}" stop-opacity="{top_hi_op}"/><stop offset="0.7" stop-color="{t["cyan"]}" stop-opacity="0.22"/><stop offset="1" stop-color="{top_highlight}" stop-opacity="0"/></linearGradient>',
            f'<clipPath id="hclip"><rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="12"/></clipPath>',
            "</defs>",
            "<style>@media(prefers-reduced-motion:reduce){.pulse{animation:none}}</style>",
            '<g clip-path="url(#hclip)">',
            f'<rect width="{w}" height="{h}" fill="{t["surface"]}"/>',
            f'<rect width="{w}" height="{h}" fill="url(#hdot)"/>',
            f'<rect width="{w}" height="{h}" fill="url(#hglow1)"/>',
            f'<rect width="{w}" height="{h}" fill="url(#hglow2)"/>',
            f'<rect x="0" y="0" width="{w}" height="1.5" fill="url(#topedge)"/>',
            # Left column: Status kicker + Name + 2-line editorial summary + Pills
            f'<circle class="pulse" cx="36" cy="34" r="3.2" fill="{t["emerald"]}">'
            '<animate attributeName="opacity" values="1;0.35;1" dur="2.6s" repeatCount="indefinite"/></circle>',
            mono_text(47, 37.5, "GUANGZHOU · BUILDING IN PUBLIC", 10.2, t["muted"], weight=600, spacing="1.2"),
            sans_text(31, 84, "MIA_Ether", 40, t["fg"], weight=750, spacing="-1.2"),
            sans_text(32, 113, "Building open-source experiments across AI Agents,", 14, t["secondary"], weight=400),
            sans_text(32, 134, "x402 payment protocols, MCP tooling & onchain EVM apps.", 14, t["secondary"], weight=400),
            *pill_svgs,
            # Right column: Sleek builder.config.ts inset card
            f'<rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="10" fill="{t["inset"]}" stroke="{t["border"]}" stroke-width="1"/>',
            f'<path d="M{cx} {cy + 30}H{cx + cw}" stroke="{t["border_soft"]}" stroke-width="1"/>',
            f'<circle cx="{cx + 15}" cy="{cy + 15}" r="3" fill="{t["border"]}"/>',
            f'<circle cx="{cx + 26}" cy="{cy + 15}" r="3" fill="{t["border"]}"/>',
            f'<circle cx="{cx + 37}" cy="{cy + 15}" r="3" fill="{t["border"]}"/>',
            mono_text(cx + 50, cy + 18.5, "builder.config.ts", 10.2, t["secondary"], weight=500),
            mono_text(cx + cw - 14, cy + 18.5, "UTC+8", 9.8, t["muted"], weight=500, anchor="end"),
            *code_svgs,
            "</g>",
            f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="12" fill="none" stroke="{t["border"]}" stroke-width="1"/>',
            "</svg>",
            "",
        ]
    )


def build_project_card(card: ProjectCard, mode: str, side: str) -> str:
    """Render a 480x142 SVG with a 6px transparent inner gutter so 50%+50% rows align flush 0..100%."""
    outer_w, h = 480, 142
    card_w = 474
    ox = 0 if side == "left" else 6
    t = THEMES[mode]
    lang_color = t[card.lang_color_key]
    badge_w = round(len(card.badge) * 6.8 + 18)
    badge_x = ox + card_w - 22 - badge_w
    badge_bg = t["elevated"]
    badge_fg = t["emerald"] if card.badge_live else t["muted"]
    badge_stroke = t["emerald"] if card.badge_live else t["border"]
    badge_stroke_op = "0.5" if card.badge_live else "1"

    return "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{outer_w}" height="{h}" viewBox="0 0 {outer_w} {h}" role="img" aria-labelledby="title desc">',
            f'<title id="title">{escape(card.title)}</title>',
            f'<desc id="desc">{escape(card.line1 + " " + card.line2)}</desc>',
            "<defs>",
            f'<linearGradient id="accentbar" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{lang_color}" stop-opacity="0.8"/><stop offset="1" stop-color="{lang_color}" stop-opacity="0"/></linearGradient>',
            f'<clipPath id="cclip"><rect x="{ox + 0.5:g}" y="0.5" width="{card_w - 1}" height="{h - 1}" rx="12"/></clipPath>',
            "</defs>",
            '<g clip-path="url(#cclip)">',
            f'<rect x="{ox}" y="0" width="{card_w}" height="{h}" fill="{t["surface"]}"/>',
            f'<rect x="{ox + 22}" y="0" width="112" height="2" rx="1" fill="url(#accentbar)"/>',
            f'<g transform="translate({ox + 22}, 22)" fill="none" stroke="{lang_color}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{ICONS[card.icon]}</g>',
            sans_text(ox + 46, 34.5, card.title, 15, t["fg"], weight=650, spacing="-0.2"),
            f'<rect x="{badge_x}" y="20" width="{badge_w}" height="20" rx="6" fill="{badge_bg}" stroke="{badge_stroke}" stroke-opacity="{badge_stroke_op}" stroke-width="1"/>',
            mono_text(badge_x + badge_w / 2, 33.5, card.badge, 9.8, badge_fg, weight=600, anchor="middle", spacing="0.4"),
            sans_text(ox + 22, 64, card.line1, 13, t["secondary"], weight=400),
            sans_text(ox + 22, 83, card.line2, 13, t["secondary"], weight=400),
            f'<path d="M{ox + 22} 104H{ox + card_w - 22}" stroke="{t["border_soft"]}" stroke-width="1"/>',
            f'<circle cx="{ox + 26}" cy="121" r="3.8" fill="{lang_color}"/>',
            sans_text(ox + 37, 124.5, card.language, 11.8, t["secondary"], weight=500),
            mono_text(ox + card_w - 38, 124.5, card.tags, 10.5, t["muted"], weight=500, anchor="end"),
            sans_text(ox + card_w - 22, 124.5, "↗", 12.5, t["muted"], weight=500, anchor="end"),
            "</g>",
            f'<rect x="{ox + 0.5:g}" y="0.5" width="{card_w - 1}" height="{h - 1}" rx="12" fill="none" stroke="{t["border"]}" stroke-width="1"/>',
            "</svg>",
            "",
        ]
    )


def build_stack_bento(mode: str) -> str:
    w, h = 960, 130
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
                f'<rect x="{cx}" y="{cy}" width="{col_w}" height="{ch}" rx="10" fill="{t["elevated"]}" stroke="{t["border_soft"]}" stroke-width="1"/>',
                f'<circle cx="{cx + 16}" cy="{cy + 20}" r="3" fill="{accent}"/>',
                mono_text(cx + 26, cy + 23.5, heading, 10, t["muted"], weight=600, spacing="0.8"),
            ]
        )
        px = cx + 14
        py = cy + 38
        max_x = cx + col_w - 14
        for item in items:
            pw = round(len(item) * 6.2 + 18)
            if px + pw > max_x:
                px = cx + 14
                py += 30
            cols.append(
                f'<rect x="{px}" y="{py}" width="{pw}" height="24" rx="6" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>'
                + sans_text(px + pw / 2, py + 15.8, item, 11, t["fg"], weight=500, anchor="middle")
            )
            px += pw + 7

    return "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">',
            '<title id="title">MIA_Ether — Stack &amp; Focus</title>',
            '<desc id="desc">Languages, AI and Web3 protocols, and web infrastructure used by MIA_Ether.</desc>',
            f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="12" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>',
            *cols,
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
    print("Rendered GitHub-native Bento hero, stack bento, and 6 flush project cards (dark + light).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
