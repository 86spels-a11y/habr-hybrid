#!/usr/bin/env python3
"""Гибридный пайплайн: Habr → habraloader → Ollama → sqfox."""

from dotenv import load_dotenv
load_dotenv(override=True)
import feedparser
import requests
import json
import hashlib
from datetime import datetime
from pathlib import Path
from habraloader import HabrParser
from sqfox import SQFox, SchemaState

RSS_URLS = [
    "https://habr.com/ru/rss/best/weekly/?fl=ru&limit=100",
    "https://habr.com/ru/rss/best/monthly/?fl=ru&limit=100",
    "https://habr.com/ru/rss/hubs/artificial_intelligence/articles/?fl=ru&limit=100",
    "https://habr.com/ru/rss/all/?fl=ru&limit=100",  # fallback: все подряд
]
OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "qwen2.5:1.5b"
EMBED_MODEL = "nomic-embed-text"
DB_PATH = "habr_knowledge.db"
SEEN_FILE = "seen_ids.json"

def embed(text):
    """Эмбеддинг через Ollama с retry (3 попытки)."""
    import time
    def _one(t):
        last_err = None
        for attempt in range(3):
            try:
                r = requests.post(
                    "http://localhost:11434/api/embeddings",
                    json={"model": EMBED_MODEL, "prompt": (t or "")[:2000]},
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

def summarize(text: str) -> str:
    """Суммаризация через GigaChat API (модель GigaChat-2)."""
    import requests, uuid, time
    import os
    AUTH_KEY = os.getenv("GIGACHAT_AUTH_KEY", "")
    SCOPE = "GIGACHAT_API_PERS"
    MODEL = "GigaChat-2-Pro"   # или GigaChat-2-Pro / GigaChat-3-Pro

    if not hasattr(summarize, "_token") or time.time() > getattr(summarize, "_exp", 0):
        r = requests.post(
            "https://ngw.devices.sberbank.ru:9443/api/v2/oauth",
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "Accept": "application/json",
                "RqUID": str(uuid.uuid4()),
                "Authorization": f"Basic {AUTH_KEY}",
            },
            data={"scope": SCOPE},
            timeout=30,
        )
        r.raise_for_status()
        summarize._token = r.json()["access_token"]
        summarize._exp = time.time() + 1500

    r = requests.post(
        "https://api.giga.chat/v1/chat/completions",
        headers={"Authorization": f"Bearer {summarize._token}", "Content-Type": "application/json"},
        json={
            "model": MODEL, "temperature": 0.3,
            "messages": [
                {"role": "system", "content": "Ты — технический аналитик. Преврати статью в пошаговую инструкцию на русском. Формат: Шаг 1: <действие>; ...; Результат: <что получится>. Требования: 3–5 шагов, конкретные глаголы; назови имя файла/формат/инструмент, если есть; готовые промпты — в кавычках; без «статья рассказывает»; в конце — строка «Результат:». Не обрывай последний шаг."},
                {"role": "user", "content": (text or "")[:4000]},
            ],
        },
        timeout=60,
    )
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"].strip()

def load_seen() -> set:
    if Path(SEEN_FILE).exists():
        return set(json.loads(Path(SEEN_FILE).read_text()))
    return set()

def save_seen(seen: set):
    Path(SEEN_FILE).write_text(json.dumps(list(seen)))

def main():
    seen = load_seen()
    parser = HabrParser()
    new_count = 0
    db = SQFox(DB_PATH)
    db.start()
    db.ensure_schema(target=SchemaState.SEARCHABLE)
    try:
      for rss_url in RSS_URLS:
        print(f"\n📡 {rss_url}")
        feed = feedparser.parse(rss_url)
        for entry in feed.entries:
            link = entry.link.split("?")[0].rstrip("/")
            try:
                article_id = int(link.split("/")[-1])
            except (ValueError, IndexError):
                continue

            if article_id in seen:
                continue

            print(f"[{article_id}] {entry.title[:60]}...")
            try:
                article = parser.get_article(article_id)
                text = getattr(article, "content_text", "") or ""
                if len(text) < 200:
                    print("  слишком короткая, пропуск")
                    seen.add(article_id)
                    continue

                summary = summarize(text)
                pub = getattr(article, "published_at", None)
                pub_str = str(pub) if pub else ""
                db.ingest(f"# {article.title}\n\n{summary}\n\n---\n\n{text}\n\n<!-- published_at: {pub_str} -->")
                seen.add(article_id)
                new_count += 1
                print(f"  добавлено (резюме: {len(summary)} симв.)")
            except Exception as e:
                print(f"  ошибка: {e}")
                continue

    finally:
        db.stop()
    save_seen(seen)
    print(f"\nГотово. Новых статей: {new_count}")

if __name__ == "__main__":
    main()
