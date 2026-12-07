#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Обновляет blocked_sources.json из Республиканского списка (mininform.gov.by)."""
import json
import re
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGE = "https://mininform.gov.by/ru/respublikanskiy-spisok-ekstremistskikh-materialov-ru/"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/122 Safari/537.36"
OUT = ROOT / "blocked_sources.json"

TLD = (r"(?:by|ru|com|org|net|info|io|eu|tv|me|co|online|site|biz|pro|ua|pl|"
       r"lt|lv|kz|de|fm|cc|xyz|top|best|life|world|space|news|media|press|club|"
       r"shop|store|blog|link|click|app|dev|ai|tech|today|digital|host|partner|"
       r"report|review|page|website)")
DOMAIN = re.compile(r"(?<![a-z0-9-])((?:[a-z0-9][a-z0-9-]{1,62}\.)+" + TLD + r")\b", re.I)
PLATFORMS = {"vk.com", "facebook.com", "youtube.com", "twitter.com", "x.com",
             "instagram.com", "ok.ru", "t.me", "telegram.org", "wikipedia.org",
             "google.com", "yandex.ru", "cloudfront.net", "wordpress.com",
             "blogspot.com", "tiktok.com", "linkedin.com", "github.com",
             "medium.com", "mail.ru", "rambler.ru", "livejournal.com"}


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read()


def to_text(raw, suffix):
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as handle:
        handle.write(raw)
        path = handle.name
    try:
        if suffix == ".doc":
            return subprocess.check_output(["catdoc", path], timeout=180).decode("utf-8", "ignore")
        return subprocess.check_output(
            ["libreoffice", "--headless", "--convert-to", "txt:Text", "--outdir",
             str(Path(path).parent), path], timeout=300) and Path(path + ".txt").read_text(
                 "utf-8", "ignore")
    finally:
        Path(path).unlink(missing_ok=True)


def extract(text):
    domains, names = set(), set()
    for found in DOMAIN.finditer(text):
        value = re.sub(r"^(www|m|mobile|amp|web)\.", "", found.group(1).lower())
        if value in PLATFORMS:
            continue
        if found.end() < len(text) and text[found.end()] == "/":
            continue
        domains.add(value)
    for match in re.finditer(r"[Ии]нтернет-ресурс", text):
        segment = text[match.start():match.start() + 260].split(";")[0]
        for name in re.findall(r"[«\"]([^«»\"]{3,80})[»\"]", segment):
            name = " ".join(name.split())
            if re.match(r"^[А-ЯЁA-Zа-яёa-z][А-ЯЁA-Zа-яёa-z0-9 \-]{3,59}$", name):
                names.add(name)
    return sorted(domains), sorted(names)


def main():
    page = fetch(PAGE).decode("utf-8", "ignore")
    link = re.search(r'href="(/uploads/extrim/[^"]+\.(?:doc|docx))"', page)
    if not link:
        print("[blocked] ссылка на документ не найдена"); return 0
    url = "https://mininform.gov.by" + link.group(1)
    raw = fetch(url)
    suffix = Path(link.group(1)).suffix.lower()
    text = to_text(raw, suffix)
    domains, names = extract(text)
    if not domains and not names:
        print("[blocked] не удалось извлечь список — оставляю прежний"); return 0

    data = {"domains": domains, "names": names,
            "source": url, "updated": __import__("datetime").datetime.utcnow().date().isoformat()}
    old = {}
    try:
        old = json.loads(OUT.read_text("utf-8"))
    except Exception:  # noqa: BLE001
        pass
    changed = (old.get("domains") != sorted(set(old.get("domains", [])) | set(domains))
               or old.get("names") != sorted(set(old.get("names", [])) | set(names)))
    merged = {"domains": sorted(set(old.get("domains", [])) | set(domains)),
              "names": sorted(set(old.get("names", [])) | set(names)),
              "source": url, "updated": data["updated"]}
    OUT.write_text(json.dumps(merged, ensure_ascii=False, indent=1), "utf-8")
    print(f"[blocked] домены {len(merged['domains'])}, названия {len(merged['names'])}, "
          f"изменения: {'да' if changed else 'нет'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
