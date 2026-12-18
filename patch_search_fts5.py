#!/usr/bin/env python3
import re, shutil, py_compile
from datetime import datetime
SRC = "habr_search.py"
BAK = f"habr_search.py.bak.{datetime.now().strftime('%Y%m%d_%H%M')}"
s = open(SRC, encoding="utf-8").read()
shutil.copy(SRC, BAK)
# убрать embed_fn=embed из db.search(...)
s = re.sub(r"db\.search\(query,\s*embed_fn=embed,\s*limit=(\d+)\)", r"db.search(query, limit=\1)", s)
# также убрать vector_backend если есть
s = s.replace('SQFox(DB_PATH, vector_backend="flat")', 'SQFox(DB_PATH)')
open(SRC, "w", encoding="utf-8").write(s)
try:
    py_compile.compile(SRC, doraise=True)
    print("habr_search.py → FTS5-only, OK")
except py_compile.PyCompileError as e:
    shutil.copy(BAK, SRC)
    print("Ошибка — откат:", e)
