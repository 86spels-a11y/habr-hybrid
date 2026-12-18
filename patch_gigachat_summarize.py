#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""patch_gigachat_summarize.py — summarize() через GigaChat API."""
import re, shutil, py_compile
from datetime import datetime

SRC = "habr_hybrid.py"
BAK = f"habr_hybrid.py.bak.{datetime.now().strftime('%Y%m%d_%H%M')}"
s = open(SRC, encoding="utf-8").read()
shutil.copy(SRC, BAK)
print("Бэкап:", BAK)

# ключ из gigachat_test.py
m_key = re.search(r'AUTH_KEY\s*=\s*"([^"]+)"', open("gigachat_test.py", encoding="utf-8").read())
if not m_key:
    raise SystemExit("AUTH_KEY не найден в gigachat_test.py")
AUTH_KEY = m_key.group(1).strip()

new_summarize = f'''def summarize(text: str) -> str:
    """Суммаризация через GigaChat API (модель GigaChat-2)."""
    import requests, uuid, time
    AUTH_KEY = "{AUTH_KEY}"
    SCOPE = "GIGACHAT_API_PERS"
    MODEL = "GigaChat-2"   # или GigaChat-2-Pro / GigaChat-3-Pro

    if not hasattr(summarize, "_token") or time.time() > getattr(summarize, "_exp", 0):
        r = requests.post(
            "https://ngw.devices.sberbank.ru:9443/api/v2/oauth",
            headers={{
                "Content-Type": "application/x-www-form-urlencoded",
                "Accept": "application/json",
                "RqUID": str(uuid.uuid4()),
                "Authorization": f"Basic {{AUTH_KEY}}",
            }},
            data={{"scope": SCOPE}},
            timeout=30,
        )
        r.raise_for_status()
        summarize._token = r.json()["access_token"]
        summarize._exp = time.time() + 1500

    r = requests.post(
        "https://api.giga.chat/v1/chat/completions",
        headers={{"Authorization": f"Bearer {{summarize._token}}", "Content-Type": "application/json"}},
        json={{
            "model": MODEL,
            "messages": [
                {{"role": "system", "content": "Ты — технический аналитик. Сделай краткое резюме статьи на русском (3-5 предложений). Выдели главную мысль."}},
                {{"role": "user", "content": (text or "")[:4000]}},
            ],
        }},
        timeout=60,
    )
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"].strip()
'''

pattern = re.compile(r"^def summarize\b.*?(?=^def |\Z)", re.MULTILINE | re.DOTALL)
m = pattern.search(s)
if not m:
    print("def summarize не найден")
else:
    s2 = s[:m.start()] + new_summarize + "\n" + s[m.end():]
    open(SRC, "w", encoding="utf-8").write(s2)
    try:
        py_compile.compile(SRC, doraise=True)
        print("summarize() → GigaChat, синтаксис OK")
    except py_compile.PyCompileError as e:
        shutil.copy(BAK, SRC)
        print("Ошибка — откат:", e)
