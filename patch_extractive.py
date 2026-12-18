#!/usr/bin/env python3
import shutil, py_compile
from datetime import datetime

SRC = "habr_hybrid.py"
BAK = f"habr_hybrid.py.bak.{datetime.now().strftime('%Y%m%d_%H%M')}"
s = open(SRC, encoding="utf-8").read()
shutil.copy(SRC, BAK)

old = '''def summarize(text: str) -> str:
    prompt = f"""Ты — технический аналитик. Сделай краткое резюме статьи на русском (3-5 предложений). Выдели главную мысль и ключевые выводы.

Статья:
{text[:2000]}

Резюме:"""
    resp = requests.post(
        OLLAMA_URL,
        json={"model": OLLAMA_MODEL, "prompt": prompt, "stream": False},
        timeout=300,
    )
    resp.raise_for_status()
    return resp.json()["response"].strip()'''

new = '''def summarize(text: str) -> str:
    """Extractive summary: первые 3 предложения (без LLM, быстро)."""
    import re
    sents = re.split(r"(?<=[.!?])\\s+", (text or "").strip())
    out = " ".join(sents[:3]).strip()
    return out[:600] if out else (text or "")[:600]'''

if old in s:
    s = s.replace(old, new, 1)
    open(SRC, "w", encoding="utf-8").write(s)
    try:
        py_compile.compile(SRC, doraise=True)
        print("Патч extractive применён, синтаксис OK")
    except py_compile.PyCompileError as e:
        shutil.copy(BAK, SRC)
        print("Ошибка — откат:", e)
else:
    print("Фрагмент не найден — проверьте summarize() вручную")
