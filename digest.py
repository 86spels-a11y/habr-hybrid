#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""digest.py — утренний дайджест: топ-10 статей + топ-5 правил."""
import json, sqlite3
from datetime import datetime
from pathlib import Path

ART = "ranked_articles.json"
RULES_DB = Path.home() / "business-rules" / "db" / "sto.db"
RULES_RANK = Path.home() / "business-rules" / "ranked_rules.json"
OUT_DIR = Path("digests")
OUT_DIR.mkdir(exist_ok=True)

def load_articles(n=10):
    if not Path(ART).exists():
        return []
    d = json.load(open(ART, encoding="utf-8"))
    d.sort(key=lambda x: -x["score"])
    return d[:n]

def load_rules(n=5):
    # если есть ranked_rules.json — берём топ
    if RULES_RANK.exists():
        d = json.load(open(RULES_RANK, encoding="utf-8"))
        d.sort(key=lambda x: -x["score"])
        return d[:n]
    # fallback: из БД
    if not RULES_DB.exists():
        return []
    conn = sqlite3.connect(RULES_DB)
    conn.row_factory = sqlite3.Row
    rows = conn.execute("SELECT id, title, category, text FROM rules LIMIT ?", (n,)).fetchall()
    return [{"id": r["id"], "title": r["title"], "category": r["category"], "score": 0} for r in rows]

def main():
    now = datetime.now()
    date = now.strftime("%Y-%m-%d")
    arts = load_articles(10)
    rules = load_rules(5)

    lines = []
    lines.append(f"# Дайджест {date}\n")
    lines.append(f"*Сформирован: {now.strftime('%H:%M')}*\n")

    lines.append("## 📰 Топ-10 статей по полезности\n")
    if not arts:
        lines.append("_Нет данных (ranked_articles.json не найден)_\n")
    else:
        for i, a in enumerate(arts, 1):
            lines.append(f"{i}. **[{a['score']:.1f}] {a['title']}**")
            if a.get("share"):
                top = sorted(a["share"].items(), key=lambda kv: -kv[1])[:3]
                sh = ", ".join(f"{k}={v*100:.0f}%" for k, v in top if v > 0)
                lines.append(f"   _вклад: {sh}_")
            lines.append("")

    lines.append("## 🧠 Топ-5 правил по полезности\n")
    if not rules:
        lines.append("_Нет данных (ranked_rules.json / sto.db не найдены)_\n")
    else:
        for i, r in enumerate(rules, 1):
            lines.append(f"{i}. **#{r['id']} [{r.get('score', 0):.1f}] {r['title']}** ({r.get('category', '—')})")
            lines.append("")

    lines.append("---")
    lines.append(f"_Всего статей: {len(arts)} | правил: {len(rules)}_")

    out = OUT_DIR / f"digest_{date}.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"→ {out}")

if __name__ == "__main__":
    main()
