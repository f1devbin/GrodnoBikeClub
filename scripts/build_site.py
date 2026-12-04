#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Генератор статического сайта из issues/*.json: SEO, RSS, sitemap, адаптив."""
import html
import json
import os
import shutil
from datetime import datetime
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
ISSUES_DIR = ROOT / "issues"
STATIC_DIR = ROOT / "static"
SITE_DIR = ROOT / "site"

CFG = json.loads((ROOT / "config.json").read_text("utf-8"))
SITE_CFG = CFG.get("site", {})
TITLE = SITE_CFG.get("title", "Новости для нас")
BASE = (os.environ.get("SITE_URL") or SITE_CFG.get("url", "")).rstrip("/")
CHANNEL = SITE_CFG.get("channel", "")
CHANNEL_NAME = (CFG.get("channel") or {}).get("name", "")

MONTHS = ["января", "февраля", "марта", "апреля", "мая", "июня", "июля",
          "августа", "сентября", "октября", "ноября", "декабря"]
WEEKDAYS = ["понедельник", "вторник", "среда", "четверг",
            "пятница", "суббота", "воскресенье"]

CSS = """
:root{
 --bg:#0b1220;--bg2:#0e1621;--card:#16202e;--card2:#1b2738;
 --text:#eef3fa;--muted:#94a3b8;--line:#233246;--accent:#ffd166;--link:#6cb6ff;
 --radius:20px;--maxw:780px;
}
@media (prefers-color-scheme: light){
 :root{--bg:#f6f7fb;--bg2:#eef1f7;--card:#ffffff;--card2:#f3f5fa;
 --text:#16202e;--muted:#5b6b80;--line:#dde3ee;--accent:#e0a52b;--link:#1f6fd0}
}
*{box-sizing:border-box}
html{scroll-behavior:smooth;-webkit-text-size-adjust:100%}
body{margin:0;min-height:100vh;color:var(--text);background:
 radial-gradient(1100px 620px at 50% -12%,#22324a 0%,var(--bg) 58%) no-repeat,var(--bg);
 font:17px/1.65 system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif}
@media (prefers-color-scheme: light){body{background:
 radial-gradient(1100px 620px at 50% -12%,#dbe6f7 0%,var(--bg) 58%) no-repeat,var(--bg)}}
a{color:var(--link);text-decoration:none}
a:hover{text-decoration:underline}
.skip{position:absolute;left:-999px;top:0;background:var(--card);padding:10px 16px;border-radius:0 0 12px 0}
.skip:focus{left:0;z-index:10}
.wrap{max-width:var(--maxw);margin:0 auto;padding:0 18px 72px}
.site-head{position:sticky;top:0;z-index:5;backdrop-filter:blur(10px);
 background:color-mix(in srgb,var(--bg) 82%,transparent);border-bottom:1px solid var(--line)}
.site-head .inner{max-width:var(--maxw);margin:0 auto;padding:14px 18px;display:flex;
 align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
.brand{display:flex;align-items:center;gap:10px;font-weight:800;font-size:1.05rem;color:var(--text)}
.brand img{width:30px;height:30px;border-radius:8px}
.brand span{color:var(--accent)}
nav.top{display:flex;gap:8px}
nav.top a{font-size:.92rem;color:var(--muted);padding:7px 12px;border:1px solid var(--line);
 border-radius:999px;transition:.15s}
nav.top a:hover{color:var(--text);border-color:var(--accent);text-decoration:none}
.hero{padding:44px 0 26px}
h1{font-size:clamp(1.9rem,6vw,2.9rem);line-height:1.1;letter-spacing:-.02em;margin:0 0 .35em}
.meta{color:var(--muted);font-size:.95rem;margin:0 0 20px}
.lead{font-size:1.08rem;color:var(--text);opacity:.92;border-left:4px solid var(--accent);
 padding:2px 0 2px 16px;margin:0 0 8px}
.items{display:grid;gap:16px;margin-top:26px}
.card{background:var(--card);border:1px solid var(--line);border-radius:var(--radius);
 padding:22px 24px;transition:.18s}
.card:hover{transform:translateY(-2px);border-color:color-mix(in srgb,var(--accent) 45%,var(--line))}
.card h2{font-size:clamp(1.12rem,3.4vw,1.32rem);line-height:1.32;margin:0 0 8px}
.card h2 a{color:var(--text)}
.card h2 a:hover{color:var(--accent);text-decoration:none}
.card p{margin:0 0 10px;color:var(--muted)}
.src{font-size:.88rem;color:var(--muted);margin:0}
.src a{color:var(--link)}
.holy{margin-top:26px;padding:18px 22px;border:1px dashed var(--line);border-radius:16px;
 background:var(--card2);font-size:.98rem}
.holy b{color:var(--accent)}
.cta-row{display:flex;gap:12px;flex-wrap:wrap;margin:34px 0 0}
.cta{display:inline-flex;align-items:center;gap:8px;padding:12px 22px;border-radius:999px;
 background:var(--accent);color:#1b1405;font-weight:700}
.cta:hover{text-decoration:none;filter:brightness(1.05)}
.cta.ghost{background:transparent;color:var(--text);border:1px solid var(--line)}
.archive{margin-top:52px;border-top:1px solid var(--line);padding-top:24px}
.archive h2{font-size:.85rem;letter-spacing:.12em;text-transform:uppercase;color:var(--muted);margin:0 0 8px}
.archive ul{list-style:none;margin:0;padding:0}
.archive li{border-bottom:1px solid var(--line)}
.archive a{display:flex;justify-content:space-between;gap:12px;padding:12px 2px;color:var(--text)}
.archive a:hover{color:var(--accent);text-decoration:none}
.archive span{color:var(--muted);font-size:.9rem;white-space:nowrap}
.pager{display:flex;justify-content:space-between;gap:12px;margin-top:34px;flex-wrap:wrap}
.pager a{font-size:.95rem}
footer{margin-top:56px;border-top:1px solid var(--line);padding-top:22px;color:var(--muted);
 font-size:.88rem;display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap}
footer a{color:var(--muted)}
@media (max-width:560px){.wrap{padding:0 14px 56px}.card{padding:18px 18px}.hero{padding:30px 0 18px}.brand span{display:none}.brand{font-size:1rem}}
@media (prefers-reduced-motion:reduce){*{transition:none!important;scroll-behavior:auto}}
"""


