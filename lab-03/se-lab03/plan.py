import csv
import math
import random
from collections import defaultdict

DEADLINE_DAYS = 40
BUDGET_LIMIT = 200_000
RATE_UAH = 400
TEAM_SIZE = 2.5  # PM (частково ~0.5) + 2 розробники

RISKS = [
    ("Нестабільна мережа або екран табло в коридорі", 0.30, 4),
    ("Затримка погодження правил черги з деканатом", 0.35, 5),
    ("Пікове навантаження в перший день семестру", 0.25, 4),
    ("Неготове середовище розгортання до фінального тижня", 0.20, 5),
    ("Хвороба одного з розробників на тиждень", 0.15, 5),
    ("Зміна вимог до статистики навантаження", 0.30, 2),
]

def load_tasks(path="estimates.csv"):
    rows = []
    with open(path, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rows.append(r)
    return rows

def main():
    rows = load_tasks()
    leaves = [r for r in rows if r["O"]]
    parents = {r["code"]: r for r in rows if not r["O"]}

    # 1. Перевірка правила 100 %
    children_sum = defaultdict(int)
    for r in leaves:
        children_sum[r["parent"]] += int(r["hours"])

    total_hours = sum(int(r["hours"]) for r in leaves)
    branch_sum = sum(children_sum[c] for c in ["1", "2", "3"])
    assert total_hours == branch_sum, f"Rule 100% failed: {total_hours} != {branch_sum}"
    print(f"[Rule 100%] OK: {len(leaves)} пакетів робіт, сума = {total_hours} год")
    for b in ["1", "2", "3"]:
        print(f"  Гілка {b} ({parents[b]['name']}): {children_sum[b]} год")

    # 2. PERT
    tasks = {}
    print("\n[PERT]")
    for r in leaves:
        o, m, p = float(r["O"]), float(r["M"]), float(r["P"])
        e = (o + 4 * m + p) / 6.0
        s = (p - o) / 6.0
        pre = [x for x in r["predecessors"].split(";") if x]
        tasks[r["code"]] = {
            "name": r["name"], "o": o, "m": m, "p": p,
            "e": e, "s": s, "pre": pre, "hours": int(r["hours"])
        }
        print(f"  {r['code']} {r['name']:<42} E={e:4.2f} дн.  σ={s:4.2f}")

    # 3. CPM (прямий і зворотний прохід)
    es, ef = {}, {}
    for code, t in tasks.items():
        es[code] = max((ef[p] for p in t["pre"]), default=0.0)
        ef[code] = es[code] + t["e"]
    project_end = max(ef.values())

    ls, lf = {}, {}
    for code in reversed(list(tasks.keys())):
        succ = [s for s, t in tasks.items() if code in t["pre"]]
        lf[code] = min((ls[s] for s in succ), default=project_end)
        ls[code] = lf[code] - tasks[code]["e"]

    print(f"\n[CPM] Очікувана тривалість: {project_end:.2f} дн.")
    crit_path = []
    for code, t in tasks.items():
        slack = ls[code] - es[code]
        is_crit = abs(slack) < 1e-6
        if is_crit:
            crit_path.append(code)
        print(f"  {code}  ES={es[code]:5.2f}  EF={ef[code]:5.2f}  LS={ls[code]:5.2f}  LF={lf[code]:5.2f}  резерв={slack:5.2f}" + (" <- КРИТИЧНА" if is_crit else ""))
    print("Критичний шлях:", " -> ".join(crit_path))

    # 4. Монте-Карло (10 000 ітерацій, фіксований seed)
    re_sum = sum(p * loss for _, p, loss in RISKS)
    random.seed(2026)
    runs = 10_000
    ends = []
    for _ in range(runs):
        ef_sim = {}
        for code, t in tasks.items():
            d = random.triangular(t["o"], t["p"], t["m"])
            es_sim = max((ef_sim[p] for p in t["pre"]), default=0.0)
            ef_sim[code] = es_sim + d
        proj = max(ef_sim.values())
        proj += sum(loss for _, p, loss in RISKS if random.random() < p)
        ends.append(proj)
    ends.sort()
    median = ends[runs // 2]
    p80 = ends[int(runs * 0.80)]
    prob_deadline = sum(x <= DEADLINE_DAYS for x in ends) / runs
    print(f"\n[Monte-Carlo, {runs} ітерацій, seed=2026]")
    print(f"  Сума RE (резерв часу): {re_sum:.2f} дн.")
    print(f"  Медіана: {median:.2f} дн. | 80-й перцентиль: {p80:.2f} дн.")
    print(f"  Ймовірність вкластися в {DEADLINE_DAYS} дн.: {prob_deadline:.1%}")

    # 5. Перевірка моделлю (NASA / Desharnais)
    est_kloc = 4.5
    cocomo_org = 2.4 * (est_kloc ** 1.05)
    cocomo_cal = 3.99 * (est_kloc ** 1.038)
    wbs_pm = total_hours / 152.0
    print(f"\n[Перевірка моделлю для ~{est_kloc} KLOC]")
    print(f"  WBS: {total_hours} год ≈ {wbs_pm:.2f} людино-місяців (по 152 год)")
    print(f"  COCOMO базовий органічний: {cocomo_org:.2f} л-м")
    print(f"  COCOMO калібрований (NASA): {cocomo_cal:.2f} л-м")

    # 6. Бюджет
    work_cost = total_hours * RATE_UAH
    reserve_cost = re_sum * 8 * RATE_UAH  # резерв 1 людина-день на експозицію
    total_cost = work_cost + reserve_cost
    print(f"\n[Бюджет]")
    print(f"  Роботи: {work_cost:,.0f} грн | Резерв (RE): {reserve_cost:,.0f} грн | Разом: {total_cost:,.0f} грн (ліміт: {BUDGET_LIMIT:,.0f} грн)".replace(",", " "))

if __name__ == "__main__":
    main()