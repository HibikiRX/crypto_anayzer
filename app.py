import requests
import time
import os
from textblob import TextBlob
from datetime import datetime

# ---- CONFIGURATION ----

NEWS_API_KEY = "f77cef25c62e44d99975b624c6a34ccc"
ANOMALY_THRESHOLD = 0.03
REFRESH_RATE = 30

price_history = []

# ---- COULEURS TERMINAL ----

RESET  = "\033[0m"
PURPLE = "\033[95m"
GREEN  = "\033[92m"
RED    = "\033[91m"
YELLOW = "\033[93m"
BOLD   = "\033[1m"
CYAN   = "\033[96m"


# ---- FONCTIONS ----

def get_solana_price():
    """Récupère le prix actuel de Solana en USD via CoinCap"""
    url = "https://api.coincap.io/v2/assets/solana"
    response = requests.get(url)
    data = response.json()
    price = round(float(data["data"]["priceUsd"]), 2)
    change = round(float(data["data"]["changePercent24Hr"]), 2)
    return price, change


def get_news_sentiment():
    """Analyse le sentiment des 20 derniers articles sur Solana via NewsAPI"""
    url = "https://newsapi.org/v2/everything"
    params = {
        "q": "Solana crypto",
        "language": "en",
        "sortBy": "publishedAt",
        "pageSize": 20,
        "apiKey": NEWS_API_KEY
    }
    response = requests.get(url, params=params)
    data = response.json()

    articles = data.get("articles", [])
    scores = []
    for article in articles:
        title = article.get("title", "")
        if title:
            analysis = TextBlob(title)
            scores.append(analysis.sentiment.polarity)

    if not scores:
        return 0
    return round(sum(scores) / len(scores), 3)


def detect_anomaly(current_price):
    """Détecte si la variation de prix dépasse 3%"""
    if len(price_history) < 2:
        return False
    previous_price = price_history[-2]["price"]
    variation = abs(current_price - previous_price) / previous_price
    return variation >= ANOMALY_THRESHOLD


def sentiment_label(score):
    """Convertit le score en label lisible"""
    if score > 0.1:
        return f"{GREEN}Bullish 🟢{RESET}"
    elif score < -0.1:
        return f"{RED}Bearish 🔴{RESET}"
    else:
        return f"{YELLOW}Neutral 🟡{RESET}"


def display_dashboard(price, change, sentiment, anomaly, max_alert):
    """Affiche le dashboard dans le terminal"""
    os.system("cls" if os.name == "nt" else "clear")

    change_color = GREEN if change >= 0 else RED
    change_symbol = "▲" if change >= 0 else "▼"

    alert_line = ""
    if max_alert:
        alert_line = f"\n{RED}{BOLD}  🚨 MAX ALERT : Prix en chute + Sentiment négatif !{RESET}\n"
    elif anomaly:
        alert_line = f"\n{YELLOW}{BOLD}  ⚠️  ANOMALIE DÉTECTÉE : Variation de prix > 3%{RESET}\n"

    print(f"""
{PURPLE}{BOLD}  🟣 SOLANA LIVE DASHBOARD{RESET}
  {CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━{RESET}

  {BOLD}💰 Prix actuel    :{RESET}  ${price} USD
  {BOLD}📊 Variation 24h  :{RESET}  {change_color}{change_symbol} {abs(change)}%{RESET}
  {BOLD}🧠 Sentiment news :{RESET}  {sentiment} → {sentiment_label(sentiment)}
  {BOLD}⚠️  Anomalie        :{RESET}  {"OUI" if anomaly else "NON"}
{alert_line}
  {CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━{RESET}
  Dernière mise à jour : {datetime.now().strftime("%H:%M:%S")}
  Prochaine update dans {REFRESH_RATE} secondes...
    """)


# ---- BOUCLE PRINCIPALE ----

print(f"{PURPLE}{BOLD}  Démarrage du dashboard Solana...{RESET}")

while True:
    try:
        price, change = get_solana_price()

        price_history.append({
            "price": price,
            "time": datetime.now().strftime("%H:%M:%S")
        })
        if len(price_history) > 20:
            price_history.pop(0)

        sentiment = get_news_sentiment()
        anomaly = detect_anomaly(price)
        max_alert = anomaly and sentiment < -0.1

        display_dashboard(price, change, sentiment, anomaly, max_alert)

    except Exception as e:
        print(f"{RED}Erreur : {e}{RESET}")

    time.sleep(REFRESH_RATE)