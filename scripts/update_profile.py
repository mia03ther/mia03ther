#!/usr/bin/env python3
"""Generate Cyberpunk Pixel light/dark profile cards from public GitHub REST data.

Usage: python scripts/update_profile.py [--login mia03ther] [--output-dir assets/generated]
Optional GITHUB_TOKEN / GH_TOKEN raises the API rate limit. DASHBOARD_TIMESTAMP
can pin the UTC source timestamp for reproducible rendering. Standard library only.
All API requests and rendering finish before existing assets are replaced.
"""
from __future__ import annotations

import argparse
from collections import Counter
import datetime as dt
from html import escape
import json
import os
from pathlib import Path
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

_SCRIPTS_DIR = str(Path(__file__).resolve().parent)
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

from cyber_theme import (
    THEMES,
    chamfer_points,
    grid_pattern,
    mono_text,
    pixel_brackets,
    scanline_pattern,
)

API = "https://api.github.com"
TIMEOUT = 30
PAGE_SIZE = 100
MAX_REPO_PAGES = 100

CARD_W = 420
CARD_H = 216

DARK_LANGUAGE_COLORS = ["#00f5d4", "#ff2a85", "#ffe600", "#b565ff", "#38bdf8", "#8a97ba"]
LIGHT_LANGUAGE_COLORS = ["#0087a8", "#d61a6c", "#b87400", "#7c3aed", "#0277bd", "#64748b"]


def integer(value: object, label: str) -> int:
    if type(value) is not int or value < 0:
        raise ValueError(f"Invalid nonnegative integer: {label}")
    return value


def get_json(path: str, token: str | None) -> object:
    headers = {
        "User-Agent": "github-profile-cards",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(API + path, headers=headers)
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
        return json.loads(response.read().decode("utf-8"))


def fetch_repos(login: str, token: str | None, max_pages: int = MAX_REPO_PAGES) -> list[dict]:
    """Read every public owned repository; never accept a truncated snapshot."""
    repos, seen = [], set()
    for page in range(1, max_pages + 1):
        batch = get_json(
            f"/users/{login}/repos?type=owner&per_page={PAGE_SIZE}&sort=full_name&direction=asc&page={page}",
            token,
        )
        if not isinstance(batch, list) or len(batch) > PAGE_SIZE:
            raise ValueError("Invalid repository list response")
        for repo in batch:
            if not isinstance(repo, dict):
                raise ValueError("Invalid repository record")
            repo_id = integer(repo.get("id"), "repository ID")
            if repo_id in seen:
                raise ValueError("Repository pagination changed during collection; retry later")
            owner = repo.get("owner")
            if not isinstance(owner, dict) or str(owner.get("login", "")).casefold() != login.casefold():
                raise ValueError("Unexpected repository owner")
            if repo.get("private") is not False or type(repo.get("fork")) is not bool:
                raise ValueError("Expected public repository with fork status")
            if not isinstance(repo.get("name"), str) or not repo["name"]:
                raise ValueError("Missing repository name")
            integer(repo.get("stargazers_count"), "repository stars")
            seen.add(repo_id)
            repos.append(repo)
        if len(batch) < PAGE_SIZE:
            return repos
    raise RuntimeError(f"Repository pagination exceeded {max_pages} pages; no cards were updated")


def fetch_languages(login: str, repos: list[dict], token: str | None) -> tuple[Counter, int, int]:
    """Sum GitHub language bytes across public nonforks, excluding the profile repo."""
    total: Counter = Counter()
    analyzed, with_languages = 0, 0
    for repo in repos:
        if repo["fork"] or repo["name"].casefold() == login.casefold():
            continue
        name = urllib.parse.quote(repo["name"], safe="")
        languages = get_json(f"/repos/{login}/{name}/languages", token)
        if not isinstance(languages, dict):
            raise ValueError("Invalid repository language response")
        for language, amount in languages.items():
            if not isinstance(language, str) or not language:
                raise ValueError("Invalid language name")
            integer(amount, "language bytes")
        total.update({language: amount for language, amount in languages.items() if amount > 0})
        analyzed += 1
        with_languages += any(languages.values())
    return total, analyzed, with_languages


def language_rows(totals: Counter) -> list[tuple[str, int]]:
    ordered = sorted(totals.items(), key=lambda item: (-item[1], item[0].casefold()))
    rows = ordered[:5]
    remainder = sum(amount for _, amount in ordered[5:])
    if remainder:
        rows.append(("Other", remainder))
    return rows


def hud_document(
    title: str,
    description: str,
    header_tag: str,
    accent: str,
    theme: dict[str, str],
    body: list[str],
    footer_left: str,
    date: str,
) -> str:
    outer = chamfer_points(1, 1, CARD_W - 2, CARD_H - 2, cut=10)
    return "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{CARD_W}" height="{CARD_H}" viewBox="0 0 {CARD_W} {CARD_H}" role="img" aria-labelledby="title desc">',
            f"<title id=\"title\">{escape(title)}</title>",
            f"<desc id=\"desc\">{escape(description)}</desc>",
            "<defs>",
            grid_pattern("grid", theme["line"], theme["grid_opacity"], step=18),
            scanline_pattern("scan", theme["scanline"], theme["scan_opacity"]),
            f'<clipPath id="frame"><polygon points="{outer}"/></clipPath>',
            "</defs>",
            f'<polygon points="{outer}" fill="{theme["surface"]}" stroke="{theme["border"]}" stroke-width="1.5"/>',
            '<g clip-path="url(#frame)">',
            f'<rect width="{CARD_W}" height="{CARD_H}" fill="url(#grid)"/>',
            f'<rect width="{CARD_W}" height="28" fill="{theme["panel"]}"/>',
            f'<path d="M0 28H{CARD_W}" stroke="{theme["line"]}" shape-rendering="crispEdges"/>',
            f'<rect x="14" y="10" width="8" height="8" fill="{accent}" shape-rendering="crispEdges"/>',
            mono_text(28, 18, header_tag, 11, theme["fg"], weight=700, spacing="0.8"),
            f'<rect x="352" y="10" width="6" height="6" fill="{theme["green"]}" shape-rendering="crispEdges"/>',
            mono_text(404, 18, "LIVE", 10, theme["green"], weight=700, anchor="end", spacing="1"),
            *body,
            f'<path d="M16 184H{CARD_W - 16}" stroke="{theme["line"]}" stroke-dasharray="3 3" shape-rendering="crispEdges"/>',
            mono_text(18, 202, footer_left, 10, theme["muted"], weight=500),
            mono_text(CARD_W - 18, 202, f"SYNC {date}", 10, theme["muted"], weight=600, anchor="end"),
            f'<rect width="{CARD_W}" height="{CARD_H}" fill="url(#scan)"/>',
            "</g>",
            pixel_brackets(CARD_W, CARD_H, accent, span=10, thickness=2, inset=4),
            "</svg>",
            "",
        ]
    )


