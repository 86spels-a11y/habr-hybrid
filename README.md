# habr-hybrid

Автономный пайплайн: RSS Habr → habraloader → GigaChat summary → sqfox (FTS5) → рейтинг полезности → поиск с фильтром.

## Компоненты
- `habr_hybrid.py` — сбор, GigaChat-суммаризация, FTS5, `published_at`
- `habr_search.py` — поиск + `--min-score` + сортировка по полезности
- `rank_articles.py` — рейтинг (8 осей, веса = 1.0, score 0–100)
- `gigachat_test.py` — проверка ключа

## Установка
```bash
pip install habraloader sqfox feedparser requests python-dotenv
Настройка

.env (не коммитить):

```
GIGACHAT_AUTH_KEY=<Authorization Key из Sber AI>
GIGACHAT_SCOPE=GIGACHAT_API_PERS
```

Запуск

```bash
python3 habr_hybrid.py
python3 habr_search.py "запрос" --min-score 50
python3 rank_articles.py
```

Рейтинг

8 осей: практика 0.25, применимость 0.20, глубина 0.15, достоверность 0.15, новизна 0.10, ясность 0.10, актуальность 0.05, вовлечённость 0.00. Score = sum(ось×вес)×100.

Cron

```
0 * * * * cd ~/habr-hybrid && python3 habr_hybrid.py >> cron.log 2>&1
```

Лицензия

MIT
