import html
from datetime import date, timedelta

import networkx as nx
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from bonus import explain, communities, crypto_links
from risk import load, score, accounts, results, W


st.set_page_config(
    page_title="TRACE Lite | Financial Intelligence",
    page_icon="🔎",
    layout="wide"
)

# =========================
# LANGUAGE / TRANSLATIONS
# =========================

LANGUAGES = {
    "English": "en",
    "Русский": "ru",
    "Қазақша": "kz",
}

TEXT = {
    "en": {
        "tagline": "Financial Intelligence & Transaction Analysis",
        "motto": "Follow the money. Understand the risk.",
        "how_risk": "How TRACE calculates risk",
        "risk_note": "Risk score is based on detected transaction patterns. It is an analytical indicator, not proof of wrongdoing.",
        "upload": "Upload transaction CSV",
        "upload_info": "Upload a CSV file to start your investigation.",
        "bad_file": "Could not process the file",
        "empty_file": "The uploaded file contains no transactions.",
        "navigation": "Navigation",
        "dashboard": "🏠 Dashboard",
        "search": "🔍 Advanced Search",
        "investigation": "🛡️ Smart Investigation",
        "timeline": "📈 Transaction Timeline",
        "network": "🕸️ Network Intelligence",
        "report": "📄 Investigation Report",
        "crypto": "🪙 Crypto Analysis",
        "transactions": "Transactions",
        "accounts": "Accounts",
        "footer": "TRACE Lite | Financial Intelligence Platform | Risk scores are decision-support indicators. Final conclusions require human verification.",
        "overview": "Financial Overview",
        "overview_caption": "Overview of uploaded transaction activity.",
        "high_alerts": "High-risk alerts",
        "total_amount": "Total amount",
        "risk_distribution": "Risk distribution",
        "activity": "Transaction activity",
        "per_day": "Transactions per day",
        "latest": "Latest transactions",
        "highest": "Highest risk transactions",
        "no_high": "No high-risk transactions detected.",
        "advanced_search": "Advanced Search",
        "search_caption": "Find transactions using multiple parameters.",
        "sender": "Sender account",
        "receiver": "Receiver account",
        "amount_range": "Amount range (₸)",
        "risk_level": "Risk level",
        "date_range": "Transaction date range",
        "matching": "Matching transactions",
        "high_matches": "High-risk matches",
        "download_search": "Download search results",
        "smart_title": "Smart Investigation",
        "smart_caption": "Detailed analysis of a selected transaction.",
        "select_transaction": "Select transaction",
        "risk_score": "Risk score",
        "amount": "Amount",
        "details": "Transaction details",
        "date_time": "Date and time",
        "detected": "Detected indicators",
        "no_indicators": "No specific indicators were recorded.",
        "explanation": "Investigation explanation",
        "assessment_intro": "The following assessment is based on the existing TRACE Lite risk-scoring model.",
        "generate": "Generate analysis",
        "high_review": "High-priority review: multiple risk indicators may require additional examination.",
        "medium_review": "Further review may be useful. The transaction has some detected risk indicators.",
        "low_review": "Low model-assessed risk. This does not guarantee that the transaction is legitimate.",
        "recorded_reasons": "Recorded reasons:",
        "related": "Related transactions",
        "explain_sender": "Explain sender account",
        "timeline_title": "Transaction Timeline",
        "timeline_caption": "Chronological account activity.",
        "select_account": "Select account",
        "operations": "Total operations",
        "sent": "Money sent",
        "received": "Money received",
        "activity_over_time": "Activity over time",
        "incoming_outgoing": "Incoming and outgoing amounts",
        "date": "Date",
        "history": "Transaction history",
        "network_title": "Network Intelligence",
        "network_caption": "Explore connections between financial accounts.",
        "central_account": "Select central account",
        "depth": "Connection depth",
        "account_review": "Account investigation",
        "account_score": "Account risk score",
        "recorded_indicators": "Recorded indicators",
        "explain_account": "Explain this account",
        "chains": "Connected transaction chains",
        "no_chains": "No recorded chains involving this account.",
        "communities": "Account communities",
        "report_title": "Investigation Report",
        "report_caption": "Prepare a structured report for analyst review.",
        "report_account": "Account for investigation",
        "high_operations": "High-risk operations",
        "summary": "Executive summary",
        "anomalies": "Potential anomalies",
        "no_anomalies": "No high-risk transactions found for this account.",
        "complete_history": "Complete transaction history",
        "download_csv": "Download investigation CSV",
        "download_text": "Download text report",
        "auto_report": "This report is generated automatically from uploaded data. Risk indicators are analytical signals, not proof of wrongdoing. All findings require human review.",
        "crypto_title": "Crypto Analysis",
        "crypto_intro": "Upload a second CSV with wallet, amount (in KZT), and timestamp columns.",
        "crypto_note": "A possible link is identified when funds arrive at an account and a wallet records a transfer of 90–100% of that amount within two hours. A match does not prove that the funds are identical.",
        "crypto_upload": "Upload crypto transactions",
        "potential_links": "Potential links detected",
        "download_crypto": "Download crypto analysis",
        "crypto_error": "Could not analyze crypto data",
        "low": "Low",
        "medium": "Medium",
        "high": "High",
        "indicator": "Indicator",
        "points": "Points",
        "risk_level_values": ["low", "medium", "high"],
        "account_age": "Account age",
        "channel": "Channel",
        "city": "City",
        "transaction_id": "Transaction ID",
        "risk_table": "Risk score",
        "level": "Risk level",
        "reasons": "Detected indicators",
        "mass": "Mass collection",
        "circular": "Circular transfers",
        "split": "Split and collect",
        "large": "Large amount",
        "rapid": "Rapid transit",
        "repeated": "Repeated amounts",
        "night": "Night activity",
        "burst": "Transaction burst",
        "fanin": "Multiple senders",
        "new": "New account",
        "threshold": "Near-threshold amount",
    },
    "ru": {
        "tagline": "Финансовая аналитика и анализ транзакций",
        "motto": "Следи за движением денег. Оценивай риски.",
        "how_risk": "Как TRACE рассчитывает риск",
        "risk_note": "Оценка риска основана на выявленных шаблонах транзакций. Это аналитический показатель, а не доказательство нарушения.",
        "upload": "Загрузить CSV с транзакциями",
        "upload_info": "Загрузите CSV-файл, чтобы начать расследование.",
        "bad_file": "Не удалось обработать файл",
        "empty_file": "В загруженном файле нет транзакций.",
        "navigation": "Навигация",
        "dashboard": "🏠 Обзор",
        "search": "🔍 Расширенный поиск",
        "investigation": "🛡️ Анализ транзакции",
        "timeline": "📈 Хронология",
        "network": "🕸️ Сеть счетов",
        "report": "📄 Отчёт",
        "crypto": "🪙 Криптоанализ",
        "transactions": "Транзакции",
        "accounts": "Счета",
        "footer": "TRACE Lite | Платформа финансовой аналитики | Оценки риска помогают принимать решения. Итоговые выводы требуют проверки человеком.",
        "overview": "Финансовый обзор",
        "overview_caption": "Обзор загруженной активности по транзакциям.",
        "high_alerts": "Высокорисковые операции",
        "total_amount": "Общая сумма",
        "risk_distribution": "Распределение рисков",
        "activity": "Активность транзакций",
        "per_day": "Транзакции по дням",
        "latest": "Последние транзакции",
        "highest": "Транзакции с наибольшим риском",
        "no_high": "Высокорисковые транзакции не обнаружены.",
        "advanced_search": "Расширенный поиск",
        "search_caption": "Поиск транзакций по нескольким параметрам.",
        "sender": "Счёт отправителя",
        "receiver": "Счёт получателя",
        "amount_range": "Диапазон суммы (₸)",
        "risk_level": "Уровень риска",
        "date_range": "Период транзакций",
        "matching": "Найдено транзакций",
        "high_matches": "Высокорисковые совпадения",
        "download_search": "Скачать результаты поиска",
        "smart_title": "Анализ транзакции",
        "smart_caption": "Подробный анализ выбранной транзакции.",
        "select_transaction": "Выберите транзакцию",
        "risk_score": "Оценка риска",
        "amount": "Сумма",
        "details": "Детали транзакции",
        "date_time": "Дата и время",
        "detected": "Обнаруженные индикаторы",
        "no_indicators": "Специальные индикаторы не зафиксированы.",
        "explanation": "Объяснение результатов",
        "assessment_intro": "Оценка основана на действующей модели расчёта риска TRACE Lite.",
        "generate": "Сформировать анализ",
        "high_review": "Требуется приоритетная проверка: несколько индикаторов риска могут потребовать дополнительного изучения.",
        "medium_review": "Рекомендуется дополнительная проверка. У транзакции обнаружены отдельные индикаторы риска.",
        "low_review": "Низкий риск по оценке модели. Это не гарантирует законность транзакции.",
        "recorded_reasons": "Зафиксированные причины:",
        "related": "Связанные транзакции",
        "explain_sender": "Объяснить счёт отправителя",
        "timeline_title": "Хронология транзакций",
        "timeline_caption": "История активности счёта по времени.",
        "select_account": "Выберите счёт",
        "operations": "Всего операций",
        "sent": "Отправлено",
        "received": "Получено",
        "activity_over_time": "Активность во времени",
        "incoming_outgoing": "Входящие и исходящие суммы",
        "date": "Дата",
        "history": "История транзакций",
        "network_title": "Сетевая аналитика",
        "network_caption": "Изучение связей между финансовыми счетами.",
        "central_account": "Выберите центральный счёт",
        "depth": "Глубина связей",
        "account_review": "Анализ счёта",
        "account_score": "Оценка риска счёта",
        "recorded_indicators": "Зафиксированные индикаторы",
        "explain_account": "Объяснить этот счёт",
        "chains": "Связанные цепочки транзакций",
        "no_chains": "Цепочки с участием этого счёта не обнаружены.",
        "communities": "Группы связанных счетов",
        "report_title": "Отчёт о расследовании",
        "report_caption": "Подготовка структурированного отчёта для аналитика.",
        "report_account": "Счёт для расследования",
        "high_operations": "Высокорисковые операции",
        "summary": "Краткое резюме",
        "anomalies": "Возможные аномалии",
        "no_anomalies": "Для этого счёта высокорисковые транзакции не найдены.",
        "complete_history": "Полная история транзакций",
        "download_csv": "Скачать отчёт CSV",
        "download_text": "Скачать текстовый отчёт",
        "auto_report": "Отчёт автоматически сформирован по загруженным данным. Индикаторы риска — аналитические сигналы, а не доказательство нарушения. Все выводы требуют проверки человеком.",
        "crypto_title": "Криптоанализ",
        "crypto_intro": "Загрузите второй CSV с колонками wallet, amount (в KZT) и timestamp.",
        "crypto_note": "Возможная связь отмечается, если на счёт поступают средства, а кошелёк фиксирует перевод 90–100% этой суммы в течение двух часов. Совпадение не доказывает, что это одни и те же средства.",
        "crypto_upload": "Загрузить криптотранзакции",
        "potential_links": "Возможных связей найдено",
        "download_crypto": "Скачать криптоанализ",
        "crypto_error": "Не удалось выполнить криптоанализ",
        "low": "Низкий",
        "medium": "Средний",
        "high": "Высокий",
        "indicator": "Индикатор",
        "points": "Баллы",
        "risk_level_values": ["низкий", "средний", "высокий"],
        "account_age": "Возраст счёта",
        "channel": "Канал",
        "city": "Город",
        "transaction_id": "ID транзакции",
        "risk_table": "Оценка риска",
        "level": "Уровень риска",
        "reasons": "Обнаруженные индикаторы",
        "mass": "Массовый сбор средств",
        "circular": "Круговые переводы",
        "split": "Разделение и сбор",
        "large": "Крупная сумма",
        "rapid": "Быстрый транзит",
        "repeated": "Повторяющиеся суммы",
        "night": "Ночная активность",
        "burst": "Всплеск транзакций",
        "fanin": "Много отправителей",
        "new": "Новый счёт",
        "threshold": "Сумма около порога",
    },
    "kz": {
        "tagline": "Қаржылық барлау және транзакцияларды талдау",
        "motto": "Ақша қозғалысын бақыла. Тәуекелді түсін.",
        "how_risk": "TRACE тәуекелді қалай есептейді",
        "risk_note": "Тәуекел бағасы анықталған транзакция үлгілеріне негізделеді. Бұл — аналитикалық көрсеткіш, құқық бұзушылықтың дәлелі емес.",
        "upload": "Транзакциялар CSV файлын жүктеу",
        "upload_info": "Талдауды бастау үшін CSV файлын жүктеңіз.",
        "bad_file": "Файлды өңдеу мүмкін болмады",
        "empty_file": "Жүктелген файлда транзакциялар жоқ.",
        "navigation": "Навигация",
        "dashboard": "🏠 Шолу",
        "search": "🔍 Кеңейтілген іздеу",
        "investigation": "🛡️ Транзакцияны талдау",
        "timeline": "📈 Уақыт шкаласы",
        "network": "🕸️ Шоттар желісі",
        "report": "📄 Есеп",
        "crypto": "🪙 Криптоталдау",
        "transactions": "Транзакциялар",
        "accounts": "Шоттар",
        "footer": "TRACE Lite | Қаржылық талдау платформасы | Тәуекел бағалары шешім қабылдауға көмектеседі. Соңғы қорытындыны адам тексеруі керек.",
        "overview": "Қаржылық шолу",
        "overview_caption": "Жүктелген транзакциялар белсенділігіне шолу.",
        "high_alerts": "Жоғары тәуекелді ескертулер",
        "total_amount": "Жалпы сома",
        "risk_distribution": "Тәуекел деңгейлерінің бөлінуі",
        "activity": "Транзакция белсенділігі",
        "per_day": "Күндер бойынша транзакциялар",
        "latest": "Соңғы транзакциялар",
        "highest": "Тәуекелі ең жоғары транзакциялар",
        "no_high": "Жоғары тәуекелді транзакциялар анықталмады.",
        "advanced_search": "Кеңейтілген іздеу",
        "search_caption": "Транзакцияларды бірнеше параметр бойынша іздеу.",
        "sender": "Жіберуші шоты",
        "receiver": "Алушы шоты",
        "amount_range": "Сома аралығы (₸)",
        "risk_level": "Тәуекел деңгейі",
        "date_range": "Транзакция күні",
        "matching": "Сәйкес транзакциялар",
        "high_matches": "Жоғары тәуекелді сәйкестіктер",
        "download_search": "Іздеу нәтижелерін жүктеу",
        "smart_title": "Транзакцияны талдау",
        "smart_caption": "Таңдалған транзакцияны егжей-тегжейлі талдау.",
        "select_transaction": "Транзакцияны таңдаңыз",
        "risk_score": "Тәуекел бағасы",
        "amount": "Сома",
        "details": "Транзакция мәліметтері",
        "date_time": "Күні мен уақыты",
        "detected": "Анықталған белгілер",
        "no_indicators": "Арнайы белгілер тіркелмеген.",
        "explanation": "Талдау түсіндірмесі",
        "assessment_intro": "Бағалау TRACE Lite тәуекелді есептеу моделіне негізделген.",
        "generate": "Талдауды жасау",
        "high_review": "Басым тексеру қажет: бірнеше тәуекел белгісі қосымша зерттеуді талап етуі мүмкін.",
        "medium_review": "Қосымша тексеру пайдалы болуы мүмкін. Транзакцияда кейбір тәуекел белгілері анықталды.",
        "low_review": "Модель бойынша тәуекел төмен. Бұл транзакцияның заңды екеніне кепілдік бермейді.",
        "recorded_reasons": "Тіркелген себептер:",
        "related": "Байланысты транзакциялар",
        "explain_sender": "Жіберуші шотын түсіндіру",
        "timeline_title": "Транзакциялар уақыт шкаласы",
        "timeline_caption": "Шот белсенділігінің хронологиялық тарихы.",
        "select_account": "Шотты таңдаңыз",
        "operations": "Операциялар саны",
        "sent": "Жіберілген ақша",
        "received": "Қабылданған ақша",
        "activity_over_time": "Уақыт бойынша белсенділік",
        "incoming_outgoing": "Кіріс және шығыс сомалар",
        "date": "Күні",
        "history": "Транзакциялар тарихы",
        "network_title": "Желілік талдау",
        "network_caption": "Қаржылық шоттар арасындағы байланыстарды зерттеу.",
        "central_account": "Орталық шотты таңдаңыз",
        "depth": "Байланыс тереңдігі",
        "account_review": "Шотты зерттеу",
        "account_score": "Шоттың тәуекел бағасы",
        "recorded_indicators": "Тіркелген белгілер",
        "explain_account": "Осы шотты түсіндіру",
        "chains": "Байланысты транзакция тізбектері",
        "no_chains": "Бұл шотқа қатысты тізбектер тіркелмеген.",
        "communities": "Шоттар топтары",
        "report_title": "Тергеу есебі",
        "report_caption": "Талдаушыға арналған құрылымды есеп дайындау.",
        "report_account": "Зерттелетін шот",
        "high_operations": "Жоғары тәуекелді операциялар",
        "summary": "Қысқаша қорытынды",
        "anomalies": "Ықтимал ауытқулар",
        "no_anomalies": "Бұл шот бойынша жоғары тәуекелді транзакциялар табылмады.",
        "complete_history": "Транзакциялардың толық тарихы",
        "download_csv": "CSV есебін жүктеу",
        "download_text": "Мәтіндік есепті жүктеу",
        "auto_report": "Бұл есеп жүктелген деректер негізінде автоматты түрде жасалды. Тәуекел белгілері — аналитикалық сигналдар, құқық бұзушылықтың дәлелі емес. Барлық қорытындыны адам тексеруі қажет.",
        "crypto_title": "Криптоталдау",
        "crypto_intro": "wallet, amount (KZT) және timestamp бағандары бар екінші CSV файлын жүктеңіз.",
        "crypto_note": "Шотқа қаражат түсіп, әмиян екі сағат ішінде осы соманың 90–100%-ына тең аударымды тіркесе, ықтимал байланыс белгіленеді. Сәйкестік қаражаттың бір екенін дәлелдемейді.",
        "crypto_upload": "Криптотранзакцияларды жүктеу",
        "potential_links": "Анықталған ықтимал байланыстар",
        "download_crypto": "Криптоталдау нәтижесін жүктеу",
        "crypto_error": "Криптоталдауды орындау мүмкін болмады",
        "low": "Төмен",
        "medium": "Орташа",
        "high": "Жоғары",
        "indicator": "Көрсеткіш",
        "points": "Ұпай",
        "risk_level_values": ["төмен", "орташа", "жоғары"],
        "account_age": "Шоттың жасы",
        "channel": "Арна",
        "city": "Қала",
        "transaction_id": "Транзакция ID",
        "risk_table": "Тәуекел бағасы",
        "level": "Тәуекел деңгейі",
        "reasons": "Анықталған белгілер",
        "mass": "Көп адамнан қаражат жинау",
        "circular": "Айналмалы аударымдар",
        "split": "Бөліп аудару және жинау",
        "large": "Ірі сома",
        "rapid": "Жылдам транзит",
        "repeated": "Қайталанатын сомалар",
        "night": "Түнгі белсенділік",
        "burst": "Транзакциялар күрт көбеюі",
        "fanin": "Көп жіберуші",
        "new": "Жаңа шот",
        "threshold": "Шекке жақын сома",
    }
}


