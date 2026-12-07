#!/usr/bin/env python3
"""Sync the latest morning-report headlines into the profile README.

Fetches the generated morning-report page from the morning-report repo,
extracts the edition date and the GitHub Trending Top 3, and rewrites
the README block between <!-- MORNING:START --> and <!-- MORNING:END -->.
Stdlib only. Exits 0 without changes if parsing fails (keeps old block).
"""
import re
import sys
import urllib.request
from pathlib import Path

SOURCE_URL = "https://raw.githubusercontent.com/yut-cyber/morning-report/main/docs/index.html"
SITE_URL = "https://yut-cyber.github.io/morning-report/"
README = Path(__file__).resolve().parent.parent / "README.md"
START = "<!-- MORNING:START -->"
END = "<!-- MORNING:END -->"

DATE_RE = re.compile(r'class="meta-chip hot">(\d{4}-\d{2}-\d{2})')
CARD_RE = re.compile(
    r'<article class="tcard">.*?'
    r'<a class="tcard-name" href="([^"]+)"[^>]*>([^<]+)</a>.*?'
    r'<p class="tcard-sum">([^<]+)</p>.*?'
    r'<span class="chip chip-lang">([^<]+)</span>'
    r'<span class="chip chip-star">([^<]+)</span>'
    r'<span class="chip chip-today">([^<]+)</span>',
    re.DOTALL,
)


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "morning-report-sync"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8", "replace")


def truncate(text: str, limit: int = 52) -> str:
    text = " ".join(text.split())
    return text if len(text) <= limit else text[:limit].rstrip() + "…"


def build_block(html: str) -> str | None:
    m = DATE_RE.search(html)
    cards = CARD_RE.findall(html)
    if not m or len(cards) < 3:
        return None
    date = m.group(1)
    lines = [
        f"> 📰 **AI 每日早报 · {date}** — GitHub 热门 Top 3（[完整版 →]({SITE_URL})）",
    ]
    for i, (url, name, summary, lang, stars, today) in enumerate(cards[:3], 1):
        lines.append(
            f"> {i}. [{name}]({url}) — {truncate(summary)}"
            f"（{lang} · {stars} · {today}）"
        )
    return "\n".join(lines)


def main() -> int:
    try:
        html = fetch(SOURCE_URL)
    except Exception as exc:  # keep old block on any fetch failure
        print(f"fetch failed: {exc}", file=sys.stderr)
        return 0
    block = build_block(html)
    if block is None:
        print("parse failed; README unchanged", file=sys.stderr)
        return 0
    text = README.read_text(encoding="utf-8")
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.DOTALL)
    if not pattern.search(text):
        print("markers not found; README unchanged", file=sys.stderr)
        return 0
    new_text = pattern.sub(f"{START}\n{block}\n{END}", text, count=1)
    if new_text != text:
        README.write_text(new_text, encoding="utf-8")
        print("README updated")
    else:
        print("no change")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