def build_stats(login: str, user: dict, repos: list[dict], date: str, theme: dict[str, str]) -> str:
    source = [repo for repo in repos if not repo["fork"]]
    metrics = [
        ("PUBLIC REPOS", integer(user.get("public_repos"), "public repositories"), "includes forks", theme["cyan"]),
        ("SOURCE STARS", sum(repo["stargazers_count"] for repo in source), "owned nonfork repos", theme["yellow"]),
        ("FOLLOWERS", integer(user.get("followers"), "followers"), "GitHub followers", theme["magenta"]),
        ("SOURCE REPOS", len(source), "owned nonfork repos", theme["violet"]),
    ]
    body: list[str] = []
    panel_w, panel_h = 186, 64
    for idx, (label_text, value, _, accent) in enumerate(metrics):
        col, row = idx % 2, idx // 2
        px = 18 + col * (panel_w + 12)
        py = 40 + row * (panel_h + 10)
        body.extend(
            [
                f'<rect x="{px}" y="{py}" width="{panel_w}" height="{panel_h}" fill="{theme["panel"]}" stroke="{theme["line"]}" stroke-width="1" shape-rendering="crispEdges"/>',
                f'<rect x="{px}" y="{py}" width="4" height="{panel_h}" fill="{accent}" shape-rendering="crispEdges"/>',
                f'<rect x="{px + panel_w - 8}" y="{py + 4}" width="4" height="4" fill="{accent}" shape-rendering="crispEdges"/>',
                mono_text(px + 14, py + 21, label_text, 10, theme["muted"], weight=700, spacing="0.8"),
                mono_text(px + 14, py + 50, f"{value:,}", 24, accent, weight=700),
            ]
        )
    description = "; ".join(f"{name}: {val} ({note})" for name, val, note, _ in metrics)
    return hud_document(
        title=f"GitHub statistics for {login}",
        description=description,
        header_tag="SYS.TELEMETRY // GITHUB_STATS",
        accent=theme["cyan"],
        theme=theme,
        body=body,
        footer_left="PUBLIC INCL. FORKS · SOURCE = NONFORKS",
        date=date,
    )


