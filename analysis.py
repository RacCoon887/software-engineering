from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

BASE = Path(".")
CHARTS = BASE / "charts"
CHARTS.mkdir(exist_ok=True)

plt.rcParams["figure.figsize"] = (10, 5)
plt.rcParams["axes.grid"] = True
plt.rcParams["grid.alpha"] = 0.3

commits = pd.read_csv(BASE / "commits.csv")
tags = pd.read_csv(BASE / "tags.csv")
ownership = pd.read_csv(BASE / "ownership.csv")

# 1. Розмір релізів / файлів за тегами
tag_file_col = next((c for c in ["files_count", "files", "tree_files", "n_files"] if c in tags.columns), None)
tag_label_col = next((c for c in ["tag", "name", "version", "date"] if c in tags.columns), None)
if tag_file_col:
    df_t = tags.dropna(subset=[tag_file_col]).copy()
    x = range(len(df_t))
    plt.figure()
    plt.plot(x, df_t[tag_file_col], marker="o", markersize=3)
    plt.title("Кількість файлів у дереві за тегами (psf/requests)")
    plt.xlabel("Індекс тегу (хронологічно)")
    plt.ylabel("Кількість файлів")
    if tag_label_col and len(df_t) <= 30:
        plt.xticks(x, df_t[tag_label_col], rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(CHARTS / "01_release_size.png", dpi=150)
    plt.close()

# 2. Коміти по роках: люди vs боти
dt = pd.to_datetime(commits["date"], errors="coerce", utc=True)
commits["year"] = dt.dt.year
c_year = commits.dropna(subset=["year"]).copy()
c_year["year"] = c_year["year"].astype(int)

if "bot" in c_year.columns:
    piv = c_year.groupby(["year", "bot"]).size().unstack(fill_value=0)
    humans = piv.get(0, pd.Series(0, index=piv.index))
    bots = piv.get(1, pd.Series(0, index=piv.index))
    w = 0.4
    plt.figure()
    plt.bar(piv.index - w/2, humans, width=w, label="Люди (bot=0)")
    plt.bar(piv.index + w/2, bots, width=w, label="Боти (bot=1)")
    plt.title("Кількість комітів psf/requests за роками")
    plt.xlabel("Рік")
    plt.ylabel("Кількість комітів")
    plt.legend()
    plt.xticks(piv.index, rotation=45)
    plt.tight_layout()
    plt.savefig(CHARTS / "02_commits_per_year.png", dpi=150)
    plt.close()

# 3. Частка merge-комітів по роках
if "merge" in c_year.columns:
    m_share = c_year.groupby("year")["merge"].mean() * 100
    plt.figure()
    plt.plot(m_share.index, m_share.values, marker="o")
    plt.title("Частка merge-комітів по роках (%)")
    plt.xlabel("Рік")
    plt.ylabel("Частка merge, %")
    plt.xticks(m_share.index, rotation=45)
    plt.tight_layout()
    plt.savefig(CHARTS / "03_merge_share_per_year.png", dpi=150)
    plt.close()

# 4. Розподіл категорій (людські не-merge коміти)
if "category" in commits.columns:
    sub = commits.copy()
    if "merge" in sub.columns:
        sub = sub[sub["merge"] == 0]
    if "bot" in sub.columns:
        sub = sub[sub["bot"] == 0]
    cats = sub["category"].value_counts()
    plt.figure()
    cats.sort_values().plot(kind="barh")
    plt.title("Категорії комітів (людські, merge=0)")
    plt.xlabel("Кількість комітів")
    plt.ylabel("Категорія")
    plt.tight_layout()
    plt.savefig(CHARTS / "04_categories_by_period.png", dpi=150)
    plt.close()

print("Done. Generated charts:", [p.name for p in sorted(CHARTS.glob("*.png"))])