st.sidebar.title("🔎 TRACE Lite")
lang_name = st.sidebar.selectbox("Language / Язык / Тіл", list(LANGUAGES.keys()), index=0)
LANG = LANGUAGES[lang_name]
def tr(key):
    return TEXT[LANG].get(key, TEXT["en"].get(key, key))


# =========================
# DESIGN SYSTEM
# =========================

st.markdown("""
<style>
.stApp { background: #0b1020; color: #e8edf7; }
[data-testid="stHeader"] { background: #0b1020; }
[data-testid="stSidebar"] { background: #10182a; border-right: 1px solid #22314b; }
[data-testid="stSidebar"] [role="radiogroup"] label { padding: 8px 10px; border-radius: 9px; }
[data-testid="stSidebar"] [role="radiogroup"] label:hover { background: #1a2942; }
.stSelectbox > div > div { background: #141e33; border-color: #344766; }
.stDataFrame { border: 1px solid #293957; border-radius: 12px; overflow: hidden; }
.hero {
    background: linear-gradient(120deg,#101c35,#243c70,#542e82);
    padding: 30px; border-radius: 18px; border: 1px solid #35466d;
    margin-bottom: 22px;
}
.hero h1 { color: white; font-size: 38px; margin: 0; }
.hero p { color: #c3cde0; margin-bottom: 0; }
[data-testid="stMetric"] {
    background: #141e33; border: 1px solid #293957;
    border-radius: 14px; padding: 16px;
}
[data-testid="stMetricValue"] { color: #ffffff; }
.panel {
    background: #141e33; padding: 18px; border: 1px solid #293957;
    border-radius: 14px; margin-bottom: 12px;
}
.alert {
    background: #251a2b; border-left: 5px solid #ef5350;
    border-radius: 10px; padding: 14px; margin-bottom: 10px;
}
.tag {
    display: inline-block; background: #25375a; color: #b8d2ff;
    padding: 5px 10px; border-radius: 20px; font-size: 12px;
}
hr { border-color: #26334c; }
.stButton button { border-radius: 9px; border: 1px solid #4566a0; }
</style>
<div class="hero">
    <h1>🔎 TRACE Lite</h1>
    <p>__TAGLINE__</p>
    <p>__MOTTO__</p>
</div>
""".replace("__TAGLINE__", tr("tagline")).replace("__MOTTO__", tr("motto")), unsafe_allow_html=True)


