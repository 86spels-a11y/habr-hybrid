#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""patch_fts5_only.py — убирает vector_backend/embed_fn, оставляет FTS5-only."""
import re, shutil, py_compile
from datetime import datetime

SRC = "habr_hybrid.py"
BAK = f"habr_hybrid.py.bak.{datetime.now().strftime('%Y%m%d_%H%M')}"
s = open(SRC, encoding="utf-8").read()
shutil.copy(SRC, BAK)
print("Бэкап:", BAK)

# 1. db без vector_backend
s = s.replace('db = SQFox(DB_PATH, vector_backend="flat")', 'db = SQFox(DB_PATH)', 1)
# 2. ensure_schema без vec_dimension
s = s.replace('db.ensure_schema(target=SchemaState.SEARCHABLE, vec_dimension=768)',
              'db.ensure_schema(target=SchemaState.SEARCHABLE)', 1)
# 3. ingest без embed_fn
s = re.sub(r'db\.ingest\(\s*(f"# \{article\.title\}.*?),\s*embed_fn=embed,\s*wait=True,\s*\)',
           r'db.ingest(\1)', s, count=1, flags=re.DOTALL)
# 4. убрать embed() вызовы? оставить функцию — не мешает

open(SRC, "w", encoding="utf-8").write(s)
try:
    py_compile.compile(SRC, doraise=True)
    print("FTS5-only патч применён, синтаксис OK")
except py_compile.PyCompileError as e:
    shutil.copy(BAK, SRC)
    print("Ошибка — откат:", e)
