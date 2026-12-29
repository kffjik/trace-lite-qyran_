"""Синтетические данные только для проверки. Для сдачи нужен файл организаторов."""
import random
import pandas as pd
random.seed(1)
rows, t0 = [], pd.Timestamp("2026-11-01 10:00")
def add(t, s, r, a, age=400):
    rows.append([f"T{len(rows)+1:06d}", t, s, r, a, "mobile", "Актобе", age])
for _ in range(980):
    s, r = random.sample(range(150), 2)
    add(t0 + pd.Timedelta(minutes=random.randint(0, 40000)), f"ACC{s:04d}", f"ACC{r:04d}", random.randint(1000, 30000))
for k, (s, r) in enumerate([(900, 901), (901, 902), (902, 903), (903, 900)]):
    add(t0 + pd.Timedelta(hours=16, minutes=20 * k), f"ACC{s:04d}", f"ACC{r:04d}", 490000 - 5000 * k, 12)
pd.DataFrame(rows, columns="transaction_id timestamp sender_account receiver_account amount channel city sender_account_age_days".split()).to_csv("sample_transactions.csv", index=False)