# =========================
# DATA UPLOAD
# =========================

with st.expander(tr("how_risk")):
    st.write(tr("risk_note"))
    names = {
        "drop": tr("mass"), "cycle": tr("circular"), "split": tr("split"),
        "amount": tr("large"), "transit": tr("rapid"), "series": tr("repeated"),
        "night": tr("night"), "burst": tr("burst"), "fanin": tr("fanin"),
        "new": tr("new"), "threshold": tr("threshold")
    }
    st.table([
        {tr("indicator"): names.get(k, k), tr("points"): v}
        for k, v in sorted(W.items(), key=lambda x: -x[1])
    ])

file = st.file_uploader(tr("upload"), type="csv")
if file is None:
    st.info(tr("upload_info"))
    st.stop()

try:
    df, chains = score(load(file))
    df = df.copy()
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    acc = accounts(df)
except Exception as e:
    st.error(f"{tr('bad_file')}: {e}")
    st.stop()

if df.empty:
    st.warning(tr("empty_file"))
    st.stop()


# =========================
# CONSTANTS / HELPERS
# =========================

COLUMN_NAMES = {
    "transaction_id": tr("transaction_id"),
    "timestamp": tr("date_time"),
    "sender_account": tr("sender"),
    "receiver_account": tr("receiver"),
    "amount": tr("amount"),
    "channel": tr("channel"),
    "city": tr("city"),
    "sender_account_age_days": tr("account_age"),
    "account": tr("select_account"),
    "risk_score": tr("risk_table"),
    "level": tr("level"),
    "reasons": tr("reasons")
}

