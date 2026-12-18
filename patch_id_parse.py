#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""patch_id_parse.py — исправляет парсинг article_id из link (отрезает ?utm_...)."""
import shutil, py_compile
from datetime import datetime

SRC = "habr_hybrid.py"
BAK = f"habr_hybrid.py.bak.{datetime.now().strftime('%Y%m%d_%H%M')}"

with open(SRC, encoding="utf-8") as f:
    src = f.read()

shutil.copy(SRC, BAK)
print(f"Бэкап: {BAK}")

old = '''            link = entry.link
            try:
                article_id = int(link.rstrip("/").split("/")[-1])
            except (ValueError, IndexError):
                continue'''

new = '''            link = entry.link.split("?")[0].rstrip("/")
            try:
                article_id = int(link.split("/")[-1])
            except (ValueError, IndexError):
                continue'''

if old in src:
    src = src.replace(old, new, 1)
    with open(SRC, "w", encoding="utf-8") as f:
        f.write(src)
    try:
        py_compile.compile(SRC, doraise=True)
        print("Патч применён, синтаксис OK")
    except py_compile.PyCompileError as e:
        shutil.copy(BAK, SRC)
        print(f"Ошибка синтаксиса — откат: {e}")
else:
    print("Фрагмент не найден — возможно, уже пропатчен или отличается отступ")
