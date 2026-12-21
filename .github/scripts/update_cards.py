#!/usr/bin/env python3
"""Regenerate project card SVGs from GitHub API. Run by Actions daily."""
import html, json, os, urllib.request
PROJECTS = [
    ("card-morning-report", "morning-report", "📰 AI 每日早报", "每日自动生成的 AI 早报站", "GitHub 热门 · HF 论文 · ASR 前沿", "#0066FF"),
    ("card-tokenbom", "tokenbom-prices", "💰 TokenBom 模型价格榜", "大模型价格对比与月成本估算", "单文件 · 零依赖 · 纯前端", "#00B4D8"),
    ("card-atlas", "three-kingdoms-atlas", "🗺️ 三国历史地图", "交互式三国历史地图事件图", "公元 184–280 · 数据可视化", "#00B4D8"),
    ("card-travel", "travel-plan", "🧪 travel-plan", "个人网页实验场", "personal web playground", "#0066FF"),
]
def fetch(repo):
    req = urllib.request.Request(f"https://api.github.com/repos/yut-cyber/{repo}",
        headers={"Accept": "application/vnd.github+json", "User-Agent": "profile-cards"})
    tok = os.environ.get("GITHUB_TOKEN")
    if tok: req.add_header("Authorization", f"Bearer {tok}")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)
for fn, repo, title, d1, d2, color in PROJECTS:
    try:
        d = fetch(repo)
        lang = d.get("language") or "—"; stars = d.get("stargazers_count", 0)
        upd = (d.get("pushed_at") or "")[5:10]
    except Exception:
        lang, stars, upd = "—", 0, ""
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 170" width="560" height="170" role="img" aria-label="{html.escape(title)}">
<style>.t{{font:700 25px 'Noto Sans SC','PingFang SC','Microsoft YaHei',sans-serif;fill:#0A2540}}.d{{font:400 19px 'Noto Sans SC','PingFang SC','Microsoft YaHei',sans-serif;fill:#4A6B8A}}.m{{font:600 16px ui-monospace,Menlo,Consolas,monospace;fill:#7FA8C9}}</style>
<rect x="2" y="2" width="556" height="166" rx="16" fill="#FFFFFF" stroke="#D7E8F5" stroke-width="2"/>
<rect x="2" y="2" width="10" height="166" rx="5" fill="{color}"/>
<text class="t" x="34" y="52">{html.escape(title)}</text>
<text class="d" x="34" y="92">{html.escape(d1)}</text>
<text class="d" x="34" y="120">{html.escape(d2)}</text>
<circle cx="42" cy="146" r="6" fill="{color}"/><text class="m" x="56" y="152">{html.escape(str(lang))}</text>
<text class="m" x="526" y="152" text-anchor="end">★ {stars} · 更新 {upd}</text>
</svg>'''
    open(f"assets/{fn}.svg", "w").write(svg)
print("cards updated")