def esc(value):
    return html.escape(value or "", quote=True)


def url_for(path=""):
    if not BASE:
        return path or "./"
    return f"{BASE}/{path}" if path else f"{BASE}/"


def issue_url(issue):
    return url_for(f"{issue['date'][:10]}.html")


def pretty_date(iso):
    day = datetime.fromisoformat(iso)
    return f"{day.day} {MONTHS[day.month - 1]}, {WEEKDAYS[day.weekday()]}"


def description(issue):
    text = issue.get("intro", "")
    if not text and issue.get("items"):
        text = issue["items"][0].get("title", "")
    return " ".join(text.split())[:160]


def plural(n, forms):
    n = abs(n) % 100
    if 11 <= n <= 19:
        return forms[2]
    n %= 10
    if n == 1:
        return forms[0]
    if 2 <= n <= 4:
        return forms[1]
    return forms[2]


def news_word(n):
    return f"{n} {plural(n, ('новость', 'новости', 'новостей'))}"


def head(issue, is_index, prev_issue, next_issue):
    if is_index:
        title = f"{TITLE} — велодайджест Беларуси и Гродно"
        canonical = url_for()
    else:
        title = f"{TITLE} — {pretty_date(issue['date'])}"
        canonical = issue_url(issue)
    desc = description(issue)
    image = url_for("assets/og.png")
    published = issue["date"]

    ld = {
        "@context": "https://schema.org",
        "@type": "WebSite" if is_index else "NewsArticle",
        "description": desc,
        "inLanguage": "ru",
        "url": canonical,
    }
    ld["name" if is_index else "headline"] = title
    if is_index:
        ld["publisher"] = {"@type": "Organization", "name": TITLE,
                           "url": CHANNEL or url_for(),
                           "logo": {"@type": "ImageObject", "url": image}}
    else:
        ld.update({
            "datePublished": published,
            "dateModified": published,
            "mainEntityOfPage": canonical,
            "image": [image],
            "author": {"@type": "Organization", "name": TITLE,
                       "url": CHANNEL or url_for()},
            "publisher": {"@type": "Organization", "name": TITLE,
                          "logo": {"@type": "ImageObject", "url": image}},
        })
        ld["about"] = {
            "@type": "ItemList",
            "itemListElement": [
                {"@type": "ListItem", "position": i, "name": it.get("title", ""),
                 "url": it.get("url", "")}
                for i, it in enumerate(issue.get("items", []), 1)
            ],
        }

    links = ""
    if prev_issue:
        links += f'<link rel="prev" href="{esc(issue_url(prev_issue))}">'
    if next_issue:
        links += f'<link rel="next" href="{esc(issue_url(next_issue))}">'

    return f"""<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="author" content="{esc(TITLE)}">
<meta name="robots" content="index, follow, max-image-preview:large">
<link rel="canonical" href="{esc(canonical)}">
{links}
<meta name="theme-color" content="#0e1621">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="manifest" href="site.webmanifest">
<meta property="og:type" content="{'website' if is_index else 'article'}">
<meta property="og:site_name" content="{esc(TITLE)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{esc(canonical)}">
<meta property="og:image" content="{esc(image)}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="ru_RU">
<meta property="article:published_time" content="{esc(published)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{esc(image)}">
<link rel="alternate" type="application/rss+xml" title="{esc(TITLE)}" href="{url_for('feed.xml')}">
<link rel="stylesheet" href="assets/style.css?v=3">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>"""


