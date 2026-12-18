#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""patch_embed_retry.py — embed() с retry при 500/таймауте."""
import re, shutil, py_compile
from datetime import datetime

SRC = "habr_hybrid.py"
BAK = f"habr_hybrid.py.bak.{datetime.now().strftime('%Y%m%d_%H%M')}"
s = open(SRC, encoding="utf-8").read()
shutil.copy(SRC, BAK)
print("Бэкап:", BAK)

new_embed = '''def embed(text):
    """Эмбеддинг через Ollama с retry (3 попытки)."""
    import time
    def _one(t):
        last_err = None
        for attempt in range(3):
            try:
                r = requests.post(
                    "http://localhost:11434/api/embeddings",
                    json={"model": EMBED_MODEL, "prompt": (t or "")[:8000]},
                    timeout=120,
                )
                if r.status_code >= 500:
                    last_err = f"HTTP {r.status_code}"
                    print(f"  embed {last_err}, retry {attempt+1}/3...")
                    time.sleep(3)
                    continue
                r.raise_for_status()
                return r.json()["embedding"]
            except Exception as e:
                last_err = e
                print(f"  embed err: {e}, retry {attempt+1}/3")
                time.sleep(3)
        raise RuntimeError(f"embed failed after 3 retries: {last_err}")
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
        print("embed() с retry, синтаксис OK")
    except py_compile.PyCompileError as e:
        shutil.copy(BAK, SRC)
        print("Ошибка — откат:", e)
