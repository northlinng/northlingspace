#!/usr/bin/env python3
"""Раскладывает общие куски из partials/ по страницам.

Правишь файл в partials/, запускаешь из корня проекта:  python3 tools/build_common.py
В страницах куски лежат между <!-- common:имя --> и <!-- /common:имя -->, руками их там не меняют.
Страницы остаются обычным статическим HTML: на сервере ничего собирать не нужно.
"""
import html, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
BLOCK = re.compile(r"(<!-- common:(\w+) -->\n).*?(<!-- /common:\2 -->)", re.S)


def render(name, page):
    text = (ROOT / "partials" / f"{name}.html").read_text(encoding="utf-8").strip("\n")
    if name == "header":  # подсвечиваем текущую вкладку
        nav = re.search(r"<nav\b.*?</nav>", text, re.S)[0]
        text = text.replace(nav, nav.replace(f'href="{page}"', f'href="{page}" aria-current="page"'))
    return text + "\n"

SITE = json.loads((ROOT / "data" / "site.json").read_text(encoding="utf-8"))
TEXT = re.compile(r'(<(\w+)\b[^<>]*\bdata-site-content="(\w+)"[^<>]*>)([^<]*)(</\2>)')


def stamp(m):
    """Подставляет в страницу текущий текст из админки, чтобы он не подменялся на глазах."""
    value = SITE.get(m[3])
    return m[1] + (html.escape(value, quote=False) if isinstance(value, str) else m[4]) + m[5]


for path in sorted(ROOT.glob("*.html")):
    old = path.read_text(encoding="utf-8")
    new = BLOCK.sub(lambda m: m[1] + render(m[2], path.name) + m[3], old)
    new = TEXT.sub(stamp, new)
    if new != old:
        path.write_text(new, encoding="utf-8")
        print("обновлена", path.name)
