#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""patch_published_at.py — сохраняет published_at в content (комментарий)."""
import shutil, py_compile
from datetime import datetime

SRC = "habr_hybrid.py"
BAK = f"habr_hybrid.py.bak.{datetime.now().strftime('%Y%m%d_%H%M')}"
s = open(SRC, encoding="utf-8").read()
shutil.copy(SRC, BAK)
print("Бэкап:", BAK)

old = '                db.ingest(f"# {article.title}\\n\\n{summary}\\n\\n---\\n\\n{text}")'
new = '''                pub = getattr(article, "published_at", None)
                pub_str = str(pub) if pub else ""
                db.ingest(f"# {article.title}\\n\\n{summary}\\n\\n---\\n\\n{text}\\n\\n<!-- published_at: {pub_str} -->")'''

if old in s:
    s = s.replace(old, new, 1)
    open(SRC, "w", encoding="utf-8").write(s)
    try:
        py_compile.compile(SRC, doraise=True)
        print("published_at патч применён, синтаксис OK")
    except py_compile.PyCompileError as e:
        shutil.copy(BAK, SRC)
        print("Ошибка — откат:", e)
else:
    print("фрагмент не найден — покажите grep")
