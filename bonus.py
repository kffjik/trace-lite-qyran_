"""Бонусы: справка по счёту (по шаблону), сообщества, связи с крипто-кошельками."""
import networkx as nx
import pandas as pd

def explain(df, account, chains=()):
    out = df[df.sender_account == account]
    inc = df[df.receiver_account == account]
    mine = df.loc[out.index.union(inc.index)]
    top = mine.sort_values("risk_score", ascending=False).head(3)
    text = (f"**Справка по счёту {account}** (черновик для аналитика)\n\n"
            f"Оценка счёта: **{mine.risk_score.max()} из 100**. Получено {inc.amount.sum():,.0f} ₸ "
            f"от {inc.sender_account.nunique()} счетов, отправлено {out.amount.sum():,.0f} ₸ на {out.receiver_account.nunique()} счетов.\n\n"
            "Главные операции:\n")
    for t in top.itertuples():
        text += f"\n- {t.transaction_id}: {t.sender_account} → {t.receiver_account}, {t.amount:,.0f} ₸, оценка {t.risk_score}. {t.reasons}."
    best = top.iloc[0]
    net = next((c for c in chains if account in c), None)
    text += (f"\n\n**Риск операции:** {best.transaction_id}: {best.reasons}."
             f"\n\n**Риск счёта:** подозрительных операций {int((mine.risk_score >= 70).sum())} из {len(mine)}."
             "\n\n**Риск сети:** " + ("счёт входит в цепочку " + " → ".join(net) + "." if net else "в цепочках посредников не найден."))
    step = ("Проверить происхождение денег и связанные счета." if mine.risk_score.max() >= 70
            else "Срочных признаков нет, достаточно обычного наблюдения.")
    return text + f"\n\n**Что сделать:** {step} Это подсказка, а не доказательство вины."

def communities(df):
    sus = df[df.risk_score >= 70]
    g = nx.from_pandas_edgelist(sus, "sender_account", "receiver_account")
    rows = []
    for grp in nx.community.louvain_communities(g, seed=1) if len(g) else []:
        inside = sus[sus.sender_account.isin(grp) & sus.receiver_account.isin(grp)]
        rows.append({"Счетов": len(grp), "Операций": len(inside), "Сумма, ₸": int(inside.amount.sum()),
                     "Счета": ", ".join(sorted(grp))})
    return sorted(rows, key=lambda r: -r["Сумма, ₸"])

def crypto_links(df, src):
    c = pd.read_csv(src)
    miss = {"wallet", "amount", "timestamp"} - set(c.columns)
    if miss:
        raise ValueError("Нет колонок: " + ", ".join(sorted(miss)))
    c["timestamp"] = pd.to_datetime(c.timestamp)
    rows = []
    for w in c.itertuples():
        m = df[(df.timestamp <= w.timestamp) & (df.timestamp >= w.timestamp - pd.Timedelta("2h"))
               & (df.amount * 0.9 <= w.amount) & (df.amount >= w.amount)]
        if len(m):
            t = m.sort_values(["risk_score", "timestamp"]).iloc[-1]
            rows.append({"Кошелёк": w.wallet, "Счёт": t.receiver_account, "Банковская операция": t.transaction_id,
                         "Сумма банк, ₸": int(t.amount), "Сумма крипто, ₸": int(w.amount),
                         "Минут между": int((w.timestamp - t.timestamp).total_seconds() // 60), "Риск": int(t.risk_score)})
    return pd.DataFrame(rows)
