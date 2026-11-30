#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Добавляет «необычные праздники» с calend.ru в holidays.json (в начало дня)."""
import html
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
URL = "https://www.calend.ru/holidays/unusual/"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/122 Safari/537.36"
MONTHS = ["января", "февраля", "марта", "апреля", "мая", "июня", "июля",
          "августа", "сентября", "октября", "ноября", "декабря"]

RELIGION = ["рождеств", "пасх", "крещен", "богоявлен", "троиц", "рамадан", "ураз",
            "курбан", "ханук", "песах", "пурим", "шаббат", "шабат", "суккот",
            "пост", "велик", "успен", "благовещ", "вербн", "христиан", "ислам",
            "иудаизм", "буддизм", "индуизм", "зороастр", "языч", "обряд", "свящ",
            "свят", "богородиц", "никола", "георги", "пророк", "апостол",
            "мученик", "церков", "патриарх", "религи", "икон", "храм", "молитв",
            "экадаши", "понгал", "туциндан", "зерван"]
POLITIC = ["президент", "парламент", "депутат", "правительств", "революц",
           "независим", "конституц", "флаг", "герб", "гимн", "арми", "военн",
           "побед", "исполком", "госкомитет", "ведомств", "государствен",
           "выбор", "министр", "мэри", "администрац"]
NEGATIVE = ["войн", "смерт", "погиб", "трагед", "катастроф", "авари", "пожар",
            "террор", "борьб", "памят", "траур", "жертв", "холокост"]
COUNTRIES = ["росси", "сша", "америк", "беларус", "украин", "казахстан", "япон",
             "кита", "инди", "австрали", "герман", "франци", "итали", "испани",
             "бразили", "мексик", "турци", "египт", "греци", "польш", "литв",
             "латви", "эстони", "армени", "грузи", "азербайджан", "узбекистан",
             "молдов", "румыни", "болгари", "серби", "хорвати", "венгри",
             "финлянди", "швеци", "норвеги", "дани", "нидерланд", "бельги",
             "швейцари", "австри", "португали", "ирланди", "англи", "канад",
             "аргентин", "таиланд", "вьетнам", "коре", "монголи", "непал",
             "иран", "ирак", "израил", "эмират", "марокко", "тунис", "кени"]
PLACE = re.compile(r"\b(в|во)\s+[А-ЯЁ]")


def blocked(name):
    low = name.lower()
    if any(w in low for w in RELIGION + POLITIC + NEGATIVE + COUNTRIES):
        return True
    if PLACE.search(name):
        return True
    return "день рождения" in low


def main():
    req = urllib.request.Request(URL, headers={"User-Agent": UA})
    page = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")

    pairs = []
    for block in re.split(r'<li class="full">', page)[1:]:
        date = re.search(r"/day/\d{4}-(\d{1,2})-(\d{1,2})/", block)
        title = re.search(r'class="title"><a[^>]*>([^<]+)</a>', block)
        if date and title:
            pairs.append((f"{int(date.group(1)):02d}-{int(date.group(2)):02d}",
                          html.unescape(title.group(1)).strip()))

    data = json.loads((ROOT / "holidays.json").read_text("utf-8"))
    added = skipped = 0
    for key, name in pairs:
        if key not in data or blocked(name):
            skipped += 1
            continue
        items = data[key]
        items[:] = [x for x in items if x != name]
        items.insert(0, name)
        added += 1

    (ROOT / "holidays.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=1), "utf-8")
    total = sum(len(v) for k, v in data.items() if not k.startswith("_"))
    print(f"[unusual] добавлено {added}, пропущено {skipped}, всего {total}")


if __name__ == "__main__":
    sys.exit(main())