def dark(fig, height=350):
    """Consistent, low-noise styling for every Plotly chart."""
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#141e33",
        plot_bgcolor="#141e33",
        height=height,
        margin=dict(l=24, r=20, t=58, b=24),
        font=dict(family="Inter, Segoe UI, sans-serif", color="#dbe5f5", size=12),
        title=dict(font=dict(size=16, color="#f4f7fc"), x=0.02, xanchor="left"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, font=dict(size=11)),
        hoverlabel=dict(bgcolor="#0b1426", bordercolor="#405477", font=dict(color="#f4f7fc")),
    )
    fig.update_xaxes(showgrid=False, zeroline=False, linecolor="#34445f", tickfont=dict(color="#9fb0ca"))
    fig.update_yaxes(showgrid=True, gridcolor="rgba(148,163,184,0.12)", zeroline=False,
                     linecolor="#34445f", tickfont=dict(color="#9fb0ca") )
    return fig

def risk_color(value):
    if value >= 70:
        return "#ef5350"
    if value >= 40:
        return "#f59e0b"
    return "#22c55e"

def account_transactions(account):
    return df[
        (df.sender_account == account) |
        (df.receiver_account == account)
    ].sort_values("timestamp")


# =========================
# NAVIGATION
# =========================

# Three clear workspaces; existing features are grouped without changing their logic.
workspace_names = {
    "en": ["📊 Data", "🕸️ Graphs", "🛡️ Risks"],
    "ru": ["📊 Данные", "🕸️ Графы", "🛡️ Риски"],
    "kz": ["📊 Деректер", "🕸️ Графтар", "🛡️ Тәуекелдер"],
}
workspaces = workspace_names[LANG]
workspace = st.sidebar.radio(tr("navigation"), workspaces, label_visibility="visible")
workspace_pages = {
    workspaces[0]: [tr("dashboard"), tr("search"), tr("timeline")],
    workspaces[1]: [tr("network"), tr("crypto")],
    workspaces[2]: [tr("investigation"), tr("report")],
}
page = st.sidebar.selectbox(
    "Section" if LANG == "en" else ("Раздел" if LANG == "ru" else "Бөлім"),
    workspace_pages[workspace],
    label_visibility="collapsed",
)
st.sidebar.divider()
st.sidebar.metric(tr("transactions"), len(df))
st.sidebar.metric(tr("accounts"), len(acc))
st.sidebar.caption("TRACE Lite | " + tr("tagline"))