def render_items(issue):
    parts = []
    for item in issue.get("items", []):
        url = item.get("url")
        title = esc(item.get("title"))
        heading = f'<a href="{esc(url)}" rel="nofollow noopener" target="_blank">{title}</a>' if url else title
        block = ['<article class="card">', f"<h2>{heading}</h2>"]
        if item.get("summary"):
            block.append(f"<p>{esc(item['summary'])}</p>")
        if item.get("source"):
            block.append(f'<p class="src">Источник: {esc(item["source"])}</p>')
        block.append("</article>")
        parts.append("".join(block))
    return "\n".join(parts)


def render_holidays(issue):
    items = issue.get("holidays") or []
    if not items:
        return ""
    return ('<aside class="holy"><b>🎉 Сегодня:</b> '
            + esc(" · ".join(items)) + "</aside>")


def archive_block(issues, current_date):
    rows = []
    for issue in issues[:30]:
        if issue["date"][:10] == current_date[:10]:
            continue
        rows.append(f'<li><a href="{issue_url(issue)}"><span class="d">{esc(pretty_date(issue["date"]))}'
                    f'</span><span>{news_word(len(issue.get("items", [])))}</span></a></li>')
    if not rows:
        return ""
    return ('<nav class="archive" aria-label="Архив выпусков"><h2>Архив</h2><ul>'
            + "".join(rows) + "</ul></nav>")


def page(issue, all_issues, is_index=False, prev_issue=None, next_issue=None):
    day = datetime.fromisoformat(issue["date"])
    meta = f'<time datetime="{issue["date"]}">{esc(pretty_date(issue["date"]))}</time>'
    weather = issue.get("weather")
    if weather:
        meta += f" · Гродно, {weather['temp']:+d}°, {esc(weather['desc'])}"
    meta += f" · {news_word(len(issue.get('items', [])))}"

    h1 = TITLE if is_index else f"Выпуск за {esc(pretty_date(issue['date']))}"
    channel_btn = (f'<a class="cta" href="{esc(CHANNEL)}" rel="noopener">Читать в Telegram</a>'
                   if CHANNEL else "")
    pager = ""
    if prev_issue or next_issue:
        left = (f'<a href="{issue_url(prev_issue)}">← {esc(pretty_date(prev_issue["date"]))}</a>'
                if prev_issue else "<span></span>")
        right = (f'<a href="{issue_url(next_issue)}">{esc(pretty_date(next_issue["date"]))} →</a>'
                 if next_issue else "<span></span>")
        pager = f'<nav class="pager" aria-label="Соседние выпуски">{left}{right}</nav>'

    archive = archive_block(all_issues, issue["date"]) if is_index else ""

    return f"""{head(issue, is_index, prev_issue, next_issue)}
<body>
<a class="skip" href="#main">К содержанию</a>
<header class="site-head"><div class="inner">
  <a class="brand" href="{url_for()}"><img src="assets/favicon.svg" alt="">{esc(TITLE)} <span>· Беларусь и Гродно</span></a>
  <nav class="top" aria-label="Навигация">
    <a href="{url_for()}">Главная</a>
    {f'<a href="{esc(CHANNEL)}" rel="noopener">Telegram</a>' if CHANNEL else ''}
    <a href="{url_for('feed.xml')}">RSS</a>
  </nav>
</div></header>
<main class="wrap" id="main">
  <section class="hero">
    <h1>{h1}</h1>
    <p class="meta">{meta}</p>
    <p class="lead">{esc(issue.get('intro'))}</p>
  </section>
  <section class="items" aria-label="Новости выпуска">
    {render_items(issue)}
  </section>
  {render_holidays(issue)}
  <div class="cta-row">{channel_btn}<a class="cta ghost" href="{url_for('feed.xml')}">Подписаться на RSS</a></div>
  {pager}
  {archive}
</main>
<footer class="wrap">
  <span>{esc(TITLE)} — ежедневный велодайджест Беларуси и Гродно. Обновляется автоматически.</span>
  <span><a href="{url_for()}">Главная</a> · <a href="{url_for('feed.xml')}">RSS</a></span>
</footer>
</body>
</html>
"""