def build_metrics(
    login: str,
    totals: Counter,
    analyzed: int,
    with_languages: int,
    date: str,
    theme: dict[str, str],
    dark: bool,
) -> str:
    rows = language_rows(totals)
    total = sum(totals.values())
    colors = DARK_LANGUAGE_COLORS if dark else LIGHT_LANGUAGE_COLORS
    bar_x, bar_y, bar_w, bar_h = 18, 42, CARD_W - 36, 16
    body = [
        f'<rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" fill="{theme["panel"]}" stroke="{theme["line"]}" shape-rendering="crispEdges"/>',
    ]
    if total:
        inner_x, inner_y, inner_w, inner_h = bar_x + 2, bar_y + 2, bar_w - 4, bar_h - 4
        body.extend(
            [
                f'<defs><clipPath id="langbar"><rect x="{inner_x}" y="{inner_y}" width="{inner_w}" height="{inner_h}"/></clipPath></defs>',
                '<g clip-path="url(#langbar)">',
            ]
        )
        cx = float(inner_x)
        for index, (_, amount) in enumerate(rows):
            seg_w = amount / total * inner_w
            body.append(
                f'<rect x="{cx:.4f}" y="{inner_y}" width="{seg_w:.4f}" height="{inner_h}" fill="{colors[index]}" shape-rendering="crispEdges"/>'
            )
            cx += seg_w
        # Pixel tick dividers over the bar for an 8-bit segmented telemetry look.
        for tick in range(inner_x + 12, inner_x + inner_w, 12):
            body.append(
                f'<rect x="{tick}" y="{inner_y}" width="2" height="{inner_h}" fill="{theme["surface"]}" fill-opacity="0.7" shape-rendering="crispEdges"/>'
            )
        body.append("</g>")
        for index, (name, amount) in enumerate(rows):
            col, row = index % 2, index // 2
            lx = 18 + col * 198
            ly = 82 + row * 32
            body.extend(
                [
                    f'<rect x="{lx}" y="{ly}" width="186" height="24" fill="{theme["panel"]}" stroke="{theme["line"]}" shape-rendering="crispEdges"/>',
                    f'<rect x="{lx + 6}" y="{ly + 7}" width="10" height="10" fill="{colors[index]}" shape-rendering="crispEdges"/>',
                    mono_text(lx + 22, ly + 16, name, 11, theme["fg"], weight=600),
                    mono_text(lx + 178, ly + 16, f"{amount / total:.1%}", 11, colors[index], weight=700, anchor="end"),
                ]
            )
    else:
        body.append(mono_text(18, 96, "NO LANGUAGE BYTES REPORTED.", 12, theme["muted"]))

    description = (
        f"Language byte share across {analyzed} public owned nonfork repositories "
        f"({with_languages} with language data); profile repository excluded. "
        + ("; ".join(f"{name}: {amount / total:.1%}" for name, amount in rows) if total else "No language bytes reported.")
    )
    return hud_document(
        title=f"Repository languages for {login}",
        description=description,
        header_tag="CODE.DNA // LANGUAGE_BYTES",
        accent=theme["magenta"],
        theme=theme,
        body=body,
        footer_left=f"{analyzed} SOURCE REPOS · PROFILE EXCLUDED",
        date=date,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--login", default="mia03ther")
    parser.add_argument("--output-dir", type=Path, default=Path("assets/generated"))
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?", args.login):
        parser.error("--login must be a GitHub username")
    login = args.login
    token = next(
        (os.environ[key].strip() for key in ("GITHUB_TOKEN", "GH_TOKEN") if os.environ.get(key, "").strip()),
        None,
    )
    raw_stamp = os.environ.get("DASHBOARD_TIMESTAMP", "").strip()
    stamp = (
        dt.datetime.fromisoformat(raw_stamp.replace("Z", "+00:00"))
        if raw_stamp
        else dt.datetime.now(dt.timezone.utc)
    )
    if stamp.tzinfo is None:
        raise ValueError("DASHBOARD_TIMESTAMP must include a timezone")
    date = stamp.astimezone(dt.timezone.utc).strftime("%Y-%m-%d")
    user = get_json(f"/users/{login}", token)
    if not isinstance(user, dict):
        raise ValueError("Invalid user response")
    repos = fetch_repos(login, token)
    if integer(user.get("public_repos"), "public repositories") != len(repos):
        raise RuntimeError("Repository count changed during collection; retry later")
    totals, analyzed, with_languages = fetch_languages(login, repos, token)
    assets = {}
    for name, theme in THEMES.items():
        assets[f"stats-{name}.svg"] = build_stats(login, user, repos, date, theme)
        assets[f"metrics-{name}.svg"] = build_metrics(login, totals, analyzed, with_languages, date, theme, name == "dark")
    # Complete collection and rendering before touching any currently published SVG.
    args.output_dir.mkdir(parents=True, exist_ok=True)
    staged = []
    try:
        for name, content in assets.items():
            temporary = args.output_dir / f".{name}.tmp"
            temporary.write_text(content, encoding="utf-8", newline="\n")
            staged.append((temporary, args.output_dir / name))
        for temporary, target in staged:
            temporary.replace(target)
    finally:
        for temporary, _ in staged:
            temporary.unlink(missing_ok=True)
    print(f"Updated four cards from {len(repos)} public repos; analyzed {analyzed} source repos.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except urllib.error.HTTPError as error:
        print(f"GitHub API returned HTTP {error.code}; existing cards preserved.", file=sys.stderr)
        raise SystemExit(1)
    except (urllib.error.URLError, TimeoutError, ValueError, RuntimeError, OSError):
        print(
            "Profile refresh failed; existing cards preserved. Check API access, rate limits, and response shape.",
            file=sys.stderr,
        )
        raise SystemExit(1)
