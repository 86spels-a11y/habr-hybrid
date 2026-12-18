#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""patch_rank_pub.py — rank_articles.py парсит published_at из content."""
import re, shutil, py_compile
from datetime import datetime

SRC = "rank_articles.py"
BAK = f"rank_articles.py.bak.{datetime.now().strftime('%Y%m%d_%H%M')}"
s = open(SRC, encoding="utf-8").read()
shutil.copy(SRC, BAK)
print("Бэкап:", BAK)

# 1. в parse_doc — вытащить published_at
old1 = '''        doc = {"title": title, "summary": summary, "content": body, "published_at": None}'''
new1 = '''        m_pub = re.search(r"<!-- published_at: ([^>]+) -->", content)
        pub_str = m_pub.group(1).strip() if m_pub else None
        body = body.split("<!-- published_at:")[0].rstrip()
        doc = {"title": title, "summary": summary, "content": body, "published_at": pub_str}'''

if old1 in s:
    s = s.replace(old1, new1, 1)
    print("+ parse_doc published_at")
else:
    print("! parse_doc не найден")

open(SRC, "w", encoding="utf-8").write(s)
try:
    py_compile.compile(SRC, doraise=True)
    print("rank_articles.py пропатчен, синтаксис OK")
except py_compile.PyCompileError as e:
    shutil.copy(BAK, SRC)
    print("Ошибка — откат:", e)
