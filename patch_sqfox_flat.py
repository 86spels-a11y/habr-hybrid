#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""patch_sqfox_flat.py — SQFox с vector_backend='flat' + ensure_schema(SEARCHABLE, 768)."""
import re, shutil, py_compile
from datetime import datetime

SRC = "habr_hybrid.py"
BAK = f"habr_hybrid.py.bak.{datetime.now().strftime('%Y%m%d_%H%M')}"
s = open(SRC, encoding="utf-8").read()
shutil.copy(SRC, BAK)
print("Бэкап:", BAK)

# 1. импорт SchemaState
if "from sqfox import SQFox" in s and "SchemaState" not in s:
    s = s.replace("from sqfox import SQFox", "from sqfox import SQFox, SchemaState", 1)

# 2. создать db с vector_backend='flat' + ensure_schema
old_db = "    with SQFox(DB_PATH) as db:\n"
new_db = '''    db = SQFox(DB_PATH, vector_backend="flat")
    db.start()
    db.ensure_schema(target=SchemaState.SEARCHABLE, vec_dimension=768)
    try:
'''
if old_db in s:
    s = s.replace(old_db, new_db, 1)
    # закрыть try/stop в конце main — заменяем последний save_seen
    s = s.replace(
        "    save_seen(seen)\n    print(f\"\\nГотово. Новых статей: {new_count}\")",
        "    finally:\n        db.stop()\n    save_seen(seen)\n    print(f\"\\nГотово. Новых статей: {new_count}\")",
        1,
    )
else:
    print("! with SQFox(DB_PATH) as db: не найден — проверьте вручную")

open(SRC, "w", encoding="utf-8").write(s)
try:
    py_compile.compile(SRC, doraise=True)
    print("Патч применён, синтаксис OK")
except py_compile.PyCompileError as e:
    shutil.copy(BAK, SRC)
    print("Ошибка — откат:", e)
