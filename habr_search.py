#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""habr_search.py — поиск по базе с опциональной фильтрацией по полезности."""
import sys, json
from datetime import datetime, timezone
from sqfox import SQFox
from rank_articles import score_article

DB_PATH = "habr_knowledge.db"

def parse_args(argv):
    q, min_score = [], 0.0
    i = 0
    while i < len(argv):
        if argv[i] == "--min-score" and i + 1 < len(argv):
            min_score = float(argv[i+1]); i += 2
        else:
            q.append(argv[i]); i += 1
    return " ".join(q) or "архитектура RAG", min_score

def parse_doc(text):
    parts = (text or "").split("\n\n---\n\n", 1)
    header = parts[0] if parts else (text or "")
    body = parts[1] if len(parts) > 1 else ""
    title = header.split("\n", 1)[0].lstrip("# ").strip()
    summary = header.split("\n", 1)[1].strip() if "\n" in header else ""
    return {"title": title, "summary": summary, "content": body, "published_at": None}

def main():
    query, min_score = parse_args(sys.argv[1:])
    db = SQFox(DB_PATH)
    db.start()
    res = db.search(query, limit=20)
    db.stop()

    now = datetime.now(tz=timezone.utc)
    scored = []
    for r in res:
        doc = parse_doc(getattr(r, "text", "") or "")
        s, _ = score_article(doc, now)
        scored.append((s, r))

    scored.sort(key=lambda x: -x[0])
    if min_score > 0:
        scored = [(s, r) for s, r in scored if s >= min_score]

    print(f"Поиск: {query}" + (f"  (min-score={min_score})" if min_score else ""))
    print(f"Найдено: {len(scored)}\n")
    for i, (s, r) in enumerate(scored, 1):
        txt = (getattr(r, "text", "") or "").replace("\n", " ")[:200]
        print(f"{i}. [{s:5.1f}] {txt}...\n")

if __name__ == "__main__":
    main()