# =========================
# 1. DASHBOARD
# =========================

if page == tr("dashboard"):
    st.title(tr("overview"))
    st.caption(tr("overview_caption"))
    high = int((df.risk_score >= 70).sum())
    medium = int(df.risk_score.between(40, 69).sum())
    low = int((df.risk_score < 40).sum())
    a, b, c, d = st.columns(4)
    a.metric(tr("transactions"), len(df))
    b.metric(tr("accounts"), len(acc))
    c.metric(tr("high_alerts"), high)
    d.metric(tr("total_amount"), f"{df.amount.sum():,.0f} ₸")
    st.divider()
    left, right = st.columns(2)
    with left:
        st.subheader(tr("risk_distribution"))
        fig = go.Figure(go.Pie(
            labels=[tr("high"), tr("medium"), tr("low")],
            values=[high, medium, low],
            hole=0.68,
            sort=False,
            direction="clockwise",
            marker=dict(colors=["#ef5350", "#f59e0b", "#22c55e"], line=dict(color="#141e33", width=4)),
            textinfo="percent",
            textposition="inside",
            insidetextfont=dict(size=12, color="white"),
            hovertemplate="%{label}<br>%{value:,} (%{percent})<extra></extra>",
            showlegend=True,
        ))
        fig.update_layout(annotations=[dict(text=f"{len(df):,}<br><span style='font-size:11px'>TOTAL</span>",
                                            x=0.5, y=0.5, showarrow=False,
                                            font=dict(size=23, color="#f4f7fc"))])
        st.plotly_chart(dark(fig, 360), use_container_width=True)
    with right:
        st.subheader(tr("activity"))
        dated = df.dropna(subset=["timestamp"])
        daily = dated.groupby(dated["timestamp"].dt.date).size()
        fig = go.Figure(go.Scatter(
            x=daily.index, y=daily.values,
            mode="lines+markers",
            fill="tozeroy",
            line=dict(color="#8b9cff", width=3, shape="spline"),
            marker=dict(size=6, color="#c4ccff", line=dict(color="#141e33", width=2)),
            fillcolor="rgba(129,140,248,0.12)",
            hovertemplate="%{x|%d %b %Y}<br><b>%{y:,}</b> transactions<extra></extra>",
        ))
        fig.update_layout(title=tr("per_day"), showlegend=False)
        fig.update_yaxes(rangemode="tozero", title="Transactions")
        st.plotly_chart(dark(fig, 360), use_container_width=True)
    st.divider()
    st.subheader(tr("latest"))
    st.dataframe(
        df.sort_values("timestamp", ascending=False).head(15),
        hide_index=True, use_container_width=True, column_config=COLUMN_NAMES
    )
    st.subheader(tr("highest"))
    hot = df[df.risk_score >= 70].sort_values("risk_score", ascending=False).head(5)
    if hot.empty:
        st.success(tr("no_high"))
    else:
        for r in hot.itertuples():
            st.markdown(
                f"""<div class="alert"><b>{html.escape(str(r.sender_account))} →
                {html.escape(str(r.receiver_account))}</b><br>
                {tr('risk_score')}: {r.risk_score}/100<br>
                <small>{html.escape(str(r.reasons))}</small></div>""",
                unsafe_allow_html=True
            )

