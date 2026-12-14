# Лабораторна робота №2. Аналіз програмної системи як інженерного продукту

- **Дисципліна:** Основи програмної інженерії
- **Студент:** Баранов Максим Васильович, група ПЗ-26-1д
- **Об'єкт аналізу:** `psf/requests` (`https://github.com/psf/requests.git`)

## Склад папки

- `analysis.py` — скрипт аналізу R1–R5 та генерації 4 графіків (`charts/*.png`)
- `repo_metrics.py` — скрипт збору метрик (`commits.csv`, `tags.csv`, `ownership.csv`, `evidence.csv`)
- `commits.csv`, `tags.csv`, `ownership.csv`, `evidence.csv` — зібрані метрики репозиторію
- `passport.md` — паспорт об'єкта та середовища
- `sample30.md` — ручна перевірка 30 не-merge комітів
- `draft.md`, `prompts.md`, `review.md`, `declaration.md` — чернетка, промпти, аналітичний огляд та декларація використання ШІ
- `charts/` — 4 підписані графіки (`01_release_size.png` .. `04_categories_by_period.png`)

## Запуск

```bash
python analysis.py
```

*(Локальна папка `repo/` не комітиться на GitHub — додайте `repo/` у `.gitignore`.)*
