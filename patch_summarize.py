#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Заменяет тело summarize() на extractive (без LLM). Ищет def summarize и до следующей def/конца."""
import re, shutil, py_compile
from datetime import datetime

SRC = "habr_hybrid.py"
BAK = f"habr_hybrid.py.bak.{datetime.now().strftime('%Y%m%d_%H%M')}"
s = open(SRC, encoding="utf-8").read()
shutil.copy(SRC, BAK)
print("Бэкап:", BAK)

new_func = '''def summarize(text: str) -> str:
    """Extractive summary: первые 3 предложения (без LLM, быстро)."""
    import re
    sents = re.split(r"(?<=[.!?])\\s+", (text or "").strip())
    out = " ".join(sents[:3]).strip()
    return out[:600] if out else (text or "")[:600]
'''

# Найти def summarize(...): и заменить до следующей def на верхнем уровне или до конца
pattern = re.compile(r"^def summarize\b.*?(?=^def |\Z)", re.MULTILINE | re.DOTALL)
m = pattern.search(s)
if not m:
    print("def summarize не найден")
else:
    s2 = s[:m.start()] + new_func + "\n" + s[m.end():]
    open(SRC, "w", encoding="utf-8").write(s2)
    try:
        py_compile.compile(SRC, doraise=True)
        print("summarize() заменён на extractive, синтаксис OK")
    except py_compile.PyCompileError as e:
        shutil.copy(BAK, SRC)
        print("Ошибка синтаксиса — откат:", e)