# =========================
# 2. ADVANCED SEARCH
# =========================

elif page == tr("search"):
    st.title(tr("advanced_search"))
    st.caption(tr("search_caption"))
    c1, c2 = st.columns(2)
    with c1:
        sender = st.text_input(tr("sender"))
        amount_min = float(df.amount.min())
        amount_max = float(df.amount.max())
        min_amount, max_amount = st.slider(
            tr("amount_range"), min_value=amount_min,
            max_value=max(amount_max, amount_min + 1),
            value=(amount_min, amount_max)
        )
    with c2:
        receiver = st.text_input(tr("receiver"))
        risk_filter = st.multiselect(
            tr("risk_level"), TEXT[LANG]["risk_level_values"],
            default=TEXT[LANG]["risk_level_values"]
        )
    valid_dates = df.timestamp.dropna()
    if not valid_dates.empty:
        date_range = st.date_input(
            tr("date_range"),
            value=(valid_dates.min().date(), valid_dates.max().date())
        )
    else:
        date_range = None
    filtered = df.copy()
    if sender:
        filtered = filtered[filtered.sender_account.astype(str).str.contains(sender, case=False, na=False)]
    if receiver:
        filtered = filtered[filtered.receiver_account.astype(str).str.contains(receiver, case=False, na=False)]
    filtered = filtered[filtered.amount.between(min_amount, max_amount)]
    # risk level values may be produced by risk.py in Russian; map selected labels back by language.
    canonical_levels = {
        "en": {"low": "низкий", "medium": "средний", "high": "высокий"},
        "ru": {"низкий": "низкий", "средний": "средний", "высокий": "высокий"},
        "kz": {"төмен": "низкий", "орташа": "средний", "жоғары": "высокий"},
    }
    selected_canonical = [canonical_levels[LANG][v] for v in risk_filter]
    filtered = filtered[filtered.level.isin(selected_canonical)]
    if date_range and len(date_range) == 2:
        start, end = date_range
        filtered = filtered[filtered.timestamp.dt.date.between(start, end)]
    st.divider()
    a, b, c = st.columns(3)
    a.metric(tr("matching"), len(filtered))
    b.metric(tr("total_amount"), f"{filtered.amount.sum():,.0f} ₸")
    c.metric(tr("high_matches"), int((filtered.risk_score >= 70).sum()))
    st.dataframe(
        filtered.sort_values("risk_score", ascending=False),
        hide_index=True, use_container_width=True, column_config=COLUMN_NAMES
    )
    st.download_button(tr("download_search"), results(filtered), "search_results.csv", "text/csv")

