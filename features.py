"""Поиск, карточка операции, хронология счёта и PDF-отчёт."""
import os
import matplotlib
import plotly.graph_objects as go
import streamlit as st
from fpdf import FPDF
from risk import W

NAMES = {"drop": "Массовый сбор", "cycle": "Деньги по кругу", "split": "Разделил и собрал", "amount": "Крупная сумма",
         "transit": "Транзит за час", "series": "Серия сумм ниже порога", "night": "Ночь", "burst": "Серия переводов",
         "fanin": "Много отправителей", "new": "Новый счёт и крупная сумма", "threshold": "Чуть ниже порога"}

def style(fig, title):
    return fig.update_layout(title=title, template="plotly_dark", paper_bgcolor="#1b1738", plot_bgcolor="#1b1738",
                             height=300, margin=dict(l=10, r=10, t=50, b=10))

def search(df, low, cols, paint, ru):
    a, b = st.columns(2)
    sender = a.multiselect("Отправитель", sorted(df.sender_account.unique()))
    receiver = b.multiselect("Получатель", sorted(df.receiver_account.unique()))
    levels = a.multiselect("Уровень риска", ["высокий", "средний", "низкий"])
    dates = b.date_input("Период", (df.timestamp.min().date(), df.timestamp.max().date()))
    amin = a.number_input("Сумма от, ₸", min_value=0, value=0, step=10000)
    amax = b.number_input("Сумма до, ₸", min_value=0, value=int(df.amount.max()) + 1, step=10000)
    f = df[(df.risk_score >= low) & (df.amount >= amin) & (df.amount <= amax)]
    if sender: f = f[f.sender_account.isin(sender)]
    if receiver: f = f[f.receiver_account.isin(receiver)]
    if levels: f = f[f.level.isin(levels)]
    if len(dates) == 2: f = f[(f.timestamp.dt.date >= dates[0]) & (f.timestamp.dt.date <= dates[1])]
    f = f.sort_values("risk_score", ascending=False)
    st.write(f"Найдено операций: {len(f)}")
    st.dataframe(paint(f[cols]), hide_index=True, column_config=ru)
    if f.empty:
        return
    st.subheader("🔍 Разбор операции")
    tid = st.selectbox("Номер операции", f.transaction_id)
    t = df[df.transaction_id == tid].iloc[0]
    st.markdown(f"**{t.sender_account} → {t.receiver_account}, {t.amount:,.0f} ₸, {t.timestamp:%d.%m %H:%M}**\n\n"
                f"Риск **{t.risk_score} из 100**, уровень {t.level}. Причины: {t.reasons}.")
    if t.signs:
        keys = sorted(t.signs, key=lambda k: W[k])
        fig = go.Figure(go.Bar(x=[W[k] for k in keys], y=[NAMES[k] for k in keys], orientation="h",
                               marker_color="#f43f5e"))
        st.plotly_chart(style(fig, "Сколько баллов дал каждый признак (плюс 3 базовых)"), theme=None)
    pair = [t.sender_account, t.receiver_account]
    near = df[(df.sender_account.isin(pair) | df.receiver_account.isin(pair))
              & ((df.timestamp - t.timestamp).abs().dt.total_seconds() <= 86400) & (df.transaction_id != tid)]
    st.write(f"Связанные операции за сутки до и после: {len(near)}")
    st.dataframe(near[cols], hide_index=True, column_config=ru)
    if st.button("Отметить для проверки", key=f"mark_{tid}"):
        st.success(f"{tid} отмечена для проверки. Решение принимает аналитик.")

def account_view(df, account):
    out = df[df.sender_account == account]
    inc = df[df.receiver_account == account]
    a, b = st.columns(2)
    a.write("**Кто присылал:** " + (", ".join(sorted(inc.sender_account.unique())) or "никто"))
    b.write("**Кому отправлял:** " + (", ".join(sorted(out.receiver_account.unique())) or "никому"))
    fig = go.Figure([go.Bar(x=inc.timestamp, y=inc.amount, name="Получено", marker_color="#10b981"),
                     go.Bar(x=out.timestamp, y=-out.amount, name="Отправлено", marker_color="#f43f5e")])
    fig.update_traces(width=3 * 3600 * 1000)
    st.plotly_chart(style(fig, "Хронология счёта"), theme=None)
    st.download_button("📄 Скачать PDF-отчёт", pdf_report(df, account), f"report_{account}.pdf", "application/pdf")

def pdf_report(df, account):
    mine = df[(df.sender_account == account) | (df.receiver_account == account)].sort_values("risk_score", ascending=False)
    fonts = os.path.join(matplotlib.get_data_path(), "fonts", "ttf")
    pdf = FPDF()
    pdf.add_font("dv", "", os.path.join(fonts, "DejaVuSans.ttf"))
    pdf.add_page()
    def line(text, size=10):
        pdf.set_font("dv", size=size)
        pdf.multi_cell(0, size * 0.6, text.replace("₸", "тг").replace("→", "->"), new_x="LMARGIN", new_y="NEXT")
    line(f"TRACE Lite: отчёт по счёту {account}", 16)
    line(f"Операций: {len(mine)}. С высоким риском: {(mine.risk_score >= 70).sum()}. Оценка счёта: {mine.risk_score.max()} из 100.")
    linked = sorted((set(mine.sender_account) | set(mine.receiver_account)) - {account})
    line("Связанные счета: " + ", ".join(linked))
    line("Операции с объяснениями (до 20 самых рискованных)", 13)
    for t in mine.head(20).itertuples():
        line(f"{t.transaction_id}, {t.timestamp:%d.%m %H:%M}: {t.sender_account} → {t.receiver_account}, "
             f"{t.amount:,.0f} ₸, риск {t.risk_score}. {t.reasons}.")
    line("Это подсказка аналитику, а не доказательство вины. Данные вымышленные.")
    return bytes(pdf.output())