def not_found(issues):
    issue = issues[0] if issues else None
    title = f"Страница не найдена — {TITLE}"
    return f"""<!doctype html>
<html lang="ru"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title><meta name="robots" content="noindex">
<link rel="stylesheet" href="assets/style.css?v=3">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
</head><body>
<main class="wrap" style="padding-top:80px">
  <h1>404 — страница не найдена</h1>
  <p class="meta">Возможно, выпуск ещё не вышел или ссылка устарела.</p>
  <div class="cta-row"><a class="cta" href="{url_for()}">На главную</a></div>
</main></body></html>"""


def feed(issues):
    entries = []
    for issue in issues[:20]:
        link = issue_url(issue)
        dt = datetime.fromisoformat(issue["date"])
        entries.append(
            "<item>"
            f"<title>{escape(f'{TITLE} — {pretty_date(issue['date'])}')}</title>"
            f"<link>{escape(link)}</link>"
            f'<guid isPermaLink="true">{escape(link)}</guid>'
            f"<pubDate>{dt.strftime('%a, %d %b %Y %H:%M:%S %z')}</pubDate>"
            f"<description>{escape(description(issue))}</description>"
            "</item>"
        )
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel>'
            f"<title>{escape(TITLE)}</title><link>{escape(url_for())}</link>"
            f"<description>{escape(TITLE)} — велодайджест Беларуси и Гродно</description>"
            "<language>ru</language>" + "".join(entries) + "</channel></rss>")


def sitemap(issues):
    urls = [f"<url><loc>{escape(url_for())}</loc></url>"]
    for issue in issues:
        urls.append(f"<url><loc>{escape(issue_url(issue))}</loc>"
                    f"<lastmod>{issue['date'][:10]}</lastmod></url>")
    return ('<?xml version="1.0" encoding="UTF-8"?>'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
            + "".join(urls) + "</urlset>")


def main():
    issues = []
    if ISSUES_DIR.exists():
        for path in sorted(ISSUES_DIR.glob("*.json"), reverse=True):
            try:
                issues.append(json.loads(path.read_text("utf-8")))
            except Exception as exc:  # noqa: BLE001
                print(f"[site] пропуск {path.name}: {exc}")
    if not issues:
        print("[site] нет выпусков — сайт не собираем")
        return 1

    SITE_DIR.mkdir(exist_ok=True)
    (SITE_DIR / "assets").mkdir(exist_ok=True)
    (SITE_DIR / "assets" / "style.css").write_text(CSS.strip() + "\n", "utf-8")
    for name in ("og.png", "favicon.svg"):
        if (STATIC_DIR / name).exists():
            shutil.copy(STATIC_DIR / name, SITE_DIR / "assets" / name)

    for index, issue in enumerate(issues):
        prev_issue = issues[index + 1] if index + 1 < len(issues) else None
        next_issue = issues[index - 1] if index > 0 else None
        dated = page(issue, issues, is_index=False,
                     prev_issue=prev_issue, next_issue=next_issue)
        (SITE_DIR / f"{issue['date'][:10]}.html").write_text(dated, "utf-8")
        if index == 0:
            (SITE_DIR / "index.html").write_text(
                page(issue, issues, is_index=True,
                     prev_issue=prev_issue, next_issue=next_issue), "utf-8")

    (SITE_DIR / "404.html").write_text(not_found(issues), "utf-8")
    (SITE_DIR / "feed.xml").write_text(feed(issues), "utf-8")
    (SITE_DIR / "sitemap.xml").write_text(sitemap(issues), "utf-8")
    (SITE_DIR / "robots.txt").write_text(
        "User-agent: *\nAllow: /\n" + (f"Sitemap: {url_for('sitemap.xml')}\n" if BASE else ""),
        "utf-8")
    (SITE_DIR / "site.webmanifest").write_text(json.dumps({
        "name": TITLE, "short_name": TITLE, "start_url": "/",
        "display": "standalone", "background_color": "#0e1621", "theme_color": "#0e1621",
        "icons": [{"src": url_for("assets/favicon.svg"), "sizes": "any", "type": "image/svg+xml"}],
    }, ensure_ascii=False), "utf-8")
    print(f"[site] собрано {len(issues)} выпусков → {SITE_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