# =========================
# 3. SMART INVESTIGATION
# =========================

elif page == tr("investigation"):
    st.title(tr("smart_title"))
    st.caption(tr("smart_caption"))
    transaction_ids = df.transaction_id.astype(str).tolist()
    selected_id = st.selectbox(tr("select_transaction"), transaction_ids)
    row = df[df.transaction_id.astype(str) == selected_id].iloc[0]
    score_value = int(row.risk_score)
    st.divider()
    a, b, c = st.columns(3)
    a.metric(tr("risk_score"), f"{score_value}/100")
    b.metric(tr("risk_level"), str(row.level))
    c.metric(tr("amount"), f"{row.amount:,.0f} ₸")

    st.subheader(tr("risk_distribution"))
    risk_hist = go.Figure(go.Histogram(
        x=df["risk_score"],
        xbins=dict(start=0, end=100, size=10),
        marker=dict(color="#8295ff", line=dict(color="#141e33", width=1)),
        hovertemplate="Risk score: %{x}<br>Transactions: %{y}<extra></extra>",
    ))
    risk_hist.add_vline(x=40, line_dash="dot", line_color="#f59e0b", annotation_text="40")
    risk_hist.add_vline(x=70, line_dash="dot", line_color="#ef5350", annotation_text="70")
    risk_hist.update_layout(showlegend=False, bargap=0.08, xaxis_title=tr("risk_score"),
                            yaxis_title=tr("transactions"), title=tr("risk_distribution"))
    risk_hist.update_xaxes(range=[0, 100], dtick=10)
    st.plotly_chart(dark(risk_hist, 300), use_container_width=True)

    st.subheader(tr("details"))
    x, y = st.columns(2)
    with x:
        st.markdown(f"**{tr('sender')}**")
        st.write(row.sender_account)
        st.markdown(f"**{tr('receiver')}**")
        st.write(row.receiver_account)
    with y:
        st.markdown(f"**{tr('date_time')}**")
        st.write(str(row.timestamp))
        st.markdown(f"**{tr('transaction_id')}**")
        st.write(selected_id)
    st.divider()
    st.subheader(tr("detected"))
    if pd.isna(row.reasons) or not str(row.reasons).strip():
        st.info(tr("no_indicators"))
    else:
        st.warning(str(row.reasons))
    st.subheader(tr("explanation"))
    st.write(tr("assessment_intro"))
    if st.button(tr("generate"), type="primary"):
        if score_value >= 70:
            st.error(tr("high_review"))
        elif score_value >= 40:
            st.warning(tr("medium_review"))
        else:
            st.success(tr("low_review"))
        st.write(tr("recorded_reasons"))
        st.write(row.reasons)
    st.divider()
    st.subheader(tr("related"))
    related = df[
        (df.sender_account == row.sender_account) |
        (df.receiver_account == row.sender_account) |
        (df.sender_account == row.receiver_account) |
        (df.receiver_account == row.receiver_account)
    ]
    st.dataframe(related, hide_index=True, use_container_width=True, column_config=COLUMN_NAMES)
    if st.button(tr("explain_sender")):
        st.info(explain(df, row.sender_account, chains))

# =========================
# 4. TRANSACTION TIMELINE
# =========================

elif page == tr("timeline"):
    st.title(tr("timeline_title"))
    st.caption(tr("timeline_caption"))
    selected_account = st.selectbox(tr("select_account"), acc.account.tolist())
    history = account_transactions(selected_account)
    st.divider()
    sent = history[history.sender_account == selected_account]
    received = history[history.receiver_account == selected_account]
    a, b, c = st.columns(3)
    a.metric(tr("operations"), len(history))
    b.metric(tr("sent"), f"{sent.amount.sum():,.0f} ₸")
    c.metric(tr("received"), f"{received.amount.sum():,.0f} ₸")
    st.subheader(tr("activity_over_time"))
    timeline = history.dropna(subset=["timestamp"]).copy()
    if not timeline.empty:
        timeline["direction"] = timeline.apply(
            lambda r: "Sent" if r.sender_account == selected_account else "Received", axis=1
        )
        daily = timeline.groupby([timeline.timestamp.dt.date, "direction"]).amount.sum().unstack(fill_value=0)
        fig = go.Figure()
        for direction, color in [("Received", "#22c55e"), ("Sent", "#ef5350")]:
            if direction in daily.columns:
                fig.add_trace(go.Bar(
                    x=daily.index, y=daily[direction],
                    name=tr("received") if direction == "Received" else tr("sent"),
                    marker_color=color, marker_line_width=0,
                    hovertemplate="%{x}<br>%{y:,.0f} ₸<extra></extra>",
                ))
        fig.update_layout(barmode="group", bargap=0.25, title=tr("incoming_outgoing"),
                          xaxis_title=tr("date"), yaxis_title=tr("amount"))
        st.plotly_chart(dark(fig, 400), use_container_width=True)
    st.subheader(tr("history"))
    st.dataframe(history, hide_index=True, use_container_width=True, column_config=COLUMN_NAMES)

# =========================
# 5. NETWORK INTELLIGENCE
# =========================

