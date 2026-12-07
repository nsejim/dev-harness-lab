"""Invented "recent traffic" for the toy acceptance stage (spec 0006 §5.6, X8a).

    python3 harness/traffic.py > harness/acceptance/traffic.json

1,000 toy applicants from a fixed seed: ratios spread from 10% to 60%, denser
around the limits, and a few with no income. Nothing here is real data.
"""

import json
import random


def make(n=1000, seed=6):
    rnd = random.Random(seed)
    rows = []
    for i in range(n):
        income = rnd.randrange(1500, 9001, 50)
        if rnd.random() < 0.02:
            rows.append({"id": f"t{i:04d}", "monthly_income": 0, "monthly_debts": rnd.randrange(0, 800, 25),
                         "new_loan_payment": rnd.randrange(100, 700, 25)})
            continue
        target = rnd.triangular(0.10, 0.60, 0.32)
        total = round(income * target)
        debts = round(total * rnd.uniform(0.2, 0.8) / 5) * 5
        rows.append({"id": f"t{i:04d}", "monthly_income": income, "monthly_debts": debts,
                     "new_loan_payment": max(25, total - debts)})
    return {"note": "Invented toy applicants for the lab's acceptance stage (spec 0006 §5.6). Not real data.",
            "seed": seed, "rows": rows}


if __name__ == "__main__":
    print(json.dumps(make(), indent=1))
