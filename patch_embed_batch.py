#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""patch_embed_batch.py — embed() обрабатывает и строку, и список (batch)."""
import re, shutil, py_compile
from datetime import datetime

SRC = "habr_hybrid.py"
BAK = f"habr_hybrid.py.bak.{datetime.now().strftime('%Y%m%d_%H%M')}"
s = open(SRC, encoding="utf-8").read()
shutil.copy(SRC, BAK)
print("Бэкап:", BAK)

new_embed = '''def embed(text):
    """Эмбеддинг через Ollama. Принимает строку или список строк (batch)."""
    def _one(t):
        r = requests.post(
            "http://localhost:11434/api/embeddings",
            json={"model": EMBED_MODEL, "prompt": (t or "")[:8000]},
            timeout=120,
        )
        r.raise_for_status()
        return r.json()["embedding"]
    if isinstance(text, (list, tuple)):
        return [_one(t) for t in text]
    return _one(text)
'''

pattern = re.compile(r"^def embed\b.*?(?=^def |\Z)", re.MULTILINE | re.DOTALL)
m = pattern.search(s)
if not m:
    print("def embed не найден")
else:
    s2 = s[:m.start()] + new_embed + "\n" + s[m.end():]
    open(SRC, "w", encoding="utf-8").write(s2)
    try:
        py_compile.compile(SRC, doraise=True)
        print("embed() пропатчен на batch, синтаксис OK")
    except py_compile.PyCompileError as e:
        shutil.copy(BAK, SRC)
        print("Ошибка — откат:", e)