elif page == tr("network"):
    st.title(tr("network_title"))
    st.caption(tr("network_caption"))
    pick = st.selectbox(tr("central_account"), acc.account.tolist())
    hops = st.radio(tr("depth"), [1, 2], horizontal=True)
    full = nx.DiGraph()
    for r in df.itertuples():
        full.add_edge(r.sender_account, r.receiver_account)
    neighborhood = nx.ego_graph(full.to_undirected(), pick, radius=hops)
    g = full.subgraph(neighborhood.nodes).copy()
    pos = nx.spring_layout(g, seed=1)
    risk_map = dict(zip(acc.account, acc.risk_score))
    fig = go.Figure()
    for u, v in g.edges:
        fig.add_annotation(
            x=pos[v][0], y=pos[v][1], ax=pos[u][0], ay=pos[u][1],
            xref="x", yref="y", axref="x", ayref="y",
            showarrow=True, arrowhead=3, arrowcolor="#64748b", arrowwidth=1
        )
    nodes = list(g.nodes)
    fig.add_trace(go.Scatter(
        x=[pos[n][0] for n in nodes], y=[pos[n][1] for n in nodes],
        mode="markers+text", text=[str(n) for n in nodes],
        textposition="top center",
        hovertext=[f"{tr('accounts')}: {n}<br>{tr('risk_score')}: {risk_map.get(n, 0)}" for n in nodes],
        hoverinfo="text",
        marker=dict(
            size=[30 if n == pick else 19 for n in nodes],
            color=[risk_color(risk_map.get(n, 0)) for n in nodes],
            line=dict(width=2, color="white")
        )
    ))
    fig.update_layout(height=600, paper_bgcolor="#141e33", plot_bgcolor="#141e33", showlegend=False, xaxis_visible=False, yaxis_visible=False)
    st.plotly_chart(fig, use_container_width=True)
    st.subheader(tr("account_review"))
    row = acc[acc.account == pick].iloc[0]
    st.metric(tr("account_score"), int(row.risk_score))
    st.write(f"{tr('risk_level')}: {row.level}")
    st.write(f"{tr('recorded_indicators')}: {row.reasons}")
    mine = account_transactions(pick)
    st.dataframe(mine, hide_index=True, use_container_width=True, column_config=COLUMN_NAMES)
    if st.button(tr("explain_account")):
        st.info(explain(df, pick, chains))
    st.subheader(tr("chains"))
    found_chains = [ch for ch in chains if pick in ch]
    if found_chains:
        for chain in found_chains:
            st.write(" → ".join(map(str, chain)))
    else:
        st.info(tr("no_chains"))
    st.subheader(tr("communities"))
    st.dataframe(communities(df), hide_index=True, use_container_width=True)

# =========================
# 6. INVESTIGATION REPORT
# =========================

elif page == tr("report"):
    st.title(tr("report_title"))
    st.caption(tr("report_caption"))
    selected_account = st.selectbox(tr("report_account"), acc.account.tolist(), key="report_account")
    history = account_transactions(selected_account)
    account_row = acc[acc.account == selected_account].iloc[0]
    high = history[history.risk_score >= 70]
    st.divider()
    a, b, c = st.columns(3)
    a.metric(tr("operations"), len(history))
    b.metric(tr("high_operations"), len(high))
    c.metric(tr("total_amount"), f"{history.amount.sum():,.0f} ₸")
    st.subheader(tr("summary"))
    st.markdown(f"""
    **{tr('account')}:** {selected_account}

    **{tr('risk_score')}:** {account_row.risk_score}/100

    **{tr('risk_level')}:** {account_row.level}

    **{tr('recorded_indicators')}:** {account_row.reasons}
    """)
    st.subheader(tr("anomalies"))
    if high.empty:
        st.success(tr("no_anomalies"))
    else:
        st.dataframe(high, hide_index=True, use_container_width=True, column_config=COLUMN_NAMES)
    st.subheader(tr("complete_history"))
    st.dataframe(history, hide_index=True, use_container_width=True, column_config=COLUMN_NAMES)
    st.download_button(
        tr("download_csv"),
        history.rename(columns=COLUMN_NAMES).to_csv(index=False).encode("utf-8-sig"),
        f"investigation_{selected_account}.csv", "text/csv"
    )
    report_text = f"""TRACE LITE
INVESTIGATION REPORT

Account: {selected_account}
Risk score: {account_row.risk_score}
Risk level: {account_row.level}

Total operations: {len(history)}
High-risk operations: {len(high)}
Total amount: {history.amount.sum():,.0f} KZT

Recorded indicators:
{account_row.reasons}

{tr('auto_report')}
"""
    st.download_button(tr("download_text"), report_text.encode("utf-8"), f"investigation_{selected_account}.txt", "text/plain")

# =========================
# 7. CRYPTO ANALYSIS
# =========================

elif page == tr("crypto"):
    st.title(tr("crypto_title"))
    st.write(tr("crypto_intro"))
    st.info(tr("crypto_note"))
    crypto = st.file_uploader(tr("crypto_upload"), type="csv", key="crypto")
    if crypto:
        try:
            links = crypto_links(df, crypto)
            st.metric(tr("potential_links"), len(links))
            st.dataframe(links, hide_index=True, use_container_width=True)
            st.download_button(tr("download_crypto"), links.to_csv(index=False).encode("utf-8-sig"), "crypto_analysis.csv", "text/csv")
        except Exception as e:
            st.error(f"{tr('crypto_error')}: {e}")

# =========================
# FOOTER
# =========================

st.divider()
st.caption(tr("footer"))
