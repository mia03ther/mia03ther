#!/usr/bin/env python3
"""Generate flush-edge Cyberpunk Pixel light/dark profile cards from public GitHub REST data.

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

from profile_theme import THEMES, grid_pattern, mono_text, pixel_brackets, scanline_pattern

API = "https://api.github.com"
TIMEOUT = 30
PAGE_SIZE = 100
MAX_REPO_PAGES = 100

OUTER_W = 480
CARD_W = 474
CARD_H = 208

DARK_LANGUAGE_COLORS = ["#00e5ff", "#ff3b9a", "#ffd166", "#b78bfa", "#38bdf8", "#7b88a8"]
LIGHT_LANGUAGE_COLORS = ["#0077a3", "#c81e6e", "#b45309", "#6d28d9", "#0369a1", "#64748b"]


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
    ox: int,
) -> str:
    return "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{OUTER_W}" height="{CARD_H}" viewBox="0 0 {OUTER_W} {CARD_H}" role="img" aria-labelledby="title desc">',
            f'<title id="title">{escape(title)}</title>',
            f'<desc id="desc">{escape(description)}</desc>',
            "<defs>",
            grid_pattern("grid", theme["grid"], theme["grid_opacity"], step=18),
            scanline_pattern("scan", theme["scan"], theme["scan_opacity"]),
            f'<clipPath id="frame"><rect x="{ox + 1}" y="1" width="{CARD_W - 2}" height="{CARD_H - 2}"/></clipPath>',
            "</defs>",
            f'<rect x="{ox + 1}" y="1" width="{CARD_W - 2}" height="{CARD_H - 2}" fill="{theme["surface"]}" stroke="{theme["border"]}" stroke-width="1.5" shape-rendering="crispEdges"/>',
            '<g clip-path="url(#frame)">',
            f'<rect x="{ox + 1}" y="1" width="{CARD_W - 2}" height="{CARD_H - 2}" fill="url(#grid)"/>',
            f'<rect x="{ox + 1}" y="1" width="{CARD_W - 2}" height="28" fill="{theme["inset"]}"/>',
            f'<path d="M{ox + 1} 29H{ox + CARD_W - 1}" stroke="{theme["border_soft"]}" shape-rendering="crispEdges"/>',
            f'<rect x="{ox + 16}" y="11" width="7" height="7" fill="{accent}" shape-rendering="crispEdges"/>',
            mono_text(ox + 30, 18.5, header_tag, 10.5, theme["fg"], weight=700, spacing="0.8"),
            f'<rect x="{ox + CARD_W - 56}" y="11" width="6" height="6" fill="{theme["green"]}" shape-rendering="crispEdges"/>',
            mono_text(ox + CARD_W - 16, 18.5, "LIVE", 9.8, theme["green"], weight=700, anchor="end", spacing="0.8"),
            *body,
            f'<path d="M{ox + 18} 176H{ox + CARD_W - 18}" stroke="{theme["border_soft"]}" stroke-dasharray="3 3" shape-rendering="crispEdges"/>',
            mono_text(ox + 18, 194, footer_left, 9.8, theme["muted"], weight=500),
            mono_text(ox + CARD_W - 18, 194, f"SYNC {date}", 9.8, theme["muted"], weight=600, anchor="end"),
            f'<rect x="{ox + 1}" y="1" width="{CARD_W - 2}" height="{CARD_H - 2}" fill="url(#scan)"/>',
            "</g>",
            pixel_brackets(ox, 0, CARD_W, CARD_H, accent, span=10, thickness=2, inset=1),
            "</svg>",
            "",
        ]
    )


def build_stats(login: str, user: dict, repos: list[dict], date: str, theme: dict[str, str]) -> str:
    ox = 0
    source = [repo for repo in repos if not repo["fork"]]
    metrics = [
        ("PUBLIC REPOS", integer(user.get("public_repos"), "public repositories"), "includes forks", theme["cyan"]),
        ("SOURCE STARS", sum(repo["stargazers_count"] for repo in source), "owned nonfork repos", theme["yellow"]),
        ("FOLLOWERS", integer(user.get("followers"), "followers"), "GitHub followers", theme["magenta"]),
        ("SOURCE REPOS", len(source), "owned nonfork repos", theme["green"]),
    ]
    body: list[str] = []
    panel_w, panel_h = 213, 58
    for idx, (label_text, value, _, accent) in enumerate(metrics):
        col, row = idx % 2, idx // 2
        px = ox + 18 + col * (panel_w + 12)
        py = 42 + row * (panel_h + 10)
        body.extend(
            [
                f'<rect x="{px}" y="{py}" width="{panel_w}" height="{panel_h}" fill="{theme["elevated"]}" stroke="{theme["border_soft"]}" stroke-width="1" shape-rendering="crispEdges"/>',
                f'<rect x="{px}" y="{py}" width="4" height="{panel_h}" fill="{accent}" shape-rendering="crispEdges"/>',
                f'<rect x="{px + panel_w - 10}" y="{py + 6}" width="4" height="4" fill="{accent}" shape-rendering="crispEdges"/>',
                mono_text(px + 14, py + 20, label_text, 9.8, theme["muted"], weight=700, spacing="0.8"),
                mono_text(px + 14, py + 46, f"{value:,}", 22, theme["fg"], weight=700),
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
        ox=ox,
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
    ox = 6
    rows = language_rows(totals)
    total = sum(totals.values())
    colors = DARK_LANGUAGE_COLORS if dark else LIGHT_LANGUAGE_COLORS
    bar_x, bar_y, bar_w, bar_h = ox + 18, 42, CARD_W - 36, 14
    body = [
        f'<rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" fill="{theme["elevated"]}" stroke="{theme["border_soft"]}" shape-rendering="crispEdges"/>',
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
        # Clean pixel tick dividers over the bar
        for tick in range(inner_x + 14, inner_x + inner_w, 14):
            body.append(
                f'<rect x="{tick}" y="{inner_y}" width="2" height="{inner_h}" fill="{theme["surface"]}" fill-opacity="0.72" shape-rendering="crispEdges"/>'
            )
        body.append("</g>")
        for index, (name, amount) in enumerate(rows):
            col, row = index % 2, index // 2
            lx = ox + 18 + col * 225
            ly = 74 + row * 30
            body.extend(
                [
                    f'<rect x="{lx}" y="{ly}" width="213" height="24" fill="{theme["elevated"]}" stroke="{theme["border_soft"]}" shape-rendering="crispEdges"/>',
                    f'<rect x="{lx + 7}" y="{ly + 7}" width="9" height="9" fill="{colors[index]}" shape-rendering="crispEdges"/>',
                    mono_text(lx + 22, ly + 15.5, name, 11, theme["fg"], weight=600),
                    mono_text(lx + 204, ly + 15.5, f"{amount / total:.1%}", 10.8, colors[index], weight=700, anchor="end"),
                ]
            )
    else:
        body.append(mono_text(ox + 18, 96, "NO LANGUAGE BYTES REPORTED.", 12, theme["muted"]))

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
        ox=ox,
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
