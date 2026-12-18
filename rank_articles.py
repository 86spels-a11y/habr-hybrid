#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""rank_articles.py — оценка полезности статей по осям + весам."""
import sqlite3, re, json
from datetime import datetime, timezone

DB = "habr_knowledge.db"

WEIGHTS = {
    "практика":      0.25,
    "применимость":  0.20,
    "глубина":       0.15,
    "достоверность": 0.15,
    "новизна":       0.10,
    "ясность":       0.10,
    "актуальность":  0.05,
    "вовлечённость": 0.00,
}

def days_ago(doc, now):
    pa = doc.get("published_at")
    if not pa:
        return 999
    try:
        if isinstance(pa, (int, float)):
            dt = datetime.fromtimestamp(pa, tz=timezone.utc)
        else:
            dt = datetime.fromisoformat(str(pa).replace("Z", "+00:00"))
        return max(0.0, (now - dt).days)
    except Exception:
        return 999

def score_article(doc, now):
    text = doc.get("content") or ""
    title = doc.get("title") or ""
    summary = doc.get("summary") or ""
    full = f"{title}\n{summary}\n{text}"
    low = full.lower()

    scores = {}
    scores["практика"] = min(1.0,
        0.4 * (text.count("```") > 0) +
        0.3 * any(k in low for k in ["шаг", "инструкц", "настрой", "как "]) +
        0.3 * min(text.count("```") / 5, 1.0)
    )
    scores["применимость"] = min(1.0,
        0.5 * (text.count("```") > 0) +
        0.5 * any(k in low for k in ["конфиг", "чек-лист", "пример", "код"])
    )
    scores["глубина"] = min(1.0, len(text) / 8000)
    scores["достоверность"] = min(1.0,
        0.5 * (full.count("http") > 0) +
        0.5 * (len(re.findall(r"\d+", full)) > 10)
    )
    scores["новизна"] = min(1.0,
        0.5 * any(k in low for k in ["новый", "релиз", "исследован", "представ"]) +
        0.5 * (days_ago(doc, now) < 7)
    )
    scores["ясность"] = min(1.0,
        0.5 * (text.count("\n##") > 0) +
        0.5 * (text.count("\n- ") > 3)
    )
    scores["актуальность"] = max(0.0, 1.0 - days_ago(doc, now) / 30)
    scores["вовлечённость"] = 0.0

    total = sum(scores[k] * WEIGHTS[k] for k in WEIGHTS)
    return round(total * 100, 2), scores

def main():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    rows = conn.execute("SELECT id, content FROM documents").fetchall()
    now = datetime.now(tz=timezone.utc)

    ranked = []
    for r in rows:
        content = r["content"] or ""
        parts = content.split("\n\n---\n\n", 1)
        header = parts[0] if parts else content
        body = parts[1] if len(parts) > 1 else ""
        title = header.split("\n", 1)[0].lstrip("# ").strip()
        summary = header.split("\n", 1)[1].strip() if "\n" in header else ""
        m_pub = re.search(r"<!-- published_at: ([^>]+) -->", content)
        pub_str = m_pub.group(1).strip() if m_pub else None
        body = body.split("<!-- published_at:")[0].rstrip()
        doc = {"title": title, "summary": summary, "content": body, "published_at": pub_str}
        score, axes = score_article(doc, now)
        ranked.append((score, r["id"], title, axes))

    ranked.sort(key=lambda x: (-x[0], x[1]))
    print(f"Всего статей: {len(ranked)}\n")
    print("ТОП-20 по полезности:\n")
    for i, (score, doc_id, title, axes) in enumerate(ranked[:20], 1):
        print(f"{i:2}. [{score:5.1f}] {title[:80]}")
        print(f"     оси: " + ", ".join(f"{k}={v:.2f}" for k, v in axes.items() if v > 0))
        print()

    high = sum(1 for s, *_ in ranked if s >= 60)
    mid = sum(1 for s, *_ in ranked if 40 <= s < 60)
    low = sum(1 for s, *_ in ranked if s < 40)
    print(f"Порог: >=60 — {high}, 40–60 — {mid}, <40 — {low}")

    with open("ranked_articles.json", "w", encoding="utf-8") as f:
        json.dump([{"score": s, "id": i, "title": t, "axes": a} for s, i, t, a in ranked], f, ensure_ascii=False, indent=2)
    print("→ ranked_articles.json")

if __name__ == "__main__":
    main()
