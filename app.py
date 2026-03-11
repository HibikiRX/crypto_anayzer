import requests
import time
import os
from textblob import TextBlob
from datetime import datetime

NEWS_API_KEY = "f77cef25c62e44d99975b624c6a34ccc"
REFRESH_RATE = 60

price_history_sol = []
price_history_btc = []
price_history_eth = []
sentiment_history = []

last_sentiment = 0.0
last_sentiment_update = 0

def get_prices():
    def fetch(symbol):
        r = requests.get("https://api.binance.com/api/v3/ticker/24hr?symbol=" + symbol)
        d = r.json()
        return round(float(d["lastPrice"]), 2), round(float(d["priceChangePercent"]), 2)

    sol = fetch("SOLUSDT")
    btc = fetch("BTCUSDT")
    eth = fetch("ETHUSDT")
    return sol, btc, eth

def get_sentiment():
    r = requests.get("https://newsapi.org/v2/everything", params={
        "q": "Solana OR Bitcoin OR Ethereum crypto",
        "language": "en",
        "sortBy": "publishedAt",
        "pageSize": 20,
        "apiKey": NEWS_API_KEY
    })
    articles = r.json().get("articles", [])
    scores = []
    for a in articles:
        t = a.get("title", "") + " " + a.get("description", "")
        if t.strip():
            scores.append(TextBlob(t).sentiment.polarity)
    if not scores:
        return 0.0
    return round(sum(scores) / len(scores), 3)

def anomaly(price, history):
    if len(history) < 2:
        return False
    return abs(price - history[-2]) / history[-2] > 0.03

def show(sol, btc, eth, sentiment, age):
    os.system("cls")

    def fmt_change(c):
        return ("+" if c >= 0 else "") + str(c) + "%"

    def fmt_sentiment(s):
        if s > 0.1:
            return "positif (" + str(s) + ")"
        elif s < -0.1:
            return "negatif (" + str(s) + ")"
        return "neutre (" + str(s) + ")"

    print("CRYPTO DASHBOARD")
    print("-" * 45)
    print("")
    print("  SOLANA")
    print("    prix      : $" + str(sol[0]))
    print("    variation : " + fmt_change(sol[1]))
    print("    anomalie  : " + ("oui" if anomaly(sol[0], price_history_sol) else "non"))
    print("")
    print("  BITCOIN")
    print("    prix      : $" + str(btc[0]))
    print("    variation : " + fmt_change(btc[1]))
    print("    anomalie  : " + ("oui" if anomaly(btc[0], price_history_btc) else "non"))
    print("")
    print("  ETHEREUM")
    print("    prix      : $" + str(eth[0]))
    print("    variation : " + fmt_change(eth[1]))
    print("    anomalie  : " + ("oui" if anomaly(eth[0], price_history_eth) else "non"))
    print("")
    print("-" * 45)
    print("sentiment : " + fmt_sentiment(sentiment) + " (il y a " + str(round(age/60, 1)) + " min)")
    print("update    : " + datetime.now().strftime("%d/%m/%Y %H:%M:%S"))

    if len(sentiment_history) > 1:
        print("\nhistorique sentiment :")
        for i, s in enumerate(sentiment_history):
            print("  " + str(i+1) + " - " + str(s))


print("demarrage...")

while True:
    try:
        now = time.time()
        sol, btc, eth = get_prices()

        price_history_sol.append(sol[0])
        price_history_btc.append(btc[0])
        price_history_eth.append(eth[0])

        if len(price_history_sol) > 20:
            price_history_sol.pop(0)
        if len(price_history_btc) > 20:
            price_history_btc.pop(0)
        if len(price_history_eth) > 20:
            price_history_eth.pop(0)

        if now - last_sentiment_update > 600:
            last_sentiment = get_sentiment()
            last_sentiment_update = now
            sentiment_history.append(last_sentiment)
            if len(sentiment_history) > 5:
                sentiment_history.pop(0)

        show(sol, btc, eth, last_sentiment, now - last_sentiment_update)

    except Exception as e:
        print("erreur : " + str(e))

    time.sleep(REFRESH_RATE)
